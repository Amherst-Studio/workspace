"""The red barn of the Amherst Farm Winery on Belchertown Road (Route 9), East Amherst (toa-16300): a long grey
gable roof with a square cupola, a saltbox shed to the north-west, a narrower wing and a two-storey gable block
towards the road, and a low-pitched wing to the south. The giant wine barrel with the name stands by the road end.
Listings call the business closed; the building stands on the recent aerial picture.

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-16300.npz), planes fitted in a frame turned
          32.6 degrees: main ridge 9.73 (slopes 0.63, eaves 5.8 and 6.1), the north slope running down to 2.5 over
          the shed; cupola 3.2 x 3.0 m, top 12.0, something thin to 13.1; south wing ridge 4.96, eaves 3.7;
          lean-to 4.6 to 3.9; north-east wing ridge 6.65; road-end block ridge 8.45 with a cross gable 8.6.
          SEAT -0.9: the scan's own ground along the walls stands 0.81 to 1.23 m (quartiles, median 1.05, 59
          points) above the game's ground in scan/ground-college-and-southeast.txt, so the model is let down.
FOUND     Which building, by position: OpenStreetMap way 217237758 (winery, same place).
          Old post-and-beam dairy barn, saved from the Quabbin flooding, tasting room with a gift shop inside:
          https://archives.beveragebusiness.com/2012/09/a-pioneer-valley-cluster/
          "Red barn" on Route 9 with a giant barrel out front, patio:
          https://blog.corkhounds.com/2019/11/27/exploring-dog-friendly-vineyards-in-connecticut-and-massachusetts/
          (its photo: dark brown barrel, black hoops, AMHERST FARM WINERY in white serif letters).
          Grey roofs and the plan of the wings: Esri World Imagery. Closed: search listings only, less sure.
INFERRED  Two levels in the main barn, floor at the higher ground on the east, stone base to the west and south;
          the paved terrace at the south-west end (the scan has a level 1.2 m surface there).
MADE UP   Every window, door and their places (no picture of the barn itself was found), trim, steps, lamps,
          vents, gutters, the signs on the barn, the cupola's louvres and vane, the barrel's place and size.
"""
import math
import numpy as np
from mesh import Mesh
from letters import sign, width

NAME='cloud_college_and_southeast_farm_winery'; IDS=['toa-16300']; SEAT={'toa-16300':-.9}

RED='#7e3129'; RED2='#75302a'; TRIM='#dcd8cc'; GLASS='#2f3e47'; GLASS2='#46555e'; STONE='#8b877e'; CONC='#a09e96'
ROOF='#545955'; ROOF2='#5b605b'; DARK='#2b2a28'; METAL='#8f9497'; WOOD='#7a6248'; BARREL='#4a2c22'; HOOP='#1f1d1c'
ZB=-.8; F=1.2; FS=.65
ANG=math.radians(32.6)

