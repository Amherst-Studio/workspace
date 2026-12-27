"""Brookfield Farm, the main barn with the farm shop on Hulst Road, Amherst (toa-143): a community supported farm's barn of 2003.

READ (text only): the farm's own pages (brookfieldfarm.org: history, aboutthefarm, renewableenergy): a barn raising campaign began in June 2003;
 the Farm Shop is in the main barn on Hulst Road, the root cellar just below it; solar panels on the barn roof from 2005, more in 2011.
SEEN (pictures on the same pages, looked at only; the 2004 view from the field is printed mirrored there): the north side with its long porch,
 the band of tall windows in the raised middle part, the two-storey west part with its windows and roof lights, the closed boarded east end; the
 south side with the outside stair to the upper door, the slatted band over the sliding doors, the round farm sign, the panels, green metal roofs,
 upright weathered boards; the frame while being built. Public aerials, MassGIS 2021 and 2025: panel fields and roof lights.
MEASURED (public laser scan 2024; the 2015 one shows the same masses): west part ridge 6.36 m and the two-storey part 6.9 m, slopes .245; the
 middle's south roof rising at .245 to 5.9 m, the clerestory wall behind it; one low gable (ridge 4.25) whose north slope runs on over the porch
 to 2.2 m; its walls and ends. Ground from scan/ground-public-and-shops.txt.
INFERRED: two floors in the west part; positions along the walls, read from the pictures.
INVENTED: the west and east end walls, the ground floor behind the porch, door and window sizes, colours' exact tones, lamps, meter, downpipes.
NOT MODELLED: the white box beside the south-west corner in 2024/2025 (not there in 2021: a trailer or store that stands free), greenhouses, plants.
SEAT: 0.
"""
import os,sys,re,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_public_and_shops_farm_institute';IDS=['toa-143'];A=6.2;SEAT={'toa-143':0.}
BD='#7e6343';BDN='#89704e';BDE='#857660';TR='#a48862';RF='#47705f';RIB='#3b6052';FR='#d9d5c6';FRW='#9b7c56';DR='#6d4c31';CON='#8f8c84';IRN='#a7abaa';STW='#7d6a50'
GL=('#2b383e','#3b4a50','#27333a','#465256','#5f6663')
K=.245;VR=-1.65                                                                  # slope of the upper roofs, the upper ridge
def low_z(v):return 4.25-K*abs(v+1.6)
def mid_z(v):return 5.87+K*(v+1.4)
def tall_z(v):return 6.9-K*abs(v-VR)
def west_z(v):return 6.36-K*abs(v-VR)

def gnd(ring,seat):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt');s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):(lambda h:h if len(h)>1 else h*2)([float(x)+up for x in r.split()]) for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

def boards(f,o,color,z0,seed,step=.3):
    """Upright boards of uneven tone: a strip for every board, stopping at openings and at the roof."""
    r=random.Random(seed);L=f.top[-1][1][0];x=.02
    while x<L-.08:
        w=min(step*(.75+r.random()*.5),L-.02-x);a,b=x,x+w-.022;x+=w
        k=(.84,.91,.96,1.07,1.13,1.0,.88)[r.randrange(7)]
        lo=max(z0,at(f.low,a),at(f.low,b,False))+.01;hi=min(at(f.top,a),at(f.top,(a+b)/2),at(f.top,b,False))-.05
        z=lo
        for p,q_ in sorted((w_['z0']-.14,w_['z1']+.18) for w_ in o if w_['x0']-.14<b and w_['x1']+.14>a)+[(hi,hi)]:
            if min(p,hi)-z>.12:q(f,a,b,z,min(p,hi),.006,shade(color,k),'paint')
            z=max(z,q_)

def panel(m,u0,u1,v0,v1,zf,lod=0):
    """One solar panel lying 3 cm over the roof plane zf(v): a light frame, a dark face."""
    P=lambda a,b,c,d,e:[(a,c,zf(c)+e),(b,c,zf(c)+e),(b,d,zf(d)+e),(a,d,zf(d)+e)]
    m.poly(P(u0,u1,v0,v1,.032),'metal','#b9bfc2')
    m.poly(P(u0+.05,u1-.05,v0+.05,v1-.05,.043),'glass','#3d4a5c')

