"""Butternut Farm, South Amherst: the parts shared by its three new buildings of 2011 (not a landmark itself: no NAME, no IDS).

MEASURED: nothing here; every building file carries the numbers of its own scan.
FOUND https://www.westernbuilders.com/featured-work/projects/butternut-farm : the complex by name, a restored farmhouse and three new
 apartment buildings, architect's firm Studio One; its two photos show the farmhouse (not modelled here), white trim and porch rails.
 Ground photos of the new buildings (an apartment listing site, link left out on purpose): dark red clapboard, white corner boards, window
 frames and fascias, double-hung windows single and in pairs, wall dormers with nearly flat roofs, grey shingle roofs, grey standing-seam
 porch roofs, white porch posts and railings, small shingled door hoods on white brackets over white half-glazed doors, a raised deck.
INFERRED: which photo shows which building (from the aerial and the plans in the scans); roof plan details under trees.
MADE UP: exact window places on most walls, doors at the backs, gutters, downspouts, vents, meters, lamps, air conditioners.

A building is drawn in its own turned frame (u along the lower wing, v across it, z as in the scan) and turned into place at the end.
A 'face' is (axis, n, out): the wall plane u=n or v=n, looking towards +axis (out=1) or -axis (out=-1); s runs along it.
"""
import math
from mesh import Mesh

RED='#87382f';RED2='#81352d';TRM='#e3e1da';RF='#b0b0a8';RF2='#a7a79f';SEAM='#b4b9ba';FRM='#e6e4de';GL='#35424a';DOOR='#dddcd6'
DECK='#8a867c';FND='#8f8b82';MET='#3c3f40';LAMP='#2a2c2d'

def pt(face,s,t,z):
    ax,n,o=face
    return (n+o*t,s,z) if ax=='u' else (s,n+o*t,z)

def fbox(m,face,s0,s1,t0,t1,z0,z1,slot,col,skip=''):
    a=pt(face,s0,t0,z0);b=pt(face,s1,t1,z1)
    if abs(min(t0,t1))<1e-6:skip+=('r' if face[2]<0 else 'l') if face[0]=='u' else ('b' if face[2]<0 else 'f')      # the back lies on the wall
    m.box(a[0],b[0],a[1],b[1],z0,z1,slot,col,skip)

def poly(m,pts,slot,col,out):
    """Planar face turned so that it looks towards 'out'."""
    nx=ny=nz=0.
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)]
        nx+=(a[1]-b[1])*(a[2]+b[2]);ny+=(a[2]-b[2])*(a[0]+b[0]);nz+=(a[0]-b[0])*(a[1]+b[1])
    if nx*out[0]+ny*out[1]+nz*out[2]<0:pts=pts[::-1]
    m.poly(pts,slot,col)

def outdir(face):
    ax,n,o=face
    return (o,0,0) if ax=='u' else (0,o,0)

# ---------------------------------------------------------------- windows and doors
SIZE=dict(s=(.92,1.45,1),p=(1.82,1.45,2),m=(.7,.85,1),d=(.9,1.15,1))      # width, height, sashes; 'd' sits in a dormer

def window(m,lod,face,s,z0,kind,ac=False):
    w,h,n=SIZE[kind];a,b=s-w/2,s+w/2
    if lod:
        poly(m,[pt(face,a,.05,z0),pt(face,b,.05,z0),pt(face,b,.05,z0+h),pt(face,a,.05,z0+h)],'glass',GL,outdir(face));return
    poly(m,[pt(face,a,.025,z0),pt(face,b,.025,z0),pt(face,b,.025,z0+h),pt(face,a,.025,z0+h)],'glass',GL,outdir(face))
    for x0,x1 in [(a-.1,a),(b,b+.1)]+([(s-.05,s+.05)] if n==2 else []):fbox(m,face,x0,x1,0,.085,z0,z0+h,'paint',FRM)
    fbox(m,face,a-.13,b+.13,0,.11,z0+h,z0+h+.13,'paint',FRM)
    fbox(m,face,a-.14,b+.14,0,.14,z0-.09,z0,'paint',FRM)
    fbox(m,face,a,b,.025,.06,z0+h*.5-.025,z0+h*.5+.025,'paint',FRM)
    if ac:
        x=a+.1 if n==2 else s-.32
        fbox(m,face,x,x+.64,0,.3,z0+.02,z0+.42,'metal','#c4c5c0')
        for k in range(3):fbox(m,face,x+.06,x+.58,.3,.315,z0+.09+.09*k,z0+.12+.09*k,'metal','#8b8d8a')

