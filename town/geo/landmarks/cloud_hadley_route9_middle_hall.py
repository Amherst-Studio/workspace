"""Flat-looking metal-roofed hall with a gabled wing behind Route 9, Hadley (ma-112487_900824). LOOKS UNPROVEN.

MEASURED  2015 laser scan: hall 20 x 22 m with a single-pitch roof from 5.15 m (west) to 6.0 m (east); gabled wing with its
          ridge at 7.15 m and eaves near 4.5 m; low flat part on the north (3.6 m); lean-to porch on the wing's east end;
          shallow pent roof on the wing's south side. 2025 MassGIS aerial picture: pale ribbed metal on the hall, dark
          shingles on the wing.
FOUND     State parcel data: a mixed house-and-business parcel. No picture of this building was found, and which business
          uses it was not settled, so it carries no name or sign.
INFERRED  The entrance side (south and east, where the cars stand).
MADE UP   All wall materials and colours, every door and window, gutters, roof vents.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
from mesh import Mesh
from old_campus_common import q,bx
from cloud_hadley_route9_middle_safety import gwall

NAME='cloud_hadley_route9_middle_hall';IDS=['ma-112487_900824']
HALL='#c9c7bd';SIDING='#d6d3c9';TRIM='#e6e4dc';FR='#4a4c4d';GL=('#2f3d44','#394a52','#29373e');METAL='#d6d6d0';DARK='#606266';CONC='#a5a39c'
FOOT=-1.3
def hz(u):return 5.15+(u+13.5)*.043

def opening(f,x,w,z0,z1,lod,door=False):
    x0,x1=x-w/2,x+w/2
    if lod:q(f,x0,x1,z0,z1,.02,GL[0],'glass');return
    q(f,x0,x1,z0,z1,-.08,GL[1],'glass')
    for a in (x0,x1,x):
        a=min(max(a,x0+.035),x1-.035);bx(f,a-.035,a+.035,-.08,.035,z0+.07,z1-.07,FR,'metal','bdu')
    bx(f,x0,x1,-.08,.04,z1-.07,z1,FR,'metal','b');bx(f,x0,x1,-.08,.04,z0,z0+.07,FR,'metal','b')
    bx(f,x0-.07,x1+.07,0,.06,z1,z1+.1,TRIM,'paint','b')
    if not door:bx(f,x0-.07,x1+.07,0,.08,z0-.07,z0,TRIM,'paint','b')
    else:bx(f,x+.08,x+.13,-.03,.02,.9,1.25,'#8f9192','metal','b')
    for a in (x0,x1):
        P=[(a,0,z0),(a,.08,z0),(a,.08,z1),(a,0,z1)];f.poly(P if a<x else P[::-1],'paint',TRIM)

def wall(m,p0,p1,za,zb,color,slot,lod,wins=(),doors=(),big=()):
    """za,zb: top height at p0 and p1. wins (x,w,z0,z1); doors (x,w,h); big: ribbed roll-up doors (x,w,h)."""
    f=Mesh();L=math.dist(p0,p1)
    holes=[(x-w/2,x+w/2,z0,z1) for x,w,z0,z1 in wins]+[(x-w/2,x+w/2,0,h) for x,w,h in doors]+[(x-w/2,x+w/2,0,h) for x,w,h in big]
    gwall(f,[(0,FOOT),(L,FOOT),(L,zb),(0,za)],color,holes,slot)
    for x,w,z0,z1 in wins:opening(f,x,w,z0,z1,lod)
    for x,w,h in doors:opening(f,x,w,0,h,lod,True)
    for x,w,h in big:
        if lod:q(f,x-w/2,x+w/2,0,h,.02,'#9a9c98','metal');continue
        q(f,x-w/2,x+w/2,0,h,-.1,'#a9aba6','metal')
        for i in range(1,int(h/.45)):q(f,x-w/2+.05,x+w/2-.05,i*.45,i*.45+.03,-.09,'#83857f','metal')
        for a in (x-w/2,x+w/2):
            P=[(a,0,0),(a,.1,0),(a,.1,h),(a,0,h)];f.poly(P if a<x else P[::-1],'metal',FR)
        f.poly([(x-w/2,.1,h),(x+w/2,.1,h),(x+w/2,0,h),(x-w/2,0,h)],'metal',FR)
        bx(f,x-w/2-.1,x+w/2+.1,0,.06,h,h+.14,FR,'metal','b')
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))

def slab(m,pts,color,slot,lod,th=.14,rim=TRIM):
    """Roof sheet: pts anticlockwise seen from above."""
    m.poly(pts,slot,color)
    low=[(x,y,z-th) for x,y,z in pts];m.poly(low[::-1],'paint','#b9b7ae')
    for i in range(len(pts)):
        j=(i+1)%len(pts);m.poly([low[i],low[j],pts[j],pts[i]],'metal',rim)

def draw(m,lod):
    # hall
    W,E,S,N=-13.9,6.2,-10.0,12.2;za,zb=hz(W),hz(E)
    wall(m,(W,S),(E,S),za,zb,HALL,'metal_panel',lod,wins=((5.0,1.8,1.0,2.4),(13.0,1.8,1.0,2.4)))
    wall(m,(E,S),(E,N),zb,zb,HALL,'metal_panel',lod,doors=((12.0,1.0,2.2),),big=((17.6,3.6,3.6),),wins=((13.8,1.2,1.0,2.3),))
    wall(m,(E,N),(W,N),zb,za,HALL,'metal_panel',lod)
    wall(m,(W,N),(W,S),za,za,HALL,'metal_panel',lod,doors=((11.0,1.0,2.2),))
    o=.22
    slab(m,[(W-o,S-o,hz(W-o)+.06),(E+o,S-o,hz(E+o)+.06),(E+o,N+o,hz(E+o)+.06),(W-o,N+o,hz(W-o)+.06)],METAL,'roof_seam',lod)
    if not lod:
        y=S+.3
        while y<N:                                                       # ribs run with the fall
            m.tube((W-o+.05,y,hz(W-o)+.085),(E+o-.05,y,hz(E+o)+.085),.022,n=4,slot='metal',color='#c6c7c1',caps=False);y+=.9
    # low part on the north
    wall(m,(1.4,N),(1.4,16.0),3.5,3.5,HALL,'metal_panel',lod,doors=((2.0,.95,2.15),))
    wall(m,(1.4,16.0),(-10.7,16.0),3.5,3.5,HALL,'metal_panel',lod)
    wall(m,(-10.7,16.0),(-10.7,N),3.5,3.5,HALL,'metal_panel',lod)
    slab(m,[(-10.85,N,3.66),(1.55,N,3.66),(1.55,16.15,3.62),(-10.85,16.15,3.62)],'#d2d2cd','roof_membrane',lod)
    # gabled wing
    a,b,s,n=E,20.4,-10.0,-.5;ry,rz=-5.1,7.15;es,en=4.6,4.5
    wall(m,(a,s),(b,s),es,es,SIDING,'clapboard',lod,wins=((2.2,1.5,.9,2.4),(6.4,1.5,.9,2.4),(12.4,1.2,1.0,2.4)),doors=((9.6,1.0,2.2),))
    f=Mesh();L=n-s;rx=ry-s
    holes=[(rx-.55,rx+.55,0,2.25),(1.0,2.6,.9,2.35),(L-2.6,L-1.0,.9,2.35),(rx-.55,rx+.55,3.6,4.8)]
    gwall(f,[(0,FOOT),(L,FOOT),(L,en),(rx,rz-.05),(0,es)],SIDING,holes,'clapboard')
    opening(f,rx,1.1,0,2.25,lod,True);opening(f,1.8,1.6,.9,2.35,lod);opening(f,L-1.8,1.6,.9,2.35,lod);opening(f,rx,1.1,3.6,4.8,lod)
    m.add(f,at=(b,s,0),yaw=math.pi/2)
    wall(m,(b,n),(a,n),en,en,SIDING,'clapboard',lod,wins=((3.0,1.2,1.0,2.4),(9.0,1.2,1.0,2.4)))
    x0,x1=5.6,b+.3
    slab(m,[(x0,s-.3,es-.02),(x1,s-.3,es-.02),(x1,ry,rz),(x0,ry,rz)],DARK,'roof_asphalt',lod)
    slab(m,[(x0,ry,rz),(x1,ry,rz),(x1,n+.25,en-.02),(x0,n+.25,en-.02)],DARK,'roof_asphalt',lod)
    m.poly([(x0,n,en-.15),(x0,s,es-.15),(x0,ry,rz-.15)],'clapboard',SIDING)       # west gable above the hall
    # porch on the east end
    slab(m,[(b,s,3.2),(22.15,s,2.6),(22.15,n,2.6),(b,n,3.2)],DARK,'roof_asphalt',lod)
    m.box(b,22.1,s,n,FOOT,.06,'concrete',CONC,'d')
    for y in (s+.15,ry-1.1,ry+1.1,n-.15):m.box(21.9,22.04,y-.07,y+.07,.06,2.5,'paint',TRIM,'d' if lod else '')
    # pent roof over the south windows
    slab(m,[(6.4,-10.95,3.8),(15.4,-10.95,3.8),(15.4,s,4.1),(6.4,s,4.1)],DARK,'roof_asphalt',lod)
    if not lod:
        for x in (6.6,15.2):m.tube((x,-10.85,.0),(x,-10.85,3.66),.06,n=6,slot='paint',color=TRIM,caps=False)
        for x,y in ((9,-3),(12,-3),(14.5,-7),(17,-7.3)):
            z=rz-(rz-(en if y>ry else es))*abs(y-ry)/abs((n if y>ry else s)-ry)
            m.box(x-.25,x+.25,y-.18,y+.18,z-.05,z+.22,'metal','#c9cbc8','d')
        m.tube((E+.12,11.6,.05),(E+.12,11.6,hz(E)-.15),.05,n=6,slot='metal',color=TRIM,caps=False)

def build(b,lod,m,pieces):
    f=Mesh();draw(f,lod);m.add(f,yaw=math.radians(4.57))
