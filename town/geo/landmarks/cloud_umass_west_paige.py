"""Paige Laboratory, UMass Amherst (toa-3511): a three-storey red brick laboratory block of 1950, renovated in 2014.

MEASURED (2015 public laser scan): flat white roof at 12.14 m, parapet 12.85 m, brick penthouse, metal units, two stacks to
 16.45 m, ground about 0.2 m along the south-west half of the front, 1.1 m along the north-east half, about -2 m at the back.
MEASURED (record): outline, the shallow front pavilion, the small shaft on the north-west side.
FOUND (umass.edu planning, design and construction page "Paige Laboratory Renovation (2014)", four photographs; MassGIS
 aerials 2019 to 2025): red brick, thirteen bays in front (five, three, five) with flat brick strips between the windows,
 cream belt course over the ground storey, cream cornice and brick parapet, four engaged cream columns on the two upper
 storeys of the middle pavilion, windows with thin bars set in from the edges, front steps with a planter, a five-bay
 north-east end with the door in the middle, two blind panels beside it, steps and a ramp with rails.
INFERRED: the window heights (scaled from the photographs), the penthouse window, which roof box is which.
MADE UP: the whole north-west back (windows, basement windows, door and its canopy), the south-west end (same five bays,
 basement door at the stair the record shows), lamps, the small roof pipes.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from old_campus_common import face,q,bx,offset,turned

NAME='cloud_umass_west_paige';IDS=['toa-3511'];SEAT={'toa-3511':.82}
BRICK='#b5744b';PIER='#af6f48';BLIND='#a36746';CREAM='#d5d1c6';CREAM2='#c2beb3';BASE='#aba69a';CONC='#a7a399'
FRAME='#b9bbb0';GL=('#566664','#4b5b5c','#62716e','#526260');DOORC='#3d4446';IRON='#3a3d3e';ROOF='#d6d5d0';METAL='#9a9ea0'
UA,UB,VF,VB=-22.12,22.13,-8.07,8.21
PA,PB,PV,PG=-5.3,5.42,-8.35,-8.76          # pavilion: ends, upper wall, ground storey
UC=.06
SIDE=(6.6,9.35,12.1,14.85,17.6);FRONT=[UC-s for s in SIDE[::-1]]+[UC+s for s in SIDE]
END=(-5.3,-2.6,.07,2.75,5.45)
ROWS=((2.13,4.15),(5.6,7.7),(9.1,11.15))
TOP=12.25
HI=[(UA,VF),(PA,VF),(PA,-8.7),(PB,-8.7),(PB,VF),(UB,VF),(UB,VB),(-4.01,VB),(-4.01,8.74),(-5.38,8.74),(-5.38,VB),(UA,VB)]
LOW=[(x,PG if y==-8.7 else y) for x,y in HI]

def interp(tab,t):
    if t<=tab[0][0]:return tab[0][1]
    for (a,x),(b,y) in zip(tab,tab[1:]):
        if t<=b:return x+(y-x)*(t-a)/(b-a)
    return tab[-1][1]
GF=[(-22,.03),(-18,.23),(-2,.3),(2,1.25),(22,.92)]
GB=[(-22,-2.08),(-6,-2.1),(2,-2.0),(6,-1.73),(10,-1.39),(14,-1.05),(18,-.82),(22,-.48)]
GE=[(-8,.65),(-2,.9),(2,.25),(6,0),(8.2,-.3)]
GW=[(-8,-.07),(-6,-.49),(-3,-1.9),(2,-2.0),(8.2,-2.1)]

# ------------------------------------------------------------ openings
def reveal(f,x0,x1,z0,z1,dp,col,slot='brick'):
    for p in ([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],
              [(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],[(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)]):f.poly(p,slot,col)

def window(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.18;h=int(abs(x0*7+z0*3))
    reveal(f,x0,x1,z0,z1,dp,'#975d3f')
    q(f,x0,x1,z0,z1,-dp,GL[h%4],'glass')
    zm=z0+(z1-z0)*.5;d=-dp+.025
    for a,b,c,e in ((x0,x0+.07,z0,z1),(x1-.07,x1,z0,z1),(x0+.07,x1-.07,z1-.07,z1),(x0+.07,x1-.07,z0,z0+.09),(x0+.07,x1-.07,zm-.04,zm+.04)):
        q(f,a,b,c,e,d,FRAME,'paint')
    for t in (x0+.3,x1-.3):
        for c,e in ((z0+.09,zm-.04),(zm+.04,z1-.07)):q(f,t-.013,t+.013,c,e,d-.006,FRAME,'paint')
    for t in (z0+.34,z1-.32):q(f,x0+.07,x1-.07,t-.013,t+.013,d-.002,FRAME,'paint')
    if h%7<3:q(f,x0+.07,x1-.07,z1-(.35+.2*(h%3)),z1-.07,d-.015,'#a9ab9f','paint')
    bx(f,x0-.06,x1+.06,0,.09,z0-.12,z0,CREAM2,'stone','b')
    q(f,x0-.04,x1+.04,z1,z1+.12,.012,CREAM2,'stone')

def panel(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];reveal(f,x0,x1,z0,z1,.09,'#975d3f');q(f,x0,x1,z0,z1,-.09,BLIND)
    bx(f,x0-.06,x1+.06,0,.07,z0-.12,z0,CREAM2,'stone','b');q(f,x0-.04,x1+.04,z1,z1+.12,.012,CREAM2,'stone')

def door(f,o):
    """Glazed leaves 2.1 m high with push bars, a transom light, in a deep cream frame."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.3;zt=z0+2.14
    reveal(f,x0,x1,z0,z1,dp,CREAM2,'paint');q(f,x0,x1,z0,z1,-dp,'#232a2d','glass')
    n=2 if x1-x0>1.3 else 1;w=(x1-x0)/n;d=-dp+.05
    for i in range(n):
        a,b=x0+i*w+.012,x0+(i+1)*w-.012;s,t=a+.12,b-.12
        for c,e,g,h in ((a,s,z0+.02,zt),(t,b,z0+.02,zt),(s,t,z0+.02,z0+.3),(s,t,zt-.14,zt),(s,t,z0+1.0,z0+1.07)):q(f,c,e,g,h,d,DOORC,'paint')
        for g,h in ((z0+.3,z0+1.0),(z0+1.07,zt-.14)):q(f,s,t,g,h,d-.025,'#4a5a5e','glass')
        k=b-.17 if (i==0 and n==2) else a+.13
        bx(f,k,k+.035,d+.05,d+.085,z0+.92,z0+1.35,'#c8c9c4','metal','')
        for z in (z0+.95,z0+1.3):bx(f,k,k+.035,d,d+.05,z,z+.03,'#c8c9c4','metal','bf')
    if z1-zt>.2:
        q(f,x0,x1,zt,zt+.11,d+.02,DOORC,'paint');q(f,x0+.06,x1-.06,zt+.11,z1-.06,d-.02,GL[1],'glass')
        for t in (x0+.3,x1-.3,(x0+x1)/2):q(f,t-.015,t+.015,zt+.11,z1-.06,d,FRAME,'paint')