def field(m,u0,u1,v0,v1,nu,nv,zf,lod):
    if lod:panel(m,u0,u1,v0,v1,zf);return
    du,dv=(u1-u0)/nu,(v1-v0)/nv
    for i in range(nu):
        for j in range(nv):panel(m,u0+i*du+.012,u0+(i+1)*du-.012,v0+j*dv+.025,v0+(j+1)*dv-.025,zf)

def seams(m,u0,u1,v0,v1,zf,step=.75):
    """Raised seams of the metal roof, running down the slope."""
    n=max(1,round((u1-u0)/step))
    for i in range(1,n):
        u=u0+(u1-u0)*i/n
        m.poly([(u-.022,v0,zf(v0)+.018),(u+.022,v0,zf(v0)+.018),(u+.022,v1,zf(v1)+.018),(u-.022,v1,zf(v1)+.018)],'metal',RIB)

def gooseneck(f,x,z):
    """Small barn lamp on a bent arm."""
    bx(f,x-.04,x+.04,0,.03,z-.06,z+.08,'#33342f','metal','b');f.tube((x,-.03,z+.03),(x,-.22,z+.1),.016,n=5,slot='metal',color='#33342f',caps=False)
    f.tube((x,-.22,z+.01),(x,-.22,z+.12),.11,.035,n=8,slot='metal',color='#33342f');q(f,x-.04,x+.04,z-.035,z+.008,.225,'#e8dcae','lit_glass')

