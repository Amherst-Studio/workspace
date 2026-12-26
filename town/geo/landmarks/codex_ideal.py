"""Ideal Movers & Storage
MEASURED Hadley ring, USGS Western MA B24 heights.
FOUND https://www.rentcafe.com/storage-units/us/ma/hadley/ gallery
and https://idealmovers.com/ show the brick office and banded warehouse.
INFERRED floor datums, glass divisions, loading recess.
MADE UP hidden yard equipment, hardware and roof fittings.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import *
from letters import sign

NAME='codex_ideal'
IDS=['ma-113470_900785']
PANEL='#858586'
STRIPE='#c4c7c9'
RED='#b58879'
ROCK='#bcb59f'
SNOW='#eeeae4'
RIM='#57585a'


def entry(f,x):
    for u in (-2,-1,0,1,2):
        bx(f,x+u-.035,x+u+.035,-.2,-.09,.07,2.83,STRIPE,'metal')
    bx(f,x-2,x+2,-.2,-.08,2.15,2.24,STRIPE,'metal')
    bx(f,x-2.16,x+2.16,-.17,.42,0,.062,METAL,'metal','')
    bx(f,x-2.26,x+2.26,0,2.25,-.66,.033,'#b5afa2','concrete')
    for u in (-1,1):
        a=x+u*.5
        bx(f,a-.47,a+.47,-.175,-.08,.08,.24,STRIPE,'metal')
        bx(f,a-.3,a+.3,-.16,-.04,2.01,2.12,RIM,'metal')
        h=x+u*.13
        for z in (.87,1.34):
            bx(f,h-.022,h+.022,-.19,.035,z,z+.034,METAL,'metal','')
        f.tube((h,-.03,.86),(h,-.03,1.39),.022,n=8,slot='metal',color=STRIPE)
    for u in (-3.25,4.35):
        lamp(f,x+u,2.35)
    bx(f,x-2.45,x-2.18,.27,.39,1.08,1.51,RIM,'metal')
    q(f,x-2.4,x-2.23,1.35,1.45,.402,'#579b9e','lit_glass')
    for j in range(3):
        for k in range(3):
            a=x-2.415+j*.07
            q(f,a,a+.048,1.12+k*.07,1.16+k*.07,.404,STRIPE,'metal')


def build(b,lod,m,pieces):
    ring=b['ring']
    # The south projection is open under the truck canopy.
    body=ring[:9]+ring[13:]
    m.poly([(x,y,11.72) for x,y in body],'roof_membrane',SNOW)
    for i,(p,r) in enumerate(zip(ring,ring[1:]+ring[:1])):
        if i in range(8,13):
            if i!=8: continue
            r=ring[13]

        def facade(f,L):
            office=i in (4,5)
            high=14.6 if office or i in (8,13) else 12.95
            ops=[]
            def win(a,b,z,t,n):
                ops.append(W((a+b)/2,b-a,z,t,bars=(n-1,0),sill=False,head=None,
                             glass='#374449',frame='#919796',depth=.21))
            if office:
                for z in (.29,4.15,8.12):
                    if z<1 and i==4:
                        win(5,9.8,z,3.54,3)
                        win(13,17,.05,2.85,4)
                    elif z<8:
                        for a,c in [(5,10),(13,18.8)]:
                            win(a,c,z,z+3.12,4)
                    else:
                        win(4.8,19.1,z,11.04,10)
            elif i==8:
                win(1,L-1,.08,3.8,6)
            elif i==2:
                for z in (.3,4.1,8.1):win(.22,5.4,z,z+2.95,4)
            elif i in (7,15,19,20,21,1):
                for x in ({20:[4,L-6],21:[6],1:[7]}.get(i,[L*.55])):
                    win(x-.83,x+.83,.15,11.7,1)
                    for z in [2.3,3.5,4.32,7.3,8.2]:
                        q(f,x-.83,x+.83,z,z+.07,-.085,STRIPE,'metal')
            wall(f,L,-1.2,high,PANEL if i%2 else shade(PANEL,.97),ops,lod,'metal_panel')
            f.poly([(L,.12,11.72),(0,.12,11.72),(0,.12,high),(L,.12,high)],"metal_panel",SNOW)
            bx(f,0,L,-.18,.08,high-.18,high,RIM,'metal','lr')
            if office:
                for x,w in [(2.2,3.8),(L-1,1.85)]:
                    bx(f,x-w/2,x+w/2,0,.45,7.8 if x>10 else -1.2,12.4,ROCK,'stone')
                    bx(f,x-w/2-.06,x+w/2+.06,0,.54,12.4,12.58,RIM,'metal')
                for a,c in [(10,13),(18.8,L if i==4 else L-.46)]:
                    bx(f,a,c,0,.28,-1.2,7.76,RED,'brick')
                for z,d in [(7.7,.84),(3.22,2.05)]:
                    a=4.3 if z>6 else 9.9
                    bx(f,a,L+(d if i==4 else 0),0,d,z,z+.32,SNOW,'metal_panel','')
                    bx(f,a,L+(d if i==4 else 0),d,d+.03,z,z+.14,RIM,'metal')
                if i==4:
                    entry(f,15)
                    sign(f,'IDEAL',12,-.04,12.52,.84,lod=lod)
                    sign(f,'MOVERS & STORAGE',12,-.04,12.03,.33,lod=lod)
            else:
                t=0
                for a,c in sorted(set((o['x0'],o['x1']) for o in ops))+[(L,L)]:
                    if a>t+.02:
                        q(f,t,a,-1.2,1.15,.018,RED,'brick')
                        for z in [3.06,7.03,11.07]:
                            q(f,t,a,z,z+1.1,.015,STRIPE,'metal_panel')
                    t=c
                if i in (7,17,19,21):
                    bx(f,.1,2.5,0,.42,-1.2,13.18,ROCK,'stone')
                if not lod and i in (2,20):
                    for z in [3.2,7.2,11.2]:louvre(f,7,.63,z,z+.75)
            if not lod:
                for o in ops:
                    a,c,z,t=(o[k] for k in ('x0','x1','z0','z1'))
                    if z>4 or (i==4 and z<.1):continue
                    n=o['bars'][0]+1
                    for j in range(n+1):
                        u=a+(c-a)*j/n
                        bx(f,u-.033,u+.033,-.19,-.075,z+.01,t-.01,METAL,'metal')
                    bx(f,a-.035,c+.035,-.17,.09,z-.095,z,STRIPE,'metal','bu')
                    bx(f,a-.04,c+.04,-.16,.07,t,t+.1,RIM,'metal','bd')
                if i==8:
                    for x in (.55,L-.55):
                        bx(f,x-.17,x+.17,0,.24,.12,1.2,RIM,'metal')
                        lamp(f,x,3.4)
                        for d in (1,7.6):
                            f.tube((x,-d,-.45),(x,-d,1.14),.11,n=10,slot='metal',color=RIM)
                            f.tube((x,-d,1),(x,-d,1.08),.115,n=10,slot='paint',color=STRIPE)
                    for j in range(1,11):
                        q(f,1.1,L-1.1,j*.32,j*.32+.035,-.12,STRIPE,'metal')
                if i in (20,21,1,15):
                    for x in bays(L,round(L/10)):
                        lamp(f,x,2.77)
                    if i==20:
                        for x in (8,8.9,9.8):
                            bx(f,x-.33,x+.33,.01,.21,.8,1.61,METAL,'metal')
                            bx(f,x-.05,x+.05,.06,.14,-.4,.8,RIM,'metal')
                            q(f,x-.23,x+.23,1.2,1.43,.222,RIM,'glass')
                if i==2:
                    bx(f,8,9.3,0,.65,.37,1.72,STRIPE,'metal_panel')
                    for j in range(13):
                        q(f,8.13,9.17,.52+j*.08,.56+j*.08,.66,RIM,'metal')
            if i==5:
                f.v=[(L-u,v,z) for u,v,z in f.v]
                f.f=[(idx[::-1],*rest) for idx,*rest in f.f]
        face(m,p,r,facade)
    # Two raised parapets with wide wood fascias and white caps.
    for a,c,d,e in [(-46,-26,-19,-16.4),(-46,-43.6,-16.4,2),
                    (-8.4,8.8,-18.7,-16.1),(-8.4,-6.6,-16.1,-12),
                    (7,8.8,-16.1,-12)]:
        m.box(max(a+.13,-44.7),c-.13,max(d+.1,-17.75),e-.1,11.68,14.59,'metal_panel',PANEL)
        m.box(a,c,d,e,14.6,15.45,'wood','#8b3d30','f' if e in (-12,2) else '')
        m.box(a,c,d,e,15.45,15.6,'roof_membrane',SNOW,'f' if e in (-12,2) else '')
    m.box(-5,1.5,-10.5,-6,11.7,13.03,'metal_panel',SNOW)
    m.box(-8,3.8,-26.8,-16.2,4.69,5.17,'metal',RIM)
    m.box(-8.04,3.84,-26.84,-16.16,5.17,5.29,'roof_membrane',SNOW)
    for x in (-7.2,3):
        m.box(x-.55,x+.55,-26.6,-25.35,-1,4.69,'brick',RED)
    for x,y in [(-29,8),(-14,8),(3,13),(-32,-2),(5,-4)]:
        m.tube((x,y,11.71),(x,y,12.4),.23,n=8,slot='metal',color=METAL)
