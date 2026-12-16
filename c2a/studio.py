"""Small-scale product lighting in object units."""
import bpy
from mathutils import Vector


def material(name,color,metal=0,rough=.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value = (*color,1)
    node.inputs['Metallic'].default_value = metal
    node.inputs['Roughness'].default_value = rough
    return m


def light(target,scale,offset,power,tint,width):
    pos = target+Vector(offset)*scale
    bpy.ops.object.light_add(type='AREA',location=pos)
    obj = bpy.context.object
    obj.rotation_euler = (target-pos).to_track_quat('-Z','Y').to_euler()
    obj.data.energy = power*scale**2
    obj.data.color = tint
    obj.data.size = width*scale


def studio(center,extent,offset):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = 10
    s.cycles.max_bounces = 3
    s.cycles.use_denoising = True
    s.render.resolution_x,s.render.resolution_y = 1200,800
    s.render.resolution_percentage = 100
    s.world = bpy.data.worlds.new('Daylight')
    s.world.color = (.45,.49,.54)
    target = Vector(center)
    bpy.ops.object.camera_add(location=target+Vector(offset)*extent)
    cam = s.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = extent
    cam.data.clip_end = extent*12
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    light(target,extent,(-.8,-.8,1.25),45,(1,.90,.78),.95)
    light(target,extent,(.4,1,1),36,(1,.8,.57),.75)
    light(target,extent,(1,-.2,.25),9,(.58,.76,1),.62)
    bpy.ops.mesh.primitive_plane_add(size=extent*30,location=(0,0,-.001*extent))
    bpy.context.object.data.materials.append(material('Limestone',(.58,.54,.45)))


def export(path,stem):
    s = bpy.context.scene
    s.render.filepath = '//'+stem+'.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(path/(stem+'.blend')))
    s.render.filepath = str(path/(stem+'.png'))
    bpy.ops.render.render(write_still=True)