def outside_stair(m,g,lod):
    """Wooden stair on the south wall: up from the ground westwards .. a landing .. up again to the door of the upper floor."""
    Z=2.72;zm=1.4;zg=g(-11.4,-8.3)
    def treads(x0,x1,z0,z1,v0,v1):
        n=max(2,round((z1-z0)/.18));h=(z1-z0)/n;w=(x1-x0)/n
        for i in range(n):
            a=x0+i*w;z=z0+(i+1)*h
            m.box(min(a,a+w),max(a,a+w),v0,v1,z-.06,z-.012,'wood',shade(STW,.94 if i%2 else 1.04),'')
        for v in (v0+.03,v1-.03):                                        # stringers
            P=[(x0,v,z0-.22),(x1,v,z1-.22),(x1,v,z1+.02),(x0,v,z0+.02)];m.poly(P,'wood',shade(STW,.8));m.poly(P[::-1],'wood',shade(STW,.8))
    def hand(x0,x1,z0,z1,v):
        m.tube((x0,v,z0+.92),(x1,v,z1+.92),.035,n=5,slot='wood',color=STW,caps=False)
        for i in range(0,9):
            t=i/8;x=x0+(x1-x0)*t;z=z0+(z1-z0)*t;r=.045 if i in(0,8) else .02
            m.box(x-r,x+r,v-r,v+r,z-.1,z+.92,'wood',STW,'du')
    m.box(-12.6,-10.9,-7.75,-6.63,Z-.14,Z,'wood',STW,'')                  # upper landing
    m.box(-9.2,-7.95,-8.85,-6.63,zm-.12,zm,'wood',STW,'')                 # lower landing
    for u,v,z in ((-12.5,-7.68,Z),(-11.0,-7.68,Z),(-9.1,-8.78,zm),(-8.05,-8.78,zm),(-8.05,-6.75,zm)):
        m.box(u-.06,u+.06,v-.06,v+.06,g(u,v)-.3,z-.1,'wood',shade(STW,.85),'d')
    treads(-9.2,-10.9,zm,Z,-7.7,-6.66)
    treads(-11.6,-9.2,zg,zm,-8.82,-7.78)
    if lod:return
    rail(m,(-12.6,-7.72),(-10.9,-7.72),Z,.92,STW,.2,2.0,slot='wood')
    rail(m,(-12.57,-6.7),(-12.57,-7.72),Z,.92,STW,.2,2.0,ends=(1,0),slot='wood')
    rail(m,(-9.2,-8.82),(-7.98,-8.82),zm,.92,STW,.2,2.0,ends=(0,0),slot='wood')
    rail(m,(-7.98,-8.82),(-7.98,-6.7),zm,.92,STW,.2,2.2,ends=(1,1),slot='wood')
    hand(-9.2,-10.9,zm,Z,-7.72);hand(-11.6,-9.2,zg,zm,-8.82);hand(-11.6,-9.2,zg,zm,-7.8)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=gnd(R,0.)
    H=dict(slot='metal_panel',color=RF,trim=TR,thick=.2)
    west=Body((-16.87,-13.2,-7.0,4.05),[(0,K,6.36-K*VR),(0,-K,6.36+K*VR)],**H)
    tall=Body((-13.3,-4.45,-7.05,4.25),[(0,K,6.9-K*VR),(0,-K,6.9+K*VR)],**H)
    mid=Body((-4.7,7.95,-7.0,-1.13),[(0,K,5.87+K*1.4)],**H)
    low=Body([(-16.87,3.8),(-4.7,3.8),(-4.7,-1.35),(7.7,-1.35),(7.7,-7.0),(13.45,-7.0),(13.45,-5.25),(18.48,-5.25),(18.48,4.12),(12.7,4.12),(12.7,6.86),(-16.87,6.86)],
             [(0,K,4.25+K*1.6),(0,-K,4.25-K*1.6)],**H)
    VW=3.85
    Z=[('west',(-16.63,-13.2,-6.62,VW),0,dict(bodies=[west])),('tall',(-13.2,-4.7,-6.62,VW),0,dict(bodies=[tall])),
       ('mid',(-4.7,7.7,-6.62,-1.35),0,dict(bodies=[mid])),('back',(-4.7,7.7,-1.35,VW),0,dict(bodies=[low])),
       ('east',(7.7,13.27,-6.62,VW),0,dict(bodies=[low])),('end',(13.27,18.2,-4.91,3.8),0,dict(bodies=[low])),
       ('porch',(-16.63,12.45,VW,6.82),0,dict(open=True,bodies=[low]))]
    ring=[(-16.63,-6.62),(13.27,-6.62),(13.27,-4.91),(18.2,-4.91),(18.2,3.8),(12.45,3.8),(12.45,6.82),(-16.63,6.82)]
    ZZ=tile(ring,Z,('rest',0,dict(open=True,bodies=[low])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];gr=nb is None or nb['o'].get('open')
        def win(t,w,z0,z1,v=1,h=2,fr=FR,**kw):
            x=X(t)
            if x-w/2>.1 and x+w/2<L-.1:o.append(shop(x,w,z0,z1,v,h,fr,glass=GL[int(abs(t*7+z0*3))%5],depth=.12,**kw))
        def dr(t,z0,w=1.0,hh=2.1,leaf=DR,**kw):
            x=X(t)
            if x-w/2>.08 and x+w/2<L-.08:o.append(door(x,z0,w,hh,leaf,FRW,**kw))
        slides=[]
        def big(a,b_,h,leaf=DR):
            x0,x1=sorted((X(a),X(b_)));z0=max(g(a,p0[1]) if s in 'NS' else g(p0[0],a),g(b_,p0[1]) if s in 'NS' else g(p0[0],b_))+.04
            if x0>.05 and x1<L-.05:slides.append(dict(x0=x0,x1=x1,z0=z0,z1=z0+h,leaf=leaf))
        col=BD if s=='S' else BDN if s=='N' else BD
        if n in('tall','west') and s=='S':
            dr(-11.75,2.74,.95,2.02,'#59412e',nostep=True)
            win(-9.4,.95,3.45,4.5,1,2);win(-6.35,1.0,3.4,4.48,2,2)
            win(-14.9,1.0,3.25,4.25,1,1);win(-15.35,.8,.85,1.85,4,0,FRW);win(-14.35,.8,.85,1.85,4,0,FRW)
            win(-6.3,.85,1.12,1.92,1,1)
        elif n=='mid' and s=='S':
            for i in range(9):win(-3.35+i*1.2,1.12,3.0,4.12,3,5,'#6f563c',sill=False,nc=True)
            big(-4.45,-2.35,2.5)
            dr(-1.65,max(g(-1.65,-6.62),0)+.03,.95,2.12,'#1d1a17',nostep=True)
            big(2.1,4.62,2.5,'#70503a');big(4.98,7.45,2.5,'#6a4a33')
        elif n=='east' and s=='S':
            win(8.9,.9,1.0,2.0,1,1,FRW);dr(11.6,g(11.6,-6.62)+.04,1.0,2.1,nostep=True)
        elif n=='end' and s=='S':win(15.9,.9,.9,1.9,1,1,FRW)
        elif n in('tall','west') and s=='N' and nb is not None:                    # the upper floor over the porch roof
            win(-6.3,1.0,4.0,5.1,2,2);win(-8.9,1.2,3.5,5.12,1,1);win(-11.35,.9,4.05,5.05,2,2);win(-14.9,.95,3.55,4.55,2,2)
        elif n=='mid' and s=='N':
            for i in range(11):win(-3.85+i*1.04,.94,4.52,5.45,1,5,'#8d7354',sill=False,nc=True)
        elif n in('back','tall','west','east') and s=='N':                        # the farm shop behind the porch
            dr(-15.2,.05,.95,2.1,nostep=True);win(-12.6,1.1,.9,1.95,2,1,FRW);dr(-10.2,.05,1.0,2.1,glass=True,nostep=True)
            win(-7.7,1.1,.9,1.95,2,1,FRW)
            if n=='back':big(-3.6,-1.2,2.3,'#76553a');dr(0.1,.05,1.0,2.1,glass=True,nostep=True);win(2.0,1.3,.85,1.95,2,1,FRW);big(3.9,6.5,2.3,'#6f4f36')
            win(9.0,1.2,.9,1.95,2,1,FRW);dr(11.0,.08,1.0,2.1,nostep=True)
        elif s=='W' and gr and n=='west':
            dr(-3.6,g(-16.63,-3.6)+.05,1.0,2.1,nostep=True);win(-.2,1.0,.95,1.95,1,1,FRW)
            win(-3.4,.95,3.2,4.25,2,2);win(.4,.95,3.2,4.25,2,2)
        elif s=='E' and n=='end':
            big(-2.2,.2,2.35);win(2.1,.8,1.0,1.8,1,1,FRW)
        def dress(f,L,o):
            if L<.3 or lod:return
            for w in o:
                if w.get('nc'):
                    bx(f,w['x1']+.0,w['x1']+.05,0,.03,w['z0'],w['z1'],FRW,'wood','b');bx(f,w['x0']-.02,w['x1']+.03,0,.06,w['z0']-.07,w['z0']-.002,FRW,'wood','b');bx(f,w['x0']-.02,w['x1']+.03,0,.045,w['z1']+.002,w['z1']+.09,FRW,'wood','b')
                elif not w.get('roll') and not w.get('door'):casing(f,w,FRW,.08,.035)
                if w.get('door'):
                    for a in (w['x0']-.09,w['x1']):bx(f,a,a+.09,0,.035,w['z0'],w['z1'],FRW,'wood','b')
                    bx(f,w['x0']-.1,w['x1']+.1,0,.045,w['z1'],w['z1']+.1,FRW,'wood','b')
            o_=o+[dict(x0=w['x0']-.02,x1=w['x1']+.02,z0=w['z0']-.3,z1=w['z1']+.08) for w in slides]
            for i,w in enumerate(slides):                                 # plank doors hung outside the wall
                x0,x1,z0,z1=w['x0'],w['x1'],w['z0'],w['z1'];r=random.Random(i+int(x0*7));nb_=max(4,round((x1-x0)/.24));d=(x1-x0)/nb_
                for j in range(nb_):bx(f,x0+j*d+.008,x0+(j+1)*d-.008,.02,.06,z0,z1,shade(w['leaf'],(.86,.94,1.0,1.08,1.14)[r.randrange(5)]),'paint','b')
                q(f,x0,x1,z0,z1,.012,shade(w['leaf'],.55),'paint')
                bx(f,x0-.045,x1+.045,0,.1,z1+.1,z1+.18,IRN,'metal','b')
                for x in (x0+.3,x1-.3):bx(f,x-.04,x+.04,.062,.11,z1-.2,z1+.099,'#3d3b38','metal','b')
                bx(f,x1-.22,x1-.18,.062,.1,z0+1.0,z0+1.28,'#3d3b38','metal','b')
            boards(f,o_,BDE if (s=='N' and n=='end') or (s=='E') else col,-1.0 if gr else 0.,int(abs(p0[0]*31+p0[1]*17))+3)
            if gr:
                for x0,x1 in free(f,o_,.02,L-.02,-.6,.5,.12):
                    k=max(1,round((x1-x0)/2.5));T=[x0+(x1-x0)*i/k for i in range(k+1)]
                    for a,e in zip(T,T[1:]):f.poly([(a,-.014,f.g(a)-.3),(e,-.014,f.g(e)-.3),(e,-.014,f.g(e)+.18),(a,-.014,f.g(a)+.22)],'concrete',CON)
            top=min(at(f.top,.06),at(f.top,L-.06,False))
            corner_boards(f,.05 if gr else at(f.low,L/2),top-.05,TR,.14,.03)
            if s=='S' and n in('tall','west'):
                band(f,[w for w in o if w.get('door')],2.6,2.74,TR,.05,'wood',x0=.02,x1=L-.02)
                if n=='tall':
                    f.tube((X(-7.65),-.09,.2),(X(-7.65),-.09,top-.25),.04,n=6,slot='metal',color=IRN,caps=False)
                    meter(f,X(-5.2))
                    gooseneck(f,X(-10.75),4.35)
                    x=X(-6.3);bx(f,x-.33,x+.33,0,.36,1.12,1.55,'#b9bcb6','metal_panel','b')       # air conditioner in the window
                    for i in range(1,4):q(f,x-.29,x+.29,1.12+i*.1,1.14+i*.1,.366,'#6d716e','metal')
                    streaks(f,x-.3,x+.3,1.1,col,'paint',5,3)
            if s=='S' and n=='mid':
                x=X(.7);zc=2.12;P=[(x+.6*math.cos(math.tau*i/16),zc+.6*math.sin(math.tau*i/16)) for i in range(16)]
                f.poly([(a,-.04,c) for a,c in P],'wood','#2f5a46')
                f.poly([(x+(a-x)*.86,-.052,zc+(c-zc)*.86) for a,c in P],'paint','#d8d3bd')
                letters(f,'BROOKFIELD',x,-.056,zc+.07,.105,depth=.012,color='#2f4a38')
                letters(f,'FARM',x,-.056,zc-.2,.105,depth=.012,color='#2f4a38')
                # the open plank door, swung out
                a=X(-2.12);bx(f,a-.07,a,.04,.92,.05,2.12,'#7a5a3c','wood','')
                for za in (.45,1.6):bx(f,a-.09,a-.07,.1,.86,za,za+.11,FRW,'wood','')
                for x_ in (.3,L-.3):spout(f,x_,top-.2,'#d8d7d0') if x_>1 else None
                f.tube((L-.12,-.09,.2),(L-.12,-.09,top-.15),.04,n=6,slot='metal',color='#d8d7d0',caps=False)
                gooseneck(f,X(-.85),2.35)
            if s=='N' and n=='back':gooseneck(f,X(1.0),2.2)
            if s=='N' and n in('tall',) and nb is not None:
                xx=X(-5.55);P=[(xx+.17*math.cos(math.tau*i/10),3.55+.17*math.sin(math.tau*i/10)) for i in range(10)]     # owl hole
                f.poly([(a,-.03,c) for a,c in P],'paint','#241f1a')
                f.tube((X(-10.15),-.08,low_z(VW)+.1),(X(-10.15),-.08,top-.2),.035,n=6,slot='metal',color=IRN,caps=False)
        return dict(color=col,slot='paint',ops=o,base=None,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)
    outside_stair(m,g,lod)
    # ---- the porch on the north side
    floor(m,(-16.55,12.4,3.87,6.78),.09,-.5,'#8f8a7e','concrete','#7f7b71')
    U=[-16.5,-13.3,-10.9,-7.8,-4.6,-1.9,1.1,3.0,6.9,9.9,12.3]
    top=low_z(6.62)-.2
    for u in U:
        m.box(u-.09,u+.09,6.52,6.7,g(u,6.6)-.3,top,'wood',shade(TR,.9),'d')
        if not lod:
            for a in (-1,1):m.tube((u,6.61,top-.6),(u+a*.45,6.61,top-.14),.045,n=4,slot='wood',color=shade(TR,.85),caps=False) if -16.4<u+a*.3<12.3 else None
    m.box(-16.6,12.4,6.51,6.71,top-.18,top+.002,'wood',TR,'')
    # ---- the white eave gutter over the slatted band
    ez=mid_z(-7.0)
    m.box(-4.4,7.9,-7.1,-7.004,ez-.17,ez-.05,'metal','#d8d7d0','')
    # ---- the low awning at the south-west corner
    m.poly([(-16.6,-7.75,2.12),(-13.7,-7.75,2.12),(-13.7,-6.63,2.42),(-16.6,-6.63,2.42)],'metal_panel',shade(RF,.9))
    m.poly([(-16.6,-6.63,2.36),(-13.7,-6.63,2.36),(-13.7,-7.75,2.06),(-16.6,-7.75,2.06)],'wood',TR)
    m.poly([(-16.6,-7.75,2.06),(-13.7,-7.75,2.06),(-13.7,-7.75,2.12),(-16.6,-7.75,2.12)],'wood',TR)
    for u in (-16.5,-13.8):m.box(u-.07,u+.07,-7.7,-7.56,g(u,-7.6)-.3,2.08,'wood',TR,'d')
    # ---- solar panels
    ts=lambda v:6.9+K*(v-VR)
    field(m,-12.9,-5.0,-5.95,-1.85,5,3,ts,lod)
    ms=mid_z
    field(m,-3.0,7.25,-6.15,-3.15,11,2,ms,lod)
    field(m,-3.0,1.15,-3.13,-1.6,4,1,ms,lod)
    ls=lambda v:4.25+K*(v+1.6)
    field(m,9.2,10.3,-4.55,-2.75,1,1,ls,lod)
    if lod:return
    # ---- roof lights on the north slopes
    tn=lambda u,v:6.9-K*(v-VR);ln=lambda u,v:4.25-K*(v+1.6)
    for u in (-11.2,-9.35,-7.5):skylight(m,u,1.05,.75,2.1,tn,'#565c5b')
    for i in range(6):skylight(m,-3.2+i*1.83,1.55,.7,2.0,ln,'#565c5b')
    for u in (10.6,14.1,15.9):skylight(m,u,1.3,.7,1.8,ln,'#565c5b')
    # ---- seams of the metal roofs
    seams(m,-16.85,-13.3,-6.98,VR-.03,lambda v:6.36+K*(v-VR));seams(m,-16.85,-13.3,VR+.03,4.03,lambda v:6.36-K*(v-VR))
    seams(m,-13.28,-4.47,-7.03,VR-.03,ts);seams(m,-13.28,-4.47,VR+.03,4.22,lambda v:tn(0,v))
    seams(m,-4.45,7.93,-6.98,-1.15,ms)
    ne=lambda v:ln(0,v)
    seams(m,-4.45,7.7,-1.1,6.84,ne);seams(m,7.72,12.7,-1.55,6.84,ne);seams(m,-16.85,-4.45,4.27,6.84,ne)
    seams(m,7.97,13.43,-6.98,-1.63,ls);seams(m,13.47,18.46,-5.23,-1.63,ls);seams(m,12.72,18.46,-1.55,4.1,ne)
    # ---- ridges
    for u0,u1,v,z,c in ((-16.885,-13.31,VR,6.36,RF),(-13.31,-4.435,VR,6.9,RF),(7.96,18.495,-1.6,4.25,RF)):ridgecap(m,u0,u1,v,z+.012,K,shade(c,.88),.2,'metal')
    # ---- small things on the roof and at the ground
    for u,v,zz in ((-6.0,.3,tn(0,.3)),(12.0,.6,ln(0,.6))):m.tube((u,v,zz-.1),(u,v,zz+.45),.07,n=7,slot='metal',color='#55595a')
    for u in (-4.0,4.4):m.box(u-1.0,u+1.0,6.0,6.35,g(u,6.2)-.1,g(u,6.2)+.46,'wood','#7d6a50','d')            # benches under the porch

draw.angle=A
build=turned(draw)
