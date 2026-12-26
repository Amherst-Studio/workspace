"""Long university service building on Tillson Farm Road, University of Massachusetts Amherst, north of the main campus (toa-3665).

FOUND (one web address per fact)
 - a university map of the Tillson Farm Road area (it shows other buildings of the road, not this one): https://www.umass.edu/mail/documents/tilson-farm-map
 - MassGIS aerial photographs of 2019, 2021 and 2023 (tile services USGS_Orthos_2019, orthos2021, orthos2023 at tiles.arcgis.com):
   grey-green shingle roofs, hipped ends on the high middle part, a small cross gable and a flat-looking lean-to on the north side, round
   vents along the ridge, two dark hatches on the south slope, white gutters, service vans in the yard behind, cars along the road
   in front, a concrete apron east of the north-west wing and a walk along the yard wall.
 - The record calls it "Agricultural Experiment Stn"; the neighbouring records are Tillson Farm poultry buildings. No page naming this
   building or its present use was found, so no name is shown on it.
MEASURED (laser scan): every roof plane and height: the western part (ridge 5.35 m), the wing (5.06 m), the hipped middle (7.65 m),
 the eastern part with its shallow north slope (4.86 m), the lean-tos (2.2 to 4.2 m), the cross gable (6.15 m).
MEASURED (record): outline. MEASURED (ground file): the ground beside each wall (down to 1.1 m under the floor at the east end).
MADE UP (no picture shows any wall): off-white clapboard, green doors, concrete base, every window, door and overhead door, the two
 storeys of windows in the middle part, entrance board (blank), lamps, spouts, meters, air conditioners, picnic table, bin.
"""
import os,sys,re,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_offices_and_farms_college_station';IDS=['toa-3665'];A=28.6
CLB='#d3cfc0';TR='#e6e3d8';RF='#7b837a';GRN='#4d6055';FND='#99958b';APR='#aaa69b'

