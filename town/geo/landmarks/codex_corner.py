"""Hadley Corner retail row
MEASURED USGS Western MA B24 deck, three roof accents and stepped service wall.
FOUND https://starbuckseverywhere.net/WesternMassachusetts.htm and
https://www.t-mobile.com/stores/ma/hadley show shopfronts.
INFERRED tenant spans from OpenStreetMap order and picture proportions.
MADE UP unpictured awnings, hardware, back doors and mechanical detail.
"""
import os, sys
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import *
from letters import sign

NAME='codex_corner'
IDS=['ma-113283_901330']
BRICK='#c97247'
SAND='#d6cbbf'
BASE='#e5e0d6'
TRIM='#dedfdf'
PINK='#e64c82'
DECK='#494848'
SHINGLE='#594b42'
GREEN='#104939'
NIGHT='#262931'
RED='#9d2029'
# left jamb datum, sign, awning, letters, door fraction
SHOPS=[
    (-39.55,'STARBUCKS COFFEE',GREEN,GREEN,.29),
    (-28.2,'GNC','#20396a',RED,.5),
    (-21.65,'Visionworks',NIGHT,NIGHT,.7),
    (-15,'Supercuts',RED,RED,.5),
    (-10.9,'T-Mobile','#b62053',TRIM,.5),
    (-4.1,'Joy Bowl','#593a38',RED,.48),
    (1.8,'Hot Table','#92362a',NIGHT,.32),
    (10.4,'Hannoush','#252c37',NIGHT,.5),
    (20,'Aspen Dental','#26486a','#21457d',.61)]


def shadecloth(f,a,b,color):
    f.extrude([(-.94,2.92),(-.94,3.09),(-.04,3.66),(-.04,3.53),(-.89,3.04),(-.89,2.92)],
              a,b,'paint',color)


def front(f,lod):
    for j,(left,name,cloth,ink,ratio) in enumerate(SHOPS):
        a=left+39.55
        c=SHOPS[j+1][0]+39.55 if j+1<len(SHOPS) else 76.42
        mid=(a+c)/2
        x=a+(c-a)*ratio
        w=.96 if j!=3 else .52
        ops=[]
        for u,v,z in [(a+.48,x-w,.56),(x-w,x+w,.06),(x+w,c-.48,.56)]:
            ops.append(W((u+v)/2,v-u,z,2.95,bars=(max(0,round((v-u)/1.04)-1),0),
                         frame='#87888a',glass='#344152',depth=.2,head=None,sill=False))
        band=Mesh()
        wall(band,c-a,-1.2,3.74,shade(BRICK,1-.023*(j%3)),
             [dict(o,x0=o['x0']-a,x1=o['x1']-a) for o in ops],lod)
        f.add(band,(a,0,0))
        for u,v in [(a,x-w),(x+w,c)]:
            q(f,u,v,-1.2,.55,.02,BASE,'block')
        height=6.53 if j in (0,8) else 5.65
        q(f,a,c,3.74,height,.015,SAND,'stucco')
        bx(f,a,c,0,.09,3.7,3.78,BASE,'stone','lr')
        bx(f,a,c,-.16,.24,height-.12,height,TRIM,'paint','lr')
        q(f,a,c,5.18,5.21,.025,'#756556','stucco')
        shadecloth(f,a+.36,c-.36,cloth)
        if j==4:bx(f,a+1.17,c-1.17,.03,.13,3.91,5.11,PINK,'paint')
        size=min(.83 if j==4 else .7,(c-a-1.4)/(.91*len(name)))
        sign(f,name,mid,-.14 if j==4 else -.04,4.51-size/2,size,color=ink,lod=lod)
        for u in ([x-w,x,x+w] if w>.6 else [x-w,x+w]):
            bx(f,u-.041,u+.041,-.19,-.085,.08,2.93,TRIM,'metal')
        bx(f,a+.48,c-.48,-.18,-.08,2.17,2.25,TRIM,'metal')
        if not lod:
            for o in ops:
                l,r,z=o['x0'],o['x1'],o['z0']
                bx(f,l+.01,r-.01,-.18,.04,2.955,3.035,NIGHT,'metal')
                if z>.1:
                    bx(f,l+.01,r-.01,-.18,.12,.48,.56,BASE,'stone','bu')
                    for k in range(o['bars'][0]+2):
                        u=l+k*(r-l)/(o['bars'][0]+1)
                        bx(f,u-.026,u+.026,-.16,-.105,z+.015,2.94,METAL,'metal')
            bx(f,x-w-.06,x+w+.06,-.18,.26,-.06,.069,TRIM,'metal','b')
            bx(f,x-w-.21,x+w+.21,0,1.46,-.45,.035,'#c4bdb0','concrete')
            for side in ((1,-1) if w>.6 else (1,)):
                u=x+side*w*.5
                h=x+side*(.125 if w>.6 else .36)
                bx(f,u-w*.45,u+w*.45,-.185,-.075,.1,.29,TRIM,'metal')
                bx(f,u-.22,u+.22,-.18,-.04,2.03,2.14,METAL,'metal')
                bx(f,u-w*.43,u+w*.43,-.176,-.092,1.05,1.09,TRIM,'metal')
                for t in (.91,1.22):
                    bx(f,h-.022,h+.022,-.165,.035,t,t+.036,TRIM,'metal','')
                f.tube((h,-.03,.92),(h,-.03,1.25),.024,n=8,slot='metal',color=TRIM)
            for u in (a+.23,c-.23):
                f.tube((u,-.105,2.99),(u,-.105,3.12),.155,.085,n=10,slot='metal',color=METAL)
                f.tube((u,-.105,2.96),(u,-.105,2.99),.127,n=10,slot='lit_glass',color=TRIM)
            for u in bays(c-a,3 if j!=0 else 5,.42):
                u+=a
                bx(f,u-.08,u+.08,0,.13,5.23,5.41,TRIM,'metal')
                f.tube((u,-.12,5.34),(u,-.73,5.61),.024,n=5,slot='metal',color=TRIM)
                f.tube((u,-.73,5.38),(u,-.73,5.62),.165,.04,n=8,slot='paint',color=TRIM)


