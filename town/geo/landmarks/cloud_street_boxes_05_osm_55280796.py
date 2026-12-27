"""Provisions on Crafts Avenue.
MEASURED 2024 two draining roof decks, step and vent group.
FOUND https://northampton.live/businesses/provisions painted brick and display composition.
INFERRED depth of recessed doors. MADE UP south and rear elevations, utility details.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from cloud_street_boxes_05_ma_106410_897109 import (
    Mesh, roof, slope, flat, wall, np, math, CREAM, INK, sign, width)

NAME = 'cloud_street_boxes_05_osm_55280796'
IDS = ['osm-55280796']

SAGE = '#bcbe9e'
WHITE = '#e2e8e6'
BASE = '#d3d4bf'


def build(b,lod,m,pieces):
    r=np.array(b['ring'])
    a=r[3]+.623*(r[4]-r[3])
    c=r[1]+.48*(r[2]-r[1])
    top=r[3]+.016*(r[2]-r[3])
    mid=a+.016*(c-a)
    bottom=r[4]+.141*(r[0]-r[4])
    roof(m,[r[2],top,mid,c],[np.array([-.047,-.014,5.903])],5.36,SAGE,'#494a46','roof_membrane')
    roof(m,[mid,bottom,r[0],r[1],c],[np.array([-.062,0,5.309])],4.78,SAGE,'#464845','roof_membrane')
    wall(m,lod,mid,c,5.36,0,[],'brick',SAGE,WHITE,INK)
    for p,q,h,n,door in [(r[0],r[1],4.78,3,-1),(r[1],c,4.78,2,1),(c,r[2],5.36,2,-1),
                         (r[2],r[3],5.36,0,-1),(r[4],r[0],4.78,0,-1)]:
        wall(m,lod,p,q,h,n,[(1.48,3.22)],'brick',SAGE,WHITE,INK,door,entry='#455249')
    f=Mesh()
    dx,dy=r[4]-r[3]
    L=math.hypot(dx,dy)
    def panel(x,X,z,Z,color,material='brick',y=0):
        f.poly([(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],material,color)
    def rail(x,X,z,Z,col=WHITE):
        f.box(x,X,.012,.121,z,Z,'wood',col,skip='b')
    panel(0,L,-1.2,.08,'#948f7d','stone')
    panel(0,.83,.08,4.42,SAGE)
    panel(11.75,L,.08,4.42,SAGE)
    panel(.83,11.75,.08,3.36,'#27353c','glass',1.46)
    for x,sgn in [(.83,1),(11.75,-1)]:
        f.poly([(x,0,.08),(x,1.46,.08),(x,1.46,3.36),(x,0,3.36)][::sgn],'brick',SAGE)
    # Raised display plinth and returns into both recessed doorways.
    for x,sgn in [(2.87,-1),(9.68,1)]:
        for z,Z,col,slot in [(.08,.87,BASE,'wood'),(.87,3.36,'#344751','glass')]:
            f.poly([(x,.13,z),(x,1.46,z),(x,1.46,Z),(x,.13,Z)][::sgn],slot,col)
    panel(2.87,9.68,.08,.87,BASE,'wood',.055)
    panel(2.87,9.68,.87,3.36,'#46575d','glass',.132)
    rail(2.79,9.76,.79,.92)
    for x in [2.87,3.92,6.25,8.53,9.62]:
        rail(x-.052,x+.052,.93,3.35)
    if not lod:
        for x in np.linspace(3.04,9.49,9):
            rail(x-.036,x+.036,.14,.78,BASE)
        rail(2.91,9.63,.1,.17,BASE)
    for x in (1.85,10.72):
        f.box(x-1.01,x+1.01,-.12,1.45,-.01,.102,'stone','#959387')
        for k in (-.66,.57):
            f.box(x+k,x+k+.09,1.28,1.44,.11,3.35,'metal',WHITE)
        for z in (.11,1.03,2.12,3.21):
            f.box(x-.57,x+.57,1.29,1.44,z,z+.1,'metal',WHITE)
        if not lod:
            f.box(x+.4,x+.44,1.18,1.31,.92,1.41,'metal','#c5ad76')
            f.box(x-.51,x-.17,1.21,1.32,2,2.12,'metal',INK)
            f.tube((x,.72,3.24),(x,.72,3.37),.16,n=12,slot='lit_glass',color='#fcdea5')
    f.box(.83,11.75,0,1.465,3.36,3.49,'wood',WHITE)
    panel(.83,11.75,3.49,4.42,'#43565f','glass',.14)
    for j,x in enumerate(np.linspace(.83,11.75,25)):
        if lod and j%8:continue
        w=.055 if j%8==0 else .014
        rail(x-w,x+w,3.49,4.42)
    for z in (3.79,4.11):
        f.box(.84,11.74,.027,.116,z,z+.031,'wood',WHITE)
    f.box(0,L,.082,.795,4.43,6.12,'brick',SAGE,skip='u')
    rail(.12,L-.01,4.42,4.51,SAGE)
    # Stepped parapet, coping and individual raised letters.
    for x,X,h in [(0,2.66,6.36),(2.66,9.9,6.96),(9.9,L,6.36)]:
        f.box(x,X,0,.29,6.12,h,'brick',SAGE,skip='d')
        f.box(x,X,0,.34,h,h+.075,'metal','#798574',skip='d')
    for x,ch in zip(np.linspace(1.46,11.07,10),'PROVISIONS'):
        sign(f,ch,x,.068,4.87,.86,depth=.046,color=WHITE,lod=lod)
    # Mitre the north end of the parapet onto the party line.
    end=r[2]-r[3]
    tangent=np.dot(end,[dx,dy])/np.dot(end,[-dy,dx])
    f.v=[(max(x,tangent*y+.012) if y>0 else x,y,z) for x,y,z in f.v]
    m.add(f,(*r[3],0),math.atan2(dy,dx))
    for x,y,z,h in [(2.46,-.7,5.05,7.83),(3.96,1.47,5.48,6.24),(4.1,2.63,5.46,6.16)]:
        m.tube((x,y,z),(x,y,h),.245,n=10,slot='metal',color='#797870')
        m.tube((x,y,h),(x,y,h+.16),.36,.28,n=10,slot='metal',color=INK)
