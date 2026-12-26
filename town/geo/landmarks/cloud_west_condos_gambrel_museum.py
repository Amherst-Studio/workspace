"""The 1897 gambrel-roofed Colonial Revival house of the Lincoln-Sunset historic district and the small private art museum (about 1918,
two temple-front porches) joined to its back. Both stand on one record outline.

MEASURED (laser scan of 2015): ridge 14.3 m running north to south, gambrel breaks about 12.5, eaves about 9.4; south-west gambrel cross wing
(ridge 12.8); flat west dormer about 11.7; north wing with flat roof 9.1; porches and rear ell 5.8; two chimneys 15.3 and 15.8; museum roof a
very low gable (ridge 3.15, eaves about 2); glazed lean-to on its west. Ground: scan/ground-west-condos.txt and the scan.
FOUND (Amherst historic inventory forms for the house, 2015, and the museum, 2016, each with a photograph; MassGIS aerials 2019, 2023, 2025):
yellow clapboard, white trim, slate roof, granite base; colossal fluted pilasters, projecting front gable with a small oval window, two
pedimented front dormers, triple window with a swag panel, portico on triple round columns with front steps, dark door with side lights;
south bay with cut corners; porte-cochere on square fluted columns and a wing on the north; museum in white with two pedimented porches, the
western one framing a garage door, the eastern one double doors with diamond glazing, two lamp posts; fieldstone base, dark roof, skylights.
  https://www.amherstma.gov (the town's site: historic inventory forms)
INFERRED: which of the scan's low roofs are porches; where the porte-cochere and north-east porch stand; the south porch as a glazed room;
the striped roof west of the museum as glazing.
MADE UP: windows on the west and north of both parts and on the south of the house, rear doors, meter boxes, downpipes, cellar hatch, vents,
the carving of capitals and swags, the colour of the back walls.
"""
import itertools,math,numpy as np
from shapely.geometry import Polygon,box
import shapely
from mesh import Mesh

NAME='cloud_west_condos_gambrel_museum';IDS=['toa-9470']
SEAT={'toa-9470':0.15}
TURN=math.radians(13)

YEL='#dac896';YEL2='#d3c18f';TRIM='#ece9df';TRIM2='#d9d6cb';SLATE='#4c586a';SLATE2='#465264';GRAN='#66625d';BRICK='#8d4b3c';BRICK2='#7f4336'
WHITE='#e3e2da';WHITE2='#d4d3ca';RUB='#3a3c3f';FIELD='#77716a';GLASS='#27313a';DARK='#232426';METAL='#8d9092';STEP='#8a867e';IRON='#1f2021'
DECK='#8d8a82'

GP=[(-13,-13,-1.36),(-5.5,-13,-.95),(-1,-10,-.3),(-16,0,-1.4),(-14,10,-1.45),(-6,13,-1.3),(2,9,-.33),(5,-12,.15),(10,-12,.75),(14,-9,1.15),
 (19,-2,1.25),(17,5,1.3),(13,10,.6),(10,16,.25),(4,15,-.2),(0,-8,-.5),(8,4,.8)]
def gnd(u,v):
    W=[(1/(((u-a)**2+(v-b)**2)**2+.5),c) for a,b,c in GP];return sum(w*c for w,c in W)/sum(w for w,_ in W)
def low(*pts):return min(gnd(*p) for p in pts)-.35

# ------------------------------------------------------------ frames, walls, openings
def on(m,a,b,fn):
    """Draw in wall coordinates: x along a to b, y negative = out of the wall (outside is on the right of a to b)."""
    f=Mesh();fn(f,math.dist(a,b));m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'):
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)
def quad(f,x0,x1,z0,z1,d,color,slot='paint'):
    f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def fill(f,shape,d,color,slot):
    for p in getattr(shape,'geoms',[shape]):
        if p.area<1e-4:continue
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            if t.area<1e-5:continue
            t=shapely.geometry.polygon.orient(t);f.poly([(x,-d,z) for x,z in list(t.exterior.coords)[:-1]],slot,color)

def opening(f,o,lod):
    """One window or door in a wall: o = dict(x (middle), w, z0, z1, kind, cols, rows)."""
    x0,x1,z0,z1=o['x']-o['w']/2,o['x']+o['w']/2,o['z0'],o['z1'];k=o.get('kind','sash');R=o.get('depth',.08);tr=o.get('trim',TRIM)
    if lod:
        quad(f,x0,x1,z0,z1,.02,GLASS if k not in('garage','panel','door') else (o.get('leaf',DARK)),'glass' if k not in('garage','panel','door') else 'wood');return
    # reveals
    f.poly([(x0,0,z0),(x0,R,z0),(x0,R,z1),(x0,0,z1)],'paint',tr);f.poly([(x1,R,z0),(x1,0,z0),(x1,0,z1),(x1,R,z1)],'paint',tr)
    f.poly([(x0,R,z1),(x1,R,z1),(x1,0,z1),(x0,0,z1)],'paint',tr);f.poly([(x0,0,z0),(x1,0,z0),(x1,R,z0),(x0,R,z0)],'paint',tr)
    D=-R;fw=.065;sash=o.get('sash','#2b2a29')
    if k in('door','garage','panel'):
        leaf=o.get('leaf',DARK);quad(f,x0,x1,z0,z1,D,leaf,'paint')
        if k=='door':
            for a,b in ((z0+.18,z0+.85),(z0+1.0,z1-.18)):
                bx(f,x0+.14,x1-.14,D,D+.018,a,b,o.get('raise_','#2f3133'))
            bx(f,x1-.17,x1-.11,D,D+.07,z0+.98,z0+1.08,'#b7a46a','metal');bx(f,x1-.16,x1-.12,D,D+.035,z0+1.16,z0+1.22,'#b7a46a','metal')
            bx(f,x0,x1,D,D+.1,z0,z0+.05,STEP,'concrete')
        if k=='garage':
            h=z1-z0
            for i in range(1,4):bx(f,x0+.02,x1-.02,D,D+.012,z0+h*i/4-.015,z0+h*i/4+.015,TRIM2)
            n=3;s=(x1-x0)/n
            for i in range(n):
                a,b=x0+i*s+.1,x0+(i+1)*s-.1;c,e=z0+h*.77,z0+h*.96;quad(f,a,b,c,e,D+.014,GLASS,'glass');diamonds(f,a,b,c,e,D+.022,TRIM,1,.022)
            bx(f,(x0+x1)/2-.09,(x0+x1)/2+.09,D+.012,D+.05,z0+h*.32,z0+h*.36,IRON,'metal')
    else:
        quad(f,x0,x1,z0,z1,D,o.get('glass',GLASS),'glass')
        for a,b,c,e in ((x0,x0+fw,z0,z1),(x1-fw,x1,z0,z1),(x0+fw,x1-fw,z0,z0+fw),(x0+fw,x1-fw,z1-fw,z1)):bx(f,a,b,D,D+.035,c,e,sash)
        cols=o.get('cols',1);rows=o.get('rows',2)
        for i in range(1,cols):x=x0+(x1-x0)*i/cols;bx(f,x-.016,x+.016,D,D+.02,z0+fw,z1-fw,sash)
        for j in range(1,rows):z=z0+(z1-z0)*j/rows;bx(f,x0+fw,x1-fw,D,D+.024+(.008 if j*2==rows else 0),z-.022,z+.022,sash)
    if o.get('casing',True):
        w=o.get('cw',.13)
        bx(f,x0-w,x0,0,.045,z0,z1,tr);bx(f,x1,x1+w,0,.045,z0,z1,tr)
        bx(f,x0-w,x1+w,0,.05,z1,z1+w+.03,tr);bx(f,x0-w-.05,x1+w+.05,0,.1,z1+w+.03,z1+w+.1,tr)
        if k not in('door','garage','panel'):bx(f,x0-w-.04,x1+w+.04,0,.11,z0-.09,z0,tr)

