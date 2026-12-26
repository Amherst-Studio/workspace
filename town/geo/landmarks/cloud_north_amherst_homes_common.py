"""Shared by the homes of the north-amherst batch (not a landmark itself): walls with real openings, sash windows, house and garage
doors, roof planes with soffit and fascia, porch posts, decks. All in a building frame (u,v) turned by `angle` at the end; z is the
scan's height. A wall runs a -> b with its outside on the right (so a counter-clockwise outline gives outward walls)."""
import math
import numpy as np
from shapely.geometry import Polygon
from mesh import Mesh

NAME,IDS='cloud_north_amherst_homes_common',[]

def shade(h,k):return '#'+''.join(f'{min(255,int(int(h[i:i+2],16)*k)):02x}' for i in (1,3,5))

def turn(draw,angle):
    def build(b,lod,m,pieces):
        f=Mesh();draw(f,lod);m.add(f,yaw=math.radians(angle))
    return build

def local(ring,angle):
    c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle))
    return [(x*c+y*s,-x*s+y*c) for x,y in ring]

def q(f,x0,x1,z0,z1,d,color,slot='paint'):
    """Upright quad on a wall frame, d metres outward (negative: recessed)."""
    if x1-x0>.004 and z1-z0>.004:f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)

def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'):
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

# ------------------------------------------------------------ openings
def O(x,w,z0,z1,kind='win',**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,kind=kind,**k)

GLASS='#2c3840';TRIM='#dcdad1';IRON='#2e3031'

def _casing(f,o,trim,sill=True,w=.1,d=.03):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    lo=z0 if sill else max(z0,o.get('foot',z0))
    bx(f,x0-w,x0,0,d,lo,z1,trim);bx(f,x1,x1+w,0,d,lo,z1,trim)
    bx(f,x0-w,x1+w,0,d+.004,z1,z1+w+.02,trim);bx(f,x0-w-.04,x1+w+.04,0,d+.035,z1+w+.022,z1+w+.06,trim)
    if sill:bx(f,x0-w-.03,x1+w+.03,0,.075,z0-.06,z0-.002,trim);bx(f,x0-w,x1+w,0,d,z0-.16,z0-.062,trim)

def _reveal(f,o,dp,col,floor=True,slot='paint'):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    f.poly([(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)][::-1],slot,col)
    f.poly([(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)][::-1],slot,col)
    f.poly([(x0,0,z1),(x0,dp,z1),(x1,dp,z1),(x1,0,z1)][::-1],slot,col)
    if floor:f.poly([(x0,dp,z0),(x0,0,z0),(x1,0,z0),(x1,dp,z0)][::-1],slot,col)

def _fix_winding(f,n0,axis_point):
    """Turn every face added since n0 so that it looks towards axis_point (for reveals, which look into their opening)."""
    for i in range(n0,len(f.f)):
        idx,sl,co,sm=f.f[i];P=np.array([f.v[k] for k in idx]);n=np.cross(P[1]-P[0],P[2]-P[0])
        if n@(np.array(axis_point)-P.mean(0))<0:f.f[i]=(idx[::-1],sl,co,sm)

def reveal(f,o,dp,col,floor=True,slot='paint'):
    n=len(f.f);_reveal(f,o,dp,col,floor,slot);c=((o['x0']+o['x1'])/2,dp/2,(o['z0']+o['z1'])/2)
    _fix_winding(f,n,c)

