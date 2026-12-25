"""Butterfield House, UMass Amherst, toa-10697.

READ (text only): built 1940-41, architect Louis Warren Ross, Georgian Revival, brick, on the upper slope of the hill. The sister hall
 Lewis House is described with a slate gambrel roof and hipped attic dormers; the scan shows the same here.
MEASURED (2015 public laser scan): gambrel roofs on every part - centre eave 11.7, break 15.85, ridge 16.6 m; cross wings 9.25, 12.65
 and 13.55 m; end wings 9.0, 12.8 and 13.6 m; the eight east dormers and the long dormer on the west, each wing dormer at its own place;
 four end chimneys to 18.5 m and the 16.9 m wall between each pair; the vent house at 18.3 m; the 14.0 m caps on the end gables; the
 west terrace at 3.4 m with a 6.65 m room on it; the two turning stairs down from the terrace; the 6.9 m entrance porch on the east.
MEASURED (record): the outline. The east side stands about 2 m higher than the west.
INFERRED: three storeys and attic in the centre, two in the wings, over a basement that is open to the west; windows line up with dormers.
INVENTED: window sizes and panes, porch columns, doors, terrace rail, trim and colours. No photograph was seen.
SEAT: the model keeps the heights of the scan. The ground file (raised .73) reads 1.85 m lower than the scan, so the seat is -1.12.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_outer import *

NAME='cloud_umass_outer_butterfield';IDS=['toa-10697'];A=-2.5
SEAT={'toa-10697':-1.12}
BRICK='#96513f';BRICK2='#84463a';LIME='#d2cabb';TRIM='#eae6db';ROOF='#4d5459';ROOF2='#596066';GL=('#2c3b44','#34464f');FOOT=-1.3
G={0:[-1.82,-1.97],1:[-1.97,-1.96,-1.97],2:[-1.97,-1.51],3:[-1.51,-1.02],4:[-1.02,-.24,-.01],5:[-.01,-.01],6:[-.01,.05],7:[.05,.06,.1,.12,.1,.12,.18,.09,.11],8:[.11,.11],9:[.11,.01],10:[.01,-.11,-1.72],
   11:[-1.72,-1.78],12:[-1.78,-2.08],13:[-2.08,-2.07,-1.98],14:[-1.98,-1.87],15:[-1.87,-1.82,-1.79,-1.78,-1.82]}
#       ridge line, half width, eave, half width and height at the break, ridge
CEN=(2.95,6.55,11.7,3.0,15.85,16.6);WING=(15.85,5.25,9.25,2.4,12.65,13.55);END=(2.9,6.2,9.0,2.8,12.8,13.6)
UW,UE,VI,VO,EW,EE,VE,VC=-12.5,9.35,10.85,20.9,-3.05,8.8,29.5,11.5   # wall lines
TU,SU=-9.35,-6.1                                               # terrace edge, room on the terrace

def surf(P,y):
    """Roof height at distance y from the ridge line."""
    _,hw,ze,hb,zb,zr=P;y=abs(y);return zr-(zr-zb)*y/hb if y<hb else zb-(zb-ze)*(y-hb)/(hw-hb)

def gambrel(m,P,axis,a,b,lod,rake=(0,0)):
    """Gambrel roof with its ridge along axis from a to b. rake: 1 = a finished rake at that end."""
    c,hw,ze,hb,zb,zr=P;f=Mesh();N=[(-hw,ze),(-hb,zb),(0,zr),(hb,zb),(hw,ze)]
    for i,((y0,z0),(y1,z1)) in enumerate(zip(N,N[1:])):f.poly([(a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1)],'roof_slate',ROOF if i in(0,3) else ROOF2)
    for s in (-1,1):
        p=[(a,s*hw,ze-.3),(b,s*hw,ze-.3),(b,s*hw,ze),(a,s*hw,ze)];f.poly(p if s<0 else p[::-1],'wood',TRIM)
        if not lod:p=[(a,s*hw,ze-.3),(b,s*hw,ze-.3),(b,s*(hw-.4),ze-.3),(a,s*(hw-.4),ze-.3)];f.poly(p[::-1] if s<0 else p,'wood',TRIM)
    for e,x,s in ((rake[0],a,-1),(rake[1],b,1)):
        if not e:continue
        for (y0,z0),(y1,z1) in zip(N,N[1:]):
            p=[(x,y0,z0-.28),(x,y1,z1-.28),(x,y1,z1),(x,y0,z0)];f.poly(p if s>0 else p[::-1],'wood',TRIM)
            if not lod:p=[(x,y0,z0-.28),(x,y1,z1-.28),(x-s*.3,y1,z1-.28),(x-s*.3,y0,z0-.28)];f.poly(p[::-1] if s>0 else p,'wood',TRIM)
    if not lod:f.tube((a+.03,0,zr+.01),(b-.03,0,zr+.01),.07,n=6,slot='metal',color=COPPER)
    if axis=='u':m.add(f,at=(0,c,0))
    else:m.add(f,yaw=math.pi/2,at=(c,0,0))

def gable(f,P,x0,z0,wh,clip=(-1e3,1e3),color=BRICK):
    """Brick under the roof line in a wall frame; x0: the ridge line's place on the wall."""
    N=[(-wh,z0),(wh,z0),(wh,surf(P,wh)-.06),(P[3],P[4]-.06),(0,P[5]-.06),(-P[3],P[4]-.06),(-wh,surf(P,wh)-.06)]
    for p in parts(Polygon([(x0+y,z) for y,z in N]).intersection(box(clip[0],0,clip[1],99))):
        f.poly([(x,0,z) for x,z in list(S.geometry.polygon.orient(p).exterior.coords)[:-1]],'brick',color)