def diamonds(f,x0,x1,z0,z1,d,color,n=1,t=.035):
    """Diamond glazing bars: n diamonds up the height of the pane."""
    h=(z1-z0)/n
    for i in range(n):
        a,b=z0+i*h,z0+(i+1)*h;c=(x0+x1)/2;mz=(a+b)/2
        P=[(c,a),(x1,mz),(c,b),(x0,mz)]
        for k,(p,q) in enumerate(zip(P,P[1:]+P[:1])):
            L=math.dist(p,q);nx,nz=-(q[1]-p[1])/L*t/2,(q[0]-p[0])/L*t/2
            C=[(p[0]-nx,p[1]-nz),(q[0]-nx,q[1]-nz),(q[0]+nx,q[1]+nz),(p[0]+nx,p[1]+nz)];e=d+k*.002
            f.poly([(x,-e,z) for x,z in C],'paint',color)

def wall(m,a,b,z0,top,lod,color,ops=(),slot='clapboard',base=None,basecol=GRAN,baseslot='stone'):
    """Wall from a to b, outside on the right. top: height, or list of (x,z) from x=0 to the length. base: top of the stone base."""
    def fn(f,L):
        T=top if isinstance(top,list) else [(0,top),(L,top)]
        P=Polygon([(0,z0),(L,z0)]+[(x,z) for x,z in T[::-1]])
        H=P
        if not lod:
            for o in ops:H=H.difference(box(o['x']-o['w']/2,o['z0'],o['x']+o['w']/2,o['z1']))
        if base is not None and base>z0:
            fill(f,H.intersection(box(-1,base,L+1,99)),0,color,slot)
            fill(f,H.intersection(box(-1,-99,L+1,base)),0,basecol,baseslot)
            if not lod:
                S=box(0,base-.02,L,base+.12)
                for o in ops:S=S.difference(box(o['x']-o['w']/2-.14,o['z0']-.1,o['x']+o['w']/2+.14,o['z1']+.2))
                for p in getattr(S,'geoms',[S]):
                    if not p.is_empty and p.area>.001:x0,a_,x1,b_=p.bounds;bx(f,x0,x1,0,.05,a_,b_,TRIM)
        else:fill(f,H,0,color,slot)
        for o in ops:opening(f,o,lod)
    on(m,a,b,fn)

def W(x,z0,z1,w=1.2,**k):return dict(x=x,z0=z0,z1=z1,w=w,**k)

_n=itertools.count()
def band(m,pts,z0,z1,out,color=TRIM,lod=0,steps=True,close=False,off=0.):
    """Cornice along the walls through pts (outside on the right): frieze, bed mould and projecting crown."""
    S=list(zip(pts,pts[1:]+pts[:1]))if close else list(zip(pts,pts[1:]))
    for i,(a,b) in enumerate(S):
        e=off+(next(_n)%11)*.0035
        def fn(f,L):
            h=z1-z0
            if lod or not steps:bx(f,0,L,0,out+e,z0+h*.55+e,z1+e,color);return
            bx(f,0,L,0,.05+e,z0+e,z0+h*.55+e,color);bx(f,-.1,L+.1,0,out*.45+e,z0+h*.55+e,z0+h*.72+e,color);bx(f,-out,L+out,0,out+e,z0+h*.72+e,z1+e,color,skip='b')
        on(m,a,b,fn)

def pilaster(m,a,b,x,z0,z1,lod,w=.56,d=.1,color=TRIM):
    def fn(f,L):
        bx(f,x-w/2,x+w/2,0,d,z0+.012,z1-.012,color)
        if lod:return
        bx(f,x-w/2-.07,x+w/2+.07,0,d+.06,z0,z0+.32,color);bx(f,x-w/2-.04,x+w/2+.04,0,d+.04,z0+.32,z0+.42,color)
        for i in range(4):c=x-w/2+w*(i+.5)/4+0;bx(f,c-.022,c+.022,d,d+.006,z0+.55,z1-.5,TRIM2)
        bx(f,x-w/2-.03,x+w/2+.03,0,d+.04,z1-.36,z1-.3,color);bx(f,x-w/2-.1,x+w/2+.1,0,d+.09,z1-.12,z1,color)
        for s in (-1,1):
            c=x+s*(w/2+.02);f.tube((c,-d-.02,z1-.2),(c,-d-.1,z1-.2),.1,n=8,slot='paint',color=color)
    on(m,a,b,fn)

def column(m,u,v,z0,z1,r,lod,color=TRIM):
    if lod:m.box(u-r,u+r,v-r,v+r,z0,z1,'paint',color,'du');return
    m.box(u-r*1.35,u+r*1.35,v-r*1.35,v+r*1.35,z0,z0+.09,'paint',color,'d')
    m.tube((u,v,z0+.09),(u,v,z0+.19),r*1.2,r*1.05,12,'paint',color,False)
    m.tube((u,v,z0+.19),(u,v,z0+(z1-z0)*.38),r*1.02,r,12,'paint',color,False)
    m.tube((u,v,z0+(z1-z0)*.38),(u,v,z1-.17),r,r*.82,12,'paint',color,False)
    m.tube((u,v,z1-.17),(u,v,z1-.09),r*.85,r*1.2,12,'paint',color,False)
    m.box(u-r*1.3,u+r*1.3,v-r*1.3,v+r*1.3,z1-.09,z1,'paint',color,'u')

def fluted(m,u,v,z0,z1,r,lod,color=WHITE):
    m.box(u-r,u+r,v-r,v+r,z0,z1,'paint',color,'du')
    if lod:return
    for a,b,e in ((z0,z0+.16,.05),(z1-.14,z1,.06)):m.box(u-r-e,u+r+e,v-r-e,v+r+e,a,b,'paint',color,'d' if a==z0 else 'u')
    for i in (-1,0,1):
        o=i*r*.55
        for s in (-1,1):
            y=v+s*(r+.004);P=[(u+o-.022,y,z0+.3),(u+o+.022,y,z0+.3),(u+o+.022,y,z1-.3),(u+o-.022,y,z1-.3)];m.poly(P if s<0 else P[::-1],'paint',WHITE2)
            x=u+s*(r+.004);P=[(x,v+o+.022,z0+.3),(x,v+o-.022,z0+.3),(x,v+o-.022,z1-.3),(x,v+o+.022,z1-.3)];m.poly(P if s<0 else P[::-1],'paint',WHITE2)

def up(m,pts,slot,color):
    """Roof face, turned to look upwards."""
    A=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]));m.poly(pts if A>0 else pts[::-1],slot,color)
def down(m,pts,slot,color):
    A=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]));m.poly(pts if A<0 else pts[::-1],slot,color)
def slab(m,poly,z0,z1,top,topslot,side=TRIM,lod=0,under=True):
    """Flat roof: polygon (counter-clockwise), white edge, its covering on top."""
    for a,b in zip(poly,poly[1:]+poly[:1]):m.poly([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],'paint',side)
    up(m,[(*p,z1) for p in poly],topslot,top)
    if under:down(m,[(*p,z0) for p in poly],'paint',TRIM2)