def q(f,x0,x1,z0,z1,d,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

def wall(f,L,top,ops,base,lod):
    """Red boards from ZB to the roof line top=[(x,z),...], holes ops; stone below the floor height base."""
    T=lambda x: float(np.interp(x,[p[0] for p in top],[p[1] for p in top]))
    cuts=sorted({0,L,*[p[0] for p in top],*[o[0] for o in ops],*[o[1] for o in ops]})
    cuts=[c for c in cuts if 0<=c<=L]
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003: continue
        z=ZB
        holes=sorted((o for o in ops if o[0]<a+.001 and o[1]>b-.001),key=lambda o:o[2])
        def band(z0,z1):
            if base is not None and z0<base<z1: q(f,a,b,z0,base,0,STONE,'stone'); q(f,a,b,base,z1,0,RED,'board_batten')
            elif base is not None and z1<=base: q(f,a,b,z0,z1,0,STONE,'stone')
            else: q(f,a,b,z0,z1,0,RED,'board_batten')
        for o in holes: band(z,o[2]); z=o[3]
        za,zc=T(a),T(b)
        low=min(za,zc)
        if base is not None and z<base: band(z,base); z=base
        if low>z: q(f,a,b,z,low,0,RED,'board_batten'); z=low
        pts=[(a,0,z),(b,0,z)]
        if zc>z+.002: pts.append((b,0,zc))
        if za>z+.002: pts.append((a,0,za))
        if len(pts)>2: f.poly(pts,'board_batten',RED)

def reveal(f,x0,x1,z0,z1,dp):
    for P in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(P,'paint',TRIM)

def window(f,x0,x1,z0,z1,lod):
    if lod: q(f,x0,x1,z0,z1,.03,GLASS,'glass'); return
    dp=.11
    reveal(f,x0,x1,z0,z1,dp); q(f,x0,x1,z0,z1,-dp,GLASS,'glass')
    bx(f,x0-.09,x0+.04,0,.04,z0,z1,TRIM); bx(f,x1-.04,x1+.09,0,.04,z0,z1,TRIM)
    bx(f,x0-.12,x1+.12,0,.06,z1,z1+.13,TRIM); bx(f,x0-.12,x1+.12,0,.09,z0-.09,z0,TRIM)
    xm=(x0+x1)/2; zm=(z0+z1)/2
    bx(f,xm-.025,xm+.025,-dp,-.075,z0,z1,TRIM); bx(f,x0,x1,-dp,-.07,zm-.035,zm+.035,TRIM)
    for z in ((z0+zm)/2,(z1+zm)/2): bx(f,x0,x1,-dp,-.09,z-.012,z+.012,TRIM)

def door(f,x0,x1,z0,lod,double=False,glazed=True,h=2.1):
    z1=z0+h
    if lod: q(f,x0,x1,z0,z1,.03,GLASS if glazed else WOOD,'glass' if glazed else 'paint'); return
    dp=.14
    reveal(f,x0,x1,z0,z1,dp)
    leaves=[(x0,(x0+x1)/2),((x0+x1)/2,x1)] if double else [(x0,x1)]
    for i,(a,b) in enumerate(leaves):
        q(f,a,b,z0,z1,-dp,'#d9d4c6')
        if glazed:
            q(f,a+.13,b-.13,z0+.95,z1-.14,-dp+.012,GLASS,'glass')
            for z in (z0+1.3,z0+1.65): bx(f,a+.13,b-.13,-dp+.012,-dp+.03,z-.015,z+.015,TRIM)
            bx(f,(a+b)/2-.015,(a+b)/2+.015,-dp+.012,-dp+.028,z0+.95,z1-.14,TRIM)
        bx(f,a+.14,b-.14,-dp,-dp+.02,z0+.18,z0+.78,'#c8c2b2')
        x=b-.1 if i==0 else a+.07
        bx(f,x,x+.04,-dp,-dp+.07,z0+.92,z0+1.12,DARK,'metal')
    if double: bx(f,(x0+x1)/2-.012,(x0+x1)/2+.012,-dp,-dp+.035,z0,z1,TRIM)
    bx(f,x0-.14,x0,0,.05,z0,z1,TRIM); bx(f,x1,x1+.14,0,.05,z0,z1,TRIM); bx(f,x0-.18,x1+.18,0,.07,z1,z1+.18,TRIM)
    bx(f,x0-.05,x1+.05,-dp,.08,z0-.07,z0+.012,CONC,'concrete')

def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.03,z,z+.24,DARK,'metal'); bx(f,x-.09,x+.09,.03,.2,z+.02,z+.24,'#e9dcae','lit_glass')
    bx(f,x-.14,x+.14,.03,.25,z+.24,z+.3,DARK,'metal')
def spout(f,x,z0,z1):
    f.tube((x,-.08,z0+.2),(x,-.08,z1),.045,n=6,slot='metal',color=TRIM,caps=False)
    f.tube((x,-.08,z0+.2),(x,-.35,z0+.06),.045,n=6,slot='metal',color=TRIM,caps=False)
def meter(f,x,z):
    bx(f,x-.16,x+.16,0,.13,z,z+.42,'#8d9294','metal')
    f.tube((x,-.13,z+.27),(x,-.19,z+.27),.09,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.05,z-.9),(x,-.05,z),.03,n=5,slot='metal',color=METAL,caps=False)
def board(f,text,xc,z,h,lod,sub=None):
    """Dark sign board on the wall with white plain serif letters."""
    w=max(width(text,h,'serif'),width(sub,h*.72,'serif') if sub else 0)+.45
    z0=z-(h*.95+.12 if sub else .2); z1=z+h+.2
    bx(f,xc-w/2,xc+w/2,0,.07,z0,z1,HOOP)
    if not lod:
        for a,b,c,d in ((z0,z0+.04,0,0),(z1-.04,z1,0,0)): bx(f,xc-w/2,xc+w/2,.07,.085,a,b,TRIM)
    sign(f,text,xc,-.07,z,h,0,.012,'paint','#f0ede4',style='serif',lod=lod)
    if sub: sign(f,sub,xc,-.07,z-h*.95,h*.72,0,.012,'paint','#f0ede4',style='serif',lod=lod)

