"""The two-family house of 1900 on Lincoln Avenue (toa-9751): a long shingled house of many gables, with a porch to the street, two entry
porches on the south side and a lower part between two higher ones.

READ (record): built in 1900 as a two-family house; wooden. No page that describes it was found.
MEASURED (2015 public laser scan): the west part, eaves 6.7 m and ridge 9.15 m, with a gable to the north of 8.3 m; the middle, eaves 5.7 m and
 ridge 7.8 m, with a gable to the south of 7.2 m; the east part, eaves 6.6 m and ridge 8.9 m; the north-east part, 6.0 and 8.15 m; one-storey
 roofs of 3.3 to 4.2 m; chimneys of 10.2 and 8.9 m.
MEASURED (record): the outline, a deck and steps on the north side and a small deck on the east side.
INFERRED: the strip on the west side, the two notches on the south side and the one at the south-east are open porches, because their roofs are
 thin, low and shallow. The room at the north, under a tree, is one storey high.
INVENTED: shingles and colours, window sizes and panes, porch posts and rails, doors, lamps, meters, vents, downspouts and equipment.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_lincoln';IDS=['toa-9751'];A=12.9
SEAT={'toa-9751':-.29}   # the model keeps the heights of the scan; the game ground here is that much lower
WL='#8f9a8a';TR='#ece7d8';RF='#5b5754';DR='#4f2b27';BRK='#8d5644';BS='#9b958a';FL='#8a8983'
G0={0:[-.34,-.34],1:[-.34,-.39],2:[-.39,-.39],3:[-.39,-.32],4:[-.32,-.33],5:[-.33,-.13,-.09,-.01],6:[-.01,.02],7:[.02,.1,-.01],8:[-.01,.04],9:[.04,-.04],10:[-.04,-.02],11:[-.02,-.03],12:[-.03,-.05],13:[-.05,-.04],14:[-.04,-.09],15:[-.09,-.07,-.15],16:[-.15,-.11],17:[-.11,-.24],18:[-.24,-.22],19:[-.22,-.31],20:[-.31,-.24],21:[-.24,-.34]}
F0=.6

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.29)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2);Q=dict(H,thick=.15)
    west=Body((-16.45,-5.6,-6.6,2.55),[S_(-6.23,6.75,.57),N_(2.19,6.75,.57)],**H);wn=Body((-11.7,-5.6,-3,4.68),[W_(-11.34,6.7,.53),E_(-5.95,6.9,.6)],**H)
    mid=Body((-7.5,5.5,-5.2,2.55),[S_(-4.85,5.7,.55),N_(2.2,5.97,.575)],**H);ms=Body((-3.35,1.25,-6.55,-1),[W_(-3.0,6.23,.5),E_(.9,6.23,.5)],**H)
    east=Body((3.05,11.66,-5.2,7.2),[W_(3.41,6.55,.575),E_(11.3,6.65,.6)],**H);ne=Body((7.4,16.47,-2.27,7.2),[S_(-1.91,6.0,.49),N_(6.86,6.02,.485)],**H)
    low=Body((-6.2,3.7,1.9,6.35),[N_(6.05,3.35,.2)],**Q);wp=Body((-17.95,-15.9,-6.0,1.95),[W_(-17.62,3.6,.2)],**Q)
    s1=Body((-6.0,-2.95,-6.55,-4.6),[S_(-6.23,3.35,.32)],**Q);s2=Body((.85,3.45,-6.55,-4.6),[S_(-6.23,3.35,.32)],**Q);se=Body((11.1,14.3,-5.15,-1.7),[S_(-4.84,3.3,.2)],**Q)
    bay=Body((16.0,16.9,.45,2.45),[E_(16.68,3.25,.4)],**Q)
    a_=[west,wn,mid];c_=[east,ne,mid]
    Z=tile(R,[('wp',(-19,-16.02,-5.7,1.64),0,dict(open=True,bodies=[wp])),('west',(-17,-5.95,-7,5),0,dict(bodies=a_)),
              ('s1',(-5.95,-3.0,-7,-4.85),0,dict(open=True,bodies=[s1])),('s2',(.9,3.2,-7,-4.85),0,dict(open=True,bodies=[s2])),('ms',(-3.0,.9,-7,-4.85),0,dict(bodies=[ms,mid])),
              ('low',(-5.95,3.41,2.2,7),0,dict(bodies=[low])),('mid',(-5.95,3.41,-4.85,2.2),0,dict(bodies=[mid,ms])),('se',(11.3,14.1,-5,-1.91),0,dict(open=True,bodies=[se])),
              ('bay',(16.12,17,.5,2.4),0,dict(bodies=[bay])),('east',(3.41,11.3,-5,7),0,dict(bodies=c_))],('ne',0,dict(bodies=[ne,east])))
    P=Plan(g,TR,dict(west=[(1.4,3.05),(4.3,5.85)],mid=[(1.4,3.0),(4.05,5.2)],ms=[(1.4,3.05),(4.2,5.5)],low=[(1.4,2.8)],east=[(1.4,3.05),(4.25,5.75)],ne=[(1.4,3.05),(4.1,5.35)],bay=[(1.3,2.75)]),
        at={('west','W'):[-4.4,.3],('west','S'):[-14.6,-12.2,-9.8,-7.4],('west','N'):[-14.6,-12.6,-10.0,-7.2],('west','E'):[3.3],('mid','S'):[-3.8,1.9],('mid','N'):[-4.2,-1.3,1.6],('ms','S'):[-2.0,-.1],('low','N'):[-4.6,-.6,2.2],
            ('east','S'):[4.9,7.4,9.9],('east','N'):[5.0,7.4,9.8],('east','E'):[-3.4],('ne','S'):[14.9],('ne','N'):[12.6,14.8],('ne','E'):[-.8,4.0,5.9]},
        doors=[('west','W',-2.05,1.05,2.2,DR,dict(z0=F0,nostep=True)),('mid','S',-5.05,.95,2.15,DR,dict(z0=F0,nostep=True)),('mid','S',2.5,.95,2.15,DR,dict(z0=F0,nostep=True)),('low','N',-2.6,1.6,2.1,'#cfcabb',dict(z0=F0-.05,nostep=True)),('ne','S',12.5,.95,2.15,DR,dict(z0=F0,nostep=True)),('ne','E',4.0,.95,2.1,'#cfcabb',dict(z0=F0-.05,nostep=True))],
        more=[('west','W',c,7.0,8.2,.8,(1,1)) for c in (-2.55,-1.5)]+[('west','N',-8.35,6.95,7.65,.7,(1,1)),('east','S',7.45,7.05,8.15,.85,(1,1)),('east','N',7.45,7.05,8.15,.85,(1,1)),('ne','E',2.45,6.35,7.4,.8,(1,1)),('ms','S',-1.05,6.2,6.75,.55,(1,0)),('west','W',-2.05,4.3,5.85,.95,(1,1)),('ne','S',12.5,4.1,5.35,.95,(1,1)),('ne','E',1.45,4.1,5.35,.95,(1,1))],
        w=.95,bars=(1,1),case=TR,depth=.1,edge=.55)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;o=P.ops(z,nb,L,s,p0,p1);X=P.X;G=P.G;on=P.on
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;lo=at(f.low,L/2);tl,tr,tm=at(f.top,.02),at(f.top,L-.02,False),at(f.top,L/2)
            if L>.6:trimmed(f,L,o,TR,.5)
            if nb is None and L>1.3 and abs(tl-tr)<.05 and tm-tl<.1:bx(f,a,c,0,.05,tl-.45,tl-.2,TR,'wood','')
            elif L>3 and nb is None or n=='west' and s=='W' and L>3:bx(f,a,c,0,.05,dict(west=6.3,east=6.1,ne=5.68,ms=5.75).get(n,6),dict(west=6.5,east=6.3,ne=5.88,ms=5.92).get(n,6.2),TR,'wood','')
            for q,k,c_,x in (('west','W',-2.05,.85),('mid','S',-5.05,.72),('mid','S',2.5,-.72),('low','N',-2.6,1.1),('ne','S',12.5,.8),('ne','E',4.0,.75)):
                if n==q and s==k and on(c_,.55):lamp(f,X(c_)+x,2.55)
            for q,k,c_ in (('west','S',-15.7),('west','S',-6.2),('east','E',-4.5),('ne','N',15.8),('ne','S',15.8),('low','N',-5.7),('west','N',-15.7)):
                if n==q and s==k and on(c_,.1):spout(f,X(c_),tl-.45,TR)
            if n=='west' and s=='N' and on(-11.75,.2):meter(f,X(-11.75),n=2)
            if n=='east' and s=='N':condenser(f,X(6.2));hood(f,X(8.7),1.5)
        return dict(color=WL,slot='wall_shingle',ops=o,base=(.45,'stone',BS),extra=dress)
    B=stand(m,Z,lod,-1.5,look,cope=TR,g=g);rl=None if lod else IRON;fl=F0-.03
    k=dict(rail=rl);wd='#80817a'
    floor(m,(-17.62,-16.03,-5.66,1.61),fl,-1.1,FL,'wood',wd);verandah(m,[(-16.2,-5.55),(-17.48,-5.55),(-17.48,-3.1),(-17.48,-.95),(-17.48,1.5),(-16.25,1.5)],fl,3.42,lod,[(1.28+2.45,1.28+4.6)],TR,.09,ends=(False,False),step=2.6)
    flight(m,(-17.63,-1.2),(-17.63,-2.85),fl,g(-18.8,-2),**k)
    for u0,u1,sx in ((-5.95,-3.0,-4.9),(.9,3.15,2.2)):
        floor(m,(u0+.06,u1-.06 if u0<0 else u1-.03,-6.2,-4.86),fl,-1.,FL,'wood',wd);w0,w1=u0+.12,u1-.12;verandah(m,[(w0,-6.08),(w1,-6.08)],fl,3.16,lod,[(sx-.7-w0,sx+.7-w0)],TR,.08,step=3.2)
        flight(m,(sx-.65,-6.24),(sx+.65,-6.24),fl,g(sx,-7.2),**k)
    floor(m,(11.36,13.95,-4.81,-1.92),fl,-1.,FL,'wood',wd);verandah(m,[(11.45,-4.7),(13.84,-4.7),(13.84,-2.05)],fl,3.12,lod,[(.35,1.6)],TR,.08,step=2.7)
    flight(m,(11.85,-4.85),(13.0,-4.85),fl,g(12.4,-5.9),**k)
    floor(m,(-4.4,.7,6.06,8.1),fl-.05,-.9,FL,'wood',wd)
    if not lod:
        for p,q in (((-4.3,6.2),(-4.3,8.0)),((-4.3,8.0),(.6,8.0)),((.6,8.0),(.6,7.4))):balustrade(m,p,q,fl-.01,.9,TR)
        for p in ((-4.3,8.0),(-1.85,8.0),(.6,8.0),(.6,6.2),(.6,7.3)):m.box(p[0]-.06,p[0]+.06,p[1]-.06,p[1]+.06,fl-.05,fl+1.0,'wood',TR,'d')
    flight(m,(.71,6.25),(.71,7.2),fl-.05,g(1.6,7),rail=None)
    floor(m,(16.13,17.05,2.95,5.3),fl-.05,-.9,FL,'wood',wd);flight(m,(17.05,3.5),(17.05,4.6),fl-.05,g(18,4),rail=None)
    for u,v,z0,z1,w,d in ((-8.35,-1.55,8.7,10.2,1.0,.8),(11.05,.75,6.8,9.2,.8,.75)):stack(m,u,v,z0,z1,w,d,lod,BRK,2)
    if lod:return
    vents(m,B,((-13.0,.6),(5.0,1.0),(13.6,4.6),(-1.0,.8)))
draw.angle=A
build=turned(draw)
