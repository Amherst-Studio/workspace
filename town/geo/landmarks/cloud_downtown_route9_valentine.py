"""Valentine Hall, Amherst College's dining hall by College Street, Amherst (toa-9099).

READ (S. King, "The Consecrated Eminence", text only): built in 1941 to designs by James Kellum Smith with three large dining rooms,
 a lounge on the main floor, and studies and bedrooms for some fifty-five students. No page that describes the outside was found.
MEASURED (2015 public laser scan): the U of three ranges with hipped ends, ridges at 11.6 m, eaves at 7.45 m; dormers
 10.3 m high where the scan shows them (one wide one to the east is drawn as two); the middle range and the cross range west of it, 11.5 m and 11 m, standing in
 flat roofs at 7.8 m; the dining hall at the west end with crossed gables, 7.9 m over eaves of 4.05 m; the flat roofs of the
 courtyard room, the north strip and the east room, 4.35 to 4.5 m; five chimneys, 12.7 to 12.9 m.
MEASURED (record): the outline with its angled bays; three outside stairs, which tell where doors are.
INFERRED: red brick with white trim and slate, the manner of this architect on this campus in those years; two storeys of student rooms
 under the dormers; a lower storey at the east end, where the ground falls by almost three metres.
INVENTED: every window and door and their spacing, door surrounds, hoods, steps, lamps and colours.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_valentine';IDS=['toa-9099'];A=.3
SEAT={'toa-9099':1.70}   # the model keeps the heights of the scan; the game ground here is that much higher
BR='#8f5543';RF='#5e6267';TRM='#e4e1d6';DR='#2c3b36';STN='#b9b2a2';STP='#a5a196'
G0={0:[1.61,1.47],1:[1.47,1.47],2:[1.47,1.53],3:[1.53,1.51],4:[1.51,1.55],5:[1.55,1.58],6:[1.58,1.49],7:[1.49,1.44],8:[1.44,1.29],9:[1.29,1.34],10:[1.34,1.49,1.66,1.8],11:[1.8,1.94,2.03],12:[2.03,2.16],13:[2.16,2.25],14:[2.25,2.28],
 15:[2.28,2.23],16:[2.23,2.23],17:[2.23,2.26],18:[2.26,2.17],19:[2.17,2.08],20:[2.08,2.17],21:[2.17,2.01],22:[2.01,2.08],23:[2.08,2.19],24:[2.19,2.17],25:[2.17,2.09],26:[2.09,2.04],27:[2.04,1.77,1.44],28:[1.44,1.28],29:[1.28,.3],
 30:[.3,-.1],31:[-.1,-.29,-.72],32:[-.72,-1.31],33:[-1.31,-1.18],34:[-1.18,-1.21],35:[-1.21,.27,1.03,1.17,1.2,1.15],36:[1.15,1.13],37:[1.13,1.03,.97],38:[.97,.94],39:[.94,.94],40:[.94,.94],41:[.94,.95],42:[.95,1.01],43:[1.01,1.07],
 44:[1.07,1.08],45:[1.08,1.14],46:[1.14,1.15],47:[1.15,1.29],48:[1.29,1.25],49:[1.25,1.72,1.81,1.9],50:[1.9,2.03],51:[2.03,2.04],52:[2.04,2.13,2.14,2.12],53:[2.12,2.12],54:[2.12,2.17],55:[2.17,1.82,1.6,1.61]}
F=.72;O=.2;E=7.45;r=.735;r2=.72                                             # floor, eaves, wing pitch, main range pitch
WW,WE,WS,WN=-3.76,7.32,-19.2,11.41;EW,EE,ES,EN=24.93,36.2,-19.88,10.82;MS,MN=-3.75,7.7
A1,A2=(F+.8,F+2.75),(5.2,6.75)
W_,E_=(lambda u,z,s:(s,0,z-s*u)),(lambda u,z,s:(-s,0,z+s*u))
S_,N_=(lambda v,z,s:(0,s,z-s*v)),(lambda v,z,s:(0,-s,z+s*v))
# dormers: side, middle, edge of the roof there
DORM=[('W',v,WW) for v in (-12.7,-9.1,-5.9,-1.55)]+[('E',v,WE) for v in (-12.7,-4.6)]+[('S',1.6,WS),('N',2.2,WN),('S',30.3,ES),('N',30.4,EN)]+\
    [('W',v,EW) for v in (-12.9,-4.8)]+[('E',v,EE) for v in (-12.8,-9.8,-6.1,-2.5,1.2,3.5)]+[('N',u,MN) for u in (11.15,16.3,21.95)]+[('S',u,MS) for u in (9.2,12.8,16.3,19.6,22.85)]
# doors: (u, v, side, width, floor, grand)
DOORS=[(16.03,-14.17,'S',1.1,F,0),(1.78,WS,'S',1.5,F,1),(30.4,ES,'S',1.1,F,0),(16.3,10.8,'N',1.7,F,1),(-21.5,11.93,'N',1.1,F,0),(-19.17,-4.65,'W',1.0,F,0),(-46.9,-3.27,'S',1.0,F,0),(47.3,-2.6,'E',1.5,-2.1,0),(-10.7,18.16,'N',1.1,F,0)]

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,1.70);k=dict(slot='roof_slate',color=RF,thick=.26,trim=TRM);top=(0,0,11.62)
    def B(*p,**q_):
        poly,pl=(p[0],p[1:]) if isinstance(p[0],list) else (p[:4],p[4:])
        return Body(poly,list(pl),**{**k,**q_})
    core=[B(WW-O,WE+O,WS-O,WN+O,W_(WW,E,r),E_(WE,E,r),S_(WS,E,.77),N_(WN,E,.8),top),B([(EW-O,ES-O),(36.08,ES-O),(36.08,2.42),(36.72,2.42),(36.72,EN+O),(EW-O,EN+O)],W_(EW,E,r),E_(EE,E,r),S_(ES,E,.79),N_(EN,E,.8),top),
        B(1.8,30.5,MS-O,MN+O,S_(MS,E,r2),N_(MN,E,r2),top),B([(-21.82,3.15),(-17.84,-.02),(1.8,-.02),(1.8,8.12),(-17.84,8.12),(-21.82,4.95)],W_(-21.7,8.85,.8),S_(.1,8.85,.69),N_(8,8.85,.69),(.48,.6,16.92),(.48,-.6,21.78)),
        B(-13.9-.12,-7.95+.12,-5.7-.12,13.5+.12,W_(-13.9,8.85,.76),E_(-7.95,8.85,.76),S_(-5.7,8.85,1.2),N_(13.5,8.85,1.2),(0,0,11.02))]
    west=[B(-41.1-O,-25.12+O,-9.82-O,18.68+O,W_(-41.1,4.05,.485),E_(-25.12,4.05,.485)),B(-47.8-O,-24.96,-3.28-O,12.4+O,S_(-3.28,4.05,.49),N_(12.4,4.05,.49))]
    low=[B(-25.4,-18.95+.05,8.6,11.93+O,N_(11.93,4.22,.46)),B(-25.4,-19.18+.05,-3.69-O,-.5,S_(-3.69,4.3,.42))]
    lw=B(WE-.1,9.1+.12,-10.9-.12,MS+.1,E_(9.1,6.93,.3));le=B(22.72-.12,EW+.1,-16.15-.12,MS+.1,W_(22.72,6.85,.28))
    DZ=[]
    for s,c,e in DORM:
        d=1 if s in 'WS' else -1;a,z_=sorted((e+.62*d,e+4.1*d));h=.72;q_=E_ if s in 'WE' else 0
        if s in 'WE':body=B(a-(.16 if d>0 else 0),z_+(.16 if d<0 else 0),c-h-.14,c+h+.14,S_(c-h,9.72,.75),N_(c+h,9.72,.75),thick=.14);shape=(a,z_,c-h,c+h)
        else:body=B(c-h-.14,c+h+.14,a-(.16 if d>0 else 0),z_+(.16 if d<0 else 0),W_(c-h,9.72,.75),E_(c+h,9.72,.75),thick=.14);shape=(c-h,c+h,a,z_)
        DZ.append(('dormer',shape,0,dict(bodies=[body]+core[:3],face=s)))
    par=lambda d,p,**q_:(d,dict(par=p,copeslot='stone',**q_))
    Z=tile(R,DZ+[('mid',[(-21.7,3.2),(-17.8,.1),(-1.88,.1),(-1.88,8),(-17.8,8),(-21.7,4.9)],0,dict(bodies=core)),('mid',(-13.9,-7.95,-5.7,13.5),0,dict(bodies=core)),('wing',(WW-.05,WE,-20,WN),0,dict(bodies=core[:3])),('wing',(EW,35.88,-20,11),0,dict(bodies=core)),('wing',(35.8,37,2.6,11),0,dict(bodies=core)),
        ('main',(WE,EW,MS,MN),0,dict(bodies=core)),('west',(-49,-25.12,-11,20),0,dict(bodies=west)),('hi',(-25.12,-16.86,-.6,8.75),*par(7.62,.34)),
        ('lean',(WE,9.1,-10.95,MS),0,dict(bodies=[lw])),('lean',(22.72,EW,-16.3,MS),0,dict(bodies=[le])),
        ('low',(-25.12,-18.96,8.75,12),0,dict(bodies=[low[0]])),('low',(-25.12,-19.18,-3.75,-.6),0,dict(bodies=[low[1]])),
        ('link',(-18.96,-16.44,8.7,13.8),*par(4.25,.55)),('link',(-19.2,-16.89,-5.65,-.6),*par(4.3,.5)),('link',(-5.3,-2.6,8,13.4),*par(4.25,.45)),
        ('strip',(WE,EW,MN,11.5),*par(4.35,.3)),('court',(9,EW,-15,MS),*par(4.4,.6)),('east',(35.8,48,-17,3),*par(4.5,.5))],('flat',7.55,dict(par=.27,copeslot='stone')))
    win=lambda x,z0,z1,w=1.08,bars=(2,3),**q_:W(x,w,z0,z1,**{**dict(bars=bars,frame=TRM,depth=.1,sill=STN,head=None),**q_})
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;grd=nb is None;deco=[]
        if n=='dormer':
            if nb is not None and nb['name']=='dormer':return None
            if s==z['o']['face']:o=[W(L/2,.82,8.32,9.55,bars=(1,2),frame=TRM,depth=.08,sill=False)]
            return dict(color=TRM,slot='wood',ops=o,extra=lambda f,L,o:None)
        if nb is not None and nb['name']=='dormer':return None
        if n in('mid',):return dict(color=BR if nb is not None and nb['name']=='link' else TRM,slot='brick' if nb is not None and nb['name']=='link' else 'wood',extra=lambda f,L,o:None)
        nn=max(1,round((L-.5)/2.55)) if L>1.35 else 0;X=bays(L,nn,.3) if nn else []
        low_=0 if grd else nb['deck']+nb['o'].get('par',0) if nb['o'].get('par') is not None else 9
        if n in('wing','main','flat','lean','hi'):
            if grd:o=[win(x,*A1) for x in X]
            if low_<5.15 or (nb is not None and nb['name']=='low'):o+=[win(x,*A2) for x in X] if not(nb is not None and nb['name']=='low') else [win(x,6.05,6.95,bars=(2,1)) for x in X]
        elif n=='west' and grd:
            if L>14:                                                      # a gable: tall windows, an arched one in the middle, a round-headed light above
                o=[win(x,F+.45,3.55,1.35,(3,4)) for x in bays(L,5,1.0) if abs(x-L/2)>.5]+[win(L/2,F+.45,5.3,2.1,(3,5),arch=True)]
            else:nn=max(1,round((L-.6)/3));o=[win(x,F+.45,3.3,1.35,(3,4)) for x in bays(L,nn,.4)]
        elif grd and n in('court','strip','low','link','east'):
            nn=max(1,round((L-.6)/(2.9 if n!='strip' else 2.6)));o=[win(x,F+.45,3.65 if n!='low' else 3.3,min(1.5,L-.7),(3,4)) for x in bays(L,nn,.3)] if L>1.3 else []
        if grd and n in('strip','east','wing'):                            # the lower storey, only where the ground leaves room for it
            o+=[win(x,-1.55,-.2,1.2,(3,2)) for x in (bays(L,max(1,round((L-.6)/2.7)),.3) if L>1.3 else [])]
        for u,v,sd,w,fl,grand in DOORS:
            x=(u-p0[0])*ux+(v-p0[1])*uy;off=abs((u-p0[0])*uy-(v-p0[1])*ux)
            if not grd or sd!=s or off>.3 or not w/2+.1<x<L-w/2-.1:continue
            o=[q_ for q_ in o if q_['x1']<x-w/2-.38 or q_['x0']>x+w/2+.38 or q_['z0']>fl+3.2 or q_['z1']<fl]
            o.append(W(x,w,fl+.02,fl+2.35,door=True,bars=(1,0) if w>1.3 else (0,0),frame=TRM,leaf=DR,depth=.16));deco.append((x,w,fl,grand))
        def dress(f,L,o):
            if lod:return
            t0,t1=at(f.top,0),at(f.top,L,False);a,c=f.ends;lo=max(at(f.low,0),at(f.low,L,False))
            if L>1 and not(nb is not None and nb['name']=='link') and n in('wing','main','lean') and len(f.top)==1 and abs(t0-t1)<.02 and t0>lo+.6:   # cornice in two steps
                bx(f,a,c,0,.07,t0-.52,t0-.2,TRM,'wood','b');bx(f,a,c,.07,.15,t0-.34,t0-.2,TRM,'wood','b')
            if n in('flat','hi') and grd:bx(f,a,c,0,.09,6.98,7.32,TRM,'wood','b')
            if n=='west' and L<14 and grd:bx(f,a,c,0,.07,3.62,3.82,TRM,'wood','b')
            if n in('court','strip','east','link') and grd:bx(f,a,c,0,.08,3.95,4.25,TRM,'wood','b')
            if grd:                                                       # stone course at the floor, broken at the doors
                x=a
                for g0,g1 in sorted((q_['x0'],q_['x1']) for q_ in o if q_.get('door') and q_['z0']>0)+[(c,c)]:
                    if g0-x>.05:bx(f,x,g0,0,.05,F-.26,F-.08,STN,'stone')
                    x=max(x,g1)
            for x,w,fl,grand in deco:
                if not any(q_.get('door') and abs((q_['x0']+q_['x1'])/2-x)<.01 for q_ in o):continue
                h=fl+2.35
                if grand:
                    for t in (-1,1):xx=x+t*(w/2+.22);bx(f,xx-.15,xx+.15,0,.14,fl,h+.16,TRM,'wood','d')
                    bx(f,x-w/2-.45,x+w/2+.45,0,.2,h+.165,h+.5,TRM,'wood','');y=w/2+.5
                    f.poly([(x-y,-.16,h+.505),(x+y,-.16,h+.505),(x,-.16,h+1.02)],'wood',TRM)
                    for q0,q1 in (((x+y,h+.505),(x,h+1.02)),((x,h+1.02),(x-y,h+.505))):f.poly([(q0[0],-.16,q0[1]),(q0[0],0,q0[1]),(q1[0],0,q1[1]),(q1[0],-.16,q1[1])],'wood',TRM)
                else:
                    bx(f,x-w/2-.12,x+w/2+.12,0,.05,h,h+.16,TRM,'wood');bx(f,x-w/2-.4,x+w/2+.4,0,1.0,h+.3,h+.42,TRM,'wood','b')
                lamp(f,x+w/2+(.62 if grand else .42),fl+1.75)
        return dict(color=BR,slot='brick',ops=o,extra=dress)
    BB=stand(m,Z,lod,-4.4,look,cope=STN,g=g)
    for u,v,z0,z1,w,d in ((1.95,2.3,10.6,12.75,1.9,.95),(30.5,1.9,10.6,12.9,1.95,1.05),(5.1,-8.0,8.2,12.7,.85,1.7),(27.45,-8.6,8.4,12.7,.85,1.7),(-6.0,5.0,9.9,12.7,1.7,.7)):stack(m,u,v,z0,z1,w,d,lod,pots=2,color=shade(BR,.95))
    if lod:return
    for u,v,s,w,fl,grand in DOORS:
        ux,uy,nx,ny=dict(S=(1,0,0,-1),N=(-1,0,0,1),E=(0,1,1,0),W=(0,-1,-1,0))[s];h=w/2+(.55 if grand else .3);D=1.5 if grand else 1.15;e=g(u+nx*1.2,v+ny*1.2)
        C=[(u-ux*h-nx*.08,v-uy*h-ny*.08),(u+ux*h+nx*D,v+uy*h+ny*D)];(a,c),(d_,f_)=sorted((C[0][0],C[1][0])),sorted((C[0][1],C[1][1]))
        m.box(a,c,d_,f_,e-1.2,fl-.01,'concrete',STP,'d');q0=(u-ux*h+nx*(D+.004),v-uy*h+ny*(D+.004));q1=(u+ux*h+nx*(D+.004),v+uy*h+ny*(D+.004));flight(m,q0,q1,fl-.01,e,color=STP)
    vents(m,BB,((-9.5,6),(12.5,4.2),(20,4.5),(33.5,-14.2),(-1.2,-15),(-30.5,10)))
draw.angle=A
build=turned(draw)
