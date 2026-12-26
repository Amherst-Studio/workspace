"""Cance House, Southwest.
MEASURED 2015 laser returns, two stair heads at 14.4, deck 11.65.
FOUND east gallery, concrete, paired lights, brick, dark coping
https://www.umass.edu/living/sites/default/files/2025-04/2023_C~1_1.JPG
and warm light roof in MassGIS 2025.
INFERRED courtyard entrance and repeated pattern.
MADE UP remaining sides, hardware and plant shapes.
"""
import math
import os
import sys
from mesh import Mesh

sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from codex_patterson import facade, panel, vent, entry, grille, GLASS

NAME='codex_cance'
IDS=['toa-10198']
BRICK=('#a48271','#a38074','#a78574')
CAST='#d6d0c8'
SILL='#b0867b'
CAP='#685954'
MEM='#c6c5c5'
DETAIL=True


def arcade(m,ring,i,z,deck,count,lod,detail,cast,door=False):
    a,b=ring[i],ring[(i+1)%len(ring)]
    f=Mesh()
    L=math.dist(a,b)
    pitch=L/count
    # Thin fascia with a deep soffit, returns at both ends.
    f.box(0,L,-.04,2.55,z+2.78,z+3.13,'concrete',cast,skip='bu')
    for x in [0,L-.18]:
        f.box(x,x+.18,0,2.55,-1.2,z+2.78,'concrete',cast,skip='bud')
    panel(f,.18,L-.18,-1.2,z-.16,"concrete","#928877",.015)
    panel(f,.18,L-.18,-1.2,z,'concrete','#948a78',2.51)
    f.box(.18,L-.18,.01,2.55,z-.16,z-.015,'concrete','#aaa498',skip='blr')
    for k in range(count):
        x=(k+.5)*pitch
        f.box(x-.21,x+.21,.19,1.16,z-.16,z+2.78,'concrete',cast,skip='ud')
        l=max(.18,k*pitch)
        r=min(L-.18,(k+1)*pitch)
        if not lod and door and k==count//2 and pitch>3.12:
            q=Mesh()
            entry(q,x,z,lod,detail,False)
            f.add(q,(0,2.51,0))
            for u,v in [(l,x-1.55),(x+1.55,r)]:
                panel(f,u,v,z,z+2.78,'metal_panel',CAP,2.51)
            panel(f,x-1.55,x+1.55,z+2.68,z+2.78,'metal',CAP,2.51)
        else:
            panel(f,l,r,z,z+2.78,'glass',GLASS[k%4],2.51)
        if not lod and detail:
            f.box(l,l+.083,2.36,2.5,z,z+2.78,'metal',CAP,skip='bud')
            f.box(x-.222,x+.222,.178,1.18,z,z+.165,'concrete','#aca08a',skip='d')
            if not door or k!=count//2:
                f.box(l+.083,r,2.35,2.5,z+2.08,z+2.17,'metal',CAP,skip='blr')
                f.box(l+.083,r,2.32,2.5,z,z+.32,'metal_panel','#575048',skip='blr')
                f.box(x-.032,x+.032,2.38,2.49,z+.32,z+2.08,'metal',CAP,skip='bud')
            if k%2==0:
                f.box(x-.46,x+.46,1.56,1.88,z+2.71,z+2.78,'lit_glass','#ede3bf',skip='u')
    if not lod:
        f.box(0,L,-.06,.11,deck-.13,deck-.009,'metal',CAP,skip='b')
    m.add(f,(*a,0),math.atan2(b[1]-a[1],b[0]-a[0]))


def bays(L,n,j,d):
    ops=[]
    for k in range(n):
        x=(k+.5)*L/n
        s=(-1)**(j+k)
        for u,w in sorted([(x-s*.153*L/n,1.68),(x+s*.339*L/n,.54)]):
            ops.append((u,w,d,d+1.54))
    return ops


def heads(m,ring,groups,deck,top,color,cast):
    m.poly([(x,y,deck) for x,y in ring],'roof_membrane',color)
    for start in groups:
        pts=ring[start:start+4]
        m.poly([(x,y,top) for x,y in pts],'roof_membrane',color)
        a,c=pts[-1],pts[0]
        length=math.dist(a,c)
        dx,dy=(c[1]-a[1])*1.95/length,(a[0]-c[0])*1.95/length
        back=[a,(a[0]+dx,a[1]+dy),(c[0]+dx,c[1]+dy),c]
        m.poly([(*p,top) for p in back],"roof_membrane",color)
        for u,v in zip(back,back[1:]):
            m.poly([(*u,deck),(*v,deck),(*v,top),(*u,top)],"concrete",cast)


def build(b,lod,m,pieces):
    ring=b['ring']
    heads(m,ring,[6,26],11.65,14.4,MEM,CAST)
    if not lod:
        for x,y in [(-19,17),(-10,17),(-17,10),(14,-11),(22,-13),(22,-4),(-16,-19)]:
            vent(m,x,y,11.65)
    # Floor counts change across the bank from the west drive to the east walk.
    wings={4:(2,4),11:(2,4),13:(2,4),15:(6,4),16:(12,2),22:(8,4),
           23:(7,4),30:(7,4),31:(2,4),37:(6,4),38:(16,4)}
    for i,a in enumerate(ring):
        L=math.dist(a,ring[(i+1)%len(ring)])
        top=14.4 if i in (6,7,8,26,27,28) else 11.65
        door=(.29,True) if i==27 else (.23,False) if i==34 else None
        grade=2.84 if i in (16,19) else .1
        if i in wings:
            n,floors=wings[i]
            rows=[]
            last=-1.2
            if i==16:
                if not lod: arcade(m,ring,i,grade,top,12,lod,DETAIL,CAST,True)
                last=grade+3.13
            for j in reversed(range(floors)):
                d=9.33-j*2.88
                h=top if not j else d+2.31
                ops=bays(L,n,j,d)
                if i==15 and j>=2:
                    ops=[o for o in ops if o[0]<L*.66]
                rows.append((last,h,ops,0))
                last=h
        elif i in (17,21):
            rows=[(-1.2,5.97,[],L),(5.97,8.73,[],0),(8.73,9.05,[],L),(9.05,11.08,[],0),(11.08,top,[],L)]
        elif door:
            d=door[0]
            rows=[(-1.2,d+2.95,[(L/2,3.1,d,d+2.68)],0),(d+2.95,top,[],0)]
        else:
            rows=[(-1.2,top,[],0)]
        facade(m,ring,i,top,lod,rows,door,i not in wings and i not in (17,21),DETAIL,BRICK,CAST,SILL,grade=grade)
        if DETAIL and not lod and i in (17,18,19):
            f=Mesh()
            if i==17:
                f.box(.34,.63,-.19,0,10.58,10.84,'metal','#80796b',skip='b')
                f.box(.36,.61,-.21,-.19,10.6,10.81,'lit_glass','#fff3cf',skip='b')
            elif i==18:
                f.tube((1.34,-.09,2.87),(1.34,-.09,11.62),.074,n=8,slot='metal',color=CAP)
                for z in (3.34,5.96,8.93,11.34):
                    f.box(1.24,1.44,-.18,0,z,z+.04,'metal','#867664',skip='b')
            else:
                for z in (5.9,8.78):
                    panel(f,.01,L-.01,z,z+.03,'concrete','#796f61',-.012)
            m.add(f,(*a,0),math.atan2(ring[i+1][1]-a[1],ring[i+1][0]-a[0]))