def wall(f,L,z0,z1,ops,lod,col=BRICK):
    ops=[o for o in ops if o['z0']>z0 and o['x0']>.01 and o['x1']<L-.01]
    if lod:
        q(f,0,L,z0,z1,0,col)
        for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,DOORC if o.get('k')=='door' else BLIND if o.get('k')=='panel' else GL[0],'glass' if not o.get('k') else 'paint')
        return
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,col);z=max(z,o['z1'])
        q(f,a,b,z,z1,0,col)
    for o in ops:(door if o.get('k')=='door' else panel if o.get('k')=='panel' else window)(f,o)

def W(x,w,z0,z1,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,**k)

def strips(f,xs,w,lod):
    """Flat brick strips between neighbouring bays on the two upper storeys."""
    if lod:return
    for a,b in zip(xs,xs[1:]):
        c=(a+b)/2;bx(f,c-w/2,c+w/2,0,.09,4.62,11.75,PIER,'brick','bd')

def lamp(f,x,z):
    bx(f,x-.04,x+.04,0,.12,z+.22,z+.26,IRON,'metal','b')
    bx(f,x-.08,x+.08,.05,.2,z-.12,z+.2,'#e8dfb8','lit_glass','');bx(f,x-.11,x+.11,.02,.23,z+.2,z+.27,IRON,'metal','')

