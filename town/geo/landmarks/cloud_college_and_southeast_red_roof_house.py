"""A house with a red roof on Belchertown Road (Route 9) in East Amherst (toa-16422): a long gable block whose north
slope runs down to one storey, solar panels on the south slope, a one-storey wing to the south and a flat-roofed
two-storey lean-to to the west. A home: the outside only.

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-16422.npz), heights above the floor:
          main ridge 10.19 along x at y 3.99, both slopes 0.67 (south eave 5.9 at y -2.4, north eave 3.45 at y 14);
          south wing ridge 6.14 along y at x 1.8, slopes 0.70, eaves 2.9; west lean-to 5.0 rising east to 5.61;
          a small raised part on the lean-to 8.0 to 8.55. The scan's own ground lies within 0.3 m of the floor,
          so the seat is the default. Trees hang over the north end; the roof shows between the leaves.
FOUND     Position and road: OpenStreetMap way 217238201, on Belchertown Road,
          https://www.openstreetmap.org/way/217238201 . Still standing, red roofs, panels, brown wing roof, pale
          flat roof, dark strip along the north eave: MassGIS 2023 aerial,
          https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
          Use (three-family residential), two storeys, 1920: the town record.
INFERRED  The front is the east side, towards the road and the parking place; colours of the roofs from the aerial;
          pale walls from the narrow strip of the east side the aerial shows.
MADE UP   Every wall material, window, door, step, hood, lamp, meter, vent and gutter; the sizes of the chimney,
          the roof light and the single panels. No photo of a wall was used. LOOKS UNPROVEN.
"""
import math
import numpy as np
from mesh import Mesh

NAME='cloud_college_and_southeast_red_roof_house'; IDS=['toa-16422']

WALL='#c6c7c1'; WALL2='#bebfb9'; TRIM='#dedbd0'; GLASS='#2f3d47'; GLASS2='#465660'; CONC='#9b978e'; STONE='#7d786f'
RED='#ab5c4f'; RED2='#a25649'; BROWN='#866256'; FLAT='#b9bfb6'; DKROOF='#5e5654'; PANEL='#2a2b38'; FRAME='#8a8e92'
DOOR='#6e3a32'; DOOR2='#55605c'; WOOD='#7d6a55'; DARK='#34363a'; BRICK='#8c5345'; ALU='#a5a9ac'

# roof surfaces (metres above the floor)
def zM(y): return min(7.5+.674*y, 12.87-.673*y)
def zWg(x): return min(4.89+.70*x, 7.385-.70*x)
def zLt(x): return 5.61+.13*(x+7.2)
def zD(x): return 8.55+.22*(x+7.2)
YR=(12.87-7.5)/(.674+.673); XR=1.782
TH=.16

def q(f,x0,x1,z0,z1,d,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)
def reveal(f,x0,x1,z0,z1,dp):
    for p in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(p,'paint',TRIM)

