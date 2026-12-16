import json
import sys
import bpy
from PIL import Image
from .worker import ROOT, require
sys.path.insert(0,str(ROOT/'pipeline'))
from verify import check
from motion import inspect_motion


def open_source(c):
    file = ROOT/'outputs'/c['project']/c['project']
    bpy.ops.wm.open_mainfile(filepath=str(file.with_suffix('.blend')))
    return file,bpy.context.scene


def build(c,path):
    _,s = open_source(c)
    s.frame_set(c['frame'])
    s.render.filepath = str(path/'frame.png')
    bpy.ops.render.render(write_still=True)
    (path/'motion.json').write_text(json.dumps(inspect_motion(s),indent=2))


def verify(c,path):
    file,s = open_source(c)
    cfg = json.loads(file.with_suffix('.json').read_text())
    check(cfg,file.with_suffix('.mp4'),write=False)
    require(s.frame_end==c['frames'] and 1<=c['frame']<=s.frame_end,'duration')
    require(inspect_motion(s)==json.loads((path/'motion.json').read_text()),'motion')
    for t,x,y,z,tx,tz,roll,lens in cfg['camera']:
        s.frame_set(1+round(t*(s.frame_end-1)))
        values = [*s.camera.location,s.camera.data.lens]
        require(max(abs(a-b) for a,b in zip(values,[x,y,z,lens]))<1e-5,'camera')
    im = Image.open(path/'frame.png')
    require(im.size==(cfg['width'],cfg['height']) and im.convert('L').getextrema()[1]>20,'frame')
    return dict(keyframes=len(cfg['camera']),frame=c['frame'],frames=s.frame_end,fps=cfg['fps'])
