"""Hawkins Meadow apartments, the south-eastern of the two middle blocks, Amherst, toa-16632: a two-storey red brick
bar of 67 m under three hip roofs that step in plan. The front faces west onto the complex's drive: two one-storey
gabled porches near the ends and two two-storey porticos with tall white columns between them. The back faces east:
four wooden decks and a brick chimney.

MEASURED  2015 laser scan, in the bar's own frame (turned 2.0 degrees): three roofs of the same section (slope 0.41,
          eave 5.86 m, ridge 8.32 m, half width 6.0 m), ridges at u -0.66 (south), 0.93 (middle), -0.51 (north), fitted
          with a median miss of 2 cm; porch roofs (gable, top 4.65 m) and portico pediments (top 7.0 m) with their
          places; the four rear decks (about 4 m by 3.3 m); the chimney (top 9.3 m). Ground along the walls from
          scan/ground-university-drive.txt (0 to -0.3 m); default seat.
FOUND     A public listing page of the complex, link left out on purpose
          (five two-storey buildings, 1963, front and rear entrances, rear
          decks); yardimatrix.com, its page on the complex (1963, six photos looked at: brick fronts with these porches
          and porticos, black shutters, white trim, brown-grey roofs, brick rears with wooden decks, window sleeves, a
          brick rear chimney on a shingled sister). The second page's address contains a house number and is left out.
          MassGIS aerial photograph of 2021: the site plan, four walks to the front doors, four rear decks.
INFERRED  Which of the five blocks each photo shows is worked out from the layout, not labelled. Some sisters have
          tan shingle on the upper storey; no photo ties that to this block, so it is taken as all brick. Window places
          follow the photographed brick fronts; floors at 0.75 and 3.5 m from the photos.
MADE UP   Exact window places on the back and ends, back doors, meters, wall lamps, roof vents, colours of doors on the
          back, the blank plaques by the front doors.
"""
import math
from mesh import Mesh

NAME='cloud_university_drive_hawkins_meadow';IDS=['toa-16632']
ANG=math.atan(.0345)
BRICK='#c4885d';BRICK2='#b47c55';ROOF='#989187';TRIM='#ebe9e2';SHUT='#232527';DOOR='#7c2a27';CONC='#bbb8b0'
WOOD='#a89f90';GLASS='#56636c';CREAM='#d6cab0'
RZ,K,EAVE=8.32,.41,5.86
Z0=-.6;FL=.75
# wall planes: (front u, back u, v from, v to)
SEC={'S':(-6.3,5.0,-33.4,-14.5),'M':(-4.75,6.6,-14.5,14.45),'N':(-6.15,5.15,14.45,33.3)}
RX={'S':-.66,'M':.93,'N':-.51}

def gz(u,v):
    """Ground beside the walls, from the ground file."""
    T=[(-33.5,-.1),(-25.6,-.13),(-21.2,-.2),(-14,-.25),(-9.3,-.18),(-4.8,-.1),(5,-.09),(14.5,-.05),(34,-.02)]
    if u>0:return .02
    for (a,x),(b,y) in zip(T,T[1:]):
        if a<=v<=b:return x+(y-x)*(v-a)/(b-a)
    return T[0][1] if v<0 else T[-1][1]

