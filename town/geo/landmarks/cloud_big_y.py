"""Big Y plaza, University Drive, Amherst (toa-16870): the supermarket and the south shops.
Every main feature with its source: records/facts/amherst-big-y.json. u,v: +u is the front (to the car park), +v north.

MEASURED  laser scan of 2024: main roof 6.5 at the long edges and 6.3 in the middle; raised rear part 7.75; south block 5.7; brown sloped
          strip 6.4 to 4.75 and flat strip 4.7 along the front; two gabled portals (shoulders 7.1, eaves 8.5, ridge 9.75); end pavilion
          roof 5.8 behind a 7.15 parapet; dock houses 5.2 / 4.5 and 5.35; roof units; ground 0 in front, about -1 at the back.
SEEN      aerials of 2025: white membrane on the supermarket, dark on the south block, pale metal dock houses, fans on the condensers.
READ      rebuilt 1998; Big Y and smaller tenants.
INFERRED  Big Y is the part north of v=-31.2 (by size); shop wall 2.6 to 4 m behind the roof edge, under a covered walk.
OPEN      boards without a known shop have the colour of the wall and no letters.
GUESSED   wall colours and materials, windows, doors, posts, lamps; which portal bears the name. No picture of the front was found.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign
NAME='cloud_big_y';IDS=['toa-16870'];A=-4.75

CR='#cfc3ab';BLK='#a99c88';SIDE='#b7ab97';WHT='#e3dfd4';BRN='#6b564e';MEM='#dcdbd5';TAR='#3f434a';FLAT='#57534e';PALE='#c3c6c3'
GLS='#33413f';STL='#9a9e9d';DK='#3b3d3e';UNIT='#a3a6a1';FOOT=-2.6;FF=-1.6

def gz(u,v):                                          # ground, from the scan
    if u>22:return .05
    if v<-75 and u>-5:return .2
    if v<-30:return -.7
    if u<-26 and v>40:return -1.05-1.05*min(1,(v-40)/20)
    return -1.05
def glass(c,w,z0,z1,n=2,h=0,**k):return W(c,w,z0,z1,bars=(n-1,h),head=None,sill=False,frame=STL,glass=GLS,depth=.12,**k)
def doors(c,g,w=2.0):return W(c,w,g+.02,g+2.55,bars=(1,0),head=None,sill=False,frame=STL,glass=GLS,depth=.25)
def edge(m,p0,p1,top,color,lod,ops=(),slot='block',foot=FOOT,base=True,cope=WHT,extra=None):
    """One wall with its openings, base course and metal edge."""
    def fn(f,L):
        O=ops(L) if callable(ops) else list(ops);wall(f,L,foot,top,color,O,lod,slot)
        if lod:return
        if base:
            g=max(gz(*p0),gz(*p1));t=0
            for a,b in [*sorted((o['x0'],o['x1']) for o in O if o['z0']<g+.75),(L,L)]:
                if a-t>.05:bx(f,t,a,0,.042,foot,g+.75,BLK,'block','bd')
                t=max(t,b)
        if cope:bx(f,0,L,0,.05,top-.2,top,cope,'metal','b')
        if extra:extra(f,L)
    face(m,p0,p1,fn)
def flat(m,P,z,color=MEM,slot='roof_membrane'):m.poly([(u,v,z(u,v) if callable(z) else z) for u,v in P],slot,color)
def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def pu(m,u,P,color,slot='stucco',s=1):                # upright face in a plane of constant u; P=[(v,z)] seen from +u
    Q=[(u,v,z) for v,z in P];m.poly(Q if s>0 else Q[::-1],slot,color)
def pv(m,v,P,color,slot='stucco',s=-1):               # upright face in a plane of constant v; P=[(u,z)] seen from -v
    Q=[(u,v,z) for u,z in P];m.poly(Q if s<0 else Q[::-1],slot,color)
def box2(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def back(f,x,z,dock=False):
    """A steel door, or a dock door with its rubber frame."""
    if dock:
        q(f,x-1.3,x+1.3,z+.1,z+2.9,.03,'#b9bab3','metal_panel')
        for s in (-1,1):bx(f,x+s*1.5-.2,x+s*1.5+.2,0,.3,z-.2,z+2.9,'#2a2c2b','metal','bd')
        bx(f,x-1.7,x+1.7,0,.3,z+2.9,z+3.3,'#2a2c2b','metal','b')
    else:
        bx(f,x-.6,x+.6,0,.05,z,z+2.22,'#6f7371','metal','bd');q(f,x-.5,x+.5,z+.04,z+2.12,.06,'#9b9d97','metal');lamp(f,x,z+2.55)

# ------------------------------------------------------------ roofs
def roofs(m,lod):
    zw=lambda u,v:6.3+.2*(-u/31.9);ze=lambda u,v:6.3+.2*(u/24.7)
    flat(m,[(-31.7,-31.2),(0,-31.2),(0,-3),(-22,-3),(-31.7,-3)],zw)
    flat(m,rect(-22,0,-3,36.5),zw)
    flat(m,[(-31.8,36.5),(-22,36.5),(0,36.5),(0,60.4),(-26.1,60.4),(-31.9,51)],zw)
    flat(m,[(0,-31.2),(24.7,-31.2),(24.7,-21.7),(23.4,-21.7),(23.4,-8.7),(24.7,-8.7),(24.7,38.8),(23.4,38.8),(23.4,51.9),(24.7,51.9),(24.7,60.4),(0,60.4)],ze)
    flat(m,[(-33.4,-3),(-22,-3),(-22,36.5),(-31.8,36.5),(-31.7,9.1),(-33.4,9.1)],7.75)
    for p,q_ in (((-31.8,36.5),(-31.7,9.1)),((-31.7,-3),(-22,-3)),((-22,-3),(-22,36.5)),((-22,36.5),(-31.8,36.5))):
        edge(m,p,q_,7.8,'#c9cac5',lod,slot='metal_panel',foot=6.3,base=False)
    flat(m,[(-4.1,-77),(22.7,-77.3),(22.7,-54),(24.7,-54),(24.7,-31.2),(-4.1,-31.2)],5.7,TAR)

# ------------------------------------------------------------ walls of the sides and back
def shell(m,lod):
    def doors_at(*X,z=-1.0):return lambda f,L:[back(f,x,z) for x in X]
    edge(m,(24.7,60.4),(-26.1,60.4),6.55,SIDE,lod,extra=doors_at(14,36))
    edge(m,(-26.1,60.4),(-31.9,51),6.55,SIDE,lod,extra=doors_at(5.5,z=-1.9))
    edge(m,(-31.9,51),(-31.9,42.8),6.55,SIDE,lod)
    edge(m,(-31.9,42.8),(-31.85,36.5),6.55,SIDE,lod,foot=4.45,base=False)
    edge(m,(-31.85,36.5),(-31.85,31.5),6.5,SIDE,lod,foot=4.45,base=False)
    edge(m,(-31.85,31.5),(-31.9,23.8),6.5,SIDE,lod,foot=5.15,base=False,cope=None)
    edge(m,(-31.9,23.8),(-31.8,22.8),6.5,SIDE,lod,cope=None)
    edge(m,(-31.8,22.8),(-31.7,9.1),6.5,SIDE,lod,cope=None,extra=doors_at(8))
    for p,q_ in (((-31.7,9.1),(-33.4,9.1)),((-33.4,9.1),(-33.4,-3)),((-33.4,-3),(-31.7,-3))):
        edge(m,p,q_,6.45,SIDE,lod,cope=None,extra=doors_at(3) if p[0]==-33.4 and q_[0]==-33.4 else None)
        edge(m,p,q_,7.8,'#c9cac5',lod,slot='metal_panel',foot=6.45,base=False)
    edge(m,(-31.7,-3),(-31.7,-12.9),6.55,SIDE,lod,extra=doors_at(5))
    edge(m,(-31.7,-12.9),(-31.6,-23.8),6.55,SIDE,lod,foot=5.3,base=False)
    edge(m,(-31.6,-23.8),(-31.6,-31.2),6.55,SIDE,lod)
    edge(m,(-31.6,-31.2),(-4.1,-31.2),6.55,SIDE,lod,extra=doors_at(6,19))
    edge(m,(-4.1,-31.2),(24.7,-31.2),6.55,SIDE,lod,foot=5.7,base=False)
    edge(m,(-4.1,-31.2),(-4.1,-77),5.75,SIDE,lod,extra=doors_at(8,17,28,39,z=-.7))
    edge(m,(-4.1,-77),(22.7,-77.3),5.75,SIDE,lod,extra=doors_at(9,z=.2))

# ------------------------------------------------------------ dock houses
def docks(m,lod):
    def house(P,i0,z,doors_,skip_last=True):
        for i in range(len(P)-1):
            def ext(f,L,i=i):
                if i==i0:
                    for k in doors_:back(f,L*k,.1,True)
            edge(m,P[i],P[i+1],z(i)+.05,PALE,lod,slot='metal_panel',base=False,extra=ext)
    house([(-31.9,42.8),(-37.6,42.8),(-37.6,31.5),(-39.4,31.5),(-39.4,26.8),(-33.3,23.8),(-31.9,23.8)],4,lambda i:4.5 if i<2 else 5.2,(.5,))
    flat(m,rect(-37.6,-31.85,31.5,42.8),4.5,PALE,'roof_seam')
    flat(m,[(-39.4,26.8),(-33.3,23.8),(-31.9,23.8),(-31.85,31.5),(-39.4,31.5)],5.2,PALE,'roof_seam')
    pv(m,31.5,box2(-37.6,-31.85,4.45,5.25),PALE,'metal_panel',1)
    P=[(-31.7,-12.9),(-39.9,-12.9),(-42.6,-18.9),(-31.6,-23.8)]
    house(P,2,lambda i:5.35,(.3,.7))
    flat(m,P,5.35,PALE,'roof_seam')

# ------------------------------------------------------------ front: covered walk and shop fronts
def walk(m,v0,v1,zt,uf,lod,zr):
    flat(m,[(24.7,v0),(26.3,v0),(26.3,v1),(24.7,v1)],lambda u,v:zt if u<25 else 4.75,BRN,'roof_asphalt')
    pu(m,26.3,box2(v0,v1,4.7,4.75),WHT,'metal')
    flat(m,rect(26.3,uf,v0,v1),4.7,FLAT)
    pu(m,uf,box2(v0,v1,3.9,4.7),CR)
    m.poly([(u,v,3.9) for u,v in rect(24.0,uf,v0,v1)][::-1],'paint',WHT)
    if zt>zr:pu(m,24.7,box2(v0,v1,zr,zt),WHT,'metal',-1)                 # the step between the main roof edge and the strip
    else:pu(m,24.7,box2(v0,v1,zt,6.5),WHT,'metal')
    if lod:return
    for z0,z1 in ((3.9,4.02),(4.62,4.72)):m.box(uf,uf+.05,v0,v1,z0,z1,'metal',WHT,'l')
    n=max(1,round((v1-v0)/6.2))
    for i in range(n+1):
        v=v0+.45+(v1-v0-.9)*i/n
        m.box(uf-.45,uf-.1,v-.18,v+.18,FF,3.9,'stucco',CR,'du')
        m.box(uf-.52,uf-.03,v-.25,v+.25,FF,.8,'block',BLK,'d')
    for i in range(n):
        v=v0+(v1-v0)*(i+.5)/n;m.box(25.6,26.0,v-.2,v+.2,3.84,3.9,'lit_glass','#e8dcae','u')

def shop_wall(m,v0,v1,lod,ops):
    edge(m,(24.0,v0),(24.0,v1),3.9,CR,lod,lambda L:ops(L),slot='stucco',foot=FF,cope=None)

def windows(v0,v1,n,z0=.6,z1=3.0):
    return lambda L:[glass(x,L/n-.7,z0,z1,3) for x in bays(L,n,.2)]
def shopfront(v0,v1,n):
    def fn(L):
        o=[]
        for c in bays(L,n,.15):
            w=L/n;o+=[glass(c-w*.29,w*.3,.6,2.9,2),doors(c,.05,1.8),glass(c+w*.29,w*.3,.6,2.9,2)]
        return o
    return fn

def front(m,lod):
    for v0,v1,zt,uf,zr in ((-54,-31.2,5.75,27.6,5.7),(-31.2,-21.7,6.4,27.6,6.5),(-8.7,38.8,6.4,27.6,6.5),(51.9,60.4,6.4,27.3,6.5)):
        walk(m,v0,v1,zt,uf,lod,zr)
    pv(m,-31.2,[(24.7,5.72),(26.3,4.75),(24.7,6.4)],CR)
    pv(m,60.4,[(24.7,3.9),(27.3,3.9),(27.3,4.7),(26.3,4.7),(26.3,4.75),(24.7,6.4)],CR,s=1)
    shop_wall(m,-54,-31.2,lod,shopfront(-54,-31.2,4))
    shop_wall(m,-31.2,-21.7,lod,windows(-31.2,-21.7,2))
    shop_wall(m,-8.7,38.8,lod,windows(-8.7,38.8,9))
    shop_wall(m,51.9,60.4,lod,shopfront(51.9,60.4,1))
    if not lod:
        for i in range(4):                                             # blank boards over the south shops
            v=-54+22.8*(i+.5)/4;m.box(27.6,27.68,v-2.1,v+2.1,4.05,4.6,'stucco',CR,'l')

def portal(m,v0,v1,uf,lod,name):
    c=(v0+v1)/2;a,b=v0+1.3,v1-1.3;h0,h1=c-3.5,c+3.5;ub=23.4;ud=uf-1.5;g=.05;OP=3.7+g
    # front face round the opening, block and gable
    pu(m,uf,box2(v0,h0,FF,OP),CR);pu(m,uf,box2(h1,v1,FF,OP),CR)
    pu(m,uf,[(v0,OP),(h0,OP),(h1,OP),(v1,OP),(v1,7.1),(b,7.1),(a,7.1),(v0,7.1)],CR)
    pu(m,uf,[(a,7.1),(b,7.1),(b,8.5),(c,9.75),(a,8.5)],CR)
    # recess and doors
    m.poly([(ud,h0,OP),(ud,h1,OP),(uf,h1,OP),(uf,h0,OP)],'paint',WHT)
    m.poly([(ud,h0,g),(uf,h0,g),(uf,h1,g),(ud,h1,g)],'concrete','#9d9b94')
    pv(m,h0,box2(ud,uf,g,OP),CR,s=1);pv(m,h1,box2(ud,uf,g,OP),CR,s=-1)
    pu(m,uf,box2(h0,h1,FF,g),BLK,'block')
    edge(m,(ud,h0),(ud,h1),OP,WHT,lod,[glass(1.75,2.8,g+.02,g+2.9,4,1),glass(5.25,2.8,g+.02,g+2.9,4,1)],slot='stucco',foot=g,base=False,cope=None)
    # sides and back
    for v,s in ((v0,-1),(v1,1)):
        pv(m,v,box2(24.0,uf,FF,7.1),CR,s=s);pv(m,v,box2(ub,24.0,6.45,7.1),CR,s=s)
    for v,s in ((a,-1),(b,1)):pv(m,v,box2(ub,uf,7.1,8.5),CR,s=s)
    pu(m,ub,[(v0,6.45),(v1,6.45),(v1,7.1),(b,7.1),(a,7.1),(v0,7.1)],CR,s=-1)
    pu(m,ub,[(a,7.1),(b,7.1),(b,8.5),(c,9.75),(a,8.5)],CR,s=-1)
    flat(m,rect(ub,uf,v0,a),7.1);flat(m,rect(ub,uf,b,v1),7.1)
    m.poly([(ub,a,8.52),(uf,a,8.52),(uf,c,9.77),(ub,c,9.77)],'roof_membrane',MEM)
    m.poly([(ub,c,9.77),(uf,c,9.77),(uf,b,8.52),(ub,b,8.52)],'roof_membrane',MEM)
    if not lod:
        for p,z0,q_,z1 in ((a,8.5,c,9.75),(c,9.75,b,8.5)):              # rake boards
            pu(m,uf+.07,[(p,z0-.22),(q_,z1-.22),(q_,z1+.03),(p,z0+.03)],WHT,'metal')
            m.poly([(uf,p,z0+.03),(uf+.07,p,z0+.03),(uf+.07,q_,z1+.03),(uf,q_,z1+.03)],'metal',WHT)
            m.poly([(uf+.07,p,z0-.22),(uf,p,z0-.22),(uf,q_,z1-.22),(uf+.07,q_,z1-.22)],'metal',WHT)
        for y0,y1 in ((v0-.08,a),(b,v1+.08)):m.box(uf,uf+.08,y0,y1,6.88,7.12,'metal',WHT,'l')
        m.box(ub,uf,v0-.08,v0,6.88,7.12,'metal',WHT,'b');m.box(ub,uf,v1,v1+.08,6.88,7.12,'metal',WHT,'f')
        for y0,y1 in ((v0,h0),(h1,v1)):m.box(uf,uf+.045,y0,y1,FF,g+.75,'block',BLK,'ld')
        m.box(uf,uf+.1,h0-.2,h1+.2,OP,OP+.28,'stucco',WHT,'l')
        for y in (h0-.6,h1+.6):m.box(uf,uf+.2,y-.14,y+.14,2.6,3.05,'lit_glass','#e8dcae','l')
    if name:sign(m,name,uf,c,5.6,1.3,math.pi/2,.14,'paint','#b3262d',lod=lod)
    else:m.box(uf,uf+.08,c-3.0,c+3.0,5.45,6.95,'stucco',CR,'l')

def pavilion(m,lod):
    u0,u1,v0,v1=22.7,28.6,-77.3,-54.0;T=7.15
    edge(m,(u1,v0),(u1,v1),T,CR,lod,[glass(5.0,4.2,.6,3.0,3),doors(11.65,.05),glass(18.3,4.2,.6,3.0,3)],slot='stucco',foot=FF)
    edge(m,(u0,v0),(u1,v0),T,CR,lod,slot='stucco',foot=FF)
    pv(m,v1,box2(24.0,u1,FF,T),CR,s=1);pv(m,v1,box2(u0,24.0,5.7,T),CR,s=1)
    a,b,i=v0+.5,v1-.5,u1-.5
    pu(m,i,box2(a,b,5.8,T),SIDE,s=-1);pv(m,a,box2(u0,i,5.8,T),SIDE,s=1);pv(m,b,box2(u0,i,5.8,T),SIDE,s=-1)
    flat(m,rect(u0,i,a,b),5.8,TAR)
    flat(m,[(i,a),(u1,v0),(u1,v1),(i,b)],T,WHT,'metal');flat(m,[(u0,v0),(u1,v0),(i,a),(u0,a)],T,WHT,'metal');flat(m,[(u0,b),(i,b),(u1,v1),(u0,v1)],T,WHT,'metal')
    for y0,y1 in ((v0,a),(b,v1)):pu(m,u0,box2(y0,y1,5.7,T),CR,s=-1)
    pu(m,u0,box2(a,b,5.7,5.8),SIDE,s=-1)
    m.box(u1,u1+.08,-70.5,-60.8,4.3,6.1,'stucco',CR,'l')
    if not lod:m.box(u1,u1+.3,-69.0,-62.3,3.25,3.45,'metal',WHT,'l')

# ------------------------------------------------------------ things on the roofs
def unit(m,u,v,du,dv,z,top,lod,fan=True):
    m.box(u-du/2,u+du/2,v-dv/2,v+dv/2,z-.05,top,'metal_panel',UNIT,'d')
    if lod:return
    m.box(u-du/2-.06,u+du/2+.06,v-dv/2-.06,v+dv/2+.06,z-.05,z+.14,'metal',DK,'d')
    if fan:
        r=min(du,dv)*.28;x,y=(u,v-dv*.22) if dv>du else (u-du*.22,v)
        m.tube((x,y,top),(x,y,top+.1),r,n=8,slot='metal',color='#5d6260')
    if du>dv:m.box(u-du*.4,u+du*.4,v-dv/2-.025,v-dv/2,z+.35,top-.25,'metal','#777c79','b')
    else:m.box(u+du/2,u+du/2+.025,v-dv*.4,v+dv*.4,z+.35,top-.25,'metal','#777c79','l')
def condenser(m,u,v,du,dv,z,top,lod):
    m.box(u-du/2,u+du/2,v-dv/2,v+dv/2,z+.9,top,'metal_panel','#b4b7b2','' if not lod else 'd')
    if lod:return
    n=int(dv/1.3)
    for j in range(n):
        y=v-dv/2+dv*(j+.5)/n
        for x in (u-du*.23,u+du*.23):m.tube((x,y,top),(x,y,top+.1),.48,n=8,slot='metal',color='#4f5452')
    for x in (u-du/2+.12,u+du/2-.12):
        for y in (v-dv/2+.12,v,v+dv/2-.12):m.box(x-.07,x+.07,y-.07,y+.07,z-.05,z+.9,'metal',STL,'du')

def things(m,lod):
    unit(m,-26,51.5,2.6,7.5,6.45,9.2,lod)
    condenser(m,-20.3,27,2.6,7.6,6.43,8.8,lod);condenser(m,-16.8,27,2.6,7.6,6.4,8.8,lod);condenser(m,-20.3,17.5,2.6,6.0,6.43,8.8,lod)
    unit(m,-25.5,-13,7.6,2.4,6.46,9.2,lod)
    for u,v,du,dv,z,t in ((11,21.5,3.5,2.6,6.39,7.9),(-28,8.5,2,1.6,7.75,8.7),(18.5,47,2,1.4,6.45,7.6),(4.5,-8.5,1,3.4,6.33,7.6),(-1.5,-9,1,3,6.3,7.3)):
        unit(m,u,v,du,dv,z,t,lod)
    for u,v in ((2,-38),(5.5,-41),(2,-48),(5.5,-45),(19,-45),(11.5,-52),(1.5,-64),(9,-64),(17.7,-64)):unit(m,u,v,1.6,1.4,5.7,6.9,lod)
    unit(m,12.5,-45,5,1,5.7,6.9,lod,False)
    if lod:return
    for u,v,z in ((-29,33,7.75),(-26,31,7.75),(-26.5,21,7.75),(-26,11,7.75),(-27,2,7.75),(-20,0,6.4),(-18,-2,6.4),(-9,-3,6.35),(2,-6,6.3),(5,-4,6.33),
                  (7,-27,6.35),(9,-27,6.36),(11,-27,6.38),(19,-27,6.45),(18,55,6.45),(19,52.5,6.45),(0,40,6.3),(0,9,6.3),(-25,-18,6.45),
                  (-1,-41,5.7),(-1,-50,5.7),(10,-56,5.7),(21,-69,5.7)):
        m.tube((u,v,z-.05),(u,v,z+.45),.15,n=6,slot='metal',color='#8f9490');m.tube((u,v,z+.45),(u,v,z+.58),.26,n=6,slot='metal',color='#7e8380')

def draw(m,b,lod,pieces):
    roofs(m,lod);shell(m,lod);docks(m,lod);front(m,lod)
    portal(m,38.8,51.9,28.0,lod,'BIG Y');portal(m,-21.7,-8.7,28.3,lod,None)
    pavilion(m,lod);things(m,lod)
draw.angle=A
build=turned(draw)
