"""Crafts Avenue double storefront.
MEASURED 2024 falling deck, rear unit and masonry ring.
FOUND https://joiabeauty.com/ and https://www.openstreetmap.org/way/55280795
INFERRED two levels and north party wall. MADE UP materials, openings, offsets and hood.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_street_boxes_05_ma_106410_897109 import (
    Mesh, roof, slope, flat, wall, np, math, CREAM, INK, sign, width)

NAME = 'cloud_street_boxes_05_osm_55280795'
IDS = ['osm-55280795']


BRICK = '#8e493a'
PLUM = '#572e40'
TEAL = '#274747'
STONE = '#c9bfa7'


def build(b,lod,m,pieces):
    r=np.array(b['ring'])
    roof(m,r,[np.array([-.087,.007,8.873])],8.13,BRICK,'#bab9b0','roof_membrane')
    m.f=[(idx,'brick' if mat=='paint' else mat,col,sm) for idx,mat,col,sm in m.f]
    wall(m,lod,r[0],r[1],8.13,0,[],'brick',BRICK,STONE,INK)
    wall(m,lod,r[2],r[3],8.13,4,[(1.43,3.2),(5.07,7.24)],'brick','#804236',STONE,INK,3)
    wall(m,lod,r[3],r[0],8.13,3,[(1.07,2.94),(5.18,7.1)],'block','#a7806b',STONE,INK,1)
    f=Mesh()
    dx,dy=r[2]-r[1]
    L=math.hypot(dx,dy)
    split=L*.426
    for x,X,col,door in [(0,split,PLUM,2),(split,L,TEAL,0)]:
        wall(f,lod,(x,0),(X,0),3.37,3,[(.47,3.23)],'wood',col,STONE,
             CREAM if not x else TEAL,door,shop=True,entry=col,
             canopy='#355c57' if x else None,span=.87,panes=4 if not x else 2)
        # Recessed sign frieze separates the displays from the upper windows.
        f.box(x+.11,X-.11,.074,.21,3.37,4.21,'wood',col,skip='bd')
        for a,c in [(x,x+.11),(X-.11,X)]:
            f.poly([(a,0,3.37),(c,0,3.37),(c,0,4.21),(a,0,4.21)],'brick',BRICK)
        if not x:
            sign(f,'JOIA BEAUTY',X/2,.07,3.55,.43,depth=.032,color='#f2daba',style='serif',lod=lod)
        if not lod:
            for z in (3.42,4.12):
                f.box(x+.13,X-.13,.022,.075,z,z+.031,'metal','#b39669')
            for j in (0,1) if not x else (1,2):
                center=x+(j+.5)*(X-x)/3
                for z in (.94,1.38,2.59):
                    f.box(center-.39*(X-x)/3,center+.39*(X-x)/3,.05,.093,z,z+.032,'wood',CREAM if not x else TEAL)
    upper=Mesh()
    wall(upper,lod,(0,0),(L,0),8.13,6,[(5.05,7.49)],'brick',BRICK,STONE,'#d1cab9',span=.566,panes=2)
    upper.f=[face for face in upper.f if max(upper.v[k][2] for k in face[0])>4.2]
    upper.v=[(u,v,max(h,4.21)) for u,v,h in upper.v]
    f.add(upper)
    f.box(.14,L-.16,.072,.22,9.52,9.99,'stone',STONE,skip='d')
    f.box(.13,L-.15,.008,.25,9.99,10.09,'stone',STONE)
    if not lod:
        for j in range(36):
            u=.23+j*(L-.64)/35
            f.box(u,u+.117,.013,.146,9.86,9.99,'stone','#ab9b81',skip='bu')
    m.add(f,(*r[1],0),math.atan2(dy,dx))
    m.box(1.9,3.71,-6.66,-4.82,8.38,9.87,'metal_panel','#8e8a81',skip='d')
    if not lod:
        for j in range(7):
            m.box(2,3.61,-6.73,-6.65,8.92+j*.12,8.97+j*.12,'metal',INK)
        m.tube((2.8,-5.74,9.87),(2.8,-5.74,9.99),.6,n=16,slot='metal',color=INK)
    for x,y in [(.35,3.14),(-.58,-6.4)]:
        m.tube((x,y,8.61),(x,y,9.7),.19,n=10,slot='metal',color=INK)