class Wall:
    """A wall in its own frame: x runs along the wall seen from outside, d outwards, z up."""
    def __init__(s,m,a,b):
        s.m=m;s.a=a;s.L=math.dist(a,b);s.t=((b[0]-a[0])/s.L,(b[1]-a[1])/s.L);s.n=(s.t[1],-s.t[0])
    def p(s,x,d,z):return (s.a[0]+s.t[0]*x+s.n[0]*d,s.a[1]+s.t[1]*x+s.n[1]*d,z)
    def q(s,x0,x1,z0,z1,d,color,slot):
        s.m.poly([s.p(x0,d,z0),s.p(x1,d,z0),s.p(x1,d,z1),s.p(x0,d,z1)],slot,color)
    def box(s,x0,x1,d0,d1,z0,z1,color,slot,skip='b'):
        P=s.p
        F=dict(f=[P(x0,d1,z0),P(x1,d1,z0),P(x1,d1,z1),P(x0,d1,z1)],b=[P(x1,d0,z0),P(x0,d0,z0),P(x0,d0,z1),P(x1,d0,z1)],
               l=[P(x0,d0,z0),P(x0,d1,z0),P(x0,d1,z1),P(x0,d0,z1)],r=[P(x1,d1,z0),P(x1,d0,z0),P(x1,d0,z1),P(x1,d1,z1)],
               u=[P(x0,d1,z1),P(x1,d1,z1),P(x1,d0,z1),P(x0,d0,z1)],d=[P(x0,d0,z0),P(x1,d0,z0),P(x1,d1,z0),P(x0,d1,z0)])
        for k,v in F.items():
            if k not in skip:s.m.poly(v,slot,color)

def skin(w,ops,lod,color):
    """The brick face with its openings cut out."""
    xs=sorted({0,w.L,*[o[0] for o in ops],*[o[1] for o in ops]})
    for a,b in zip(xs,xs[1:]):
        if b-a<1e-4:continue
        z=Z0
        for o in sorted([o for o in ops if o[0]<=a+1e-4 and o[1]>=b-1e-4],key=lambda o:o[2]):
            if o[2]>z+1e-4:w.q(a,b,z,o[2],0,color,'brick')
            z=max(z,o[3])
        if EAVE>z+1e-4:w.q(a,b,z,EAVE,0,color,'brick')

def window(w,x0,x1,z0,z1,kind,shut,lod):
    """kind: 1 single, 2 pair, 0 small."""
    if lod:
        w.q(x0,x1,z0,z1,.02,GLASS,'glass')
        return
    D=-.11
    for a,b,c,d in ((x0,x0,z0,z1),(x1,x1,z0,z1)):
        e=[w.p(a,0,c),w.p(a,D,c),w.p(a,D,d),w.p(a,0,d)]
        w.m.poly(e if a==x0 else e[::-1],'brick',BRICK2)
    w.m.poly([w.p(x0,D,z1),w.p(x0,0,z1),w.p(x1,0,z1),w.p(x1,D,z1)][::-1],'brick',BRICK2)
    w.m.poly([w.p(x0,D,z0),w.p(x1,D,z0),w.p(x1,0,z0),w.p(x0,0,z0)][::-1],'paint',TRIM)
    w.q(x0,x1,z0,z1,D,GLASS,'glass')
    n=2 if kind==2 else 1;wd=(x1-x0)/n
    for i in range(n):
        a,b=x0+i*wd,x0+(i+1)*wd;f=.07
        for q in ((a,a+f,z0,z1),(b-f,b,z0,z1),(a+f,b-f,z1-f,z1),(a+f,b-f,z0,z0+f),(a+f,b-f,(z0+z1)/2-.03,(z0+z1)/2+.035)):
            w.q(*q,D+.03,TRIM,'paint')
    w.box(x0-.06,x1+.06,0,.07,z0-.09,z0,TRIM,'paint')                 # sill
    w.box(x0-.03,x1+.03,0,.025,z1,z1+.13,BRICK2,'brick',skip='bd')     # soldier course
    if shut:
        for a,b in ((x0-.44,x0-.08),(x1+.08,x1+.44)):
            w.box(a,b,0,.04,z0,z1,SHUT,'paint')
            for z in (z0+.08,(z0+z1)/2-.02,z1-.12):w.q(a+.05,b-.05,z,z+.05,.046,'#35393d','paint')

