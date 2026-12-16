import math
from PIL import Image, ImageFilter, ImageChops
from studio import camera, enamel, ring, key


def build(c):
    camera(8.6)
    mats = [enamel(s) for s in c['colors']]
    for i in range(c['rings']):
        obj = ring(0,0,.44+i*.165,.052,mats[i%len(mats)],0)
        for step in range(9):
            a = step*math.pi/4
            key(obj,'rotation_euler',(.9+a,i*.26,a+i*.22),step/8)


def overlay(im,c,t):
    bg = Image.new('RGB',im.size,'#0A0C1A')
    bg.paste(im,mask=im.getchannel('A'))
    return ImageChops.add(bg,bg.filter(ImageFilter.GaussianBlur(16)),scale=1.15)
