import importlib
import json
import subprocess
import sys
import time
from motion import inspect_motion
from pathlib import Path
import bpy
from PIL import Image
from score import compose
from verify import check


def setup(c, module):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = c.get('samples', 2)
    s.cycles.use_denoising = False
    s.cycles.max_bounces = c.get('bounces',0)
    s.render.use_persistent_data = True
    s.render.film_transparent = True
    s.view_settings.view_transform = 'Standard'
    s.render.resolution_x, s.render.resolution_y = c['width'], c['height']
    s.render.resolution_percentage = 100
    s.render.fps = c['fps']
    s.frame_end = round(c['seconds']*c['fps'])
    module.build(c)
    s.frame_set(1)
    return s


def render(s, module, c, i, folder):
    s.frame_set(i+1)
    s.render.filepath = str(folder/'raw.png')
    bpy.ops.render.render(write_still=True)
    im = Image.open(s.render.filepath).convert('RGBA')
    t = i/max(1,s.frame_end-1)
    if hasattr(module,'overlay'):
        im = module.overlay(im,c,t)
    im.convert('RGB').save(folder/f'{i:05}.png',compress_level=1)


def assemble(folder, c, stem):
    audio = c.get('audio')
    if not audio:
        audio = folder/'score.wav'
        compose(audio,c)
    movie = stem.with_suffix('.mp4')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(c['fps']),
        '-i',folder/'%05d.png','-i',audio,'-af','apad','-t',str(c['seconds']),
        '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',
        '-c:a','aac','-b:a','192k',movie],check=True)
    check(c,movie)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',movie,'-vf',
        f"fps=12/{c['seconds']},scale=400:-1,tile=3x4",'-frames:v','1',
        stem.with_suffix('.jpg')],check=True)


def preview_sheet(path, folder, s, frames):
    w = s.render.resolution_x*s.render.resolution_percentage//100
    h = s.render.resolution_y*s.render.resolution_percentage//100
    cols = 3 if len(frames)==6 else 2
    sheet = Image.new('RGB',(cols*w,((len(frames)+cols-1)//cols)*h))
    for j,i in enumerate(frames):
        sheet.paste(Image.open(folder/f'{i:05}.png'),(j%cols*w,j//cols*h))
    sheet.thumbnail((1440,1440))
    sheet.save(path.with_suffix('.preview.jpg'),quality=94)


def main(path, preview):
    c = json.loads(path.read_text())
    sys.dont_write_bytecode = True
    sys.path.insert(0,str(path.parent))
    module = importlib.import_module(c['scene'])
    folder = Path(__file__).resolve().parents[1]/'work'/path.stem
    folder = folder/'preview' if preview else folder
    folder.mkdir(parents=True,exist_ok=True)
    start = time.monotonic()
    s = setup(c,module)
    stats = inspect_motion(s) if c.get('camera') else {}
    frames = range(s.frame_end)
    if preview:
        frames = [round((s.frame_end-1)*f) for f in c.get('preview',(.14,.38,.64,.92))]
        s.render.resolution_percentage = 40
        s.cycles.samples = 1
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(path.with_suffix('.blend')))
    for i in frames:
        render(s,module,c,i,folder)
    if preview:
        preview_sheet(path,folder,s,frames)
    else:
        assemble(folder,c,path)
    stats.update(rendered=len(frames),seconds_elapsed=round(time.monotonic()-start,2))
    (folder/'stats.json').write_text(json.dumps(stats,indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve(),'--preview' in sys.argv)