def pane(f,x,w,z0,z1,lod,d=.0,bars=(1,1),glass=GL[1]):
    """Sash window laid on a wall face."""
    if lod:q(f,x-w/2,x+w/2,z0,z1,d+.03,glass,'glass');return
    q(f,x-w/2,x+w/2,z0,z1,d+.012,glass,'glass')
    for a,b,c,e in ((x-w/2-.08,x-w/2+.03,z0,z1),(x+w/2-.03,x+w/2+.08,z0,z1),(x-w/2-.08,x+w/2+.08,z1-.03,z1+.1),(x-w/2-.12,x+w/2+.12,z0-.1,z0)):bx(f,a,b,d,d+.06,c,e,TRIM,'wood')
    for i in range(1,bars[0]+1):t=x-w/2+w*i/(bars[0]+1);q(f,t-.02,t+.02,z0,z1-.03,d+.03,TRIM,'wood')
    for i in range(1,bars[1]+1):t=z0+(z1-z0)*i/(bars[1]+1);q(f,x-w/2+.03,x+w/2-.03,t-.02,t+.02,d+.036,TRIM,'wood')

def dormer(f,x,w,yf,zt,rise,P,wall,lod,n=1,shed=False):
    """Dormer in a wall frame. yf: its front, metres behind the wall face; wall: distance of the wall from the ridge line."""
    y_=lambda z:wall-P[3]-(P[4]-z)*(P[1]-P[3])/(P[4]-P[2])       # depth at which the steep slope reaches z
    zs=lambda y:P[4]-(y_(P[4])-y)*(P[4]-P[2])/(P[1]-P[3]);a,b=x-w/2,x+w/2;zf=zs(yf);yb=y_(zt)
    f.poly([(a,yf,zf-.05),(b,yf,zf-.05),(b,yf,zt),(a,yf,zt)],'wood',TRIM)
    f.poly([(a,yb,zt),(a,yf,zf),(a,yf,zt)],'roof_slate',ROOF2);f.poly([(b,yf,zf),(b,yb,zt),(b,yf,zt)],'roof_slate',ROOF2)
    a-=.14;b+=.14;yo=yf-.16;yq=y_(zt+rise)
    if shed:
        f.poly([(a,yo,zt),(b,yo,zt),(b,yq,zt+rise),(a,yq,zt+rise)],'roof_seam','#6d7577')
        for t,s in ((a,1),(b,-1)):p=[(t,yo,zt),(t,yq,zt+rise),(t,yb,zt)];f.poly(p if s>0 else p[::-1],'wood',TRIM)
    else:
        h=min(w/2+.14,1.0);r0,r1=x-(w/2+.14-h),x+(w/2+.14-h);R0,R1=(r0,yo+h*.8,zt+rise),(r1,yo+h*.8,zt+rise)
        f.poly([(a,yo,zt),(b,yo,zt),R1]+([R0] if r1-r0>.02 else []),'roof_slate',ROOF2)
        f.poly([(a,yb,zt),(a,yo,zt),R0,(r0,yq,zt+rise)],'roof_slate',ROOF2);f.poly([(b,yo,zt),(b,yb,zt),(r1,yq,zt+rise),R1],'roof_slate',ROOF2)
        if r1-r0>.02:f.poly([R0,R1,(r1,yq,zt+rise),(r0,yq,zt+rise)],'roof_slate',ROOF2)
    if not lod:
        f.poly([(a,yo,zt-.14),(b,yo,zt-.14),(b,yo,zt),(a,yo,zt)],'wood',TRIM);f.poly([(a,yf,zt-.14),(b,yf,zt-.14),(b,yo,zt-.14),(a,yo,zt-.14)],'wood',TRIM)
        for t,s in ((a,1),(b,-1)):p=[(t,yb,zt-.14),(t,yo,zt-.14),(t,yo,zt),(t,yb,zt)];f.poly(p if s>0 else p[::-1],'wood',TRIM)
    for t in bays(w,n):pane(f,x-w/2+t,min(.95,w/n-.4),zf+.22,zt-.24,lod,-yf)

