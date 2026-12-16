import math
import ezdxf
from ezdxf import zoom
from ezdxf.addons.drawing import Frontend, RenderContext, layout, svg
from .worker import require


def rect(m,x,y,w,h,layer):
    pts = [(x-w/2,y),(x+w/2,y),(x+w/2,y+h),(x-w/2,y+h)]
    m.add_lwpolyline(pts,close=True,dxfattribs={'layer':layer})


def note(m,point,text,height=320):
    m.add_text(text,height=height,dxfattribs={'layer':'NOTES'}).set_placement(point)


def dimension(m,left,right,y):
    m.add_linear_dim(base=(0,y-1120),p1=(left,y),p2=(right,y),dxfattribs={'layer':'DIM'},
        override={'dimtxt':260,'dimasz':170,'dimdec':0,'dimgap':90,'dimlfac':1}).render()


def elevation(c,m):
    r = c['span']/2-c['ring']
    z = c['rise']
    for radius in [r-120,r,r+2*c['ring'],r+2*c['ring']+95]:
        m.add_arc((0,z),radius,0,180,dxfattribs={'layer':'MASONRY'})
    for i in range(c['segments']+1):
        a = math.pi*i/c['segments']
        pts = [(k*math.cos(a),z+k*math.sin(a)) for k in [r,r+2*c['ring']]]
        m.add_line(*pts,dxfattribs={'layer':'JOINTS'})
    for x in [-c['span']/2,c['span']/2]:
        rect(m,x,0,1450,z,'MASONRY')
        rect(m,x,0,1880,430,'TRIM')
        rect(m,x,z-300,1850,300,'TRIM')
        for dx in range(-500,600,250):
            m.add_line((x+dx,430),(x+dx,z-300),dxfattribs={'layer':'JOINTS'})
    dimension(m,-c['span']/2,c['span']/2,0)
    note(m,(-4500,z+r+1800),'01   FRONT ELEVATION')


def plan(c,m):
    x = 8200
    length = c['pitch']*(c['axes']-1)
    rect(m,x+length/2,-700,length+1800,c['span']+1400,'TRIM')
    for i in range(c['axes']):
        xc = x+i*c['pitch']
        m.add_line((xc,-900),(xc,c['span']+900),dxfattribs={'layer':'JOINTS'})
        for y in [0,c['span']]:
            rect(m,xc,y-600,1200,1200,'PIERS')
    dimension(m,x,x+length,-700)
    note(m,(x-900,c['span']+1340),'02   COLUMN GRID     /     CONCEPT     /     mm')


def render(doc,path):
    backend = svg.SVGBackend()
    Frontend(RenderContext(doc),backend).draw_layout(doc.modelspace())
    sheet = layout.Page(420,165,margins=layout.Margins.all(12))
    (path/'arcade.svg').write_text(backend.get_string(sheet))


def build(c,path):
    doc = ezdxf.new('R2010',setup=True)
    doc.units = 4
    for label,color in [('TRIM',3),('MASONRY',7),('PIERS',4),('JOINTS',8),('DIM',2),('NOTES',7)]:
        doc.layers.add(label,color=color)
    m = doc.modelspace()
    elevation(c,m)
    plan(c,m)
    zoom.extents(m,factor=1.1)
    doc.saveas(path/'arcade.dxf')
    render(ezdxf.readfile(path/'arcade.dxf'),path)


def verify(c,path):
    doc = ezdxf.readfile(path/'arcade.dxf')
    require(not doc.audit().has_errors and doc.units==4,'invalid DXF or units')
    m = doc.modelspace()
    dims = sorted(d.get_measurement() for d in m.query('DIMENSION'))
    expected = sorted([c['span'],c['pitch']*(c['axes']-1)])
    require(dims==expected,'dimension mismatch')
    labels = [e.dxf.text for d in m.query('DIMENSION') for e in d.virtual_entities()
              if e.dxftype() in {'TEXT','MTEXT'}]
    require(sorted(labels)==sorted(str(int(n)) for n in expected),'displayed dimension mismatch')
    piers = m.query('LWPOLYLINE[layer=="PIERS"]')
    require(len(piers)==2*c['axes'] and len(m.query('ARC'))==4,'geometry')
    centers = [tuple(sum(row[i] for row in p)/len(p) for i in [0,1]) for p in piers]
    require(sorted(centers)==[(8200+i*c['pitch'],y) for i in range(c['axes']) for y in [0,c['span']]],'grid')
    return dict(entities=len(m),dimensions_mm=dims,piers=len(piers))
