"""Measure the same camera perturbation in the production interpreter."""
import json
import time
from pathlib import Path

import bpy

out = Path("work/mcp-test").resolve()
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(Path("outputs/flight/flight.blend").resolve()))
scene = bpy.context.scene
scene.frame_set(72)
scene.render.resolution_percentage = 40
scene.cycles.samples = 1
scene.render.image_settings.file_format = "PNG"
cam = scene.camera.data
original = cam.shift_x
rows = []
for name, delta in [("base", 0), ("offset", 0.1), ("reset", 0)]:
    start = time.perf_counter()
    cam.shift_x = original + delta
    scene.render.filepath = str(out / f"bpy-{name}.png")
    bpy.ops.render.render(write_still=True)
    rows.append(dict(name=name, shift=cam.shift_x, lens=cam.lens, objects=len(scene.objects),
                     seconds=round(time.perf_counter() - start, 3)))
(out / "bpy.json").write_text(json.dumps(rows, indent=2))