def door(w,x,color,lod,surround=True):
    z0,z1=FL,FL+2.1
    if lod:w.q(x-.5,x+.5,z0,z1,.02,color,'paint');return
    D=-.1
    w.m.poly([w.p(x-.5,0,z0),w.p(x-.5,D,z0),w.p(x-.5,D,z1),w.p(x-.5,0,z1)],'paint',TRIM)
    w.m.poly([w.p(x+.5,0,z1),w.p(x+.5,D,z1),w.p(x+.5,D,z0),w.p(x+.5,0,z0)],'paint',TRIM)
    w.m.poly([w.p(x-.5,D,z1),w.p(x-.5,0,z1),w.p(x+.5,0,z1),w.p(x+.5,D,z1)][::-1],'paint',TRIM)
    w.q(x-.5,x+.5,z0,z1,D,color,'paint')
    for a,b,c,d in ((-.36,-.05,.2,.85),(.05,.36,.2,.85),(-.36,-.05,1.0,1.6),(.05,.36,1.0,1.6)):
        w.box(x+a,x+b,D,D+.02,z0+c,z0+d,color,'paint')
    w.q(x-.34,x+.34,z0+1.7,z0+1.95,D+.012,GLASS,'glass')
    w.box(x+.3,x+.38,D,D+.06,z0+1.0,z0+1.08,'#b79a54','metal')
    w.box(x-.55,x+.55,-.02,.14,z0-.08,z0+.03,CONC,'concrete')
    if surround:
        for a in (-.66,.5):w.box(x+a,x+a+.16,0,.07,z0,z1+.06,TRIM,'paint')
        w.box(x-.72,x+.72,0,.1,z1+.06,z1+.26,TRIM,'paint')
        w.m.poly([w.p(x-.72,.06,z1+.26),w.p(x+.72,.06,z1+.26),w.p(x,.06,z1+.56)],'paint',TRIM)

def wall(m,a,b,wins,doors,lod,color=BRICK):
    """wins: (x centre, width, z0, z1, kind, shutters)."""
    w=Wall(m,a,b)
    ops=[] if lod else [(x-wd/2,x+wd/2,z0,z1) for x,wd,z0,z1,*_ in wins]+[(x-.5,x+.5,FL,FL+2.1) for x,*_ in doors]
    skin(w,ops,lod,color)
    for x,wd,z0,z1,kind,sh in wins:window(w,x-wd/2,x+wd/2,z0,z1,kind,sh,lod)
    for x,c,sur in doors:door(w,x,c,lod,sur)
    if not lod:w.box(0,w.L,0,.03,Z0,.22,'#8d8981','concrete',skip='bdlr')
    return w

LOW=(1.4,2.8);UP=(4.25,5.6)
def both(v,kind,sh,floors=(LOW,UP)):
    wd={0:.6,1:.95,2:1.7}[kind]
    out=[]
    for z0,z1 in floors:
        if kind==0:z0,z1=z0+.6,z1
        out.append((v,wd,z0,z1,kind,sh if kind else False))
    return out

def front_list(sec):
    """(v, windows) of each front."""
    W=[];D=[]
    if sec in 'SN':
        e,s=(-33.4,1) if sec=='S' else (33.3,-1)
        for d,k in ((2.3,1),(5.6,2),(13.1,2),(16.6,2)):W+=both(e+s*d,k,True)
        D=[e+s*9.7]
    else:
        for v,k in ((-11.6,2),(-2.9,2),(0,0),(2.9,2),(11.8,2)):W+=both(v,k,k==2)
        for v in (-7.2,7.25):W+=both(v,1,False,(UP,));D.append(v)
    return W,D

def back_list(sec):
    W=[];D=[]
    v0,v1=SEC[sec][2:]
    if sec in 'SN':
        e,s=(-33.4,1) if sec=='S' else (33.3,-1)
        for d,k in ((2.2,1),(5.6,2),(14.0,2),(16.9,1)):W+=both(e+s*d,k,False)
        D=[e+s*9.7]
        W+=both(e+s*7.7,0,False)+both(e+s*11.6,1,False,(UP,))
    else:
        for v,k in ((-12.3,1),(-3.4,2),(2.6,2),(12.2,1),(-10.0,0),(10.0,0)):W+=both(v,k,False)
        for v in (-7.4,7.4):W+=both(v,2,False,(UP,));D.append(v)
    return W,D