def opening(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];k=o['kind'];trim=o.get('trim',TRIM);gl=o.get('glass',GLASS)
    if lod:
        col={'door':o.get('leaf','#5c2f27'),'garage':o.get('leaf',TRIM)}.get(k,gl)
        q(f,x0,x1,z0,z1,.02,col,'paint' if k in('door','garage') else 'glass');return
    if k in('win','french'):
        dp=.08;reveal(f,o,dp,trim,k=='win')
        q(f,x0,x1,z0,z1,-dp,gl,'glass')
        cols,rows=o.get('cols',3),o.get('rows',2);n=o.get('lights',1);uw=(x1-x0)/n
        for i in range(n):
            a,b=x0+i*uw,x0+(i+1)*uw;t=.055 if k=='win' else .11
            q(f,a,a+t,z0,z1,-dp+.03,trim);q(f,b-t,b,z0,z1,-dp+.03,trim)
            q(f,a+t,b-t,z0,z0+(t if k=='win' else .22),-dp+.03,trim);q(f,a+t,b-t,z1-t,z1,-dp+.03,trim)
            if k=='win' and z1-z0>.8:
                mid=(z0+z1)/2;q(f,a+t,b-t,mid-.03,mid+.03,-dp+.045,trim)
                for c in range(1,cols):x=a+(b-a)*c/cols;q(f,x-.011,x+.011,mid+.03,z1-t,-dp+.012,trim)
                for r in range(1,rows):z=mid+(z1-mid)*r/rows;q(f,a+t,b-t,z-.011,z+.011,-dp+.016,trim)
            else:
                for c in range(1,cols):x=a+(b-a)*c/cols;q(f,x-.012,x+.012,z0+t,z1-t,-dp+.012,trim)
                rr=o.get('rows',2) if k=='win' else 5
                for r in range(1,rr):z=z0+(z1-z0)*r/rr;q(f,a+t,b-t,z-.012,z+.012,-dp+.016,trim)
            if n>1 and i:bx(f,a-.04,a+.04,-dp,.01,z0,z1,trim)
        _casing(f,o,trim,k=='win')
        return
    if k=='garage':
        dp=.12;leaf=o.get('leaf',TRIM);reveal(f,o,dp,trim,False)
        h=(z1-z0)/4;gz=z1-h
        for i in range(3):
            a=z0+i*h;q(f,x0,x1,a+.015,a+h,-dp+.03,leaf)
            q(f,x0,x1,a,a+.015,-dp,shade(leaf,.6))
            for c in range(8):
                px=x0+(x1-x0)*(c+.5)/8;bx(f,px-(x1-x0)/19,px+(x1-x0)/19,-dp+.03,-dp+.045,a+.1,a+h-.08,shade(leaf,.97))
        q(f,x0,x1,gz,z1,-dp+.03,leaf)
        for c in range(4):
            a=x0+(x1-x0)*c/4+.18;b=x0+(x1-x0)*(c+1)/4-.18;q(f,a,b,gz+.12,z1-.12,-dp+.036,gl,'glass')
            for j in range(1,4):x=a+(b-a)*j/4;q(f,x-.01,x+.01,gz+.12,z1-.12,-dp+.042,leaf)
            q(f,a,b,(gz+z1)/2-.01,(gz+z1)/2+.01,-dp+.048,leaf)
        _casing(f,o,trim,False,.13,.035)
        bx(f,(x0+x1)/2-.02,(x0+x1)/2+.02,-dp+.03,-dp+.09,z0+.7,z0+.82,IRON,'metal')
        return
    if k=='door':
        dp=.14;leaf=o.get('leaf','#5c2f27');reveal(f,o,dp,trim,False)
        side=o.get('side',0);top=o.get('transom',0);zt=z1-top;a,b=x0+side,x1-side
        q(f,x0,x1,z0,z1,-dp,trim)
        q(f,a+.01,b-.01,z0+.02,zt-.01,-dp+.035,leaf)
        for c0,c1 in ((a+.14,b-.14),):
            for za,zb in ((z0+.2,z0+.92),(z0+1.06,zt-.16)):
                bx(f,c0,c1,-dp+.035,-dp+.05,za,zb,shade(leaf,1.12))
                bx(f,c0+.07,c1-.07,-dp+.05,-dp+.06,za+.07,zb-.07,leaf)
        bx(f,b-.15,b-.1,-dp+.035,-dp+.11,z0+.98,z0+1.03,'#b8a675','metal');bx(f,b-.24,b-.155,-dp+.09,-dp+.11,z0+.99,z0+1.02,'#b8a675','metal')
        bx(f,b-.15,b-.1,-dp+.035,-dp+.07,z0+1.14,z0+1.2,'#b8a675','metal')
        if side:
            for s0,s1 in ((x0+.05,a-.05),(b+.05,x1-.05)):
                q(f,s0,s1,z0+.55,zt-.08,-dp+.02,gl,'glass')
                for j in range(1,4):z=z0+.55+(zt-z0-.63)*j/4;q(f,s0,s1,z-.01,z+.01,-dp+.028,trim)
                bx(f,s0,s1,-dp,-dp+.03,z0+.12,z0+.45,shade(trim,.94))
            for x in (a,b):bx(f,x-.04,x+.04,-dp,-.02,z0,zt,trim)
        if top:
            bx(f,x0,x1,-dp,-.02,zt-.005,zt+.07,trim);q(f,x0+.06,x1-.06,zt+.12,z1-.06,-dp+.02,gl,'glass')
            n=o.get('tn',5)
            for j in range(1,n):x=x0+(x1-x0)*j/n;q(f,x-.012,x+.012,zt+.12,z1-.06,-dp+.028,trim)
        bx(f,x0,x1,-dp,.04,z0-.04,z0,'#6f6a60','concrete')
        _casing(f,o,trim,False,.11,.035)
        return
    if k=='louvre':
        r=(x1-x0)/2;cx=x0+r;cz=(z0+z1)/2;n=14
        P=[(cx+r*math.cos(2*math.pi*i/n),cz+r*math.sin(2*math.pi*i/n)) for i in range(n)]
        Q=[(cx+(r+.08)*math.cos(2*math.pi*i/n),cz+(r+.08)*math.sin(2*math.pi*i/n)) for i in range(n)]
        for i in range(n):
            j=(i+1)%n;f.poly([(P[i][0],-.04,P[i][1]),(Q[i][0],-.04,Q[i][1]),(Q[j][0],-.04,Q[j][1]),(P[j][0],-.04,P[j][1])],'paint',trim)
            f.poly([(Q[i][0],-.04,Q[i][1]),(Q[i][0],0,Q[i][1]),(Q[j][0],0,Q[j][1]),(Q[j][0],-.04,Q[j][1])],'paint',trim)
        f.poly([(a,-.012,b) for a,b in P],'paint','#8d8c84')
        for j in range(-2,3):
            z=cz+j*r*.33;h=math.sqrt(max(0,r*r-(j*r*.33)**2))*.92;bx(f,cx-h,cx+h,0,.03,z-.02,z+.02,trim)