def rail(m,pts,h=.98):
    for j_,(a,b) in enumerate(zip(pts,pts[1:])):
        for k in (h,h*.5):m.tube((a[0],a[1],a[2]+k),(b[0],b[1],b[2]+k),.028,n=4,slot='metal',color=METAL,caps=False)
        n=max(1,round(math.dist(a[:2],b[:2])/1.3))
        for i in range(1 if j_ else 0,n+1):
            t=i/n;p=[a[j]+(b[j]-a[j])*t for j in range(3)];m.tube(p,(p[0],p[1],p[2]+h+.02),.03,n=4,slot='metal',color=METAL)

def ring(m,pts,profile,slot,color):
    for (d0,a),(d1,b) in zip(profile,profile[1:]):
        P,Q=offset(pts,d0),offset(pts,d1)
        for i in range(len(pts)):
            j=(i+1)%len(pts);m.poly([(*P[i],a),(*P[j],a),(*Q[j],b),(*Q[i],b)],slot,color)

# ------------------------------------------------------------ the building
def draw(m,b,lod,pieces):
    def run(p0,p1,fn):face(m,p0,p1,fn)
    # front, the two plain halves
    for a,e,cols in ((UA,PA,FRONT[:5]),(PB,UB,FRONT[5:])):
        def fn(f,L,a=a,cols=cols):
            ops=[W(u-a,1.6,*r) for u in cols for r in ROWS]
            low=-.3
            wall(f,L,low,TOP,ops,lod);strips(f,[u-a for u in cols],.78,lod)
            if not lod:
                for u in (cols[1],cols[3]):
                    g=interp(GF,u)
                    if g<.5:
                        bx(f,u-a-.6,u-a+.6,0,.05,g+.2,g+.75,'#55595a','metal','b')
                        for i in range(5):q(f,u-a-.55,u-a+.55,g+.26+i*.1,g+.3+i*.1,.06,'#2f3334','metal')
        run((a,VF),(e,VF),fn)
    mids=(UC-2.9,UC,UC+2.9)
    def up(f,L):                                       # pavilion, upper storeys behind the columns
        wall(f,L,4.45,TOP,[W(u-PA,1.6,*r) for u in mids for r in ROWS[1:]],lod)
    run((PA,PV),(PB,PV),up)
    def low(f,L):
        x=UC-PA;ops=[W(u-PA,1.5,*ROWS[0]) for u in (mids[0],mids[2])]+[W(x,1.7,1.2,3.75,k='door')]
        wall(f,L,-.3,4.45,ops,lod)
        if lod:q(f,x-1.3,x+1.3,3.78,4.15,.2,CREAM,'paint');return
        for s in (-1,1):
            c=x+s*1.07;bx(f,c-.19,c+.19,0,.14,1.2,3.75,CREAM,'stone','bd');bx(f,c-.23,c+.23,0,.18,1.2,1.5,CREAM2,'stone','bd')
        bx(f,x-1.3,x+1.3,0,.16,3.75,4.02,CREAM,'stone','b');bx(f,x-1.45,x+1.45,0,.42,4.02,4.16,CREAM2,'stone','b')
        lamp(f,x-1.55,2.9);lamp(f,x+1.55,2.9)
    run((PA,PG),(PB,PG),low)
    for u,s in ((PA,-1),(PB,1)):                       # pavilion returns
        p0,p1=((u,VF),(u,PG)) if s<0 else ((u,PG),(u,VF))
        run(p0,p1,lambda f,L:q(f,0,L,-.3,4.45,0,BRICK))
        p0,p1=((u,VF),(u,PV)) if s<0 else ((u,PV),(u,VF))
        run(p0,p1,lambda f,L:q(f,0,L,4.45,TOP,0,BRICK))
    # north-east end
    def ne(f,L):
        xs=[v-VF for v in END]
        ops=[W(x,1.25,*r) for x in xs for r in ROWS[1:]]+[W(x,1.25,*ROWS[0]) for x in xs[:2]]
        ops+=[W(x,1.25,2.13,4.1,k='panel') for x in xs[3:]]+[W(xs[2],1.15,1.25,3.6,k='door')]
        wall(f,L,-.75,TOP,ops,lod);strips(f,xs,.82,lod)
        x=xs[2]
        if lod:q(f,x-.85,x+.85,3.62,3.95,.2,CREAM,'paint');return
        for s in (-1,1):c=x+s*.73;bx(f,c-.14,c+.14,0,.12,1.25,3.6,CREAM,'stone','bd')
        bx(f,x-.9,x+.9,0,.14,3.6,3.84,CREAM,'stone','b');bx(f,x-1.05,x+1.05,0,.5,3.84,3.98,CREAM2,'stone','b')
        lamp(f,x-1.12,2.8);lamp(f,x+1.12,2.8)
    run((UB,VF),(UB,VB),ne)
    # south-west end
    def sw(f,L):
        xs=[VB-v for v in END[::-1]]                  # x runs from the north corner
        ops=[W(x,1.25,*r) for x in xs for r in ROWS]
        ops+=[W(x,1.1,-.75,.45) for x in xs[:3]]+[W(VB+5.3,1.1,-.42,1.78,k='door')]
        wall(f,L,-2.55,TOP,ops,lod);strips(f,xs,.82,lod)
        if not lod:lamp(f,VB+5.3-.85,1.5)
    run((UA,VB),(UA,VF),sw)
    # back (north-west)
    cols=FRONT+list(mids);cols.sort()
    for a,e in ((UB,-4.01),(-5.38,UA)):
        def fn(f,L,a=a,e=e):
            here=[u for u in cols if e<u<a];xs=sorted(a-u for u in here);ops=[W(x,1.6,*r) for x in xs for r in ROWS]
            for u in here:
                g=interp(GB,u)
                if abs(u+9.29)<.1:ops.append(W(a-u,1.7,-2.05,.3,k='door'))
                elif g<-.95:ops.append(W(a-u,1.3,max(g+.3,-1.0),.45))
            low=min(interp(GB,a),interp(GB,e))-.45
            wall(f,L,low,TOP,ops,lod);strips(f,xs,.78,lod)
            if not lod and a<0:
                x=a+9.29;bx(f,x-1.3,x+1.3,0,1.0,.55,.72,CREAM2,'concrete','b');lamp(f,x+1.15,-.3)
                bx(f,x+1.6,x+2.1,0,.25,-1.4,-.6,'#8d918f','metal','b')
        run((a,VB),(e,VB),fn)
    for p0,p1 in (((-4.01,VB),(-4.01,8.74)),((-4.01,8.74),(-5.38,8.74)),((-5.38,8.74),(-5.38,VB))):
        run(p0,p1,lambda f,L:q(f,0,L,-2.55,TOP,0,BRICK))
    # belt course, water table, cornice, parapet
    if lod:
        ring(m,LOW,[(.06,4.3),(.06,4.62),(0,4.62)],'stone',CREAM)
        ring(m,HI,[(0,11.75),(.3,12.25),(0,12.25),(0,12.82),(-.32,12.82),(-.32,12.14)],'paint',CREAM)
    else:
        ring(m,LOW,[(0,4.3),(.08,4.32),(.09,4.56),(.13,4.57),(.13,4.62),(-.02,4.64)],'stone',CREAM)
        ring(m,HI,[(0,11.75),(.07,11.77),(.08,11.95),(.2,11.99),(.2,12.08),(.32,12.14),(.34,12.25),(.015,12.27)],'paint',CREAM)
        ring(m,HI,[(.015,12.27),(.015,12.65),(.07,12.66),(.08,12.82),(-.34,12.82),(-.34,12.66),(-.3,12.65),(-.3,12.14)],'stone','#8f8a80')
        ring(m,HI,[(.02,12.27),(.02,12.65)],'brick',BRICK)
    # the pavilion floor line and the roof
    f=Mesh();q(f,PA,PB,4.45,4.6,0,CREAM,'stone');m.poly([(PA,PG,4.58),(PB,PG,4.58),(PB,PV,4.58),(PA,PV,4.58)],'stone',CREAM2)
    m.poly([(*p,12.14) for p in offset(HI,-.3)],'roof_membrane',ROOF)
    # columns and entablature
    for u in (UC-4.3,UC-1.45,UC+1.45,UC+4.3):
        if lod:m.box(u-.24,u+.24,-8.72,PV+.02,4.62,11.55,'stone',CREAM,'bdu');continue
        m.box(u-.34,u+.34,-8.82,PV+.02,4.62,4.9,'stone',CREAM2,'bd')
        m.lathe([(.3,4.9),(.27,5.1),(.265,7.5),(.23,11.15),(.28,11.22)],n=12,center=(u,-8.52),slot='stone',color=CREAM)
        m.box(u-.32,u+.32,-8.84,PV+.02,11.22,11.42,'stone',CREAM,'b');m.box(u-.36,u+.36,-8.88,PV+.02,11.42,11.55,'stone',CREAM2,'b')
    m.box(PA,PB,-8.82,PV+.02,11.55,11.75,'stone',CREAM,'bu')
    if not lod:
        for i in range(26):
            x=PA+.2+i*(PB-PA-.5)/25;m.box(x,x+.14,-8.9,-8.82,11.6,11.72,'stone',CREAM2,'b')
    m.box(PA+.3,PB-.3,-8.66,-8.4,12.82,12.98,'brick',BRICK,'d')
    roof(m,lod)
    steps(m,lod)

