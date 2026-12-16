import math
import bpy
import bmesh
from .worker import require
from .studio import material,studio,export


def profile(c):
    r,h,n = c['radius'],c['height'],c['neck']
    body = [(r-2,0,0),(r,2,0),(r,6,0),(r-1,8,0)]
    for i in range(61):
        t = i/60
        radius = n+2+(r-n-4)*math.cos(t*math.pi/2)**1.35
        body.append((radius,9+(h-38)*t,c['flute']*math.sin(math.pi*t)**.45))
    return body+[(n,h-26,0),(n,h-10,0),(n+2,h-8,0),(n+2,h-2,0),(n,h,0)]


def shell(c):
    rings = profile(c)
    inner = [(r-c['thickness'],z,f) for r,z,f in reversed(rings)]
    count = c['ribs']*12
    verts,faces = [],[]
    for r,z,f in rings+inner:
        for j in range(count):
            a = 2*math.pi*j/count
            d = r+f*math.cos(a*c['ribs']+z*.024)
            verts.append((d*math.cos(a),d*math.sin(a),z))
    for i in range(len(verts)):
        j = i+1 if (i+1)%count else i-count+1
        faces.append((i,j,(j+count)%len(verts),(i+count)%len(verts)))
    mesh = bpy.data.meshes.new('Fluted shell')
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    return mesh


def build(c,path):
    require(0<c['thickness']<c['neck']<c['radius'] and c['ribs']>=6,'profile')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = shell(c)
    mesh.materials.append(material('Glazed jade',(.025,.21,.215),.19,.23))
    mesh.materials.append(material('Brass',(.74,.39,.10),.84,.26))
    for p in mesh.polygons:
        p.use_smooth = True
        p.material_index = int(p.center.z<6 or p.center.z>c['height']-10)
    obj = bpy.data.objects.new('Shade',mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = .001
    bpy.ops.wm.stl_export(filepath=str(path/'shade.stl'))
    studio((0,0,c['height']*.41),max(c['height']*2.24,c['radius']*3.2),(1,-2,.86))
    export(path,'shade')


def verify(c,path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.stl_import(filepath=str(path/'shade.stl'))
    obj = bpy.context.selected_objects[0]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    require(all(e.is_manifold and e.is_contiguous for e in bm.edges),'open or inverted edge')
    require(abs(obj.dimensions.z-c['height'])<.01 and bm.calc_volume(signed=True)>0,'bounds or orientation')
    require(abs(obj.dimensions.x-2*c['radius'])<.1,'diameter')
    info = dict(triangles=len(bm.faces),height_mm=obj.dimensions.z,volume_mm3=round(bm.calc_volume(),2))
    bm.free()
    bpy.ops.wm.open_mainfile(filepath=str(path/'shade.blend'))
    require('Shade' in bpy.data.objects and len(bpy.data.objects['Shade'].data.materials)==2,'source')
    return info