def wall(f,a,b,z0,top,color,ops=(),lod=0,slot='clapboard',corners=(False,False),trim=TRIM,band=None,cw=.11):
    """Wall from a to b, foot z0, upper edge `top`: a height or [(x,z),...] along the wall. ops in wall x. Openings that do not fit
    under the edge are dropped."""
    L=math.dist(a,b)
    if L<.02:return
    T=top if isinstance(top,list) else [(0,top),(L,top)]
    tz=lambda x:float(np.interp(x,[p[0] for p in T],[p[1] for p in T]))
    g=Mesh();ops=[o for o in ops if o['x0']>.02 and o['x1']<L-.02 and o['z1']<min(tz(o['x0']),tz(o['x1']))-.02]
    holes=[o for o in ops if o['kind']!='louvre']
    if lod:
        P=[(0,z0),(L,z0)]+[(x,z) for x,z in reversed(T)]
        g.poly([(x,0,z) for x,z in P],slot,color)
    else:
        xs=sorted({0,L,*[p[0] for p in T],*[o['x0'] for o in holes],*[o['x1'] for o in holes]})
        for x0,x1 in zip(xs,xs[1:]):
            if x1-x0<.002:continue
            lo=[z0,z0]
            for o in sorted((o for o in holes if o['x0']<=x0+.001 and o['x1']>=x1-.001),key=lambda o:o['z0']):
                if o['z0']-lo[0]>.002:g.poly([(x0,0,lo[0]),(x1,0,lo[1]),(x1,0,o['z0']),(x0,0,o['z0'])],slot,color)
                lo=[max(lo[0],o['z1'])]*2
            t0,t1=tz(x0+1e-6),tz(x1-1e-6)
            if t0-lo[0]>.002 or t1-lo[1]>.002:
                P=[(x0,lo[0]),(x1,lo[1]),(x1,max(t1,lo[1])),(x0,max(t0,lo[0]))]
                if P[2][1]-P[1][1]<.002:P=[P[0],P[1],P[3]]
                elif P[3][1]-P[0][1]<.002:P=[P[0],P[1],P[2]]
                g.poly([(x,0,z) for x,z in P],slot,color)
    for o in ops:opening(g,o,lod)
    if not lod:
        for flag,x,s in ((corners[0],0,1),(corners[1],L,-1)):
            if flag:bx(g,min(x,x+s*cw),max(x,x+s*cw),0,.025,z0,tz(x+s*cw/2)-.01,trim)
    if band:
        zb,h=band;pts=[x for x in (0,L)]
        # board across a gable at eave height, clipped by the rakes
        xs=np.linspace(0,L,200);ok=[x for x in xs if tz(x)>zb+h+.01 and cw+.02<x<L-cw-.02]
        if ok:bx(g,ok[0],ok[-1],0,.05,zb,zb+h,trim,skip='b')
    f.add(g,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

# ------------------------------------------------------------ roofs
def roof(f,pts,color,edges=(),lod=0,t=.16,trim=TRIM,slot='roof_asphalt',under=None):
    """A roof plane, corners in either order: the shingles always face up. edges: numbers of the edges that get a fascia board."""
    up=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))>0
    o=lambda P:P if up else P[::-1]
    f.poly(o(list(pts)),slot,color)
    if not lod:f.poly(o([(x,y,z-t) for x,y,z in reversed(pts)]),'paint',under or shade(trim,.9))
    for i in edges:
        a,b=pts[i],pts[(i+1)%len(pts)]
        f.poly(o([(a[0],a[1],a[2]-t),(b[0],b[1],b[2]-t),b,a]),'paint',trim)

