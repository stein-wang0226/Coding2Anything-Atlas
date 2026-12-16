"""Read-only project smoke check, including an isolated scene render."""
import importlib
import json
import subprocess
import sys
from pathlib import Path
import bpy
from film import setup, render
from verify import check


def check_project(folder):
    name = folder.name
    path = folder/f'{name}.json'
    c = json.loads(path.read_text())
    work = folder.parents[1]/'work'/'smoke'/name
    work.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(folder))
    module = importlib.import_module(c['scene'])
    assert Path(module.__file__).resolve().parent == folder
    scene = setup(c,module)
    scene.render.resolution_percentage = 40
    scene.cycles.samples = 1
    render(scene,module,c,scene.frame_end//2,work)
    bpy.ops.wm.open_mainfile(filepath=str(path.with_suffix('.blend')))
    scene = bpy.context.scene
    assert scene.camera and scene.frame_end == round(c['fps']*c['seconds'])
    movie = path.with_suffix('.mp4')
    check(c,movie,write=False)
    print('PASS',name,scene.frame_end,len(scene.objects))


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    folders = sorted(p for p in (root/'outputs').iterdir() if not p.name.startswith('.'))
    for folder in folders:
        if not folder.is_dir():
            raise ValueError(f'Loose output: {folder}')
        subprocess.run([sys.executable,'-B','-c',
                        'from check_projects import check_project, Path; '
                        'import sys; check_project(Path(sys.argv[1]))',str(folder)],
                       cwd=root/'pipeline',check=True)
