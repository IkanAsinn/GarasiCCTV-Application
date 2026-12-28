"""Kardus untuk isi garasi."""
from lib import *
def carton(x, y, z, w, h, d, ry=0, i=0):
    c = pm('karton%d'%(i%3), (0xa67c4f,0x94693d,0xb58b5d)[i%3], .85, var=.35, scale=5, bump=.05)
    box(w, h, d, c, x, y+h/2, z, .006, rot=(0,ry,0)); t = pm('lakban',0xc9a46c,.35); box(w+.002,.002,.05, t, x,y+h,z, 0, rot=(0,ry,0)); q = xf((x,y+h*.86,z),(0,ry,0)) @ Vector((0,0,d/2+.001)); box(.05,h*.28,.002, t, q.x,q.y,q.z, 0, rot=(0,ry,0))
    if i % 2: q = xf((x,y+h*.4,z),(0,ry,0)) @ Vector((w*.18,0,d/2+.001)); box(w*.34,h*.26,.002, pm('label',0xe9e7e2,.6), q.x,q.y,q.z, 0, rot=(0,ry,0))