def steps(f,x0,x1,z_top,z_low,depth=1.3):
    """A landing at the door and steps down from it."""
    bx(f,x0,x1,0,depth,ZB,z_top-.02,CONC,'concrete')
    n=int(math.ceil((z_top-z_low)/.18))
    for i in range(1,n):
        bx(f,x0,x1,depth+(i-1)*.3,depth+i*.3,ZB,z_top-.02-i*.18,CONC,'concrete')

def face(m,p0,p1,top,lod,wins=(),doors=(),base=F,extra=None,boards=True):
    """top: [(t,z)] roof line with t as fraction 0..1 along p0->p1. wins (xc,z0,w,h); doors (xc,z0,w,opts)."""
    f=Mesh(); L=math.dist(p0,p1)
    T=[(t*L,z) for t,z in top]
    ops=[(x-w/2,x+w/2,z,z+h) for x,z,w,h in wins]+[(x-w/2,x+w/2,z,z+o.get('h',2.1)) for x,z,w,o in doors]
    wall(f,L,T,ops,base,lod)
    for x,z,w,h in wins: window(f,x-w/2,x+w/2,z,z+h,lod)
    for x,z,w,o in doors: door(f,x-w/2,x+w/2,z,lod,**o)
    if boards and not lod:
        for x,c in ((.07,0),(L-.07,L)):
            bx(f,x-.07,x+.07,0,.035,base if base is not None else ZB,float(np.interp(c,[p[0] for p in T],[p[1] for p in T]))-.04,TRIM,skip='b')
    if extra: extra(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))

def slab(m,pts,zf,lod,color=ROOF,fascia=(),th=.14):
    """Roof plane over the plan polygon pts (counter-clockwise), height zf(u,v); fascia = edges that show one."""
    top=[(u,v,zf(u,v)+.04) for u,v in pts]
    m.poly(top,'roof_asphalt',color)
    if lod: return
    m.poly([(x,y,z-th) for x,y,z in top[::-1]],'paint','#cfcabd')
    for i in fascia:
        a,b=top[i],top[(i+1)%len(top)]
        m.poly([(a[0],a[1],a[2]-th-.03),(b[0],b[1],b[2]-th-.03),b,a],'paint',TRIM)

def gutter(m,a,b):
    m.tube(a,b,.07,n=6,slot='metal',color=TRIM)

# roof planes (u along the ridge to the north-east, v towards the north-west)
mS=lambda u,v:10.18+.628*v
mN=lambda u,v:9.275-.625*v
sW=lambda u,v:4.748+.277*u
sE=lambda u,v:5.151-.263*u
lean=lambda u,v:5.47-.32*u
nN=lambda u,v:10.8-.667*v
nS=lambda u,v:3.6+.48*v
eN=lambda u,v:12.06-.642*v
eS=lambda u,v:5.47+.633*v
xW=lambda u,v:.733+.479*u
xE=lambda u,v:16.53-.478*u
RV=-.72   # main ridge

def line(f,p0,p1,*breaks):
    """Roof line of a wall under plane function f: values at the ends and at the fractions in breaks."""
    return [(t,f(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t)) for t in (0,*breaks,1)]
main=lambda u,v:min(mS(u,v),mN(u,v))

