"""Produce a schematic CAD elevation in unitless scene coordinates with ezdxf 1.4.5."""
from math import cos, sin, pi
from pathlib import Path
import ezdxf
from ezdxf import zoom

target = Path(__file__).with_suffix('.dxf')


def column(m, x):
    bands = [(0,1,.48),(.48,.89,.12),(.6,.72,2.27),(2.87,.8,.09),(3,.96,.24)]
    for z,r,h in bands:
        corners = [(x-r,z),(x+r,z),(x+r,z+h),(x-r,z+h)]
        m.add_lwpolyline(corners,close=True,dxfattribs={'layer':'PIERS'})
    for i in range(-2,3):
        m.add_line((x+i*.24,.6),(x+i*.24,2.87),dxfattribs={'layer':'FLUTES'})


def arch(m):
    for r in (3.08,3.18,3.2,3.94,3.98,4.11):
        m.add_arc((0,3.2),r,0,180,dxfattribs={'layer':'ARCH'})
    for i in range(36):
        a = pi*i/35
        endpoints = [(r*cos(a),3.2+r*sin(a)) for r in (3.2,3.94)]
        m.add_line(*endpoints,dxfattribs={'layer':'JOINTS'})


def main():
    doc = ezdxf.new('R2010',setup=True)
    doc.units = 0
    for name,aci in [('ARCH',3),('JOINTS',8),('PIERS',7),('FLUTES',8),('DIM',2)]:
        doc.layers.add(name,color=aci)
    m = doc.modelspace()
    arch(m)
    for x in [-3.63,3.63]:
        column(m,x)
    dim = m.add_linear_dim(base=(0,-.65),p1=(-3.63,0),p2=(3.63,0),
            dxfattribs={'layer':'DIM'}, override={'dimtxt':.2,'dimasz':.13,'dimdec':2})
    dim.render()
    zoom.extents(m, factor=1.15)
    doc.saveas(target)
    saved = ezdxf.readfile(target)
    assert not saved.audit().has_errors
    assert len(saved.modelspace().query('ARC')) == 6
    print(len(saved.modelspace()),saved.modelspace().query('DIMENSION')[0].get_measurement())


if __name__ == '__main__':
    main()
