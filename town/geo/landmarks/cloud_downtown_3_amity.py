"""The house of 1838 off Amity Street (toa-9545): a five-bay house with four end chimneys, a long two-storey wing behind it, a west wing and
one-storey rooms at the back.

READ (record): built in 1838, divided into apartments; wooden. No page that surely describes this house was found.
MEASURED (2015 public laser scan): the front part, eaves 8.0 m and ridge 10.9 m; the rear wing, eaves 7.9 m and ridge 9.8 m; the rear rooms, 4.6
 to 5.5 m; the east room 4.2 m; the porch roofs, 4.6 m to the south and west, 4.2 m to the east; four chimneys of 12.3 m and one of 11.8 m.
 Trees hide most of the west wing: only its height, about 7.3 to 8.9 m, was read.
MEASURED (record): the outline, the front deck, the west porch and three flights of steps.
INFERRED: the front is the long south side, towards Amity Street, with the door in the middle, under the deck of the record; Greek Revival, because
 of the date; the hipped end of the west wing.
INVENTED: colours, window sizes and panes, shutters, corner boards, porch posts and rails, side doors, cellar windows, lamps, meters, vents,
 downspouts and equipment.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_amity';IDS=['toa-9545'];A=22.3
SEAT={'toa-9545':-.43}   # the model keeps the heights of the scan; the game ground here is that much lower
WL='#d9c48f';TR='#f0ecdf';RF='#605e5b';SHU='#2b3a36';DR='#6b2c26';BRK='#8d5644';BS='#9d968a';FL='#8b8c86'
G0={0:[.01,.05],1:[.05,-.01],2:[-.01,-.1],3:[-.1,-.54],4:[-.54,-.31],5:[-.31,-.83],6:[-.83,-1.25],7:[-1.25,-.55,-.08],8:[-.08,-.37],9:[-.37,-.15],10:[-.15,.01],11:[.01,.17,-.12],12:[-.12,-.06,-.1],13:[-.1,.01,.01]}
F0=.74;C=-.2

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.43)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.24)
    main=Body((-7.15,7.1,-14.6,-1.3),[S_(-14.2,7.95,.48),N_(-1.72,8.05,.46)],**H)
    rear=Body((-3.65,5.55,-6,12.8),[W_(-3.24,7.92,.47),E_(4.8,7.95,.46)],**H)
    west=Body((-9.6,-.5,-3.1,4.95),[S_(-2.71,7.35,.43),N_(4.57,7.35,.43),W_(-9.22,7.35,.43)],**H)
    back=Body((-3.55,5.45,12,17.35),[W_(-3.24,4.5,.24),E_(5.18,4.55,.23)],**H);side=Body((4.6,8.6,2.45,8.7),[E_(8.3,4.05,.06)],**dict(H,slot='roof_seam',thick=.18))
    hs=[main,rear,west]
    Z=tile(R,[('main',(-7,7,-15,-1.72),0,dict(bodies=hs)),('back',(-4,6,12.4,18),0,dict(bodies=[back])),('side',(5.19,9,2.7,8.4),0,dict(bodies=[side])),('west',(-10,-3.235,-3,4.6),0,dict(bodies=hs))],('rear',0,dict(bodies=hs+[side])))
    X5=[-5.35,-2.8,C,2.45,5.1]
    P=Plan(g,TR,dict(main=[(1.55,3.5),(4.85,6.65)],rear=[(1.55,3.45),(4.85,6.55)],west=[(1.55,3.45),(4.75,6.4)],back=[(1.45,3.1)],side=[(1.4,3.2)]),
        at={('main','S'):X5,('main','W'):[-12.9,-9.4,-6.0,-3.9],('main','E'):[-12.6,-9.6,-6.2,-3.2],('main','N'):[-5.5,5.7],('rear','E'):[-.6,1.6,4.2,6.6,10.3],('rear','W'):[6.2,8.3,11.3],('west','W'):[-1.4,.95,3.3],('west','N'):[-7.6,-5.0],('west','S'):[-8.1],
            ('back','N'):[-1.6,.9,3.4],('back','E'):[13.8,15.7],('back','W'):[13.6,15.6],('side','E'):[4.1,6.9],('side','N'):[6.75],('side','S'):[6.75]},
        doors=[('main','S',C,1.15,2.4,DR,dict(z0=F0,nostep=True,lights=.76)),('main','W',-8.0,1.0,2.2,DR,dict(z0=F0,nostep=True)),('rear','E',.4,1.0,2.15,DR,dict(z0=F0-.1,nostep=True)),('rear','W',10.0,1.0,2.15,'#4a5450',{}),('side','E',5.5,1.0,2.1,'#4a5450',{}),('back','N',-.35,1.0,2.1,'#4a5450',{})],
        more=[('main',s,v,8.45,9.75,.9,(2,2)) for s in 'WE' for v in (-9.1,-6.9)]+[('rear','N',c,5.7,7.0,.95,(2,2)) for c in (-1.2,2.9)]+[('rear','N',.8,7.9,8.85,.75,(1,1))],
        w=1.0,bars=(2,2),case=TR,depth=.1,edge=.6,low=dict(main=.62,rear=.62,west=.62,back=.55,side=.6))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;o=P.ops(z,nb,L,s,p0,p1);X=P.X;G=P.G;on=P.on
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;lo=at(f.low,L/2);tl,tr,tm=at(f.top,.02),at(f.top,L-.02,False),at(f.top,L/2);gab=tm-min(tl,tr)>.6
            if L>.8:trimmed(f,L,o,TR,.66)
            if L>2.6 and nb is None:
                zt=min(tl,tr) if not gab else dict(main=7.95,rear=7.85,back=4.45).get(n,7)
                bx(f,a,c,0,.06,zt-.6,zt-.24,TR,'wood','');bx(f,a,c,0,.14,zt-.24 if not gab else zt-.2,zt-.21 if not gab else zt-.06,TR,'wood','') if gab else None
            if n in('main','west','rear') and L>3:shutters(f,[w for w in o if not w.get('door') and w['z1']-w['z0']>1.55 and w['x0']>.62 and w['x1']<L-.62 and w['x1']-w['x0']>.9 and all(abs(v['x0']-w['x0'])<.05 or abs(v['x0']-w['x0'])>2.05 for v in o if abs(v['z0']-w['z0'])<1.2)],SHU)
            for q,k,c_,x,z in (('main','W',-8.0,.78,2.7),('rear','E',.4,.78,2.6),('rear','W',10.0,-.8,None),('side','E',5.5,.75,None),('back','N',-.35,.78,None)):
                if n==q and s==k and on(c_,.9):lamp(f,X(c_)+x,z or G(X(c_))+2.15)
            if n=='main' and s=='S':surround(f,X(C),1.15,F0,2.4,TR,'flat',.76)
            for q,k,c_ in (('main','S',-6.5),('main','S',6.45),('rear','E',8.8),('rear','W',12.1),('west','S',-8.95),('back','E',16.7)):
                if n==q and s==k and on(c_,.1):spout(f,X(c_),tl-.55,TR)
            if n=='rear' and s=='W' and on(7.3,.4):meter(f,X(7.3),n=3)
            if n=='back' and s=='N':condenser(f,X(4.4));hood(f,X(2.2),1.6)
        return dict(color=WL,slot='clapboard',ops=o,base=(.6,'stone',BS),extra=dress)
    B=stand(m,Z,lod,-2.2,look,cope=TR,g=g);rl=None if lod else IRON;fl=F0-.03
    # front porch: deck of the record, square piers, flat roof
    floor(m,(-2.25,1.85,-16.1,-14.17),fl,-.9,FL,'wood','#80817a');pr=[(u,-15.85) for u in (-2.0,1.6)]
    for u,v in pr+[(-2.0,-14.4),(1.6,-14.4)]:pillar(m,u,v,fl,4.0,.17,TR,lod,True)
    m.box(-2.2,1.8,-16.05,-14.2,4.0,4.4,'wood',TR,'d');m.box(-2.4,2.0,-16.25,-14.2,4.4,4.62,'wood',TR,'')
    flight(m,(-1.5,-16.1),(1.1,-16.1),fl,g(C,-17.2),rail=rl)
    if not lod:[balustrade(m,(u,-15.7),(u,-14.5),fl+.04,.85,TR) for u in (-2.0,1.6)]
    if not lod:m.box(C-.12,C+.12,-15.2,-14.96,3.72,4.0,'lit_glass','#f3dfae','u')
    # west porch
    wp=Body((-9.6,-6.75,-11.65,-6.55),[W_(-9.3,4.5,.05)],**dict(H,slot='roof_seam',thick=.16));wp.own=wp.cov=Point(999,999).buffer(.01)
    ep=Body((4.45,6.95,-1.76,2.4),[E_(6.8,4.12,.05)],**dict(H,slot='roof_seam',thick=.16));ep.own=ep.cov=wp.own;roof(m,[wp],lod);roof(m,[ep],lod)
    floor(m,(-9.3,-6.82,-11.3,-6.9),fl,-.9,FL,'wood','#80817a');verandah(m,[(-6.95,-11.15),(-9.15,-11.15),(-9.15,-7.05),(-6.95,-7.05)],fl,4.36,lod,[(.3,2.2)],TR,.09,ends=(False,False),step=2.2)
    flight(m,(-8.6,-11.3),(-7.3,-11.3),fl,g(-8,-12.6),rail=rl)
    floor(m,(4.47,6.7,-1.7,2.76),F0-.13,-.9,FL,'wood','#80817a');verandah(m,[(6.55,-1.6),(6.55,2.66)],F0-.13,4.0,lod,[(1.5,2.9)],TR,.09,ends=(True,True),step=1.45)
    flight(m,(6.7,-.1),(6.7,1.2),F0-.13,g(7.8,.5),rail=rl)
    for u,v,z0,z1 in ((-5.85,-11.4,8.9,12.3),(5.85,-11.4,8.9,12.25),(5.85,-4.1,8.8,12.3),(-5.85,-4.1,8.8,12.3),(.85,4.25,9.3,11.8)):stack(m,u,v,z0,z1,.85,.7,lod,BRK,2)
    if lod:return
    vents(m,B,((2.0,-3.6),(2.6,8.6),(-6.2,2.2)))
draw.angle=A
build=turned(draw)
