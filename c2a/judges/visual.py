"""Visual smoke checks and content-addressed reviewer decisions."""
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[2]
REVIEW = ROOT/'acceptance/reviews.json'
PREVIEWS = {
    'arcade':['arcade.svg'], 'flight':['frame.png'], 'lantern':['shade.png'],
    'pavilion':['pavilion.png'], 'trajectory':['trajectory.png'],
    'showcase':[f'page-{n}.png' for n in range(1,5)]
}


def fingerprint(name,path,spec):
    payload = hashlib.sha256(json.dumps(spec,sort_keys=True).encode())
    files = [p for p in path.iterdir() if p.is_file() and p.name!='receipt.json']
    if name=='flight':
        files.extend(ROOT/'outputs/flight'/f'flight.{ext}' for ext in ['blend','mp4','jpg'])
    for p in sorted(files,key=lambda x:x.name):
        payload.update(p.name.encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
    return payload.hexdigest()


def render_svg(file):
    exe = os.getenv('C2A_CAD_PYTHON',ROOT/'work/dxf-env/bin/python')
    cmd = [exe,'-B','-m','c2a.judges.raster',file]
    svg = subprocess.run(cmd,cwd=ROOT,check=True,capture_output=True,timeout=30)
    return BytesIO(svg.stdout)


def inspect_image(path):
    source = render_svg(path) if path.suffix=='.svg' else path
    with Image.open(source) as image:
        rgba = image.convert('RGBA')
        grey = Image.new('L',image.size,255)
        grey.paste(rgba.convert('L'),mask=rgba.getchannel('A'))
        contrast = round(ImageStat.Stat(grey).stddev[0],2)
        return dict(file=path.name,size=list(image.size),contrast=contrast,
                    digest=hashlib.sha256(grey.tobytes()).hexdigest())


def movie_stats(file):
    cmd = ['ffmpeg','-v','error','-xerror','-i',file,'-an','-vf','scale=160:90,format=gray',
           '-f','rawvideo','-pix_fmt','gray','-']
    raw = subprocess.check_output(cmd,timeout=90)
    size = 160*90
    frames = [raw[i:i+size] for i in range(0,len(raw),size)]
    black = [i+1 for i,f in enumerate(frames) if max(f)<6]
    repeated = [i+2 for i,(a,b) in enumerate(zip(frames,frames[1:])) if a==b]
    return dict(decoded=len(frames),black_frames=black,repeated_frames=repeated)


def screen(name,path):
    images = [inspect_image(path/f) for f in PREVIEWS[name]]
    issues = [x['file'] for x in images if x['contrast']<3 or min(x['size'])<120]
    if len({x['digest'] for x in images})!=len(images):
        issues.append('Duplicate pages')
    result = dict(previews=images,issues=issues)
    if name=='flight':
        video = movie_stats(ROOT/'outputs/flight/flight.mp4')
        result['movie'] = video
        if video['black_frames'] or video['repeated_frames'] or video['decoded']!=144:
            issues.append('Unexpected movie frames')
    return result


def visual(name,path,spec):
    record = screen(name,path)
    signature = fingerprint(name,path,spec)
    reviews = json.loads(REVIEW.read_text()) if REVIEW.exists() else {}
    review = reviews.get(name,{})
    if review.get('fingerprint')!=signature or not all(review.get(k) for k in ('reviewer','note')):
        review = {}
    verdict = review.get('verdict','pending')
    status = 'pass' if verdict=='accept' else 'pending'
    if record['issues'] or verdict=='reject':
        status = 'fail'
    return dict(status=status,fingerprint=signature,rubric=spec['visual'],review=review,**record)
