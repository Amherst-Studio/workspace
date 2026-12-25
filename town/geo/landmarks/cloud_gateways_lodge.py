"""University Lodge, North Pleasant Street, Amherst (toa-10307): a motel of 1965 built into a slope, twenty rooms on two floors.

READ (text only): the newer map gives the name. News reports of 2024: built 1965, twenty rooms and an office, about half of the rooms towards North
 Pleasant Street and half towards East Pleasant Street, baseboard heat, air conditioners in the outer walls, a steep drive to East
 Pleasant Street. A plan of 2024 makes
 sixteen small flats of it without changing the outside much; no page tells whether that was done. A booking page says that all rooms open on outside walks.
MEASURED (2015 public laser scan): ridge 7.24 m, slope .50; on the east the roof goes on at .31 over the walk; the lower roof over the west
 walk, 2.3 to 3.0 m; the box on the ridge, 2.2 m square, to 9.45 m; the office wing with its ridge at 4.32 m and unequal slopes of .50 and .35; the ground,
 2.7 m higher on the east than on the west, so each floor opens at ground level on its own side.
MEASURED (record): the outline and the steps along the south end.
INFERRED: ten bays of 3.8 m, one for each room of a floor; walls behind the walks where the roofs change slope; the low wing is the office.
SEEN on the picture of the county's visitor page (years old; every feature with its source: records/facts/amherst-university-lodge.json): all walls
 white, brick below and on the office, boards above; charcoal roofs; in every bay a pair of windows between black shutters and a navy door to
 its right, upstairs the same windows with an air conditioner between them; white square posts; a white box with a dark pyramid and a weather vane
 on the ridge; two pairs of windows and the white sign board on the gable of the office.
GUESSED: the side to East Pleasant Street (made like the west side), the ends, the back of the office, lamps, meters.
SEAT: the model keeps the heights of the scan; the game ground is 1.0 m lower on average (.8 m on the west, 1.3 m on the east).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *
from letters import sign as letters

NAME='cloud_gateways_lodge';IDS=['toa-10307'];A=3.6;SEAT={'toa-10307':-1.0}
BRK='#e9e8e3';BK2='#dfded8';BRD='#eeede9';TR='#f3f2ee';RF='#4a4c51';DRS=('#2b3447',)*4;FR='#f1f0ec';CON='#a7a398';SHT='#23262b';RED='#8c2328'
GL=('#33434a','#5a6668','#3b4f57','#66706f','#2d3d45')
F1,F2,FO=.06,2.5,-.18;UW,UE,VS,VN=-2.2,6.35,-15.85,22.35

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-1.0);H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    main=Body((-2.7,8.35,-16.4,22.85),[(.5,0,6.22),(-.495,0,8.26)],**H);gal=Body((4.6,8.35,-16.4,22.85),[(-.312,0,7.44)],**H)
    low=Body((-4.15,UW,-10.4,22.85),[(.508,0,4.27)],**H);of=Body((-15.1,UW,-19.4,-8.85),[(0,.5,11.9),(0,-.346,-.93)],**H)
    Z=tile(R,[('main',(UW,UE,VS,VN),0,dict(bodies=[main,gal])),('office',(-14.6,UW,-18.75,-10.75),0,dict(bodies=[of]))],('open',0,dict(open=True,bodies=[main,gal,low,of])))
    n=10;bay=(VN-VS)/n;C=[VS+bay*(i+.5) for i in range(n)]
    pane=lambda x,w,z0,z1,i=0,v=1,h=0,**k:shop(x,w,z0,z1,v,h,FR,**{**dict(glass=GL[i%5],sill=False,depth=.05),**k})
    dr=lambda x,f,i,**k:door(x,f+.02,.95,2.05,DRS[i%4],FR,**k)
    pair=lambda x,z0,z1,**k:pane(x,1.5,z0,z1,int(x*7)%5,1,1,shut=True,**{**dict(sill=False,depth=.05),**k})          # two sashes side by side
    BAY=[(c+.55,c-1.2) for c in C]                                         # window and door of a bay, seen from the west
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);o=[];nm=z['name'];up=[]
        if nm=='main':
            if s=='W':
                for i,(w,d) in enumerate(BAY):
                    if C[i]>-9.6:o+=[dr(X(d),F1,i),pair(X(w),F1+.8,F1+2.05)]
                    o+=[pair(X(w),F2+1.0,F2+2.15)]
            elif s=='E':
                for i,(w,d) in enumerate(BAY):o+=[dr(X(d),F2,i,nostep=True),pair(X(w),F2+.8,F2+2.05)]
            elif s=='S':o=[pane(X(u),1.35,F2+.9,F2+2.1,3) for u in (-.1,4.3)]+[pane(X(-.7),1.0,.75,1.85,1),W(X(2.08),.8,5.55,6.35,frame=TR,sill=False,bars=(0,0),depth=.1,glass='#4a4c4c',head=None)]
            else:o=[pane(X(u),1.35,F2+.9,F2+2.1,0) for u in (-.1,4.3)]+[W(X(2.08),.8,5.55,6.35,frame=TR,sill=False,bars=(0,0),depth=.1,glass='#4a4c4c',head=None)]
        else:
            if s=='N':o=[shop(X(u),1.9,FO+.45,FO+2.35,1,1,FR,glass=GL[k*2]) for k,u in ((0,-12.9),(1,-8.3))]+[door(X(-10.6),FO+.02,1.05,2.1,DRS[0],FR,True),pane(X(-5.6),1.2,FO+.9,FO+2.3,2)]
            elif s=='W':o=[pair(X(v),FO+.75,FO+2.15) for v in (-12.7,-16.8)]
            elif s=='S':o=[pane(X(u),1.3,FO+1.0,FO+2.25,k,ac=k<2) for k,u in enumerate((-13.0,-10.2))]+[door(X(-7.7),FO+.35,.95,2.05,DRS[2],FR)]
        def dress(f,L,o):
            if lod:return
            ptac(f,o,'#b5b1a4')
            for w in o:
                if not w.get('door') and w['z1']<5.4:bx(f,w['x0']-.06,w['x1']+.06,0,.07,w['z0']-.11,w['z0']-.01,TR,'wood','b')
                if w.get('shut'):
                    for a in (w['x0']-.44,w['x1']+.08):
                        if a>.05 and a+.36<L-.05:bx(f,a,a+.36,0,.045,w['z0']-.05,w['z1']+.05,SHT,'wood','b')
            if nm=='main':
                if s in 'WE':
                    for c in C[::3]:
                        x=X(c+bay/2)
                        if s=='W' and .2<x<L-.2:spout(f,x,4.75,TR,z0=3.25)
                    for i,(wn,d) in enumerate(BAY):
                        x=X(d);f0=F1 if s=='W' else F2
                        if 1.1<X(d+.35)<L-1.1 and s=='W':a=X(C[i]-1.35);bx(f,a-.34,a+.34,0,.22,F2+1.35,F2+1.8,'#dcdbd4','metal','b');[q(f,a-.29,a+.29,F2+1.43+k*.1,F2+1.46+k*.1,.225,'#9b9c98','metal') for k in range(4)]
                        if .8<x<L-.8 and (s=='E' or C[i]>-9.6):bx(f,x+.62,x+.78,0,.14,f0+1.75,f0+2.0,'#e8dcae','lit_glass','b')
                    if s=='W':band(f,o,2.98,3.08,TR,.04,'wood')
                else:band(f,o,F2-.18,F2,TR,.04,'wood');[louvre(f,X(2.08),.7,5.6,6.3)]
                if s=='N':meter(f,X(4.9)+1.0,n=3)
                if s=='S':piersto(f,o,[X(2.2)],.35,.0,BK2,.08,drop=1.2)
            else:
                band(f,o,FO+.28,FO+.38,BK2,.05,'brick')
                if s=='W':
                    x=X(-14.75);bx(f,x-1.75,x+1.75,0,.14,2.62,3.42,'#f4f3ef','metal','b')
                    q(f,x-1.35,x-.75,2.74,3.3,.15,RED,'paint');f.poly([(x-1.33,-.16,2.78),(x-1.2,-.16,2.76),(x-.77,-.16,3.26),(x-.9,-.16,3.28)],'paint','#f4f3ef')
                    letters(f,'University',x+.52,-.14,3.03,.27,0,.03,'paint',RED,'serif',lod);letters(f,'Lodge',x+.2,-.14,2.71,.25,0,.03,'paint','#5d6066','serif',lod)
                if s=='S':condenser(f,X(-5.9));pack(f,X(-7.7)+.8,2.05);hood(f,X(-11.6),1.6)
                if s=='N':lamp(f,X(-9.75),1.6)
        up=nm=='main'
        return dict(color=BRD if up else BRK,slot='clapboard' if up else 'brick',ops=o,base=((2.98 if s in 'WE' else F2-.02) if up else FO+.28,'brick',BRK if up else BK2),extra=dress)
    B=stand(m,Z,lod,-1.2,look,cope=TR,g=g)
    # ---- box on the ridge
    c=(2.1,3.3);m.box(c[0]-.95,c[0]+.95,c[1]-.95,c[1]+.95,6.2,8.75,'clapboard',TR,'du')
    e=1.18;P=[(c[0]-e,c[1]-e,8.72),(c[0]+e,c[1]-e,8.72),(c[0]+e,c[1]+e,8.72),(c[0]-e,c[1]+e,8.72)];ap=(*c,9.48)
    for i in range(4):m.poly([P[i],P[(i+1)%4],ap],'roof_asphalt',RF)
    m.poly(P[::-1],'wood',TR)
    # ---- walks: posts, rails, slabs
    ps=[VS+bay*i for i in range(n+1)]
    if lod:
        for v in ps[::2]:m.box(7.9,8.05,v-.08,v+.08,1.4,4.9,'wood',TR,'du')
        return
    m.tube((*c,9.4),(*c,10.15),.02,n=5,slot='metal',color=IRON)             # weather vane
    m.box(c[0]-.02,c[0]+.02,c[1]-.32,c[1]+.32,9.95,10.0,'metal',IRON,'');m.box(c[0]-.02,c[0]+.02,c[1]-.34,c[1]-.14,10.0,10.12,'metal',IRON,'d')
    for v in ps:
        v=min(max(v,VS+.1),VN-.1);posts(m,[(7.95,v)],F2,7.44-.312*7.95-.2,.07,TR)
        if v>-10.5:posts(m,[(-3.85,v)],min(F1,g(-3.85,v))-.05,.508*-3.85+4.27-.2,.07,TR)
    m.box(UE,8.12,VS,VN,-.6,F2,'concrete',CON,'dl');m.box(8.12,8.5,VS,VN,-.6,F2-.2,'concrete',shade(CON,.93),'dl')
    m.box(-4.0,UW,-9.2,VN,-1.2,F1,'concrete',CON,'dr')
    for i in range(n):                                                     # low rail between the posts of the upper walk, open before each door pair
        if i%2:balustrade(m,(7.95,ps[i]+.12),(7.95,ps[i+1]-1.75),F2,.9,TR,.2)
        else:balustrade(m,(7.95,ps[i]+1.75),(7.95,ps[i+1]-.12),F2,.9,TR,.2)
    for u in (-14.3,-11.9,-9.3,-6.9,-4.7):posts(m,[(u,-9.15)],FO-.35,-.346*-9.15-.93-.2,.08,TR)
    m.box(-14.6,-4.0,-10.75,-9.2,-1.2,FO,'concrete',CON,'d')
    N=13                                                                   # steps up the slope along the south end
    for i in range(N):
        u0=-4.4+i*.93;z=.02+(i+1)*(F2-.05)/N;m.box(u0,u0+.93,-17.3,-16.12,-1.2,z,'concrete',CON if i%2 else shade(CON,.94),'d')
    pt=[(-4.2+i*3.9,-17.2) for i in range(4)];hz=lambda u:.02+(u+4.4+.93)/.93*(F2-.05)/N
    for (u,v),(u2,_) in zip(pt,pt[1:]):m.tube((u,v,hz(u)+.9),(u2,v,hz(u2)+.9),.03,n=5,slot='metal',color=IRON,caps=False)
    for u,v in pt:m.tube((u,v,hz(u)-.3),(u,v,hz(u)+.9),.026,n=5,slot='metal',color=IRON,caps=False)
    # ---- roofs
    vents(m,B,[(3.6,v) for v in ps[1::2]]+[(-7.4,-12.6)],.4)
draw.angle=A
build=turned(draw)