def pediment(m,a,b,z,h,lod,color=TRIM,face=YEL,out=.3,t=.2,slot='clapboard',back=0.):
    """Gable front over the line a to b (outside on the right): tympanum, level and sloping cornices."""
    def fn(f,L):
        f.poly([(0,0,z),(L,0,z),(L/2,0,z+h)],slot,face)
        bx(f,-out*.6+.025,L+out*.6-.025,0,out*.7,z-t*.8,z-.004,color,skip='')
        k=h/(L/2)
        for s in (0,1):
            x0,x1=(-out*.6,L/2) if not s else (L/2,L+out*.6)
            za,zb=(z-out*.6*k,z+h) if not s else (z+h,z-out*.6*k);e=s*.004
            P=[(x0,za),(x1,zb),(x1,zb+t),(x0,za+t)]
            f.poly([(x,-out-e,c) for x,c in P],'paint',color)
            f.poly([(x0,-out-e,za+t),(x1,-out-e,zb+t),(x1,back,zb+t),(x0,back,za+t)],'paint',color)
            f.poly([(x0,back,za),(x1,back,zb),(x1,-out-e,zb),(x0,-out-e,za)],'paint',TRIM2)
            ex,ez=(x0,za) if not s else (x1,zb)
            Q=[(ex,back,ez),(ex,-out-e,ez),(ex,-out-e,ez+t),(ex,back,ez+t)];f.poly(Q if not s else Q[::-1],'paint',color)
    on(m,a,b,fn)

def chimney(m,u,v,z0,z1,w,d,lod,pots=2):
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,z0,z1,'brick',BRICK,'d')
    if lod:return
    for i,e in enumerate((.04,.08)):m.box(u-w/2-e,u+w/2+e,v-d/2-e,v+d/2+e,z1-.3+i*.12,z1-.19+i*.12,'brick',BRICK2,'')
    m.box(u-w/2-.03,u+w/2+.03,v-d/2-.03,v+d/2+.03,z1,z1+.07,'concrete','#8f8a82','')
    for i in range(pots):
        x=u+(i-(pots-1)/2)*.3;m.tube((x,v,z1+.07),(x,v,z1+.36),.1,.085,8,'brick','#9a5a45')

def downpipe(m,a,b,x,z0,z1,color=TRIM2):
    def fn(f,L):
        f.tube((x,-.09,z0+.15),(x,-.09,z1),.045,n=6,slot='metal',color=color,caps=False)
        f.tube((x,-.09,z0+.15),(x,-.34,z0+.04),.045,n=6,slot='metal',color=color)
        for z in (z0+.6,(z0+z1)/2,z1-.4):bx(f,x-.07,x+.07,0,.13,z,z+.04,color,'metal')
    on(m,a,b,fn)

def lantern(m,u,v,z,drop=0.):
    if drop:m.tube((u,v,z+.3),(u,v,z+.3+drop),.012,n=4,slot='metal',color=IRON,caps=False)
    m.box(u-.11,u+.11,v-.11,v+.11,z,z+.28,'lit_glass','#c9b98a','')
    for x in (-.115,.115):
        for y in (-.115,.115):m.box(u+x-.012,u+x+.012,v+y-.012,v+y+.012,z-.01,z+.29,'metal',IRON,'')
    m.tube((u,v,z+.3),(u,v,z+.42),.17,.02,8,'metal',IRON)

# ------------------------------------------------------------ the house
UE,UW=13.35,3.0            # walls of the main block
RU,RZ,BZ,EZ=8.1,14.3,12.5,9.42
VS,VN=-9.73,5.6

def gambrel_top(c,half_wall,half_break,half_eave,eave,brk,ridge,x):
    """Height of a gambrel profile at distance x-c from its ridge."""
    d=abs(x-c)
    if d<=half_break:return ridge-(ridge-brk)*d/half_break
    return brk-(brk-eave)*(d-half_break)/(half_eave-half_break)

def main_z(u):return gambrel_top(RU,5.25,3.0,5.65,EZ,BZ,RZ,u)

def gable_profile(u0,u1,under=.06):
    xs=[u0]+[u for u in (RU-3.0,RU,RU+3.0) if u0<u<u1]+[u1]
    return [(u-u0,main_z(u)-under) for u in xs]