def walls(m,lod):
    for sec,(uf,ub,v0,v1) in SEC.items():
        W,D=front_list(sec)                                             # front, seen from the west: x runs to -v
        wall(m,(uf,v1),(uf,v0),[(v1-v,*r) for v,*r in W],[(v1-v,DOOR,True) for v in D],lod)
        W,D=back_list(sec)
        w=wall(m,(ub,v0),(ub,v1),[(v-v0,*r) for v,*r in W],[(v-v0,'#e6e4dc',False) for v in D],lod)
        if not lod:
            for x,wd,z0,z1,kind,sh in [(v-v0,*r) for v,*r in W]:
                if z0>4 and kind:w.box(x-.34,x+.34,0,.16,3.62,4.02,'#c3b294','metal')       # sleeves under the upper windows
    # ends
    for sec,v,sh in (('S',-33.4,False),('N',33.3,True)):
        uf,ub=SEC[sec][:2];L=ub-uf
        W=both(2.7,1,sh)+both(L-2.7,1,sh)
        if sec=='S':w=wall(m,(uf,v),(ub,v),W,[],lod)
        else:w=wall(m,(ub,v),(uf,v),W,[],lod)
        if not lod:
            for x in (2.7,L-2.7):w.box(x-.34,x+.34,0,.16,3.62,4.02,'#c3b294','metal')
    # the jogs between the sections
    for a,b in (((-6.3,-14.5),(-4.75,-14.5)),((6.6,-14.5),(5.0,-14.5)),((-4.75,14.45),(-6.15,14.45)),((5.15,14.45),(6.6,14.45))):
        wall(m,a,b,[],[],lod)

def roofs(m,lod):
    R=lambda u,x:RZ-K*abs(u-x)
    for sec,(y0,y1,h0,h1) in dict(S=(-33.75,-14.15,True,False),M=(-14.8,14.75,False,False),N=(14.15,33.65,False,True)).items():
        x=RX[sec];a,b=x-6.0,x+6.0;ze=RZ-K*6.0;hip=(RZ-ze)/K
        r0=(x,y0+hip if h0 else y0,RZ);r1=(x,y1-hip if h1 else y1,RZ)
        e=[(a,y0,ze),(b,y0,ze),(b,y1,ze),(a,y1,ze)]
        m.poly([e[1],e[2],r1,r0],'roof_asphalt',ROOF)
        m.poly([e[3],e[0],r0,r1],'roof_asphalt',ROOF)
        for hipped,i,j,r,end in ((h0,0,1,r0,y0),(h1,2,3,r1,y1)):
            if hipped:m.poly([e[i],e[j],r],'roof_asphalt',ROOF)
            else:                                                      # gable where it meets the next roof
                m.poly([e[i],e[j],r],'brick',BRICK)
                if not lod:
                    for p in (e[i],e[j]):
                        d=.06 if end==y0 else -.06
                        q=[p,r,(r[0],r[1],r[2]-.18),(p[0],p[1],p[2]-.18)]
                        q=[(c[0],c[1]-d,c[2]) for c in q]
                        m.poly(q,'paint',TRIM);m.poly(q[::-1],'paint',TRIM)
        # soffit, fascia and gutter
        m.poly([e[0],e[3],e[2],e[1]],'paint',TRIM)
        if lod:continue
        for u,s in ((a,-1),(b,1)):m.box(u-.02 if s>0 else u-.1,u+.1 if s>0 else u+.02,y0,y1,ze-.2,ze+.01,'paint',TRIM)
        for hipped,end in ((h0,y0),(h1,y1)):
            if hipped:m.box(a,b,end-.04,end+.04,ze-.2,ze+.01,'paint',TRIM)
        for v,u in ((y0+4,x-2.0),((y0+y1)/2,x+2.2),(y1-4,x+1.6)):
            z=R(u,x);m.tube((u,v,z-.05),(u,v,z+.35),.07,n=6,slot='metal',color='#6d6f70')

