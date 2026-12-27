"""State Street two-level retail.
MEASURED west ledge, upper roof fall, measured ground ring.
FOUND https://www.openstreetmap.org/way/55385306 confirms retail and floors.
INFERRED shared north and south walls. MADE UP shopfront, blank board and hardware.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_street_boxes_05_ma_106410_897109 import (
    Mesh, roof, slope, flat, wall, np, math, CREAM, INK, sign, width)

NAME = 'cloud_street_boxes_05_osm_55385306'
IDS = ['osm-55385306']

BRICK = '#9d5442'
GREEN = '#24504d'


def build(b,lod,m,pieces):
    r=np.array(b['ring'])
    p=r[1]+.095*(r[2]-r[1])
    q=r[5]+.074*(r[4]-r[5])
    upper=[q,p,*r[2:5]]
    roof(m,upper,[np.array([-.038,.002,7.88])],7.32,'#837b6d','#dad7ce','roof_membrane')
    roof(m,[r[0],r[1],p,q,r[5]],[flat(4.26)],4.08,CREAM,'#b5aea1','roof_membrane')
    for a,c in [(r[1],p),(q,r[5]),(r[5],r[0])]:
        wall(m,lod,a,c,4.08,0,[],'brick',BRICK,CREAM,INK)
    for j,(a,c) in enumerate(zip(upper,np.roll(upper,-1,axis=0))):
        if j==0:
            f=Mesh()
            wall(f,lod,a,c,7.32,4,[(4.91,6.98)],'brick',BRICK,CREAM,GREEN,span=.58,panes=3)
            # Only the upper part of this plane is exposed.
            f.f=[face for face in f.f if max(f.v[k][2] for k in face[0])>4.1]
            f.v=[(x,y,max(z,4.19)) for x,y,z in f.v]
            m.add(f)
        elif j==3:
            wall(m,lod,a,c,7.32,4,[(1.05,2.88),(4.87,6.83)],'block','#967869',CREAM,INK,2)
        else:
            wall(m,lod,a,c,7.32,0,[],'brick',BRICK,CREAM,INK)
        dx,dy=c-a
        length=math.hypot(dx,dy)
        # Low metal coping following the deck's drainage slope.
        f=Mesh()
        for Y in (0,.17):
            z,t=[7.88-.038*x+.002*y for x,y in (a,c)]
            f.poly([(.08,Y,z-.02),(length-.08,Y,t-.02),(length-.08,Y,t+.33),(.08,Y,z+.33)][::1 if not Y else -1],'metal','#807c74')
        f.poly([(.08,0,z+.33),(length-.08,0,t+.33),(length-.08,.17,t+.33),(.08,.17,z+.33)],'metal',CREAM)
        m.add(f,(*a,0),math.atan2(dy,dx))
    # Pair of wide display windows under a single cloth hood.
    f=Mesh()
    dx,dy=r[1]-r[0]
    L=math.hypot(dx,dy)
    wall(f,lod,(0,0),(L,0),3.26,3,[(.36,3.08)],'brick',BRICK,CREAM,GREEN,1,shop=True,
         canopy='#99542c',entry=GREEN,span=.89,panes=3)
    f.box(.18,L-.18,.022,.14,3.26,4.03,'wood',GREEN,skip='bd')
    for x,X in [(0,.18),(L-.18,L)]:
        f.poly([(x,0,3.26),(X,0,3.26),(X,0,4.08),(x,0,4.08)],'brick',BRICK)
    f.box(.18,L-.18,0,.15,4.03,4.08,'stone',CREAM,skip='b')
    if not lod:
        for z in (3.33,3.94):
            f.box(.3,L-.3,.007,.024,z,z+.027,'paint','#c8af74')
    m.add(f,(*r[0],0),math.atan2(dy,dx))
    for x,y in [(-6.2,.84),(1.7,-.32),(6.08,.07)]:
        z=7.88-.038*x
        m.tube((x,y,z-.07),(x,y,z+.44),.14,n=8,slot='metal',color=INK)
        m.tube((x,y,z+.42),(x,y,z+.54),.23,.13,n=8,slot='metal',color='#a6a59f')