def house(m,lod):
    yel=YEL;g=lambda *p:low(*p)
    # ---- front (east)
    a,b=(UE,VS),(UE,VN);x=lambda v:v-VS
    ops=[W(x(-7.2),3.15,5.15,1.45),W(x(2.6),3.15,5.15,1.45),
         W(x(-7.2),6.4,8.1,1.4,cols=4,rows=4),W(x(2.6),6.4,8.1,1.4,cols=4,rows=4),
         W(x(-3.34),6.35,7.95,.64,cols=2,rows=2,casing=False),W(x(-2.35),6.35,7.95,1.02,rows=2,casing=False),W(x(-1.36),6.35,7.95,.64,cols=2,rows=2,casing=False),
         W(x(-3.45),3.85,5.05,.5,rows=1,casing=False),W(x(-2.85),3.85,5.05,.5,rows=1,casing=False),
         W(x(-1.2),2.02,4.2,1.05,kind='door',casing=False),W(x(-2.04),2.55,4.2,.32,rows=4,casing=False,sash=TRIM),W(x(-.36),2.55,4.2,.32,rows=4,casing=False,sash=TRIM),
         W(x(-7.2),1.42,1.82,1.1,cols=3,rows=1,casing=False),W(x(2.6),1.42,1.82,1.1,cols=3,rows=1,casing=False)]
    wall(m,a,b,g((UE,VS),(UE,VN)),EZ,lod,yel,ops,base=1.95)
    for v in (VS+.3,-5.0,.55,VN-.32):pilaster(m,a,b,x(v),2.07,8.66,lod)
    if not lod:
        def fn(f,L):
            def surround(a_,b_,z0,z1,posts,sill=True):
                for c,w in posts:bx(f,x(c)-w/2,x(c)+w/2,0,.045,z0,z1,TRIM)
                bx(f,x(a_),x(b_),0,.052,z1,z1+.14,TRIM);bx(f,x(a_)-.05,x(b_)+.05,0,.1,z1+.14,z1+.21,TRIM)
                if sill:bx(f,x(a_)-.04,x(b_)+.04,0,.11,z0-.09,z0,TRIM)
            surround(-3.76,-.94,6.35,7.95,((-3.71,.1),(-2.94,.16),(-1.77,.14),(-.99,.1)))
            surround(-3.8,-2.5,3.85,5.05,((-3.75,.1),(-3.15,.1),(-2.55,.1)))
            surround(-2.32,-.08,2.02,4.2,((-2.26,.12),(-1.8,.16),(-.6,.16),(-.14,.12)),False)
            # door case: little cornice, white boarding and a bench left of the door; the carved swags over the triple window
            bx(f,x(-2.32),x(-.08),0,.14,4.395,4.56,TRIM)
            for c in (-2.04,-.36):bx(f,x(c)-.2,x(c)+.2,0,.05,1.96,2.549,TRIM)
            bx(f,x(-1.73),x(-.67),0,.047,1.96,2.018,STEP,'concrete')
            bx(f,x(-4.2),x(-2.5),0,.04,2.1,3.66,TRIM);bx(f,x(-4.05),x(-2.6),.04,.46,2.42,2.5,TRIM2)
            for c in (-4.0,-2.65):bx(f,x(c)-.05,x(c)+.05,.04,.4,2.0,2.42,TRIM2)
            bx(f,x(-3.95),x(-.75),0,.04,8.16,8.56,TRIM)
            for c in (-3.34,-1.36):
                for r,z in ((.15,8.36),(.08,8.36)):f.tube((x(c),-.04-(.15-r)*.1,z),(x(c),-.055-(.15-r)*.2,z),r,n=12,slot='paint',color=TRIM2 if r>.1 else TRIM)
            P=[(-2.95,8.45),(-2.65,8.31),(-2.35,8.27),(-2.05,8.31),(-1.75,8.45)]
            for (p,q),(r,s) in zip(P,P[1:]):f.tube((x(p),-.07,q),(x(r),-.07,s),.045,n=6,slot='paint',color=TRIM2)
        on(m,a,b,fn)
    # ---- south end with its gambrel gable
    a,b=(UW,VS),(UE,VS);x=lambda u:u-UW;top=gable_profile(UW,UE)
    top=[(0,main_z(UW)-.06)]+top[1:]
    ops=[W(x(4.0),6.4,8.05,1.1,cols=3,rows=4),W(x(7.4),6.4,8.05,1.2,cols=3,rows=4),
         W(x(6.6),9.9,11.35,1.0,cols=2,rows=2),W(x(9.6),9.9,11.35,1.0,cols=2,rows=2),W(x(8.1),12.35,13.1,.7,cols=2,rows=1,cw=.09),
         W(x(7.4),3.2,5.1,1.2)]
    wall(m,a,b,g((UW,VS),(8,VS))+.12,top,lod,yel,[o for o in ops if o['z0']>6 ],base=1.95)
    # ---- north end above the wing
    a,b=(UE,VN),(UW,VN);x=lambda u:UE-u
    top=[(UE-u-0,z) for u,z in [(u+UW,z) for u,z in gable_profile(UW,UE)]][::-1]
    ops=[W(x(9.9),10.0,11.4,1.0,cols=2,rows=2),W(x(6.4),10.0,11.4,1.0,cols=2,rows=2),W(x(12.4),6.4,8.0,.9),W(x(4.4),6.4,8.0,1.0),W(x(4.4),3.2,5.1,1.0),
         W(x(12.4),3.2,5.1,.9)]
    wall(m,a,b,g((UW,VN),(UE,VN)),top,lod,yel,ops,base=1.95)
    for p,q,xs in (((UW,VS),(UE,VS),(.28,UE-UW-.3)),((UE,VN),(UW,VN),(.3,))):
        for c in xs:pilaster(m,p,q,c,2.07,8.66,lod,w=.46,d=.09)
    # ---- back (west)
    a,b=(UW,VN),(UW,VS+.02);x=lambda v:VN-v
    ops=[W(x(4.55),3.2,5.1,1.0),W(x(4.55),6.4,8.0,1.0),W(x(1.9),6.6,8.1,1.1,cols=3,rows=2),W(x(-.4),7.0,8.4,.8),W(x(-2.2),6.6,8.1,1.1,cols=3,rows=2)]
    wall(m,a,b,g((UW,VN),(UW,0),(UW,VS)),EZ,lod,YEL2,ops,base=1.3)
    # cornices round the eaves
    band(m,[(UE,VS),(UE,-5.3)],8.66,9.4,.36,lod=lod);band(m,[(UE,.65),(UE,VN)],8.66,9.4,.36,lod=lod)
    band(m,[(UE,-5.3),(UE,.65)],8.66,9.34,.36,lod=lod)
    band(m,[(UW,VN),(UW,3.6)],8.66,9.4,.34,lod=lod);band(m,[(UW,VS),(UE,VS)],8.7,9.36,.22,lod=lod);band(m,[(UE,VN),(UW,VN)],8.7,9.36,.22,lod=lod)
    # gambrel roof
    v0,v1=VS-.25,VN+.18
    P=[(RU-5.65,EZ),(RU-3.0,BZ),(RU,RZ),(RU+3.0,BZ),(RU+5.65,EZ)]
    for (ua,za),(ub,zb) in zip(P,P[1:]):
        up(m,[(ua,v0,za),(ub,v0,zb),(ub,v1,zb),(ua,v1,za)],'roof_slate',SLATE if ua>=RU-3.1 and ub<=RU+3.1 else SLATE2)
        down(m,[(ua,v0,za-.14),(ub,v0,zb-.14),(ub,v1,zb-.14),(ua,v1,za-.14)],'paint',TRIM2)
        for v,s in ((v0,1),(v1,-1)):
            q=[(ua,v,za-.2),(ub,v,zb-.2),(ub,v,zb),(ua,v,za)];m.poly(q if s>0 else q[::-1],'paint',TRIM)
    for u,z,s in ((RU-5.65,EZ,-1),(RU+5.65,EZ,1)):
        q=[(u,v0,z-.14),(u,v1,z-.14),(u,v1,z),(u,v0,z)];m.poly(q if s>0 else q[::-1],'paint',TRIM)
    for u in (RU-3.0,RU+3.0):m.box(u-.07,u+.07,v0-.02,v1+.02,BZ-.03,BZ+.09,'paint',TRIM,'d')
    m.box(RU-.1,RU+.1,v0-.01,v1+.01,RZ-.04,RZ+.06,'metal','#5d6167','d')

    # ---- front gable over the triple window
    gv,hw=-2.35,2.95;gz,pk=9.5,12.3;uf=13.68
    pediment(m,(uf,gv-hw),(uf,gv+hw),gz,pk-gz,lod,out=.32,t=.22,back=.02)
    for s in (-1,1):
        up(m,[(10.9,gv,pk+.19),(uf+.3,gv,pk+.19),(uf+.3,gv+s*(hw+.19),gz+.04),(10.9,gv+s*(hw+.19),gz+.04)],'roof_slate',SLATE)
    def oculus(f,L):
        c=hw;z=10.55;n=16
        O=[(c+.36*math.cos(2*math.pi*i/n),z+.5*math.sin(2*math.pi*i/n)) for i in range(n)]
        I=[(c+.24*math.cos(2*math.pi*i/n),z+.37*math.sin(2*math.pi*i/n)) for i in range(n)]
        for p,q,r,s in zip(O,O[1:]+O[:1],I[1:]+I[:1],I):f.poly([(p[0],-.06,p[1]),(q[0],-.06,q[1]),(r[0],-.06,r[1]),(s[0],-.06,s[1])],'paint',TRIM)
        f.poly([(x,-.02,zz) for x,zz in I],'glass',GLASS)
        if not lod:
            bx(f,c-.015,c+.015,.02,.035,z-.37,z+.37,TRIM);bx(f,c-.24,c+.24,.02,.04,z-.015,z+.015,TRIM)
            for dx,dz,w,h in ((0,.56,.14,.18),(0,-.56,.14,.18),(.45,0,.2,.12),(-.45,0,.2,.12)):bx(f,c+dx-w/2,c+dx+w/2,0,.075,z+dz-h/2,z+dz+h/2,TRIM)
    on(m,(uf,gv-hw),(uf,gv+hw),oculus)
    # ---- the two front dormers
    for dv in (-7.25,2.75):
        uf,hw=13.25,1.0
        wall(m,(uf,dv-hw),(uf,dv+hw),EZ-.1,11.35,lod,yel,[W(hw,10.08,11.12,1.08,cols=3,rows=2,cw=.1,depth=.06)])
        wall(m,(11.0,dv-hw),(uf,dv-hw),EZ-.1,11.35,lod,yel);wall(m,(uf,dv+hw),(11.0,dv+hw),EZ-.1,11.35,lod,yel)
        for v in (dv-hw+.14,dv+hw-.14):pilaster(m,(uf,dv-hw),(uf,dv+hw),v-(dv-hw),EZ,11.34,lod,w=.22,d=.06)
        pediment(m,(uf+.01,dv-hw-.08),(uf+.01,dv+hw+.08),11.38,.84,lod,out=.22,t=.14,back=.02)
        for s in (-1,1):
            up(m,[(10.6,dv,12.36),(uf+.2,dv,12.36),(uf+.2,dv+s*(hw+.22),11.45),(10.6,dv+s*(hw+.22),11.45)],'roof_slate',SLATE)

    # ---- south-west cross wing with its own gambrel
    cv=-6.4
    def wz(v):return gambrel_top(cv,0,2.3,3.55,9.42,11.9,12.8,v)
    va,vb=VS,-3.15;uw=.62
    top=[(0,wz(vb)-.06),(vb-(cv+2.3),11.84),(vb-cv,12.74),(vb-(cv-2.3),11.84),(vb-va,wz(va)-.06)]
    ops=[W(vb-(-4.6),6.4,8.05,1.0,cols=3,rows=4),W(vb-(-7.9),6.4,8.05,1.0,cols=3,rows=4),W(vb-cv,10.0,11.4,1.1,cols=3,rows=2),
         W(vb-(-4.4),3.1,5.0,1.0),W(vb-(-7.6),3.0,5.0,1.0)]
    wall(m,(uw,vb),(uw,va),g((uw,va),(uw,vb)),top,lod,yel,ops,base=.95)
    wall(m,(uw,va),(UW,va),g((uw,va),(3,va)),EZ,lod,yel,[W(1.15,6.4,8.05,1.0,cols=3,rows=4)],base=.95)
    wall(m,(UW,vb),(uw,vb),5.7,EZ,lod,yel,[W(1.2,6.5,8.0,.9)])
    band(m,[(uw,vb),(uw,va),(UW,va)],8.7,9.38,.28,lod=lod);band(m,[(UW,vb),(uw,vb)],8.7,9.38,.24,lod=lod)
    pilaster(m,(uw,vb),(uw,va),.25,5.85,8.7,lod,w=.4,d=.08);pilaster(m,(uw,vb),(uw,va),vb-va-.25,1.85,8.7,lod,w=.4,d=.08)
    V=[(cv-3.55,9.42),(cv-2.3,11.9),(cv,12.8),(cv+2.3,11.9),(cv+3.55,9.42)]
    for (p,za),(q,zb) in zip(V,V[1:]):
        ue=8.0 if max(za,zb)>12 else 6.0
        up(m,[(uw-.25,p,za),(ue,p,za),(ue,q,zb),(uw-.25,q,zb)],'roof_slate',SLATE)
        down(m,[(uw-.25,p,za-.13),(UW,p,za-.13),(UW,q,zb-.13),(uw-.25,q,zb-.13)],'paint',TRIM2)
        k=[(uw-.25,p,za-.2),(uw-.25,q,zb-.2),(uw-.25,q,zb),(uw-.25,p,za)];m.poly(k[::-1],'paint',TRIM)
    for p,s in ((V[0][0],-1),(V[-1][0],1)):
        k=[(uw-.25,p,9.3),(UW,p,9.3),(UW,p,9.42),(uw-.25,p,9.42)];m.poly(k if s<0 else k[::-1],'paint',TRIM)

    # ---- flat-roofed dormer on the back
    wall(m,(2.95,3.55),(2.95,-3.1),EZ-.1,11.5,lod,yel,[W(3.55-v,9.85,11.0,.85,cols=2,rows=2,cw=.1) for v in (-1.9,.2,2.3)])
    wall(m,(5.6,3.55),(2.95,3.55),EZ-.1,11.5,lod,yel);wall(m,(2.95,-3.1),(5.6,-3.1),EZ-.1,11.5,lod,yel)
    slab(m,[(2.7,-3.3),(5.8,-3.3),(5.8,3.75),(2.7,3.75)],11.5,11.72,RUB,'roof_membrane',lod=lod)

    chimney(m,6.4,-6.5,11.6,15.75,.75,.85,lod);chimney(m,3.9,1.0,11.0,15.2,.85,.7,lod)

    # ---- south bay: three sides, two storeys
    B=[(8.55,VS),(9.62,-10.96),(11.68,-10.96),(12.65,VS)]
    for p,q in zip(B,B[1:]):
        L=math.dist(p,q);w=min(1.0,L-.5)
        wall(m,p,q,g(p,q),5.15,lod,yel,[W(L/2,2.9,4.6,w,cw=.09)],base=1.95)
    for p in B[1:3]:m.box(p[0]-.09,p[0]+.09,p[1]-.09,p[1]+.09,2.07,5.15,'paint',TRIM,'du')
    band(m,B,5.05,5.6,.24,lod=lod)
    slab(m,[(8.3,VS),(9.5,-11.14),(11.8,-11.14),(12.9,VS)],5.6,5.8,RUB,'roof_membrane',lod=lod)

    # ---- glazed south porch room
    S=[(1.05,VS),(1.05,-11.5),(6.84,-11.5),(6.84,VS)]
    for p,q in zip(S,S[1:]):
        L=math.dist(p,q);n=1 if L<2.5 else 4;w=(L-.3)/n
        wall(m,p,q,g(p,q),5.05,lod,TRIM,[W(.15+w*(i+.5),2.75,4.75,w-.22,cols=2,rows=3,cw=.07) for i in range(n)],base=1.9)
    band(m,S,5.05,5.6,.24,lod=lod)
    slab(m,[(.85,VS),(.85,-11.7),(7.05,-11.7),(7.05,VS)],5.6,5.8,RUB,'roof_membrane',lod=lod)

    # ---- rear ell, two storeys, flat roof
    E=[(3.0,3.55),(-.8,3.55),(-.8,-4.25),(.62,-4.25)]
    wall(m,E[0],E[1],g((0,4)),5.55,lod,yel,[W(1.9,3.1,4.8,1.0)],base=.95)
    wall(m,E[1],E[2],g((-1,3),(-1,-4)),5.55,lod,yel,[W(3.55-v,3.2,4.85,.95) for v in (1.8,-.6,-2.8)],base=.95)
    wall(m,E[2],E[3],g((0,-4)),5.55,lod,yel,base=.95)
    wall(m,(.62,-4.25),(.62,-3.15),g((.6,-4)),5.55,lod,yel,base=.95)
    band(m,E,5.2,5.72,.2,lod=lod)
    slab(m,[(-1.04,-4.49),(3.0,-4.49),(3.0,3.79),(-1.04,3.79)],5.66,5.82,RUB,'roof_membrane',lod=lod)

    # ---- north wing, three storeys with cut corners and a flat roof
    N=[(11.8,VN),(11.8,8.6),(10.8,9.6),(7.8,9.6),(6.8,8.6),(6.8,6.99),(3.2,6.99),(3.2,VN)]
    for i,(p,q) in enumerate(zip(N,N[1:])):
        L=math.dist(p,q)
        ops=[]
        if L>2.4:ops=[W(L*t,z0,z1,.95) for t in (.28,.72) for z0,z1 in ((3.0,4.6),(6.3,7.9))]
        elif L>1.2:ops=[W(L/2,6.3,7.9,.7)]
        wall(m,p,q,g(p,q),9.0,lod,yel,ops,base=1.35)
    band(m,N,8.45,9.05,.26,lod=lod)
    slab(m,[(11.98,VN),(11.98,8.7),(10.9,9.8),(7.7,9.8),(6.6,8.7),(6.6,7.18),(3.0,7.18),(3.0,VN)],9.05,9.18,RUB,'roof_membrane',lod=lod,under=False)

    # ---- side porch at the north-east corner
    floor=1.95
    slab(m,[(11.82,VN+.02),(13.3,VN+.02),(13.3,9.5),(11.82,9.5)],floor-.14,floor,DECK,'wood',lod=lod)
    wall(m,(13.28,VN+.02),(13.28,9.48),g((13.3,6),(13.3,9)),floor-.15,lod,GRAN,slot='stone')
    wall(m,(13.28,9.48),(11.8,9.48),g((12,9.5)),floor-.15,lod,GRAN,slot='stone')
    for u,v in ((13.14,7.3),(13.14,9.34),(11.98,9.34)):column(m,u,v,floor,5.0,.14,lod)
    band(m,[(13.3,VN+.02),(13.3,9.3),(11.82,9.3)],4.98,5.53,.17,lod=lod)
    slab(m,[(11.82,VN+.02),(13.48,VN+.02),(13.48,9.68),(11.82,9.68)],5.5,5.68,RUB,'roof_membrane',lod=lod)
    if not lod:
        for a_,b_ in (((13.14,VN+.1),(13.14,7.16)),((13.14,7.44),(13.14,9.2))):rail(m,a_,b_,floor,.85)

    # ---- porte-cochere: square fluted columns, a drive underneath
    for u,v in ((7.15,14.25),(12.95,14.25),(7.15,11.6),(12.95,11.6),(7.15,9.95),(12.95,9.95)):
        fluted(m,u,v,gnd(u,v)-.2,4.7,.2,lod,TRIM)
    C=[(13.25,9.7),(13.25,14.55),(6.85,14.55),(6.85,9.7)]
    band(m,C,4.66,5.55,.28,lod=lod)
    slab(m,[(13.3,9.66),(13.3,14.6),(6.8,14.6),(6.8,9.66)],5.5,5.68,RUB,'roof_membrane',lod=lod,under=False)
    down(m,[(u,v,4.9) for u,v in C],'paint',TRIM2)
    for a_,b_ in zip(C[::-1],C[::-1][1:]):on(m,a_,b_,lambda f,L:quad(f,0,L,4.66,5.0,0,TRIM))
    if not lod:lantern(m,10.05,12.1,4.36,.22)

    # ---- front portico and steps
    zg=1.2
    for p,q in (((13.36,-4.45),(17.82,-4.45)),((17.82,-4.45),(17.82,.3)),((17.82,.3),(13.36,.3))):
        wall(m,p,q,g(p,q),floor-.14,lod,TRIM2,slot='paint')
        if not lod:
            def skirt(f,L):
                n=int(L/.16)
                for i in range(n):x=.1+(L-.2)*(i+.5)/n;bx(f,x-.012,x+.012,0,.008,zg+.08,floor-.24,'#5a5750')
            on(m,p,q,skirt)
    slab(m,[(13.36,-4.55),(17.95,-4.55),(17.95,.4),(13.36,.4)],floor-.14,floor,DECK,'wood',lod=lod)
    for v,s in ((-4.14,1),(0.0,-1)):
        for u,vv in ((17.52,v),(17.52,v+s*.46),(17.02,v)):column(m,u,vv,floor,5.02,.15,lod)
        column(m,13.6,v,floor,5.02,.13,lod)
    P=[(13.36,-4.4),(17.75,-4.4),(17.75,.25),(13.36,.25)]
    band(m,P,4.99,5.72,.26,lod=lod)
    for a_,b_ in zip(P[::-1],P[::-1][1:]):on(m,a_,b_,lambda f,L:quad(f,0,L,4.99,5.3,0,TRIM))
    slab(m,[(13.36,-4.62),(18.0,-4.62),(18.0,.47),(13.36,.47)],5.7,5.82,RUB,'roof_membrane',lod=lod,under=False)
    down(m,[(u,v,5.24) for u,v in ((13.36,-4.4),(17.75,-4.4),(17.75,.25),(13.36,.25))],'paint',TRIM2)
    if not lod:
        for u,v in ((17.72,-4.34),(17.72,.19)):
            m.box(u-.16,u+.16,v-.16,v+.16,5.822,6.2,'paint',TRIM,'d');m.lathe([(.05,6.2),(.13,6.32),(.11,6.45),(.04,6.52),(.06,6.6),(0,6.68)],10,(u,v),'paint',TRIM)
        lantern(m,16.3,-2.05,4.3,.6)
        m.box(13.42,14.25,-1.85,-.55,floor+.002,floor+.025,'paint','#3b332b','d')
    # five risers down to the walk
    n=5;rise=(floor-zg)/n
    for i in range(n-1):
        z=floor-rise*(i+1);u0=17.95+.33*i
        m.box(u0,u0+.36,-3.85,-.35,zg-.5,z,'stone','#a5a196','ld')
    for v in (-4.12,-.08):
        m.box(17.96,19.0,v-.2,v+.2,zg-.5,zg+.42,'stone',GRAN,'ld')
        if not lod:m.box(17.94,19.04,v-.23,v+.23,zg+.42,zg+.5,'stone',STEP,'')

