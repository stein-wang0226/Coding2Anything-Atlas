"""Render tessellated IFC bodies without having to load IFC extensions in Blender."""
import sys
import json
from pathlib import Path
import bpy
from .studio import material,studio,export


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    colors = dict(Pier=(.17,.26,.25),Cross=(.21,.28,.26),Edge=(.12,.20,.20),
                  Shade=(.91,.83,.65),Plinth=(.74,.69,.59),Step=(.55,.47,.37),Fin=(.52,.235,.095))
    mats = {k:material(k,v) for k,v in colors.items()}
    parts = json.load(sys.stdin)
    for name,coords,faces in parts:
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(coords,[],faces)
        ob = bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(ob)
        mesh.materials.append(mats[name])
        edge = ob.modifiers.new('Soft edges','BEVEL')
        edge.width = .022
        edge.segments = 3
    x = max(v[0] for name,coords,f in parts if name=='Pier' for v in coords)-.22
    studio((x/2,0,2),max(29,x*1.52),(.91,-1.3,.91))
    export(Path(sys.argv[1]),'pavilion')


if __name__=='__main__':
    main()
