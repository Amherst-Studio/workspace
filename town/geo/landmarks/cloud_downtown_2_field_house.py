"""Field house of Amherst College beside Pratt Field (ma-115518_902637): an L of low hipped roofs around a taller block with a lantern.

READ (college athletics page and student newspaper, text only): 15,000 square feet, opened with the rebuilt field in 2013 (the record's 1967
 is the older building); locker rooms, medical, equipment and laundry rooms, and a gathering room on the third floor that looks over the
 two fields. No text describes the outside.
MEASURED (2015 public laser scan): the lower roofs, eaves 5.0 m, ridge 8.6 m; four dormers 8.0 m high; the taller block in the shape of
 a cross, eaves 9.4 m, top 12.6 m; the lantern, 4 m wide and 15.1 m high; the sunken flat roof at 4.8 m in the south end; the
 flat canopy on the east side; the ground, a full storey lower on the west side than on the east side.
MEASURED (record): the outline. The roofs of the scan sit about 0.8 m further east than the outline; walls follow the outline, roofs follow the scan.
INFERRED: the main door under the canopy; team doors at the lower ground on the field side; large windows in the gathering room.
INVENTED: brick over a stone storey, light boards on the tall block, the roof colour, all windows, doors, the roll-up door, columns, lamps, vents,
 downspouts, meters, benches and the units in the sunken roof. No sign on the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME='cloud_downtown_2_field_house';IDS=['ma-115518_902637'];A=-31.0
SEAT={'ma-115518_902637':1.72}   # the model keeps the heights of the scan; the game ground here is that much higher
BR='#a3624c';BD='#d3d0c3';RF='#66696b';TR='#e8e5d9';ST='#a9a294';DR='#4a2f52';GL='#5a4a62'
G0={0:[-1.15,-1.11,-.8],1:[-.8,-1.12,-1.0,-1.26,-1.35],2:[-1.35,-.28,2.18,2.45],3:[2.45,2.42,2.42,2.3,2.46,2.63,2.57],4:[2.57,2.45,2.32,2.46,2.12],
 5:[2.12,.93,-.46,-1.15]}
T=-27.0                                          # the north-west arm is turned by this much from the south arm

def draw(m,b,lod,pieces):
    ring=uv(b['ring'],A);R=square(ring);g=slope(R,G0,1.72)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.26)
    N,W1,E=turn(N_(14.25,5.0,.48),T),turn(W_(-18.5,5.0,.45),T),E_(11.65,5.0,.49)
    P=grown(R,[.35,.3,.45,1.0,.35,.35])
    P=Polygon(P).difference(box(-.02,-19.92,8.02,-15.0))                   # the sunken flat roof is open to the sky
    arm=Body(P,[turn(S_(-1.5,5.0,.48),T),N,W1,E,(0,0,8.62)],**H);sth=Body(P,[W_(-4.05,5.0,.49),E,S_(-22.0,5.0,.45),N,(0,0,8.62)],**H)
    tall=Body((-2.4,10.3,-15.6,1.6),[W_(-2.0,9.3,.57),E_(9.9,9.3,.57),S_(-15.2,9.45,.55),N_(1.2,9.45,.55)],**H)
    cross=Body((-3.4,11.95,-12.0,-1.6),[W_(-3.0,9.3,.57),E_(11.7,9.7,.5),S_(-11.6,9.45,.49),N_(-2.0,9.45,.49)],**H)
    cup=Body((1.7,6.4,-9.0,-4.7),[W_(2.0,14.5,.32),E_(6.1,14.5,.32),S_(-8.7,14.5,.32),N_(-5.0,14.5,.32)],'roof_seam','#6f7f79',TR,.2)
    D=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.16);rect=lambda a,c,e,h:turnp([(a,e),(c,e),(c,h),(a,h)],T)
    def dormer(u,v0,v1):return Body(rect(u-1.68,u+1.68,v0,v1),[turn(W_(u-1.4,7.55,.36),T),turn(E_(u+1.4,7.55,.36),T)],**D)
    d1,d2,d3=dormer(-8.5,-.05,5.4),dormer(-8.5,7.0,12.25),dormer(-1.5,7.0,12.85)
    d4=Body(rect(-17.15,-11.0,4.62,7.98),[turn(S_(4.9,7.55,.36),T),turn(N_(7.7,7.55,.36),T)],**D)
    Z=tile(R,[('cup',(2.0,6.1,-8.7,-5.0),0,dict(bodies=[cup])),
              ('tall',[(-3,-11.6),(-2,-11.6),(-2,-15.2),(9.9,-15.2),(9.9,-11.6),(14,-11.6),(14,-2),(9.9,-2),(9.9,1.2),(-2,1.2),(-2,-2),(-3,-2)],0,dict(bodies=[tall,cross])),
              ('well',(0.0,8.0,-19.9,-15.2),4.8,dict(par=.03)),
              ('dorS',rect(-9.9,-7.1,.25,5.1),0,dict(bodies=[d1,arm,sth])),('dorN',rect(-9.9,-7.1,7.4,11.95),0,dict(bodies=[d2,arm,sth])),
              ('dorN',rect(-2.9,-.1,7.4,12.55),0,dict(bodies=[d3,arm,sth])),('dorW',rect(-16.85,-12.0,4.9,7.7),0,dict(bodies=[d4,arm,sth]))],('low',0,dict(bodies=[arm,sth])))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);col,sl=(BR,'brick');doors=[]
        ga=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L);G=lambda x,w=1:max(ga(x-w),ga(x),ga(x+w))
        win=lambda x,z0,z1,w=1.3,bars=(1,1),**k:W0(x,w,z0,z1,bars=bars,frame=TR,depth=.12,**{**dict(sill=True,head='flat'),**k})
        door=lambda x,w=1.05,up=.06,h=2.2,solid=False:W0(x,w,G(x)+up,G(x)+up+h,door=True,frame=TR,leaf=DR,bars=(0,0),depth=.2,head='flat',solid=solid)
        if n.startswith('dor'):
            if nb is not None and nb['name'].startswith('dor'):return None
            front=dict(dorS='S',dorN='N',dorW='W')[n]==s and 2<L<3.2
            if front:o=[W0(L/2,1.5,6.55,7.45,bars=(2,1),frame=TR,depth=.08,sill=False,head=None,case=TR)]
            return dict(color=BD,slot='clapboard',ops=o)
        if n=='cup':
            t=[W0(L*k,L*.3-.29,12.95,14.05,bars=(1,1),frame=TR,depth=.08,sill=False,head=None,case=TR) for k in ((.2,.5,.8))]
            return dict(color=BD,slot='clapboard',ops=t if s in 'EW' else t)
        if n=='well':return None
        base=(1.3,'stone',ST)
        if n=='tall':
            col,sl,base=BD,'clapboard',None
            if s=='E' and nb is None:
                base=(5.35,'brick',BR);c=L/2;doors=[c]
                o=[door(c,2.6,.05,2.5)]+[win(c+t,G(c)+.05,G(c)+2.55,1.3,(0,1),sill=False) for t in (-2.15,2.15)]+[win(c+t,1.6,3.7,1.5,(1,1)) for t in (-3.95,3.95)]
                o+=[W0(c+t,1.52,6.35,8.75,bars=(1,2),frame=TR,depth=.1,sill=False,head=None,case=TR) for t in (-3.6,-1.8,0,1.8,3.6)]
            elif s=='W' and L>6:o=[W0(L*(i+.5)/5,1.55,6.45,8.75,bars=(1,2),frame=TR,depth=.1,sill=False,head=None,case=TR) for i in range(5)]
            elif s=='W' and L>2.5:o=[W0(L/2,1.5,6.95,8.75,bars=(1,1),frame=TR,depth=.1,sill=False,head=None,case=TR)]
            elif s=='E' and L>2.5 and p0[1]<-10:o=[W0(L/2,1.5,6.95,8.75,bars=(1,1),frame=TR,depth=.1,sill=False,head=None,case=TR)]
            elif s=='S' and L>6:o=[W0(L*(i+.5)/6,1.5,6.75,8.8,bars=(1,2),frame=TR,depth=.1,sill=False,head=None,case=TR) for i in range(6)]
        elif nb is None:
            up=lambda xs:[win(x,1.95,3.75 if s!='W' else 3.7) for x in xs];dn=lambda xs:[win(x,-1.05,.45,1.3,(1,0)) for x in xs]
            if s=='S' and p0[0]<-10:xs=[L*(i+.5)/5 for i in range(5)];doors=[xs[2]];o=up(xs)+dn([xs[i] for i in (0,1,3,4)])+[door(xs[2],1.8)]
            elif s=='W' and L>18:xs=[L*(i+.5)/8 for i in range(8)];doors=[xs[2],xs[5]];o=up(xs)+dn([xs[i] for i in (0,1,3,4,6,7)])+[door(xs[2],1.8),door(xs[5],1.8)]
            elif s=='W':xs=[L*(i+.5)/5 for i in range(5)];doors=[xs[2]];o=up(xs)+[win(x,.2,.86,1.3,(1,0)) for x in xs[:2] if G(x)>-1.2]+dn([xs[i] for i in (0,1,3,4)])+[door(xs[2],1.9,.12)]
            elif s=='S':
                xs=[L*(i+.5)/6 for i in range(6)];o=up(xs)+[roll(2.0,2.7,G(2.0,1.4)+.03,G(2.0,1.4)+2.65,'#c9c6ba')]+dn([xs[1]+.75,xs[2]])+[door(L*.93)];o=[w for w in o if not(w['z0']>1.5 and w['x0']<L*.93+.8 and w['x1']>L*.93-.8)];doors=[L*.93]
            elif s=='N':
                xs=[L*(i+.5)/9 for i in range(9)];doors=[xs[3]];o=up([x for i,x in enumerate(xs) if i!=3])+dn(xs[5:])+[door(xs[3],1.8)]
            elif s=='E':k=max(1,round(L/2.7));xs=[L*(i+.5)/k for i in range(k)];o=up(xs)
            if s=='E' and L>6:doors=[xs[1]];o=up([x for x in xs if x!=xs[1]])+[door(xs[1])]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends
            if nb is None:
                t=min(at(f.top,0),at(f.top,L,False));bx(f,a,c,0,.07,t-.4,t-.16,TR,'wood','')
                if n=='low':
                    zb=1.42;cut=sorted((w['x0']-.14,w['x1']+.14) for w in o if w['z0']<zb and w['z1']>zb-.2);x=a
                    for q0,q1 in cut+[(c,c)]:
                        if q0-x>.08:bx(f,x,q0,0,.06,zb-.13,zb,'#cfc9b9','stone','')
                        x=max(x,q1)
                    for x in ([.3,L-.3] if L>10 else [L-.3]):spout(f,x)
            for d in doors:
                w=next((w for w in o if w.get('door') and w['x0']<d<w['x1']),None)
                if not w or n=='tall':continue
                r=(w['x1']-w['x0'])/2;bx(f,d-r-.4,d+r+.4,0,1.2,w['z1']+.17,w['z1']+.33,GL,'metal','');lamp(f,d+r+.36,w['z1']-.4)
            if n=='low' and nb is None:
                if s=='W' and L>18:bench(f,L*.5,.5,f.g(L*.5,.7));bench(f,L*.86,.5,f.g(L*.86,.7));hood(f,L*.12,1.0)
                if s=='N':meter(f,L*.485,f.g(L*.485)+.95 if f.g(L*.485)<.1 else 1.02,2);condenser(f,L*.72);condenser(f,L*.79)
                if s=='S' and p0[0]>-10:hood(f,L*.33,.95);louvre(f,L*.545,1.0,.2,.9)
            if n=='tall' and s=='E' and nb is None:
                c=L/2;h=4.55;w=5.0;D=4.4
                bx(f,c-w,c+w,0,D,h,4.86,TR,'wood');bx(f,c-w+.25,c+w-.25,.05,D-.25,4.86,5.12,RF,'roof_membrane','')
                bx(f,c-w,c+w,0,D,f.g(c,2)-.9,G(c)+.045,'#a9a597','concrete','b')
                for i in range(4):
                    x=c-w+.35+i*(2*w-.7)/3;bx(f,x-.3,x+.3,D-.65,D-.05,G(c)-.8,G(c)+1.05,ST,'stone');column(f,x,D-.35,G(c)+1.05,h,.14)
                for t in (-3.05,3.05):lamp(f,c+t,G(c)+2.1)
                for t in (-3.95,3.95):bench(f,c+t,.5,G(c)+.05)
        return dict(color=col,slot=sl,ops=o,base=base,extra=dress)
    W0=globals()['W']
    B=stand(m,Z,lod,-4.3,look,g=g)
    if lod:return
    for u,v,w,d in ((2.0,-17.6,2.4,1.8),(5.0,-17.4,1.9,1.6),(6.9,-18.6,1.0,1.0)):plant(m,u,v,4.84,w,d,1.05,lod)
    m.tube((4.05,-6.85,15.0),(4.05,-6.85,16.1),.05,.02,8,'metal','#8d8f8a')
    vents(m,B,[turnp([p],T)[0] for p in ((-13.0,8.2),(-5.0,4.4),(3.0,9.5))]+[(9.2,4.0),(1.2,-1.6),(6.6,-12.6)])
draw.angle=A
build=turned(draw)