def rail(m,a,b,z,h,color=TRIM):
    def fn(f,L):
        bx(f,0,L,-.04,.04,z+h-.07,z+h,color,skip='');bx(f,0,L,-.028,.028,z+.1,z+.16,color,skip='')
        n=max(1,int(L/.16))
        for i in range(1,n):x=L*i/n;bx(f,x-.018,x+.018,-.018,.018,z+.16,z+h-.07,color,skip='du')
    on(m,a,b,fn)

# ------------------------------------------------------------ the museum behind
def mz(u):
    """Low gable roof of the museum."""
    return 3.15+(u+6)*.215 if u<=-6 else max(2.2,3.15-(u+6)*.19)

def mwall(m,p,q,lod,ops=(),zg=None):
    """Museum wall under the low roof."""
    L=math.dist(p,q);us=[p[0]+(q[0]-p[0])*i/12 for i in range(13)]
    for c in (-6.,):
        if min(p[0],q[0])<c<max(p[0],q[0]):us.append(c)
    us=sorted(set(us),reverse=q[0]<p[0])
    top=[(abs(u-p[0]),mz(u)-.08) for u in us] if abs(q[0]-p[0])>.1 else mz(p[0])-.08
    zg=low(p,q) if zg is None else zg
    wall(m,p,q,zg,top,lod,WHITE,ops,base=(gnd(*p)+gnd(*q))/2+.3,basecol=FIELD)

