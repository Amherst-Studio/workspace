"""Hadley Meadows, the shop and office building on Russell Street (Route 9), Hadley (ma-111088_899719), 2001.

MEASURED  Footprint ring and the 2015 laser scan, in a frame turned 14.5 degrees (the scan sits about 1 m west of the ring and is
          followed): long wing ridge 11.65 running north, eaves 7.9, pitch .45; crossing gable 11.85 over its middle; flat-topped
          two-storey link (8.5) with the slanting face; south block ridge 11.65, eaves about 8.1, pitch .32, its roof running on over
          a bay on the south side; canopy before the slanting face (3.8 falling to 2.8); falling stair roof on the east side.
FOUND     Looked at only, no pixel used: two parking-court photos on a broker's page (jennings-re.com) and one on a listing page
          (cimls.com): pale blue-grey clapboards, dark slate window casings, grey-mauve shingled gable with a half-round louvre, three
          gabled entrance porches on the long wing, the dark canopy and "PASTRY SHOP" sign on the slanting face, "USDA HADLEY SERVICE
          CENTER" in letters on the south block and its small porch. The pastry shop is Greggory's (visithampshirecounty.com).
          MassGIS aerials 2021 and 2025: dark grey shingles, solar panels on the south slope (added since the scan or unseen by it).
INFERRED  The front is the court: west face of the long wing and north face of the south block.
MADE UP   The east and south sides, the back of the link, the north gable end, units on the flat roof.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_middle_safety import turned,face,q,bx,gwall,windows,holes_of,doorway,slab,band,gable_roof,downpipe_,lamp,casing
from letters import sign

NAME='cloud_hadley_route9_middle_meadows';IDS=['ma-111088_899719']
SID='#c1c2c2';SID2='#babbbc';CAS='#43536a';TRIM='#d5d6d2';ROOF='#625f5c';RIB='#6e6b67';SHG='#8b8589';DARKR='#3f4044';CONC='#9a978e';SASH='#d9dad5';FOOT=-1.1
PANEL='#27354a';FLAT='#6d6b68'
UZ=(5.05,6.75);GZ=(.85,2.65)

def one(x,u=True,w=.95):z=UZ if u else GZ;return (x,w,z[0],z[1],0,1)
def two(x,u=True):z=UZ if u else GZ;return (x,2.0,z[0],z[1],1,1)

def wall(m,p0,p1,top,wins,lod,doors=(),color=SID,extra=None,corners=True,foot=FOOT,pipes=()):
    def fn(f,L):
        out=top(L) if callable(top) else [(L,top),(0,top)]
        gwall(f,[(0,foot),(L,foot),*out],color,holes_of(wins)+[(x-w/2,x+w/2,0,z) for x,w,z,n in doors])
        windows(f,color,wins,lod,trim=CAS,frame=SASH,depth=.14)
        for x,w,z,n in doors:
            doorway(f,x,w,0,z,lod,.2,frame=SASH,leaves=n,trim=TRIM)
            if not lod:
                for i in range(n):bx(f,x-w/2+i*w/n+.1,x-w/2+(i+1)*w/n-.1,-.2,-.175,.25,.99,SASH,'wood','b')
        if extra:extra(f,L)
        if lod:return
        t=.2
        for a,b in sorted([(x-w/2-.14,x+w/2+.14) for x,w,z,n in doors])+[(L-.2,L)]:
            if a-t>.1:bx(f,t,a,0,.04,foot,.2,CONC,'concrete','b')
            t=max(t,b)
        if corners:
            bx(f,0,.16,0,.045,foot,out[-1][1],TRIM,'wood','b');bx(f,L-.16,L,0,.045,foot,out[0][1],TRIM,'wood','b')
        for x in pipes:downpipe_(f,x,min(out[0][1],out[-1][1]))
    face(m,p0,p1,fn)

def porch(f,x,lod,w=3.3,d=1.7,ze=2.85,peak=4.05):
    """Small gabled entrance porch on two posts (wall frame)."""
    a,b=x-w/2,x+w/2
    slab(f,[(a-.15,-d-.15,ze),(x,-d-.15,peak),(x,0,peak),(a-.15,0,ze)],'roof_asphalt',DARKR,.1,TRIM,lod)
    slab(f,[(x,-d-.15,peak),(b+.15,-d-.15,ze),(b+.15,0,ze),(x,0,peak)],'roof_asphalt',DARKR,.1,TRIM,lod)
    f.poly([(a,-d,ze-.05),(b,-d,ze-.05),(x,-d,peak-.11)],'clapboard',TRIM)
    if lod:return
    band(f,(a-.15,-d-.15,ze),(x,-d-.15,peak),.16);band(f,(x,-d-.15,peak),(b+.15,-d-.15,ze),.16)
    bx(f,a,b,d-.14,d+.04,ze-.3,ze-.05,TRIM,'wood','')
    for s in (a+.05,b-.19):bx(f,s,s+.14,0,d-.14,ze-.3,ze-.05,TRIM,'wood','b')
    for s in (a+.2,b-.2):
        f.tube((s,-d+.05,0),(s,-d+.05,ze-.3),.085,n=8,slot='wood',color=TRIM,caps=False)
        bx(f,s-.12,s+.12,d-.17,d+.07,0,.18,TRIM,'wood','d')
    bx(f,a-.1,b+.1,0,d+.25,-.6,.03,CONC,'concrete','bd')

def west(m,lod):
    """The court side of the long wing."""
    # north part
    def ex(f,L):
        porch(f,3.0,lod)
        if not lod:lamp(f,4.5,2.0)
    wall(m,(-.3,40.2),(-.3,24.9),7.9,[two(1.7),one(4.5),one(6.7),one(8.9),one(11.1),one(13.3),one(1.0,False,.8),one(7.0,False),one(9.2,False),one(11.4,False),one(13.6,False)],
        lod,doors=[(3.0,1.7,2.35,2)],extra=ex,pipes=(14.95,))
    # the crossing gable
    L=13.7
    def gab(f,L):
        porch(f,7.3,lod)
        c=L/2;za=7.95
        f.poly([(0,-.05,za),(L,-.05,za),(c,-.05,11.72)],'wall_shingle',SHG)
        r=.85;z=9.55;P=[(c+r*math.cos(math.pi*i/8),-.085,z+r*.95*math.sin(math.pi*i/8)) for i in range(9)]
        f.poly(P,'metal','#c9cac4')
        if lod:return
        bx(f,0,L,0,.14,7.72,7.98,TRIM,'wood','b')
        for i in range(1,5):
            h=r*.95*i/5.2;w=r*math.sqrt(1-(h/(r*.95))**2)-.04;bx(f,c-w,c+w,.085,.1,z+h,z+h+.04,'#8f908c','metal','b')
        for a,b in zip(P,P[1:]):f.tube((a[0],-.1,a[2]),(b[0],-.1,b[2]),.05,n=4,slot='wood',color=TRIM,caps=False)
        bx(f,c-r-.08,c+r+.08,0,.11,z-.1,z,TRIM,'wood','b')
    wall(m,(-1.7,24.9),(-1.7,11.2),7.9,[one(2.1),one(4.4),two(6.9),one(9.4),one(11.6),one(2.1,False),one(4.4,False),one(9.9,False),one(11.8,False)],
        lod,doors=[(7.3,1.7,2.35,2)],extra=gab,pipes=(.35,13.35))
    wall(m,(-.3,24.9),(-1.7,24.9),7.9,[],lod);wall(m,(-1.7,11.2),(-.3,11.2),7.9,[],lod)
    # south part
    def ex2(f,L):porch(f,8.7,lod,3.0)
    wall(m,(-.3,11.2),(-.3,-3.1),7.9,[one(1.6),one(4.3),one(7.1),one(9.9),one(12.6),one(1.6,False),one(4.3,False),one(12.6,False)],lod,doors=[(8.7,1.1,2.35,1)],extra=ex2,pipes=(.3,))

def slant(m,lod):
    """The pastry shop's face in the link."""
    p0,p1=(-.3,-3.1),(-6.2,-10.0);L0=math.dist(p0,p1)
    wins=[one(1.8),one(4.5),one(7.3),(1.75,2.3,.75,2.55,2,1),(4.4,2.3,.75,2.55,2,1)]
    def ex(f,L):
        zw,ze,d=3.75,2.85,2.35
        slab(f,[(.15,-d,ze),(L-.05,-d,ze),(L-.05,0,zw),(.15,0,zw)],'roof_asphalt',DARKR,.12,TRIM,lod)
        band(f,(.15,-d,ze),(L-.05,-d,ze),.22);band(f,(.15,0,zw),(.15,-d,ze),.2);band(f,(L-.05,-d,ze),(L-.05,0,zw),.2)
        for x in (.45,3.1,5.75,L-.35):f.tube((x,-d+.15,0),(x,-d+.15,ze-.2),.07,n=4 if lod else 8,slot='wood',color=TRIM,caps=False)
        # sign board with a rounded middle
        c=L/2;bx(f,c-1.85,c+1.85,0,.09,3.9,4.55,'#232527','paint','b')
        P=[(c+.55*math.cos(math.pi*i/6),-.09,4.55+.36*math.sin(math.pi*i/6)) for i in range(7)];f.poly(P,'paint','#232527')
        sign(f,'PASTRY SHOP',c,-.095,4.05,.34,0,.02,'paint','#dedbd0',style='serif',lod=lod)
        if lod:return
        bx(f,0,L,0,d+.2,-.6,.025,CONC,'concrete','bd')
        for x in (5.2,):
            f.tube((x,-1.7,0),(x,-1.7,.72),.04,n=5,slot='metal',color='#33363a',caps=False);f.tube((x,-1.7,.72),(x,-1.7,.75),.42,n=10,slot='metal',color='#33363a')
            for s in (-.7,.7):
                bx(f,x+s-.2,x+s+.2,1.5,1.9,.43,.47,'#33363a','metal','');bx(f,x+s-.2,x+s+.2,1.5,1.54,.47,.9,'#33363a','metal','')
                for dx in (-.17,.17):
                    for dy in (1.52,1.86):f.tube((x+s+dx,-dy,0),(x+s+dx,-dy,.43),.018,n=4,slot='metal',color='#33363a',caps=False)
    wall(m,p0,p1,8.5,wins,lod,doors=[(7.0,1.7,2.4,2)],color=SID,extra=ex)

