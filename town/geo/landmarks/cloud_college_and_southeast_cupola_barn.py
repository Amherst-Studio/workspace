"""The barn with the cupola behind a farmhouse on the north-east side of Belchertown Road, East Amherst
(toa-16966): a big gabled barn running south-west to north-east with a square cupola on the ridge, a lower
gabled wing running south-east from its west end, and a shed-roofed lean-to under its south-east eave.
The record calls it a single family house; on the aerials it is the barn behind the house (record toa-15034).

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-16966.npz), in a frame turned 41.1 deg:
          main ridge 10.36 m at v 5.75, both slopes .655 per metre, eaves 6.1; wing ridge 6.6 at u -5.4,
          slopes .575, eaves 3.2 and 3.4; lean-to falling from 5.65 to 2.0; cupola about 2.2 x 2 m, top 12.1.
FOUND     Still standing, brown shingled roofs, cupola on the ridge, silo beside the court, house attached at
          the west corner: MassGIS aerials of 2023 and 2025,
          https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
          https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
          No name and no picture of any wall was found.
INFERRED  A farm barn (cupola, silo, greenhouses beside it); the court on the south-east is its working front.
MADE UP   Every wall: faded red vertical boards, pale trim, fieldstone footing, all doors, windows, the
          cupola's louvres and weathervane, lamps, meter, downspouts. LOOKS UNPROVEN.

The silo stands outside this record's outline and is not modelled here.
"""
import math
from mesh import Mesh

NAME='cloud_college_and_southeast_cupola_barn'; IDS=['toa-16966']

A=math.radians(41.1); C,S=math.cos(A),math.sin(A)
RED='#7d473b'; RED2='#75433a'; TRIM='#d5cfc0'; DOOR='#6c3a31'; GLASS='#35434b'; STONE='#7c776d'; CONC='#98948a'
ROOF='#917761'; ROOF2='#8a725e'; CAP='#a2917d'; IRON='#35383a'; ALU='#9da1a3'; CUP='#6f4a3f'; LOUV='#3a302b'

def P(u,v): return (u*C-v*S,u*S+v*C)
def V(u,v,z): return (*P(u,v),z)

# ---- roof surfaces
def zM(u,v): return 10.36-.655*abs(v-5.75)
def zW(u,v=0): return 6.6-.575*abs(u+5.4)
def zL(u,v): return 6.12+.604*v

def bx(f,x0,x1,out0,out1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-out1,-out0,z0,z1,slot,color,skip)
def q(f,x0,x1,z0,z1,out,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-out,z0),(x1,-out,z0),(x1,-out,z1),(x0,-out,z1)],slot,color)
def reveal(f,x0,x1,z0,z1,dp):
    for p in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(p,'paint',TRIM)

def casing(f,x0,x1,z0,z1,sill=True):
    bx(f,x0-.11,x0,0,.05,z0,z1,TRIM); bx(f,x1,x1+.11,0,.05,z0,z1,TRIM)
    bx(f,x0-.14,x1+.14,0,.08,z1,z1+.13,TRIM)
    if sill: bx(f,x0-.15,x1+.15,0,.12,z0-.09,z0,TRIM,skip='')