def panels(m,p,q,z0,z1,lod,n):
    """Sunk panels of the flush-boarded museum walls: thin raised mouldings."""
    if lod:return
    def fn(f,L):
        for i in range(n):
            a,b=L*i/n+.14,L*(i+1)/n-.14
            for c,d_,e,g_ in ((a,b,z0,z0+.06),(a,b,z1-.06,z1),(a,a+.06,z0+.06,z1-.06),(b-.06,b,z0+.06,z1-.06)):bx(f,c,d_,0,.025,e,g_,TRIM)
    on(m,p,q,fn)

def museum(m,lod):
    g=gnd
    # link wall between the two porches, panelled
    mwall(m,(-10.62,-9.15),(-8.36,-9.15),lod);panels(m,(-10.62,-9.15),(-8.36,-9.15),-.3,1.55,lod,2)
    # entrance wall behind the door porch: double doors with diamond glazing
    a,b=(-8.36,-9.14),(-3.4,-9.14);fl=-.8
    ops=[W(-5.88-a[0]-.62,fl+.02,1.62,1.18,kind='panel',leaf=WHITE,casing=False,depth=.09),W(-5.88-a[0]+.62,fl+.02,1.62,1.18,kind='panel',leaf=WHITE,casing=False,depth=.09)]
    mwall(m,a,b,lod,ops)
    if not lod:
        def doors(f,L):
            c=-5.88-a[0]
            for s in (-1,1):
                x0,x1=c+s*.62-.59,c+s*.62+.59;D=-.09
                quad(f,x0+.14,x1-.14,fl+.34,1.46,D+.012,GLASS,'glass');diamonds(f,x0+.14,x1-.14,fl+.34,1.46,D+.03,WHITE,3,.05)
                bx(f,(x0+x1)/2-.022,(x0+x1)/2+.022,D+.012,D+.028,fl+.34,1.46,WHITE)
                for z in (fl+.34+(1.46-fl-.34)/3,fl+.34+2*(1.46-fl-.34)/3):bx(f,x0+.14,x1-.14,D+.012,D+.04,z-.022,z+.022,WHITE)
                for u0,u1,z0,z1 in ((x0+.08,x0+.14,fl+.28,1.52),(x1-.14,x1-.08,fl+.28,1.52),(x0+.14,x1-.14,fl+.28,fl+.34),(x0+.14,x1-.14,1.46,1.52)):bx(f,u0,u1,D,D+.035,z0,z1,TRIM)
                bx(f,x0+.14,x1-.14,D,D+.025,fl+.08,fl+.22,WHITE2)
                h=c+s*.1;bx(f,h-.025,h+.025,D+.03,D+.09,fl+.98,fl+1.2,'#b7a46a','metal')
            bx(f,c-1.36,c-1.21,0,.06,fl,1.62,TRIM);bx(f,c+1.21,c+1.36,0,.06,fl,1.62,TRIM);bx(f,c-1.4,c+1.4,0,.1,1.62,1.82,TRIM);bx(f,c-1.21,c+1.21,-.09,.05,fl-.001,fl+.012,STEP,'concrete')
        on(m,a,b,doors)
    mwall(m,(-3.4,-9.12),(-1.97,-9.11),lod);mwall(m,(-1.97,-9.11),(-1.97,-6.06),lod,[W(1.5,.1,1.4,.8)])
    mwall(m,(-1.97,-6.06),(-.83,-6.06),lod);mwall(m,(-.83,-6.06),(-.83,-4.25),lod)
    # link and north end
    mwall(m,(3.2,6.972),(1.65,6.972),lod);mwall(m,(1.65,6.99),(1.65,9.49),lod,[W(1.25,.3,1.5,1.0)]);mwall(m,(1.65,9.49),(-.15,9.49),lod)
    mwall(m,(-.15,9.49),(-.15,12.02),lod)
    a,b=(-.15,12.02),(-11.87,12.02)
    mwall(m,a,b,lod,[W(2.2,-.1,1.2,1.0),W(5.85,-.2,1.9,.95,kind='door',leaf='#d8d6cc',raise_='#c9c7bd',cw=.09),W(9.3,-.1,1.2,1.0)])
    mwall(m,(-11.87,12.02),(-11.86,5.69),lod,[W(1.6,-.2,1.2,.9),W(4.4,-.2,1.2,.9)])
    mwall(m,(-11.8,-.53),(-11.8,-4.11),lod,[W(1.8,-.3,1.1,1.1,cols=2)])
    mwall(m,(-11.8,-4.11),(-10.62,-4.11),lod)
    # roof: two very flat slopes with white edges
    for u0,u1,v0,v1 in ((-12.05,-10.62,-4.11,12.2),(-10.62,-6.0,-9.32,12.2),(-6.0,-.95,-9.32,12.2)):
        up(m,[(u0,v0,mz(u0)),(u1,v0,mz(u1)),(u1,v1,mz(u1)),(u0,v1,mz(u0))],'roof_membrane',RUB)
    for u0,u1,v0,v1 in ((-.95,.0,-6.2,3.55),(-.95,.0,9.6,12.2),(-.95,1.85,6.99,9.6),(-.95,3.0,3.55,6.99),(3.0,3.2,5.6,6.99)):
        up(m,[(u0,v0,2.2),(u1,v0,2.2),(u1,v1,2.2),(u0,v1,2.2)],'roof_membrane',RUB)
        for p_,q_ in (((u0,v0),(u1,v0)),((u1,v0),(u1,v1)),((u1,v1),(u0,v1))):
            if v1 not in(3.55,12.2) and (u1>-.01 and (u1-u0)>1.5 or abs(u1-.0)<.01):on(m,p_,q_,lambda f,L:quad(f,0,L,2.02,2.2,.022,TRIM))
    def edge(p,q,za,zb,t=.22):
        m.poly([(*p,za-t),(*q,zb-t),(*q,zb+.02),(*p,za+.02)],'paint',TRIM)
    edge((-12.05,12.2),(-12.05,-4.11),mz(-12.05),mz(-12.05))
    for u0,u1 in ((-6,-12.05),(-.15,-6)):edge((u0,12.2),(u1,12.2),mz(u0),mz(u1))
    edge((-.15,12.2),(-.15,9.6),2.2,2.2)
    for u0,u1 in ((-10.62,-6),(-6,-.83)):edge((u0,-9.32),(u1,-9.32),mz(u0),mz(u1))
    # the step up from the western porch roof to the main roof
    mwall_top=mz(-10.62)-.03
    m.poly([(-10.625,-4.11,1.3),(-10.625,-9.32,1.3),(-10.625,-9.32,mwall_top),(-10.625,-4.11,mwall_top)],'paint',WHITE)
    # skylights seen from the air
    for u,v,w in ((-9.6,7.6,.62),(-6.5,9.9,.62),(-3.9,9.0,.62),(-6.3,5.9,.9),(-3.4,5.4,.62),(-9.2,4.6,.62),(-9.3,.9,1.35),(-3.1,1.0,1.35),(-8.0,-4.2,.62),(-3.3,-3.4,.62)):
        z=max(mz(u-w/2),mz(u+w/2))
        m.box(u-w/2,u+w/2,v-.75,v+.75,mz(u)-.1,z+.12,'metal','#c5c8c8','d')
        up(m,[(u-w/2+.08,v-.67,z+.125),(u+w/2-.08,v-.67,z+.125),(u+w/2-.08,v+.67,z+.125),(u-w/2+.08,v+.67,z+.125)],'glass','#8fa3ac')
        if not lod and w>1:m.box(u-.04,u+.04,v-.7,v+.7,z+.12,z+.15,'metal','#c5c8c8','d')
    chimney(m,-5.9,11.0,2.6,4.9,.7,.6,lod,2);chimney(m,-5.0,-6.4,2.5,4.0,1.3,.55,lod,4)

    # ---- glazed lean-to on the west
    zr=lambda u:.55+(u+15.64)/(15.64-11.87)*.9
    for p,q in (((-11.87,5.69),(-15.64,5.69)),((-15.64,5.69),(-15.64,-.53)),((-15.64,-.53),(-11.8,-.53))):
        L=math.dist(p,q);top=[(0,zr(p[0])-.06),(L,zr(q[0])-.06)];n=4 if L>5 else 2
        hi=min(zr(p[0]),zr(q[0]))-.16
        wall(m,p,q,low(p,q),top,lod,WHITE,[W((i+.5)*L/n,-.45,hi,L/n-.34,cols=2,rows=2,cw=.07,depth=.06) for i in range(n)],base=-.9,basecol=FIELD)
    up(m,[(-15.85,-.7,zr(-15.85)),(-11.85,-.7,zr(-11.85)),(-11.85,5.85,zr(-11.85)),(-15.85,5.85,zr(-15.85))],'glass','#7f949c')
    for p,q in (((-15.85,5.85),(-15.85,-.7)),((-15.85,-.7),(-11.85,-.7)),((-11.85,5.85),(-15.85,5.85))):
        m.poly([(*p,zr(p[0])-.16),(*q,zr(q[0])-.16),(*q,zr(q[0])+.01),(*p,zr(p[0])+.01)],'paint',TRIM)
    if not lod:
        for i in range(8):
            v=-.6+6.35*i/7
            a_,b_=(-15.8,v,zr(-15.8)+.03),(-11.9,v,zr(-11.9)+.03);m.tube(a_,b_,.04,n=4,slot='paint',color=TRIM)

    # ---- west temple porch with the garage door
    g0=-1.36;u0,u1=-15.83,-10.62;vf=-12.34;vw=-11.3
    a,b=(u0,vw),(u1,vw)
    wall(m,a,b,low(a,b),1.05,lod,WHITE,[W(2.3,g0+.02,g0+2.14,2.7,kind='garage',leaf=WHITE,cw=.1,depth=.1),
        W(4.42,g0+.02,g0+2.12,.9,kind='door',leaf=WHITE,raise_=WHITE2,cw=.07)],slot='clapboard')
    wall(m,(u0,-4.11),(u0,vw),low((u0,-4),(u0,-11)),1.4,lod,WHITE,[W(2.2,-.4,.8,1.0),W(5.2,-.4,.8,1.0)],base=g0+.3,basecol=FIELD)
    wall(m,(u1,vw),(u1,-9.15),low((u1,-10)),1.4,lod,WHITE,base=g0+.3,basecol=FIELD)
    wall(m,(-11.8,-4.11),(u0,-4.11),low((u0,-4)),1.42,lod,WHITE,base=g0+.3,basecol=FIELD)
    for u in (-15.5,-14.82,-11.66,-10.96):column(m,u,vf+.22,g0+.06,1.02,.15,lod,WHITE)
    m.box(u0,u1,-12.42,vw,g0-.4,g0+.06,'concrete',STEP,'d')
    band(m,[(u0,vw),(u0,vf),(u1,vf),(u1,vw)],1.0,1.52,.16,WHITE,lod)
    on(m,(u0,vf),(u1,vf),lambda f,L:quad(f,0,L,1.0,1.32,0,WHITE))
    down(m,[(u,v,1.28) for u,v in ((u0,vf),(u1,vf),(u1,vw),(u0,vw))],'paint',TRIM2)
    cu=(u0+u1)/2
    pediment(m,(u0,vf-.005),(u1,vf-.005),1.56,.55,lod,WHITE,WHITE,out=.24,t=.14,slot='wood',back=.02)
    for s in (-1,1):up(m,[(cu,-12.5,2.26),(cu,-4.11,2.26),(cu+s*2.82,-4.11,1.62),(cu+s*2.82,-12.5,1.62)],'roof_membrane',RUB)
    for s in (-1,1):
        a_,b_=(cu+s*2.82,-4.11),(cu,-4.11)
        k=[(a_[0],-4.11,1.4),(b_[0],-4.11,1.4),(b_[0],-4.11,2.26),(a_[0],-4.11,1.62)];m.poly(k if s>0 else k[::-1],'paint',WHITE)
        k=[(cu+s*2.82,-12.3,1.45),(cu+s*2.82,-4.11,1.45),(cu+s*2.82,-4.11,1.62),(cu+s*2.82,-12.3,1.62)];m.poly(k if s>0 else k[::-1],'paint',TRIM)

    # ---- east temple porch over the entrance
    u0,u1=-8.36,-3.4;vf=-12.38;vb=-9.14;fl=-.8
    for u in (-8.02,-7.32,-4.44,-3.74):column(m,u,vf+.24,fl,1.94,.17,lod,WHITE)
    for u in (-8.14,-3.62):
        if not lod:m.box(u-.14,u+.14,vb-.08,vb,fl,1.94,'paint',WHITE,'b')
    slab(m,[(u0,-12.45),(u1,-12.45),(u1,vb),(u0,vb)],fl-.18,fl,STEP,'stone',STEP,lod,under=False)
    wall(m,(u0+.03,-12.42),(u1-.03,-12.42),low((u0,-12.4),(u1,-12.4)),fl-.18,lod,FIELD,slot='stone')
    band(m,[(u0,vb),(u0,vf),(u1,vf),(u1,vb)],1.94,2.46,.16,WHITE,lod)
    on(m,(u0,vf),(u1,vf),lambda f,L:quad(f,0,L,1.94,2.25,0,WHITE))
    down(m,[(u,v,2.2) for u,v in ((u0,vf),(u1,vf),(u1,vb),(u0,vb))],'paint',TRIM2)
    cu=(u0+u1)/2
    pediment(m,(u0,vf-.005),(u1,vf-.005),2.5,.62,lod,WHITE,WHITE,out=.24,t=.15,slot='wood',back=.02)
    for s in (-1,1):
        up(m,[(cu,-12.55,3.27),(cu,vb+.6,3.27),(cu+s*2.69,vb+.6,2.56),(cu+s*2.69,-12.55,2.56)],'roof_membrane',RUB)
        k=[(cu+s*2.69,-12.3,2.4),(cu+s*2.69,vb+.6,2.4),(cu+s*2.69,vb+.6,2.56),(cu+s*2.69,-12.3,2.56)];m.poly(k if s>0 else k[::-1],'paint',TRIM)
    k=[(cu-2.69,vb+.6,2.3),(cu+2.69,vb+.6,2.3),(cu+2.69,vb+.6,2.56),(cu,vb+.6,3.27),(cu-2.69,vb+.6,2.56)];m.poly(k[::-1],'paint',WHITE)
    # step, path lamps
    m.box(-7.2,-4.55,-12.82,-12.45,low((-6,-12.6)),fl-.09,'stone',STEP,'b')
    for u in (-7.66,-4.1):
        z=gnd(u,-12.7)-.1
        m.tube((u,-12.72,z),(u,-12.72,z+1.75),.05,.035,8,'metal',IRON,False)
        m.lathe([(.03,z+1.75),(.17,z+1.87),(.18,z+2.0),(.1,z+2.1),(0,z+2.13)],10,(u,-12.72),'lit_glass','#e8e6da')