def gable_roof(m,uo,ui_e,ui_r,v,hw,ze,zr,lod):
    """Small gable roof running out to uo (west), ridge along u."""
    A,B=(uo,v-hw,ze),(uo,v+hw,ze);T=(uo,v,zr)
    C,D=(ui_e,v-hw,ze),(ui_e,v+hw,ze);E=(ui_r,v,zr)
    m.poly([A,C,E,T][::-1],'roof_asphalt',ROOF);m.poly([B,T,E,D][::-1],'roof_asphalt',ROOF)
    for p in ([A,C,E,T],[B,T,E,D]):                                    # undersides
        q=[(c[0],c[1],c[2]-.07) for c in p];m.poly(q,'paint',TRIM)
    if lod:return
    for p in (A,B):
        q=[p,T,(T[0],T[1],T[2]-.2),(p[0],p[1],p[2]-.2)]
        q=[(c[0]-.02,c[1],c[2]) for c in q]
        if p[1]>v:q=q[::-1]
        m.poly(q,'paint',TRIM)
    for p,q_ in ((A,C),(B,D)):
        m.box(uo,min(p[0]+9,ui_e),p[1]-.05,p[1]+.05,ze-.18,ze-.01,'paint',TRIM)

def column(m,u,v,z0,z1,r,lod):
    m.tube((u,v,z0),(u,v,z1),r,r*.85,n=6 if lod else 10,slot='paint',color=TRIM,caps=False)
    if not lod:
        for z,h in ((z0,.14),(z1-.12,.12)):m.box(u-r-.04,u+r+.04,v-r-.04,v+r+.04,z,z+h,'paint',TRIM)

def rail(m,a,b,lod,color=TRIM,h=.95,posts=(True,True)):
    """A railing with balusters from a to b (points on the walking surface)."""
    m.tube((a[0],a[1],a[2]+h),(b[0],b[1],b[2]+h),.045,n=4,slot='paint',color=color)
    m.tube((a[0],a[1],a[2]+.12),(b[0],b[1],b[2]+.12),.03,n=4,slot='paint',color=color,caps=False)
    L=math.dist(a[:2],b[:2]);n=max(1,round(L/.2))
    for i in range(n+1):
        t=i/n;x,y,z=(a[k]+(b[k]-a[k])*t for k in range(3))
        post=i in (0,n)
        if post and not posts[0 if i==0 else 1]:continue
        r=.055 if post else .018
        m.box(x-r,x+r,y-r,y+r,z,z+h+(.07 if post else 0),'paint',color,'d' if post else 'ud')

def stoop(m,uw,uo,v,hw,g,lod):
    """Porch floor and the flight of steps down from it, with rails."""
    m.box(uo,uw,v-hw,v+hw,g-.3,FL,'concrete',CONC,'dr')
    n=5;rise=(FL-g)/n;sw=.95
    for i in range(1,n):
        m.box(uo-i*.3,uo-(i-1)*.3,v-sw,v+sw,g-.3,FL-i*rise,'concrete',CONC,'dr')
    if lod:return
    for s in (-1,1):
        rail(m,(uo+.06,v+s*(hw-.07),FL),(uw-.1,v+s*(hw-.07),FL),lod)
        rail(m,(uo+.06,v+s*(hw-.07),FL),(uo+.06,v+s*sw,FL),lod,posts=(False,True))
        rail(m,(uo-.09,v+s*(sw-.014),FL-rise*.5),(uo-(n-1)*.3+.05,v+s*(sw-.014),g+rise*.7),lod)