def south_block(m,lod):
    zr,vr,k=11.65,-21.2,.317;z=lambda v:zr-k*abs(v-vr)
    # north face: the service centre
    def usda(f,L):
        porch(f,10.0,lod,2.9,1.3,2.9,3.95)
        sign(f,'USDA HADLEY SERVICE CENTER',4.6,-.02,3.55,.33,0,.035,'paint','#202227',style='serif',lod=lod)
        if lod:return
        lamp(f,8.0,2.0);bx(f,6.9,7.2,0,.05,1.3,1.75,'#2f4f86','paint','b')
    wall(m,(-6.2,-10.0),(-28.2,-10.0),z(-10.0)-.04,[one(2.1),one(4.4),one(7.0),two(10.2),one(13.6),two(18.0),one(2.1,False),one(4.4,False),one(7.0,False),two(18.0,False)],
        lod,doors=[(10.0,1.05,2.35,1)],extra=usda,pipes=(21.6,))
    # gable ends
    def gable(v0,v1):
        mid=(vr-v0)*(1 if v1>v0 else -1)
        return lambda L:[(L,z(v1)-.04),(mid,zr-.05),(0,z(v0)-.04)]
    wall(m,(-28.2,-10.0),(-28.2,-32.3),gable(-10.0,-32.3),[one(x,u) for x in (3.2,7.4,14.9,19.1) for u in (True,False)]+[two(11.15)],lod,doors=[(11.15,1.1,2.35,1)],color=SID2)
    wall(m,(-1.6,-19.2),(-1.6,-10.0),gable(-19.2,-10.0),[],lod,corners=False)
    wall(m,(-1.6,-32.3),(-1.6,-19.2),gable(-32.3,-19.2),[one(x,u) for x in (2.5,6.5,10.5) for u in (True,False)],lod)
    # south side with its bay
    wall(m,(-28.2,-32.3),(-22.6,-32.3),z(-32.3)-.04,[one(1.7,True),one(3.9,True),one(1.7,False),one(3.9,False)],lod,color=SID)
    wall(m,(-22.6,-32.3),(-22.6,-35.4),lambda L:[(L,z(-35.4)-.04),(0,z(-32.3)-.04)],[],lod,color=SID2)
    wall(m,(-22.6,-35.4),(-15.6,-35.4),z(-35.4)-.04,[one(1.6),two(4.9),one(1.6,False)],lod,doors=[(4.9,1.7,2.35,2)],color=SID2,
         extra=lambda f,L:porch(f,4.9,lod,2.6,.9,2.75,3.55))
    wall(m,(-15.6,-35.4),(-15.6,-32.3),lambda L:[(L,z(-32.3)-.04),(0,z(-35.4)-.04)],[],lod,color=SID2)
    wall(m,(-15.6,-32.3),(-1.6,-32.3),z(-32.3)-.04,[one(x,u) for x in (2.0,4.6,7.8,11.8) for u in (True,False)],lod,doors=[(9.8,1.1,2.35,1)],pipes=(.3,13.7))
    gable_roof(m,'u',-28.55,-1.25,vr,(z(-32.7),z(-9.65)),zr,11.5,11.55,lod,ROOF,RIB,0,'roof_asphalt')
    slab(m,[(-22.95,-35.75,z(-35.75)),(-15.25,-35.75,z(-35.75)),(-15.25,-32.6,z(-32.6)+.004),(-22.95,-32.6,z(-32.6)+.004)],'roof_asphalt',ROOF,.12,TRIM,lod)
    band(m,(-22.95,-35.75,z(-35.75)),(-15.25,-35.75,z(-35.75)),.2)
    # solar panels on the south slope
    cols,rows=(1,1) if lod else (18,4);u0,u1,v0,v1=-27.6,-3.2,-31.6,-23.0
    du,dv=(u1-u0)/cols,(v1-v0)/rows
    for i in range(cols):
        for j in range(rows):
            a,b=u0+i*du+.04,u0+(i+1)*du-.04;c,d=v0+j*dv+.05,v0+(j+1)*dv-.05
            m.poly([(a,c,z(c)+.12),(b,c,z(c)+.12),(b,d,z(d)+.12),(a,d,z(d)+.12)],'glass',PANEL)

