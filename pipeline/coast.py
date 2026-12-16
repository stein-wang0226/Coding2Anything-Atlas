"""Golden passage, an original stylised coastal flight."""
import math
import random
from math import sin, cos, pi
import bpy
from PIL import Image, ImageChops, ImageFilter
from motion import perspective

V, F, C = [], [], []
ink, slate, gold = '182139', '354062', 'ffbc64'


def face(points,color,k=1):
    i = len(V)
    F.append(tuple(range(i,i+len(points))))
    V.extend(points)
    rgb = tuple(k*(v/255)**2.2 for v in bytes.fromhex(color))
    C.extend([(*rgb,1)]*len(points))


def block(x,y,z,w,d,h,color):
    a,b = w/2,d/2
    base = [(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)]
    prism(base,z,z+h,color)


def prism(base,z,top,color,taper=1):
    x,y = (sum(col)/len(base) for col in zip(*base))
    low = [(a,b,z) for a,b in base]
    high = [(x+(a-x)*taper,y+(b-y)*taper,top) for a,b in base]
    face(high,color,1.35)
    face(low,color,.48)
    for i,p in enumerate(low):
        k = .5+max(0,(p[0]-x)*.48+(p[1]-y)*.64)/max(.01,math.hypot(p[0]-x,p[1]-y))
        face([low[i-1],p,high[i],high[i-1]],color,k)


def tower(x,y,z,r,h,color,taper=1,n=16):
    base = [(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n)) for i in range(n)]
    prism(base,z,z+h,color,taper)


def arc(y,r,width,d,color):
    for i in range(35):
        a,b = pi*i/35,pi*(i+1)/35
        pts = [(u*cos(v),3.2+u*sin(v)) for u,v in [(r,a),(r,b),(r+width,b),(r+width,a)]]
        front = [(x,y-d,z) for x,z in pts]
        back = [(x,y+d,z) for x,z in pts]
        face(front,color,random.uniform(.72,1.16))
        face(back,color)
        for j in range(4):
            face([front[j-1],front[j],back[j],back[j-1]],color,.5 if j==1 else .92)


def gate(y):
    arc(y,3.18,.76,.77,slate)
    arc(y,3.08,.12,.82,gold)
    arc(y,3.98,.13,.86,'c08550')
    for side in (-1,1):
        x = side*3.63
        tower(x,y,-.5,.72,3.8,slate,1,12)
        for z,r,h,color in [(0,1,.48,ink),(.48,.89,.12,gold),(2.87,.8,.09,gold),(3,.96,.24,ink)]:
            block(x,y,z,2*r,2*r,h,color)
        for i in range(12):
            a = i*pi/6
            tower(x+.71*cos(a),y+.71*sin(a),.6,.045,2.27,'667090',1,5)
        block(x*.76,y,2.22,.14,.14,.49,'ffdd88')
        block(x*.76,y,2.72,.27,.27,.07,ink)
        block(x*.76,y,2.78,.03,.03,.44,gold)


def horizon():
    stops = [(-80,'ffae77'),(0,'ffa264'),(12,'ffd08d'),(29,'ec8975'),(56,'856691'),(105,'263c72'),(250,'12203e')]
    for (a,c),(b,d) in zip(stops,stops[1:]):
        face([(-340,165,a),(340,165,a),(340,165,b),(-340,165,b)],c)
        C[-2:] = [(*[(v/255)**2.2 for v in bytes.fromhex(d)],1)]*2
    face([(-16+12*cos(i*pi/60),145,15+12*sin(i*pi/60)) for i in range(120)],'fff2bd',1.3)
    for j,(y,color) in enumerate([(105,'cf7870'),(76,'985770'),(57,'583e60')]):
        for i in range(-80,80):
            x = i*1.7
            h = (abs(x+9)*.2+2)*(1.4-j*.37)*(1+.24*sin(x*.32+j)+.09*sin(x*.83))
            tower(x,y+random.random(),-2,6,h+random.random()*1.5,color,.14,7)


