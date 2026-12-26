"""Condominium row of 2007 on Pine Hollow, North Amherst (the Sunwood Pines condominiums): four homes stepping along the lane.

MEASURED (laser scan of 2015): outline of the record; main ridge 8.35 m and eaves about 4.4 / 3.9 m; three cross gables with ridges
8.9 m that run through the whole depth; the lower north-east home (ridge 7.95 m, hipped end, front gable over its garage); the front
dormers; the low roofs over the ground floor of the gable bays.
FOUND (pictures, only looked at): the management company's page of the development (hpmgnoho.com) shows a row of this design from the
lane: tan clapboard, white trim, white garage doors with a row of small lights, red-brown entrance doors, porches with white posts,
grey-brown shingle roofs, round vents in the gables, small gabled dormers. A sales page (bmnboston.com) of a later home of the same
development shows the same design close up: door with side lights and a top light, lantern beside the garage, gardens with raised board
decks, triple windows, glazed doors, high lights under the eaves, striped awnings, red cellar hatches. MassGIS aerial 2025: roofs.
INFERRED: that the management photograph shows this very row (the shed across the lane and the stepping agree); which home has which
porch, dormer and deck (from the outline and the roof planes).
MADE UP: windows of both end walls, sizes of all openings, downpipes, air units, which homes have awnings.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_north_amherst_homes_common import *

NAME,IDS='cloud_north_amherst_condo_row',['toa-5370']
ANGLE=46.0
SEAT={'toa-5370':-0.4}

SID='#bdaa7b';SID2='#b6a476';ROOF='#857b6c';WHITE='#dedcd2';LEAF='#5e2e27';GAR='#e0dfd8';DECK='#8b6252';HATCH='#8c4634'
FF=0.36;FOOT=-1.15

def draw(m,lod):
    main=lambda v:8.35-.73*abs(v+.5)
    def front(u0,u1,v,top,ops=(),c=SID,cor=(False,False),**k):
        wall(m,(u1,v),(u0,v),FOOT,top,c,[dict(o,x0=u1-o['x1'],x1=u1-o['x0']) for o in ops],lod,corners=cor,**k)
    def back(u0,u1,v,top,ops=(),c=SID,cor=(False,False),**k):
        wall(m,(u0,v),(u1,v),FOOT,top,c,[dict(o,x0=o['x0']-u0,x1=o['x1']-u0) for o in ops],lod,corners=cor,**k)
    def sidewall(u,v0,v1,top,face_,ops=(),c=SID,cor=(False,False)):
        """Wall along v at u; face_ +1 looks to +u. ops.x in v."""
        if face_>0:wall(m,(u,v0),(u,v1),FOOT,top,c,[dict(o,x0=o['x0']-v0,x1=o['x1']-v0) for o in ops],lod,corners=cor)
        else:wall(m,(u,v1),(u,v0),FOOT,top,c,[dict(o,x0=v1-o['x1'],x1=v1-o['x0']) for o in ops],lod,corners=cor)
    def vface(u,pts,face_,c=SID):
        P=[(u,v,z) for v,z in pts];n=sum(P[i][1]*P[(i+1)%len(P)][2]-P[(i+1)%len(P)][1]*P[i][2] for i in range(len(P)))
        m.poly(P if (n>0)==(face_>0) else P[::-1],'clapboard',c)
    double=lambda x,z0=.9,z1=2.42,w=1.9:O(x,w,z0,z1,lights=2)
    # ------------------------------------------------ main roof of the three tall homes
    roof(m,[(-27.8,-.5,8.35),(10.4,-.5,8.35),(10.4,5.95,main(5.95)),(-27.8,5.95,main(5.95))],ROOF,(2,3),lod)
    roof(m,[(-27.8,-6.35,main(-6.35)),(10.4,-6.35,main(-6.35)),(10.4,-.5,8.35),(-27.8,-.5,8.35)],ROOF,(0,3),lod)
    # ------------------------------------------------ cross gables
    units=[(-21.3,-14.2,-23.5,SID),(-9.0,-2.0,-11.4,SID2),(3.2,10.2,.9,SID)]
    for n,(gl,gr,pl,col) in enumerate(units):
        uc=(gl+gr)/2;hw=(gr-gl)/2;he=hw+.32;ze=8.9-he*.72
        roof(m,[(uc-he,-8.15,ze),(uc,-8.15,8.9),(uc,7.6,8.9),(uc-he,7.6,ze)],ROOF,(0,2,3),lod)
        roof(m,[(uc,-8.15,8.9),(uc+he,-8.15,ze),(uc+he,7.6,ze),(uc,7.6,8.9)],ROOF,(0,1,2),lod)
        top=lambda x:8.75-abs(x-hw)*.72
        T=[(0,top(0)),(hw,8.75),(2*hw,top(0))]
        for v,fw in ((7.25,1),(-7.8,-1)):
            ops=[O(hw+s*1.42,.98,4.22,5.66) for s in (-1,1)]
            if fw>0:ops.append(O(hw,.56,7.02,7.58,'louvre'))
            a,b=((gr,v),(gl,v)) if fw>0 else ((gl,v),(gr,v))
            wall(m,a,b,3.25,T,col,ops,lod,corners=(True,True),band=(top(0)-.17,.19))
        for u,s in ((gl,-1),(gr,1)):
            vface(u,[(2.45,top(0)),(5.95,main(5.95)-.14),(7.25,3.26),(7.25,top(0))],s,col)
            vface(u,[(-7.8,top(0)),(-7.8,3.2),(-6.08,3.2),(-6.08,main(-6.08)-.1),(-3.45,top(0))],s,col)
        # -------- front: garage, porch and door
        front(gl,gr,8.0,3.26,[O(uc+.12,4.9,.08,2.36,'garage',leaf=GAR)],col,(True,True))
        sidewall(gl,5.6,8.0,3.26,-1,c=col);sidewall(gr,5.6,8.0,3.26,1,c=col)
        roof(m,[(gl-.02,7.25,3.78),(gr+.3,7.25,3.78),(gr+.3,8.42,3.18),(gl-.02,8.42,3.18)][::-1],ROOF,(0,1,3),lod,t=.13)
        roof(m,[(pl-.25,5.6,4.0),(gl-.02,5.6,4.0),(gl-.02,8.42,3.18),(pl-.25,8.42,3.18)][::-1],ROOF,(0,3),lod,t=.13)
        dc=(pl+gl)/2+.08
        front(pl,gl,5.6,3.72,[O(dc,1.72,FF,FF+2.55,'door',leaf=LEAF,side=.34,transom=.42)],col,(False,False))
        m.box(pl,gl-.004,5.62,8.0,FOOT,FF-.012,'concrete','#a9a69c','d')
        vface(pl+.004,[(5.62,2.8),(7.98,2.8),(7.98,3.22),(5.62,3.9)],-1,WHITE)
        if not lod:
            m.box(pl+.02,pl+.18,5.62,7.72,2.8,3.02,'paint',WHITE,'u')
            m.box(pl+.12,gl-.1,8.002,8.36,FOOT,FF-.17,'concrete','#a29f95','d')
            m.poly([(pl,5.62,3.02),(pl,7.98,3.02),(gl,7.98,3.02),(gl,5.62,3.02)],'paint','#d5d3c8')
            m.box(pl,gl-.004,7.72,7.98,2.78,3.02,'paint',WHITE,'u')
            lamp(m,(gl+uc+.12-2.45)/2-.02,8.03,1.95,0,1);lamp(m,(uc+.12+2.45+gr)/2,8.03,1.95,0,1)
        u=pl+.2;m.tube((u,7.82,FF),(u,7.82,2.8),.13,.11,10 if not lod else 5,'paint',WHITE,False)
        if not lod:
            m.box(u-.17,u+.17,7.65,7.99,FF,FF+.14,'paint',WHITE,'d');m.box(u-.16,u+.16,7.66,7.98,2.66,2.78,'paint',WHITE,'u')
        # -------- back: gable bay with a triple window under a low roof
        back(gl,gr,-8.4,3.2,[O(uc,3.0,.92,2.42,lights=3,cols=2)],col,(True,True))
    # ------------------------------------------------ plain walls between the gables
    segs=[(-27.5,-23.5),(-14.2,-11.4),(-2.0,.9)]
    for i,(a,b) in enumerate(segs):
        front(a,b,5.6,3.72,[double((a+b)/2,w=1.9 if b-a>3 else 1.7)],SID,(i==0,False))
    # ------------------------------------------------ front dormers
    def dormer(uc,v,zr,ze,zf,zb,wz0,wz1,ww=.98):
        w=2.45;zz=zf(v)-.12
        wall(m,(uc+w/2,v),(uc-w/2,v),zz,[(0,ze),(w/2,zr-.14),(w,ze)],SID,[O(w/2,ww,wz0,wz1)],lod,corners=(True,True))
        he=w/2+.22;zz2=zr-he*.72;vr=zb
        roof(m,[(uc-he,vr,zz2),(uc,vr,zr),(uc,v+.32,zr),(uc-he,v+.32,zz2)],ROOF,(2,3),lod,t=.12)
        roof(m,[(uc,vr,zr),(uc+he,vr,zz2),(uc+he,v+.32,zz2),(uc,v+.32,zr)],ROOF,(1,2),lod,t=.12)
        vc=vr
        for _ in range(60):
            if zf(vc)<=ze-.02:break
            vc+=.05
        for u,s in ((uc-w/2,-1),(uc+w/2,1)):vface(u,[(vc,ze),(v,zf(v)-.12),(v,ze)],s)
    for uc in (-24.75,-12.45,-.35):dormer(uc,5.02,7.08,6.08,main,1.0,4.58,5.86)
    # ------------------------------------------------ the lower north-east home
    zf4=lambda v:7.95-(.73 if v>-1 else .68)*abs(v+1)
    roof(m,[(10.1,-7.55,3.5),(27.0,-7.55,3.5),(21.2,-1,7.95),(10.1,-1,7.95)],ROOF,(0,),lod)
    roof(m,[(10.1,-1,7.95),(21.2,-1,7.95),(27.0,5.45,3.24),(10.1,5.45,3.24)],ROOF,(2,),lod)
    roof(m,[(27.0,-7.55,3.5),(27.0,5.45,3.24),(21.2,-1,7.95)],ROOF,(0,),lod)
    vface(10.22,[(-6.0,3.0),(5.6,3.0),(5.6,main(5.6)-.14),(-.5,8.2),(-6.0,main(-6)-.14)],1)
    front(10.2,16.8,5.1,3.24,[double(13.4,w=2.3)],SID,(False,False))
    dormer(13.6,4.35,5.78,4.98,zf4,1.5,4.3,4.84,.9)
    front(16.8,18.5,5.5,3.2,[O(17.68,1.38,FF,FF+2.5,'door',leaf=LEAF,side=.3,transom=.36)],SID)
    sidewall(16.8,5.1,5.5,3.2,-1)
    m.box(16.8,18.496,5.52,8.0,FOOT,FF-.012,'concrete','#a9a69c','d')
    roof(m,[(16.65,5.3,3.62),(18.48,5.3,3.62),(18.48,8.3,3.05),(16.65,8.3,3.05)][::-1],ROOF,(0,3),lod,t=.13)
    m.tube((17.0,7.8,FF),(17.0,7.8,2.93),.12,.1,10 if not lod else 5,'paint',WHITE,False)
    if not lod:
        m.box(16.9,18.4,8.002,8.36,FOOT,FF-.17,'concrete','#a29f95','d')
        lamp(m,19.2,8.83,1.95,0,1);lamp(m,25.9,8.83,1.95,0,1)
    # its gable over the garage
    uc=22.55;he=4.4;ze=6.45-he*.72
    roof(m,[(uc-he,.0,ze),(uc,.0,6.45),(uc,9.1,6.45),(uc-he,9.1,ze)],ROOF,(2,3),lod)
    roof(m,[(uc,.0,6.45),(uc+he,.0,ze),(uc+he,9.1,ze),(uc,9.1,6.45)],ROOF,(1,2),lod)
    wall(m,(26.65,8.8),(18.5,8.8),FOOT,[(0,3.35),(26.65-uc,6.29),(8.15,6.29-(uc-18.5)*.72)],SID2,
         [O(26.65-uc,4.9,.08,2.36,'garage',leaf=GAR),O(26.65-uc,.6,4.5,5.1,'louvre')],lod,corners=(True,True),band=(3.0,.18))
    sidewall(18.5,5.5,8.8,3.34,-1,c=SID2)
    # ------------------------------------------------ back walls
    for a,b,i in ((-27.5,-21.3,0),(-14.2,-9.0,1),(-2.0,3.2,2)):
        c=(a+b)/2;x1,x2=c-1.2,c+1.25
        back(a,b,-6.1,4.2,[O(x1,1.75,.95,2.45,lights=2),O(x2,1.8,FF,FF+2.15,'french',lights=2,cols=3),
              O(x1,1.6,3.3,3.86,lights=2,cols=3,rows=1),O(x2,1.6,3.3,3.86,lights=2,cols=3,rows=1)],SID,(i==0,False))
        deck(m,a+.7 if i==0 else a+.06,b-.06,-8.35,-6.14,FF-.02,FOOT,DECK,lod=lod)
        if not lod:
            plank(m,(a+1.0 if i==0 else a+.4,-8.2,FF+.45),(b-1.9,-8.2,FF+.45),.32,.07,DECK,'wood')
            for x in (a+1.2 if i==0 else a+.6,b-2.1):m.box(x,x+.1,-8.25,-8.15,FF-.02,FF+.42,'wood',DECK,'du')
            lamp(m,b-.35,-6.12,2.1,0,-1)
        if i<2:                                                       # striped awning
            for k in range(9 if not lod else 1):
                w=4.4/(9 if not lod else 1);x=c-2.2+k*w
                m.poly([(x,-6.13,3.02),(x,-7.25,2.68),(x+w,-7.25,2.68),(x+w,-6.13,3.02)],'paint','#d9d3bd' if k%2 else '#cfc6a8')
                m.poly([(x,-6.13,2.99),(x+w,-6.13,2.99),(x+w,-7.25,2.65),(x,-7.25,2.65)],'paint','#c4bda4')
                m.poly([(x,-7.25,2.5),(x+w,-7.25,2.5),(x+w,-7.25,2.68),(x,-7.25,2.68)],'paint','#d9d3bd' if k%2 else '#cfc6a8')
                m.poly([(x+w,-7.245,2.5),(x,-7.245,2.5),(x,-7.245,2.65),(x+w,-7.245,2.65)],'paint','#c4bda4')
    for u,s,c in ((-21.3,-1,SID),(-14.2,1,SID),(-9.0,-1,SID2),(-2.0,1,SID2),(3.2,-1,SID)):sidewall(u,-8.4,-6.1,3.2,s,c=c)
    back(10.2,13.3,-8.4,3.2,[O(11.75,1.0,1.0,2.4)],SID,(False,True))
    sidewall(13.3,-8.4,-7.2,3.2,1)
    back(13.3,26.7,-7.2,3.5,[O(15.4,1.9,.92,2.42,lights=2),O(18.7,1.8,FF,FF+2.15,'french',lights=2),O(22.0,1.9,.92,2.42,lights=2),
          O(24.9,1.0,1.0,2.4)],SID,(False,True))
    m.box(16.4,23.6,-9.7,-7.22,FOOT,.08,'concrete','#a4897a','d')
    roof(m,[(10.22,-8.75,3.14),(13.55,-8.75,3.14),(13.55,-7.2,3.5),(10.22,-7.2,3.5)],ROOF,(0,1),lod,t=.13)
    for a,b in ((-21.55,-13.95),(-9.25,-1.75),(2.95,10.22)):
        roof(m,[(a,-8.75,3.14),(b,-8.75,3.14),(b,-7.78,3.68),(a,-7.78,3.68)],ROOF,(0,1,3),lod,t=.13)
    # ------------------------------------------------ end walls
    wall(m,(-27.5,5.6),(-27.5,-6.1),FOOT,[(0,main(5.6)-.14),(6.1,8.2),(11.7,main(-6.1)-.14)],SID,
         [O(2.6,1.0,.95,2.42),O(9.0,1.0,.95,2.42),O(4.4,.98,4.25,5.65),O(7.8,.98,4.25,5.65),O(6.1,.56,6.6,7.16,'louvre')],lod,corners=(True,True))
    sidewall(26.7,-7.2,5.1,3.36,1,[O(-4.6,1.0,.95,2.42),O(-1.4,1.9,.95,2.42,lights=2),O(2.6,1.0,.95,2.42)],cor=(True,False))
    sidewall(26.65,5.1,8.8,3.3,1,[O(7.0,.95,1.2,2.3)],c=SID2,cor=(False,True))
    if lod:return
    # ------------------------------------------------ gutters, downpipes, hatches, air units, pipes
    for a,b,v,z in ((-27.8,-25.1,5.99,main(5.95)-.1),(-24.0,-23.75,5.99,main(5.95)-.1),(-13.9,-13.75,5.99,main(5.95)-.1),
                    (-27.8,-21.6,-6.39,main(-6.35)-.1),(-13.9,-9.3,-6.39,main(-6.35)-.1),(-1.7,2.9,-6.39,main(-6.35)-.1),(14.0,27.0,-7.59,3.4)):
        plank(m,(a,v,z),(b,v,z),.09,.1,'#cfcdc4')
    for u,v,z in ((-27.38,5.68,3.6),(-27.38,-6.18,3.9),(-13.98,8.07,3.2),(-1.72,8.07,3.2),(10.0,8.07,3.2),(26.55,-7.28,3.3),
                  (-14.32,-8.47,3.0),(-2.12,-8.47,3.0),(10.05,-8.47,3.0),(3.32,-8.47,3.0)):
        plank(m,(u,v,-.25),(u,v,z),.07,.07,'#d3d1c8')
    for u in (-18.6,-5.9,6.5):
        m.poly([(u,-8.46,.5),(u,-9.6,.05),(u+1.2,-9.6,.05),(u+1.2,-8.46,.5)],'paint',HATCH)
        for x,s in ((u,-1),(u+1.2,1)):
            vface_=[(x,-8.46,.5),(x,-9.6,.05),(x,-9.6,-.7),(x,-8.46,-.7)];m.poly(vface_ if s<0 else vface_[::-1],'concrete','#9b988f')
        m.poly([(u,-9.6,-.7),(u+1.2,-9.6,-.7),(u+1.2,-9.6,.05),(u,-9.6,.05)],'concrete','#9b988f')
        plank(m,(u+.6,-8.5,.51),(u+.6,-9.58,.08),.04,.02,shade(HATCH,.7))
    for u,v in ((-16.0,-9.05),(-3.4,-9.05),(9.0,-9.05),(14.6,-7.85)):
        m.box(u-.4,u+.4,v-.35,v+.35,FOOT,.0,'concrete','#98958c','d');m.box(u-.38,u+.38,v-.33,v+.33,.0,.72,'metal','#a7a9a6','d')
        m.tube((u,v,.72),(u,v,.76),.27,.27,10,'metal','#4b4e50')
        for k in range(4):m.box(u-.34,u+.34,v-.34,v-.331,.1+k*.14,.15+k*.14,'metal','#6c6f70','b')
    for u,v,z in ((-10.5,-3.0,main(-3.0)),(1.0,-2.6,main(-2.6)),(19.0,-3.2,zf4(-3.2)),(-25.8,-2.4,main(-2.4))):
        m.tube((u,v,z-.2),(u,v,z+.55),.1,.1,8,'metal','#83868a');m.tube((u,v,z+.55),(u,v,z+.68),.17,.05,8,'metal','#6e7175')

build=turn(draw,ANGLE)