def services(m):
    """Things at the back: downpipes, meters, a cellar hatch, vents."""
    downpipe(m,(UW,VN),(UW,VS),.35,1.95,8.7);downpipe(m,(UE,VN),(UW,VN),.75,1.95,8.7);downpipe(m,(UE,VS),(UE,VN),.72,gnd(13.4,-9),8.66)
    downpipe(m,(-.15,12.02),(-11.87,12.02),.3,gnd(-.2,12),2.0);downpipe(m,(-.15,12.02),(-11.87,12.02),11.4,gnd(-11.8,12),1.75)
    def meters(f,L):
        z=gnd(-.8,2)+1.1
        for i in range(2):
            x=.45+i*.45;bx(f,x-.16,x+.16,0,.13,z,z+.46,'#8e9294','metal');f.tube((x,-.13,z+.28),(x,-.2,z+.28),.11,n=10,slot='glass',color='#56646c')
            f.tube((x,-.06,z-.9),(x,-.06,z),.025,n=6,slot='metal',color=METAL,caps=False)
        bx(f,1.35,1.75,0,.16,z+.02,z+.55,'#7c8082','metal')
    on(m,(-.8,3.55),(-.8,-4.25),meters)
    def hatch(f,L):
        z=gnd(-2,12)
        for x0,x1 in ((1.92,2.0),(3.3,3.38)):
            bx(f,x0,x1,0,1.3,z-.3,z+.16,'#8f8b82','concrete')
        f.poly([(1.9,-1.3,z+.17),(3.4,-1.3,z+.17),(3.4,0,z+.66),(1.9,0,z+.66)],'metal_panel','#59625c')
        f.poly([(1.9,0,z-.3),(1.9,-1.3,z-.3),(1.9,-1.3,z+.17),(1.9,0,z+.66)],'metal_panel','#4b524e')
        f.poly([(3.4,-1.3,z-.3),(3.4,0,z-.3),(3.4,0,z+.66),(3.4,-1.3,z+.17)],'metal_panel','#4b524e')
        bx(f,4.6,5.0,0,.06,z+.9,z+1.2,'#9a9d9e','metal')
    on(m,(-.15,12.02),(-11.87,12.02),hatch)
    for u,v,z in ((7.6,6.6,9.18),(9.8,8.0,9.18),(1.0,-1.0,5.82),(-.0,1.6,5.82)):
        m.tube((u,v,z-.1),(u,v,z+.42),.09,.09,8,'metal','#6f7274');m.tube((u,v,z+.42),(u,v,z+.5),.15,.02,8,'metal','#6f7274')
    lantern(m,-5.2,12.2,1.85)

def build(b,lod,m,pieces):
    t=Mesh()
    house(t,lod);museum(t,lod)
    if not lod:services(t)
    m.add(t,yaw=TURN)