def ground(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-offices-and-farms-college.txt')
    s=open(p).read().split('## toa-3665\n')[1].split('## ')[0]
    return slope(ring,{int(k):[float(x) for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)})

def hood_(f,d,wide=.3,D=.75):
    """Small gabled hood on two braces over a glazed entrance door."""
    x=(d['x0']+d['x1'])/2;w=(d['x1']-d['x0'])/2+wide;z=d['z1']+.14
    if at(f.top,x)-z<.5:return
    h=min(.55,at(f.top,x)-z-.06)
    for s_ in (-1,1):
        P=[(x+s_*w,-D,z),(x,-D,z+h),(x,0,z+h),(x+s_*w,0,z)];f.poly(P if s_<0 else P[::-1],'roof_asphalt',RF)
        U=[(a,b_,c-.06) for a,b_,c in P];f.poly(U[::-1] if s_<0 else U,'wood',TR)
        F=[U[0],U[1],P[1],P[0]];f.poly(F if s_<0 else F[::-1],'wood',TR)
        S_e=[P[0],P[3],U[3],U[0]];f.poly(S_e if s_<0 else S_e[::-1],'wood',TR)
        xb=x+s_*(w-.09);f.tube((xb,-.03,z-.6),(xb,-D+.12,z-.04),.035,n=5,slot='wood',color=TR,caps=False)

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A);R=square(R);g=ground(R);H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    west=Body([(-29.35,-8.7),(-11.2,-8.7),(-11.2,-10.25),(-7.0,-10.25),(-7.0,.45),(-12.6,.45),(-12.6,2.2),(-14.9,2.2),(-14.9,.45),(-22.5,.45),(-22.5,1.55),(-25.65,1.55),(-25.65,.4),(-29.35,.4)],
              [S_(-4.1,5.35,.49),N_(-4.1,5.35,.49)],**H)
    wing=Body((-23.05,-14.35,-4.1,25.7),[W_(-18.75,5.06,.5),E_(-18.75,5.06,.5)],**H)
    cen=Body((-8.6,23.85,-10.3,.55),[S_(-4.5,7.65,.56),N_(-4.5,7.65,.6),W_(-8.25,4.65,.6),E_(23.5,4.65,.6)],**H)
    dorm=Body((2.45,11.0,-.8,4.1),[N_(.2,4.22,.385)],**H)
    jog=Body((.25,2.6,-.2,2.5),[N_(0,3.45,.4)],**H)
    cross=Body((10.75,13.6,-2.6,1.82),[W_(12.2,6.15,.65),E_(12.2,6.15,.65)],**H)
    gent=Body((13.3,18.15,-2.6,1.87),[N_(0,5.6,.33)],**H)
    lean=Body((17.8,22.2,0,2.92),[N_(0,3.2,.4)],**H)
    east=Body((22.05,33.08,-9.1,4.15),[S_(-4.24,4.86,.5),N_(-4.24,4.86,.26)],**H)
    eend=Body((32.93,35.75,-9.08,.65),[S_(-4.24,4.845,.5),N_(-4.24,4.845,.5)],**H)
    Z=tile(R,[('wing',(-23,-14.6,1.93,26),0,dict(bodies=[wing,west])),
        ('cen',(-8.25,23.5,-11,.2),0,dict(bodies=[cen,west])),
        ('jog',(.45,2.6,.2,2.3),0,dict(bodies=[jog,cen])),
        ('dorm',(2.6,10.87,.2,4),0,dict(bodies=[dorm,cen])),
        ('gab',(10.87,17.93,.2,1.6),0,dict(bodies=[cross,gent,cen])),
        ('lean',(17.93,22.22,.2,2.7),0,dict(bodies=[lean,cen])),
        ('east',(22.22,32.93,-11,4),0,dict(bodies=[east,cen])),
        ('eend',(32.93,36,-11,.4),0,dict(bodies=[eend]))],('west',0,dict(bodies=[west,wing])))
    w=dict(frame=TR,case=TR,depth=.12,sill=False,head=None,bars=(1,1));dr=dict(door=True,frame=TR,leaf=GRN,depth=.16,case=TR)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];X=along(s,p0);o=[];out=nb is None
        at_=lambda t:(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L)
        gx=lambda x:g(*at_(x))
        lo=min(p0[0],p1[0]) if s in 'NS' else min(p0[1],p1[1]);hi=max(p0[0],p1[0]) if s in 'NS' else max(p0[1],p1[1])
        inside=lambda t,half:lo+half+.2<t<hi-half-.2
        foot=lambda t,ww:round(max(gx(X(t)-ww/2),gx(X(t)+ww/2))+.07,2)
        def win(T,z0,h,ww=1.0):return [W(X(t),ww,z0,z0+h,**w) for t in T if inside(t,ww/2)]
        def door(t,ww=1.0,h=2.1,**k):
            if not inside(t,ww/2):return []
            z0=foot(t,ww);return [W(X(t),ww,z0,z0+h,**{**dr,**k})]
        def over(t,ww,h):
            if not inside(t,ww/2):return []
            z0=foot(t,ww);return [roll(X(t),ww,z0,z0+h,leaf='#c6c6bd',light=1,case=TR)|dict(nostep=True)]
        def around(wins,doors):
            return doors+[q_ for q_ in wins if not any(q_['x0']<d['x1']+.3 and q_['x1']>d['x0']-.3 for d in doors)]
        if not out:o=[]
        elif s=='S':
            if lo<-28:o=around(win([-27.2,-24.6,-22.0,-19.4,-16.8,-14.2],.9,1.3),door(-19.4))
            if lo<-10.5 and hi>-12:o+=door(-9.7,1.1,solid=False,bars=(1,0))
            if hi>20 and lo<0:
                T=[-6.4+2.75*i for i in range(11)];o+=around(win(T,.85,1.35),door(8.1,1.7,solid=False,bars=(1,0)))+win(T,2.95,1.1,.95)
            if hi>30:o=around(win([25.2,27.0,31.3,34.2],.7,1.25,.95),door(29.2))
        elif s=='W':
            if n=='wing':o=around(win([7.4,10.6,13.8,17.0,20.2,23.4],.95,1.35),door(4.0,1.1,solid=False,bars=(1,0)))
            elif lo<-7:o=win([-6.4,-2.2],.9,1.3)+win([-4.3],2.9,.8,.8)
        elif s=='E':
            if n=='wing':o=over(7.2,3.0,2.45)+over(15.3,3.2,2.55)+door(11.0)+win([19.0,22.6],.95,1.3)+win([3.6],.95,1.2)
            elif hi<1 and lo<-7:o=win([-6.6,-2.0],.55,1.2)+door(-4.3)
            elif n in('east','dorm') and L>1.6:o=win([(lo+hi)/2],.7,1.1,.9)
        elif s=='N':
            if n=='wing':o=over(-19.9,3.0,2.5)+door(-16.0)
            elif n=='dorm':o=door(9.6)+win([4.0,6.2],.8,1.2)+win([7.9],.8,1.2,.8)
            elif n=='east' and L>6:o=over(25.0,3.0,2.6)+door(28.0)+win([30.4,31.9],.55,1.15,.9)
            elif n=='eend':o=win([34.2],.5,1.1,.9)
            elif n=='gab':o=around(win([12.0,15.0,16.9],.85,1.3),door(13.4))
            elif n=='lean':o=door(19.0)+win([20.6],.6,1.0,.8)
            elif n=='jog':o=[]
            else:o=around(win([-27.2,-24.6,-10.4,-7.6,-4.8,-2.0],.9,1.3),door(-12.0)+door(-.6))
        def dress(f,L,o):
            if lod:return
            for d in o:
                x=(d['x0']+d['x1'])/2
                if d.get('roll'):
                    bx(f,d['x0']-.22,d['x0']-.1,0,.12,f.g(x)-.3,f.g(x)+.9,'#c2a640','metal','b');bx(f,d['x1']+.1,d['x1']+.22,0,.12,f.g(x)-.3,f.g(x)+.9,'#c2a640','metal','b')
                    lamp(f,x,min(d['z1']+.28,at(f.top,x)-.25))
                elif d.get('door') and out:lamp(f,d['x1']+.32 if d['x1']+.5<L else d['x0']-.32,d['z0']+1.75)
            if not out:return
            a,e=f.ends
            trimmed(f,L,o,TR,z0=round(max(gx(0),gx(L))+.24,2))
            for d in o:
                if d.get('door') and not d.get('roll') and d.get('solid') is False:hood_(f,d,.75,1.1) if d['x1']-d['x0']>1.4 else hood_(f,d)
            for q0,q1 in ((a,e),):
                x=q0+.14
                if x<q1-.2 and not any(d['x0']-.1<x<d['x1']+.1 for d in o):spout(f,x,color=TR)
            if L>12:spout(f,e-.14,color=TR)
            if s=='S' and L>25:
                for t in (.34,.67):
                    x=a+(e-a)*t
                    if not any(d['x0']-.2<x<d['x1']+.2 for d in o):spout(f,x,color=TR)
            on=lambda t,h=.8:h<X(t)<L-h                                        # only on the piece of wall that holds it
            if s=='S':
                if lo<-10.5 and hi>-12 and on(-7.9):x=X(-7.9);bx(f,x-.7,x+.7,0,.06,1.35,1.95,GRN,'metal_panel','b')   # blank board
                if hi>20 and on(-3.6):meter(f,X(-3.6),n=1)
                if hi>20 and on(15.9):condenser(f,X(15.9))
            if s=='N' and n=='west':
                if on(-6.2):condenser(f,X(-6.2))
                if on(-13.5,.5):meter(f,X(-13.5),n=2)
            if s=='E' and n=='wing':
                if on(1.6):gas(f,X(1.6))
                if on(20.8):condenser(f,X(20.8))
            if n=='wing' and s=='N':louvre(f,X(-18.75),.9,3.65,4.35)
            if n=='west' and s=='W' and L>7:louvre(f,X(-4.1),.8,4.0,4.6)
            if n=='eend' and s=='E':louvre(f,X(-4.24),.7,3.4,4.0)
        return dict(color=CLB,slot='clapboard',ops=o,base=(round(max(gx(0),gx(L))+.24,2),'concrete',FND) if out else None,extra=dress)
    B=stand(m,Z,lod,-1.7,look,cope=TR,g=g)
    VENTS=((-4.0,-3.9),(.85,-3.8),(6.2,-3.8),(9.9,-3.8),(15.2,-3.8),(25.9,-3.6),(27.3,-2.8))
    for u,v in VENTS:
        z=height(B,u,v)
        if lod:continue
        m.tube((u,v,z-.15),(u,v,z+.3),.13,n=8,slot='metal',color='#b9bcb8');m.tube((u,v,z+.3),(u,v,z+.45),.24,.1,8,'metal','#d0d3ce')
    if lod:return
    for u in (14.1,18.2):
        zf=lambda x,y:7.65+.56*(y+4.5);a,b_,c,d=u-.25,u+.25,-7.1,-6.4
        m.poly([(a,c,zf(a,c)+.09),(b_,c,zf(b_,c)+.09),(b_,d,zf(b_,d)+.09),(a,d,zf(a,d)+.09)],'metal','#3f4442')
        for p,r in (((a,c),(b_,c)),((b_,c),(b_,d)),((b_,d),(a,d)),((a,d),(a,c))):m.poly([(*p,zf(*p)-.02),(*r,zf(*r)-.02),(*r,zf(*r)+.09),(*p,zf(*p)+.09)],'metal','#565c59')
    for u in (-13.3,-.3):                                                       # small vent pipes on the north slope
        z=height(B,u,-2.2);m.tube((u,-2.2,z-.1),(u,-2.2,z+.4),.06,n=6,slot='metal',color='#6f7274')
    # concrete walk along the yard wall and apron at the far overhead door of the wing
    def pad(u0,u1,v0,v1,n=6):
        X=[u0+(u1-u0)*i/n for i in range(n+1)]
        for a,b_ in zip(X,X[1:]):m.poly([(x,y,g(x,y)+.035) for x,y in ((a,v0),(b_,v0),(b_,v1),(a,v1))],'concrete',APR)
        E=[(x,v0) for x in X]+[(x,v1) for x in X[::-1]]
        for p,r in zip(E,E[1:]+E[:1]):m.poly([(*p,g(*p)-.3),(*r,g(*r)-.3),(*r,g(*r)+.035),(*p,g(*p)+.035)],'concrete',FND)
    pad(6.6,9.6,-11.9,-10.92,2)
    pad(-12.5,.2,.3,2.4);pad(-14.58,-11.2,13.6,17.0,2)
    # gutters along the long eaves
    for u0,u1,v,z in ((-29.35,-11.2,-8.7,3.09),(-8.6,23.85,-10.3,4.40),(23.85,35.75,-9.1,2.43)):m.box(u0,u1,v-.11,v-.004,z-.13,z-.01,'metal',TR,'')
    for u,s_,v0,v1,z in ((-23.05,-1,1.6,25.7,2.91),(-14.35,1,2.3,25.7,2.86)):m.box(*sorted((u+s_*.004,u+s_*.11)),v0,v1,z-.13,z-.01,'metal',TR,'')
    # bike rack by the road side, east of the main door
    z=g(12.0,-10.9)
    for i in range(5):
        u=11.2+i*.45
        for v in (-11.25,-10.65):m.tube((u,v,z-.2),(u,v,z+.8),.025,n=5,slot='metal',color=METAL,caps=False)
        m.tube((u,-11.25,z+.8),(u,-10.65,z+.8),.025,n=5,slot='metal',color=METAL,caps=False)
    # level landing with rails at the entrance on the west side of the wing (accessible parking is in front of it)
    u0,u1,v0,v1=-24.5,-22.75,2.7,5.3;zt=g(-23.0,4.0)+.09
    m.box(u0,u1,v0,v1,zt-.6,zt,'concrete',APR,'d')
    for v in (v0+.06,v1-.06):
        for u in (u0+.1,u1-.15):m.tube((u,v,zt),(u,v,zt+.95),.025,n=5,slot='metal',color=IRON,caps=False)
        m.tube((u0+.1,v,zt+.95),(u1-.15,v,zt+.95),.03,n=5,slot='metal',color=IRON,caps=False)
    # picnic table on the walk and a blue bin in the corner of the yard
    u,v=-8.8,1.45;z=g(u,v)+.03
    m.box(u-.9,u+.9,v-.38,v+.38,z+.7,z+.76,'wood','#8a7a62','')
    for d in (-.66,.66):m.box(u-.9,u+.9,v+d-.13,v+d+.13,z+.4,z+.45,'wood','#8a7a62','')
    for e in (-.65,.65):m.box(u+e-.05,u+e+.05,v-.75,v+.75,z+.34,z+.395,'wood','#5f564a','');m.box(u+e-.05,u+e+.05,v-.05,v+.05,z,z+.7,'wood','#5f564a','du')
    u,v=-13.6,3.6;z=g(u,v);m.box(u-.7,u+.7,v-.55,v+.55,z-.05,z+1.15,'metal','#3f6287','d');m.box(u-.75,u+.75,v-.6,v+.6,z+1.155,z+1.25,'metal','#34506f','')
draw.angle=A
build=turned(draw)
