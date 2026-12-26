"""South Congregational Church at the South Amherst common (toa-15219): the meeting house of 1825 with its tower at the street (west) end,
the low link and the parish wing to the east. White clapboard, four pilasters and a pediment in front, three fanlit doors, a Palladian window,
two rows of five tall windows on the sides, the three stage tower (rebuilt in 2024 as a copy of the old one), solar panels on the south slopes.

Building frame: u east along the church, v north, turned 10.7 degrees; z above the ground of the scan.

MEASURED (laser scan of 2015): the three roofs (ridge heights, pitches, ridge lines, eaves), the plan of church, link and wing, the tower's
centre, the width of its cornices and the heights of its stages up to the cap, the wing's two chimneys (place and top), the ground.
FOUND (photographs, see out/research/toa-15219.md): white clapboard, the front (pavilion, pilasters, pediment with half round window,
Palladian window, two upper windows, three round headed doors with fanlights, two lanterns, steps with iron rails), five windows in two rows on
the north side, the round window near the front, the tall brick chimney in the north front corner, the brick chimney at the east end, the white
chimney on the wing, the two louvres in the church's east gable, the white screen between church and wing, the tower's window, arched belfry,
drum, cap, ball and vane, dark grey shingled roofs, solar panels (aerial of 2025).
INFERRED: the south side as the north side with a door in the middle (a photograph of about 1900 shows one), sizes of windows and doors from
photographs, the back and south side of link and wing.
MADE UP: window rows of the wing and link on the sides no photograph shows, rear doors, downpipes, the units and cellar hatches at the east end.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh,face,q,bx,shade,turned

NAME,IDS='cloud_south_amherst_church',['toa-15219']
SEAT={'toa-15219':-.26}

WHITE='#dfe1dc';TRIM='#e8e8e2';ROOF='#605f5e';BRICK='#8b4d3d';BASE='#77706a';GLASS='#26333d';DARK='#2a2d2f';IRON='#272a2c'
GOLD='#b4913f';PANEL='#1f2a3d';GRAN='#a7a49b';BRASS='#a98f55'
FOOT=-1.05

# ------------------------------------------------------------ walls and openings (wall frame: x along, -y out, z up)
def W(x,w,z0,z1,kind='sash',**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,kind=kind,**k)

def arc(cx,zs,r,n,rz=None):
    rz=r if rz is None else rz
    return [(cx-r*math.cos(math.pi*i/n),zs+rz*math.sin(math.pi*i/n)) for i in range(n+1)]

def wall(f,L,z0,z1,ops,lod,color=WHITE):
    if lod:
        q(f,0,L,z0,z1,0,color,'clapboard')
        for o in ops:
            if o['x1']-o['x0']>.6:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,TRIM if o['kind']=='door' else GLASS,'paint' if o['kind']=='door' else 'glass')
        return
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,color,'clapboard');z=o['z1']
        q(f,a,b,z,z1,0,color,'clapboard')
    for o in ops:opening(f,o,color)

def opening(f,o,wallcol):
    x0,x1,z0,z1,kind=o['x0'],o['x1'],o['z0'],o['z1'],o['kind'];cx=(x0+x1)/2;r=(x1-x0)/2
    door=kind=='door';arch=o.get('arch',door);zs=z1-r if arch else z1;dp=.16 if door else .09
    A=arc(cx,zs,r,10) if arch else None
    if arch:
        f.poly([(x0,0,z1)]+[(x,0,z) for x,z in A[:6]],'clapboard',wallcol)
        f.poly([(x1,0,z1),(x1,0,zs)]+[(x,0,z) for x,z in reversed(A[5:-1])],'clapboard',wallcol)
        for (ax,az),(b_,bz) in zip(A,A[1:]):f.poly([(ax,dp,az),(b_,dp,bz),(b_,0,bz),(ax,0,az)],'paint',TRIM)
    else:f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],'paint',TRIM)
    f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'paint',TRIM)
    f.poly([(x0,dp,z0),(x0,dp,zs),(x0,0,zs),(x0,0,z0)],'paint',TRIM)
    f.poly([(x1,0,z0),(x1,0,zs),(x1,dp,zs),(x1,dp,z0)],'paint',TRIM)
    back=[(x0,dp,z0),(x1,dp,z0),(x1,dp,zs)]+([(x,dp,z) for x,z in reversed(A)][1:-1] if arch else [])+[(x0,dp,zs)]
    f.poly(back,'glass',GLASS)
    # casing
    c=o.get('case',.12);p=.035
    if c:
        bx(f,x0-c,x0,0,p,z0,zs,TRIM,'paint');bx(f,x1,x1+c,0,p,z0,zs,TRIM,'paint')
        if arch:
            G=arc(cx,zs,r+c,10)
            for a,b,g,h in zip(A,A[1:],G[1:],G):
                f.poly([(a[0],-p,a[1]),(b[0],-p,b[1]),(g[0],-p,g[1]),(h[0],-p,h[1])],'paint',TRIM)
                f.poly([(h[0],-p,h[1]),(g[0],-p,g[1]),(g[0],0,g[1]),(h[0],0,h[1])],'paint',TRIM)
        else:
            bx(f,x0-c,x1+c,0,p+.012,z1,z1+c,TRIM,'paint');bx(f,x0-c-.04,x1+c+.04,0,p+.06,z1+c,z1+c+.06,TRIM,'paint')
        if not door and o.get('sill',True):bx(f,x0-c-.04,x1+c+.04,0,.09,z0-.09,z0,TRIM,'paint')
    g=dp-.02                                                        # y of muntins, 2 cm before the glass
    def bar(a,b,s,t,y=g):
        if b-a>.001 and t-s>.001:f.poly([(a,y,s),(b,y,s),(b,y,t),(a,y,t)],'paint',TRIM)
    if door:
        leaf=TRIM;zt=z0+o.get('leafh',2.2);n=2 if x1-x0>1.3 else 1;w=(x1-x0)/n
        for i in range(n):
            a,b=x0+i*w+.015,x0+(i+1)*w-.015
            f.box(a,b,dp-.06,dp-.005,z0+.02,zt,'paint',leaf,'bd')
            for s,t in ((.22,.78),(.93,1.6),(1.72,2.02)):
                for u0,u1 in ((a+.1,(a+b)/2-.04),((a+b)/2+.04,b-.1)):
                    f.box(u0,u1,dp-.075,dp-.06,z0+s,z0+t,'paint',shade(leaf,.93),'b')
            h=b-.1 if (i==0 and n==2) else a+.08 if n==2 else b-.14
            f.box(h,h+.035,dp-.13,dp-.075,z0+1.0,z0+1.22,'metal',BRASS,'b')
        if arch:
            for k in (1,3,5,7,9):spoke(f,cx,zs,A[k],dp-.015,.02)
            P=arc(cx,zs,r*.45,10);Q=arc(cx,zs,r*.52,10)
            for a,b,c_,d in zip(P,P[1:],Q[1:],Q):f.poly([(a[0],dp-.025,a[1]),(b[0],dp-.025,b[1]),(c_[0],dp-.025,c_[1]),(d[0],dp-.025,d[1])],'paint',TRIM)
            f.box(x0,x1,dp-.06,dp-.005,zt,zs,'paint',TRIM,'bd')
        return
    nv,nh=o.get('bars',(2,3))
    bar(x0,x0+.06,z0,zs);bar(x1-.06,x1,z0,zs);bar(x0+.06,x1-.06,z0,z0+.07);bar(x0+.06,x1-.06,zs-.06,zs)
    zm=(z0+zs)/2
    bar(x0+.06,x1-.06,zm-.035,zm+.035,g-.004)
    for i in range(1,nv+1):
        x=x0+(x1-x0)*i/(nv+1);bar(x-.017,x+.017,z0+.07,zs-.06,g+.004)
    for s,t in ((z0,zm),(zm,zs)):
        for i in range(1,nh):
            z=s+(t-s)*i/nh;bar(x0+.06,x1-.06,z-.017,z+.017)
    if arch:
        for k in (2,4,6,8):spoke(f,cx,zs,A[k],g,.017)
        P=arc(cx,zs,r*.55,8);Q=arc(cx,zs,r*.55+.035,8)
        for a,b,c_,d in zip(P,P[1:],Q[1:],Q):f.poly([(a[0],g-.004,a[1]),(b[0],g-.004,b[1]),(c_[0],g-.004,c_[1]),(d[0],g-.004,d[1])],'paint',TRIM)

def spoke(f,cx,zs,end,y,w):
    ux,uz=end[0]-cx,end[1]-zs;n=math.hypot(ux,uz);px,pz=-uz/n*w/2,ux/n*w/2
    f.poly([(cx-px,y,zs-pz),(end[0]-px,y,end[1]-pz),(end[0]+px,y,end[1]+pz),(cx+px,y,zs+pz)],'paint',TRIM)

def pilaster(f,x,w,z0,z1,d=.12):
    bx(f,x-w/2,x+w/2,0,d,z0+.34,z1-.26,TRIM,'paint')
    bx(f,x-w/2-.07,x+w/2+.07,0,d+.07,z0,z0+.18,TRIM,'paint');bx(f,x-w/2-.035,x+w/2+.035,0,d+.035,z0+.18,z0+.34,TRIM,'paint')
    bx(f,x-w/2-.035,x+w/2+.035,0,d+.035,z1-.26,z1-.14,TRIM,'paint');bx(f,x-w/2-.08,x+w/2+.08,0,d+.08,z1-.14,z1,TRIM,'paint')

def oculus(f,x,z,r=.34):
    n=14;P=[(x+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n)];Q=[(x+(r+.11)*math.cos(2*math.pi*i/n),z+(r+.11)*math.sin(2*math.pi*i/n)) for i in range(n)]
    f.poly([(a,-.012,c) for a,c in P],'glass',GLASS)
    for i in range(n):
        j=(i+1)%n;f.poly([(P[i][0],-.04,P[i][1]),(Q[i][0],-.04,Q[i][1]),(Q[j][0],-.04,Q[j][1]),(P[j][0],-.04,P[j][1])],'paint',TRIM)
        f.poly([(Q[i][0],-.04,Q[i][1]),(Q[i][0],0,Q[i][1]),(Q[j][0],0,Q[j][1]),(Q[j][0],-.04,Q[j][1])],'paint',TRIM)
    for a in range(4):spoke(f,x,z,(x+r*math.cos(a*math.pi/4),z+r*math.sin(a*math.pi/4)),-.026,.03);spoke(f,x,z,(x-r*math.cos(a*math.pi/4),z-r*math.sin(a*math.pi/4)),-.03,.03)

def pipe(m,u,v,z1):
    m.tube((u,v,0),(u,v,z1),.05,.05,6,'metal','#d9dbd6',caps=False)

# ------------------------------------------------------------ roofs
def roof(m,u0,u1,c,R,s,half,lod,th=.2,color=ROOF):
    """Gable roof along u: ridge height R at v=c, falling s per metre to the eaves half metres out."""
    ze=R-s*half
    for sg in (1,-1):
        e=c+sg*half;P=[(u0,e,ze),(u1,e,ze),(u1,c,R),(u0,c,R)]
        m.poly(P if sg<0 else P[::-1],'roof_asphalt',color)
        U=[(u0,e,ze-th),(u1,e,ze-th),(u1,c,R-th),(u0,c,R-th)]
        m.poly(U[::-1] if sg<0 else U,'paint',TRIM)
        F=[(u0,e,ze-th),(u1,e,ze-th),(u1,e,ze),(u0,e,ze)]
        m.poly(F if sg<0 else F[::-1],'paint',TRIM)
        for u,d in ((u0,-1),(u1,1)):
            T=[(u,e,ze-th),(u,c,R-th),(u,c,R),(u,e,ze)]                 # rake board
            m.poly(T if d*sg<0 else T[::-1],'paint',TRIM)
    if not lod:m.tube((u0+.02,c,R),(u1-.02,c,R),.07,.07,5,'roof_asphalt',shade(color,.85))

def gable(m,u,d,c,R,s,hw,z0,color=WHITE,th=.2):
    """Triangle (or cut triangle) of clapboard over a gable end wall at u facing d (+1 east). Reaches up to the roof underside."""
    zt=R-s*hw-th
    P=[(u,c-hw,z0),(u,c+hw,z0),(u,c+hw,max(z0,zt)),(u,c,R-th),(u,c-hw,max(z0,zt))]
    if zt<=z0+.001:P=[(u,c-hw,z0),(u,c+hw,z0),(u,c,R-th)]
    m.poly(P if d>0 else P[::-1],'clapboard',color)

def panels(m,u0,u1,v0,v1,c,R,s,lod):
    """Solar modules 6 cm over the south slope."""
    z=lambda v:R-s*abs(v-c)+.07
    nu=max(1,round((u1-u0)/1.05));du=(u1-u0)/nu;L=(v1-v0)*math.hypot(1,s);nv=max(1,round(L/1.75));dv=(v1-v0)/nv
    if lod:nu,du,nv,dv=1,u1-u0,1,v1-v0
    for i in range(nu):
        for j in range(nv):
            a,b=u0+i*du+.02,u0+(i+1)*du-.02;p,r=v0+j*dv+.02,v0+(j+1)*dv-.02
            m.poly([(a,p,z(p)),(b,p,z(p)),(b,r,z(r)),(a,r,z(r))],'metal_panel',shade(PANEL,1+.05*((i*3+j)%3)))

def chimney(m,u0,u1,v0,v1,z0,z1,color=BRICK,slot='brick'):
    m.box(u0,u1,v0,v1,z0,z1,slot,color,'du')
    m.box(u0-.06,u1+.06,v0-.06,v1+.06,z1,z1+.14,'concrete',BASE)
    m.box(u0+.14,u1-.14,v0+.14,v1-.14,z1+.14,z1+.34,'metal',DARK,'d')

# ------------------------------------------------------------ tower
def square(m,u,v,h,fn):
    """Call fn(f,L,name) for the four faces of a square of half width h centred at u,v."""
    for name,a,b in (('W',(u-h,v+h),(u-h,v-h)),('S',(u-h,v-h),(u+h,v-h)),('E',(u+h,v-h),(u+h,v+h)),('N',(u+h,v+h),(u-h,v+h))):
        face(m,a,b,lambda f,L:fn(f,L,name))

def tower(m,lod):
    u,v=-21.8,-.55
    def cornice(h,z0,z1,p):
        m.box(u-h-p*.45,u+h+p*.45,v-h-p*.45,v+h+p*.45,z0,z0+(z1-z0)*.45,'paint',TRIM,'')
        m.box(u-h-p,u+h+p,v-h-p,v+h+p,z0+(z1-z0)*.45,z1,'paint',TRIM)
    # first stage
    def one(f,L,n):
        ops=[W(L/2,.95,12.85,14.45,bars=(3,2),case=.11)] if n=='W' else []
        wall(f,L,9.6,15.0,ops,lod)
        if not lod:
            for x in (.09,L-.09):bx(f,x-.11,x+.11,0,.03,9.6,14.75,TRIM,'paint')
            bx(f,0,L,0,.05,14.75,15.0,TRIM,'paint')
    square(m,u,v,1.98,one)
    cornice(1.98,15.0,15.55,.34)
    # belfry
    h=1.55
    def two(f,L,n):
        o=dict(x0=L/2-.52,x1=L/2+.52,z0=16.45,z1=18.95)
        if lod:
            q(f,0,L,15.55,19.45,0,WHITE,'paint');q(f,o['x0'],o['x1'],o['z0'],o['z1'],.02,DARK,'paint');return
        cx=L/2;r=.52;zs=o['z1']-r;A=arc(cx,zs,r,10);dp=.4
        q(f,0,o['x0'],15.55,19.45,0,WHITE,'paint');q(f,o['x1'],L,15.55,19.45,0,WHITE,'paint')
        q(f,o['x0'],o['x1'],15.55,o['z0'],0,WHITE,'paint');q(f,o['x0'],o['x1'],o['z1'],19.45,0,WHITE,'paint')
        f.poly([(o['x0'],0,o['z1'])]+[(x,0,z) for x,z in A[:6]],'paint',WHITE)
        f.poly([(o['x1'],0,o['z1']),(o['x1'],0,zs)]+[(x,0,z) for x,z in reversed(A[5:-1])],'paint',WHITE)
        for (a,b),(c,d) in zip(A,A[1:]):f.poly([(a,dp,b),(c,dp,d),(c,0,d),(a,0,b)],'paint',shade(TRIM,.9))
        f.poly([(o['x0'],0,o['z0']),(o['x1'],0,o['z0']),(o['x1'],dp,o['z0']),(o['x0'],dp,o['z0'])],'paint',TRIM)
        f.poly([(o['x0'],dp,o['z0']),(o['x0'],dp,zs),(o['x0'],0,zs),(o['x0'],0,o['z0'])],'paint',shade(TRIM,.9))
        f.poly([(o['x1'],0,o['z0']),(o['x1'],0,zs),(o['x1'],dp,zs),(o['x1'],dp,o['z0'])],'paint',shade(TRIM,.9))
        f.poly([(o['x0'],dp,o['z0']),(o['x1'],dp,o['z0']),(o['x1'],dp,zs)]+[(x,dp,z) for x,z in reversed(A)][1:-1]+[(o['x0'],dp,zs)],'paint',DARK)
        G=arc(cx,zs,r+.11,10)
        for a,b,g,k in zip(A,A[1:],G[1:],G):f.poly([(a[0],-.04,a[1]),(b[0],-.04,b[1]),(g[0],-.04,g[1]),(k[0],-.04,k[1])],'paint',TRIM)
        for s in (-1,1):bx(f,cx+s*(r+.055)-.055,cx+s*(r+.055)+.055,0,.04,o['z0'],zs,TRIM,'paint')
        for x in (.24,L-.24):
            bx(f,x-.2,x+.2,0,.1,15.55,16.35,TRIM,'paint');bx(f,x-.14,x+.14,0,.07,16.35,19.2,TRIM,'paint');bx(f,x-.19,x+.19,0,.11,19.2,19.45,TRIM,'paint')
        # bell wheel and rail in the opening
        for a in range(0,180,45):
            dx,dz=.34*math.cos(math.radians(a)),.34*math.sin(math.radians(a))
            f.tube((cx-dx,.3,17.25-dz),(cx+dx,.3,17.25+dz),.018,.018,4,'metal','#4b4d4e',caps=False)
        bx(f,o['x0'],o['x1'],-.14,-.08,17.0,17.07,TRIM,'paint','')
    square(m,u,v,h,two)
    cornice(h,19.45,20.0,.3)
    if not lod:                                                     # low rail round the foot of the belfry
        def rail(f,L,n):
            bx(f,0,L,-.04,.02,16.12,16.18,TRIM,'paint','')
            for i in range(1,12):bx(f,i*L/12-.02,i*L/12+.02,-.03,.01,15.55,16.12,TRIM,'paint','du')
        square(m,u,v,1.9,rail)
    # drum, cap, ball and vane
    m.box(u-1.3,u+1.3,v-1.3,v+1.3,20.0,20.42,'paint',TRIM,'d')
    n=8 if lod else 20
    m.lathe([(1.2,20.42),(1.2,20.62),(1.1,20.66),(1.1,23.15),(1.18,23.2),(1.2,23.35),(1.46,23.45),(1.48,23.65),(1.2,23.72),(.95,24.05),(.5,24.32),(.14,24.42),(.09,24.62)],n,(u,v),'paint',TRIM)
    if not lod:
        for k in range(8):
            a=math.pi/8+k*math.pi/4;c,s=math.cos(a),math.sin(a)
            m.tube((u+1.1*c,v+1.1*s,20.66),(u+1.1*c,v+1.1*s,23.15),.075,.075,4,'paint',TRIM,caps=False)
    m.lathe([(.02,24.6),(.2,24.68),(.25,24.82),(.2,24.96),(.02,25.04)],8,(u,v),'metal',GOLD)
    m.tube((u,v,25.0),(u,v,26.05),.028,.02,5,'metal',IRON)
    if not lod:
        m.box(u-.42,u+.42,v-.015,v+.015,25.55,25.61,'metal',IRON,'')
        m.poly([(u+.42,v,25.46),(u+.66,v,25.58),(u+.42,v,25.7)],'metal',GOLD);m.poly([(u+.42,v,25.7),(u+.66,v,25.58),(u+.42,v,25.46)],'metal',GOLD)
        m.box(u-.015,u+.015,v-.25,v+.25,25.3,25.34,'metal',IRON,'')

# ------------------------------------------------------------ the building
def walls(m,lod):
    hc,cz=7.3,-.55                                   # church half width and centre line
    cv0,cv1=cz-hc,cz+hc
    # --- front pavilion: u -24.14..-23.0, v -5.75..4.65
    def front(f,L):
        ops=[W(L/2,1.5,.78,3.85,'door',leafh=2.3),W(L/2-3.1,1.18,.78,3.55,'door',leafh=2.14),W(L/2+3.1,1.18,.78,3.55,'door',leafh=2.14),
             W(L/2-3.03,1.1,5.25,7.05,bars=(3,3)),W(L/2+3.03,1.1,5.25,7.05,bars=(3,3)),
             W(L/2,1.0,5.25,7.3,arch=True,bars=(2,3),case=.055,sill=False),W(L/2-.78,.32,5.25,6.66,bars=(0,3),case=.055,sill=False),W(L/2+.78,.32,5.25,6.66,bars=(0,3),case=.055,sill=False)]
        wall(f,L,FOOT,8.2,ops,lod)
        if not lod:bx(f,L/2-1.06,L/2+1.06,0,.1,5.16,5.25,TRIM,'paint')
        for s in (-4.93,-1.62,1.62,4.93):
            if lod:q(f,L/2+s-.25,L/2+s+.25,.78,7.45,.06,TRIM,'paint')
            else:pilaster(f,L/2+s,.48,.78,7.45)
        bx(f,0,L,0,.15,7.452,7.72,TRIM,'paint');bx(f,0,L,0,.09,7.72,7.98,TRIM,'paint')
        bx(f,-.12,L+.12,0,.34,7.98,8.2,TRIM,'paint','b')
        if not lod:
            for x in (L/2-1.62,L/2+1.62):
                bx(f,x-.04,x+.04,.19,.3,3.05,3.13,IRON,'metal');f.tube((x,-.33,2.62),(x,-.33,3.0),.08,.13,6,'glass','#8f8a6e')
                f.tube((x,-.33,3.0),(x,-.33,3.18),.17,.02,6,'metal',IRON);f.tube((x,-.33,2.52),(x,-.33,2.62),.02,.09,6,'metal',IRON)
            bx(f,0,L,0,.04,FOOT,.76,BASE,'stone')
    face(m,(-24.14,4.65),(-24.14,-5.75),front)
    for p0,p1 in (((-23.0,4.65),(-24.14,4.65)),((-24.14,-5.75),(-23.0,-5.75))):
        def side(f,L):
            wall(f,L,FOOT,8.2,[],lod);bx(f,0,L,0,.09,7.452,7.98,TRIM,'paint');bx(f,0,L,0,.3,7.98,8.2,TRIM,'paint','b')
            if not lod:bx(f,0,L,0,.042,FOOT,.76,BASE,'stone')
        face(m,p0,p1,side)
    # pavilion pediment
    half,s=5.57,.45;R=8.2+half*s
    roof(m,-24.46,-22.98,cz,R+.14,s,half,lod,th=.2)
    m.poly([(-24.14,cz+5.2,8.2),(-24.14,cz-5.2,8.2),(-24.14,cz,8.2+5.2*s)],'clapboard',WHITE)
    def lunette(f,L):
        r,rz,z=1.15,.62,8.55;A=arc(L/2,z,r,12,rz);G=arc(L/2,z,r+.13,12,rz+.13)
        f.poly([(x,-.012,y) for x,y in A][::-1],'glass',GLASS)
        for a,b,g,k in zip(A,A[1:],G[1:],G):f.poly([(a[0],-.045,a[1]),(b[0],-.045,b[1]),(g[0],-.045,g[1]),(k[0],-.045,k[1])],'paint',TRIM)
        if not lod:
            for i in (2,4,6,8,10):spoke(f,L/2,z,A[i],-.028,.028)
            bx(f,L/2-r-.16,L/2+r+.16,0,.06,z-.11,z,TRIM,'paint')
    face(m,(-24.14,cz+5.2),(-24.14,cz-5.2),lunette)
    # --- church body u -23.0..-5.2
    u0,u1=-23.0,-5.2;cols=(-20.35,-17.05,-13.75,-10.45,-7.15)
    def band(f,L,a=0,b=None):
        b=L if b is None else b
        bx(f,a,b,0,.06,8.2,8.45,TRIM,'paint');bx(f,a,b,0,.035,8.45,8.78,TRIM,'paint');bx(f,a,b,0,.2,8.78,8.99,TRIM,'paint','b')
    def flank(f,L,north):
        X=lambda u:(u1-u) if north else (u-u0)
        ops=[]
        for i,u in enumerate(cols):
            ops.append(W(X(u),1.14,4.95,7.6,bars=(2,4)))
            if not north and i==2:ops.append(W(X(u),1.15,.78,3.1,'door',arch=False,leafh=2.2))
            else:ops.append(W(X(u),1.14,1.3,3.55,bars=(2,3)))
        wall(f,L,FOOT,9.02,ops,lod);band(f,L)
        if not lod:
            oculus(f,X(-21.72),6.2)
            for u in (u0+.34,u1-.34):pilaster(f,X(u),.52,.78,8.2,.08)
            bx(f,0,L,0,.04,FOOT,.76,BASE,'stone') if north else (bx(f,0,X(-13.75)-.6,0,.04,FOOT,.76,BASE,'stone'),bx(f,X(-13.75)+.6,L,0,.04,FOOT,.76,BASE,'stone'))
    face(m,(u1,cv1),(u0,cv1),lambda f,L:flank(f,L,True))
    face(m,(u0,cv0),(u1,cv0),lambda f,L:flank(f,L,False))
    def westwall(f,L):                                    # x = cv1 - v ; the middle is hidden by the pavilion
        for a,b in ((0,cv1-4.65),(cv1+5.75,L)):
            q(f,a,b,FOOT,9.02,0,WHITE,'clapboard');band(f,L,a,b)
            if not lod:pilaster(f,a+.34 if a==0 else b-.34,.52,.78,8.2,.08);bx(f,a,b,0,.042,FOOT,.76,BASE,'stone')
    face(m,(u0,cv1),(u0,cv0),westwall)
    face(m,(u0,4.65),(u0,-5.75),lambda f,L:q(f,0,L,8.15,9.02,0,WHITE,'clapboard'))
    gable(m,u0,-1,cz,12.46,.469,hc,9.02)
    def eastwall(f,L):                                    # x = v - cv0
        ops=[W(1.55,1.1,4.95,7.6,bars=(2,4)),W(1.55,1.1,1.3,3.55),W(L-1.3,1.1,4.95,7.6,bars=(2,4)),W(L-1.3,1.1,1.3,3.55)]
        wall(f,L,FOOT,9.02,ops,lod);band(f,L,0,L)
        if not lod:
            for x in (.3,L-.3):pilaster(f,x,.45,.78,8.2,.075)
    face(m,(u1,cv0),(u1,cv1),eastwall)
    gable(m,u1,1,cz,12.46,.469,hc,9.02)
    def louvres(f,L):
        for x in (L/2-.6,L/2+.6):
            bx(f,x-.42,x+.42,0,.02,9.75,10.85,DARK,'paint')
            for k in range(6 if not lod else 0):bx(f,x-.36,x+.36,.02,.06,9.83+k*.17,9.9+k*.17,TRIM,'paint')
            if not lod:
                for a in (x-.48,x+.42):bx(f,a,a+.06,0,.07,9.68,10.92,TRIM,'paint')
    face(m,(u1,cz-3),(u1,cz+3),louvres)
    roof(m,-23.34,-4.86,cz,12.46,.469,7.6,lod)
    # --- link u -5.2..1.72, v -3.9..4.55
    lu0,lu1,lv0,lv1=-5.2,1.72,-3.9,4.55
    def linkside(f,L,north):
        X=lambda u:(lu1-u) if north else (u-lu0)
        ops=[W(X(-3.4),.95,4.6,6.3),W(X(-.2),.95,4.6,6.3),W(X(-3.4),.95,1.3,3.0)]
        ops.append(W(X(-.2),1.1,.6,2.85,'door',arch=False,leafh=2.15))
        wall(f,L,FOOT,7.62,ops,lod);bx(f,0,L,0,.05,7.3,7.62,TRIM,'paint')
        if not lod:
            bx(f,0,X(-.2)-.57,0,.04,FOOT,.58,BASE,'stone');bx(f,X(-.2)+.57,L,0,.04,FOOT,.58,BASE,'stone')
            if not north:x=X(-.2);bx(f,x-.85,x+.85,0,.75,2.99,3.09,TRIM,'paint')
    face(m,(lu1,lv1),(lu0,lv1),lambda f,L:linkside(f,L,True))
    face(m,(lu0,lv0),(lu1,lv0),lambda f,L:linkside(f,L,False))
    roof(m,-5.27,1.72,.32,9.84,.47,4.55,lod)
    gable(m,1.70,1,.32,9.84,.47,4.22,7.4)          # the link's east end stands above the wing's lower roof
    # --- wing u 1.72..24.47, v -6.58..7.3
    wu0,wu1,wv0,wv1=1.72,24.47,-6.58,7.28;wc=.33
    def wingside(f,L,north):
        X=lambda u:(wu1-u) if north else (u-wu0)
        ops=[]
        for u in (4.0,7.9,11.6,15.2,18.8,22.2):
            ops.append(W(X(u),.95,3.75,5.15,bars=(2,2),case=.09))
            if u==(4.0 if north else 7.9):ops.append(W(X(u),1.2,.55,2.75,'door',arch=False,leafh=2.15))
            elif u in (15.2,18.8):
                for du in (-.55,.55):ops.append(W(X(u)+du,.92,1.15,2.75,bars=(2,2),case=.08))
            else:ops.append(W(X(u),.98,1.15,2.75,bars=(2,2),case=.09))
        wall(f,L,FOOT,6.0,ops,lod);bx(f,0,L,0,.05,5.62,5.96,TRIM,'paint')
        dx=X(4.0 if north else 7.9)
        if not lod:
            for a,b in ((0,dx-.62),(dx+.62,L)):bx(f,a,b,0,.04,FOOT,.5,BASE,'stone')
            for x in (.08,L-.08):bx(f,x-.08,x+.08,0,.035,.5,5.62,TRIM,'paint')
            bx(f,dx-.9,dx+.9,0,.8,2.93,3.04,TRIM,'paint')
            for s in (-.75,.75):f.tube((dx+s,-.02,2.45),(dx+s,-.65,2.92),.03,.03,4,'metal',IRON)
            bx(f,dx+.92,dx+1.08,0,.14,2.2,2.5,IRON,'metal')
    face(m,(wu1,wv1),(wu0,wv1),lambda f,L:wingside(f,L,True))
    face(m,(wu0,wv0),(wu1,wv0),lambda f,L:wingside(f,L,False))
    def wingwest(f,L,a,b):
        wall(f,L,FOOT,6.0,[W(L/2,.9,3.75,5.15,case=.09),W(L/2,.9,1.15,2.75,case=.09)] if L>1.6 else [],lod)
        if not lod:bx(f,0,L,0,.04,FOOT,.5,BASE,'stone')
    for p0,p1 in (((wu0,wv1),(wu0,lv1)),((wu0,lv0),(wu0,wv0))):face(m,p0,p1,lambda f,L:wingwest(f,L,0,0))
    half=7.2
    gable(m,wu0,-1,wc,9.30,.472,(wv1-wv0)/2,6.0)
    def wingeast(f,L):                                    # x = v - wv0
        ops=[]
        for x in (2.6,6.4):
            for du in (-.42,.42):ops.append(W(x+du,.7,3.6,4.9,bars=(1,2),case=.07))
        ops+=[W(2.6,.9,1.2,2.6),W(6.4,.9,1.2,2.6),W(L-1.5,.6,3.7,4.7,case=.07),W(8.6,1.05,.45,2.6,'door',arch=False,leafh=2.1)]
        wall(f,L,FOOT,6.0,ops,lod)
        if not lod:
            bx(f,0,8.0,0,.04,FOOT,.42,BASE,'stone');bx(f,9.2,L,0,.04,FOOT,.42,BASE,'stone')
            for x in (.08,L-.08):bx(f,x-.08,x+.08,0,.035,.42,6.0,TRIM,'paint')
            for x in (2.6,6.4):                            # cellar hatches
                for i in range(3):bx(f,x-.6,x+.6,.04+i*.3,.34+i*.3,FOOT,.55-i*.17,'#8d8f8c','metal')
            bx(f,3.9,5.1,.12,1.0,-.3,1.15,'#9a9c98','metal');q(f,4.0,5.0,.25,.95,1.015,'#6d706e','metal')
    face(m,(wu1,wv0),(wu1,wv1),wingeast)
    gable(m,wu1,1,wc,9.30,.472,(wv1-wv0)/2,6.0)
    roof(m,1.66,24.72,wc,9.30,.472,half,lod)
    # --- screen on the north between church and wing
    def screen(f,L):
        if lod:q(f,0,L,.1,2.0,0,TRIM,'paint');return
        for x in [i*L/4 for i in range(5)]:bx(f,max(0,x-.06),min(L,x+.06),-.07,.05,FOOT,2.05,TRIM,'paint','')
        for z in (.35,1.95):bx(f,.07,L-.07,-.03,.03,z,z+.09,TRIM,'paint','')
        for i in range(int(L/.16)):bx(f,i*.16+.03,i*.16+.11,-.012,.012,.3,1.95,TRIM,'paint','du')
    face(m,(1.6,6.7),(-4.9,6.7),screen)

def steps(m,lod):
    # front: three granite steps across the pavilion
    for k,(z,d) in enumerate(((.775,.55),(.59,.92),(.41,1.29))):
        m.box(-24.14-d,-24.14-d+(.55 if k==0 else .37),-5.3,4.2,FOOT,z,'concrete',shade(GRAN,1-.04*k),'d')
    if not lod:
        for v in (-1.5,.4):
            x=-24.14
            m.tube((x-.15,v,1.66),(x-1.4,v,1.22),.028,.028,5,'metal',IRON)
            for du,z0,z1 in ((-.15,.76,1.66),(-1.4,.2,1.22)):m.tube((x+du,v,z0),(x+du,v,z1),.025,.025,5,'metal',IRON)
        for v in (-2.0,.9):
            m.lathe([(.16,.76),(.26,1.18),(.28,1.2),(.02,1.2)],8,(-24.45,v),'stone','#9b5f45')
    # south door of the church, link doors, wing doors
    def flight(u,v,dv,w,sill,ground):
        n=max(1,math.ceil((sill-ground)/.18));h=(sill-ground)/n
        for i in range(n):
            a=v+dv*i*.34;m.box(u-w/2,u+w/2,a,a+dv*.34,FOOT,sill-i*h-.01,'concrete',shade(GRAN,1-.05*(i%2)),'d')
    flight(-13.75,-7.85,-1,1.9,.78,.22)
    flight(-.2,-3.9,-1,1.6,.6,.25);flight(-.2,4.55,1,1.6,.6,.18)
    flight(4.0,7.28,1,1.7,.55,.02);flight(7.9,-6.58,-1,1.7,.55,.15)
    m.box(24.47,25.0,1.45,2.65,FOOT,.45,'concrete',GRAN,'d')

def build(f,b,lod,pieces):
    walls(f,lod);steps(f,lod);tower(f,lod)
    # chimneys
    chimney(f,-23.55,-22.95,4.68,5.36,FOOT,11.6)
    chimney(f,6.75,7.65,1.45,2.45,7.9,10.75,WHITE,'paint')
    chimney(f,24.47,25.12,3.6,4.9,FOOT,10.15)
    if not lod:
        f.lathe([(.36,9.0),(.36,9.85),(.5,9.9),(.5,10.05),(.02,10.15)],10,(-.6,2.3),'metal','#c9cbc8')
        for u,v,z in ((-22.55,-7.93,8.8),(-5.4,-7.93,8.8),(-5.4,6.83,8.8),(1.95,-6.66,5.8),(24.2,7.36,5.8),(1.95,7.36,5.8)):pipe(f,u,v,z)
    panels(f,-19.8,-13.6,-7.9,-2.6,-.55,12.46,.469,lod);panels(f,-13.2,-5.9,-7.9,-2.6,-.55,12.46,.469,lod)
    panels(f,-3.6,1.2,-2.4,-.1,.32,9.84,.47,lod)
    panels(f,11.2,23.9,-6.3,-.3,.33,9.30,.472,lod);panels(f,5.6,10.8,-1.9,-.3,.33,9.30,.472,lod)

turned_=build
turned_.angle=10.72
build=turned(turned_)