def door(m,lod,face,s,z0,hood=False,pair=False,lamp=True,step=True):
    offs=(-.6,.6) if pair else (0,)
    for d in offs:
        a,b=s+d-.47,s+d+.47
        if lod:
            poly(m,[pt(face,a,.05,z0),pt(face,b,.05,z0),pt(face,b,.05,z0+2.1),pt(face,a,.05,z0+2.1)],'paint',DOOR,outdir(face));continue
        fbox(m,face,a,b,0,.035,z0,z0+2.1,'paint',DOOR)
        poly(m,[pt(face,a+.17,.048,z0+1.08),pt(face,b-.17,.048,z0+1.08),pt(face,b-.17,.048,z0+1.9),pt(face,a+.17,.048,z0+1.9)],'glass',GL,outdir(face))
        for x0,x1,q0,q1 in [(a+.12,b-.12,1.02,1.08),(a+.12,b-.12,1.9,1.96),(a+.12,a+.17,1.08,1.9),(b-.17,b-.12,1.08,1.9),(a+.16,b-.16,.25,.8)]:
            fbox(m,face,x0,x1,.035,.055,z0+q0,z0+q1,'paint',FRM)
        for x0,x1 in [(a-.11,a),(b,b+.11)]:fbox(m,face,x0,x1,0,.09,z0,z0+2.1,'paint',FRM)
        fbox(m,face,a-.115,b+.115,0,.11,z0+2.1,z0+2.24,'paint',FRM)
        fbox(m,face,b-.13,b-.07,.035,.1,z0+.98,z0+1.04,'metal','#a9a79c')
        fbox(m,face,a-.05,b+.05,0,.16,z0-.02,z0+.03,'metal',MET)
    if lod==0 and step:fbox(m,face,s-(1.2 if pair else .75),s+(1.2 if pair else .75),0,1.0,z0-.45,z0-.015,'concrete','#a5a197')
    if lod==0 and lamp:
        x=s+(1.2 if pair else .68)
        fbox(m,face,x,x+.14,0,.09,z0+1.75,z0+2.02,'metal',LAMP);fbox(m,face,x+.02,x+.12,.02,.075,z0+1.79,z0+1.95,'lit_glass','#e8d9a8')
    if hood:doorhood(m,lod,face,s,z0+2.42,2.9 if pair else 1.6)

def doorhood(m,lod,face,s,z,w):
    a,b=s-w/2,s+w/2;o=outdir(face)
    top=[pt(face,a,0,z+.34),pt(face,a,.8,z+.12),pt(face,b,.8,z+.12),pt(face,b,0,z+.34)]
    poly(m,top,'roof_asphalt',RF2,(0,0,1))
    poly(m,[pt(face,a,0,z),pt(face,a,.74,z),pt(face,b,.74,z),pt(face,b,0,z)],'paint',TRM,(0,0,-1))
    fbox(m,face,a+.015,b-.015,.74,.8,z,z+.11,'paint',TRM)
    for x in (a,b):
        d=(-1,0,0) if face[0]=='v' else (0,-1,0)
        if x==b:d=tuple(-q for q in d)
        poly(m,[pt(face,x,0,z),pt(face,x,.8,z),pt(face,x,.8,z+.12),pt(face,x,0,z+.34)],'paint',TRM,d)
    if lod==0:
        for x in (a+.1,b-.2):
            fbox(m,face,x,x+.1,0,.09,z-.55,z,'paint',TRM);fbox(m,face,x,x+.1,.09,.55,z-.09,z,'paint',TRM)
            for d,sg in ((x,-1),(x+.1,1)):
                dv=(sg,0,0) if face[0]=='v' else (0,sg,0)
                poly(m,[pt(face,d,.09,z-.09),pt(face,d,.42,z-.09),pt(face,d,.09,z-.45)],'paint',TRM,dv)

