"""Measure existing deliverables without consulting their generating programs or specs."""
import csv
import json
import math
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


def arcade(path):
    import ezdxf
    doc = ezdxf.readfile(path/'arcade.dxf')
    model = doc.modelspace()
    piers = list(model.query('LWPOLYLINE[layer=="PIERS"]'))
    centers = [tuple(sum(v[j] for v in p)/len(p) for j in [0,1]) for p in piers]
    xs, ys = (sorted(set(d)) for d in zip(*centers))
    stamped = []
    for dim in sorted(model.query('DIMENSION'),key=lambda d:d.get_measurement()):
        block = doc.blocks.get(dim.dxf.geometry)
        stamped.extend(e.dxf.text for e in block.query('TEXT MTEXT'))
    return dict(units=doc.units, audit_errors=len(doc.audit().errors),
                displayed_mm=stamped,
                svg=ET.parse(path/'arcade.svg').getroot().tag.endswith('}svg'),
                arcs=len(model.query('ARC')), closed_piers=sum(p.closed for p in piers),
                dimensions_mm=sorted(d.get_measurement() for d in model.query('DIMENSION')),
                axes_mm=[x-xs[0] for x in xs], rows=len(ys), span_mm=ys[-1]-ys[0],
                full_grid=sorted(centers)==[(x,y) for x in xs for y in ys])


def open_scene(file):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False, use_scripts=False)
    return bpy.context.scene


def capture(scene, frame):
    scene.frame_set(frame)
    cam = scene.camera
    return [cam.data.lens, *[v for row in cam.matrix_world for v in row]]


def flight(path):
    stem = ROOT/'outputs/flight/flight'
    probe = ['ffprobe','-v','error','-count_frames','-show_streams','-of','json']
    streams = json.loads(subprocess.check_output([*probe,stem.with_suffix('.mp4')]))['streams']
    video, sound = streams
    scene = open_scene(stem.with_suffix('.blend'))
    keys = [capture(scene,i) for i in (1,41,83,115,144)]
    return dict(streams=[s['codec_name'] for s in streams], blend_camera=scene.camera.data.type,
                mesh=any(o.type=='MESH' and len(o.data.vertices)>100 for o in scene.objects),
                frames=int(video['nb_read_frames']), fps=video['r_frame_rate'],
                seconds=float(video['duration']), audio_seconds=float(sound['duration']),
                scene_range=[scene.frame_start,scene.frame_end],
                size=[video['width'],video['height']], lens_mm=[round(k[0],3) for k in keys],
                camera_z=[round(k[12],3) for k in keys],
                forward=all(a[8]<b[8] for a,b in zip(keys,keys[1:])))


def rib_count(points):
    # Count local radial maxima on a horizontal section of the exported shell.
    ring = [(math.atan2(y,x), math.hypot(x,y)) for x,y,z in points if abs(z-70)<0.001]
    # Inner and outer rings have the same phase, so use one radius per angle.
    radii = {}
    for angle,r in ring:
        key = round(angle,4)
        radii[key] = max(radii.get(key,0),r)
    outer = [radii[key] for key in sorted(radii)]
    return sum(outer[i-1]<r>outer[(i+1)%len(outer)] for i,r in enumerate(outer))


def lantern(path):
    import bpy
    import bmesh
    scene = open_scene(path/'shade.blend')
    obj = scene.objects['Shade']
    facts = dict(mesh=obj.type=='MESH', materials=len(obj.data.materials))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.stl_import(filepath=str(path/'shade.stl'))
    obj = bpy.context.selected_objects[0]
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    points = [tuple(v.co) for v in mesh.verts]
    facts.update(closed=all(e.is_manifold and e.is_contiguous for e in mesh.edges),
                 positive_volume=mesh.calc_volume(signed=True)>0,
                 diameter_mm=round(obj.dimensions.x,1), height_mm=round(obj.dimensions.z,2),
                 ribs=rib_count(points))
    mesh.free()
    return facts


