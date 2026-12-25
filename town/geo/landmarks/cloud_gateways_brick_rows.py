"""The four brick rows around the three-storey hotel on Russell Street (Route 9), Hadley, beside the Mountain Farms Mall: three gabled twins
(ma-113074_901017, ma-113048_900995, ma-113021_900974) that stand end to end before the hotel, and a long narrow lean-to behind them
(ma-113035_900969).

READ (text only): the newer map names the hotel Econo Lodge; news reports of 2023 to 2026 say it closes in April 2026 and is made into small
 flats. A hotel listing gives 1966 as its opening year and the hotel building itself is of 2003, so these low rows may be the rooms of the older
 motel; no page says so. None describes the rows, tells of their removal or calls them brick; brick is the word of this batch's list.
MEASURED (2015 public laser scan), one line of numbers for each row in ROWS: twins 30 m long and 8.9 m deep, ridges 4.77 to 4.84 m, slope .42 on
 both sides; lean-to 73 m long and only 2.8 m deep, 3.05 m at the front and 2.87 m at the back.
MEASURED (record): the outlines, which are the edges of the roofs.
INFERRED: walls .2 m inside the roof edges; bays of 3.3 m, because that divides all four lengths evenly; the lean-to is open for use on its high side.
INVENTED: what each row is for (small shops, workshops, guest rooms, stores), so every door, window, sign panel, awning and lamp; the piers, brick
 courses, air bricks and bricked-up windows; chimneys, roof windows, meters, downspouts; all colours. Brick, roof and trim follow the hotel model.
 No sign carries a word.
SEAT: the models keep the heights of the scan; the game ground is lower by .14, .00, .05 and .16 m.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_brick_rows'
# id: angle, seat, plan, bays, use, ridge height or height in the middle, slope, seed
ROWS={'ma-113074_901017':(40,-.14,'gable',9,'shops',4.84,.419,1),'ma-113048_900995':(40,.0,'gable',9,'works',4.77,.417,2),
      'ma-113021_900974':(40,-.05,'gable',9,'rooms',4.82,.417,3),'ma-113035_900969':(41.35,-.16,'lean',22,'stores',2.96,.065,4)}
IDS=list(ROWS);SEAT={k:v[1] for k,v in ROWS.items()}
BRK='#93614b';BK2='#7d5140';BK3='#a5735b';TR='#e2ddcf';RF='#5e5c5a';FR='#6a655c';LF='#5b4a3f';STN='#c4bba7';GRN='#4d5d50';BLU='#4c5a66';OCH='#94744a';RED='#7a3f35'
LEAF=(GRN,LF,BLU,OCH,RED);FL=.24

def draw(m,b,lod,pieces):
    A,seat,plan,n,use,zr,k,seed=ROWS[b['id']];R=square(uv(b['ring'],A));g=ground(b['id'],R,seat);rnd=random.Random(seed)
    U0,U1=min(p[0] for p in R),max(p[0] for p in R);V0,V1=min(p[1] for p in R),max(p[1] for p in R);e=.2
    H=dict(slot='roof_asphalt' if plan=='gable' else 'roof_seam',color=RF if plan=='gable' else '#77777a',trim=TR,thick=.18)
    rf=Body((U0,U1,V0,V1),[(0,k,zr),(0,-k,zr)] if plan=='gable' else [(0,k,zr)],**H);zf=rf.z
    a0,a1,c0,c1=U0+e,U1-e,V0+e,V1-e
    Z=tile(R,[('row',(a0,a1,c0,c1),0,dict(bodies=[rf]))],('eave',0,dict(open=True,bodies=[rf])))
    bay=(U1-U0)/n;C=[U0+bay*(i+.5) for i in range(n)];J=[U0+bay*i for i in range(1,n)]
    win=lambda x,w,z0,z1,v=1,h=1,**o:shop(x,w,z0,z1,v,h,TR,**{**dict(sill=True,head='flat',depth=.16),**o})
    iron=lambda x,w,z0,z1,v=2,h=2,**o:shop(x,w,z0,z1,v,h,FR,**{**dict(sill=True,head='flat',depth=.16),**o})
    dr=lambda x,i,w=1.0,glass=False,**o:door(x,FL,w,2.12,LEAF[(i+seed)%5],TR,glass,head='flat',**o)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);o=[];T={}                                              # T: what the bay gets outside its opening
        if s=='N':                                                         # the side to the hotel; for the lean-to the high side
            for i,c in enumerate(C):
                x=X(c)
                if use=='shops':
                    if i%3==1:o+=[dr(x-.95,i,1.05,True),win(x+.7,1.3,FL+.5,2.3,1,1)];T[i]='sign'
                    else:o.append(win(x,2.3,FL+.5,2.3,2,1));T[i]='awning' if i%3==0 else 'lamp'
                elif use=='works':
                    if i in(2,6):o.append(dr(x,i));T[i]='lamp'
                    elif i==4:o.append(roll(x,2.3,FL,2.36,'#8d8a7e',6,1));T[i]='lamp'
                    else:o.append(iron(x,2.0,1.0,2.3,3,2))
                elif use=='rooms':
                    if i%2==0:o+=[dr(x-.75,i,.95),win(x+.72,1.15,FL+.68,2.3)];T[i]='hood'
                    else:o+=[win(x-.72 if i%4==1 else x+.72,1.15,FL+.68,2.3)]+([dr(x+.75 if i%4==1 else x-.75,i,.95)]);T[i]='hood2' if i%4==1 else 'hood'
                else:
                    t=(0,1,0,2,0,3,1,0,4,0,1)[i%11]
                    if t==0:o.append(door(x,.42,2.1,2.05,LEAF[(i//2+1)%5],TR,head='flat'));T[i]='pair'
                    elif t==1:o.append(roll(x,2.3,.42,2.42,('#8d8a7e','#6f7a70','#9b8f78')[i%3],6));T[i]='lamp'
                    elif t==2:o+=[door(x-.75,.42,.95,2.05,LEAF[i%5],TR,head='flat'),iron(x+.75,1.1,1.3,2.35,1,1)];T[i]='lamp'
                    elif t==3:o+=[iron(x,1.9,1.35,2.3,3,1)];T[i]='bench'
                    else:o+=[door(x+.75,.42,.95,2.05,LEAF[(i+2)%5],TR,head='flat'),iron(x-.75,1.1,1.3,2.35,1,1)];T[i]='lamp'
        elif s=='S':
            for i,c in enumerate(C):
                x=X(c)
                if use=='shops':
                    if i%3==1:o.append(dr(x+.7,i+2));o.append(win(x-.9,.8,1.45,2.25,0,1));T[i]='meter'
                    elif i%3==2:o.append(iron(x,1.5,1.3,2.25,2,1));T[i]='unit' if i!=5 else 'grille'
                    else:o.append(iron(x,1.0,1.3,2.25,1,1));T[i]='hoodv'
                elif use=='works':
                    if i in(1,4,7):T[i]='barn';o.append(W(x,2.2,FL-.1,2.3,door=True,solid=True,frame=TR,leaf='#3d3a35',depth=.1,sill=False,head='flat'))
                    elif i in(3,6):o+=[dr(x-.7,i),iron(x+.75,1.1,1.15,2.25,1,2)];T[i]='lamp'
                    else:o.append(iron(x,1.7,1.05,2.25,2,2))
                elif use=='rooms':
                    o+=[win(x-.6,1.1,FL+.75,2.3),win(x+.85,.6,1.55,2.3,0,0)] if i!=4 else [dr(x,i),];T[i]='ac' if i!=4 else 'meter'
                else:
                    t=(0,1,2,1,3,1,0,2,1,0,4)[i%11]
                    if t==0:o.append(iron(x,1.3,1.5,2.3,2,0));T[i]='grille'
                    elif t==1:T[i]='niche'
                    elif t==2:o+=[iron(x-.6,.7,1.5,2.3,0,1),iron(x+.6,.7,1.5,2.3,0,1)]
                    elif t==3:o.append(door(x,.42,.95,1.95,LEAF[i%5],TR,head='flat'));T[i]='lamp'
                    else:T[i]='louvre'
        elif plan=='lean':o=[door(L/2,.42,.95,2.05,GRN if s=='E' else RED,TR,head='flat')]
        else:
            w=s=='W'
            if use=='shops':o=[win(X(v),1.5,FL+.6,2.4,1,1) for v in (-2.5,2.5)]+[dr(X(0),1 if w else 3,1.05,not w)]
            elif use=='works':o=[W(X(0),2.4,FL-.1,2.35,door=True,solid=True,frame=TR,leaf='#3d3a35',depth=.1,sill=False,head='flat')]+[iron(X(v),1.3,1.05,2.25,2,2) for v in (-2.95,2.95)] if w else [iron(X(v),1.7,1.05,2.25,2,2) for v in (-2.6,0,2.6)]
            else:o=[win(X(v),1.15,FL+.68,2.3) for v in (-2.7,2.7)]+([dr(X(0),2,.95)] if w else [win(X(0),1.15,FL+.68,2.3)])
            o.append(W(X(0),.9,3.02,3.92,arch=True,bars=(1,0),frame=TR,sill=True,depth=.14) if use!='works' else W(X(0),1.0,2.95,4.0,door=True,solid=True,nostep=True,frame=TR,leaf=OCH,depth=.1,sill=True,head=None))
        def dress(f,L,o):
            if lod:return
            top=min(at(f.top,.1),at(f.top,L-.1,False));long_=s in 'NS';zt=top-.2
            band(f,o,FL+.18,FL+.28,BK2,.05,'brick')
            if long_:
                piersto(f,o,[X(u) for u in J]+[.2,L-.2],.42 if plan=='gable' else .34,-.9,BRK,.1,cap=BK3,drop=.21);dentils(f,zt,BK3,.4 if plan=='gable' else .46)
                P=sorted(X(u) for u in J[1::3])
                for x in P:spout(f,x+.42,zt-.1,FR)
            else:
                piersto(f,o,[.2,L-.2],.38,-.9,BRK,.1,cap=BK3,drop=.24)
                if plan=='gable':band(f,o,2.62,2.74,BK3,.07,'brick')
            for i,t in T.items():
                x=X(C[i])
                if t=='sign':                                              # blank board hung out on a bracket
                    y=x-.05;bx(f,y-.02,y+.02,0,.95,2.5,2.54,IRON,'metal','b');bx(f,y-.03,y+.03,.2,.9,2.02,2.46,('#5a6b5d','#6b4a3f','#4c5a66')[i//3],'wood','')
                elif t=='awning':awning(f,x-1.3,x+1.3,2.6,.95,.42,('#51695a','#7a4a3e','#5b6472')[i//3],'metal_panel')
                elif t=='lamp':
                    q_=[v for v in o if abs((v['x0']+v['x1'])/2-x)<1.3 and v.get('door')]
                    xx=(q_[0]['x1']+.26) if q_ and q_[0]['x1']<x+1.2 else x+1.34;pack(f,min(xx,x+1.36),2.2)
                elif t in('hood','hood2'):
                    v=[v for v in o if abs((v['x0']+v['x1'])/2-x)<1.4 and v.get('door')]
                    if v:v=v[0];awning(f,v['x0']-.2,v['x1']+.2,2.68,.7,.22,'#6b6a68','roof_seam')
                    a_=[v for v in o if abs((v['x0']+v['x1'])/2-x)<1.4 and not v.get('door')]
                    if a_ and i%2:
                        c_=(a_[0]['x0']+a_[0]['x1'])/2;bx(f,c_-.5,c_+.5,0,.2,a_[0]['z0']-.32,a_[0]['z0']-.1,OCH,'wood','b');bx(f,c_-.46,c_+.46,.03,.17,a_[0]['z0']-.1,a_[0]['z0']+.05,'#5d7440','wood','bd')
                elif t=='pair':
                    v=[v for v in o if abs((v['x0']+v['x1'])/2-x)<.2][0]
                    for h in (.35,1.5):bx(f,v['x0']+.08,v['x1']-.08,-.12,-.09,v['z0']+h,v['z0']+h+.1,IRON,'metal','b')
                    bx(f,x-.02,x+.02,-.12,-.09,v['z0'],v['z1']-.05,'#2f2c29','wood','b');bx(f,x-.2,x+.2,0,.05,2.6,2.72,STN,'stone','b')
                elif t=='bench':
                    z=f.g(x);bx(f,x-.8,x+.8,.12,.5,z+.4,z+.47,OCH,'wood','');[bx(f,x+t_-.05,x+t_+.05,.16,.46,z-.1,z+.4,FR,'wood','du') for t_ in (-.65,.65)]
                elif t=='meter':meter(f,x-.15 if use=='shops' else x-1.25,n=2);pack(f,x+1.36,2.2)
                elif t=='unit':condenser(f,x+.1)
                elif t=='hoodv':hood(f,x+1.0,1.9);grille(f,x-.95,.75)
                elif t=='grille':grille(f,x-.95 if plan=='gable' else x+1.0,.75)
                elif t=='niche':niche(f,x,1.2,.95,2.25,BK3);q(f,x-1.2/2+.01,x+1.2/2-.01,.96,2.24,.012,BK2,'brick')
                elif t=='louvre':louvre(f,x,1.3,1.5,2.35)
                elif t=='ac':
                    if i%2:condenser(f,x-.3)
                    else:hood(f,x+.85,1.15)
                elif t=='barn':barn_door(f,x-1.05,1.5,FL-.12,2.5,(GRN,OCH,RED)[i//3],TR,track=1.7,d=.09) if i!=4 else barn_door(f,x,2.4,FL-.12,2.5,GRN,TR,track=.3,d=.09)
            if plan=='gable' and not long_:
                if use=='works':bx(f,L/2-.06,L/2+.06,0,.9,4.12,4.24,FR,'wood','b');f.tube((L/2,-.8,3.75),(L/2,-.8,4.12),.02,n=5,slot='metal',color=IRON)
                for x in (L/2-2.0,L/2+2.0):grille(f,x,2.95,.45,.3)
                if s=='W' or use=='shops':lamp(f,L/2+(1.75 if use=='works' else .95),2.05) if use!='works' else pack(f,L/2+1.6,2.42)
            if plan=='lean' and not long_:pack(f,L/2+.75,2.1)
        return dict(color=BRK,slot='brick',ops=o,base=(FL+.18 if s in 'NSEW' else 0,'brick',BK2),extra=dress)
    B=stand(m,Z,lod,-1.4,look,cope=TR,g=g)
    if lod:return
    ze=lambda v:zf(0,v)
    if plan=='gable':
        ridgecap(m,U0+.02,U1-.02,0,zr,k,shade(RF,.85))
        for v,o_ in ((V1,1),(V0,-1)):gutter(m,U0+.05,U1-.05,v,ze(v)-.03,o_,TR)
        if use=='shops':
            for u in (C[1],C[7]):stack(m,u,-.9,zf(u,-.9)-.3,5.75,.75,.55,0,BK2,2)
            for u in (C[2],C[4],C[6]):skylight(m,u,-2.4,.8,1.2,zf)
            vents(m,B,((C[3],1.4),(C[5],-1.5),(C[8],1.2)),.4)
        elif use=='works':
            for u in (C[1]+.6,C[4],C[7]-.6):                                # ridge ventilators
                m.box(u-.7,u+.7,-.45,.45,zr-.35,zr+.5,'wood',TR,'d')
                for s_ in (1,-1):P=[(u-.85,s_*.62,zr+.46),(u+.85,s_*.62,zr+.46),(u+.85,0,zr+.8),(u-.85,0,zr+.8)];m.poly(P if s_<0 else P[::-1],'roof_asphalt',RF)
                m.poly([(u-.85,.62,zr+.46),(u+.85,.62,zr+.46),(u+.85,-.62,zr+.46),(u-.85,-.62,zr+.46)],'wood',TR)
                for x,s_ in ((u-.85,-1),(u+.85,1)):P=[(x,-.62,zr+.46),(x,.62,zr+.46),(x,0,zr+.8)];m.poly(P if s_>0 else P[::-1],'wood',TR)
                for a,c in (((u-.7,-.45),(u+.7,-.45)),((u+.7,.45),(u-.7,.45))):face(m,a,c,lambda f,L:louvre(f,L/2,1.1,zr+.02,zr+.42))
            stack(m,C[5]+.9,1.0,zf(0,1.0)-.3,6.1,.7,.7,0,BK2,1);vents(m,B,((C[2],-1.4),(C[6],1.6)),.4)
        else:
            for u in (C[0]+1.65,C[4]+1.65,C[7]+.2):stack(m,u,.0,zr-.5,5.6,.8,.5,0,BK2,2)
            vents(m,B,[(c+.85,-1.6) for c in C[::2]],.35)
    else:
        gutter(m,U0+.05,U1-.05,V0,ze(V0)-.03,-1,FR)
        for i in (3,9,16):m.box(C[i]-.3,C[i]+.3,-.25,.25,zf(0,0)-.05,zf(0,0)+.35,'metal','#8a8d8a','d');m.box(C[i]-.4,C[i]+.4,-.35,.35,zf(0,0)+.35,zf(0,0)+.42,'metal','#6f7376','')
        for i in range(n*2+1):                                             # standing seams of the metal roof, wide apart
            u=min(max(U0+bay*i/2,U0+.03),U1-.03);m.poly([(u-.02,V0+.02,zf(0,V0)+.04),(u+.02,V0+.02,zf(0,V0)+.04),(u+.02,V1-.02,zf(0,V1)+.04),(u-.02,V1-.02,zf(0,V1)+.04)],'roof_seam','#66666a')

def build(b,lod,m,pieces):
    d=lambda *a:draw(*a);d.angle=ROWS[b['id']][0];turned(d)(b,lod,m,pieces)
