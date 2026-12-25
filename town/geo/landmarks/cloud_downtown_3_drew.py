"""Charles Drew House, Amherst College (toa-9167): a white mansion with a high gabled roof, four dormers on each long side and a round
two-storey portico to the west.

READ (the college's campus guide, text only): a white-columned, mansion-like house; first the home of a president of the college, rebuilt in
 1922 for a fraternity by the Boston architects Allen & Cox; a student residence now.
READ (record): walls of concrete with wood.
MEASURED (2015 public laser scan): eaves 8.7 m, ridge 13.7 m, slopes of 35 degrees, a gable at each end; on both long sides two wide gabled
 dormers (12.1 m) and two small ones (11.6 m); the flat round roof of the portico, 8.9 m; two one-storey corner bays, 4.3 m; three chimneys,
 15.6 to 15.8 m.
MEASURED (record): the outline and three flights of steps: one at each end of the round portico and one at the south door.
INFERRED: the round part is an open portico with tall columns: its roof is thin and flat at the height of the eaves, steps lead into it from
 both sides, and the guide speaks of white columns. Two floors and one in the roof; plastered walls.
INVENTED: the kind and number of columns, colours, window sizes and panes, shutters, door frames, the hood at the south door, side doors, lamps,
 meters, vents, downspouts and equipment.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_drew';IDS=['toa-9167'];A=-.8
SEAT={'toa-9167':-.29}   # the model keeps the heights of the scan; the game ground here is that much lower
WL='#e4e0d2';TR='#f3f1e9';RF='#5b5f63';SHU='#26382f';DR='#22332c';BRK='#8c5747';BS='#a19b8f';FL='#a39c90'
G0={0:[-.28,-.23],1:[-.23,-.26],2:[-.26,-.15],3:[-.15,-.12],4:[-.12,-.22],5:[-.22,-.24],6:[-.24,-.11],7:[-.11,.09],8:[.09,.1],9:[.1,-.02],10:[-.02,-.12],11:[-.12,-.26],12:[-.26,-.32,-.31],13:[-.31,.14,.01,-.18,-.24,-.34],14:[-.34,-.26,-.28]}
F0=.82;C=.1;CU=-6.1                               # ground floor; middle of the portico

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.29)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.26)
    main=Body((-6.62,8.45,-13.5,13.4),[W_(-6.17,8.8,.7),E_(8.0,8.7,.71)],**H)
    n=6 if lod else 18
    port=Body(arc(CU,C,5.3,90,270,n),[(0,0,8.93)],**dict(H,slot='roof_membrane',color=TAR,thick=.2))
    D=[]
    for sd,fr,bk in (('W',-5.55,-.9),('E',7.35,2.7)):
        for c,w,ev,rg in ((9.0,3.0,11.0,12.1),(2.35,1.7,11.0,11.65),(-2.2,1.7,11.0,11.65),(-8.8,3.0,11.0,12.1)):
            r,d=dormer(sd,c,w,fr,bk,ev,rg,H,'gable',.16);D.append(('dorm',r,0,dict(bodies=[d,main])))
    tri=lambda i:list(Polygon(R[i:i+3]).buffer(.24,join_style=2,mitre_limit=2).simplify(.05).exterior.coords)[:-1]
    bn=Body(tri(1),[W_(-7.36,4.12,.2)],**dict(H,thick=.16));bs=Body(tri(9),[W_(-7.21,4.12,.2)],**dict(H,thick=.16))
    Z=tile(R,[('port',(-12,-6.195,-5.27,5.47),0,dict(open=True,bodies=[port])),('bay',(-8,-6.17,8,11.3),0,dict(bodies=[bn])),('bay',(-8,-6.03,-11.5,-8.3),0,dict(bodies=[bs]))]+D,
           ('main',0,dict(bodies=[main])))
    P=Plan(g,TR,dict(main=[(1.65,3.75),(5.15,7.15)],dorm=[(9.55,10.85,.9,(2,2))],bay=[(1.65,3.6,.9)]),
        at={('main','W'):[12.0,7.2,3.3,-3.1,-7.2,-12.2],('main','E'):[11.6,8.4,5.2,2.0,-1.2,-7.4,-10.8],('main','S'):[-4.2,-1.7,3.6,6.1],('main','N'):[-4.2,-1.7,.9,3.6,6.1],
            ('dorm','W'):[9.55,8.45,2.35,-2.2,-8.25,-9.35],('dorm','E'):[9.55,8.45,2.35,-2.2,-8.25,-9.35]},
        doors=[('main','W',C,1.35,2.6,DR,dict(z0=F0,nostep=True,lights=1)),('main','S',.9,1.15,2.35,DR,dict(z0=F0,nostep=True)),('main','E',-4.3,1.05,2.2,'#46524b',{})],
        more=[('main',s,c,z0,z1,w,(2,2)) for s in 'SN' for c,z0,z1,w in ((-.45,9.5,11.1,1.0),(2.25,9.5,11.1,1.0),(.9,12.0,12.75,.7))]+[('main','S',.9,5.15,7.15,1.05,(2,2)),('main','W',C,5.0,7.15,1.3,(2,3)),('main','E',-4.3,4.4,6.7,1.2,(2,3))],
        w=1.08,bars=(2,2),case=TR,depth=.15,edge=.7,low=dict(main=.6))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None
        if nn=='dorm':return None
        o=P.ops(z,nb,L,s,p0,p1);X=P.X;G=P.G;on=P.on
        if n=='dorm':return dict(color=WL,slot='clapboard',ops=[dict(w,depth=.08) for w in o])
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;tl,tr,tm=at(f.top,.02),at(f.top,L-.02,False),at(f.top,L/2);lo=at(f.low,L/2)
            if n=='bay':
                bx(f,a,c,0,.07,3.72,4.0,TR,'wood','');return
            if L<.3:return
            por=nn=='port';gab=s in 'SN'
            if gab and nb is None:bx(f,a,c,0,.1,8.16,8.52,TR,'wood','');bx(f,a,c,0,.24,8.52,8.68,TR,'wood','')
            elif not gab:entab(f,o,min(tl,tr)-.26 if not por else 8.7,TR,.6,.36 if not por else 0)
            if lo<4 and not por:belt(f,o,a,c,.68,.84,.05,TR)
            if s!='W':shutters(f,[w for w in o if not w.get('door') and w['z1']-w['z0']>1.9 and .95<w['x1']-w['x0']<1.12],SHU)
            if s=='W' and on(C,2):surround(f,X(C),1.35,F0,2.6,TR,'flat',.76);[lamp(f,X(C)+t,3.0) for t in (-1.95,1.95)]
            if s=='S' and on(.9,1):surround(f,X(.9),1.15,F0,2.35,TR,'pediment');[lamp(f,X(.9)+t,2.8) for t in (-1.3,1.3)]
            if s=='E' and on(-4.3,1):lamp(f,X(-4.3)+.85,2.3);meter(f,X(-5.9),n=2);condenser(f,X(.4))
            for k,v in (('W',-6.0),('W',6.3),('E',-12.8),('E',12.7)):
                if s==k and on(v,.12):spout(f,X(v),7.9,TR)
            if gab and on(-5.7,.2):spout(f,X(-5.7),7.9,TR)
        return dict(color=WL,slot='stucco',ops=o,base=(.68,'stone',BS),extra=dress)
    B=stand(m,Z,lod,-1.6,look,cope=TR,g=g);rl=None if lod else IRON
    # portico: floor on the outline, columns, round beam, ceiling
    q=[p for p in R[4:9]];floor(m,q,F0-.03,-1.0,FL,'stone',BS)
    cc=[(CU+.1+4.42*math.cos(math.radians(a)),C+4.62*math.sin(math.radians(a))) for a in (100,130,162,198,230,260)]
    for u,v in cc:pillar(m,u,v,F0-.03,7.98,.34,TR,lod,n=16)
    curved(m,CU,C,4.2,4.95,90,270,n,7.98,8.5,TR);curved(m,CU,C,4.1,5.12,90,270,n,8.5,8.72,TR)
    flat(m,Polygon(arc(CU,C,4.2,90,270,n)),8.3,'wood',TR,up=False)
    for a,bb in ((R[4],R[5]),(R[7],R[8])):
        L=math.dist(a,bb);t=lambda x:(a[0]+(bb[0]-a[0])*x/L,a[1]+(bb[1]-a[1])*x/L)
        flight(m,t(.55 if a is R[4] else .75),t(L-.75 if a is R[4] else L-.55),F0-.03,g(*[p*1.0 for p in ((t(L/2)[0]-1,t(L/2)[1]+(1.3 if a is R[4] else -1.3)))]),rail=rl)
    if not lod:
        for a,bb in ((R[5],R[6]),(R[6],R[7])):
            k=lambda p:(CU+(p[0]-CU)*.965,C+(p[1]-C)*.965);balustrade(m,k(a),k(bb),F0+.02,.9,TR,.17)
    floor(m,(-.5,2.3,-14.3,-13.15),F0-.03,-1.,FL,'stone',BS);flight(m,(-.4,-14.3),(2.2,-14.3),F0-.03,g(.9,-15.4),rail=rl)
    for u,v,z1,w in ((-3.35,5.55,15.55,1.5),(-3.3,-5.6,15.6,1.5),(4.8,-5.55,15.8,1.4)):stack(m,u,v,10.4,z1,w,.95,lod,BRK,3)
    if lod:return
    vents(m,B,((2.4,5.0),(-1.0,-.4),(3.6,11.2)))
draw.angle=A
build=turned(draw)