def walls(m,lod):
    Lw=2.1
    # main barn: south long wall, from the south-west corner to the south wing
    a,b=(-18.35,-7.0),(-3.7,-7.0)
    face(m,a,b,line(mS,a,b),lod,
         wins=[(x,F+.85,1.05,1.45) for x in (1.7,4.3,6.9,9.5,12.6)]+[(x,4.0,.9,1.1) for x in (1.7,5.6,9.5,12.6)]+[(x,-.05+.35,.8,.55) for x in (2.6,11.0)],
         extra=lambda f,L:(gutter(f,(-.2,-.33,5.74),(L+.1,-.33,5.74)),spout(f,.3,-.3,5.7),meter(f,13.9,1.55)) if not lod else None)
    # south-west gable end
    a,b=(-18.35,5.1),(-18.35,-7.0); br=(5.1-RV)/12.1
    def west(f,L):
        if not lod: lamp(f,L/2+1.0,F+1.7); spout(f,L-.25,-.3,5.6)
        board(f,'AMHERST FARM WINERY',L*br,6.55,.34,lod)
    face(m,a,b,line(main,a,b,br),lod,
         wins=[(1.5,F+.85,1.0,1.4),(3.2,F+.85,1.0,1.4),(1.5,4.15,.9,1.1),(3.9,4.15,.9,1.1),(8.2,4.15,.9,1.1),(10.6,4.15,.9,1.1),(5.83,7.5,.8,.95),(10.5,F+.85,1.0,1.4)],
         doors=[(5.9,F+.04,1.7,dict(double=True))],extra=west)
    # north long wall west of the shed
    a,b=(-6.0,5.1),(-18.35,5.1)
    face(m,a,b,line(mN,a,b),lod,
         wins=[(x,F+.85,1.05,1.45) for x in (2.0,4.8,7.6,10.4)]+[(x,4.0,.9,1.1) for x in (2.0,6.2,10.4)],
         extra=lambda f,L:(gutter(f,(-.1,-.33,6.04),(L+.2,-.33,6.04)),spout(f,L-.3,-.3,6.0),lamp(f,6.2,F+1.7)) if not lod else None)
    # saltbox shed
    for a,b,w in (((-6.0,10.7),(-6.0,5.1),[(2.6,F-.2,.8,.7)]),((2.6,8.75),(2.6,10.7),[])):
        face(m,a,b,line(mN,a,b),lod,wins=w,base=.9)
    a,b=(2.6,10.7),(-6.0,10.7)
    face(m,a,b,line(mN,a,b),lod,wins=[(x,1.35,.75,.65) for x in (1.6,4.3,7.0)],base=.9,
         extra=lambda f,L:gutter(f,(-.2,-.33,2.4),(L+.2,-.33,2.4)) if not lod else None)
    # main barn: north-east gable above the lean-to and the north-east wing
    a,b=(2.65,-7.0),(2.65,8.75); br=(RV+7.0)/15.75; bn=(6.2+7)/15.75
    def mz(u,v): return max(main(u,v),min(nN(u,v),nS(u,v)) if v>1.5 else 0)
    face(m,a,b,line(mz,a,b,br,(1.5+7)/15.75,(1.51+7)/15.75,(3.55+7)/15.75,bn),lod,
         wins=[(RV+7.0,6.8,1.0,1.2),(RV+7.0-2.6,5.3,.9,1.1),(RV+7.0+1.8,5.9,.8,.9)],base=None,boards=False)
    # lean-to on the court, with the sliding barn door
    a,b=(4.8,-5.2),(4.8,1.3)
    def court(f,L):
        if lod: return
        bx(f,.5,4.6,.06,.1,F+2.42,F+2.5,DARK,'metal')
        lamp(f,4.15,F+1.8)
        steps(f,1.1,3.7,F,1.0,1.0); gutter(f,(-.1,-.3,3.9),(L,-.3,3.9))
    face(m,a,b,line(lean,a,b),lod,doors=[(2.4,F,2.0,dict(double=True,glazed=False,h=2.3))],wins=[(5.3,F+1.0,.8,1.1)],extra=court)
    a,b=(2.7,1.3),(4.8,1.3); face(m,b,a,line(lean,b,a),lod,boards=False)
    # south wing: low-pitched, many windows
    a,b=(-3.7,-7.0),(-3.7,-14.6)
    face(m,a,b,line(sW,a,b),lod,wins=[(x,FS+.8,1.15,1.35) for x in (1.3,3.3,5.3)]+[(6.9,FS+.8,.7,1.35)],base=FS,
         extra=lambda f,L:(gutter(f,(0,-.3,3.67),(L+.2,-.3,3.67)),spout(f,L-.3,-.4,3.6)) if not lod else None)
    a,b=(-3.7,-14.6),(5.8,-14.7); br=4.45/9.5
    def south(f,L):
        if not lod: lamp(f,L/2-1.05,FS+1.7); steps(f,L/2-1.1,L/2+1.1,FS,-.3,1.1)
    face(m,a,b,[(0,sW(-3.7,0)),(br,4.96),(1,sE(5.8,0))],lod,
         wins=[(x,FS+.8,1.1,1.35) for x in (1.3,2.9,6.6,8.2)],doors=[(4.75,FS+.02,1.6,dict(double=True))],base=FS,extra=south)
    a,b=(5.8,-14.7),(5.8,-5.2)
    face(m,a,b,line(sE,a,b),lod,wins=[(x,FS+.8,1.15,1.35) for x in (1.4,3.6,5.8,8.0)],base=FS,
         extra=lambda f,L:(gutter(f,(0,-.3,3.6),(L,-.3,3.6)),spout(f,.3,.2,3.55)) if not lod else None)
    a,b=(5.8,-5.2),(4.8,-5.2); face(m,a,b,line(sE,a,b),lod,base=FS,boards=False)
    # little cellar entry on the west side of the south wing
    a,b,c,d=(-5.2,-14.3),(-3.7,-14.3),(-3.7,-12.5),(-5.2,-12.5)
    zc=lambda u,v:2.65+.3*(u+3.7)
    face(m,d,a,line(zc,d,a),lod,doors=[(.9,.05,.95,dict(glazed=False,h=1.9))],base=.05)
    face(m,a,b,line(zc,a,b),lod,base=.6); face(m,c,d,line(zc,c,d),lod,base=.6)
    slab(m,[(-5.4,-14.5),(-3.7,-14.5),(-3.7,-12.3),(-5.4,-12.3)],zc,lod,fascia=(0,2,3),th=.1)
    # north-east wing: the main entrance faces the court
    a,b=(2.65,3.2),(8.4,3.2)
    def entry(f,L):
        board(f,'AMHERST FARM WINERY',L/2,4.24,.2,lod,sub='WINE TASTING')
        if lod: bx(f,L/2-1.5,L/2+1.5,0,1.2,F+2.45,F+2.55,ROOF); return
        lamp(f,L/2-1.45,F+1.6); lamp(f,L/2+1.45,F+1.6)
        steps(f,L/2-1.6,L/2+1.6,F,.9,1.5)
    face(m,a,b,line(nS,a,b),lod,doors=[(2.875,F,1.7,dict(double=True))],wins=[(.65,F+.8,.75,1.35),(5.1,F+.8,.75,1.35)],extra=entry)
    a,b=(8.4,3.2),(8.4,1.5); face(m,a,b,line(nS,a,b),lod)
    a,b=(8.4,1.5),(14.1,1.5)
    face(m,a,b,line(nS,a,b),lod,wins=[(x,F+.8,1.0,1.4) for x in (1.2,2.9,4.6)],
         extra=lambda f,L:(gutter(f,(-.2,-.3,4.34),(L,-.3,4.34)),spout(f,.3,.7,4.3)) if not lod else None)
    a,b=(14.1,8.75),(2.65,8.75)
    face(m,a,b,line(nN,a,b),lod,wins=[(x,F+.85,1.0,1.35) for x in (1.8,4.6,7.4,10.0)],
         extra=lambda f,L:(gutter(f,(0,-.3,4.58),(L+.1,-.3,4.58)),spout(f,L-.3,.6,4.55),meter(f,.8,F+.4)) if not lod else None)
    # road-end block: two floors
    a,b=(14.1,1.5),(14.1,0.0); face(m,a,b,line(xW,a,b),lod,boards=False)   # short return below the cross gable
    a,b=(14.1,0.0),(19.1,0.0)
    def cross(f,L):
        if not lod: spout(f,.25,.7,7.3)
    face(m,a,b,[(0,xW(14.1,0)),(.48,8.64),(1,xE(19.1,0))],lod,
         wins=[(x,F+.8,1.0,1.4) for x in (1.3,3.7)]+[(x,4.55,1.0,1.35) for x in (1.3,3.7)]+[(2.4,6.75,.75,.8)],extra=cross)
    a,b=(19.1,0.0),(19.1,1.1); face(m,a,b,line(xE,a,b),lod,boards=False)
    # the cross gable's east cheek, standing on the lower roof behind the short return
    m.poly([(19.1,1.1,eS(0,1.1)),(19.1,3.05,xE(19.1,0)),(19.1,1.1,xE(19.1,0))],'board_batten',RED)
    a,b=(19.1,1.1),(23.25,1.1)
    face(m,a,b,line(eS,a,b),lod,wins=[(2.1,F+.8,1.0,1.4),(2.1,4.1,1.0,1.3)],
         extra=lambda f,L:(gutter(f,(0,-.3,5.98),(L+.2,-.3,5.98)),spout(f,L-.3,.6,5.95)) if not lod else None)
    a,b=(23.25,1.1),(23.25,8.75); br=(5.17-1.1)/7.65
    def road(f,L):
        board(f,'AMHERST FARM WINERY',L*br,6.1,.36,lod)
        if not lod: lamp(f,L*br-1.2,F+1.75); steps(f,L*br-.95,L*br+.95,F,1.0,1.0)
    face(m,a,b,[(0,eS(0,1.1)),(br,8.74),(1,eN(0,8.75))],lod,
         wins=[(x,F+.8,1.0,1.4) for x in (1.25,6.4)]+[(x,4.15,1.0,1.3) for x in (1.25,3.0,4.6,6.4)],
         doors=[(3.83,F+.02,1.1,{})],extra=road)
    a,b=(23.25,8.75),(14.1,8.75)
    face(m,a,b,line(eN,a,b),lod,wins=[(x,z,1.0,1.35) for x in (1.6,4.5,7.4) for z in (F+.8,4.05)],
         extra=lambda f,L:(gutter(f,(-.2,-.3,5.95),(L,-.3,5.95)),spout(f,.3,.6,5.9)) if not lod else None)
    a,b=(14.1,8.75),(14.1,1.5)                                    # gable above the wing's roof
    def wz(u,v): return eN(u,v) if v>5.17 else max(eS(u,v),xW(u,v) if v<3.37 else 0)
    face(m,a,b,line(wz,a,b,(8.75-5.17)/7.25,(8.75-3.37)/7.25),lod,base=None,boards=False,wins=[(3.2,6.4,.8,.9)])

