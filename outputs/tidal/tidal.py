"""Twilight arcade with layered stonework and a working harbour."""
import random
from math import sin, cos, pi
import bpy
import coast
from coast import face, tower, block, ink, gold, arc, overlay


def lantern(x,y,z):
    tower(x,y,z,.16,.36,'ffecad',1,8)
    for i in range(4):
        tower(x+.15*cos(i*pi/2),y+.15*sin(i*pi/2),z,.017,.38,ink)
    tower(x,y,z+.36,.24,.18,'ad6741',.16,8)
    tower(x,y,z-.09,.06,.09,'cc8c42',3,8)
    tower(x,y,z-.21,.018,.13,gold)


def arcade(y):
    for r,w,d,c in [(3.2,.06,.85,ink),(3.32,.04,.88,'d99650'),
                    (3.76,.03,.87,gold),(3.84,.11,.86,ink)]:
        arc(y,r,w,d,c)
    for i in range(17):
        a = (i+.5)*pi/17
        points = [(r*cos(a+v),y-.91,3.2+r*sin(a+v))
                  for r,v in [(3.4,0),(3.55,.025),(3.7,0),(3.55,-.025)]]
        face(points,'e8a15b')
    for side in (-1,1):
        x = side*3.63
        for h in [.72,.82,1.86,2.64,2.76]:
            tower(x,y,h,.78,.045,'ca925d',1,24)
        for h,r in [(.56,.89),(.65,.83),(2.8,.84),(2.92,.91)]:
            tower(x,y,h,r,.08,'222842',1.05,24)
        lantern(side*2.42,y,2.03)
        block(side*2.42,y,2.56,.032,.032,.64,gold)
        block(side*2.92,y,3.16,1.18,.12,.09,'9b6c54')


def harbour():
    for h,r,height,col in [(6.51,1.15,.09,ink),(6.78,1.32,.12,'9a5c46'),
                            (7.35,1.29,.045,ink),(7.54,1.29,.045,ink),(7.84,1.2,.08,gold)]:
        tower(7,40,h,r,height,col,1,32)
    for i in range(24):
        tower(7+1.265*cos(i*pi/12),40+1.265*sin(i*pi/12),6.85,.024,.7,ink)
    for i in range(6):
        x = 3.6+i*1.33
        block(x,37,1.1,1.24,1.7,.85,'ac685d' if i%2 else 'e79865')
        block(x,37,1.94,1.35,1.96,.16,ink)
        for dx in (-.34,.34):
            block(x+dx,36.13,1.41,.22,.08,.32,'ffdf89')
    for i in range(18):
        tower(1+i*.58,35,.06,.05,.76,ink)
    block(6,35,.61,10,.44,.11,'734046')


def sail(x,y,h):
    def sheet(coords,col):
        face([(x+a*h,y,b*h) for a,b in coords],col)
    sheet([(-.48,.11),(.46,.12),(.32,.025),(-.33,.02)],ink)
    sheet([(-.04,.19),(-.04,.95),(-.32,.45),(-.42,.22)],'fff0be')
    sheet([(.04,.17),(.05,.83),(.37,.19)],'e99062')
    sheet([(0,1),(.23,.98),(0,.93)],'c63928')
    tower(x,y,.08,.012*h,h,ink)


def lighting():
    bpy.context.scene.cycles.diffuse_bounces = 0
    mat = bpy.data.materials['Painted stone']
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    attr = next(n for n in nodes if n.type=='VERTEX_COLOR')
    emit = next(n for n in nodes if n.type=='EMISSION')
    bsdf = nodes.new('ShaderNodeBsdfDiffuse')
    link(attr.outputs[0],bsdf.inputs[0])
    mix = nodes.new('ShaderNodeAddShader')
    link(emit.outputs[0],mix.inputs[0])
    link(bsdf.outputs[0],mix.inputs[1])
    link(mix.outputs[0],nodes.get('Material Output').inputs[0])
    mat.cycles.emission_sampling = 'NONE'
    bpy.ops.object.light_add(type='SUN',rotation=(1.07,-.6,-.28))
    sun = bpy.context.object.data
    sun.energy = 2.4
    sun.color = (1,.57,.29)
    sun.angle = .022
    sun.specular_factor = 0


def ripple():
    mat = bpy.data.materials['Rippled mirror']
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    noise = next(n for n in nodes if n.type=='TEX_NOISE')
    shift = nodes.new('ShaderNodeVectorMath')
    shift.operation = 'ADD'
    link(noise.inputs[0].links[0].from_socket,shift.inputs[0])
    link(shift.outputs[0],noise.inputs[0])
    for frame,x in [(1,0),(bpy.context.scene.frame_end,1.25)]:
        shift.inputs[1].default_value = (x,x*.62,0)
        shift.inputs[1].keyframe_insert('default_value',frame=frame)
    bump = next(n for n in nodes if n.type=='BUMP')
    bump.inputs['Distance'].default_value = .0042


def build(c):
    random.seed(c['seed'])
    for buf in (coast.V,coast.C,coast.F):
        buf.clear()
    coast.perspective(c)
    coast.horizon()
    coast.island()
    coast.coast()
    coast.gulls()
    for y in (-5,2,9,16):
        coast.gate(y)
        arcade(y)
    harbour()
    sail(-4,39,2.85)
    sail(-8,46,1.8)
    coast.scenery()
    coast.sea()
    lighting()
    ripple()
    bpy.context.scene.render.film_transparent = False
