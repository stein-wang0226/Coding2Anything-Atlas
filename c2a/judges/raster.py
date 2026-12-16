"""Render a millimetre-based DXF drawing preview at a fixed inspection scale."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import resvg_py


def raster(file):
    data = file.read_text()
    root = ET.fromstring(data)
    width,height = [float(root.get(k).removesuffix('mm')) for k in ('width','height')]
    for attr,px in [('width',1000),('height',round(1000*height/width))]:
        data = re.sub(rf'\b{attr}="[^"]+mm"',f'{attr}="{px}"',data,count=1)
    return resvg_py.svg_to_bytes(svg_string=data)


if __name__=='__main__':
    sys.stdout.buffer.write(raster(Path(sys.argv[1])))
