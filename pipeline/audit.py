"""Decode the delivered movie and flag unusual image changes for review."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from verify import check


def measure(movie, expected):
    cmd = ['ffmpeg','-v','error','-i',movie,'-vf','scale=160:90,format=gray',
           '-f','rawvideo','-pix_fmt','gray','-']
    frames = np.frombuffer(subprocess.check_output(cmd),dtype=np.uint8).reshape(-1,90,160)
    if len(frames)!=expected:
        raise ValueError('Unexpected decoded frame count')
    delta = np.abs(np.diff(frames.astype('int16'),axis=0)).mean(axis=(1,2))
    threshold = max(12.,float(np.median(delta))*4)
    return dict(decoded=len(frames),black_frames=np.where(frames.max(axis=(1,2))<6)[0].tolist(),
                repeats=(np.where(delta==0)[0]+1).tolist(),
                large_changes=(np.where(delta>threshold)[0]+1).tolist(),
                change_threshold=round(threshold,2),median_change=round(float(np.median(delta)),2))


def main(path):
    c = json.loads(path.read_text())
    movie = path.with_suffix('.mp4')
    check(c,movie)
    result = measure(movie,round(c['fps']*c['seconds']))
    stats = Path(__file__).resolve().parents[1]/'work'/path.stem/'stats.json'
    if stats.exists():
        result['render'] = json.loads(stats.read_text())
    path.with_suffix('.audit.json').write_text(json.dumps(result,indent=2))
    print(result)


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