def W(c,w,z0,z1,n=1,door=None,glazed=True): return dict(x0=c-w/2,x1=c+w/2,z0=z0,z1=z1,n=n,door=door,glazed=glazed)
def window(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod: q(f,x0,x1,z0,z1,.02,GLASS,'glass'); return
    reveal(f,x0,x1,z0,z1,.11); q(f,x0,x1,z0,z1,-.11,GLASS if int(x0*7+z0*3)%3 else GLASS2,'glass')
    bx(f,x0-.11,x0+.04,-.11,.045,z0,z1,TRIM); bx(f,x1-.04,x1+.11,-.11,.045,z0,z1,TRIM)
    bx(f,x0-.14,x1+.14,-.11,.075,z1-.03,z1+.13,TRIM); bx(f,x0-.16,x1+.16,-.11,.12,z0-.1,z0+.03,TRIM)
    n=o['n']
    for i in range(n):
        a=x0+(x1-x0)*i/n; b=x0+(x1-x0)*(i+1)/n
        if i: bx(f,a-.04,a+.04,-.11,-.02,z0,z1,TRIM)
        zm=(z0+z1)/2; bx(f,a,b,-.11,-.05,zm-.028,zm+.028,TRIM)
        bx(f,(a+b)/2-.012,(a+b)/2+.012,-.11,-.085,zm,z1,TRIM)
def door(f,o,lod):
    x0,x1,z0,z1,color=o['x0'],o['x1'],o['z0'],o['z1'],o['door']
    if lod: q(f,x0,x1,z0,z1,.02,color); return
    reveal(f,x0,x1,z0,z1,.14); q(f,x0,x1,z0,z1,-.14,color)
    if o['glazed']:
        q(f,x0+.15,x1-.15,z0+1.15,z1-.18,-.125,GLASS,'glass')
        bx(f,(x0+x1)/2-.015,(x0+x1)/2+.015,-.125,-.11,z0+1.15,z1-.18,color)
        bx(f,x0+.15,x1-.15,-.125,-.11,z0+1.57,z0+1.6,color)
    else:
        for a in (x0+.14,x0+(x1-x0)/2+.03): bx(f,a,a+(x1-x0)/2-.17,-.14,-.12,z0+1.15,z1-.2,color)
    for a in (x0+.14,x0+(x1-x0)/2+.03): bx(f,a,a+(x1-x0)/2-.17,-.14,-.12,z0+.2,z0+.9,color)
    f.tube((x1-.11,.11,z0+1.0),(x1-.11,.05,z0+1.0),.035,n=8,slot='metal',color=ALU)
    bx(f,x0-.13,x0+.01,-.14,.045,z0,z1,TRIM); bx(f,x1-.01,x1+.13,-.14,.045,z0,z1,TRIM)
    bx(f,x0-.17,x1+.17,-.14,.08,z1-.01,z1+.17,TRIM); bx(f,x0-.05,x1+.05,-.14,.06,z0-.06,z0+.012,ALU,'metal')

def wall(m,a,b,top,ops,lod,breaks=(),zb=-.8,tone=WALL,slot='clapboard',base=True,boards=(True,True),extra=None):
    """Wall from a to b (outside on the right hand), top(x,y) the roof above; breaks = fractions of the length."""
    L=math.dist(a,b); f=Mesh()
    T=lambda s:top(a[0]+(b[0]-a[0])*s/L,a[1]+(b[1]-a[1])*s/L)-TH*.6
    cuts=sorted({0.,L,*[k*L for k in breaks],*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for s,t in zip(cuts,cuts[1:]):
        if t-s<.003: continue
        z=zb
        for o in sorted((o for o in ops if o['x0']<s+.001 and o['x1']>t-.001),key=lambda o:o['z0']):
            q(f,s,t,z,o['z0'],0,tone,slot); z=o['z1']
        f.poly([(s,0,z),(t,0,z),(t,0,T(t)),(s,0,T(s))],slot,tone)
    for o in ops:
        (door if o['door'] else window)(f,o,lod)
    if not lod:
        if base:
            x=0
            for o in sorted((o for o in ops if o['z0']<.25),key=lambda o:o['x0'])+[W(L,0,0,0)]:
                if o['x0']>x+.01: bx(f,x,o['x0'],0,.04,zb,.06,STONE,'stone',skip='bd')
                x=o['x1']
        if boards[0]: bx(f,0,.13,0,.035,.06,T(0),TRIM,skip='bd')
        if boards[1]: bx(f,L-.13,L,0,.035,.06,T(L),TRIM,skip='bd')
        if extra: extra(f,L)
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def slab(m,pts,zf,color,lod,slot='roof_seam',th=TH,edges=None):
    """A roof plane over the plan polygon pts (counter-clockwise), with its fascia."""
    top=[(x,y,zf(x,y)) for x,y in pts]; low=[(x,y,z-th) for x,y,z in top]
    m.poly(top,slot,color); m.poly(low[::-1],'paint',TRIM)
    for i in range(len(pts)):
        if edges is None or i in edges:
            j=(i+1)%len(pts); m.poly([low[i],low[j],top[j],top[i]],'paint',TRIM)
def seams(m,a0,a1,along,zf,color,step=.55):
    """Standing seams running down a plane: along='x' seams at fixed x from y=a0[1] to a1[1]."""
    u=0 if along=='x' else 1; v=1-u
    s=a0[u]+step/2
    while s<a1[u]-.1:
        p=[0,0]; r=[0,0]; p[u]=r[u]=s; p[v]=a0[v]; r[v]=a1[v]
        m.tube((p[0],p[1],zf(*p)+.008),(r[0],r[1],zf(*r)+.008),.018,n=4,slot='metal',color=color,caps=False); s+=step
def gutter(m,a,b): m.tube(a,b,.07,n=6,slot='metal',color=TRIM)
def spout(f,x,z1,z0=-.15):
    f.tube((x,-.09,z0+.2),(x,-.09,z1),.045,n=6,slot='metal',color=TRIM,caps=False)
    f.tube((x,-.09,z0+.2),(x,-.36,z0+.08),.045,n=6,slot='metal',color=TRIM,caps=False)
def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.03,z,z+.26,DARK,'metal'); bx(f,x-.08,x+.08,.03,.17,z+.03,z+.24,'#e6d8b4','lit_glass')
    bx(f,x-.11,x+.11,.02,.2,z+.24,z+.3,DARK,'metal')
def meter(f,x,z):
    bx(f,x-.15,x+.15,0,.13,z,z+.42,'#8b9092','metal')
    f.tube((x,-.13,z+.27),(x,-.19,z+.27),.095,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.06,-.2),(x,-.06,z),.03,n=5,slot='metal',color=ALU,caps=False)
def vent(f,x,z,w=.45,h=.35):
    bx(f,x-w/2,x+w/2,0,.045,z,z+h,TRIM)
    for i in range(4): bx(f,x-w/2+.05,x+w/2-.05,.045,.065,z+.04+i*h/4.4,z+.09+i*h/4.4,DARK,'metal')
def hood(m_f,x,z,w=1.9,d=.95):
    """Small gabled hood on two brackets over a door."""
    f=m_f; a,b,r=x-w/2,x+w/2,z+.42
    for s,t,zs,zt in ((a,x,z,r),(x,b,r,z)):
        f.poly([(s,-d,zs),(t,-d,zt),(t,0,zt),(s,0,zs)],'roof_seam',RED)
        f.poly([(s,0,zs-.09),(t,0,zt-.09),(t,-d,zt-.09),(s,-d,zs-.09)],'paint',TRIM)
        f.poly([(s,-d,zs-.09),(t,-d,zt-.09),(t,-d,zt),(s,-d,zs)],'paint',TRIM)
    f.poly([(a,-d+.05,z-.05),(b,-d+.05,z-.05),(x,-d+.05,r-.08)],'clapboard',WALL2)
    for u in (a,b): f.poly([(u,-d,z-.09),(u,0,z-.09),(u,0,z),(u,-d,z)] if u==a else [(u,0,z-.09),(u,-d,z-.09),(u,-d,z),(u,0,z)],'paint',TRIM)
    for u in (a+.14,b-.14): f.tube((u,-.03,z-.7),(u,-d*.72,z-.08),.04,n=6,slot='paint',color=TRIM)
def steps(f,x,w,top,d=1.3,rail=False):
    bx(f,x-w/2,x+w/2,0,d,-.8,top,WOOD,'wood')
    bx(f,x-w/2,x+w/2,d,d+.32,-.8,top-.17,WOOD,'wood')
    bx(f,x-w/2,x+w/2,d+.32,d+.64,-.8,top-.34,WOOD,'wood')
    if rail:
        for u in (x-w/2+.05,x+w/2-.05):
            for dd in (.12,d-.08): bx(f,u-.045,u+.045,dd-.045,dd+.045,top,top+.95,TRIM,skip='d')
            bx(f,u-.05,u+.05,.02,d,top+.9,top+.98,TRIM,skip='')
            bx(f,u-.02,u+.02,.02,d,top+.45,top+.5,TRIM,skip='')

def build(b,lod,m,pieces):
    XW,XE,YS,YN=-6.85,8.3,-2.1,13.75
    main=lambda x,y:zM(y)
    br=lambda y0,y1:((YR-y0)/(y1-y0),)
    # ---------------------------------------------------------------- east front (towards the road)
    def Y(y): return y-YS                       # position along the east wall
    def east_x(f,L):
        hood(f,Y(3.1),2.5); steps(f,Y(3.1),2.0,.05,rail=True); lamp(f,Y(3.1)+1.02,1.55)
        steps(f,Y(9.6),1.4,.05,.8); lamp(f,Y(9.6)-.85,1.55)
        meter(f,Y(-1.3),1.0); meter(f,Y(-.9),1.0); meter(f,Y(-.5),1.0)
        spout(f,.24,5.75); spout(f,L-.24,3.25); vent(f,Y(YR),8.95)
        bx(f,Y(3.1)-1.05,Y(3.1)-.72,0,.1,1.15,1.5,'#565a5e','metal')            # mail box, blank
    wall(m,(XE,YS),(XE,YN),main,[
        W(Y(.5),1.5,.85,2.35,2), W(Y(3.1),1.0,.05,2.15,door=DOOR), W(Y(5.7),1.5,.85,2.35,2), W(Y(9.6),.95,.05,2.15,door=DOOR2),
        W(Y(12.0),.8,1.1,2.2),
        W(Y(.5),1.0,3.65,5.15), W(Y(3.1),1.0,3.65,5.15), W(Y(5.7),1.0,3.65,5.15), W(Y(8.6),.95,3.65,5.05),
        W(Y(YR-.75),.9,6.75,8.1), W(Y(YR+.75),.9,6.75,8.1)],lod,breaks=br(YS,YN),extra=east_x)
    # ---------------------------------------------------------------- north, one storey under the long slope
    def north_x(f,L):
        steps(f,L-5.6,1.4,.05,.8); lamp(f,L-4.75,1.55); spout(f,.24,3.2); spout(f,L-.24,3.2); vent(f,7.4,2.3)
    wall(m,(XE,YN),(XW,YN),main,[W(1.7,1.5,.85,2.3,2),W(4.6,1.0,.85,2.3),W(15.15-5.6,.95,.05,2.15,door=DOOR2,glazed=False),
        W(12.6,1.5,.85,2.3,2)],lod,extra=north_x)
    # ---------------------------------------------------------------- west wall: north part, then the gable above the lean-to
    def west_x(f,L): meter(f,.7,1.0); spout(f,.22,3.2)
    wall(m,(XW,YN),(XW,6.6),main,[W(2.0,1.0,.85,2.25),W(5.3,1.5,.85,2.25,2),W(5.6,.9,3.55,4.85)],lod,extra=west_x)
    def gab(y0,y1,z0,ops,dy=()):
        """The part of the west gable seen above the lean-to roof, from y0 down to y1."""
        a,c=(XW,y0),(XW,y1); L=y0-y1; f=Mesh()
        cuts=sorted({0.,L,*[y0-v for v in dy if y1<v<y0],*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
        for s,t in zip(cuts,cuts[1:]):
            z=z0
            for o in [o for o in ops if o['x0']<s+.001 and o['x1']>t-.001]: q(f,s,t,z,o['z0'],0,WALL,'clapboard'); z=o['z1']
            zs,zt=zM(y0-s)-.1,zM(y0-t)-.1
            if max(zs,zt)>z: f.poly([(s,0,z),(t,0,z),(t,0,max(zt,z)),(s,0,max(zs,z))],'clapboard',WALL)
        for o in ops: window(f,o,lod)
        m.add(f,at=(XW,y0,0),yaw=-math.pi/2)
    gab(6.6,YS,5.3,[W(6.6-.85,.9,6.1,7.3)],dy=(YR,))
    # ---------------------------------------------------------------- south side of the main block, beside the wing
    def s1(f,L): spout(f,.22,5.75)
    wall(m,(XW,YS),(-2.85,YS),main,[W(2.0,1.5,.85,2.35,2),W(2.0,1.0,3.65,5.1)],lod,boards=(False,False),extra=s1)
    def s2(f,L): lamp(f,.55,1.6)
    wall(m,(6.15,YS),(XE,YS),main,[W(1.1,.85,.95,2.3),W(1.1,.85,3.65,5.1)],lod,boards=(False,True),extra=s2)
    wall(m,(-2.85,YS),(6.15,YS),main,[],lod,zb=2.6,base=False,boards=(False,False))
    # ---------------------------------------------------------------- main roofs
    X0,X1=-7.15,8.6; YD=10.9
    slab(m,[(X0,-2.4),(X1,-2.4),(X1,YR),(X0,YR)],main,RED,lod,edges=(0,1,3))
    slab(m,[(X0,YR),(X1,YR),(X1,YD),(X0,YD)],main,RED2,lod,edges=(1,3))
    slab(m,[(X0,YD),(X1,YD),(X1,14.05),(X0,14.05)],main,DKROOF,lod,slot='roof_asphalt',edges=(1,2,3))
    gutter(m,(X0,-2.46,zM(-2.4)-.1),(X1,-2.46,zM(-2.4)-.1)); gutter(m,(X0,14.11,zM(14.05)-.1),(X1,14.11,zM(14.05)-.1))
    if not lod:
        seams(m,(X0,-2.4),(X1,YR),'x',lambda x,y:zM(y),RED); seams(m,(X0,YR),(X1,YD),'x',lambda x,y:zM(y),RED2)
        m.tube((X0,YR,zM(YR)+.02),(X1,YR,zM(YR)+.02),.085,n=6,slot='metal',color=RED2)
        for x in (X0+.02,X1-.02):
            for s,t in ((-2.4,YR),(YR,14.05)): m.tube((x,s,zM(s)-.08),(x,t,zM(t)-.08),.08,n=4,slot='paint',color=TRIM)
    # panels on the south slope with the roof light left open among them
    px=np.linspace(-5.3,6.7,13); py=(-.8,1.35,3.5)
    for i,(s,t) in enumerate(zip(px,px[1:])):
        for j,(u,v) in enumerate(zip(py,py[1:])):
            if i==5 and j==0: continue
            if lod and (i or j): continue
            if lod: s,t,u,v=-5.3,6.7,-.8,3.5
            g=0 if lod else .025
            m.poly([(s+g,u+g,zM(u+g)+.07),(t-g,u+g,zM(u+g)+.07),(t-g,v-g,zM(v-g)+.07),(s+g,v-g,zM(v-g)+.07)],'glass',PANEL)
            if not lod:
                for x in (s+g,t-g): m.tube((x,u+g,zM(u+g)+.06),(x,v-g,zM(v-g)+.06),.018,n=4,slot='metal',color=FRAME,caps=False)
                for y in (u+g,v-g): m.tube((s+g,y,zM(y)+.06),(t-g,y,zM(y)+.06),.018,n=4,slot='metal',color=FRAME,caps=False)
    s,t=px[5]+.2,px[6]-.2
    m.poly([(s,-.4,zM(-.4)+.09),(t,-.4,zM(-.4)+.09),(t,.9,zM(.9)+.09),(s,.9,zM(.9)+.09)],'paint','#c4bab6')
    # ---------------------------------------------------------------- south wing
    wg=lambda x,y:zWg(x); WW,WE,WS=-2.85,6.15,-17.85
    def wx(f,L):
        steps(f,9.6,1.4,.05,.9); hood(f,9.6,2.2,1.5,.6); lamp(f,8.75,1.55); spout(f,.22,2.7); spout(f,L-.3,2.7); meter(f,11.2,.9)
    wall(m,(WW,YS),(WW,WS),wg,[W(2.0,1.4,.9,2.2,2),W(5.7,1.0,.9,2.2),W(9.6,.95,.05,2.15,door=DOOR2),W(13.2,1.4,.9,2.2,2)],lod,
         boards=(False,True),extra=wx)
    def ex(f,L):
        steps(f,6.0,1.4,.05,.9); hood(f,6.0,2.2,1.5,.6); lamp(f,6.85,1.55); spout(f,.3,2.75); spout(f,L-.22,2.75)
    wall(m,(WE,WS),(WE,YS),wg,[W(2.5,1.4,.9,2.2,2),W(6.0,.95,.05,2.15,door=DOOR),W(9.6,1.4,.9,2.2,2),W(13.2,1.0,.9,2.2)],lod,
         boards=(True,False),extra=ex)
    def sx(f,L): steps(f,XR-WW,1.8,.05,1.0); lamp(f,XR-WW+.85,1.55); vent(f,XR-WW,4.9,.4,.3)
    wall(m,(WW,WS),(WE,WS),wg,[W(1.6,1.1,.9,2.2),W(XR-WW,1.0,.05,2.15,door=DOOR),W(7.3,1.4,.9,2.2,2),W(XR-WW,1.1,3.2,4.25,2)],lod,
         breaks=((XR-WW)/(WE-WW),),extra=sx)
    W0,W1,S0=-3.15,6.55,-18.15
    slab(m,[(W0,S0),(XR,S0),(XR,-1.9),(W0,-1.9)],wg,BROWN,lod,edges=(0,3))
    slab(m,[(XR,S0),(W1,S0),(W1,-1.9),(XR,-1.9)],wg,BROWN,lod,edges=(0,1))
    for x in (W0-.06,W1+.06): gutter(m,(x,S0,zWg(x)-.08),(x,-2.45,zWg(x)-.08))
    if not lod:
        seams(m,(W0,S0),(XR,-1.95),'y',wg,BROWN); seams(m,(XR,S0),(W1,-1.95),'y',wg,BROWN)
        m.tube((XR,S0,zWg(XR)+.02),(XR,-1.9,zWg(XR)+.02),.08,n=6,slot='metal',color=BROWN)
        for s,t in ((W0,XR),(XR,W1)): m.tube((s,S0+.04,zWg(s)-.08),(t,S0+.04,zWg(t)-.08),.08,n=4,slot='paint',color=TRIM)
    m.box(XR-.02,XR+.58,-10.55,-9.95,zWg(XR)-.5,6.65,'paint','#cfccc4','d')
    m.box(XR-.09,XR+.65,-10.62,-9.88,6.65,6.74,'metal',FRAME,'')
    # ---------------------------------------------------------------- west lean-to, two storeys, shallow roof
    lt=lambda x,y:zLt(x); LW,LS,LN=-12.25,-2.1,6.6
    def lx(f,L): spout(f,.22,4.75); spout(f,L-.22,4.75); steps(f,2.3,1.3,.05,.8); lamp(f,3.15,1.55)
    wall(m,(LW,LN),(LW,LS),lt,[W(2.3,.95,.05,2.15,door=DOOR2),W(5.6,1.5,.85,2.3,2),W(2.3,1.0,2.95,4.35),W(5.9,1.0,2.95,4.35)],lod,extra=lx)
    wall(m,(LW,LS),(XW,LS),lt,[W(1.5,1.0,.85,2.3),W(3.7,1.5,.85,2.3,2),W(1.5,1.0,3.0,4.4),W(3.7,1.0,3.0,4.4)],lod,boards=(True,False),
         extra=lambda f,L:vent(f,L-.5,2.6))
    wall(m,(XW,LN),(LW,LN),lt,[W(1.5,1.0,.85,2.3),W(3.6,1.0,.85,2.3),W(2.6,1.5,3.0,4.4,2)],lod,boards=(False,True))
    slab(m,[(-12.5,-2.4),(-7.05,-2.4),(-7.05,6.85),(-12.5,6.85)],lt,FLAT,lod,slot='roof_membrane',th=.2)
    gutter(m,(-12.56,-2.4,4.85),(-12.56,6.85,4.85))
    # the raised part on the lean-to roof
    dz=lambda x,y:zD(x); DW,DS,DN=-9.8,2.0,5.3
    base=lambda x:zLt(x)-.05
    wall(m,(DW,DN),(DW,DS),dz,[W(1.0,.8,6.1,7.45),W(2.55,.8,6.1,7.45)],lod,zb=base(DW),base=False)
    wall(m,(DW,DS),(XW,DS),dz,[W(1.5,.8,6.2,7.5)],lod,zb=base(DW),base=False,boards=(True,False))
    wall(m,(XW,DN),(DW,DN),dz,[],lod,zb=base(DW),base=False,boards=(False,True))
    slab(m,[(-10.05,1.85),(-6.82,1.85),(-6.82,5.5),(-10.05,5.5)],dz,RED,lod,th=.14)
    if not lod:
        seams(m,(-10.05,1.85),(-6.82,5.5),'y',dz,RED)
        for x,y in ((-3.4,7.6),(3.9,6.4),(5.1,9.3)):
            z=zM(y); m.tube((x,y,z-.1),(x,y,z+.35),.07,n=8,slot='metal',color=ALU); m.tube((x,y,z+.35),(x,y,z+.4),.12,n=8,slot='metal',color=DARK)