def roofs(m,lod):
    o=.3
    slab(m,[(-18.7,-7.35),(2.9,-7.35),(2.9,RV),(-18.7,RV)],mS,lod,fascia=(0,1,3))
    slab(m,[(-18.7,RV),(-6.3,RV),(-6.3,5.45),(-18.7,5.45)],mN,lod,ROOF2,fascia=(2,3))
    slab(m,[(-6.3,RV),(2.9,RV),(2.9,11.05),(-6.3,11.05)],mN,lod,ROOF2,fascia=(1,2,3))
    slab(m,[(2.65,-5.4),(5.1,-5.4),(5.1,1.55),(2.65,1.55)],lean,lod,fascia=(0,1,2),th=.11)
    slab(m,[(-4.0,-15.0),(.75,-15.0),(.75,-7.0),(-4.0,-7.0)],sW,lod,fascia=(0,3))
    slab(m,[(.75,-15.0),(6.1,-15.0),(6.1,-5.2),(2.7,-5.2),(2.7,-7.0),(.75,-7.0)],sE,lod,ROOF2,fascia=(0,1,2))
    slab(m,[(2.65,6.2),(14.1,6.2),(14.1,9.1),(2.65,9.1)],nN,lod,ROOF2,fascia=(2,3))
    slab(m,[(2.65,2.9),(8.1,2.9),(8.1,1.15),(14.1,1.15),(14.1,6.2),(2.65,6.2)],nS,lod,fascia=(0,1,2,5))
    slab(m,[(14.1,5.17),(23.55,5.17),(23.55,9.05),(14.1,9.05)],eN,lod,ROOF2,fascia=(1,2,3))
    slab(m,[(14.1,.8),(23.55,.8),(23.55,5.17),(14.1,5.17)],eS,lod,fascia=(0,1))
    slab(m,[(13.8,-.35),(16.5,-.35),(16.5,4.9),(14.1,3.37),(13.8,3.37)],xW,lod,fascia=(0,4),th=.12)
    slab(m,[(16.5,-.35),(19.4,-.35),(19.4,3.3),(19.1,3.3),(16.5,4.9)],xE,lod,ROOF2,fascia=(0,1),th=.12)
    # one-storey hay bay on the south-west end
    zc=lambda u,v:5.55+.12*(u+18.35)
    for a,b in (((-18.35,-3.2),(-19.7,-3.2)),((-19.7,-3.2),(-19.7,1.2)),((-19.7,1.2),(-18.35,1.2))):
        f=Mesh(); L=math.dist(a,b)
        q(f,0,L,3.95,zc(*a),0,RED,'board_batten') if abs(a[0]-b[0])<.01 else f.poly([(0,0,3.95),(L,0,3.95),(L,0,zc(*b)),(0,0,zc(*a))],'board_batten',RED)
        if L>3: window(f,L/2-.55,L/2+.55,4.3,5.1,lod) if lod else None
        if L>3 and not lod:
            bx(f,L/2-.62,L/2+.62,0,.05,4.2,5.2,TRIM); q(f,L/2-.52,L/2+.52,4.3,5.1,.056,GLASS,'glass'); bx(f,L/2-.025,L/2+.025,.056,.07,4.3,5.1,TRIM)
        m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))
    m.poly([(-19.7,1.2,3.95),(-18.35,1.2,3.95),(-18.35,-3.2,3.95),(-19.7,-3.2,3.95)],'paint',TRIM)
    slab(m,[(-19.95,-3.45),(-18.35,-3.45),(-18.35,1.45),(-19.95,1.45)],zc,lod,fascia=(0,2,3),th=.1)
    for u in (-19.55,):
        for v in (-3.05,1.05): m.box(u-.07,u+.07,v-.07,v+.07,F,3.95,'paint',TRIM,'du')
    if lod: return
    # ridge caps and vents
    for a,b in (((-18.7,RV,9.76),(3.0,RV,9.76)),((2.7,6.2,6.68),(14.1,6.2,6.68)),((14.1,5.17,8.78),(23.55,5.17,8.78)),
                ((.75,-15.0,4.99),(.75,-7.0,4.99)),((16.5,-.35,8.68),(16.5,4.9,8.68))):
        d=[(y-x)*.04/math.dist(a,b) for x,y in zip(a,b)]            # ends just inside the gables
        m.tube([x+e for x,e in zip(a,d)],[x-e for x,e in zip(b,d)],.07,n=6,slot='roof_asphalt',color='#444945')
    for u,v,z in ((-14.5,-3.4,mS(0,-3.4)),(-2.5,-3.0,mS(0,-3.0)),(-13.0,2.6,mN(0,2.6)),(11.0,7.6,nN(0,7.6)),(21.0,6.8,eN(0,6.8))):
        m.tube((u,v,z-.05),(u,v,z+.45),.09,n=8,slot='metal',color=DARK)