# ---------------------------------------------------------------- porches, decks, railings
def rail(m,face,s0,s1,t,z,gaps=()):
    """White railing on the line t out from the face, between s0 and s1, floor at z."""
    cuts=[s0]
    for g0,g1 in sorted(gaps):cuts+=[max(s0,g0),min(s1,g1)]
    cuts.append(s1)
    for a,b in zip(cuts[::2],cuts[1::2]):
        if b-a<.3:continue
        fbox(m,face,a,b,t-.05,t+.05,z+.96,z+1.03,'paint',TRM)
        fbox(m,face,a,b,t-.025,t+.025,z+.12,z+.18,'paint',TRM,'d')
        n=max(1,int((b-a)/.19))
        for k in range(1,n):
            x=a+(b-a)*k/n
            fbox(m,face,x-.022,x+.022,t-.022,t+.022,z+.18,z+.96,'paint',TRM,'ud')

def side_rail(m,face,s,t0,t1,z):
    fbox(m,face,s-.05,s+.05,t0,t1,z+.96,z+1.03,'paint',TRM);fbox(m,face,s-.025,s+.025,t0,t1,z+.12,z+.18,'paint',TRM)
    for k in range(1,max(1,int((t1-t0)/.19))):
        t=t0+k*.19;fbox(m,face,s-.022,s+.022,t-.022,t+.022,z+.18,z+.96,'paint',TRM,'ud')

def porch(m,lod,face,s0,s1,depth,zw,ze,floor=0.,base=None,gaps=(),railing=True,slot='roof_seam'):
    """Long porch: one roof falling from zw at the wall to ze at the outer edge, posts, deck and railing."""
    o=outdir(face);col=SEAM if slot=='roof_seam' else RF2;d=depth
    poly(m,[pt(face,s0,0,zw),pt(face,s0,d,ze),pt(face,s1,d,ze),pt(face,s1,0,zw)],slot,col,(o[0],o[1],3))
    poly(m,[pt(face,s0,0,ze-.14),pt(face,s0,d-.04,ze-.14),pt(face,s1,d-.04,ze-.14),pt(face,s1,0,ze-.14)],'paint',TRM,(0,0,-1))
    fbox(m,face,s0+.015,s1-.015,d-.1,d-.02,ze-.2,ze-.012,'paint',TRM)
    for x,sg in ((s0,-1),(s1,1)):
        dv=(sg,0,0) if face[0]=='v' else (0,sg,0)
        poly(m,[pt(face,x,0,ze-.14),pt(face,x,d,ze-.14),pt(face,x,d,ze),pt(face,x,0,zw)],'paint',TRM,dv)
    base=floor-.5 if base is None else base
    fbox(m,face,s0,s1,0,d-.12,floor-.14,floor+.02,'wood',DECK,'d' if lod else '')
    n=max(1,round((s1-s0)/2.6));xs=[s0+.12+(s1-s0-.24)*k/n for k in range(n+1)]
    for x in xs:
        fbox(m,face,x-.07,x+.07,d-.29,d-.15,floor,ze-.14,'paint',TRM,'ud')
        if lod==0:
            fbox(m,face,x-.1,x+.1,d-.32,d-.12,ze-.24,ze-.14,'paint',TRM)
            fbox(m,face,x-.09,x+.09,d-.31,d-.13,base,floor-.14,'concrete',FND,'ud')
    if lod:return
    fbox(m,face,s0,s1,d-.18,d-.12,floor-.3,floor-.14,'paint',TRM)
    fbox(m,face,s0+.05,s1-.05,.05,.12,base,floor-.14,'concrete',FND)
    if railing:
        rail(m,face,s0+.12,s1-.12,d-.22,floor,gaps)
        for x in (s0+.12,s1-.12):side_rail(m,face,x,.08,d-.25,floor)