def island():
    for i in range(90):
        a = random.uniform(-1,1)
        tower(7+6*a,41+random.uniform(-2,3),-.3,random.uniform(.4,1.6),
              .6+(1-abs(a))*random.uniform(.5,2.4),'39304c',.57,7)
    for i in range(22):
        x = random.choice([4,9])+random.uniform(-1,1)
        tower(x,42,1,.32,random.uniform(1.5,3.7),'272c42',.03,7)
    tower(7,40,1,1.3,5.8,'ffcc99',.59)
    tower(7,40,4.7,1.03,.92,'a33631',.94)
    for z,r,h,col,k in [(6.6,1.19,.22,ink,1),(6.82,.68,1.06,'fff3a9',1),(7.88,1.14,.87,ink,.12),(8.7,.06,.86,ink,.8)]:
        tower(7,40,z,r,h,col,k)
    for i in range(10):
        tower(7+.7*cos(i*pi/5),40+.7*sin(i*pi/5),6.8,.048,1.12,ink)
    for z in [2.8,4,6]:
        block(7,40-(1.32-.095*(z-1)),z,.22,.12,.42,ink)


def coast():
    for side in [-1,1]:
        for i in range(105):
            y = random.uniform(-9,36)
            x = side*random.uniform(6,14)
            h = random.uniform(.45,4.2)*min(1,(36-y)/12)
            tower(x,y,-.3,random.uniform(.5,2),h,'273451',.55,7)
            if i%4==0:
                tower(x,y,h-.4,.53,random.uniform(2,6),'182437',.04,8)


def scenery():
    mesh = bpy.data.meshes.new('Coast')
    mesh.from_pydata(V,[],F)
    col = mesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    col.data.foreach_set('color',[x for rgba in C for x in rgba])
    obj = bpy.data.objects.new('Arcade and sunset',mesh)
    bpy.context.collection.objects.link(obj)
    mat = bpy.data.materials.new('Painted stone')
    mat.use_nodes = True
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    pigment = nodes.new('ShaderNodeVertexColor')
    pigment.layer_name = 'Pigment'
    emit = nodes.new('ShaderNodeEmission')
    link(pigment.outputs[0],emit.inputs[0])
    link(emit.outputs[0],nodes.get('Material Output').inputs[0])
    mesh.materials.append(mat)


def sea():
    bpy.ops.mesh.primitive_plane_add(size=360,location=(0,45,0))
    water = bpy.context.object
    mat = bpy.data.materials.new('Rippled mirror')
    mat.use_nodes = True
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.8
    noise.inputs['Detail'].default_value = 2
    vec = nodes.new('ShaderNodeVectorMath')
    vec.operation = 'MULTIPLY'
    vec.inputs[1].default_value = (.45,2,1)
    link(nodes.new('ShaderNodeNewGeometry').outputs[0],vec.inputs[0])
    link(vec.outputs[0],noise.inputs[0])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = .006
    link(noise.outputs[0],bump.inputs['Height'])
    mirror = nodes.new('ShaderNodeBsdfAnisotropic')
    mirror.inputs['Color'].default_value = (.42,.63,.8,1)
    mirror.inputs['Roughness'].default_value = 0
    link(bump.outputs[0],mirror.inputs['Normal'])
    link(mirror.outputs[0],nodes.get('Material Output').inputs[0])
    water.data.materials.append(mat)


def gulls():
    for i in range(9):
        x,y,z = random.uniform(-6,3),random.uniform(35,42),random.uniform(5.9,7.7)
        w = random.uniform(.16,.32)
        for sign in (-1,1):
            face([(x,y,z),(x+sign*w*.4,y,z+.07),(x+sign*w,y,z+.08),
                  (x+sign*w*.4,y,z+.12),(x,y,z+.03)],ink)


def overlay(im,c,t):
    rgb = im.convert('RGB')
    thumb = rgb.resize((im.width//4,im.height//4))
    bright = thumb.point(lambda x:max(0,x-155))
    haze = bright.filter(ImageFilter.GaussianBlur(11)).resize(im.size)
    lift = ImageChops.add(rgb,haze,scale=1.08)
    shade = Image.radial_gradient('L').resize(im.size).point(lambda x:255-x*.21)
    return Image.composite(lift,Image.new('RGB',im.size,'#11142c'),shade)


def build(c):
    random.seed(c['seed'])
    V.clear()
    F.clear()
    C.clear()
    perspective(c)
    horizon()
    island()
    coast()
    gulls()
    for y in (-5,2,9,16):
        gate(y)
    scenery()
    sea()
    bpy.context.scene.render.film_transparent = False
