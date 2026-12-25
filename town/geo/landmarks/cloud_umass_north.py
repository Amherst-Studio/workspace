"""Helpers of the umass-north batch. Coordinates and wall frames as in old_campus_common.py (x along the wall, y out is negative, z up)."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_outer import *

def rot(a,pts):
    """Points of a frame turned by a degrees, in the building frame."""
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return [(x*c-y*s,x*s+y*c) for x,y in pts]
def into(a,u,v):
    """Building point (u,v) in a frame turned by a degrees."""
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return u*c+v*s,-u*s+v*c

def tidy(Z):
    """Take hair-thin spikes off the polygons that tile() returns."""
    for z in Z:z['poly']=S.geometry.polygon.orient(max(parts(z['poly'].buffer(-.01,join_style=2).buffer(.01,join_style=2)),key=lambda p:p.area).simplify(.004))
    return Z

def prism(m,P,z0,z1,slot,color,under=False):
    """Upright block on a counter-clockwise outline; under=True adds the underside."""
    for a,c in zip(P,P[1:]+P[:1]):m.poly([(*a,z0),(*c,z0),(*c,z1),(*a,z1)],slot,color)
    m.poly([(*p,z1) for p in P],slot,color)
    if under:m.poly([(*p,z0) for p in P[::-1]],slot,color)

def band(f,L,ops,z0,z1,d,c,slot='concrete',skip='b',inset=0):
    """Horizontal band on a wall that stops at the openings it meets."""
    a,e=getattr(f,'ends',(0,L));a,e=a+inset,e-inset              # inset: stop at the piers on the corners
    for x0,x1 in sorted((w['x0'],w['x1']) for w in ops if w['z0']<z1 and w['z1']>z0)+[(e,e)]:
        if x0-a>.05:bx(f,a,x0,0,d,z0,z1,c,slot,skip)
        a=max(a,x1)

def inner(f,L,d):
    """Ends of a wall for a part that stands d metres out: at an inside corner it stops clear of the one on the next wall."""
    a,e=getattr(f,'ends',(0,L));return (d+.012 if a>0 else 0),(L-d-.012 if e<L else L)

def fascia(f,L,z0,z1,d,c,slot='concrete',skip='b'):
    a,e=inner(f,L,d)
    if e-a>.1:bx(f,a,e,0,d,z0,z1,c,slot,skip)

def ribs(f,L,xs,w,z0,z1,d,c,slot='brick',skip='bd'):
    """Upright piers at xs, cut to the wall's ends."""
    a,e=inner(f,L,d)
    for x in xs:
        x0,x1=max(a,x-w/2),min(e,x+w/2)
        if x1-x0>.08:bx(f,x0,x1,0,d,z0,z1,c,slot,skip)

def frame_panel(f,x,w,z0,z1,c,fill=None,d=.08,t=.14,slot='brick'):
    """Raised brick frame round a panel: relief for a stretch of wall without windows."""
    for a,b,p,r in ((x-w/2,x+w/2,z1-t,z1),(x-w/2,x+w/2,z0,z0+t),(x-w/2,x-w/2+t,z0+t,z1-t),(x+w/2-t,x+w/2,z0+t,z1-t)):bx(f,a,b,0,d,p,r,c,slot,'b')
    if fill:q(f,x-w/2+t,x+w/2-t,z0+t,z1-t,.012,fill,slot)

def spout(f,x,z0,z1,color='#7f8484'):
    """Downspout with its head box and straps."""
    f.tube((x,-.09,z0),(x,-.09,z1-.3),.055,n=6,slot='metal',color=color,caps=False);bx(f,x-.14,x+.14,0,.2,z1-.32,z1,color,'metal','b')
    for k in range(1,int((z1-z0)/3)+1):bx(f,x-.09,x+.09,0,.05,z0+k*3-.03,z0+k*3+.03,color,'metal','b')

def hood(f,x,w,z,d=1.4,color='#8a8f90',rods=True):
    """Flat metal hood over a door, hung on two rods."""
    bx(f,x-w/2,x+w/2,0,d,z,z+.18,color,'metal','b')
    if rods:
        for s in (-1,1):f.tube((x+s*(w/2-.15),-.02,z+1.0),(x+s*(w/2-.15),-d+.15,z+.18),.02,n=4,slot='metal',color=color,caps=False)

def doorway(ops,extra,x,w,zg,h=2.45,frame='#4b5356',leaf='#3d484c',lod=0,slab='#c4bfb3',cover=1.4,hoodcolor='#8a8f90',glass=None,step=.5):
    """Put a door into ops (clearing what is in its way) with its slab, lamp and hood."""
    ops[:]=[k for k in ops if k['x1']<x-w/2-.12 or k['x0']>x+w/2+.12 or k['z0']>zg+h+.35 or k['z1']<zg-.3]
    ops.append(W(x,w,zg,zg+h,door=True,head=None,frame=frame,leaf=leaf,depth=.28))
    if lod:return
    def e(f,L):
        lamp(f,x+w/2+.4,zg+1.95);bx(f,x-w/2-.3,x+w/2+.3,0,1.5,zg-step,zg-.02,slab,'concrete','bd')
        if cover:hood(f,x,w+.8,zg+h+.12,cover,hoodcolor)
    extra.append(e)
