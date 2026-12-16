"""IFC4 parametric concept using a shared column grid, in metres."""
import json
import os
import subprocess
import ifcopenshell as ifc
import ifcopenshell.geom
import numpy as np
from .worker import ROOT,require


def item(doc,kind,name,**kw):
    return doc.create_entity(kind,GlobalId=ifc.guid.new(),Name=name,**kw)


def place(doc,x=0.,y=0.,z=0.):
    pt = doc.createIfcCartesianPoint((float(x),float(y),float(z)))
    return doc.createIfcAxis2Placement3D(pt)


def project(doc):
    ctx = doc.createIfcGeometricRepresentationContext(None,'Model',3,1e-6,place(doc))
    units = doc.createIfcUnitAssignment([doc.createIfcSIUnit(None,'LENGTHUNIT',None,'METRE')])
    parent = item(doc,'IfcProject','Tide',RepresentationContexts=[ctx],UnitsInContext=units)
    for kind in ['IfcSite','IfcBuilding','IfcBuildingStorey']:
        child = item(doc,kind,kind[3:],CompositionType='ELEMENT')
        item(doc,'IfcRelAggregates','Spatial',RelatingObject=parent,RelatedObjects=[child])
        parent = child
    return parent,ctx


def box(doc,ctx,kind,name,location,size):
    w,d,h = size
    rect = doc.createIfcRectangleProfileDef('AREA',None,None,w,d)
    axis = doc.createIfcDirection((0.,0.,1.))
    body = doc.createIfcExtrudedAreaSolid(rect,place(doc),axis,h)
    rep = doc.createIfcShapeRepresentation(ctx,'Body','SweptSolid',[body])
    return item(doc,kind,name,ObjectPlacement=doc.createIfcLocalPlacement(None,place(doc,*location)),
                Representation=doc.createIfcProductDefinitionShape(None,None,[rep]))


def components(c,g):
    width,pitch,h = g['span']/1000,g['pitch']/1000,c['height']
    length = (g['axes']-1)*pitch
    yield 'IfcSlab','Plinth',(length/2,0,0),(length+2,width+2,.38)
    for i in range(g['axes']):
        for sign in [-1,1]:
            yield 'IfcColumn','Pier',(i*pitch,sign*width/2,.38),(.44,.44,h)
        yield 'IfcBeam','Cross',(i*pitch,0,h+.38),(.45,width+2.35,.32)
    for sign in [-1,1]:
        yield 'IfcBeam','Edge',(length/2,sign*width/2,h+.7),(length+2.7,.32,.26)
        yield 'IfcSlab','Shade',(length/2,sign*(width/2-.32),h+.96),(length+3,3.45,.16)
        yield 'IfcSlab','Step',(length/2,sign*(width/2+1.21),0),(length+2,.42,.19)
    for x in np.linspace(-1.35,length+1.35,c['fins']):
        yield 'IfcMember','Fin',(x,0,h+.96),(.16,width-4.09,.24)


def grid(c):
    return json.loads((ROOT/'cases'/(c['grid']+'.json')).read_text())


def build(c,path):
    doc = ifc.file(schema='IFC4')
    storey,ctx = project(doc)
    g = grid(c)
    parts = [box(doc,ctx,*args) for args in components(c,g)]
    item(doc,'IfcRelContainedInSpatialStructure','Level',RelatingStructure=storey,RelatedElements=parts)
    doc.write(str(path/'pavilion.ifc'))
    (path/'grid.json').write_text(json.dumps(g,ensure_ascii=False,indent=2))
    shapes = geometry(ifc.open(str(path/'pavilion.ifc')))
    exe = os.getenv('C2A_FILM_PYTHON',ROOT/'work/env/bin/python')
    subprocess.run([exe,'-B','-m','c2a.view_ifc',str(path)],input=json.dumps(shapes),
                   text=True,check=True)


def geometry(doc):
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS,True)
    result = []
    for part in doc.by_type('IfcElement'):
        shape = ifcopenshell.geom.create_shape(settings,part)
        geo = shape.geometry
        coords = np.array(geo.verts).reshape(-1,3)
        require(coords.shape[0]>=8 and (np.ptp(coords,axis=0)>0).all(),'empty IFC body')
        result.append((part.Name,coords.tolist(),np.array(geo.faces).reshape(-1,3).tolist()))
    return result


def verify(c,path):
    doc = ifc.open(str(path/'pavilion.ifc'))
    g = grid(c)
    require(g==json.loads((path/'grid.json').read_text()),'grid source changed')
    require(doc.schema=='IFC4' and len(doc.by_type('IfcBuildingStorey'))==1,'IFC structure')
    parts = geometry(doc)
    require(len(doc.by_type('IfcColumn'))==g['axes']*2,'column count')
    require(len(doc.by_type('IfcMember'))==c['fins'],'sunshade count')
    centers = sorted(tuple(np.mean(v,axis=0)[:2]) for name,v,f in parts if name=='Pier')
    expected = [(i*g['pitch']/1000,s*g['span']/2000) for i in range(g['axes']) for s in [-1,1]]
    require(np.allclose(centers,expected,atol=.0001),'pier coordinates')
    require(len(parts)==len(list(components(c,g))),'missing elements')
    return dict(elements=len(parts),piers=len(centers),schema=doc.schema)