def cupola(m,lod):
    u0,u1,v0,v1=-9.6,-6.4,-2.4,.6; z0,z1=8.5,11.45
    P=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    for a,b in zip(P,P[1:]+P[:1]):
        f=Mesh(); L=math.dist(a,b)
        q(f,0,L,z0,z1,0,RED,'board_batten')
        for xc in (L*.29,L*.71):
            q(f,xc-.45,xc+.45,10.05,11.0,.012,DARK)
            if not lod:
                for k in range(6): bx(f,xc-.45,xc+.45,.012,.07,10.09+k*.15,10.14+k*.15,TRIM)
                bx(f,xc-.55,xc-.45,0,.08,10.05,11.0,TRIM); bx(f,xc+.45,xc+.55,0,.08,10.05,11.0,TRIM)
                bx(f,xc-.55,xc+.55,0,.09,11.0,11.12,TRIM); bx(f,xc-.55,xc+.55,0,.11,9.93,10.05,TRIM)
        if not lod:
            bx(f,0,.1,0,.05,z0,z1-.21,TRIM); bx(f,L-.1,L,0,.05,z0,z1-.21,TRIM); bx(f,0,L,0,.07,z1-.2,z1-.004,TRIM)
        m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))
    E=[(u0-.25,v0-.25),(u1+.25,v0-.25),(u1+.25,v1+.25),(u0-.25,v1+.25)]; c=((u0+u1)/2,(v0+v1)/2,12.25)
    for a,b in zip(E,E[1:]+E[:1]):
        m.poly([(*a,z1+.12),(*b,z1+.12),c],'roof_asphalt',ROOF)
        m.poly([(*a,z1),(*b,z1),(*b,z1+.12),(*a,z1+.12)],'paint',TRIM)
    m.poly([(*p,z1) for p in E[::-1]],'paint','#cfcabd')
    if lod: return
    m.tube((c[0],c[1],12.15),(c[0],c[1],13.1),.03,n=5,slot='metal',color=DARK)
    m.box(c[0]-.4,c[0]+.4,c[1]-.012,c[1]+.012,12.72,12.8,'metal',DARK,'')
    m.poly([(c[0]+.4,c[1],12.64),(c[0]+.62,c[1],12.76),(c[0]+.4,c[1],12.88)],'metal',DARK)
    m.poly([(c[0]+.4,c[1],12.88),(c[0]+.62,c[1],12.76),(c[0]+.4,c[1],12.64)],'metal',DARK)

