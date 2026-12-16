"""Generate the frame-11 comparison using only the archived Blender scene."""
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]


def wire(obj):
    mat = bpy.data.materials.new('Topology inspection')
    mat.use_nodes = True
    tree = mat.node_tree
    edges = tree.nodes.new('ShaderNodeWireframe')
    edges.use_pixel_size = True
    edges.inputs[0].default_value = 1.25
    mix = tree.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value = (.008,.026,.048,1)
    mix.inputs[2].default_value = (.24,.86,.83,1)
    tree.links.new(edges.outputs[0],mix.inputs[0])
    emission = tree.nodes.new('ShaderNodeEmission')
    tree.links.new(mix.outputs[0],emission.inputs[0])
    tree.links.new(emission.outputs[0],tree.nodes.get('Material Output').inputs[0])
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def render(s,name):
    s.render.filepath = str(ROOT/'docs'/'assets'/f'flight-{name}.png')
    bpy.ops.render.render(write_still=True)


def main():
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'outputs/flight/flight.blend'))
    s = bpy.context.scene
    s.frame_set(11)
    print('IMAGE TEXTURES', sum(n.type=='TEX_IMAGE' for m in bpy.data.materials
          if m.node_tree for n in m.node_tree.nodes))
    render(s,'raw')
    for obj in s.objects:
        if obj.type == 'MESH':
            print(obj.name,len(obj.data.vertices),len(obj.data.polygons))
            wire(obj)
    render(s,'wire')


if __name__ == '__main__':
    main()