def porches(m,lod):
    """One storey porches near the ends."""
    for v,uw in ((-23.7,-6.3),(23.55,-6.15)):
        uo=uw-1.75;g=gz(uo,v)
        stoop(m,uw,uo,v,1.95,g,lod)
        gable_roof(m,uw-2.05,uw,uw,v,2.45,3.45,4.65,lod)
        for s in (-1,1):
            column(m,uo+.15,v+s*1.75,FL,3.2,.14,lod)
            if not lod:m.box(uw-.09,uw,v+s*1.75-.13,v+s*1.75+.13,FL,3.2,'paint',TRIM,'r')
        m.box(uo,uo+.3,v-1.95,v+1.95,3.2,3.43,'paint',TRIM)
        for y in (v-1.95,v+1.67):m.box(uo+.3,uw,y,y+.28,3.2,3.43,'paint',TRIM,'r')
        # pediment with its low arch
        u=uo-.02
        arc=[(u,v+1.7*math.cos(a),3.43+.42*math.sin(a)) for a in [math.pi*i/8 for i in range(9)]]     # +v to -v
        top=[(u,v+2.25*(1-i/8*2),3.46+1.1*(1-abs(1-i/8*2))) for i in range(9)]
        for i in range(8):m.poly([arc[i],top[i],top[i+1],arc[i+1]][::-1],'clapboard',CREAM)
        if not lod:
            for i in range(8):m.tube((u-.02,*arc[i][1:]),(u-.02,*arc[i+1][1:]),.045,n=4,slot='paint',color=TRIM,caps=False)
            m.box(uw-1.0,uw-.9,v-.08,v+.08,3.13,3.3,'lit_glass','#e8dcae')

def porticos(m,lod):
    """Two storey porticos with a pediment above the eaves."""
    uw=-4.75;a=RX['M']-6.0
    for v in (-7.2,7.25):
        uo=uw-1.75;g=gz(uo,v)
        stoop(m,uw,uo,v,1.95,g,lod)
        ur=RX['M']-(RZ-7.0)/K
        gable_roof(m,uw-1.9,a+.05,ur,v,2.05,5.96,7.0,lod)
        for s in (-1,1):
            column(m,uo+.2,v+s*1.65,FL,5.62,.17,lod)
            m.box(uo+.35,uw,v+s*1.85-(.25 if s>0 else 0),v+s*1.85+(0 if s>0 else .25),5.62,5.95,'paint',TRIM,'r')
        m.box(uo,uo+.35,v-1.85,v+1.85,5.62,5.95,'paint',TRIM)
        m.box(uo+.35,uw,v-1.6,v+1.6,5.63,5.65,'paint',TRIM,'u')
        m.poly([(uo-.02,v+1.95,5.95),(uo-.02,v,6.93),(uo-.02,v-1.95,5.95)][::-1],'clapboard',CREAM)
        if not lod:
            m.box(uo-.08,uo,v-2.0,v+2.0,5.9,6.04,'paint',TRIM,'r')
            m.box(uw-.95,uw-.75,v-.1,v+.1,5.45,5.66,'lit_glass','#e8dcae')