def terrace(m,lod):
    u0,u1,v0,v1=-22.8,-18.35,-6.2,4.4
    m.box(u0,u1,v0,v1,ZB,F,'stone',STONE,'dur')
    m.poly([(u0,v0,F),(u1,v0,F),(u1,v1,F),(u0,v1,F)],'concrete','#aaa598')
    if lod: return
    def rail(a,b,last=True):
        n=max(1,round(math.dist(a,b)/1.7))
        for i in range(n+1 if last else n):
            x=a[0]+(b[0]-a[0])*i/n; y=a[1]+(b[1]-a[1])*i/n
            m.box(x-.06,x+.06,y-.06,y+.06,F,F+1.05,'wood',WOOD,'d')
        for z in (F+.5,F+.98):
            m.tube((*a,z),(*b,z),.04,n=6,slot='paint',color=WOOD)
    rail((u0+.1,v0+.1),(u0+.1,v1-.1),False); rail((u0+.1,v1-.1),(u1-.2,v1-.1)); rail((u1-1.8,v0+.1),(u0+.1,v0+.1),False)
    # two small tables of the patio
    for u,v in ((-20.8,-3.6),(-20.9,2.4)):
        m.tube((u,v,F),(u,v,F+.72),.05,n=8,slot='metal',color=DARK); m.tube((u,v,F+.72),(u,v,F+.76),.45,n=14,slot='wood',color=WOOD)

