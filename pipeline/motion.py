import math
import bpy
from mathutils import Vector, Quaternion


def perspective(c):
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    s = bpy.context.scene
    s.camera = cam
    cam.data.clip_end = 500
    cam.rotation_mode = 'QUATERNION'
    last = None
    for t,x,y,z,tx,tz,roll,lens in c['camera']:
        frame = 1+round(t*(s.frame_end-1))
        cam.location = (x,y,z)
        aim = Vector((tx,y+14,tz))-cam.location
        q = aim.to_track_quat('-Z','Y') @ Quaternion((0,0,1),math.radians(roll))
        if last and q.dot(last)<0:
            q.negate()
        cam.rotation_quaternion = q
        last = q
        cam.data.lens = lens
        cam.keyframe_insert('location',frame=frame)
        cam.keyframe_insert('rotation_quaternion',frame=frame)
        cam.data.keyframe_insert('lens',frame=frame)
    return cam


def inspect_motion(s):
    cam = s.camera
    coords = []
    for frame in range(1,s.frame_end+1):
        s.frame_set(frame)
        coords.append(cam.matrix_world.translation.copy())
    steps = [(b-a).length for a,b in zip(coords,coords[1:])]
    s.frame_set(1)
    if max(steps,default=0)<.0001:
        raise ValueError('Expected camera travel, got a static shot')
    return dict(frames=len(coords),travel=round(sum(steps),3),
                peak_step=round(max(steps),3),projection=cam.data.type)
