"""American Legion Post 271, Russell Street (Route 9), Hadley (ma-110539_899703): the post's home of about 1950.

FOUND: a veterans' monument given in 1947 by American Legion Post 271 stands in front of the post's building on Route 9 (web search text of
 hmdb.org, marker 194754; the page itself was refused); the town conveyed the land of the Legion building in 1950 and the Legion's parking
 lies beside it (gazettenet.com, April 2018, "Legion post sues Hadley ..."); the post calls its house the American Legion home (photograph of
 its roadside sign, amherstbulletin.com, April 2018). The record says club or lodge, function hall, 1950.
SEEN (state aerials of 2021 and 2025): pale grey hip roof on the west part, black flat roof on the hall, white eave line on the south, two
 light roof ventilators, pinkish brick-like west wall with white windows in two rows, a white box at the north-west corner, monument, a gun
 and shrubs on the south lawn, parking to the west.
MEASURED (2015 public laser scan): west part hip roof (slope .48, ridge 9.55, eaves 6 to 6.8), its lower south gable (ridge 9.35), hall roof
 7.05 with a raised south edge, chimney on the west wall to 9.8, ventilators to 9.7, the box at the north-west corner 2.5.
INFERRED: brick walls (only the aerials' colour), raised main floor with basement, the entrance in the south gable end.
INVENTED: every window and door on south, north and east, basement windows, steps, rails, hood, lettering on the wall, flagpole, shapes of
 monument and gun, lamps, meters, vents, gutters. No picture of the walls at eye level was found.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_clubhouse_1950';IDS=['ma-110539_899703'];A=2.1;SEAT={'ma-110539_899703':0.}
BRK='#94604f';TRM='#e4e1d6';RF='#898e8f';DARK='#43474b';BASE='#99958b';CONC='#a6a298';DOOR='#4a3b36';IRON_='#2b2e30';GRAN='#8d8a86'
GL=('#26343b','#33434b','#202e34','#3a4a52')
UW,UE,VS,VN=-16.05,18.7,-6.6,8.3       # walls
VW,UM=-8.3,-5.3                        # south wall of the west part, where the hall roof begins
K=.48;DU=-9.85;FL=1.15                 # roof slope, door, main floor
HZ=7.02

def bodies():
    k=dict(slot='roof_asphalt',color=RF,trim=TRM,thick=.22)
    hip=Body((UW-.25,UM+.1,VW-.25,VN+.3),[(K,0,14.65),(-K,0,4.52),(0,.49,10.14),(0,-.49,10.14)],**k)
    south=Body((UW-.25,-3.9,VW-.25,0.),[(K,0,14.16),(-K,0,4.52)],**k)
    north=Body((UM-.1,-2.4,6.8,VN+.3),[(0,-.49,10.14)],**k)
    return [hip,south,north]

def win(x,z0,z1,w,v=1,h=1,i=0):return shop(x,w,z0,z1,v,h,TRM,glass=GL[i%4],depth=.15)

def dress_window(f,o):
    casing(f,o,TRM,.08,.035)
    bx(f,o['x0']-.14,o['x1']+.14,0,.09,o['z0']-.17,o['z0']-.085,'#c9c5b8','stone','b')
    bx(f,o['x0']-.14,o['x1']+.14,0,.05,o['z1']+.085,o['z1']+.24,shade(BRK,.82),'brick','b')

def leaves(f,o):
    """A pair of panelled doors with small panes, push bars and a light above."""
    a,b,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];c=(a+b)/2;zt=z0+2.12
    q(f,a,b,z0,zt,-.12,DOOR,'paint')
    bx(f,a+.02,b-.02,-.12,-.05,zt,zt+.09,TRM,'wood','lr')
    for x0,x1 in ((a+.03,c-.04),(c+.04,b-.03)):
        m_=(x0+x1)/2
        q(f,m_-.2,m_+.2,z0+1.3,z0+1.85,-.105,GL[1],'glass')
        for p0,p1,c0,c1 in ((m_-.25,m_+.25,z0+1.25,z0+1.3),(m_-.25,m_+.25,z0+1.85,z0+1.9),(m_-.25,m_-.2,z0+1.3,z0+1.85),(m_+.2,m_+.25,z0+1.3,z0+1.85),(m_-.015,m_+.015,z0+1.3,z0+1.85)):
            q(f,p0,p1,c0,c1,-.09,TRM,'wood')
        q(f,x0+.12,x1-.12,z0+.2,z0+.95,-.1,shade(DOOR,1.18),'wood')
    q(f,c-.035,c+.035,z0,zt,-.085,TRM,'wood')
    for x in (c-.13,c+.13):bx(f,x-.025,x+.025,-.085,-.04,z0+.98,z0+1.2,'#a98f55','metal','b')

def entrance(m,g,lod):
    u0,u1,v1=-11.55,-8.15,-9.55;z=FL-.02;zg=g(DU,-10.4)
    m.box(u0,u1,v1,VW-.002,zg-.6,z,'concrete',CONC,'d')
    n=max(1,round((z-zg)/.18));rise=(z-zg)/n
    for i in range(1,n):
        d=.27*i;m.box(DU-1.15,DU+1.15,v1-d,v1-d+.27,zg-.6,z-rise*i,'concrete',shade(CONC,.96 if i%2 else 1.),'d')
    if lod:return
    for a,b in (((u0+.08,v1+.08),(u0+.08,VW-.1)),((u1-.08,VW-.1),(u1-.08,v1+.08))):rail(m,a,b,z,color=TRM,step=.16)
    for a,b in (((u0+.08,v1+.08),(DU-1.2,v1+.08)),((DU+1.2,v1+.08),(u1-.08,v1+.08))):rail(m,a,b,z,color=TRM,step=.16,ends=(0,0))
    end=v1-.27*(n-1)
    for x in (DU-1.1,DU+1.1):
        m.tube((x,v1+.05,z+.9),(x,end,zg+rise+.9),.032,n=6,slot='metal',color=IRON_,caps=True)
        for v,zz in ((v1+.03,z),(end+.08,zg+rise)):m.tube((x,v,zz-.03),(x,v,zz+.9),.028,n=5,slot='metal',color=IRON_,caps=False)
    # small gabled hood on brackets
    za,zb,d=3.62,4.12,VW-.6
    for p,r in ((DU-1.3,DU),(DU,DU+1.3)):
        zp,zr=(za,zb) if p<DU-.1 else (zb,za)
        m.poly([(p,d,zp),(r,d,zr),(r,VW-.002,zr),(p,VW-.002,zp)],'roof_asphalt',RF)
        m.poly([(p,VW-.002,zp-.09),(r,VW-.002,zr-.09),(r,d,zr-.09),(p,d,zp-.09)],'wood',TRM)
        m.poly([(p,d,zp-.09),(r,d,zr-.09),(r,d,zr),(p,d,zp)],'wood',TRM)
    for x,s in ((DU-1.3,-1),(DU+1.3,1)):
        P=[(x,d,za-.09),(x,VW-.002,za-.09),(x,VW-.002,za),(x,d,za)]
        m.poly(P[::s],'wood',TRM)
        m.tube((x-s*.16,VW,3.05),(x-s*.16,d+.08,za-.07),.045,n=4,slot='wood',color=TRM)

def chimney(m,lod):
    u0,u1,v0,v1=-16.4,-15.6,2.25,3.45
    m.box(u0,u1,v0,v1,-.6,9.68,'brick',shade(BRK,.93),'d')
    m.box(u0-.07,u1+.07,v0-.07,v1+.07,9.68,9.82,'concrete','#b5b1a7','')
    if lod:return
    m.box(u0-.04,u1+.04,v0-.04,v1+.04,9.3,9.43,'brick',shade(BRK,.8),'')
    for v in (2.6,3.1):m.tube((-16.0,v,9.82),(-16.0,v,10.05),.13,.11,8,'brick','#8c5440')

def roof_things(m,B,lod):
    for u,v,top in ((-8.45,1.5,9.7),(-8.45,-1.75,9.6)):
        z=height(B,u+.5,v)-.1
        m.box(u-.42,u+.42,v-.42,v+.42,z,top-.22,'metal_panel','#c4cbc6','d')
        m.box(u-.55,u+.55,v-.55,v+.55,top-.22,top,'metal','#d3d8d3','')
        if lod:continue
        for d in (-.428,.415):m.box(u-.3,u+.3,v+d,v+d+.013,top-.6,top-.3,'metal','#5d6464','')
    if lod:return
    for u,v,r,h in ((15.8,-3.2,.13,.35),(15.6,2.9,.09,.5),(2.0,3.5,.07,.3),(7.0,-2.0,.07,.25),(-1.0,6.2,.07,.3)):
        m.tube((u,v,HZ-.05),(u,v,HZ+h),r,n=8,slot='metal',color='#c9cbc8')
    for u,v in ((-7.6,-.4),(-13.0,-6.0)):
        z=height(B,u,v);m.tube((u,v,z-.15),(u,v,z+.4),.07,n=7,slot='metal',color='#55595b')

def northbox(m,g,lod):
    u0,u1,v0,v1=-14.45,-11.6,VN+.002,9.95;z=g(-13,9.9)-.4
    P=lambda u,v:(u,v,2.62 if v==v0 else 2.3)
    m.box(u0,u1,v0,v1,z,2.29,'clapboard','#d8d8d1','du')
    m.poly([P(u0,v1),P(u0,v0),P(u1,v0),P(u1,v1)][::-1],'roof_membrane','#cfd1cc')
    m.poly([(u1,v1,2.29),(u0,v1,2.29),P(u0,v1),P(u1,v1)][::-1],'wood',TRM)
    for u in (u0,u1):
        T=[(u,v0,2.29),(u,v1,2.29),P(u,v0)];m.poly(T if u==u1 else T[::-1],'wood',TRM)
    if lod:return
    m.box(u0+.5,u0+1.5,v1,v1+.04,z+.4,2.1,'paint','#8a8f8d','')
    m.box(u0+1.36,u0+1.42,v1+.04,v1+.08,1.0,1.14,'metal',IRON_,'')

def lawn(m,g,lod):
    # monument: two steps of granite and an upright stone
    u,v=-3.0,-13.0;z=g(u,v)
    m.box(u-1.0,u+1.0,v-.55,v+.55,z-.4,z+.14,'stone','#a7a49d','d')
    m.box(u-.7,u+.7,v-.3,v+.3,z+.14,z+.38,'stone',GRAN,'d')
    m.box(u-.55,u+.55,v-.16,v+.16,z+.38,z+1.45,'stone','#77757a','du')
    for a,b in ((u-.55,u),(u,u+.55)):
        za,zb=(1.45,1.68) if a<u else (1.68,1.45)
        for s in (-.16,.16):
            T=[(a,v+s,z+1.45),(b,v+s,z+1.45),(b,v+s,z+zb),(a,v+s,z+za)];T=[p for i,p in enumerate(T) if p not in T[:i]];m.poly(T if s<0 else T[::-1],'stone','#77757a')
        m.poly([(a,v-.16,z+za),(b,v-.16,z+zb),(b,v+.16,z+zb),(a,v+.16,z+za)],'stone',GRAN)
    if not lod:m.box(u-.38,u+.38,v-.175,v-.16,z+.62,z+1.25,'metal','#4f4634','')
    # flagpole
    u,v=-.6,-11.4;z=g(u,v)
    m.tube((u,v,z-.3),(u,v,z+8.6),.065,.04,6 if lod else 8,'metal','#c9cbca')
    if not lod:
        m.lathe([(0,z+8.6),(.09,z+8.69),(0,z+8.78)],6,(u,v),'metal','#b59a52',False)
        W_,H_,z1=1.5,.9,z+8.5
        for i in range(7):
            a,b=z1-H_*(i+1)/7,z1-H_*i/7;x0=u+.07+(.65 if i<4 else 0)
            for s in (.006,-.006):
                T=[(x0,v+s,a),(u+.07+W_,v+s,a),(u+.07+W_,v+s,b),(x0,v+s,b)];m.poly(T if s<0 else T[::-1],'paint','#8f2f35' if i%2==0 else '#d9d8d2')
        for s in (.006,-.006):
            T=[(u+.07,v+s,z1-H_*4/7),(u+.72,v+s,z1-H_*4/7),(u+.72,v+s,z1),(u+.07,v+s,z1)];m.poly(T if s<0 else T[::-1],'paint','#2c3b66')
    # field gun on a slab
    u,v=6.6,-11.6;z=g(u,v);olive='#4c5340'
    m.box(u-1.0,u+1.1,v-.75,v+.75,z-.4,z+.06,'concrete',CONC,'d')
    for s in (-.55,.55):
        m.tube((u,v+s-.07,z+.5),(u,v+s+.07,z+.5),.45,n=8 if lod else 14,slot='metal',color='#34382e')
    m.box(u-.25,u+.3,v-.42,v+.42,z+.45,z+.72,'metal',olive,'')
    m.tube((u-.2,v,z+.75),(u+1.7,v,z+1.02),.09,.065,8,'metal',olive)
    for s in (-.25,.25):m.tube((u-.1,v+s,z+.5),(u-1.0,v+s*1.8,z+.12),.06,n=6,slot='metal',color=olive)

def draw(m,b,lod,pieces):
    gr=ground(IDS[0],uv(b['ring'],A),0.)
    bod=bodies()
    def Z(name,pts,bds,deck=0,**o):
        return dict(name=name,poly=shp.geometry.polygon.orient(Polygon(pts)),deck=deck,top=.4,roof=True,o=dict(bodies=bds,**o))
    zones=[Z('house',[(UW,VW),(-4.1,VW),(-4.1,VS),(UM,VS),(UM,7.24),(-2.6,7.24),(-2.6,VN),(UW,VN)],bod),
           Z('hall',[(UM,VS),(-4.1,VS),(UE,VS),(UE,4.14),(15.9,4.14),(15.9,7.24),(-2.6,7.24),(UM,7.24)],[],deck=HZ,par=.16,
             decks=('roof_membrane',DARK),copeslot='metal',inner=DARK)]
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda c,w:lo+w/2+.2<c<hi-w/2-.2
        base=lambda c,i=0:win(X(c),.32,.82,.95,1,0,i)
        if n=='house':
            if s=='W':
                for i,c in enumerate((6.2,4.4,.4,-3.0,-6.0)):
                    if inside(c,1.1):o+=[win(X(c),2.05,3.65,1.05,1,1,i),win(X(c),4.45,5.65,.95,1,1,i+2),base(c,i)]
            elif s=='S':
                for i,c in enumerate((-14.55,-12.7,-7.0,-5.35)):
                    if inside(c,1.0):o+=[win(X(c),2.05,3.65,1.0,1,1,i),win(X(c),4.45,5.65,.95,1,1,i+1),base(c,i)]
                if inside(DU,1.7):o+=[dict(door(X(DU),FL,1.7,2.65,DOOR,TRM,False,nostep=True),set='main')]
            elif s=='N':
                for i,c in enumerate((-14.9,-9.4,-6.8,-4.2)):
                    if inside(c,1.0):o+=[win(X(c),2.05,3.65,1.0,1,1,i),base(c,i)]
                o+=[win(X(c),4.35,5.35,.9,1,1,2) for c in (-13.0,-10.6,-8.2) if inside(c,.9)]
            elif s=='E' and lo<-7.9:o=[win(X(-7.45),2.05,3.65,.8,1,1,1)]
        else:
            if s=='S':
                for i,c in enumerate((-1.6,1.9,5.4,8.9,12.4,15.9)):
                    if inside(c,1.3):o+=[win(X(c),2.2,4.6,1.3,1,2,i),base(c,i)]
            elif s=='N':
                o=[win(X(c),3.0,4.3,1.3,1,0,i) for i,c in enumerate((1.0,5.0,12.6)) if inside(c,1.3)]
                if inside(8.8,1.0):o+=[dict(door(X(8.8),.02,1.0,2.12,'#7d8482',TRM,False,nostep=True),set='side')]
                if inside(17.3,1.0):o+=[win(X(17.3),2.2,3.8,1.0,1,1,3)]
            elif s=='E' and L>6:
                o=[dict(door(X(-.8),.02,1.8,2.15,'#7d8482',TRM,False,nostep=True),set='side')]
                o+=[win(X(c),3.0,4.4,1.1,1,0,i) for i,c in enumerate((-4.4,2.4))]
        def dress(f,L,o):
            a,e=f.ends
            if lod:return
            has=lambda c,w=.5:lo+w<c<hi-w
            band(f,o,1.04,1.15,'#c9c5b8',.07,'stone',a+.08,e-.08)
            splash(f,o,BASE,'concrete',.22,.012)
            for w in o:
                if w.get('set')=='main':
                    casing(f,w,TRM,.16,.06);leaves(f,w)
                    for x in (w['x0']-.55,w['x1']+.55):lamp(f,x,2.75)
                    continue
                if w['z1']<1:casing(f,w,'#b9b5aa',.07,.03);continue
                dress_window(f,w)
                if w.get('set')=='side':
                    c=(w['x0']+w['x1'])/2
                    bx(f,w['x1']-.18,w['x1']-.1,-.14,-.07,.98,1.12,'#9a9ea0','metal','b');lamp(f,w['x1']+.45,2.3)
                    bx(f,w['x0']-.3,w['x1']+.3,0,1.1,f.g(c,1.0)-.4,.015,CONC,'concrete','bd')
                    bx(f,w['x0']-.3,w['x1']+.3,0,.75,2.45,2.55,TRM,'metal','b')
            white=[(a,e)]
            if n=='hall' and s in 'SNE' and L>2:
                band(f,o,6.55,6.86,TRM,.07,'wood',a+.02,e-.02)
                if s=='S':
                    for x in (X(-3.4),X(17.7)):
                        if .3<x<L-.3:spout(f,x,6.55,TRM)
                    if has(3.8,1):streaks(f,X(3.0),X(4.6),6.5,BRK,'brick',3,3)
                    if has(10.7,1):streaks(f,X(10.0),X(11.4),2.0,BRK,'brick',5,3)
                if s=='N':
                    if has(14.4,1):meter(f,X(14.2),n=2)
                    if has(3.0,1):gas(f,X(3.0))
                    if has(6.8):hood(f,X(6.8),2.5)
                    if has(-1.0):hood(f,X(-1.0),5.4,.5)
                    for x in (X(-4.0),X(15.0)):
                        if .3<x<L-.3:spout(f,x,6.55,TRM)
                    streaks(f,X(10.0),X(11.6),5.0,BRK,'brick',9,4) if has(10.8,1) else None
                if s=='E' and L>6:louvre(f,L/2,1.0,5.3,6.1);condenser(f,X(3.2)) if has(3.2,1) else None
            if n=='house':
                if s=='W':
                    for x in (.25,L-.25):spout(f,x,6.1 if x>L/2 else 6.6,TRM)
                    meter(f,X(-7.5));streaks(f,X(-1.9),X(-1.0),4.3,BRK,'brick',4,3)
                if s=='S' and L>8:
                    louvre(f,X(-10.04),.9,7.45,8.45)
                    casing(f,dict(x0=X(-10.04)-.45,x1=X(-10.04)+.45,z0=7.45,z1=8.45),TRM,.09,.04)
                if s=='N' and L>8:
                    pack(f,X(-11.9),3.3);hood(f,X(-5.5),4.4,.4)
        return dict(color=BRK,slot='brick',ops=o,base=(1.04,'concrete',BASE),extra=dress)
    B=stand(m,zones,lod,-.7,look,cope=TRM,g=gr)
    entrance(m,gr,lod);chimney(m,lod);roof_things(m,B,lod);northbox(m,gr,lod);lawn(m,gr,lod)
    # white board on the south gable with the post's name
    sv=VW-.002
    m.box(DU-2.75,DU+2.75,sv-.06,sv,5.95,6.85,'wood',TRM,'')
    letters(m,'AMERICAN LEGION',DU,sv-.06,6.2,.42,0,.015,'paint','#23355f','sans',lod)
    m.box(DU-1.15,DU+1.15,sv-.05,sv,4.72,5.32,'wood',TRM,'')
    letters(m,'POST 271',DU,sv-.05,4.86,.32,0,.012,'paint','#8f2b2b','sans',lod)
    # raised white edge of the hall roof towards the street
    m.box(-4.05,UE+.2,VS-.16,VS+.12,HZ-.1,HZ+.32,'metal',TRM,'')
    if lod:return
    zn=10.14-.49*(VN+.3)
    gutter(m,UW-.25,-2.4,VN+.3,zn-.03,1,TRM)

draw.angle=A
build=turned(draw)