def barrel(m,lod):
    """The winery's giant barrel, lying by the road end, its name towards the road (+u)."""
    cu,cv,cz,R,H=26.4,9.9,2.85,1.5,3.1; n=12 if lod else 28
    prof=[(-H/2,R*.9),(-H/4,R*.98),(0,R),(H/4,R*.98),(H/2,R*.9)]
    pt=lambda s,r,t:(cu+r*math.cos(t),cv+s,cz+r*math.sin(t))       # axis along v
    ring=lambda s0,r0,s1,r1,col,slot:[m.poly([pt(s0,r0,2*math.pi*i/n),pt(s0,r0,2*math.pi*(i+1)/n),pt(s1,r1,2*math.pi*(i+1)/n),pt(s1,r1,2*math.pi*i/n)][::-1],slot,col,True) for i in range(n)]
    for (s0,r0),(s1,r1) in zip(prof,prof[1:]): ring(s0,r0,s1,r1,BARREL,'paint')
    for s,d in ((-H/2,1),(H/2,-1)):
        P=[pt(s+d*.08,R*.86,2*math.pi*i/n) for i in range(n)]
        m.poly(P if d>0 else P[::-1],'wood','#8d7b63')
        ring(*((s,R*.9,s+d*.001,R*.82) if d>0 else (s+d*.001,R*.82,s,R*.9)),'#9c2f28','paint')
        ring(*((s+d*.001,R*.82,s+d*.08,R*.86) if d>0 else (s+d*.08,R*.86,s+d*.001,R*.82)),'#9c2f28','paint')
    # blocks under it, down to the ground
    for s in (-1.05,1.05): m.box(cu-1.0,cu+1.0,cv+s-.17,cv+s+.17,ZB+.9,cz-R*.86,'wood','#5d4a37','')
    rad=lambda s:float(np.interp(s,[p[0] for p in prof],[p[1] for p in prof]))
    if not lod:
        for s in (-1.48,-1.2,-.88,.88,1.2,1.48):
            r0,r1=rad(s-.05)+.025,rad(s+.05)+.025
            ring(s-.05,r0,s+.05,r1,HOOP,'metal')
    # lettering wrapped round the side; text runs along the axis
    for text,t,h in (('AMHERST',.46,.34),('FARM',.08,.34),('WINERY',-.30,.34)):
        f=Mesh(); sign(f,text,0,0,0,h,0,.004,'paint','#f2efe6',style='serif',lod=lod)
        face_y=min(p[1] for p in f.v)                           # only the letters' faces are wrapped
        for idx,sl,co,sm in f.f:
            if any(f.v[k][1]>face_y+1e-6 for k in idx): continue
            P=[]
            for k in idx:
                x,y,z=f.v[k]; ang=t+(z-h/2)/R; r=rad(x)+.012-y
                P.append(pt(x,r,ang))
            m.poly(P,sl,co)

def build(b,lod,m,pieces):
    g=Mesh(); walls(g,lod); roofs(g,lod); cupola(g,lod); terrace(g,lod); barrel(g,lod)
    m.add(g,yaw=ANG)