def draw(m,b,lod,pieces):
    P=[(-39.55,-13.15),(36.87,-13.15),(36.87,11.35),(5.1,11.35),
       (5.1,8.46),(-32.4,8.46),(-39.55,3.6)]
    m.poly([(u,v,5.02-.016*v) for u,v in P],'roof_membrane',DECK)
    for i,p in enumerate(P):
        def side(f,L):
            if i==0:
                front(f,lod)
                f.poly([(L,.15,5.17),(0,.15,5.17),(0,.15,5.59),(L,.15,5.59)],'stucco',SAND)
                return
            ops=[]
            if i==6:
                ops=[W(L-5.1,7.16,.56,2.95,bars=(5,1),sill=False,head=None)]
                shadecloth(f,L-8.85,L-1.38,GREEN)
                q(f,0,L,-1.2,.54,.023,BASE,'block')
                q(f,L-6.4,L,5.62,6.53,.01,SAND,'stucco')
                bx(f,L-6.4,L,-.14,.18,6.4,6.53,TRIM,'paint','lr')
            if i in (2,4,5):
                ops=[W(x,1.13,.055,2.16,bars=(0,0),sill=False,frame=TRIM,glass='#666767')
                     for x in bays(L,round(L/8))]
            wall(f,L,-1.2,3.74,BRICK,ops,lod)
            h=5.62 if i in (1,6) else 5.43
            q(f,0,L,3.74,h,0,SAND,'stucco')
            bx(f,0,L,-.145,.14,h-.13,h,TRIM,'paint','lr')
            f.poly([(L,.12,4.78),(0,.12,4.78),(0,.12,h),(L,.12,h)],'stucco',SAND)
            if not lod and i in (2,4,5):
                for j,o in enumerate(ops):
                    x=o['x0']+.56
                    bx(f,x-.5,x+.5,-.135,-.11,.085,2.1,'#797f7f','metal')
                    bx(f,x+.18,x+.43,-.11,-.04,.95,1.01,TRIM,'metal')
                    bx(f,x-.65,x+.65,-.17,.24,-.07,.055,METAL,'metal','bu')
                    lamp(f,x,2.68)
                    downpipe(f,x-1.38,5.37)
                    if not j%2:
                        louvre(f,x+1.55,1.05,2.12,2.92)
                        bx(f,x+1.22,x+1.85,0,.22,.79,1.59,METAL,'metal')
                        bx(f,x+1.5,x+1.58,.1,.17,-.3,.79,IRON,'metal')
            if not lod and i==1:
                louvre(f,6,1.34,2,2.9)
                for x in (2,12,20):lamp(f,x,2.98)
        face(m,p,P[(i+1)%len(P)],side)
    # End hips behind square fascia, central cross gable.
    for a,c,y,z in [(-39.5,-30.2,-6.75,6.15),(25.4,36.8,-9,6.03)]:
        m.box(a,c,-13.11,y,5.05,z,'stucco',SAND,'d')
        pitched(m,a,c,-13.1,y,z,24,hip=True,over=.16,color=SHINGLE,lod=lod)
    m.box(-11.35,3.25,-13.11,-10.72,5.02,6.41,'stucco',SAND,'d')
    pitched(m,-11.35,3.25,-13.14,-10.72,6.41,15,axis='v',over=.21,color=SHINGLE,gable=SAND,lod=lod)
    for x,y in [(-35,-2),(-33,2),(-30,0),(-21,0),(-16,0),(-11,0),(-5,0),
                (2,0),(7,1),(10,0),(15,1),(18,-1),(18,4),(26,3),(30,-1),(29,-5)]:
        plant(m,x,y,4.93-.016*y,2.45,2,1.33,lod)
    m.f=[(a,'metal' if sl=='wood' else sl,co,s) for a,sl,co,s in m.f]


draw.angle=35.62
build=turned(draw)
