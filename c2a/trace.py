"""Read Blender camera properties and export time series."""
import csv
import sys
from pathlib import Path
import bpy

source,target = map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(source))
s = bpy.context.scene
with target.open('w',newline='') as out:
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow(['frame','time_s','lens_mm',*[f'm{i}{j}' for i in range(4) for j in range(4)]])
    for frame in range(s.frame_start,s.frame_end+1):
        s.frame_set(frame)
        cam = s.camera
        matrix = [v for row in cam.matrix_world for v in row]
        writer.writerow([frame,(frame-1)*s.render.fps_base/s.render.fps,cam.data.lens,*matrix])
