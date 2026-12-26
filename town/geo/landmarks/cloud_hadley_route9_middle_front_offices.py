"""The white office building with the long front porch on Russell Street (Route 9), Hadley (ma-111384_900059).

MEASURED  2015 laser scan in a frame turned 33 degrees: main gable (ridge 8.65, front eave 5.6, back eave 3.8), three small
          gables on the front slope (the middle one larger), a square cupola (top 10.6), a porch roof about 3.4 the whole
          length of the front with a raised middle part, a small back porch. The scan sits about 0.8 m west-south-west of the
          footprint ring, so the building is set where the scan has it.
FOUND     Looked at only, no pixel used: MassGIS aerials 2021 and 2025 (grey shingles, a white front toward Route 9, clipped
          shrubs, parking behind).
INFERRED  The porch side on Route 9 is the front; a two-storey front with a low back.
MADE UP   Every window and door, the porch columns, cupola louvres, the blank name board. No photograph of this building was found.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_middle_safety import turned,face,q,bx,gwall,windows,holes_of,doorway,slab,band,casing,lamp,downpipe_

NAME='cloud_hadley_route9_middle_front_offices';IDS=['ma-111384_900059']
SID='#cbc9c0';TRIM='#dedcd4';ROOF='#73777a';CONC='#97948c';FOOT=-.8
U0,U1,V0,V1=-16.0,14.7,-7.3,8.1
VR,ZR,K=-1.5,8.65,.49
def z(v):return ZR-abs(v-VR)*K
GAB=((-12.2,2.1,6.55),(-1.1,3.8,7.6),(9.4,2.1,6.55))      # centre, half width, ridge
EF=-7.5                                                  # front eave

def wall(m,p0,p1,wins,lod,doors=(),outline=None,extra=None,foot=FOOT):
    def fn(f,L):
        top=outline(L) if outline else [(L,z(p0[1])-.08),(0,z(p0[1])-.08)]
        gwall(f,[(0,foot),(L,foot),*top],SID,holes_of(wins)+[(x-w/2,x+w/2,0,z1) for x,w,z1,k in doors])
        windows(f,SID,wins,lod,trim=TRIM,frame=TRIM,depth=.12)
        for x,w,z1,k in doors:doorway(f,x,w,0,z1,lod,.2,frame=TRIM,leaves=k,color=SID,trim=TRIM)
        if extra:extra(f,L)
        if lod:return
        bx(f,0,.18,0,.05,foot,top[-1][1],TRIM,'wood','b');bx(f,L-.18,L,0,.05,foot,top[0][1],TRIM,'wood','b')
    face(m,p0,p1,fn)

def walls(m,lod):
    L=U1-U0;cx=GAB[1][0]-U0
    # front, under the porch
    xs=[1.8,4.6,7.4,10.2,L-10.2,L-7.4,L-4.6,L-1.8]
    low=[(x,1.2,.75,2.35,2,1) for x in xs if abs(x-cx)>2.2]
    up=[(x,1.05,3.95,5.05,1,1) for x in xs if abs(x-cx)>2.6]+[(cx+d,1.0,3.95,5.05,1,1) for d in (-1.4,0,1.4)]
    wall(m,(U0,V0),(U1,V0),low+up,lod,[(cx,1.9,2.5,2)])
    # back, one low floor
    Lb=U1-U0;bk=U1-1.0
    ws=[(x,1.15,.85,2.35,1,1) for x in [Lb*(i+.5)/10 for i in range(10)] if abs(x-bk)>2.4]
    wall(m,(U1,V1),(U0,V1),ws,lod,[(bk,1.5,2.3,2)])
    # gable ends
    for p0,p1,side in (((U0,V1),(U0,V0),0),((U1,V0),(U1,V1),1)):
        W=V1-V0
        def outline(L,v0=p0[1],v1=p1[1]):
            return [(L,z(v1)-.08),(abs(VR-v0),ZR-.08),(0,z(v0)-.08)]
        at=abs(VR-p0[1])
        ws=[(x,1.1,.85,2.35,1,1) for x in (2.2,W*.5-1.6,W*.5+1.6,W-2.2)]+[(at+d,1.05,4.1,5.4,1,1) for d in (-1.7,1.7)]+[(at,.8,6.4,7.2,1,0)]
        wall(m,p0,p1,ws,lod,outline=outline)

def porch(m,lod):
    a,b,vo=-17.8,16.3,-9.25;cu=GAB[1][0]
    def roof(u0,u1):
        slab(m,[(u0,vo,3.28),(u1,vo,3.28),(u1,V0,3.72),(u0,V0,3.72)],'roof_asphalt',ROOF,.12,TRIM,lod)
        band(m,(u0,vo,3.28),(u1,vo,3.28),.26,TRIM)
        if not lod:
            band(m,(u0,V0,3.72),(u0,vo,3.28),.2,TRIM);band(m,(u1,vo,3.28),(u1,V0,3.72),.2,TRIM)
    roof(a,cu-3.3);roof(cu+3.3,b)
    # raised middle with its own little pediment
    zr,ze,v1=5.3,4.0,vo-.1
    for s in (-1,1):
        E=(cu+s*3.3,v1,ze),(cu+s*3.3,V0,ze);R=(cu,v1,zr),(cu,V0,zr)
        P=[E[0],R[0],R[1],E[1]] if s<0 else [R[0],E[0],E[1],R[1]]
        slab(m,P,'roof_asphalt',ROOF,.12,TRIM,lod)
        band(m,R[0],E[0],.24,TRIM) if s<0 else band(m,E[0],R[0],.24,TRIM)
        if not lod:band(m,E[1],E[0],.2,TRIM) if s<0 else band(m,E[0],E[1],.2,TRIM)
    m.poly([(cu-3.05,v1+.12,3.75),(cu+3.05,v1+.12,3.75),(cu+3.05,v1+.12,3.98),(cu,v1+.12,5.12),(cu-3.05,v1+.12,3.98)],'clapboard',SID)
    # blank board on the pediment
    if not lod:m.box(cu-1.2,cu+1.2,v1+.06,v1+.11,3.95,4.45,'paint','#6c7a74','')
    # deck, columns, rails
    m.box(a+.1,b-.1,vo+.05,V0,-.6,.06,'concrete',CONC,'d')
    cols=[a+.3+(cu-3.0-a-.3)*i/4 for i in range(5)]+[cu+3.0+(b-.3-cu-3.0)*i/4 for i in range(5)]
    for x in cols:
        top=3.75 if abs(x-cu)<3.2 else 3.06
        m.box(x-.09,x+.09,vo+.2,vo+.38,-.02,top,'wood',TRIM,'d' if not lod else 'd')
    if lod:return
    for x0,x1 in zip(cols,cols[1:]):
        if x0<cu<x1:continue
        for za in (.45,.92):m.box(x0+.09,x1-.09,vo+.26,vo+.32,za,za+.07,'wood',TRIM,'')
    for x in (cu-1.4,cu+1.4):
        m.box(x-.1,x+.1,V0-.14,V0-.02,1.75,2.15,'paint','#d9d2a8','')

def roof(m,lod):
    a,b,vb=U0-.4,U1+.4,8.5
    for pts in ([(a,EF,z(EF)),(b,EF,z(EF)),(b,VR,ZR),(a,VR,ZR)],[(b,vb,z(vb)),(a,vb,z(vb)),(a,VR,ZR),(b,VR,ZR)]):
        slab(m,pts,'roof_asphalt',ROOF,.14,TRIM,lod)
    band(m,(b,vb,z(vb)),(a,vb,z(vb)),.24,TRIM)
    x=a
    for c,h,_ in GAB:band(m,(x,EF,z(EF)),(c-h,EF,z(EF)),.24,TRIM);x=c+h
    band(m,(x,EF,z(EF)),(b,EF,z(EF)),.24,TRIM)
    for p,r in (((a,VR,ZR),(a,EF,z(EF))),((a,vb,z(vb)),(a,VR,ZR)),((b,EF,z(EF)),(b,VR,ZR)),((b,VR,ZR),(b,vb,z(vb)))):band(m,p,r,.26,TRIM)
    ze,vf=z(EF),EF-.15
    for c,h,zr in GAB:
        vj=VR-(ZR-zr)/K                                  # where its ridge meets the main slope
        m.poly([(c-h,vf,ze),(c,vf,zr),(c,vj,zr),(c-h,EF,ze)],'roof_asphalt',ROOF)
        m.poly([(c,vf,zr),(c+h,vf,ze),(c+h,EF,ze),(c,vj,zr)],'roof_asphalt',ROOF)
        m.poly([(c-h+.25,EF+.1,ze),(c+h-.25,EF+.1,ze),(c,EF+.1,zr-.15)],'clapboard',SID)
        band(m,(c,vf,zr),(c-h,vf,ze),.2,TRIM);band(m,(c+h,vf,ze),(c,vf,zr),.2,TRIM);band(m,(c-h,vf,ze+.02),(c+h,vf,ze+.02),.14,TRIM)
        if not lod:
            w,t=(.4,.56) if h<3 else (.7,.78)
            m.box(c-w-.08,c+w+.08,EF+.04,EF+.09,ze+.12,ze+t,'wood',TRIM,'');m.box(c-w,c+w,EF+.01,EF+.05,ze+.18,ze+t-.06,'glass','#2c3940','')
    # cupola
    c,h=GAB[1][0],1.45
    C=[(c-h,VR-h),(c+h,VR-h),(c+h,VR+h),(c-h,VR+h)]
    for i in range(4):
        def fn(f,L):
            gwall(f,[(0,7.6),(L,7.6),(L,9.75),(0,9.75)],SID)
            q(f,L/2-.55,L/2+.55,8.8,9.5,.012,'#3c4042','wood')
            if not lod:
                casing(f,L/2-.55,L/2+.55,8.8,9.5,TRIM,.09,.05)
                for k in range(3):bx(f,L/2-.55,L/2+.55,.012,.045,8.9+k*.2,9.0+k*.2,'#8d8d86','wood','b')
                bx(f,0,.14,0,.05,7.9,9.6,TRIM,'wood','b');bx(f,L-.14,L,0,.05,7.9,9.6,TRIM,'wood','b')
        face(m,C[i],C[(i+1)%4],fn)
    e=h+.28;E=[(c-e,VR-e,9.75),(c+e,VR-e,9.75),(c+e,VR+e,9.75),(c-e,VR+e,9.75)]
    m.poly(E[::-1],'wood',TRIM)
    for i in range(4):
        m.poly([E[i],E[(i+1)%4],(c,VR,10.65)],'roof_asphalt','#585c5f');band(m,E[i],E[(i+1)%4],.14,TRIM)

def back_porch(m,lod):
    u0,u1,v=-3.6,2.7,9.3
    slab(m,[(u1,v,3.3),(u0,v,3.3),(u0,V1,3.62),(u1,V1,3.62)],'roof_asphalt',ROOF,.12,TRIM,lod)
    band(m,(u1,v,3.3),(u0,v,3.3),.22,TRIM)
    for x in (u0+.3,u1-.3):m.box(x-.08,x+.08,v-.35,v-.19,-.6,3.1,'wood',TRIM,'d')
    m.box(u0+.2,u1-.2,V1,v,-.6,.06,'concrete',CONC,'d')

def draw(m,b,lod,pieces):walls(m,lod);porch(m,lod);roof(m,lod);back_porch(m,lod)
draw.angle=33.0
build=turned(draw)
