"""Moore House, Southwest.
MEASURED ring, USGS deck 9.15, stair heads 11.8, setback behind south walk.
FOUND south gallery, deep windows, square piers and ramp in left of
https://www.umass.edu/living/sites/default/files/2025-04/2023_M~3.JPG
Brown flat roof in MassGIS 2025.
INFERRED courtyard entrance, floor heights and module spacing.
MADE UP other elevations, ramp extent, plant details, hardware.
"""
import math
import os
import sys
from mesh import Mesh

sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from codex_cance import heads, bays
from codex_patterson import facade, panel, vent, GLASS

NAME='codex_moore'
IDS=['toa-10272']
BRICK=('#a99a91','#a69488','#ac9b8e')
SILL='#b59383'
CAST='#dcd5c8'
ROOF='#81786f'
DETAIL=True


def walk(m,a,b,lod):
    f=Mesh()
    length=math.dist(a,b)
    pitch=length/6
    # Upper plane stands behind the outline of the projecting walk.
    f.box(0,length,-.035,2.46,3.03,3.34,'concrete',CAST,skip="bu")
    f.box(0,length,-1.52,2.45,-.12,.22,'concrete','#aba49a',skip="blr")
    panel(f,0,length,-1.2,-.12,'concrete','#8e887e',-1.48)
    for u in (0,length-.18):
        f.box(u,u+.18,0,2.46,-1.2,3.03,'concrete',CAST,skip=("udbl" if u==0 else "udbr"))
    for k in range(6):
        x=(k+.5)*pitch
        l,r=k*pitch,(k+1)*pitch
        f.box(x-.18,x+.18,.15,1.03,.22,3.03,'concrete',CAST,skip='ud')
        panel(f,l,r,-1.2,.65,'concrete','#938e84',2.41)
        panel(f,l,r,.65,3.03,'glass',GLASS[k%4],2.41)
        if DETAIL:
            f.box(l+.11,r-.11,.08,2.35,2.98,3.03,'metal_panel','#e5e2d6',skip='u')
            f.tube((x,1.54,2.95),(x,1.54,2.98),.11,n=10,slot='lit_glass',color='#fff2da')
            for u in (l+.08,x):
                f.box(u-.04,u+.04,2.31,2.4,.65,2.98,'metal','#474444',skip="bud")
            f.box(l,r,2.3,2.4,2.32,2.41,'metal','#474444',skip='blr')
    if DETAIL:
        approach(f,length)
    m.add(f,(*a,0),math.atan2(b[1]-a[1],b[0]-a[0]))


def build(b,lod,m,pieces):
    r=b['ring']
    ring=r[:14]+r[16:]
    deck=9.15
    heads(m,ring,[6,24],deck,11.8,ROOF,CAST)
    if not lod:
        # Narrow service runs on the darker membrane.
        for a,c in [((-12,7),(-9.5,-29)),((-9.5,-29),(7,-28)),((7,-28),(7.1,-24))]:
            q=Mesh()
            q.box(0,math.dist(a,c)-.06,-.062,.062,deck+.01,deck+.067,"metal","#b6b6b1",skip="d")
            m.add(q,(*a,0),math.atan2(c[1]-a[1],c[0]-a[0]))
        for x,y in [(-14,18),(11,19),(17,21),(17,14),(-5,-19),(-6,-27),(3,-26)]:
            vent(m,x,y,deck)
    counts={4:2,11:14,12:3,13:6,20:6,21:9,28:6,35:5,36:15}
    for i,a in enumerate(ring):
        b1=ring[(i+1)%len(ring)]
        L=math.dist(a,b1)
        top=11.8 if i in (6,7,8,24,25,26) else deck
        door=(.34,True) if i==25 else (.15,False) if i==32 else None
        if i in counts:
            n=counts[i]
            rows=[]
            last=-1.2
            if i==13:
                if not lod:
                    walk(m,a,b1,lod)
                last=3.34
            for j in reversed(range(2 if i==13 else 3)):
                d=6.91-2.89*j
                h=top if not j else d+2.31
                rows.append((last,h,bays(L,n,j,d),0))
                last=h
        elif door:
            d=door[0]
            rows=[(-1.2,d+3,[(L/2,3.1,d,d+2.68)],0),(d+3,top,[],0)]
        else:
            rows=[(-1.2,top,[],0)]
        facade(m,ring,i,top,lod,rows,door,i not in counts,DETAIL,BRICK,CAST,SILL,grade=.2)


def approach(f,length):
    # The shared route continues downhill beyond the model. Keep just the
    # upper flight and the parallel ramp attached to Moore's gallery.
    stone='#b2aba0'
    rail='#393938'
    for x in [0,length]:
        f.poly([(x,-1.52,-.12),(x,0,-.12),(x,0,.22),(x,-1.52,.22)][::1 if x else -1],
               'concrete',stone)
    for j in range(5):
        l=.12+j*length/6
        r=l+length/6-.24
        for z in (.31,1.21):
            f.box(l,r,-.12,-.04,z,z+.066,'metal',rail)
        for i in range(19):
            x=l+(r-l)*i/18
            w=.038 if i in (0,18) else .012
            f.box(x-w,x+w,-.104,-.06,.22 if w>.02 else .376,1.21,'metal',rail,skip='ud')
    # Cast ramp and outer curb, then intermediate landing and stair treads.
    for y0,y1,rise in [(-3.48,-1.52,0),(-3.65,-3.48,.48)]:
        z0,z1=-1.0+rise,.22+rise
        f.poly([(0,y0,z0),(15,y0,z1),(15,y1,z1),(0,y1,z0)],'concrete',stone)
        f.poly([(0,y0,-1.36),(15,y0,-1.36),(15,y0,z1),(0,y0,z0)],'concrete',CAST)
        if rise:
            f.poly([(15,y1,.22),(0,y1,-1),(0,y1,z0),(15,y1,z1)],'concrete',CAST)
    f.box(15,length,-3.65,-1.52,-1.31,.22,'concrete',stone,skip='bd')
    for j in range(8):
        x=15-(j+1)*.34
        f.box(x,x+.34,-6.69,-3.65,-1.38,.22-(j+1)*.146,'concrete',stone,skip='rd')
    f.box(15,length,-6.69,-3.65,-1.34,.22,'concrete',stone,skip='bd')