def plank(f,a,b,w,h,color,slot='paint'):
    """Straight square bar between two points (gutter, rail, beam)."""
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d)
    if L<.02:return
    d/=L;s=np.cross(d,[0,0,1]);n=np.linalg.norm(s);s=s/n if n>1e-6 else np.array([1.,0,0]);u=np.cross(s,d)
    P=[a-s*w/2-u*h/2,a+s*w/2-u*h/2,a+s*w/2+u*h/2,a-s*w/2+u*h/2];Q=[p+d*L for p in P]
    for i in range(4):
        j=(i+1)%4;f.poly([P[i],Q[i],Q[j],P[j]],slot,color)
    f.poly(P,slot,color);f.poly(Q[::-1],slot,color)

def lamp(f,x,y,z,dx,dy):
    """Wall lantern on a wall point (x,y), facing (dx,dy)."""
    cx,cy=x+dx*.16,y+dy*.16
    plank(f,(x,y,z+.16),(cx,cy,z+.16),.03,.03,IRON,'metal')
    f.tube((cx,cy,z-.14),(cx,cy,z+.08),.06,.1,6,'lit_glass','#d9cfa6')
    f.tube((cx,cy,z+.081),(cx,cy,z+.19),.13,.02,6,'metal',IRON)

def deck(f,u0,u1,v0,v1,z,gz,color='#8a6656',out=-1,step=True,lod=0,skirt=TRIM):
    """Raised board deck; out: the side (+1 / -1 in v) that faces the garden."""
    f.box(u0,u1,v0,v1,z-.09,z,'wood',color,'d')
    edge=v0 if out<0 else v1
    if lod:f.box(u0+.02,u1-.02,v0+.02,v1-.02,gz,z-.092,'paint',skirt,'du');return
    f.box(u0+.03,u1-.03,v0+.03,v1-.03,z-.24,z-.092,'paint',skirt,'u')
    for i in range(int((u1-u0-.2)/.45)+1):
        x=u0+.1+i*.45
        if x<u1-.1:f.box(x,x+.05,edge-out*.06-.02,edge-out*.06+.02,gz,z-.242,'paint',skirt,'du')
    for x in (u0+.06,u1-.16):
        for y in (v0+.06,v1-.16):f.box(x,x+.1,y,y+.1,gz,z-.242,'paint',skirt,'du')
    if step:
        c=(u0+u1)/2;e0,e1=sorted((edge+out*.02,edge+out*.34))
        f.box(c-.8,c+.8,e0,e1,gz,(z+gz)/2,'wood',color,'d')