def gable_porch(m,lod,face,s,w,depth,zr,ze,floor=.05,posts=True):
    """Small porch with its own gable roof, ridge running out from the wall."""
    a,b=s-w/2,s+w/2;o=outdir(face);d=depth
    du=(1,0,0) if face[0]=='v' else (0,1,0)
    for x,sg in ((a,-1),(b,1)):
        poly(m,[pt(face,x,0,ze),pt(face,x,d,ze),pt(face,s,d,zr),pt(face,s,0,zr)],'roof_asphalt',RF,(du[0]*sg,du[1]*sg,2))
        poly(m,[pt(face,x,0,ze-.1),pt(face,x,d,ze-.1),pt(face,s,d,zr-.1),pt(face,s,0,zr-.1)],'paint',TRM,(-du[0]*sg,-du[1]*sg,-2))
        poly(m,[pt(face,x,d,ze-.14),pt(face,s,d,zr-.14),pt(face,s,d,zr),pt(face,x,d,ze)],'paint',TRM,o)
        poly(m,[pt(face,x,0,ze-.14),pt(face,x,d,ze-.14),pt(face,x,d,ze),pt(face,x,0,ze)],'paint',TRM,(du[0]*sg,du[1]*sg,0))
    poly(m,[pt(face,a,d-.06,ze-.1),pt(face,b,d-.06,ze-.1),pt(face,s,d-.06,zr-.1)],'clapboard',RED,o)
    fbox(m,face,a,b,d-.12,d-.04,ze-.26,ze-.1,'paint',TRM)
    fbox(m,face,a+.05,b-.05,0,d-.05,floor-.14,floor+.02,'wood',DECK)
    if posts:
        for x in (a+.12,b-.12):
            fbox(m,face,x-.07,x+.07,d-.22,d-.08,floor,ze-.2,'paint',TRM,'ud')
            if lod==0:fbox(m,face,x-.09,x+.09,d-.24,d-.06,floor-.5,floor-.14,'concrete',FND,'ud')
        if lod==0:
            for x in (a+.12,b-.12):side_rail(m,face,x,.08,d-.2,floor)

def stair(m,lod,face,s0,s1,t0,t1,ztop,zbot):
    """Stair against the face: falls from (s0, ztop) to (s1, zbot), between t0 and t1 out."""
    n=max(2,int(abs(ztop-zbot)/.19))
    if lod:n=4
    for k in range(n):
        a=s0+(s1-s0)*k/n;b=s0+(s1-s0)*(k+1)/n;z=ztop+(zbot-ztop)*(k+1)/n
        fbox(m,face,a,b,t0,t1,z-.06,z,'wood',DECK)
    for t in (t0+.04,t1-.04):
        for z0,h,col,slot in ((-.3,.24,TRM,'paint'),(.93,.07,TRM,'paint')):
            q=[pt(face,s0,t,ztop+z0),pt(face,s1,t,zbot+z0),pt(face,s1,t,zbot+z0+h),pt(face,s0,t,ztop+z0+h)]
            for sg in (-1,1):poly(m,q,slot,col,tuple(sg*c for c in outdir(face)))
        if lod==0:
            for k in range(0,n*2+1):
                x=s0+(s1-s0)*k/(n*2);z=ztop+(zbot-ztop)*k/(n*2)
                fbox(m,face,x-.022,x+.022,t-.022,t+.022,z-.1,z+.93,'paint',TRM,'ud')

