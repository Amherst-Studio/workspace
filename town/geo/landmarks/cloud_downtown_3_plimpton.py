"""Plimpton House, Amherst College (toa-9784): a Georgian Revival brick house of three floors with a low hipped roof, two one-storey side
pavilions and a kitchen wing at the back.

READ (a page on historic buildings of Massachusetts, text only): finished in 1914 for a fraternity, a dormitory since 1984; Georgian
 Revival; architect Lionel Moses of McKim, Mead & White; the doorway copies the one of Westover, the Virginia plantation house.
MEASURED (2015 public laser scan): eaves 11.1 m, ridge 13.7 m, all slopes about 25 degrees; the lower hipped arm at the north-east; two
 dormers of 14.1 m to the south; a wide flat-topped stair block of 12.9 m to the north; chimneys of 14.2 and 13.1 m; the pavilions 4.3 m;
 the back wing 3.4 m with an edge of 3.8 m.
MEASURED (record): the outline.
INFERRED: the front is the long south side, towards Lessey Street (the plan is even on both sides of the middle there); seven bays; three
 floors; brick with white trim, as usual for this style. The Westover door has pilasters and two scrolls that rise to a pineapple.
INVENTED: brick and trim colours, window sizes and panes, shutters, stone bands, cornice teeth, pavilion doors and rails, back doors,
 lamps, meters, vents, downspouts and equipment.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_plimpton';IDS=['toa-9784'];A=23.2
SEAT={'toa-9784':-.23}   # the model keeps the heights of the scan; the game ground here is that much lower
BR='#a05a48';BR2='#94513f';TR='#ece8dc';RF='#565c61';ST='#cfc8b6';DR='#2f4a3e';SHU='#33433c'
G0={0:[-.19,-.13],1:[-.13,-.2],2:[-.2,-.14],3:[-.14,-.14],4:[-.14,-.13],5:[-.13,-.11],6:[-.11,-.13],7:[-.13,-.05],8:[-.05,-.27],9:[-.27,-.21,-.14],10:[-.14,-.02,.07,.0,.02,-.01],11:[-.01,.08,-.19]}
C=-.2;MW,ME=-10.55,10.15                         # middle and ends of the main block

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.23)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.26);K=.47
    main=Body((MW-.45,ME+.45,-7.8,5.8),[W_(MW,11.3,K+.02),E_(ME,11.3,K+.02),S_(-7.34,11.22,K),N_(5.36,11.0,.4)],**H)
    arm=Body((1.7,9.97,-2,7.46),[W_(2.1,11.1,.47),E_(9.52,11.1,.47),N_(7.0,11.1,.47)],**H)
    r1,d1=dormer('S',-2.7,1.5,-5.55,-3.1,13.5,14.15,H,'gable');r2,d2=dormer('S',2.45,1.5,-5.55,-3.1,13.5,14.15,H,'gable')
    r3,d3=dormer('N',-.05,4.7,4.25,-1.0,12.6,12.93,dict(H,slot='roof_membrane',color=TAR),'flat')
    hs=[main,arm]
    Z=tile(R,[('dorm',r1,0,dict(bodies=[d1]+hs)),('dorm',r2,0,dict(bodies=[d2]+hs)),('stairs',r3,0,dict(bodies=[d3]+hs)),
              ('main',[(MW,-9),(ME,-9),(ME,3.3),(9.7,3.3),(9.7,8),(3.2,8),(3.2,5.36),(MW,5.36)],0,dict(bodies=hs)),
              ('back',(-4.9,3.3,5.36,11.5),3.42,dict(par=.36))],('wing',4.05,dict(par=.24)))
    F0=.86;F2=4.55;F3=7.75
    X7=[C+2.72*k for k in range(-3,4)]
    P=Plan(g,TR,dict(main=[(1.55,3.55),(5.05,6.95),(8.4,10.0)],back=[(1.1,2.75)],wing=[(1.25,3.3,1.3,(2,2))],dorm=[(12.5,13.4,.85,(1,1))]),
        at={('main','S'):X7,('main','W'):[-5.6,-2.4,1.2,4.2],('main','E'):[-5.6,-2.4,1.2,5.2],('main','N'):[-8.2,-6.2,3.8,5.9,8.0],('back','N'):[-3.4,-.8,1.8],('back','W'):[6.9,9.6],('back','E'):[8.4,10.2],
            ('wing','S'):[-12.65,12.35],('wing','N'):[-12.2,12.1],('wing','W'):[-5.6,-2.0,1.6],('wing','E'):[-5.6,-2.0,1.6],('dorm','S'):[-2.7,2.45]},
        doors=[('main','S',C,1.25,2.5,DR,dict(z0=F0)),('back','N',-.8,1.05,2.15,'#4a5a52',{}),('main','N',8.0,1.0,2.15,'#4a5a52',{}),('back','E',10.2,.95,2.1,'#4a5a52',{}),('wing','W',-2.0,1.7,2.3,DR,{}),('wing','E',-2.0,1.7,2.3,DR,{})],
        more=[('stairs','N',-.05,11.6,12.4,3.2,(3,0)),('main','N',-.05,6.4,8.6,1.6,(2,3)),('main','N',-1.9,8.4,10.0,.95,(1,2)),('main','N',1.8,8.4,10.0,.95,(1,2)),('main','N',-1.9,5.05,6.95,.95,(1,2)),('main','N',1.8,5.05,6.95,.95,(1,2))],
        w=1.08,bars=(2,2),sill=True,head='flat',depth=.14,edge=.75,low=dict(main=.72))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None
        if n in('dorm','stairs') and nn in('dorm','stairs'):return None
        o=P.ops(z,nb,L,s,p0,p1);X=P.X
        if n in('dorm','stairs'):
            o=[dict(w,sill=False,head=None,depth=.08) for w in o]
            return dict(color=TR if n=='dorm' else BR2,slot='wood' if n=='dorm' else 'brick',ops=o)
        dx=list(P.dx);wx=list(P.wx)
        def dress(f,L,o):
            if lod:return
            a,c=f.ends
            if n=='main':
                if L>1:entab(f,o,min(at(f.top,0),at(f.top,L,False))-.02,TR,.62,.34)
                if nb is None or at(f.low,L/2)<4.6:
                    lo=max(at(f.low,.02),at(f.low,L/2));
                    if lo<.7:belt(f,o,a,c,.66,.86,.05,ST)
                    if lo<4:belt(f,o,a,c,4.32,4.56,.045,ST)
                if s=='S' and L>10:
                    shutters(f,[w for w in o if 5<w['z0']<7.9],SHU);shutters(f,[w for w in o if 1.2<w['z0']<2],SHU)
                    x=X(C);surround(f,x,1.25,F0,2.5,ST,'swan');bx(f,x-.62,x+.62,.0,.09,F0+2.5,F0+2.62,ST,'stone','')
                    for t in (-1.32,1.32):lamp(f,x+t,2.5)
                    for t in (-1.36,1.36):spout(f,X(C+t*5),10.4,TR,4.6 if 0 else None)
                elif s=='N' and L>3 and nb is None and p0[0]>5:lamp(f,X(8.0)-.85,2.45);spout(f,X(6.95),10.4,TR)
                elif s in 'WE' and L>6:spout(f,X(2.7),10.4,TR,4.6)
            elif n=='back' and nb is None:
                if s=='N':lamp(f,X(-.8)+.85,2.4);meter(f,X(.55),n=2)
                if s=='W':condenser(f,X(8.25));hood(f,X(8.3),2.7)
                if s=='E':lamp(f,X(10.2)+.72,2.3)
            elif n=='wing' and nb is None:
                belt(f,o,a,c,.66,.86,.05,ST)
                for t in ((.32,L-.32) if L>4 else ()):bx(f,t-.22,t+.22,0,.07,.86,3.72,TR,'wood','b')
                bx(f,a,c,0,.09,3.72,4.02,TR,'wood','')
                if s in 'WE' and L>6:lamp(f,X(-2.0)+1.15,2.5)
        return dict(color=BR if n!='back' else BR2,slot='brick',ops=o,base=(.66,'stone','#aaa393') if n!='back' else (.35,'concrete','#a19c90'),extra=dress)
    B=stand(m,Z,lod,-1.6,look,cope=TR,g=g)
    stack(m,7.0,2.75,11.4,14.2,2.3,1.15,lod,BR2,3);stack(m,-6.9,3.6,11.4,13.1,.95,.95,lod,BR2,1)
    if lod:return
    for u0,u1,e in ((-14.6,MW-.1,-14.6),(ME+.1,14.52,14.52)):               # rails on the flat roofs of the pavilions
        q0=(-7.16,3.14);balustrade(m,(u0,q0[0]),(u1,q0[0]),4.3,.8,TR,.2);balustrade(m,(u0,q0[1]),(u1 if u0<0 else u1,q0[1]),4.3,.8,TR,.2) if u0<0 else balustrade(m,(9.9+.4,q0[1]),(u1,q0[1]),4.3,.8,TR,.2)
        balustrade(m,(e,q0[0]),(e,q0[1]),4.3,.8,TR,.2)
        for v in (*q0,(q0[0]+q0[1])/2):m.box(e-.12,e+.12,v-.12,v+.12,4.3,5.22,'wood',TR,'d')
    vents(m,B,((-4.6,1.6),(4.2,.9),(-8.0,-1.2)));plant(m,-2.4,9.2,3.44,1.5,1.2,.7,lod);vents(m,B,()) 
    m.tube((1.6,8.0,3.42),(1.6,8.0,4.0),.22,.22,9,'metal','#8d9190')
draw.angle=A
build=turned(draw)
