import math
from functools import lru_cache
import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from studio import camera, enamel, assign, key, ring


def weights(c):
    scores = np.array(c['scores'])
    e = np.exp(scores-scores.max())
    return e/e.sum()


def orb(x,y,mat,r,name):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=(x,y,0))
    obj = assign(mat,name)
    for i in range(5):
        key(obj,'rotation_euler',(.6*i,.4*i,.7*i),i/4)
    return obj


def path(x,u):
    return (x*(1-u**2),1.02-2.27*(2*u-u*u),-.75)


def stream(x,mat,w):
    curve = bpy.data.curves.new('Flow','CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = .009
    line = curve.splines.new('POLY')
    line.points.add(60)
    for j,p in enumerate(line.points):
        p.co = (*path(x,j/60),1)
    flow = bpy.data.objects.new('Score to value',curve)
    bpy.context.collection.objects.link(flow)
    curve.materials.append(mat)
    for t,d in [(0,.005),(.45,.009),(.57,.008+w*.05),(1,.008+w*.05)]:
        key(curve,'bevel_depth',d,t)
    for i in range(5):
        dot = orb(x,1,mat,.055,'Signal')
        start = [.045,.245,.51,.69,.8][i]
        for j in range(11):
            u = j/10
            t = start+.18*u
            key(dot,'location',path(x,1-u if i<2 else u),t)
            key(dot,'scale',(math.sin(math.pi*u)*(1+w),)*3,t)


def build(c):
    camera(12.8)
    for i,(color,w) in enumerate(zip(c['colors'],weights(c))):
        x = (i-1)*3.84
        mat = enamel(color)
        obj = orb(x,1.02,mat,.49,c['tokens'][i])
        for t,s in [(0,.64),(.16,1),(.47,1),(.59,.58+w),(1,.58+w)]:
            key(obj,'scale',(s,)*3,t)
        ring(x,1.02,.74,.024,mat,.84+i*.22)
        ring(x,1.02,.81,.009,mat,-.64-i*.1)
        stream(x,enamel(color,True),w)
        ring(0,-1.25,.57+i*.07,.018,mat,.75+i*.39)
    core = orb(0,-1.25,enamel(c['colors'][c['query']]),.37,'Query')
    for t,s in [(0,.7),(.18,1),(.7,.86),(.92,1.35),(1,1.35)]:
        key(core,'scale',(s,)*3,t)


@lru_cache
def backdrop(w,h):
    y,x = np.mgrid[0:h,0:w]
    r = ((x/w-.5)*1.6)**2+((y/h-.45)*1.65)**2
    bg = Image.fromarray((np.array([5,10,23])+np.exp(-3*r[:,:,None])*[10,23,37]).astype('uint8'))
    d = ImageDraw.Draw(bg)
    for j in range(120,h-110,24):
        for i in range(16,w,24):
            d.point((i,j),fill='#34465A')
    return bg


@lru_cache
def font(size,bold):
    face = 'Bold' if bold else 'Medium'
    return ImageFont.truetype('/Library/Fonts/Alibaba-PuHuiTi-'+face+'.otf',size)


def labels(im,c,t):
    d = ImageDraw.Draw(im)
    scale = im.width/1280
    def txt(x,y,s,size=24,color='#F2F7FF',anchor='mm',bold=False):
        d.text((x*scale,y*scale),s,font=font(round(size*scale),bold),fill=color,anchor=anchor)
    phase = max(i for i,a in enumerate(c['chapters']) if t>=a[0])
    _,heading,caption = c['chapters'][phase]
    txt(60,63,c['title'],40,anchor='lm',bold=True)
    txt(252,67,'SELF-ATTENTION    /    01 HEAD',17,'#829EBF','lm')
    txt(1220,65,heading,22,'#68DFE7','rm',True)
    txt(60,645,caption,31,anchor='lm',bold=True)
    txt(1220,647,'教学示例  /  模拟数值',17,'#9BAFCA','rm')
    for y in (108,590):
        d.line((60*scale,y*scale,1220*scale,y*scale),'#314358',max(1,round(scale)))
    d.line((60*scale,590*scale,(60+1160*t)*scale,590*scale),'#65E5EF',round(3*scale))
    detail(txt,c,phase)


def detail(txt,c,phase):
    w = weights(c)
    out = w @ c['values']
    for i,color in enumerate(c['colors']):
        x = 256+384*i
        txt(x,145,c['tokens'][i],29,bold=True)
        score = c['scores'][i]
        items = [f'K {i+1}',f's = {score:.1f}',f'{w[i]:.1%}',f'{w[i]:.1%}  ×  {tuple(c["values"][i])}']
        txt(x+[-76,117,76][i],369,items[phase],24,color,bold=True)
    q = c['tokens'][c['query']]
    txt(536,532,f'Q   /   {q}' if phase<3 else 'OUTPUT',22,'#BCB1FF','rm',True)
    desc = ['查询向量','Q · K  /  √d','Σ α = 1',f'({out[0]:.2f},  {out[1]:.2f})']
    txt(744,532,desc[phase],24,'#EDF1FC','lm',True)


def overlay(im,c,t):
    bg = backdrop(*im.size).copy()
    layer = Image.new('RGB',im.size)
    layer.paste(im,mask=im.getchannel('A'))
    glow = layer.resize((im.width//4,im.height//4)).filter(ImageFilter.GaussianBlur(8))
    bg = ImageChops.add(bg,glow.resize(im.size))
    bg.paste(im,mask=im.getchannel('A'))
    labels(bg,c,t)
    return bg