def roof(m,lod):
    z=12.14
    m.box(-11,-8,-3.9,1.8,z,14.6,'brick',PIER,'d');m.box(-11.08,-7.92,-3.98,1.88,14.6,14.75,'stone','#8f8a80','d')
    if not lod:
        m.box(-10.1,-8.9,-3.96,-3.9,13.1,14.1,'glass',GL[1],'bd');m.box(-10.16,-8.84,-3.99,-3.91,13.0,13.1,'stone',CREAM2,'b')
    m.box(-20,-16.6,-3.6,.6,z+.35,13.8,'metal','#a3a8aa','');m.box(-16,-13.2,-4.3,1.4,z+.35,14.55,'metal','#8f969a','')
    for u,v in ((-19.4,-3),(-17.2,0),(-15.4,-3.6),(-13.8,.8)):m.box(u-.12,u+.12,v-.12,v+.12,z,z+.36,'metal','#666b6e','du')
    m.box(-2.9,2.2,-.9,5.4,z,13.35,'metal','#a9adad','d')
    for u,v in ((-.9,1.2),(.1,1.9)):
        m.tube((u,v,13.3),(u,v,16.0),.34,n=6 if lod else 12,slot='metal',color='#b9bec0')
        m.tube((u,v,16.0),(u,v,16.45),.25,n=6 if lod else 12,slot='metal',color='#9aa0a3')
    for u0,u1,v0,v1,h,c in ((3.7,9.1,-.6,3.3,13.45,'#b4b7b4'),(-5.6,-3.2,-.3,3.9,13.25,'#a0a4a4'),(-.5,1.9,-3.9,-3.0,13.45,'#8e9394')):
        m.box(u0,u1,v0,v1,z,h,'metal',c,'d')
    if lod:return
    for i in range(6):m.box(-15.9+i*.45,-15.7+i*.45,-4.35,-4.31,13.0,14.3,'metal','#4e5559','b')
    for u,v in ((12,1),(14,-2),(17,2),(6,-3)):m.tube((u,v,z),(u,v,z+.6),.12,n=8,slot='metal',color='#777c7e')

