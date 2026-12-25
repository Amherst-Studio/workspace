"""Clark Hall and Clark Hall Greenhouse, UMass Amherst, toa-10716. The record is named after the greenhouse only.

READ (text only, campus history pages): both built 1907 for botany, named after the college's third president; two storeys, brick, hip
 roof, a projecting centre part on the east side; the greenhouse hides most of the south ground floor; later used as studios.
MEASURED (2015 public laser scan): hip roof with eaves at 12.6 m and a level top at 16.35 m, slopes of one in two; the hip of the east
 part (meets the main roof at 15.2 m); a level recess at 12.0 m in the west slope over the entrance; a narrow roof house at 18.0 m; the
 glass roofs - west part 1.6 to 3.55 m, east part 2.65 to 4.6 m, lean-to 2.75 to 5.6 m with a ledge at 6.2 m over it; the landings at 1.6 m.
MEASURED (record): the outline, which is the eave line, and both flights of steps.
INFERRED: walls stand .55 m inside the eaves; first floor at 1.6 m over a basement; doors at the two flights, in the middle of both long walls;
 slate; louvres on the roof house and in the recess (plant for the studios).
INVENTED: number and size of windows, trim, brackets, quoins, door surrounds, downpipes, glazing bars, colours. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .91 m lower, so the seat is -.91.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_south import *

NAME='cloud_umass_south_clark';IDS=['toa-10716'];A=4.7;SEAT={'toa-10716':-.91}
G={0:[-0.78,-0.93],1:[-0.93,-1.22],2:[-1.22,-1.35],3:[-1.35,-1.19,-1.13,-1.11,-1.12,-1.09],4:[-1.09,-0.43],5:[-0.43,-0.64],6:[-0.64,-0.42],7:[-0.42,-0.04],8:[-0.04,-0.28],9:[-0.28,0.13],
   10:[0.13,0.19,0.39],11:[0.39,0.15],12:[0.15,0.11],13:[0.11,-0.12,-0.21,-0.42],14:[-0.42,-0.61,-0.72,-0.74,-0.72,-0.78],15:[-0.78,-0.78]}
BRICK='#96523f';BRICK2='#7d4335';LIME='#cbc3b1';TRIM='#e6e0cf';ROOF='#565c60';GL=('#2f3f47','#374a53','#2a3840');LEAF='#4d3a2c'
R=[(-8.5,-6.35),(9.3,-6.35),(9.3,3.0),(11.8,3.0),(11.8,14.2),(9.3,14.2),(9.3,23.6),(-8.5,23.6)];ZE=12.62;SF=12.3
WL=[(-7.95,-5.8),(8.75,-5.8),(8.75,3.55),(11.25,3.55),(11.25,13.65),(8.75,13.65),(8.75,23.05),(-7.95,23.05)]
WELL=(-7.75,-4.45,4.4,12.7);MON=(1.35,2.9,2.3,13.6)
F1,F2=(2.75,5.35),(7.35,9.95)

def quoins(f,L,a,b):
    """Alternate blocks of raised brick at the outer corners of a wall."""
    for i in range(int((11.0-1.75)/.42)):
        z=1.75+i*.42;w=.52 if i%2 else .34
        for x0,x1,s in ((0,w,a),(L-w,L,b)):
            if s and not 5.85<z<6.3 and not 5.85<z+.36<6.3:bx(f,x0,x1,0,.035,z,z+.36,BRICK2,'brick','b')

def surround(f,x,w,z0,z1):
    """Limestone door case with a small cornice."""
    for s in (-1,1):bx(f,x+s*(w/2+.24)-.22,x+s*(w/2+.24)+.22,0,.2,z0,z1,LIME,'stone','b')
    bx(f,x-w/2-.6,x+w/2+.6,0,.26,z1,z1+.42,LIME,'stone','b');bx(f,x-w/2-.78,x+w/2+.78,0,.5,z1+.42,z1+.6,LIME,'stone','b')

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,-.91);s=.5
    P={k:plane(p,ZE,k,s) for k,p in (('W',(-8.5,0)),('E',(9.3,0)),('S',(0,-6.35)),('N',(0,23.6)))}
    main=[*P.items(),('top',(0,0,16.36))];bump=[('E2',plane((11.8,0),ZE,'E',s)),('S2',plane((0,3.0),ZE,'S',s)),('N2',plane((0,14.2),ZE,'N',s)),('cut',(90,0,-20))]      # cut: the east hip ends inside the main roof
    F=envelope(Polygon(R).difference(box(WELL[0],WELL[2],WELL[1],WELL[3])),[main,bump])
    pitched(m,F,lod,ROOF);eaves(m,R,WL,lambda p:ZE,lod,TRIM,.32,'#6f7f78')
    # ---- the recess in the west slope
    u0,u1,v0,v1=WELL;pw=P['W'];zw=lambda u:pw[0]*u+pw[2];z0=12.0
    m.poly([(u0,v0,z0),(u1,v0,z0),(u1,v1,z0),(u0,v1,z0)],'roof_membrane','#8a8983')
    def back(f,L):
        q(f,0,L,z0,zw(u1),0,'#8d9294','metal_panel')
        if lod:return
        for x in (1.5,4.15,6.8):louvre(f,x,1.7,12.5,14.1)
        bx(f,0,L,-.12,.1,zw(u1)-.1,zw(u1)+.06,'#6f7f78','metal','')
    face(m,(u1,v1),(u1,v0),back)
    for v,e in ((v0,1),(v1,-1)):
        p=[(u0,v,z0),(u1,v,z0),(u1,v,zw(u1)),(u0,v,zw(u0))];m.poly(p[::-1] if e>0 else p,'metal_panel','#8d9294')
    m.poly([(u0,v0,z0),(u0,v1,z0),(u0,v1,zw(u0)),(u0,v0,zw(u0))],'metal_panel','#8d9294')
    # ---- roof house
    u0,u1,v0,v1=MON;C=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    for i in range(4):
        def fn(f,L):
            q(f,0,L,15.3,18.0,0,'#9aa09f','metal_panel')
            if lod:return
            for x in bays(L,5 if L>5 else 1):louvre(f,x,1.5 if L>5 else 1.0,16.65,17.6)
            bx(f,0,L,0,.08,17.86,18.03,'#7e8686','metal','')
        face(m,C[i],C[(i+1)%4],fn)
    m.poly([(*p,18.0) for p in C],'roof_membrane','#84847e')
    if not lod:
        for u,v in ((-1,19),(5,-1),(-3.5,1.5)):vent(m,u,v,next(p[0]*u+p[1]*v+p[2] for n,p,k in F if k.contains(Point(u,v)))-.1)
        for u,v,k in ((-.9,2.0,1),(-.9,15.9,1),(1.0,15.9,1)):m.tube((u,v,16.3),(u,v,16.75),.05,n=5,slot='metal',color=COPPER)
    # ---- walls
    n=len(WL)
    for i in range(n):
        p0,p1=WL[i],WL[(i+1)%n];L=math.dist(p0,p1);ga=along(g,p0,p1)
        south,north,west=i==0,i==6,i==7;mid=i==3;k=9 if west else 5 if south or north else 3 if L>5 else 1;X=bays(L,k,.15);ops=[];door=None
        dbl=lambda j:(1.75 if mid and j==1 else 1.45)
        for j,x in enumerate(X):
            hid=south and p0[0]+x-.9<5.2                       # behind the lean-to
            c=(west and j==4) or (mid and j==1)
            if c:door=x
            elif not hid:ops.append(W(x,dbl(j) if L>5 else 1.1,*F1,bars=(1,2),head='key',frame=TRIM,glass=GL[j%3]))
            ops.append(W(x,(2.1 if c else dbl(j)) if L>5 else 1.1,F2[0] if not c else 7.05,F2[1],bars=((3 if c else 1),2),head='key',frame=TRIM,glass=GL[(j+1)%3]))
            if not c and not hid:ops.append(W(x,1.1,.62,1.32,bars=(1,0),head=None,sill=False,frame=TRIM,glass=GL[2]))
        ops=clear(ops,p0,p1,g,.12)
        if door:ops.append(W(door,2.0,1.64,4.75,door=True,arch=False,head=None,frame=TRIM,leaf=LEAF))
        a,e=i not in (2,5),i not in (1,4)                      # outer corners at the start and the end
        def fn(f,L):
            f.ends=(0 if a else .1,L if e else L-.1)
            wall(f,L,-1.0,1.55,BRICK2,[o for o in ops if o['z1']<1.55],lod);wall(f,L,1.55,SF+.02,BRICK,[o for o in ops if o['z1']>1.55],lod)
            if lod:return
            belt(f,L,ops,1.42,1.62,.07,LIME,'stone');belt(f,L,ops,5.95,6.2,.08,LIME,'stone');belt(f,L,ops,10.95,11.15,.07,LIME,'stone')
            belt(f,L,[],11.95,SF,.1,TRIM,'wood');brackets(f,L,12.02,SF-.01,.42,TRIM,.78,.15);quoins(f,L,a,e)
            for j in range(1,k):                               # raised brick between the bays, over the upper windows
                x=L*j/k
                if L>5:bx(f,x-.3,x+.3,0,.05,6.2,10.95,BRICK2,'brick','b')
                if L>5 and not (south and p0[0]+x<5.6) and not(door and abs(x-door)<2.2):bx(f,x-.3,x+.3,0,.05,1.62,5.95,BRICK2,'brick','b')
            for x in X:
                if L>5:frame_panel(f,x,1.6,11.27,11.82,BRICK2,None,.04,.1)
            if L>5:
                for x in ((.7,) if not south else (L-.7,)):spout(f,x,max(ga(x)-.1,-.9),11.9,'#6f7f78')
            if door:
                surround(f,door,2.0,1.64,4.8);z=ga(door)
                if west:
                    bx(f,door-2.35,door+2.35,0,1.9,-.9,1.6,LIME,'concrete','b');stair(f,door,3.6,1.6,z,1.9,True,LIME)
                    for s_ in (-1,1):bx(f,door+s_*2.08-.27,door+s_*2.08+.27,1.9,4.3,-.9,.95,LIME,'concrete','b');bx(f,door+s_*2.08-.32,door+s_*2.08+.32,1.9,4.35,.95,1.05,STONE2,'stone','b')
                else:bx(f,door-2.2,door+2.2,0,1.5,-.6,1.6,LIME,'concrete','b');stair(f,door,3.4,1.6,z,1.5,False,LIME)
                for s_ in (-1,1):lamp(f,door+s_*1.75,3.9)
            if south:bx(f,1.4,13.2,0,.98,6.03,6.23,'#8d9591','metal','')
        face(m,p0,p1,fn)
    # ---- glass houses and the lean-to
    zg=lambda u,v:g(u,v)
    def gh(x0,x1,y0,y1,yr,ze,zr,n,sill,north,ends,doorat):
        k_=(zr-ze)/(yr-y0);o=.15
        for (a,c,d,e) in (((x0,y0-o,ze-o*k_),(x1,y0-o,ze-o*k_),(x1,yr,zr),(x0,yr,zr)),((x1,y1+(o if north else 0),ze-(o*k_ if north else 0)),(x0,y1+(o if north else 0),ze-(o*k_ if north else 0)),(x0,yr,zr),(x1,yr,zr))):glassroof(m,a,c,d,e,n,lod,1)
        if not lod:
            m.poly([(x0,yr-.12,zr+.09),(x1,yr-.12,zr+.09),(x1,yr+.12,zr+.09),(x0,yr+.12,zr+.09)],'metal',BAR)
            for a,c in (((x0,yr-.12),(x1,yr-.12)),((x1,yr+.12),(x0,yr+.12))):face(m,a,c,lambda f,L:q(f,0,L,zr-.06,zr+.09,0,BAR,'metal'))
        face(m,(x0,y0),(x1,y0),lambda f,L:glasswall(f,L,-1.3,sill,lambda x:ze,n,lod))
        if north:face(m,(north[1],y1),(north[0],y1),lambda f,L:glasswall(f,L,-1.3,sill,lambda x:ze,max(4,round(n*(north[1]-north[0])/(x1-x0))),lod))
        tp=lambda x:ze+(zr-ze)*(1-abs(x-(yr-y0))/(yr-y0 if x<yr-y0 else y1-yr))
        L_=y1-y0;mid_=yr-y0
        for e,(a,c) in zip('WE',(((x0,y1),(x0,y0)),((x1,y0),(x1,y1)))):
            if e in ends:
                t=(lambda x:tp(y1-y0-x)) if e=='W' else tp
                face(m,a,c,lambda f,L:glasswall(f,L,-1.3,sill,t,10,lod,door=L/2 if e==doorat else None,g=max(zg(a[0],yr),-.5)))
    gh(-16.05,-8.75,-20.6,-12.02,-16.4,1.62,3.55,12,.5,(-16.05,-8.75),'W','W')
    gh(-8.75,13.2,-20.62,-12.0,-16.4,2.68,4.62,36,.75,(5.1,13.2),'WE','E')
    za,zb,vb=2.72,5.6,-5.82
    glassroof(m,(-8.1,-12.0,za),(5.1,-12.0,za),(5.1,vb,zb),(-8.1,vb,zb),22,lod,0)
    face(m,(5.1,-12.0),(5.1,vb),lambda f,L:glasswall(f,L,-1.2,.85,lambda x:za+(zb-za)*x/L,7,lod,door=L*.62,g=zg(5.1,-9)))
    face(m,(-8.1,vb),(-8.1,-12.0),lambda f,L:glasswall(f,L,-1.2,.75,lambda x:zb-(zb-za)*x/L,7,lod))
draw.angle=A
build=turned(draw)