BASE,F1,F2,F3=(.75,2.25),(4.15,6.0),(6.95,8.6),(9.5,11.05)
def win(xs,floors,w=1.05):
    return [W(x,w,z0,z1,bars=(2,2) if z1-z0>1.55 else (2,1),head='key' if z0>3 and z0<9 else None,frame=TRIM,glass=GL[k%2]) for k,(z0,z1) in enumerate(floors) for x in xs]

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,SEAT['toa-10697']-.73)
    def side(p0,p1,top,ops,extra=None,lo=FOOT,band=True):
        L=math.dist(p0,p1);ops=clear(ops,p0,p1,g,.3) if lo==FOOT else ops
        def fn(f,L):
            wall(f,L,lo,top,BRICK,ops,lod)
            if not lod and band:
                for z0,z1,d in ((3.2,3.42,.05),):               # stone course at the first floor
                    t=0
                    if lo>z0:continue
                    for x0,x1 in sorted((o['x0'],o['x1']) for o in ops if o['z0']<z1 and o['z1']>z0)+[(L,L)]:
                        if x0-t>.05:bx(f,t,x0,0,d,z0,z1,LIME,'stone','b')
                        t=max(t,x1)
            if extra:extra(f,L)
        face(m,p0,p1,fn)
    DE=[7.6,5.3,3.2,1.0,-1.0,-3.4,-5.4,-7.8]                    # east dormers, as scanned
    # ---- centre, east front with the porch
    X=sorted([v+VC for v in DE]+[1.35,2*VC-1.35]);door=VC+.1
    def east(f,L):
        for v in DE:dormer(f,v+VC,1.45,.95,14.25,.35,CEN,UE-CEN[0],lod)
        c=door;F=2.42                                           # porch, 6.9 m high in the scan
        bx(f,c-1.75,c+1.75,0,1.75,1.0,F,LIME,'stone','bd')
        for k in range(2):bx(f,c-1.75,c+1.75,1.75+k*.32,2.07+k*.32,1.0,F-(k+1)*.15,LIME,'stone','bd')
        bx(f,c-1.75,c+1.75,0,1.7,6.2,6.75,TRIM,'wood','b' if not lod else 'bd');bx(f,c-1.9,c+1.9,0,1.85,6.75,6.9,TRIM,'wood','b')
        for s in (-1,1):
            if lod:bx(f,c+s*1.42-.18,c+s*1.42+.18,1.2,1.56,F,6.2,TRIM,'stone','bdu')
            else:
                column(f,c+s*1.42,1.38,F,6.2,.21,12,TRIM);bx(f,c+s*1.42-.2,c+s*1.42+.2,0,.12,F,6.2,TRIM,'wood','b');lamp(f,c+s*1.02,4.6)
        if not lod:bx(f,c-1.0,c-.72,0,.1,F,5.35,TRIM,'wood','b');bx(f,c+.72,c+1.0,0,.1,F,5.35,TRIM,'wood','b');bx(f,c-1.1,c+1.1,0,.2,5.35,5.65,TRIM,'wood','b')
    ops=win([x for x in X if abs(x-door)>1.6],(F1,F2,F3))+win([x for x in X if abs(x-door)<1.6],((7.1,8.6),F3))+[W(door,1.4,2.42,5.3,door=True,frame=TRIM,leaf='#2f4a3c',head=None)]
    side((UE,-VC),(UE,VC),11.45,ops,east)
    # ---- centre, west: over the terrace and its room
    def west(f,L):
        dormer(f,VC,12.6,.3,14.35,.62,CEN,CEN[0]+3.4,lod,8,True)
        for v in (8.45,-8.4):dormer(f,VC-v,1.45,.3,14.2,.35,CEN,CEN[0]+3.4,lod)
    side((-3.4,VC),(-3.4,-VC),11.45,win([VC-v for v in (8.45,-8.4)],((3.75,5.9),F2,F3))+win([VC-v for v in (5.6,3.4,1.15,-1.15,-3.4,-5.6)],((7.15,8.7),F3)),west,lo=3.3)
    gambrel(m,CEN,'v',-VC-.02,VC+.02,lod)
    for s in (-1,1):                                            # end walls of the centre, chimneys and the wall between them
        V=VC*s;p0,p1=((-3.4,V),(UE,V)) if s<0 else ((UE,V),(-3.4,V));x0=abs(CEN[0]-p0[0])
        def end(f,L):
            gable(f,CEN,x0,9.4,6.35,color=BRICK)
            for c in (.4,5.4):
                x=abs(c-p0[0]);bx(f,x-.88,x+.88,-1.6,.03,12.6,18.1,BRICK2,'brick','d')
                if lod:continue
                bx(f,x-1.0,x+1.0,-1.72,.15,17.45,17.65,LIME,'stone','');bx(f,x-.98,x+.98,-1.7,.13,18.1,18.24,LIME,'stone','')
                for t in (-.4,.4):f.tube((x+t,.78,18.24),(x+t,.78,18.55),.17,.14,8,'brick','#9c5a44')
            x=abs(2.9-p0[0]);bx(f,x-1.62,x+1.62,-.5,.028,14.9,16.8,BRICK2,'brick','d');bx(f,x-1.62,x+1.62,-.56,.09,16.8,16.92,LIME,'stone','')
        face(m,p0,p1,end)
    m.box(.95,1.85,-1.1,1.3,15.9,18.2,'metal_panel','#9aa09f','du');m.box(.87,1.93,-1.18,1.38,18.2,18.32,'metal',DARK,'')
    if not lod:face(m,(1.85,-1.1),(1.85,1.3),lambda f,L:louvre(f,L/2,1.8,17.0,18.0));face(m,(.95,1.3),(.95,-1.1),lambda f,L:louvre(f,L/2,1.8,16.9,18.0))
    # ---- cross wings and end wings, north and south
    for s in (-1,1):
        c=WING[0]*s;P=(c,)+WING[1:];run=lambda a,b_:(a,b_) if s<0 else (b_,a)       # keeps the outside on the right
        gambrel(m,P,'u',UW-.15,UE+.15,lod,(1,1));gambrel(m,END,'v',*sorted((s*15.85,s*(VE-.02))),lod)
        def G2(xc,clip=(-1e3,1e3)):
            def fn(f,L):
                gable(f,P,xc,9.0,5.02,clip)
                for t in (-1.3,1.3):pane(f,xc+t,.95,9.95,11.35,lod,.0,(2,1))
                if not lod:
                    o=[(xc+.42*math.cos(k*math.pi/6),12.55+.42*math.sin(k*math.pi/6)) for k in range(12)];i_=[(xc+.3*math.cos(k*math.pi/6),12.55+.3*math.sin(k*math.pi/6)) for k in range(12)]
                    f.poly([(x,-.02,z) for x,z in i_],'glass',GL[0])
                    for k in range(12):j=(k+1)%12;f.poly([(o[k][0],-.05,o[k][1]),(o[j][0],-.05,o[j][1]),(i_[j][0],-.05,i_[j][1]),(i_[k][0],-.05,i_[k][1])],'stone',LIME)
            return fn
        three=lambda L,a=1.75:[a,L/2,L-a]
        # east gable of the cross wing, in one plane with the centre
        p=run((UE,s*VO),(UE,s*VC));L=VO-VC;side(*p,9.0,win([s_ for s_ in ((1.7,4.7,7.7) if s<0 else (L-7.7,L-4.7,L-1.7))],(F1,F2)),G2(VO-WING[0] if s<0 else L-(VO-WING[0]),(0,L)))
        # west gable
        p=run((UW,s*VI),(UW,s*VO));L=VO-VI;side(*p,9.0,win(three(L),(BASE,F1,F2)),G2(WING[0]-VI if s<0 else VO-WING[0]))
        # outer long wall, with two dormers
        p=run((UW,s*VO),(EW,s*VO));L=EW-UW;X_=lambda u:u-UW if s<0 else EW-u
        side(*p,9.0,win([X_(u) for u in (-10.75,-7.7,-4.8)],(BASE,F1,F2)),lambda f,L:[dormer(f,X_(u),w,.25,11.6,.35,P,VO-WING[0],lod,n) for u,w,n in ((-10.3,1.4,1),(-4.8,1.9,2))])
        # inner wall: down to the ground beyond the terrace, above the terrace deck next to the centre
        p=((TU,s*VI),(UW,s*VI)) if s<0 else ((UW,s*VI),(TU,s*VI));side(*p,9.0,win([TU-UW-1.55 if s>0 else 1.55],(BASE,F1,F2)))
        p=((-3.4,s*VI),(TU,s*VI)) if s<0 else ((TU,s*VI),(-3.4,s*VI));X3=lambda u:-3.4-u if s<0 else u-TU
        side(*p,9.0,win([X3(-7.7)],((3.75,5.9),F2))+win([X3(-5.2)],((3.75,5.9),F2)),lambda f,L:dormer(f,X3(-5.95),3.3,.25,11.6,.35,P,WING[0]-VI,lod,3),lo=3.3)
        # end wing: west, end and east walls
        p=run((EW,s*VO),(EW,s*VE));L=VE-VO;X_=lambda v:v-VO if s<0 else VE-v
        side(*p,8.8,win([X_(v) for v in (22.4,25.2,28.0)],(BASE,F1,F2)),lambda f,L:[dormer(f,X_(v),1.5,.25,11.5,.35,END,END[0]-EW,lod) for v in (22.35,26.05)])
        p=run((EE,s*VE),(EE,s*VO));X_=lambda v:VE-v if s<0 else v-VO
        side(*p,8.8,win([X_(v) for v in (22.4,25.2,28.0)],(F1,F2)),lambda f,L:[dormer(f,X_(v),1.4,.25,11.5,.35,END,EE-END[0],lod) for v in (23.1,26.1)])
        p=run((EW,s*VE),(EE,s*VE));xc=END[0]-EW if s<0 else EE-END[0]
        def cap(f,L):
            gable(f,END,xc,8.8,5.88)
            bx(f,xc-2.85,xc+2.85,-.9,.03,12.0,13.88,BRICK2,'brick','d');bx(f,xc-2.95,xc+2.95,-.98,.12,13.88,14.02,LIME,'stone','')
            for t in (-1.7,1.7):pane(f,xc+t,.95,9.75,11.3,lod,0,(2,1))
        side(*p,8.8,win([1.6,4.5,L_-4.5,L_-1.6] if (L_:=EE-EW) else [],(BASE,F1,F2)),cap)
        p=run((EE,s*VO),(UE,s*VO));side(*p,9.0,[])              # the short step beside the end wing
    # ---- terrace, the room on it and its stairs
    ops=[W(x,1.3,.7,2.45,bars=(2,1),head=None,frame=TRIM,glass=GL[0]) for x in (4.6,7.2,14.3,16.9)]+[W(VI,2.2,.14,2.6,door=True,frame=TRIM,leaf='#2f4a3c',head=None)]
    def terr(f,L):
        bx(f,0,L,0,.12,3.2,3.44,LIME,'stone','b')
        for s,x in ((-1,VI-9.2),(1,VI+9.2)):                    # straight flight to a landing, then a turn towards the middle
            n=13
            if lod:
                bx(f,x-.75,x+.75,0,1.85,-1,2.8,LIME,'stone','bd');bx(f,x-.75,x+.75,1.85,3.7,-1,1.7,LIME,'stone','bd');bx(f,x-.75,x+.75,3.7,5.0,-1,1.1,LIME,'stone','bd');continue
            for k in range(n):bx(f,x-.6,x+.6,k*.285,(k+1)*.285,-1,3.42-(k+1)*.177,LIME if k%2 else shade(LIME,.94),'concrete','bd')
            bx(f,x-.6,x+.6,3.705,5.0,-1,1.1,LIME,'concrete','bd')
            for k in range(6):
                a=x-s*(.6+k*.3);c=a-s*.3;bx(f,min(a,c),max(a,c),3.705,5.0,-1,1.1-(k+1)*.17,LIME if k%2 else shade(LIME,.94),'concrete','bd')
            for e in (-1,1):                                    # brick side walls following the flight
                a,c=sorted((x+e*.6,x+e*.78))
                for y0,y1,z in ((0,1.25,3.42),(1.25,2.5,2.7),(2.5,3.705,1.95)):bx(f,a,c,y0,y1,-1,z,BRICK2,'brick','bdu');bx(f,a,c,y0,y1,z,z+.1,LIME,'stone','bd')
                f.tube((x+e*.68,-.05,4.35),(x+e*.68,-3.7,2.05),.03,n=5,slot='metal',color=IRON,caps=False)
    side((TU,VI),(TU,-VI),3.2,ops,terr,band=False)
    deck=box(TU,-VI,-3.4,VI);room=box(SU,-6.85,-3.4,6.8);flat(m,deck.difference(room),3.43,'concrete','#b8b2a6')
    if not lod:
        for v0,v1 in ((-VI+.1,-10.0),(-8.4,8.4),(10.0,VI-.1)):
            for z in (3.75,4.4):m.tube((TU+.15,v0,z),(TU+.15,v1,z),.025,n=5,slot='metal',color=IRON,caps=False)
            for t in range(max(2,round((v1-v0)/1.5))+1):v=v0+(v1-v0)*t/max(2,round((v1-v0)/1.5));m.tube((TU+.15,v,3.42),(TU+.15,v,4.42),.028,n=5,slot='metal',color=IRON,caps=False)
    fr=[W(x,1.5,3.5,5.95,bars=(2,3),head=None,frame=TRIM,glass=GL[1],sill=False) for x in bays(13.65,5)]
    side((SU,6.8),(SU,-6.85),7.0,fr,lambda f,L:None if lod else bx(f,0,L,0,.14,6.45,6.7,TRIM,'wood','b'),lo=3.4)
    side((-3.4,6.8),(SU,6.8),7.0,[W(1.35,1.05,3.5,5.7,door=True,frame=TRIM,leaf='#2f4a3c',head=None)],lo=3.4);side((SU,-6.85),(-3.4,-6.85),7.0,[W(1.35,1.05,3.5,5.7,door=True,frame=TRIM,leaf='#2f4a3c',head=None)],lo=3.4)
    if lod:flat(m,room,6.75,'roof_membrane',MEMB)
    else:
        rim=room.difference(box(SU+.3,-6.55,-3.4,6.5));flat(m,rim,7.0,'stone',LIME);flat(m,room.difference(rim),6.65,'roof_membrane',MEMB)
        for a,c in (((SU+.3,-6.55),(SU+.3,6.5)),((-3.4,-6.55),(SU+.3,-6.55)),((SU+.3,6.5),(-3.4,6.5))):m.poly([(*a,6.65),(*c,6.65),(*c,7.0),(*a,7.0)],'brick',BRICK2)
draw.angle=A
build=turned(draw)