def steps(m,lod):
    c=CONC
    # front landing with steps down to the south-west and a planter wall
    m.box(UC-2.3,UC+2.3,-11.5,PG+.01,-.35,1.2,'concrete',c,'d')
    n=6;g=.22;h=(1.2-g)/n
    for i in range(1,n):
        a=UC-2.3-.3*i
        m.box(a,a+.3,-11.1,-9.2,-.3,1.2-h*i,'concrete','#b2ada1' if i%2 else c,'d')
    m.box(UC-.9,UC+2.45,-11.75,-11.5,-.35,1.38,'concrete','#b6b1a4','d')
    m.box(UC-1.0,UC+2.55,-11.82,-11.45,1.38,1.48,'concrete',CREAM2,'')
    # north-east door: landing, steps to the north, ramp to the south
    v=END[2]+.0
    m.box(UB+.01,UB+1.9,v-1.1,v+1.3,-.4,1.25,'concrete',c,'d')
    for i in range(1,6):
        a=v+1.3+.3*(i-1)
        m.box(UB+.01,UB+1.9,a,a+.3,-.45,1.25-.17*i,'concrete','#b2ada1' if i%2 else c,'d')
    a,b=(UB+.02,v-1.1,1.25),(UB+.02,-7.6,.75);o=1.55
    m.poly([(b[0],b[1],b[2]),(b[0]+o,b[1],b[2]),(a[0]+o,a[1],a[2]),(a[0],a[1],a[2])],'concrete',c)
    m.poly([(UB+.02+o,-7.6,-.4),(UB+.02+o,v-1.1,-.4),(UB+.02+o,v-1.1,1.25),(UB+.02+o,-7.6,.75)],'concrete','#99958b')
    m.poly([(UB+.02,-7.6,-.4),(UB+.02+o,-7.6,-.4),(UB+.02+o,-7.6,.75),(UB+.02,-7.6,.75)],'concrete','#99958b')
    # south-west basement door and the back door
    m.box(UA-1.35,UA-.01,-6.4,-4.0,-1.9,-.42,'concrete',c,'d')
    m.box(-10.6,-8.0,VB+.01,VB+1.6,-2.4,-2.04,'concrete',c,'d')
    if lod:return
    rail(m,[(UC+2.2,-8.9,1.2),(UC+2.2,-11.4,1.2)])
    rail(m,[(UC-2.2,-11.05,1.2),(UC-3.8,-11.05,.38)]);rail(m,[(UC-2.2,-9.25,1.2),(UC-3.8,-9.25,.38)])
    for x in (UC-.55,UC+2.15):
        m.lathe([(.15,1.48),(.24,1.8),(.27,1.84)],n=10,center=(x,-11.62),slot='paint',color='#9a5b3e')
        m.poly([(x+.25*math.cos(i*math.pi/5),-11.62+.25*math.sin(i*math.pi/5),1.8) for i in range(10)],'paint','#4a3d31')
    rail(m,[(UB+1.82,v-1.02,1.25),(UB+1.82,v+1.3,1.25),(UB+1.82,v+2.8,.4)])
    rail(m,[(UB+.12,v+1.3,1.25),(UB+.12,v+2.8,.4)])
    rail(m,[(UB+1.5,v-1.02,1.25),(UB+1.5,-7.55,.75)])
    rail(m,[(UA-1.28,-4.08,-.42),(UA-1.28,-6.32,-.42),(UA-.15,-6.32,-.42)])
    # hydrant connection by the front steps
    m.tube((UC+4.0,-9.6,.9),(UC+4.0,-9.6,1.75),.11,n=8,slot='paint',color='#9b3a30')
    m.tube((UC+3.82,-9.6,1.6),(UC+4.18,-9.6,1.6),.07,n=6,slot='paint',color='#9b3a30')

draw.angle=23.96
build=turned(draw)