def window(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod: q(f,x0,x1,z0,z1,.02,GLASS,'glass'); return
    reveal(f,x0,x1,z0,z1,.11); q(f,x0,x1,z0,z1,-.11,GLASS,'glass'); casing(f,x0,x1,z0,z1)
    for a,b,c,d in ((x0,x0+.05,z0,z1),(x1-.05,x1,z0,z1),(x0+.05,x1-.05,z0,z0+.06),(x0+.05,x1-.05,z1-.05,z1)):
        bx(f,a,b,-.11,-.07,c,d,TRIM)
    for i in (1,2): x=x0+(x1-x0)*i/3; bx(f,x-.014,x+.014,-.11,-.09,z0+.06,z1-.05,TRIM,skip='bdu')
    bx(f,x0+.05,x1-.05,-.11,-.08,(z0+z1)/2-.02,(z0+z1)/2+.02,TRIM)

def person(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod: q(f,x0,x1,z0,z1,.02,DOOR); return
    reveal(f,x0,x1,z0,z1,.13); q(f,x0,x1,z0,z1,-.13,DOOR,'wood'); casing(f,x0,x1,z0,z1,False)
    for z in (z0+.2,z0+1.0,z1-.25): bx(f,x0+.064,x1-.064,-.13,-.106,z-.06,z+.06,TRIM)
    bx(f,x0+.06,x0+.16,-.13,-.11,z0+.26,z1-.31,TRIM); bx(f,x1-.16,x1-.06,-.13,-.11,z0+.26,z1-.31,TRIM)
    q(f,x0+.3,x1-.3,z0+1.25,z1-.45,-.115,GLASS,'glass')
    bx(f,x1-.22,x1-.17,-.11,-.05,z0+.92,z0+1.1,IRON,'metal')
    bx(f,x0-.05,x1+.05,0,.12,z0-.08,z0,CONC,'concrete',skip='')

def barndoor(f,o,lod):
    """A pair of sliding board doors hung outside the wall on an iron track."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']; m=(x0+x1)/2
    if lod: q(f,x0,x1,z0,z1,.03,DOOR); return
    for a,b in ((x0,m-.012),(m+.012,x1)):
        bx(f,a,b,.03,.09,z0+.05,z1,DOOR,'board_batten')
        for z in (z0+.17,(z0+z1)/2,z1-.12): bx(f,a+.004,b-.004,.09,.122,z-.08,z+.08,TRIM)
        for x in (a+.07,b-.07): bx(f,x-.07,x+.07,.09,.115,z0+.05,z1-.045,TRIM)
        for lo,hi in ((z0+.25,(z0+z1)/2-.08),((z0+z1)/2+.08,z1-.2)):
            f.tube((a+.14,-.1,lo),(b-.14,-.1,hi),.05,n=4,slot='paint',color=TRIM,caps=False)
        for x in (a+.3,b-.3): bx(f,x-.035,x+.035,.11,.14,z1-.08,z1+.2,IRON,'metal')
    bx(f,x0-.9,x1+.9,.06,.13,z1+.17,z1+.25,IRON,'metal',skip='')
    bx(f,x0-.95,x1+.95,0,.2,z1+.3,z1+.36,TRIM,skip='')
    bx(f,m-.2,m-.14,.115,.16,z0+1.0,z0+1.3,IRON,'metal'); bx(f,m+.14,m+.2,.115,.16,z0+1.0,z0+1.3,IRON,'metal')
    bx(f,x0-.1,x1+.1,0,.35,z0-.5,z0+.02,CONC,'concrete',skip='bd')

def hay(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod: q(f,x0,x1,z0,z1,.02,DOOR); return
    reveal(f,x0,x1,z0,z1,.08); q(f,x0,x1,z0,z1,-.08,DOOR,'board_batten'); casing(f,x0,x1,z0,z1)
    for z in (z0+.2,z1-.2): bx(f,x0+.04,x1-.04,-.08,-.055,z-.07,z+.07,TRIM)
    f.tube((x0+.12,.065,z0+.25),(x1-.12,.065,z1-.25),.045,n=4,slot='paint',color=TRIM,caps=False)

def W(x0,x1,z0,z1,kind=window): return dict(x0=x0,x1=x1,z0=z0,z1=z1,kind=kind)

def wall(m,a,b,top,ops,lod,zb,brk=(),corners=(True,True),stone=None,extra=None,trimtop=True,tone=RED):
    """Wall from a to b (u,v), walked counter-clockwise. top(u,v) is the wall head; brk: fractions where it bends."""
    pa,pb=P(*a),P(*b); L=math.dist(pa,pb); f=Mesh()
    T=lambda x:top(a[0]+(b[0]-a[0])*x/L,a[1]+(b[1]-a[1])*x/L)
    cuts=sorted({0,L,*[t*L for t in brk],*[o[k] for o in ops for k in('x0','x1')]})
    for s,t in zip(cuts,cuts[1:]):
        if t-s<.003: continue
        z=zb
        for o in sorted((o for o in ops if o['x0']<s+.001 and o['x1']>t-.001),key=lambda o:o['z0']):
            q(f,s,t,z,o['z0'],0,tone,'board_batten'); z=max(z,o['z1'])
        f.poly([(s,0,z),(t,0,z),(t,0,T(t)),(s,0,T(s))],'board_batten',tone)
    for o in ops: o['kind'](f,o,lod)
    if not lod:
        if stone is not None:
            x=0
            for o in sorted((o for o in ops if o['z0']<stone+.05),key=lambda o:o['x0'])+[W(L,L,0,0)]:
                if o['x0']>x+.01: bx(f,x,o['x0'],0,.06,zb,stone,STONE,'stone',skip='bd')
                x=max(x,o['x1'])
        for x,on in ((0,corners[0]),(L-.14,corners[1])):
            if on: f.poly([(x,-.035,zb),(x+.14,-.035,zb),(x+.14,-.035,T(x+.14)),(x,-.035,T(x))],'paint',TRIM)
        if extra: extra(f,L)
    m.add(f,at=(pa[0],pa[1],0),yaw=math.atan2(pb[1]-pa[1],pb[0]-pa[0]))

def plane(m,pts,z,color,lod,th=.16,fascia=()):
    """Roof plane over pts (u,v), counter-clockwise; fascia: indices of edges that are free."""
    top=[V(u,v,z(u,v)) for u,v in pts]; low=[(x,y,h-th) for x,y,h in top]
    m.poly(top,'roof_asphalt',color)
    m.poly(low[::-1],'paint',TRIM if not lod else color)
    for i in fascia:
        j=(i+1)%len(pts); m.poly([low[i],low[j],top[j],top[i]],'paint',TRIM)

def lamp(f,x,z):
    bx(f,x-.06,x+.06,0,.04,z,z+.2,IRON,'metal'); f.tube((x,-.04,z+.16),(x,-.26,z+.28),.018,n=5,slot='metal',color=IRON)
    f.tube((x,-.26,z+.28),(x,-.26,z+.15),.04,.17,n=10,slot='metal',color=IRON,caps=False)
    bx(f,x-.05,x+.05,.21,.31,z+.11,z+.19,'#e8d9b0','lit_glass',skip='')
def spout(f,x,z1,z0):
    f.tube((x,-.1,z0+.15),(x,-.1,z1),.045,n=6,slot='metal',color=ALU,caps=False)
    f.tube((x,-.1,z0+.15),(x,-.34,z0+.05),.045,n=6,slot='metal',color=ALU,caps=False)

def meter(f,x,z):
    bx(f,x-.15,x+.15,0,.14,z,z+.42,'#8b9092','metal')
    f.tube((x,-.14,z+.27),(x,-.2,z+.27),.095,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.07,.5),(x,-.07,z),.03,n=5,slot='metal',color=ALU,caps=False)

def build(b,lod,m,pieces):
    top=lambda u,v: zM(u,v)-.06
    # ------------------------------------------------ main barn, u -11.47..14.68, v -.77..12.2
    # north-west wall (the field side; the ground is about 1.1 m below the floor)
    L=26.15
    ops=[W(x-.45,x+.45,1.0,2.0) for x in (2.4,5.6,8.8,15.2,18.4,21.6,24.2)]
    ops+=[W(x-.4,x+.4,3.9,4.8) for x in (4.0,10.4,16.8,23.0)]
    ops+=[W(11.4,12.6,-1.1,1.0,person)]
    wall(m,(14.68,12.2),(-11.47,12.2),top,ops,lod,-1.4,stone=-.35,
         extra=lambda f,L:(spout(f,.3,5.9,-1.15),spout(f,L-1.5,5.9,-.3)))
    # south-west gable end (the house joins at its far corner)
    ops=[W(1.6,2.6,1.1,2.2),W(10.4,11.4,1.1,2.2),W(3.6,4.5,4.0,5.0),W(8.5,9.4,4.0,5.0),W(5.95,7.0,7.3,8.5,hay)]
    wall(m,(-11.47,12.2),(-11.47,-.77),top,ops,lod,-.35,brk=(6.45/12.97,),corners=(False,False),stone=.55)
    # south-east wall: the piece in the court with the main doors, then the part above the lean-to
    wall(m,(.17,-.77),(5.72,-.77),top,[W(1.25,4.55,-.3,3.1,barndoor),W(1.0,1.9,4.1,5.1),W(3.65,4.55,4.1,5.1)],lod,-.9,
         corners=(False,False),extra=lambda f,L:(lamp(f,.55,2.3),lamp(f,L-.4,2.3)))
    wall(m,(5.72,-.77),(14.68,-.77),top,[],lod,5.4,corners=(False,True))
    wall(m,(-11.47,-.77),(.17,-.77),top,[],lod,3.0,corners=(False,False))
    # ------------------------------------------------ north-east end: lean-to and gable in one wall
    def neTop(u,v): return (zL(u,v) if v<-.77 else zM(u,v))-.06
    ops=[W(1.6,2.5,.6,1.55),W(8.2,11.4,-.75,2.6,barndoor),
         W(14.0,14.9,.9,2.0),W(16.8,17.7,.9,2.0),
         W(8.4,9.3,3.9,4.9),W(12.1,13.0,3.9,4.9),W(15.8,16.7,3.9,4.9),
         W(12.05,13.15,7.0,8.4,hay)]
    wall(m,(14.68,-6.83),(14.68,-.77),neTop,[o for o in ops if o['x1']<6.06],lod,-1.4,corners=(True,False),stone=-.45)
    wall(m,(14.68,-.77),(14.68,12.2),top,[dict(o,x0=o['x0']-6.06,x1=o['x1']-6.06) for o in ops if o['x0']>6.06],lod,-1.4,
         brk=(6.52/12.97,),corners=(False,True),stone=-.85,extra=lambda f,L:(lamp(f,1.0,2.2),))
    # ------------------------------------------------ lean-to
    lt=lambda u,v:zL(u,v)-.06
    step=[(5.72,-.77),(5.72,-4.73),(8.25,-4.73),(8.25,-6.83),(14.68,-6.83)]
    for i,(a,c) in enumerate(zip(step,step[1:])):
        ops=[]; extra=None
        if i==0: ops=[W(1.3,2.4,-.45,1.65,person)]; extra=lambda f,L:(lamp(f,.8,1.3),bx(f,1.15,2.55,0,.6,-1.0,-.54,CONC,'concrete',skip='bd'))
        if i==3: ops=[W(.8,1.8,.35,1.35),W(2.6,5.4,-.75,1.6,barndoor)]
        wall(m,a,c,lt,ops,lod,-1.4,corners=(False,i==2),stone=-.6,extra=extra)
    plane(m,[(5.45,-.77),(5.45,-4.95),(8.02,-4.95),(8.02,-7.0),(14.95,-7.0),(14.95,-.77)],
          zL,ROOF2,lod,th=.14,fascia=range(5))
    # ------------------------------------------------ main roof and ridge
    plane(m,[(-11.5,-1.02),(14.95,-1.02),(14.95,5.75),(-11.5,5.75)],zM,ROOF,lod,fascia=(0,1,3))
    plane(m,[(-11.5,5.75),(14.95,5.75),(14.95,12.45),(-10.5,12.45),(-10.5,12.22),(-11.5,12.22)],zM,ROOF,lod,fascia=(1,2,3,4,5))   # no eave at the corner where the house joins
    if not lod:
        m.tube(V(-11.5,5.75,10.37),V(14.95,5.75,10.37),.07,n=6,slot='paint',color=CAP)
        for u,v in ((-11.5,-1.02),(-11.5,12.14),(14.97,-1.02),(14.97,12.45)): m.tube(V(u,v,zM(u,v)-.1),V(u,5.75,10.26),.08,n=4,slot='paint',color=TRIM)
        for v,z,ua in ((-1.08,6.0,-11.45),(12.52,6.0,-10.4)): m.tube(V(ua,v,z-.1),V(14.9,v,z-.1),.07,n=6,slot='metal',color=ALU)
    # ------------------------------------------------ wing, u -11.47..0.15, v -17.5..-.77
    wt=lambda u,v:zW(u)-.06
    # south-east end, towards the drive
    ops=[W(1.3,2.35,-.1,2.0,person),W(4.45,7.45,-.1,2.75,barndoor),W(9.6,10.5,.9,1.9),W(5.5,6.5,4.0,5.2,hay)]
    wall(m,(-11.47,-17.5),(.15,-17.5),wt,ops,lod,-.6,brk=((-5.4+11.47)/11.62,),stone=.12,
         extra=lambda f,L:(lamp(f,3.0,2.0),lamp(f,8.3,2.3)))
    # court side: stable doors and small windows
    ops=[W(1.0,1.9,1.0,1.9),W(3.0,4.1,-.12,1.98,person),W(5.2,6.1,1.0,1.9),W(7.6,8.5,1.0,1.9),
         W(9.8,10.9,-.15,1.95,person),W(12.2,13.1,1.0,1.9),W(14.5,15.4,1.0,1.9)]
    wall(m,(.15,-17.5),(.15,-.77),wt,ops,lod,-.9,corners=(True,False),stone=-.2,
         extra=lambda f,L:(spout(f,.3,3.3,-.2),spout(f,L-.35,3.3,-.45),lamp(f,4.6,1.7)))
    # road side
    ops=[W(x-.45,x+.45,1.25,2.25) for x in (2.6,5.6,9.0,12.4,15.0)]
    wall(m,(-11.47,-.77),(-11.47,-17.5),wt,ops,lod,-.6,corners=(False,True),stone=.6,
         extra=lambda f,L:(spout(f,L-.3,3.1,.3),meter(f,L-1.0,1.25)))
    # where the wing runs into the barn roof
    def vend(u): return max(-.77,5.75-(10.36-zW(u))/.655)
    du=(6.6-6.09)/.575
    for side in (-1,1):
        ue=-11.62 if side<0 else .4; um=-5.4+side*du
        pts=[(ue,-17.75),(-5.4,-17.75),(-5.4,vend(-5.4)),(um,-.77),(ue,-.77)]
        if side>0: pts=[(-5.4,-17.75),(ue,-17.75),(ue,-.77),(um,-.77),(-5.4,vend(-5.4))]
        plane(m,pts,zW,ROOF2,lod,th=.14,fascia=(0,4) if side<0 else (0,1))
        if not lod:
            m.tube(V(ue,-17.77,zW(ue)-.09),V(-5.4,-17.77,6.5),.075,n=4,slot='paint',color=TRIM)
            m.tube(V(ue+.05*side,-17.7,zW(ue)-.14),V(ue+.05*side,-.9,zW(ue)-.14),.065,n=6,slot='metal',color=ALU)
    if not lod: m.tube(V(-5.4,-17.75,6.61),V(-5.4,vend(-5.4),6.61),.09,n=6,slot='paint',color=CAP)
    # ------------------------------------------------ cupola on the ridge
    u0,u1,v0,v1=-2.35,-.25,4.8,6.7; head=11.62
    for a,c in (((u0,v0),(u1,v0)),((u1,v0),(u1,v1)),((u1,v1),(u0,v1)),((u0,v1),(u0,v0))):
        def fn(f,L):
            q(f,0,L,9.5,head,0,CUP,'board_batten')
            x0,x1=.32,L-.32
            q(f,x0,x1,10.5,11.4,.008,LOUV)
            if lod: return
            for i in range(6): z=10.54+i*.145; f.poly([(x0,-.012,z+.1),(x0,-.07,z),(x1,-.07,z),(x1,-.012,z+.1)],'wood','#6a5a4c')
            for x in (x0-.08,x1): bx(f,x,x+.08,0,.085,10.42,11.48,TRIM)
            bx(f,x0-.1,x1+.1,0,.09,11.4,11.5,TRIM,skip=''); bx(f,x0-.1,x1+.1,0,.11,10.4,10.5,TRIM,skip='')
            for x in (0,L-.11): bx(f,x,x+.11,0,.03,9.5,head,TRIM)
        pa,pc=P(*a),P(*c); f=Mesh(); fn(f,math.dist(pa,pc)); m.add(f,at=(pa[0],pa[1],0),yaw=math.atan2(pc[1]-pa[1],pc[0]-pa[0]))
    e=.24; c=[(u0-e,v0-e),(u1+e,v0-e),(u1+e,v1+e),(u0-e,v1+e)]; mid=((u0+u1)/2,(v0+v1)/2)
    for i in range(4):
        a,d=c[i],c[(i+1)%4]
        m.poly([V(*a,head),V(*d,head),V(*mid,12.18)],'roof_asphalt',ROOF2)
        m.poly([V(*a,head-.1),V(*d,head-.1),V(*d,head),V(*a,head)],'paint',TRIM)
    m.poly([V(*p,head-.1) for p in c[::-1]],'paint',TRIM)
    if not lod:
        m.tube(V(*mid,12.1),V(*mid,12.75),.025,n=6,slot='metal',color=IRON)
        m.tube(V(mid[0]-.35,mid[1],12.55),V(mid[0]+.35,mid[1],12.55),.018,n=5,slot='metal',color=IRON)
        m.poly([V(mid[0]+.2,mid[1],12.55),V(mid[0]+.45,mid[1],12.46),V(mid[0]+.45,mid[1],12.66)],'metal',IRON)
        m.poly([V(mid[0]+.45,mid[1],12.66),V(mid[0]+.45,mid[1],12.46),V(mid[0]+.2,mid[1],12.55)],'metal',IRON)
