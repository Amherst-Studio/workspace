"""Shared by the cloud_amherst_college_*.py buildings (not a landmark itself). The roof and wall tools are the ones of the
batch before this one; here are only additions for larger college buildings: rows of windows on several floors, square
piers for arcades, chimneys for a power house, and roofs with a curved end."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME,IDS='cloud_amherst_college_common',[]

def rows(X,floors,w=1.05,h=1.6,up=.8,**k):
    """Windows at every x on every floor. floors: heights of the floors, or (floor, window height, sill height)."""
    o=[]
    for f_ in floors:
        z,h_,s_=f_ if isinstance(f_,tuple) else (f_,h,up)
        o+=[W(x,w,z+s_,z+s_+h_,**k) for x in X]
    return o

def free(ops,*spans):
    """Drop openings that touch one of the (x0, x1, z0, z1) boxes: room for a door or a lower roof."""
    return [o for o in ops if not any(o['x0']<b and o['x1']>a and o['z0']<d and o['z1']>c for a,b,c,d in spans)]

def fit(ops,top,gap=.3,least=.6):
    """Shorten openings that would reach above the wall top (a number or a profile); drop those that become too small."""
    out=[]
    for o in ops:
        t=top if isinstance(top,(int,float)) else min(at(top,o['x0']),at(top,o['x1'],False))
        o=dict(o,z1=min(o['z1'],t-gap))
        if o['z1']-o['z0']>=least:out.append(o)
    return out

def round_end(cu,cv,r,a0,a1,n=12):
    """Points of an arc, degrees, counter-clockwise."""
    return [(cu+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cv+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

def clip(zones,bodies,over=.35):
    """Cut each roof to the zones it belongs to plus an even overhang, so that it does not hang over a corner of the yard."""
    for b in bodies:
        own=shp.union_all([z['poly'] for z in zones if b in z['o'].get('bodies',[])])
        b.poly=b.poly.intersection(own.buffer(over,join_style=2,mitre_limit=3))

def between(L,n,margin,every=2):
    """x of every second pier between n equal bays, for downspouts that keep clear of the windows."""
    return [margin+(L-2*margin)*i/n for i in range(1,n,every)]

def belt(f,ops,x0,x1,z0,z1,d,color,slot='stone'):
    """Horizontal band that stops at openings which cross its height."""
    x=x0
    for a,b in sorted((o['x0'],o['x1']) for o in ops if o['z0']<z1+.05 and o['z1']>z0-.05)+[(x1,x1)]:
        if a-x>.05:bx(f,x,a,0,d,z0,z1,color,slot)
        x=max(x,b)

def panel(f,x0,x1,z0,z1,color,w=.14,d=.05,slot='brick',keep=None):
    """Raised frame that makes a blind panel on a wall without windows, with a stone keystone block if a colour is given."""
    bx(f,x0,x0+w,0,d,z0,z1,color,slot,'b');bx(f,x1-w,x1,0,d,z0,z1,color,slot,'b')
    bx(f,x0+w,x1-w,0,d,z0,z0+w,color,slot,'b');bx(f,x0+w,x1-w,0,d,z1-w,z1,color,slot,'b')
    if keep:c=(x0+x1)/2;bx(f,c-.16,c+.16,0,d+.04,z1-.36,z1+.05,keep,'stone')