# ---------------------------------------------------------------- wings and dormers
class Wing:
    """Gabled wing. ax: the ridge runs along 'u' or 'v'. c,zr: ridge place (across) and height. sl,sr: slopes of the low and high side.
    e0,e1: roof edges across. l0,l1: roof ends along. o: gable overhang at each end (0 where it runs into another wing)."""
    OV=.3
    def __init__(s,ax,c,zr,sl,e0,e1,l0,l1,o=(.3,.3),sr=None,zb=-.5,col=RED,roof=RF):
        s.ax,s.c,s.zr,s.sl,s.sr,s.e0,s.e1,s.l0,s.l1,s.o,s.zb,s.col,s.roof=ax,c,zr,sl,sl if sr is None else sr,e0,e1,l0,l1,o,zb,col,roof
    def z(s,a):return s.zr-(s.sl*(s.c-a) if a<s.c else s.sr*(a-s.c))
    def P(s,l,a,z):return (a,l,z) if s.ax=='v' else (l,a,z)
    def face(s,side):
        """'lo','hi': the long walls; 'e0','e1': the gable ends."""
        ac='u' if s.ax=='v' else 'v'
        if side=='lo':return (ac,s.e0+s.OV,-1)
        if side=='hi':return (ac,s.e1-s.OV,1)
        if side=='e0':return (s.ax,s.l0+s.o[0],-1)
        return (s.ax,s.l1-s.o[1],1)
    def draw(s,m,lod,corners=True):
        a0,a1=s.e0+s.OV,s.e1-s.OV;b0,b1=s.l0+s.o[0],s.l1-s.o[1];zb=s.zb
        for side,a in (('lo',a0),('hi',a1)):
            f=s.face(side);poly(m,[pt(f,b0,0,zb),pt(f,b1,0,zb),pt(f,b1,0,s.z(a)-.04),pt(f,b0,0,s.z(a)-.04)],'clapboard',s.col,outdir(f))
        for side in ('e0','e1'):
            f=s.face(side);poly(m,[pt(f,a0,0,zb),pt(f,a1,0,zb),pt(f,a1,0,s.z(a1)-.04),pt(f,s.c,0,s.zr-.04),pt(f,a0,0,s.z(a0)-.04)],'clapboard',s.col,outdir(f))
        la=(1,0,0) if s.ax=='v' else (0,1,0)                      # across direction
        al=(0,1,0) if s.ax=='v' else (1,0,0)
        for e,sg in ((s.e0,-1),(s.e1,1)):
            ze=s.z(e)
            poly(m,[s.P(s.l0,e,ze),s.P(s.l1,e,ze),s.P(s.l1,s.c,s.zr),s.P(s.l0,s.c,s.zr)],'roof_asphalt',s.roof,(la[0]*sg,la[1]*sg,1.5))
            if lod==0:poly(m,[s.P(s.l0,e,ze-.09),s.P(s.l1,e,ze-.09),s.P(s.l1,s.c,s.zr-.09),s.P(s.l0,s.c,s.zr-.09)],'paint',TRM,(-la[0]*sg,-la[1]*sg,-1.5))
            poly(m,[s.P(s.l0,e,ze-.2),s.P(s.l1,e,ze-.2),s.P(s.l1,e,ze),s.P(s.l0,e,ze)],'paint',TRM,(la[0]*sg,la[1]*sg,0))
            if lod==0:
                # gutter
                g0,g1=sorted((e,e+sg*.09))
                q=s.P(s.l0,g0,0),s.P(s.l1,g1,0)
                m.box(q[0][0],q[1][0],q[0][1],q[1][1],ze-.17,ze-.07,'metal','#d9d8d2')
            for l,o,d in ((s.l0,s.o[0],-1),(s.l1,s.o[1],1)):      # rake boards
                if o:poly(m,[s.P(l,e,ze-.2),s.P(l,s.c,s.zr-.2),s.P(l,s.c,s.zr),s.P(l,e,ze)],'paint',TRM,(al[0]*d,al[1]*d,0))
        if lod:return
        q=[s.P(s.l0,s.c,0),s.P(s.l1,s.c,0)]
        w=(.07,0) if s.ax=='v' else (0,.07)
        m.box(q[0][0]-w[0],q[1][0]+w[0],q[0][1]-w[1],q[1][1]+w[1],s.zr-.03,s.zr+.04,'roof_asphalt','#989890')
        if corners:
            for side,a in (('lo',a0),('hi',a1)):
                f=s.face(side);top=s.z(a)-.2
                for x0,x1 in ((b0,b0+.14),(b1-.14,b1)):fbox(m,f,x0,x1,0,.035,max(zb,0),top,'paint',TRM)
                fbox(m,f,b0+.02,b1-.02,0,.05,-.02,.18,'paint',TRM)        # water table
                fbox(m,f,b0+.02,b1-.02,0,.03,zb,-.02,'concrete',FND)
            for side in ('e0','e1'):
                f=s.face(side)
                for x0,x1,a in ((a0,a0+.14,a0),(a1-.14,a1,a1)):fbox(m,f,x0,x1,0,.035,max(zb,0),s.z(a)-.2,'paint',TRM)
                fbox(m,f,a0+.02,a1-.02,0,.05,-.02,.18,'paint',TRM);fbox(m,f,a0+.02,a1-.02,0,.03,zb,-.02,'concrete',FND)