def long_wing(m,lod):
    zr,uc,k=11.65,8.05,.45;ze=zr-k*8.35
    # east side
    wall(m,(16.8,-4.2),(16.8,10.0),7.9,[one(x,u) for x in (2.0,4.6,7.2,9.8,12.4) for u in (True,False)],lod,doors=[(13.4,1.0,2.3,1)],color=SID2,pipes=(.3,))
    wall(m,(16.8,10.0),(19.0,10.0),3.5,[],lod,color=SID2)
    wall(m,(19.0,11.2),(19.0,24.6),7.9,[one(x,u) for x in (2.0,4.6,8.8,11.4) for u in (True,False)]+[two(6.7)],lod,doors=[(6.7,1.1,2.35,1)],color=SID2,
         extra=lambda f,L:f.poly([(0,-.02,7.9),(L,-.02,7.9),(L/2,-.02,11.72)],'wall_shingle',SHG))
    wall(m,(16.4,11.2),(19.0,11.2),7.9,[],lod,color=SID2);wall(m,(19.0,24.6),(16.4,24.6),7.9,[],lod,color=SID2)
    wall(m,(19.0,10.0),(19.0,11.2),3.5,[],lod,color=SID2,corners=False)
    m.poly([(16.8,10.0,3.5),(19.0,10.0,3.5),(19.0,11.2,3.5),(16.8,11.2,3.5)],'roof_membrane',FLAT)
    wall(m,(16.5,24.6),(16.5,40.2),7.9,[one(x,u) for x in (8.0,10.6,13.2) for u in (True,False)]+[one(2.0),one(4.6)],lod,doors=[(2.3,1.0,2.3,1)],color=SID2,pipes=(15.3,))
    # covered stair on the east side: roof falling to the north, posts, flight
    A,B=(24.6,7.95),(31.0,5.2)
    slab(m,[(16.45,A[0],A[1]),(19.0,A[0],A[1]),(19.0,B[0],B[1]),(16.45,B[0],B[1])],'roof_asphalt',ROOF,.14,TRIM,lod)
    band(m,(19.0,A[0],A[1]),(19.0,B[0],B[1]),.24)
    for v in (26.7,30.7):
        m.box(18.75,18.95,v-.1,v+.1,-.6,A[1]+(B[1]-A[1])*(v-A[0])/(B[0]-A[0])-.12,'wood',TRIM,'du')
    if not lod:
        n=20
        for i in range(n):
            v=30.9-i*.31;h=(i+1)*4.1/n
            m.box(16.55,18.6,v-.31,v,max(-.4,h-.4),h,'wood','#8b8578','')
        for v,z0 in ((30.9,.2),(27.8,2.25),(24.75,4.3)):m.tube((18.62,v,z0),(18.62,v,z0+1.0),.04,n=5,slot='metal',color='#3a3d40')
        m.tube((18.62,30.9,1.2),(18.62,24.75,5.3),.04,n=5,slot='metal',color='#3a3d40')
    # north end
    wall(m,(16.5,40.2),(-.3,40.2),lambda L:[(L,7.86),(L/2,zr-.05),(0,7.86)],[one(x,u) for x in (3.0,6.0,10.8,13.8) for u in (True,False)],lod,color=SID2)
    # south gable, standing above the flat roof of the link
    def sg(f,L):gwall(f,[(0,7.3),(L,7.3),(L,7.86),(L/2,zr-.05),(0,7.86)],SID)
    face(m,(-.3,-4.2),(16.5,-4.2),sg)
    gable_roof(m,'v',-4.55,40.5,uc,(ze-.16,ze-.16),zr,8.72,8.72,lod,ROOF,RIB,0,'roof_asphalt')
    # crossing gable
    gable_roof(m,'u',-2.05,19.35,17.9,(11.85-.575*7.25,)*2,11.85,7.25,7.25,lod,ROOF,RIB,0,'roof_asphalt')