def pavilion(path):
    import ifcopenshell
    import ifcopenshell.geom as geom
    import numpy as np
    doc = ifcopenshell.open(str(path/'pavilion.ifc'))
    settings = geom.settings()
    settings.set(settings.USE_WORLD_COORDS,True)
    boxes = []
    solids = 0
    elements = doc.by_type('IfcElement')
    for obj in elements:
        shape = geom.create_shape(settings,obj)
        pts = np.asarray(shape.geometry.verts).reshape(-1,3)
        solids += int((np.ptp(pts,axis=0)>0).all())
        if obj.is_a('IfcColumn'):
            boxes.append([*np.mean(pts,axis=0)[:2],np.ptp(pts[:,2])])
    axes,rows,heights = (sorted(set(float(round(v,4)) for v in col)) for col in zip(*boxes))
    units = doc.by_type('IfcProject')[0].UnitsInContext.Units
    return dict(schema=doc.schema, metres=any(u.Name=='METRE' and not u.Prefix for u in units),
                storeys=len(doc.by_type('IfcBuildingStorey')),elements=len(elements),
                solid_count=solids,columns=len(boxes),fins=len(doc.by_type('IfcMember')),
                axes_m=axes,rows_m=rows,height_m=heights[0] if len(heights)==1 else heights,
                full_grid=len({tuple(round(float(v),4) for v in b[:2]) for b in boxes})==len(axes)*len(rows))


def trace(path, name):
    import numpy as np
    with (path/f'{name}.csv').open() as fp:
        rows = np.array(list(csv.reader(fp))[1:],dtype=float)
    scene = open_scene(ROOT/'outputs'/name/f'{name}.blend')
    truth = [capture(scene,i) for i in range(scene.frame_start,scene.frame_end+1)]
    return rows, bool(np.allclose(rows[:,2:],truth,rtol=0,atol=1e-6))


def trajectory(path):
    import numpy as np
    a,ok = trace(path,'flight')
    b,other = trace(path,'tidal')
    labels = {e.text for e in ET.parse(path/'trajectory.svg').findall('.//{*}text')}
    expected = {'Height (scene units)','Time (s)','Focal length (mm)'}
    timeline = np.arange(len(a))
    return dict(rows=[len(a),len(b)],columns=a.shape[1],matches_blends=ok and other,
                matching_motion=bool(np.allclose(a,b,rtol=0,atol=1e-6)),
                min_height=round(float(a[:,14].min()),3),svg_labels=expected<=labels,
                pdf=(path/'trajectory.pdf').read_bytes().startswith(b'%PDF-'),
                timing=bool(np.array_equal(a[:,0],timeline+1) and np.allclose(a[:,1],timeline/24)))


def chart_data(deck):
    books = [n for n in deck.namelist() if n.endswith('.xlsx')]
    charts = [n for n in deck.namelist() if '/charts/chart' in n and n.endswith('.xml')]
    chart = ET.fromstring(deck.read(charts[0]))
    heights = [float(v.text) for v in chart.findall('.//{*}val//{*}pt/{*}v')]
    with ZipFile(BytesIO(deck.read(books[0]))) as workbook:
        sheet = ET.fromstring(workbook.read('xl/worksheets/sheet1.xml'))
        values = [float(v.text) for v in sheet.findall('.//{*}c/{*}v')]
    return dict(heights=heights,workbooks=len(books),workbook_matches=values==heights)


def showcase(path):
    with ZipFile(path/'showcase.pptx') as deck:
        xml = ET.fromstring(deck.read('ppt/presentation.xml'))
        count = len(xml.findall('.//{*}sldId'))
        slides = [ET.fromstring(deck.read(f'ppt/slides/slide{i+1}.xml')) for i in range(count)]
        text = [[t.text for t in s.findall('.//{*}sp//{*}t') if t.text] for s in slides]
        return dict(package=deck.testzip() is None,pages=count,editable_text=all(text),
                    title=text[0][0],images=[len(s.findall('.//{*}pic')) for s in slides],
                    charts_on=[i+1 for i,s in enumerate(slides) if s.find('.//{*}chart') is not None],
                    pdf=(path/'showcase.pdf').read_bytes().startswith(b'%PDF-'),**chart_data(deck))


if __name__=='__main__':
    readers = {fn.__name__:fn for fn in (arcade,flight,lantern,pavilion,trajectory,showcase)}
    key,folder,output = sys.argv[1:]
    data = readers[key](Path(folder))
    Path(output).write_text(json.dumps(data,allow_nan=False))
