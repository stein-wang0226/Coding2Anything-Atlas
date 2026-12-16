"""Render a single lighting study without changing the saved scene."""
import json
from pathlib import Path
import bpy
from mathutils import Vector
from PIL import Image
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'pipeline'))
from attention import overlay


def light(pos, power, size, tint):
    bpy.ops.object.light_add(type='AREA', location=pos)
    obj = bpy.context.object
    obj.rotation_euler = (-Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    obj.data.energy = power
    obj.data.color = tint
    obj.data.shape = 'RECTANGLE'
    obj.data.size = size
    obj.data.size_y = size * .27


def finish(obj):
    mat = obj.active_material
    if not mat or not obj.name.startswith(('Orbit', 'Query', '小猫', '追', '毛线球')):
        return
    for face in obj.data.polygons:
        face.use_smooth = True
    if not obj.name.startswith('Orbit'):
        obj.modifiers.new('Polish','SUBSURF').render_levels = 2
    nodes = mat.node_tree.nodes
    shader = nodes.new('ShaderNodeBsdfPrincipled')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Metallic'].default_value = .58
    shader.inputs['Roughness'].default_value = .24
    shader.inputs['Coat Weight'].default_value = .45
    mat.node_tree.links.new(shader.outputs[0],nodes.get('Material Output').inputs[0])


def main():
    root = Path(__file__).resolve().parent
    bpy.ops.wm.open_mainfile(filepath=str(root/'attention.blend'))
    s = bpy.context.scene
    s.frame_set(185)
    print(len(s.objects), s.camera.data.type, s.cycles.samples, s.cycles.max_bounces)
    for obj in list(s.objects):
        if obj.type == 'MESH':
            finish(obj)
    light((-3,5,5),650,8,(.88,.94,1))
    light((2,-3,2),270,6,(.45,.62,1))
    light((0,3,-2),900,10,(1,.8,.6))
    s.cycles.samples = 32
    s.cycles.max_bounces = 4
    s.cycles.use_denoising = True
    s.render.filepath = str(root.parents[1]/'work'/'study.png')
    bpy.ops.render.render(write_still=True)
    c = json.loads((root/'attention.json').read_text())
    im = Image.open(s.render.filepath).convert('RGBA')
    overlay(im,c,184/287).save(root/'study.png')


if __name__ == '__main__':
    main()
