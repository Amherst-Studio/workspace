"""The long red office block behind the front building, Russell Street, Hadley (ma-111390_900168).

MEASURED  2015 laser scan in a frame turned 94.5 degrees (u runs north, v west): one plain gable roof 62 by 19 m, eaves about
          6, ridge about 8.9, a small cupola in the middle of the ridge (top 11.1). The roof sits about 1.3 m west of the
          footprint ring, so the building is set where the scan has it.
FOUND     Looked at only, no pixel used: MassGIS aerials 2021 and 2025 (grey shingles, a red-brown east wall, a walk with
          dark breaks along the west side, small vents, air units on the east). OpenStreetMap: several office suites.
INFERRED  Two floors of suites entered from the west, the side with the parking lot.
MADE UP   Every window and door, the hoods, the blank name boards, the white trim. No photograph of this building was found.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_middle_safety import turned,face,q,bx,gwall,windows,holes_of,doorway,slab,band,lamp,downpipe_

NAME='cloud_hadley_route9_middle_long_offices';IDS=['ma-111390_900168']
RED='#83524b';TRIM='#d3d0c8';ROOF='#8a8c8b';CONC='#97948c';FOOT=-.6
U0,U1,V0,V1=-30.7,30.4,-7.9,10.55
VR,ZR,K=1.25,8.95,.308
def z(v):return ZR-abs(v-VR)*K

def wall(m,p0,p1,wins,lod,doors=(),outline=None,extra=None):
    def fn(f,L):
        top=outline(L) if outline else [(L,z(p0[1])-.08),(0,z(p0[1])-.08)]
        gwall(f,[(0,FOOT),(L,FOOT),*top],RED,holes_of(wins)+[(x-w/2,x+w/2,0,z1) for x,w,z1,k in doors])
        windows(f,RED,wins,lod,trim=TRIM,frame=TRIM,depth=.12)
        for x,w,z1,k in doors:doorway(f,x,w,0,z1,lod,.2,frame=TRIM,leaves=k,color=RED,trim=TRIM)
        if extra:extra(f,L)
        if lod:return
        bx(f,0,.18,0,.05,FOOT,top[-1][1],TRIM,'wood','b');bx(f,L-.18,L,0,.05,FOOT,top[0][1],TRIM,'wood','b')
    face(m,p0,p1,fn)

def walls(m,lod):
    L=U1-U0;n=8;step=L/n
    # west, the entrance side: a door to each pair of bays, a window either side, a row above
    doors=[(step*(i+.5),1.15,2.35,1) for i in range(n)]
    wins=[(x+s*2.1,1.15,.9,2.3,1,1) for x,*_ in doors for s in (-1,1)]+[(x+s*1.9,1.15,3.9,5.3,1,1) for x,*_ in doors for s in (-1,1)]
    def west(f,L):
        for i,(x,w,z1,k) in enumerate(doors):
            slab(f,[(x-1.0,-.9,2.65),(x+1.0,-.9,2.65),(x+1.0,0,3.0),(x-1.0,0,3.0)],'roof_asphalt',ROOF,.1,TRIM,lod)
            band(f,(x-1.0,-.9,2.65),(x+1.0,-.9,2.65),.14,TRIM)
            if lod:continue
            bx(f,x-.55,x+.55,0,.05,3.15,3.55,'#bebbb1','paint','b')
            bx(f,x-1.0,x+1.0,0,1.2,-.3,.06,CONC,'concrete','b');lamp(f,x+.85,1.9)
        if not lod:
            for i in range(1,n):
                if i%2==0:downpipe_(f,step*i,z(V1)-.15,0)
    wall(m,(U1,V1),(U0,V1),wins,lod,doors,extra=west)
    # east, over the fenced yard: an even row on each floor, two back doors, air units
    xs=[L*(i+.5)/16 for i in range(16)];back=(3,12)
    wins=[(x,1.15,.9,2.3,1,1) for i,x in enumerate(xs) if i not in back]+[(x,1.15,3.9,5.3,1,1) for x in xs]
    def east(f,L):
        if lod:return
        for i in back:bx(f,xs[i]-.7,xs[i]+.7,0,1.0,-.45,.06,CONC,'concrete','b');lamp(f,xs[i]+.85,1.9)
        for i in (1,5,6,9,14):bx(f,xs[i]+1.3,xs[i]+2.2,.25,1.0,-.45,.55,'#a9aba6','metal','')
    wall(m,(U0,V0),(U1,V0),wins,lod,[(xs[i],1.0,2.3,1) for i in back],extra=east)
    # gable ends
    for p0,p1 in (((U0,V1),(U0,V0)),((U1,V0),(U1,V1))):
        vals=(p0[1],p1[1])
        def outline(L,v0=vals[0],v1=vals[1]):
            at=abs(VR-v0)
            return [(L,z(v1)-.08),(at,ZR-.08),(0,z(v0)-.08)]
        W=V1-V0
        ws=[(x,1.15,.9,2.3,1,1) for x in (2.4,6.4,W-6.4,W-2.4)]+[(x,1.15,3.9,5.3,1,1) for x in (2.4,6.4,W/2,W-6.4,W-2.4)]+[(W/2,.9,6.5,7.3,1,0)]
        wall(m,p0,p1,ws,lod,[(W/2,1.2,2.35,1)],outline)

def roof(m,lod):
    a,b,va,vb=U0-.5,U1+.35,-8.4,11.1
    for pts in ([(a,va,z(va)),(b,va,z(va)),(b,VR,ZR),(a,VR,ZR)],[(b,vb,z(vb)),(a,vb,z(vb)),(a,VR,ZR),(b,VR,ZR)]):
        slab(m,pts,'roof_asphalt',ROOF,.14,TRIM,lod)
    band(m,(a,va,z(va)),(b,va,z(va)),.24,TRIM);band(m,(b,vb,z(vb)),(a,vb,z(vb)),.24,TRIM)
    for p,r in (((a,VR,ZR),(a,va,z(va))),((a,vb,z(vb)),(a,VR,ZR)),((b,va,z(va)),(b,VR,ZR)),((b,VR,ZR),(b,vb,z(vb)))):band(m,p,r,.26,TRIM)
    # the little cupola and two vents
    m.box(-.8,.8,VR-.8,VR+.8,8.6,10.25,'clapboard',TRIM,'d')
    if not lod:
        for s in (-1,1):
            m.box(-.5,.5,VR+s*.8-.02,VR+s*.8+.02,9.3,10.0,'wood','#55585a','')
            m.box(s*.8-.02,s*.8+.02,VR-.5,VR+.5,9.3,10.0,'wood','#55585a','')
    E=[(-1.05,VR-1.05,10.25),(1.05,VR-1.05,10.25),(1.05,VR+1.05,10.25),(-1.05,VR+1.05,10.25)]
    m.poly(E[::-1],'wood',TRIM)
    for i in range(4):m.poly([E[i],E[(i+1)%4],(0,VR,11.2)],'roof_asphalt','#5d6062')
    if not lod:
        for u in (-16.5,15.5):m.box(u-.25,u+.25,VR-.25,VR+.25,8.8,9.35,'metal','#7c807f','d')

def draw(m,b,lod,pieces):walls(m,lod);roof(m,lod)
draw.angle=94.5
build=turned(draw)