def link(m,lod):
    wall(m,(-1.6,-19.2),(4.4,-19.2),8.5,[one(1.5),one(4.2),one(1.5,False)],lod,doors=[(4.2,1.05,2.3,1)],color=SID2)
    wall(m,(4.4,-19.2),(4.4,-8.6),8.5,[one(x,u) for x in (2.2,5.3,8.4) for u in (True,False)],lod,color=SID2,pipes=(10.2,))
    wall(m,(4.4,-8.6),(16.8,-8.6),8.5,[one(x,u) for x in (2.0,5.2,8.4,10.8) for u in (True,False)],lod,color=SID2)
    wall(m,(16.8,-8.6),(16.8,-4.2),8.5,[one(2.2),one(2.2,False)],lod,color=SID2)
    P=[(-6.2,-10.0),(-1.6,-10.0),(-1.6,-19.2),(4.4,-19.2),(4.4,-8.6),(16.8,-8.6),(16.8,-4.2),(-.3,-4.2),(-.3,-3.1)]
    m.poly([(u,v,8.32) for u,v in P],'roof_membrane',FLAT)
    if lod:
        m.box(.6,3.0,-18.0,-15.6,8.32,9.75,'metal_panel','#a4a7a2','d');return
    for a,b in ((P[-1],P[0]),(P[2],P[3]),(P[3],P[4]),(P[4],P[5]),(P[5],P[6])):
        def fn(f,L):bx(f,0,L,-.22,.06,8.44,8.56,TRIM,'metal','')
        face(m,a,b,fn)
    for u,v,w,d,h in ((1.8,-16.8,2.4,2.4,1.45),(12.0,-6.4,1.8,1.3,.8),(8.0,-6.4,1.0,1.0,.6)):
        m.box(u-w/2,u+w/2,v-d/2,v+d/2,8.32,8.32+h,'metal_panel','#a4a7a2','d');m.tube((u,v,8.32+h),(u,v,8.32+h+.1),min(w,d)*.3,n=10,slot='metal',color='#5c605f')

def draw(m,b,lod,pieces):west(m,lod);slant(m,lod);south_block(m,lod);long_wing(m,lod);link(m,lod)
draw.angle=14.5
build=turned(draw)
