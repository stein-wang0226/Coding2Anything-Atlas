import bpy
from mathutils import Vector


def camera(width):
    bpy.ops.object.camera_add(location=(0,0,12))
    cam = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = width
    bpy.context.scene.camera = cam


def enamel(color, flat=False):
    m = bpy.data.materials.new(color)
    m.use_nodes = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    rgb = tuple((n/255)**2.2 for n in bytes.fromhex(color[1:]))
    m.diffuse_color = (*rgb,1)
    out = nodes.get('Material Output')
    emit = nodes.new('ShaderNodeEmission')
    link(emit.outputs[0],out.inputs[0])
    emit.inputs[0].default_value = (*rgb,1)
    if flat:
        return m
    normal = nodes.new('ShaderNodeNewGeometry').outputs['Normal']
    dot = nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = Vector((-.45,.8,.45)).normalized()
    link(normal,dot.inputs[0])
    ramp = gradient(nodes,rgb)
    link(dot.outputs['Value'],ramp.inputs[0])
    link(ramp.outputs[0],emit.inputs[0])
    return m


def gradient(nodes,rgb):
    ramp = nodes.new('ShaderNodeValToRGB')
    stops = ramp.color_ramp.elements
    stops[0].color = (*[v*.115 for v in rgb],1)
    stops[1].color = (1,1,1,1)
    for p,k in [(.15,.27),(.63,.78),(.91,1.1)]:
        stops.new(p).color = (*[v*k for v in rgb],1)
    return ramp


def assign(mat,name):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def key(obj,prop,value,t):
    setattr(obj,prop,value)
    obj.keyframe_insert(prop,frame=1+round(t*(bpy.context.scene.frame_end-1)))


def ring(x,y,r,thick,mat,tilt):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=thick,
        major_segments=96,minor_segments=12,location=(x,y,0))
    obj = assign(mat,'Orbit')
    bpy.ops.object.shade_smooth()
    for i in range(9):
        key(obj,'rotation_euler',(tilt,.38,i*.7854+tilt),i/8)
    return obj