def fittings(m,lod):
    if lod:return
    # blank plaques and lamps beside the front doors
    for v,uw in ((-23.7,-6.3),(-7.2,-4.75),(7.25,-4.75),(23.55,-6.15)):
        m.box(uw-.04,uw,v+.95,v+1.45,1.95,2.3,'paint','#2c2f33','r')
        m.box(uw-.14,uw,v-1.1,v-.94,2.3,2.58,'lit_glass','#e8dcae','r')
        m.box(uw-.17,uw,v-1.13,v-.91,2.58,2.63,'metal','#1f2021','r')
        g=gz(uw-3.5,v)
        m.box(uw-5.6,uw-2.9,v-.6,v+.6,g-.2,g+.06,'concrete',CONC,'d')       # walk
    # downspouts at the outer corners and at the jogs
    for u,v in ((-6.38,-33.0),(-6.38,-14.9),(-4.83,-13.9),(-4.83,13.9),(-6.23,14.9),(-6.23,32.9),
                (5.08,-33.0),(5.08,-14.9),(6.68,-13.9),(6.68,13.9),(5.23,14.9),(5.23,32.9)):
        g=gz(u,v)
        m.tube((u,v,g+.15),(u,v,EAVE-.16),.05,n=5,slot='metal',color=TRIM,caps=False)
        m.tube((u,v,g+.18),(u+(-.35 if u<0 else .35),v,g+.06),.05,n=5,slot='metal',color=TRIM)
    # meters on the south end, floodlights on the rear corners, outlets and hose taps
    for k in range(4):
        u=-.8+k*.45
        m.box(u,u+.32,-33.54,-33.4,1.0,1.45,'metal','#8e9294','b')
        m.tube((u+.16,-33.55,1.27),(u+.16,-33.62,1.27),.09,n=8,slot='glass',color='#8fa0a8')
        m.tube((u+.16,-33.46,-.1),(u+.16,-33.46,1.0),.025,n=5,slot='metal',color='#77797a',caps=False)
    for u,v in ((5.0,-32.8),(5.15,32.7)):
        m.box(u,u+.18,v-.18,v+.18,5.2,5.4,'metal','#2b2d2f','l')
    for u,v in ((5.0,-19.0),(6.6,4.5),(5.15,19.0)):
        m.box(u,u+.14,v,v+.25,.55,.75,'metal','#b4b6b4','l')

def decks(m,lod):
    """Rear wooden decks on posts with rails and a flight of steps."""
    for v,uw,hw in ((-23.7,5.0,1.95),(-7.4,6.6,1.95),(7.4,6.6,2.1),(23.55,5.15,1.9)):
        uo=uw+2.7;g=gz(1,v);z=FL
        m.box(uw,uo,v-hw,v+hw,z-.18,z,'wood',WOOD)
        for u in (uw+.15,uo-.12):
            for s in (-1,1):m.box(u-.06,u+.06,v+s*(hw-.12)-.06,v+s*(hw-.12)+.06,g-.3,z-.18,'wood','#857c6e','du')
        if not lod:
            for s in (-1,1):rail(m,(uw+.08,v+s*(hw-.06),z),(uo-.06,v+s*(hw-.06),z),lod,WOOD)
            rail(m,(uo-.06,v-hw+.06,z),(uo-.06,v-.65,z),lod,WOOD,posts=(False,True));rail(m,(uo-.06,v+.65,z),(uo-.06,v+hw-.06,z),lod,WOOD,posts=(True,False))
        n=5;rise=(z-g)/n
        for i in range(1,n):
            m.box(uo+(i-1)*.28,uo+i*.28,v-.6,v+.6,z-i*rise-.06,z-i*rise,'wood',WOOD)
        for s in (-1,1):
            m.tube((uo,v+s*.63,z-.2),(uo+n*.28,v+s*.63,g-.05),.06,n=4,slot='wood',color='#857c6e')
            if not lod:rail(m,(uo+.05,v+s*.636,z-rise*.3),(uo+(n-1)*.28,v+s*.636,g+rise*.8),lod,WOOD,.9)

def chimney(m,lod):
    m.box(6.55,7.15,-.97,.1,Z0,9.15,'brick','#b77e58','d')
    m.box(6.49,7.21,-1.03,.16,9.15,9.3,'concrete',CONC)
    if not lod:m.tube((6.85,-.45,9.3),(6.85,-.45,9.5),.14,n=8,slot='metal',color='#4a4c4e')

def build(b,lod,m,pieces):
    n=Mesh('t')
    walls(n,lod);roofs(n,lod);porches(n,lod);porticos(n,lod);fittings(n,lod);decks(n,lod);chimney(n,lod)
    m.add(n,yaw=-ANG)
