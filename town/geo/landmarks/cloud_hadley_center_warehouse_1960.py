"""Metal warehouse of 1960 on Railroad Street, Hadley (ma-109829_899758): two halls under white metal roofs that meet at an angle.
LOOKS UNPROVEN: no picture of any wall was found. Roofs from above and from the scan, every wall detail invented.

FOUND: the record says a pre-engineered warehouse of 1960, one storey. Nothing found names a user or shows the walls.
SEEN (state aerials of 2021 and 2025, from above only): white metal roofs, panel joints on the big hall, a small step face on the
 roof of the road hall, a paved yard with two trailers to the east, a fence to the south.
MEASURED (public laser scan of 2024, the same as 2015 on the roofs): big hall ridge 8.36 m along v, slopes .247, eaves 4.4 to 5.1 m;
 its south-west wing, a gable along u, ridge 7.12 m, slopes .57 and .55 (the aerials' shaded corner: a roofed wing, not an open ruin);
 road hall turned 13.1 degrees to it, ridge 7.12 m, slopes .33, its western part carrying the north slope on up to 7.9 m and then
 stepping down; a low link roof 4.5 to 6 m between the two.
INVENTED: all walls, their sheets, block base and colours; every door, window, louvre, lamp, pipe, meter, gutter, bollard and apron.
SEAT: 0, the ground file is within .55 m of the floor.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_warehouse_1960';IDS=['ma-109829_899758'];A=4.6;SEAT={'ma-109829_899758':0.}
T=13.1                                                       # the road hall's frame, turned from the big hall's
WAL='#d0d0c6';WAL2='#c4c5bd';RF='#d4d6d1';RF2='#cbcdc8';TR='#8f938e';BASE='#9b978c';DOOR='#6f7f86';DOOR2='#a9aba4';FR='#d5d3ca';RUST='#8a6a52'
GL=('#263137','#34424a','#2b383b','#222c33')

def bodies():
    H=dict(slot='metal_panel',color=RF,trim=TR,thick=.16);H2=dict(H,color=RF2)
    main=Body([(-16.4,-20.35),(11.8,-20.35),(11.8,-7.1),(13.5,-7.1),(13.5,5.55),(-16.4,5.55)],[(.247,0,8.36+.247*2.6),(-.247,0,8.36-.247*2.6)],**H)
    wing=Body((-21.65,-2.0,-22.45,-10.6),[(0,.57,7.12+.57*17),(0,-.55,7.12-.55*17)],**H2)
    N=(0,-.329,5.06+.329*18.);S2=(0,.329,5.13-.329*5.9)
    def nb(u0,u1,v0,v1,planes,**k):return Body(turnp([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],T),[turn(p,T) for p in planes],**k)
    nw=nb(-5.5,13.035,9.415,18.7,[N],**H);ne=nb(13.,26.85,4.6,18.7,[N,S2],**H)
    cb1=nb(1.5,8.,1.5,9.45,[(0,.09,5.95-.09*5.9)],**H2);cb2=nb(8.,13.,1.5,9.45,[S2],**H2)
    ca=nb(-5.5,1.5,4.6,9.45,[(.29,0,4.45+.29*5.5)],**H2)
    return main,wing,nw,ne,cb1,cb2,ca

# ------------------------------------------------------------ details
def sash(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    for p,r,c,d in ((x0,x0+.05,z0,z1),(x1-.05,x1,z0,z1),(x0+.05,x1-.05,z0,z0+.06),(x0+.05,x1-.05,z1-.05,z1)):q(f,p,r,c,d,-.085,FR,'metal')
    n=max(2,round((x1-x0)/.5))
    for i in range(1,n):x=x0+(x1-x0)*i/n;q(f,x-.022,x+.022,z0+.06,z1-.05,-.087,FR,'metal')
    q(f,x0+.05,x1-.05,(z0+z1)/2-.022,(z0+z1)/2+.022,-.09,FR,'metal')

def steeldoor(f,o):
    bx(f,o['x1']-.18,o['x1']-.08,-.14,-.06,o['z0']+.98,o['z0']+1.07,'#8d8f88','metal','b')
    for z in (o['z0']+.25,o['z0']+1.75):bx(f,o['x0']+.02,o['x0']+.07,-.14,-.09,z,z+.14,'#5a5b57','metal','b')
    q(f,o['x0']+.04,o['x1']-.04,o['z0']+.02,o['z0']+.3,-.135,'#77776f','metal')

def apron(f,x0,x1,z0,d=1.3):
    zg=f.g((x0+x1)/2,.6);bx(f,x0,x1,0,d,zg-.45,max(zg+.045,z0-.012),'#7b786f','concrete','bd')

def overhead(f,w):
    x0,x1,z0,z1=w['x0'],w['x1'],w['z0'],w['z1']
    casing(f,w,TR,.14,.05)
    for x in (x0+.01,x1-.06):bx(f,x,x+.05,-.155,-.02,z0,z1-.02,'#7e8284','metal','')
    q(f,x0+.05,x1-.05,z0+.004,z0+.09,-.145,'#45443f','metal')
    for x in (x0+.55,x1-.95):q(f,x,x+.4,z0+.09,z0+.24,-.143,shade(w['leaf'],.75),'metal_panel')
    apron(f,x0-.15,x1+.15,z0,1.1)
    for x in (x0-.32,x1+.32):bollard(f,x,.34,f.g(x,.34),'#b79a3a')

def slider(f,x,w,h,color,track=1):
    """Big corrugated sliding door hung on a rail in front of the wall."""
    a,b=x-w/2,x+w/2;z0=.06
    bx(f,a,b,.012,.09,z0,z0+h,color,'metal_panel','b')
    for p,r,c,d in ((a,b,z0+h-.1,z0+h),(a,b,z0,z0+.1),(a,a+.09,z0+.1,z0+h-.1),(b-.09,b,z0+.1,z0+h-.1),(a+.09,b-.09,z0+1.5,z0+1.58)):bx(f,p,r,.09,.11,c,d,shade(color,.82),'metal','b')
    for i in range(1,int(w/.3)):q(f,a+i*.3-.02,a+i*.3+.02,z0+.11,z0+h-.11,.092,shade(color,.9),'metal_panel')
    bx(f,a-.15,b+w*.9*track,0,.15,z0+h+.04,z0+h+.17,'#4b4b47','metal','b')
    for p in (a+.3,b-.3):bx(f,p-.04,p+.04,.09,.14,z0+h-.02,z0+h+.1,'#4b4b47','metal','b')
    bx(f,b-.24,b-.19,.11,.17,z0+1.05,z0+1.35,'#44433f','metal','b')
    apron(f,a-.2,b+.2,.05,1.2)

def lampg(f,x,z):
    for a,b in (((x,0,z),(x,-.3,z+.1)),((x,-.3,z+.1),(x,-.42,z-.04))):f.tube(a,b,.022,n=5,slot='metal',color=IRON,caps=False)
    f.tube((x,-.42,z-.04),(x,-.42,z-.16),.04,.14,8,'metal',IRON)

# ------------------------------------------------------------ the model
def draw(m,b,lod,pieces):
    g=ground(IDS[0],uv(b['ring'],A),0.)
    main,wing,nw,ne,cb1,cb2,ca=bodies()
    def Z(name,pts,bod):return dict(name=name,poly=shp.geometry.polygon.orient(Polygon(pts)),deck=0,top=.4,roof=True,o=dict(bodies=bod))
    def NP(u0,u1,v0,v1):return Polygon(turnp([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],T))
    S1=Polygon([(-16.2,-20.1),(11.6,-20.1),(11.6,-6.9),(13.25,-6.9),(13.25,5.4),(-16.2,5.4)])
    W1=Polygon([(-21.4,-22.2),(-3.2,-22.2),(-3.2,-20.1),(-16.2,-20.1),(-16.2,-10.8),(-21.4,-10.8)])
    specs=[('main',S1,[main,wing]),('wing',W1,[wing]),('nw',NP(-5.3,13,9.45,18.45),[nw]),('ne',NP(13,26.6,4.9,18.45),[ne]),
           ('cb',NP(1.5,13,4.9,9.45),[cb1,cb2]),('ca',NP(-5.3,1.5,4.9,9.45),[ca]),('neck',Polygon([(1.6,5.4),(11.7,5.4),(11.7,7.75)]),[cb1,cb2,ne])]
    zones=[];used=Polygon()
    for name,p,bod in specs:
        for k,piece in enumerate(parts(p.difference(used))):
            zones.append(Z(name,piece.simplify(.02).exterior.coords,bod))
        used=used.union(p)
    north=('nw','ne','cb','ca','neck')

    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];nn=nb['name'] if nb else None
        if n in north:p0,p1=turnp([p0,p1],-T);s=side(p0,p1)
        X=along(s,p0)
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        fits=lambda c,w:lo+w/2+.16<c<hi-w/2-.16
        def win(c,w=1.5,z0=2.6,z1=3.5,i=0):
            if fits(c,w):o.append(dict(shop(X(c),w,z0,z1,0,0,FR,glass=GL[i%4],depth=.12),set='win'))
        def man(c,leaf='#5d6a5e',z0=.03):
            if fits(c,1.0):o.append(dict(door(X(c),z0,1.0,2.12,leaf,FR),set='steel'))
        def bay(c,w,h,leaf):
            if fits(c,w):o.append(dict(roll(X(c),w,.04,h,leaf,max(6,round(h/.55)),2),nostep=True))
        if nb is None:
            if n=='nw' and s=='N':
                for i,c in enumerate((-2.4,1.3,5.0,8.7)):win(c,1.6,2.7,3.6,i)
                man(11.3,'#6b4a3c')
            elif n=='ne' and s=='N':
                for i,c in enumerate((15.6,19.2,22.8)):win(c,1.6,2.7,3.6,i+1)
            elif n=='ne' and s=='E':                                  # gable towards the drive
                bay(10.2,3.6,3.7,DOOR2);man(14.4);win(16.8,1.1,1.6,2.6,2)
            elif n=='ne' and s=='S':
                win(16.2,1.4,2.4,3.3,1);man(22.4)
            elif n in('nw','ca') and s=='W':
                if n=='nw':man(12.0,'#6b4a3c');win(15.8,1.4,2.3,3.2,3)
                else:win(7.2,1.2,2.2,3.1,1)
            elif n=='main' and s=='E':
                if hi>0:bay(-3.0,3.6,3.7,DOOR);bay(1.9,3.0,3.3,DOOR2);man(4.5);win(-6.0,1.0,2.6,3.4,0)
                else:man(-8.4,'#6b4a3c');win(-10.6,1.3,2.3,3.2,2);win(-18.0,1.3,2.3,3.2,1)
            elif n=='main' and s=='W':
                man(2.6);
                for i,c in enumerate((-8.2,-3.6,.4)):win(c,1.4,2.5,3.4,i)
            elif n=='main' and s=='S':
                win(1.5,1.6,2.7,3.6,1);win(7.3,1.6,2.7,3.6,2);man(4.4)
            elif n=='main' and s=='N':
                man(-12.8);win(-9.6,1.4,2.5,3.4,2)
            elif n=='wing' and s=='W':
                win(-13.6,1.2,1.4,2.4,0);man(-19.0)
            elif n=='wing' and s=='S':
                for i,c in enumerate((-17.8,-13.6,-9.4,-5.6)):win(c,1.4,1.7,2.6,i)
        col=WAL2 if n in('wing','ca','cb','neck') else WAL

        def dress(f,L,o):
            if lod:return
            out=nb is None;a,e=f.ends
            top=min(at(f.top,.1),at(f.top,L-.1,False))
            for w in o:
                k=w.get('set')
                if w.get('roll'):overhead(f,w)
                elif k=='win':sash(f,w);casing(f,w,TR,.09,.04)
                elif k=='steel':steeldoor(f,w);casing(f,w,TR,.09,.04)
            if L<.6:return
            # the sheets: an upright rib every .62 m, the lap of the upper row, rust at the foot
            ribs_z0=1.07 if out else at(f.low,L/2)+.05
            joints(f,o,.62,max(ribs_z0,min(at(f.low,0),at(f.low,L,False))+.05) if not out else ribs_z0,top-.03,shade(col,.91),.035)
            corner_boards(f,0 if out else at(f.low,L/2),top-.05,TR,.14,.044,'metal')
            if not out:return
            splash(f,o,BASE,'block',.34,.008)
            band(f,o,1.0,1.05,TR,.035,'metal',x0=a+.15,x1=e-.15)
            r=random.Random(int(p0[0]*31+p0[1]*7)+len(n))
            x=r.uniform(.5,2.5)
            while x<L-.6:
                if all(x+.5<w['x0'] or x-.2>w['x1'] for w in o):
                    q(f,x,x+r.uniform(.08,.3),1.05,1.05+r.uniform(.15,.55),.008,'#a39381','metal_panel')
                    if r.random()<.6:streaks(f,x,x+.7,top-.05,col,'metal_panel',int(x*10),2,d=.009)
                x+=r.uniform(2.2,4.4)
            for w in o:
                if w.get('set')=='win':streaks(f,w['x0'],w['x1'],w['z0']-.1,col,'metal_panel',int(w['x0']*13),2,d=.016)
            if n=='main' and s=='E' and hi>0:
                lampg(f,X(-.55),3.35);lampg(f,X(4.5),2.75);meter(f,X(-6.4),n=1)
                pack(f,X(-3.0),4.02)
            if n=='main' and s=='E' and hi<0:
                slider(f,X(-14.6),3.2,3.3,'#8e9593',.9 if X(-13)>X(-15) else -.9) if L>8 else None
                lampg(f,X(-8.4),2.75);spout(f,X(-19.6),None,TR)
            if n=='main' and s=='S':
                if hi-lo>8:louvre(f,X(-1.0),1.4,5.4,6.4);lampg(f,X(4.4),2.75);hood(f,X(9.6),2.4)
                spout(f,L-.25,None,TR)
            if n=='main' and s=='W' and L>8:
                condenser(f,X(-1.8));hood(f,X(-6.0),2.2);spout(f,.3,None,TR)
            if n=='ne' and s=='E':
                louvre(f,X(11.75),1.3,5.3,6.2);lampg(f,X(14.4),2.75);pack(f,X(10.2),4.05);spout(f,.25,None,TR);spout(f,L-.25,None,TR)
            if n=='ne' and s=='N':
                for c in (17.4,24.6):
                    if .3<X(c)<L-.3:spout(f,X(c),None,TR)
                gas(f,X(25.6))
            if n=='ne' and s=='S' and L>6:lampg(f,X(22.4),2.75);condenser(f,X(19.0))
            if n=='nw' and s=='N' and L>10:
                for c in (-4.9,3.1,12.6):
                    if a+.2<X(c)<e-.2:spout(f,X(c),None,TR)
                lampg(f,X(11.3),2.8);meter(f,X(10.0),n=2);hood(f,X(6.8),2.0)
            if n=='nw' and s=='W' and L>5:louvre(f,X(11.0),1.2,5.6,6.5);lampg(f,X(12.0),2.75)
            if n=='wing' and s=='W' and L>6:louvre(f,X(-17.0),1.0,4.9,5.7);lampg(f,X(-19.0),2.75)
        return dict(color=col,slot='metal_panel',ops=o,base=(1.0,'block',BASE),extra=dress)
    B=stand(m,zones,lod,-1.0,look,cope=TR,g=g)
    if lod:return
    # ---- ridge caps
    def cap(p0,p1,z0,z1,k,w=.28,color=TR):
        dx,dy=p1[0]-p0[0],p1[1]-p0[1];l=math.hypot(dx,dy);nx,ny=-dy/l*w,dx/l*w
        for s in (1,-1):
            P=[(p0[0]+nx*s,p0[1]+ny*s,z0-k*w+.035),(p1[0]+nx*s,p1[1]+ny*s,z1-k*w+.035),(p1[0],p1[1],z1+.06),(p0[0],p0[1],z0+.06)]
            m.poly(P if s<0 else P[::-1],'metal',color)
    cap((-2.6,-20.3),(-2.6,5.5),8.36,8.36,.247)
    cap(*turnp([(-5.5,9.5),(13,9.5)],T),7.87,7.87,0,.14)
    cap(*turnp([(13.05,11.77),(26.8,11.77)],T),7.11,7.11,.329)
    cap((-21.55,-17.),(-7.0,-17.),7.12,7.12,.56)
    # ---- ribs of the roof sheets, running down the slopes
    def rib(u,v0,v1,zf,frame=0.,color=None):
        P=[(u-.02,v0),(u+.02,v0),(u+.02,v1),(u-.02,v1)]
        if frame:P=turnp(P,frame)
        m.poly([(x,y,zf(x,y)+.022) for x,y in P],'metal_panel',color or shade(RF,.9))
    def urib(v,u0,u1,zf):
        m.poly([(u0,v-.02,zf(u0,v-.02)+.022),(u1,v-.02,zf(u1,v-.02)+.022),(u1,v+.02,zf(u1,v+.02)+.022),(u0,v+.02,zf(u0,v+.02)+.022)],'metal_panel',shade(RF,.9))
    v=-19.6
    while v<5.3:
        for u0,u1 in ((-16.35,-2.95),(-2.25,13.45 if v>-7.1 else 11.75)):
            if u0<-5 and -22<v<-10.8:u1=min(u1,-2.95);u0=max(u0,main_wing_edge(v,main,wing))
            if u1-u0>.5:urib(v,u0,u1,main.z)
        v+=1.22
    u=-4.6
    while u<26.6:
        if u<13:rib(u,9.65,18.65,nw.z,T)
        else:rib(u,4.65,11.4,ne.z,T);rib(u,12.15,18.65,ne.z,T)
        u+=1.22
    u=-21.0
    while u<-7.2:
        zf=wing.z
        vs=[v for v in [-22.4+i*.2 for i in range(59)] if u<-16.4 or wing.z(u,v)>main.z(u,v)+.02 or v<-20.35]
        lo=[v for v in vs if v<-17.3];hi=[v for v in vs if v>-16.7]
        for g_ in (lo,hi):
            if len(g_)>2:rib(u,g_[0],g_[-1],zf,0.,shade(RF2,.9))
        u+=1.22
    # gutters on the long eaves
    gutter_v=lambda u,v0,v1,z,s:m.box(min(u+s*.004,u+s*.12),max(u+s*.004,u+s*.12),v0,v1,z-.13,z,'metal',TR,'')
    gutter_v(-16.4,-10.3,5.55,main.z(-16.4,0)-.02,-1);gutter_v(13.5,-7.1,5.55,main.z(13.5,0)-.02,1);gutter_v(11.8,-20.35,-7.15,main.z(11.8,0)-.02,1)
    for u0,u1,v,s,bd in ((-5.5,26.85,18.7,1,nw),(13.2,26.85,4.6,-1,ne)):
        t=Mesh();z=(nw.z if s>0 else ne.z)(*turnp([(20,v)],T)[0])-.02
        t.box(u0,u1,min(v+s*.004,v+s*.12),max(v+s*.004,v+s*.12),z-.13,z,'metal',TR,'');m.add(t,yaw=math.radians(T))
    # two roof ventilators on the big hall, a stack on the road hall
    for v_ in (-13.,-2.):
        z=height(B,-2.6,v_);m.tube((-2.6,v_,z-.1),(-2.6,v_,z+.45),.22,n=10,slot='metal',color='#9ea3a2');m.tube((-2.6,v_,z+.45),(-2.6,v_,z+.66),.34,.2,10,'metal','#b3b7b5')
    p=turnp([(21,13.5)],T)[0];z=height(B,*p);m.tube((*p,z-.15),(*p,z+.6),.12,n=8,slot='metal',color='#7b7f80')

def main_wing_edge(v,main,wing):
    """Where along u the big hall's west slope comes out above the wing's roof."""
    u=-16.35
    while u<-3 and main.z(u,v)<wing.z(u,v):u+=.15
    return u

draw.angle=A
build=turned(draw)