def shed_dormer(m,lod,w,side,s0,s1,zf,k,win=('s',)):
    """Wall dormer on a long side of wing w: front set 5 cm behind the wall, flat-pitched roof rising at slope k into the main roof."""
    sg=-1 if side=='lo' else 1
    a=(w.e0+w.OV+.05) if side=='lo' else (w.e1-w.OV-.05)
    sm=w.sl if side=='lo' else w.sr
    # across distance inwards from the front
    d=(zf-w.z(a))/(sm-k);d=min(d,abs(w.c-a))
    ab=a-sg*d;zbk=min(zf+k*d,w.zr)
    f=('u' if w.ax=='v' else 'v',a,sg)
    poly(m,[pt(f,s0,0,w.z(a)-.25),pt(f,s1,0,w.z(a)-.25),pt(f,s1,0,zf-.05),pt(f,s0,0,zf-.05)],'clapboard',w.col,outdir(f))
    la=(1,0,0) if w.ax=='v' else (0,1,0);al=(0,1,0) if w.ax=='v' else (1,0,0)
    for x,d2 in ((s0,-1),(s1,1)):
        poly(m,[w.P(x,a,w.z(a)-.05),w.P(x,a,zf),w.P(x,ab,zbk)],'clapboard',w.col,(al[0]*d2,al[1]*d2,0))
    af=a+sg*.3;zff=zf-k*.3;x0,x1=s0-.18,s1+.18
    poly(m,[w.P(x0,af,zff+.06),w.P(x1,af,zff+.06),w.P(x1,ab,zbk+.06),w.P(x0,ab,zbk+.06)],'roof_asphalt',w.roof,(la[0]*sg,la[1]*sg,3))
    poly(m,[w.P(x0,af,zff-.08),w.P(x1,af,zff-.08),w.P(x1,ab,zbk-.08),w.P(x0,ab,zbk-.08)],'paint',TRM,(0,0,-1))
    poly(m,[w.P(x0,af,zff-.12),w.P(x1,af,zff-.12),w.P(x1,af,zff+.06),w.P(x0,af,zff+.06)],'paint',TRM,(la[0]*sg,la[1]*sg,0))
    for x,d2 in ((x0,-1),(x1,1)):
        poly(m,[w.P(x,af,zff-.12),w.P(x,ab,zbk-.12),w.P(x,ab,zbk+.06),w.P(x,af,zff+.06)],'paint',TRM,(al[0]*d2,al[1]*d2,0))
    if lod==0:
        for x in (s0,s1-.12):fbox(m,f,x,x+.12,0,.035,w.z(a),zf-.1,'paint',TRM)
    h=zf-w.z(a)
    z0=w.z(a)+max(.14,(h-1.15)*.5)
    for j,kind in enumerate(win):
        if h>1.35:window(m,lod,f,s0+(s1-s0)*(j+.5)/len(win),z0,kind)

# ---------------------------------------------------------------- assembly
def openings(m,lod,w,side,items):
    """items: (s, z0, kind) with kind 's','p','m' (windows), 'D' door, 'H' door with hood, 'DD' pair of doors with hood; '+a' = air conditioner."""
    f=w.face(side)
    for x,z,k in items:
        if k[0] in 'DH':door(m,lod,f,x,z,hood=k in ('H','DD'),pair=k=='DD')
        else:window(m,lod,f,x,z,k[0],ac=k.endswith('+a'))

def extras(m,lod,w,side,drains=(),vents=(),meters=()):
    """Downspouts at the places along the wall, small wall vents (s, z), electric meters (s)."""
    if lod:return
    f=w.face(side);a=(w.e0+w.OV) if side=='lo' else (w.e1-w.OV)
    for x in drains:
        top=w.z(a)-.22
        fbox(m,f,x-.04,x+.04,.035,.11,.25,top,'metal','#dcdbd5');fbox(m,f,x-.04,x+.04,.035,.34,.17,.25,'metal','#dcdbd5')
    for x,z in vents:fbox(m,f,x-.13,x+.13,0,.06,z,z+.22,'metal','#d6d5cf');fbox(m,f,x-.09,x+.09,.06,.07,z+.05,z+.17,'metal','#6f7170')
    for x in meters:
        for k in range(3):
            fbox(m,f,x+k*.34,x+k*.34+.26,0,.13,1.15,1.55,'metal','#8e9294');fbox(m,f,x+k*.34+.05,x+k*.34+.21,.13,.18,1.28,1.45,'glass','#9fb0b6')
        fbox(m,f,x+.1,x+.16,0,.06,0,1.15,'metal','#70736f')

def pipes(m,lod,w,places):
    """Roof pipes: (along, across)."""
    if lod:return
    for l,a in places:
        p=w.P(l,a,w.z(a));m.tube((p[0],p[1],p[2]-.06),(p[0],p[1],p[2]+.45),.07,n=8,slot='metal',color=MET)

def finish(m,local,angle):
    m.add(local,yaw=math.radians(angle))
