"""Sunwood Pines, North Amherst: the eastern building of the townhouse condominium row between Pine Street and Puffer's Pond.

MEASURED scan/ma-116196_907374.npz, in a frame turned 4.55 degrees: one long east-west gable roof in three stretches (ridges 7.95,
 8.25 and 8.2 m, the eastern one 1.2 m further south, hipped at its east end), pitch 0.70; three tall north-south cross gables
 (8.5, 8.7, 8.8 m, about 7.8 m wide, eaves near 5.7 m: two storeys and a loft) and a lower north-south wing at the east (6.85 m);
 four small gables above the north eave (6.1 to 7.0 m); low roofs at 3.0 to 3.8 m in front of the north side. Ground along the
 walls -0.8 to +0.4 m from the floor: default seat, steps where the ground is lower.
FOUND the builder's site https://www.sunwood-builders.com/ names no picture or page of this complex. Search results only (less
 sure): the complex is called Sunwood Pines, townhouses on Pine Street by Sunwood Builders, about 2006-2007, garages and decks
 (from sale pages, links left out on purpose). Aerial MassGIS 2025: it stands; four drives to the four north gables, patios and
 decks on the south, grey-brown shingle roofs
 https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED four homes, each a garage under a north gable with its door under a porch to the west of it, beneath a small gable.
MADE UP all wall colours and materials, every window and door (place, size, kind), porch posts, railings, steps, patios, lamps,
 gutters, downspouts, vents, meters. No ground picture of any side was found.

The front (garages, entries) faces north, onto the drive. Built in a frame (u east along the row, v north, z up) and turned at the end.
"""
import math
from mesh import Mesh

NAME,IDS='cloud_south_village_sunwood_pines',['ma-116196_907374']

TURN=4.55
SID='#b9ae94';SID2='#b3a78d';SHG='#a2957b';TRM='#e2e0d8';RF='#a5a198';RF2='#9d998f';CAP='#8d897f';FND='#8f8b82'
FRM='#e6e4dd';GL='#36434b';DOOR='#6e3a32';GAR='#d6d3c8';DECK='#8b8577';PAVE='#9a6a57';CONC='#a5a197';MET='#3c3f40';GUT='#d8d6ce'

# ground height along the north and south walls (u, z), from scan/ground-south-village.txt turned into this frame
GN=[(-28,-.68),(-23,-.67),(-16,-.68),(-11,-.55),(-6,-.40),(-1,-.39),(4,-.37),(9,-.34),(14,-.16),(19,.05),(26,.15)]
GS=[(-28,-.76),(-18,-.60),(-12.5,-.39),(-7,-.30),(-1.6,-.29),(4,-.24),(9.4,-.50),(15,-.15),(20,.41),(26,.28)]
def ground(u,t=GN):
    if u<=t[0][0]:return t[0][1]
    for (a,x),(b,y) in zip(t,t[1:]):
        if u<=b:return x+(y-x)*(u-a)/(b-a)
    return t[-1][1]

def poly(m,pts,slot,col,out):
    """Planar face turned so that it looks towards 'out'."""
    nx=ny=nz=0.
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)]
        nx+=(a[1]-b[1])*(a[2]+b[2]);ny+=(a[2]-b[2])*(a[0]+b[0]);nz+=(a[0]-b[0])*(a[1]+b[1])
    if nx*out[0]+ny*out[1]+nz*out[2]<0:pts=pts[::-1]
    m.poly(pts,slot,col)

# A face is (axis, n, o): the wall plane u=n or v=n looking towards +axis (o=1) or -axis (o=-1); s runs along it, t out from it.
def pt(f,s,t,z):
    ax,n,o=f
    return (n+o*t,s,z) if ax=='u' else (s,n+o*t,z)
def out(f):return (f[2],0,0) if f[0]=='u' else (0,f[2],0)
def box(m,f,s0,s1,t0,t1,z0,z1,slot,col,skip=''):
    a=pt(f,s0,t0,z0);b=pt(f,s1,t1,z1)
    if min(t0,t1)==0:skip+=('r' if f[2]<0 else 'l') if f[0]=='u' else ('b' if f[2]<0 else 'f')
    m.box(a[0],b[0],a[1],b[1],z0,z1,slot,col,skip)
def face(m,f,pts,slot,col):
    """pts: (s,z) on the wall plane."""
    poly(m,[pt(f,s,0,z) for s,z in pts],slot,col,out(f))

# ---------------------------------------------------------------- windows and doors
def window(m,lod,f,s,z,w,h,n=1,t=0.):
    a,b=s-w/2,s+w/2
    g=(f[0],f[1]+f[2]*t,f[2])
    if lod:
        poly(m,[pt(g,a,.05,z),pt(g,b,.05,z),pt(g,b,.05,z+h),pt(g,a,.05,z+h)],'glass',GL,out(g));return
    poly(m,[pt(g,a,.02,z),pt(g,b,.02,z),pt(g,b,.02,z+h),pt(g,a,.02,z+h)],'glass',GL,out(g))
    for k in range(n+1):
        x=a+w*k/n;x0,x1=(x-.09,x) if k==0 else ((x,x+.09) if k==n else (x-.05,x+.05))
        box(m,g,x0,x1,0,.08,z,z+h,'paint',FRM)
    box(m,g,a-.13,b+.13,0,.11,z+h,z+h+.12,'paint',FRM)
    box(m,g,a-.14,b+.14,0,.14,z-.09,z,'paint',FRM)
    for k in range(n):
        x0=a+w*k/n+(0 if k==0 else .05);x1=a+w*(k+1)/n-(0 if k==n-1 else .05)
        box(m,g,x0,x1,.02,.055,z+h*.5-.025,z+h*.5+.025,'paint',FRM,'lr')

def slider(m,lod,f,s,z=0.):
    a,b=s-.95,s+.95
    if lod:face(m,(f[0],f[1]+f[2]*.05,f[2]),[(a,z),(b,z),(b,z+2.1),(a,z+2.1)],'glass',GL);return
    face(m,(f[0],f[1]+f[2]*.02,f[2]),[(a,z),(b,z),(b,z+2.1),(a,z+2.1)],'glass',GL)
    for x0,x1 in ((a-.1,a),(s-.05,s+.05),(b,b+.1)):box(m,f,x0,x1,0,.085,z,z+2.1,'paint',FRM)
    box(m,f,a-.13,b+.13,0,.11,z+2.1,z+2.23,'paint',FRM)
    box(m,f,a-.08,b+.08,0,.14,z-.06,z+.05,'metal','#b4b5b0')
    for x0,x1 in ((s-.2,s-.14),(s+.14,s+.2)):box(m,f,x0,x1,.02,.07,z+.95,z+1.2,'metal',MET)

def door(m,lod,f,s,z=0.):
    a,b=s-.5,s+.5
    if lod:face(m,(f[0],f[1]+f[2]*.05,f[2]),[(a,z),(b,z),(b,z+2.1),(a,z+2.1)],'paint',DOOR);return
    box(m,f,a,b,0,.035,z,z+2.1,'paint',DOOR)
    face(m,(f[0],f[1]+f[2]*.045,f[2]),[(a+.2,z+1.55),(b-.2,z+1.55),(b-.2,z+1.9),(a+.2,z+1.9)],'glass',GL)
    for q0,q1 in ((.2,.75),(.9,1.42)):
        for x0,x1 in ((a+.14,s-.06),(s+.06,b-.14)):box(m,f,x0,x1,.035,.048,z+q0,z+q1,'paint','#7b443a')
    for x0,x1 in ((a-.11,a),(b,b+.11)):box(m,f,x0,x1,0,.09,z,z+2.1,'paint',FRM)
    box(m,f,a-.14,b+.14,0,.11,z+2.1,z+2.25,'paint',FRM)
    box(m,f,b-.16,b-.08,.035,.11,z+.98,z+1.05,'metal','#b7a878')
    box(m,f,b-.155,b-.085,.035,.06,z+1.13,z+1.2,'metal','#b7a878')
    box(m,f,a-.05,b+.05,0,.16,z-.03,z+.02,'metal',MET)
    # storm-proof extras beside the door: lamp, mail slot plate, bell
    x=b+.26
    box(m,f,x,x+.14,0,.1,z+1.72,z+2.0,'metal',MET);box(m,f,x+.02,x+.12,.1,.13,z+1.76,z+1.94,'lit_glass','#e8d9a8')
    box(m,f,a-.24,a-.17,0,.025,z+1.1,z+1.22,'metal','#b7a878')

def garage(m,lod,f,s,w,z0,h=2.15):
    a,b=s-w/2,s+w/2
    if lod:face(m,(f[0],f[1]+f[2]*.05,f[2]),[(a,z0),(b,z0),(b,z0+h),(a,z0+h)],'paint',GAR);return
    face(m,(f[0],f[1]+f[2]*.015,f[2]),[(a,z0),(b,z0),(b,z0+h),(a,z0+h)],'paint','#c3c0b5')
    for k in range(4):                                          # four door sections, the top one glazed
        q=z0+k*h/4
        for j in range(8):
            x=a+w*j/8
            box(m,f,x+.05,x+w/8-.05,.015,.04,q+.05,q+h/4-.05,'glass' if k==3 else 'paint',GL if k==3 else GAR)
    for x0,x1 in ((a-.13,a),(b,b+.13)):box(m,f,x0,x1,0,.1,z0,z0+h,'paint',TRM)
    box(m,f,a-.15,b+.15,0,.12,z0+h,z0+h+.16,'paint',TRM)
    box(m,f,s-.12,s+.12,.04,.07,z0+.42,z0+.5,'metal',MET)
    for x in (a-.42,b+.28):
        box(m,f,x,x+.14,0,.1,z0+1.85,z0+2.12,'metal',MET);box(m,f,x+.02,x+.12,.1,.13,z0+1.89,z0+2.06,'lit_glass','#e8d9a8')

def steps(m,lod,f,s,w,t0,g,top=0.):
    """Steps going out from t0 down to the ground g."""
    if top-g<.12:return
    n=max(1,int(round((top-g)/.18))-1) if not lod else 1
    r=(top-g)/(n+1)
    for k in range(n):
        box(m,f,s-w/2,s+w/2,t0+k*.3,t0+(k+1)*.3,g-.15,top-(k+1)*r,'concrete',CONC)

# ---------------------------------------------------------------- roofs
def slope(m,lod,pts,side,col=RF,under=True):
    """One roof plane, pts (u,v,z); side: horizontal direction it falls to."""
    poly(m,pts,'roof_asphalt',col,(side[0],side[1],1.4))
    if lod==0 and under:poly(m,[(x,y,z-.1) for x,y,z in pts],'paint',TRM,(-side[0],-side[1],-1.4))

def fascia(m,a,b,side,h=.2):
    poly(m,[(a[0],a[1],a[2]-h),(b[0],b[1],b[2]-h),b,a],'paint',TRM,(side[0],side[1],0))

def gutter(m,lod,u0,u1,v,z,o):
    if lod:return
    m.box(u0,u1,v,v+o*.1,z-.16,z-.06,'metal',GUT)

PITCH=.70
def zmain(v,vr,zr):return zr-PITCH*abs(v-vr)

def main_roof(m,lod):
    # west and middle stretches: (u0,u1,ridge v,ridge z,south eave,north eave)
    for u0,u1,vr,zr,es,en in ((-28.5,-18.75,-.6,7.95,-6.7,5.5),(-18.75,5.9,-1.15,8.25,-7.0,4.8)):
        for e,o,col in ((es,-1,RF),(en,1,RF2)):
            z=zmain(e,vr,zr)
            slope(m,lod,[(u0,e,z),(u1,e,z),(u1,vr,zr),(u0,vr,zr)],(0,o),col)
            fascia(m,(u0,e,z),(u1,e,z),(0,o))
            gutter(m,lod,u0+.05,u1-.05,e,z,o)
        if lod==0:m.box(u0,u1,vr-.09,vr+.09,zr-.04,zr+.035,'roof_asphalt',CAP)
    # west rake boards
    for e in (-6.7,5.5):
        fascia(m,(-28.5,e,zmain(e,-.6,7.95)),(-28.5,-.6,7.95),(-1,0))
    # eastern stretch with a hip at the east end; the south side clips under the third cross gable
    vr,zr=-2.35,8.2
    hip=19.43;es,en=-8.9,3.8;zs,zn=zmain(es,vr,zr),zmain(en,vr,zr);ue=25.85
    slope(m,lod,[(5.9,-7.6,zmain(-7.6,vr,zr)),(9.55,-7.6,zmain(-7.6,vr,zr)),(9.55,es,zs),(ue,es,zs),(hip,vr,zr),(5.9,vr,zr)],(0,-1))
    slope(m,lod,[(5.9,en,zn),(ue,en,zs+.1),(hip,vr,zr),(5.9,vr,zr)],(0,1),RF2,under=False)
    slope(m,lod,[(ue,es,zs),(ue,en,zs+.1),(hip,vr,zr)],(1,0),RF,under=False)
    fascia(m,(9.55,es,zs),(ue,es,zs),(0,-1));gutter(m,lod,9.6,ue-.05,es,zs,-1)
    fascia(m,(ue,es,zs),(ue,en,zs+.1),(1,0))
    fascia(m,(9.55,es,zs),(9.55,-7.6,zmain(-7.6,vr,zr)),(-1,0))
    if lod==0:
        m.box(5.9,hip,vr-.09,vr+.09,zr-.04,zr+.035,'roof_asphalt',CAP)
        for v,z in ((es,zs),(en,zs+.1)):m.tube((ue,v,z+.02),(hip,vr,zr+.02),.06,n=6,slot='roof_asphalt',color=CAP)

GAB=((-18.75,8.5),(-6.6,8.7),(5.9,8.8))
VS,VN=-7.95,6.8                                             # roof ends of the cross gables
def cross_gable(m,lod,uc,zr):
    ze=zr-.75*3.9;wz=zr-.75*3.55;a,b=uc-3.55,uc+3.55
    for o in (-1,1):
        e=uc+o*3.9
        slope(m,lod,[(e,VS,ze),(e,VN,ze),(uc,VN,zr),(uc,VS,zr)],(o,0))
        fascia(m,(e,VS,ze),(e,VN,ze),(o,0))
        for v,d in ((VS,-1),(VN,1)):fascia(m,(e,v,ze),(uc,v,zr),(0,d),.24)
        f=('u',uc+o*3.55,o)
        face(m,f,[(-7.6,-.9),(6.45,-.9),(6.45,wz-.05),(-7.6,wz-.05)],'clapboard',SID)
        if lod==0:
            for s0,s1 in ((-7.6,-7.46),(6.31,6.45)):box(m,f,s0,s1,0,.04,0,wz-.2,'paint',TRM)
            m.box(e,e+o*.1,VS+.05,VN-.05,ze-.16,ze-.06,'metal',GUT)
    if lod==0:m.box(uc-.09,uc+.09,VS,VN,zr-.04,zr+.035,'roof_asphalt',CAP)
    for v,o in ((-7.6,-1),(6.45,1)):
        f=('v',v,o)
        face(m,f,[(a,-.9),(b,-.9),(b,wz-.05),(a,wz-.05)],'clapboard',SID)
        face(m,f,[(a,wz-.05),(b,wz-.05),(uc,zr-.05)],'wall_shingle',SHG)
        if lod==0:
            for x0,x1 in ((a,a+.14),(b-.14,b)):box(m,f,x0,x1,0,.04,0 if v<0 else 3.68,wz-.2,'paint',TRM)
            box(m,f,a,b,0,.07,wz-.11,wz+.05,'paint',TRM)
    s=('v',-7.6,-1);n=('v',6.45,1)
    # south: slider and a window below, two windows above, attic window
    slider(m,lod,s,uc+1.35);window(m,lod,s,uc-1.55,.9,1.5,1.25,2)
    for d in (-1.6,1.6):window(m,lod,s,uc+d,3.55,1.5,1.35,2)
    window(m,lod,s,uc,zr-2.45,.95,.8)
    # north above the garage
    for d in (-1.5,1.5):window(m,lod,n,uc+d,3.95,1.45,1.2,2)
    window(m,lod,n,uc,zr-2.45,.95,.8)
    # garage, a low part standing 1.05 m out under its own shed roof
    gv=7.5;g=('v',gv,1);z0=ground(uc)-.02
    face(m,g,[(a,-.9),(b,-.9),(b,3.05),(a,3.05)],'clapboard',SID2)
    for x,o in ((a,-1),(b,1)):
        f=('u',x,o)
        face(m,f,[(6.45,-.9),(gv,-.9),(gv,3.05),(6.45,3.5)],'clapboard',SID2)
        if lod==0:box(m,f,gv-.14,gv,0,.04,0,2.9,'paint',TRM)
    slope(m,lod,[(a-.25,8.0,3.04),(b+.25,8.0,3.04),(b+.25,6.45,3.66),(a-.25,6.45,3.66)],(0,1),RF2)
    fascia(m,(a-.25,8.0,3.04),(b+.25,8.0,3.04),(0,1),.17)
    for x,o in ((a-.25,-1),(b+.25,1)):fascia(m,(x,8.0,3.04),(x,6.45,3.66),(o,0),.17)
    garage(m,lod,g,uc,4.9,z0)
    if lod==0:
        for x0,x1 in ((a,a+.14),(b-.14,b)):box(m,g,x0,x1,0,.04,0,2.88,'paint',TRM)
        box(m,g,uc-3.0,uc+3.0,0,1.0,z0-.25,z0+.02,'concrete',CONC)

def wing(m,lod):
    uc,zr=21.6,6.62;                                      # 6.8 in the scan; kept under the hip plane
    ze=zr-.72*4.25;wz=zr-.72*3.9;a,b=uc-3.95,uc+3.95;v1=7.9
    for o in (-1,1):
        e=uc+o*4.25
        slope(m,lod,[(e,-2.35,ze),(e,v1,ze),(uc,v1,zr),(uc,-2.35,zr)],(o,0))
        fascia(m,(e,-2.35 if o<0 else 3.8,ze),(e,v1,ze),(o,0))
        fascia(m,(e,v1,ze),(uc,v1,zr),(0,1),.24)
        f=('u',uc+o*3.95,o)
        v0=3.45 if o>0 else 3.0
        face(m,f,[(v0,-.9),(7.55,-.9),(7.55,wz-.05),(v0,wz-.05)],'clapboard',SID)
        if lod==0:
            box(m,f,7.41,7.55,0,.04,.14,wz-.2,'paint',TRM)
            if o>0:box(m,f,3.45,7.55,0,.025,-.9,-.04,'concrete',FND);box(m,f,3.45,7.41,0,.05,-.04,.14,'paint',TRM)
            m.box(e,e+o*.1,3.85 if o>0 else 3.5,v1-.05,ze-.16,ze-.06,'metal',GUT)
    if lod==0:m.box(uc-.09,uc+.09,-2.35,v1,zr-.04,zr+.035,'roof_asphalt',CAP)
    f=('v',7.55,1)
    zs=4.78;d=(zr-zs)/.72                                   # shingles only above the upper windows
    face(m,f,[(a,-.9),(b,-.9),(b,wz-.05),(uc+d,zs-.05),(uc-d,zs-.05),(a,wz-.05)],'clapboard',SID)
    face(m,f,[(uc-d,zs-.05),(uc+d,zs-.05),(uc,zr-.05)],'wall_shingle',SHG)
    if lod==0:box(m,f,uc-d+.1,uc+d-.1,0,.07,zs-.1,zs+.04,'paint',TRM)
    z0=ground(uc)-.02
    garage(m,lod,f,uc,4.9,z0)
    for d in (-1.35,1.35):window(m,lod,f,uc+d,3.35,1.4,1.15,2)
    window(m,lod,f,uc,5.25,.8,.55)
    if lod==0:
        for x0,x1 in ((a,a+.14),(b-.14,b)):box(m,f,x0,x1,0,.04,0,wz-.2,'paint',TRM)
        box(m,f,a+.14,b-.14,0,.06,2.6,2.76,'paint',TRM)
        box(m,f,uc-3.0,uc+3.0,0,1.0,z0-.25,z0+.02,'concrete',CONC)
        e=('u',b,1)
        window(m,lod,e,5.5,1.0,1.0,1.3)

def dormer(m,lod,uc,zr,vf,vr,mzr,win):
    """Small gable standing on the north eave: front at v=vf, roof running back into the main slope."""
    half=1.55;ze=zr-.6*half;zw=ze+.02
    back=lambda z:max(vr,vr+(mzr-z)/PITCH)        # where the main north slope reaches height z
    zb=zmain(vf,vr,mzr)-.15
    f=('v',vf,1)
    w=1.35
    face(m,f,[(uc-w,zb),(uc+w,zb),(uc+w,zr-.6*w-.05),(uc,zr-.05),(uc-w,zr-.6*w-.05)],'wall_shingle',SHG)
    for o in (-1,1):
        e=uc+o*half
        slope(m,lod,[(e,vf+.35,ze),(e,back(ze),ze),(uc,back(zr),zr),(uc,vf+.35,zr)],(o,0),under=False)
        fascia(m,(e,vf+.35,ze),(e,back(ze),ze),(o,0),.14)
        fascia(m,(e,vf+.35,ze),(uc,vf+.35,zr),(0,1),.18)
        if lod==0:poly(m,[(e,vf+.35,ze-.1),(e,vf,ze-.1),(uc,vf,zr-.1),(uc,vf+.35,zr-.1)],'paint',TRM,(-o,0,-1))
        x=uc+o*w;z=zr-.6*w-.05
        poly(m,[(x,vf,zb),(x,vf,z),(x,back(z),z)],'wall_shingle',SHG,(o,0,0))
        if lod==0:box(m,f,min(x,x-o*.12),max(x,x-o*.12),0,.035,zb,z-.1,'paint',TRM)
    z0,ww,h=win
    window(m,lod,f,uc,z0,ww,h,2)

def porch(m,lod,u0,u1,vw,ve,zw,ze,us,ds):
    """Entry porch against the north wall v=vw: shed roof to v=ve, posts, deck at the floor, door at us, steps."""
    slope(m,lod,[(u0,ve,ze),(u1,ve,ze),(u1,vw,zw),(u0,vw,zw)],(0,1),RF2)
    fascia(m,(u0,ve,ze),(u1,ve,ze),(0,1),.16)
    for x,o in ((u0,-1),(u1,1)):
        fascia(m,(x,ve,ze),(x,vw,zw),(o,0),.16)
    vp=ve-.28;g=ground((u0+u1)/2)
    if lod==0:m.box(u0+.1,u1-.1,vp-.09,vp+.09,ze-.34,ze-.14,'paint',TRM)
    for x in (u0+.22,u1-.22):
        m.box(x-.08,x+.08,vp-.08,vp+.08,0,ze-.14,'paint',TRM,'ud')
        if lod==0:
            m.box(x-.11,x+.11,vp-.11,vp+.11,0,.1,'paint',TRM,'d')
            m.box(x-.11,x+.11,vp-.11,vp+.11,ze-.42,ze-.34,'paint',TRM)
    m.box(u0+.1,u1-.1,vw,ve-.16,-.16,0,'wood',DECK)
    m.box(u0+.16,u1-.16,vw,ve-.24,g-.2,-.16,'wood','#6f6a5f','ud')
    f=('v',vw,1)
    door(m,lod,f,us)
    window(m,lod,f,us+ds,1.0,.55,1.1)
    steps(m,lod,('v',ve-.16,1),us,1.5,0,g)
    if lod:return
    # railing on the open parts of the front and the two ends
    def rail(a,b,along,at):
        if b-a<.35:return
        def bx(p0,p1,q0,q1,z0,z1):
            if along=='u':m.box(p0,p1,q0,q1,z0,z1,'paint',TRM)
            else:m.box(q0,q1,p0,p1,z0,z1,'paint',TRM)
        bx(a,b,at-.04,at+.04,.93,1.0);bx(a,b,at-.025,at+.025,.12,.17)
        n=max(1,int((b-a)/.19))
        for k in range(1,n):
            x=a+(b-a)*k/n;bx(x-.02,x+.02,at-.02,at+.02,.17,.93)
    if g<-.45:
        rail(u0+.3,us-.8,'u',vp);rail(us+.8,u1-.3,'u',vp)
    for x in (u0+.22,u1-.22):rail(vw+.06,vp-.08,'v',x)

def wall_band(m,lod,f,s0,s1,top):
    face(m,f,[(s0,-.9),(s1,-.9),(s1,top),(s0,top)],'clapboard',SID)
    if lod==0:
        box(m,f,s0,s1,0,.05,-.04,.14,'paint',TRM)
        box(m,f,s0,s1,0,.025,-.9,-.04,'concrete',FND)

def drain(m,lod,f,s,top):
    if lod:return
    box(m,f,s-.04,s+.04,.04,.12,.2,top,'metal',GUT);box(m,f,s-.04,s+.04,.04,.36,.12,.2,'metal',GUT)

def build(b,lod,mm,pieces):
    m=Mesh('t')
    main_roof(m,lod)
    for uc,zr in GAB:cross_gable(m,lod,uc,zr)
    wing(m,lod)

    # ------------------------------------------------ north wall between the garages
    for s0,s1,v,vr,zr in ((-28.1,-22.3,5.15,-.6,7.95),(-15.2,-10.15,4.45,-1.15,8.25),(-3.05,2.35,4.45,-1.15,8.25),(9.45,17.65,3.45,-2.35,8.2)):
        wall_band(m,lod,('v',v,1),s0,s1,zmain(v,vr,zr)-.06)
    porch(m,lod,-26.7,-22.45,5.15,6.75,3.3,2.95,-24.6,-1.25)
    porch(m,lod,-15.05,-10.3,4.45,7.3,3.75,3.15,-12.5,1.3)
    porch(m,lod,-2.9,2.2,4.45,6.6,3.7,3.2,-.3,-1.4)
    porch(m,lod,10.2,14.6,3.45,4.95,3.55,3.15,12.4,1.15)
    dormer(m,lod,-24.9,6.6,5.1,-.6,7.95,(4.05,1.5,1.1))
    dormer(m,lod,-12.5,7.0,4.4,-1.15,8.25,(4.5,1.6,1.1))
    dormer(m,lod,-.3,6.9,4.4,-1.15,8.25,(4.5,1.6,1.05))
    dormer(m,lod,12.4,6.1,3.4,-2.35,8.2,(4.2,1.3,.85))
    # windows beside the porches
    window(m,lod,('v',5.15,1),-27.4,1.0,.9,1.3)
    for x in (15.9,):window(m,lod,('v',3.45,1),x,1.0,1.5,1.3,2)

    # ------------------------------------------------ south wall between the cross gables
    for s0,s1,v,vr,zr in ((-28.1,-22.3,-6.35,-.6,7.95),(-15.2,-10.15,-6.65,-1.15,8.25),(-3.05,2.35,-6.65,-1.15,8.25),(9.45,25.5,-7.9,-2.35,8.2)):
        wall_band(m,lod,('v',v,-1),s0,s1,zmain(v,vr,zr)-.06)
    f=('v',-6.35,-1);slider(m,lod,f,-25.9);window(m,lod,f,-23.5,.9,1.2,1.3)
    f=('v',-6.65,-1)
    for s0 in (-15.2,-3.05):window(m,lod,f,s0+1.3,.9,1.5,1.3,2);window(m,lod,f,s0+3.9,.9,1.0,1.3)
    f=('v',-7.9,-1)
    window(m,lod,f,11.2,.9,1.5,1.3,2);slider(m,lod,f,14.4);window(m,lod,f,19.0,.9,1.8,1.3,2);window(m,lod,f,23.2,.9,1.2,1.3)
    for x in (9.9,17.3,25.0):                               # posts of the rear porch roof
        m.box(x-.08,x+.08,-8.75,-8.59,ground(x,GS)-.2,3.5,'paint',TRM,'ud')
    if lod==0:m.box(9.7,25.6,-8.76,-8.58,3.28,3.46,'paint',TRM)

    # ------------------------------------------------ west and east ends
    w=('u',-28.1,-1)
    za=lambda v:zmain(v,-.6,7.95)-.06
    face(m,w,[(-6.35,-.9),(5.15,-.9),(5.15,za(5.15)),(-.6,za(-.6)),(-6.35,za(-6.35))],'clapboard',SID)
    for v in (-3.6,2.4):window(m,lod,w,v,.9,1.5,1.35,2);window(m,lod,w,v,3.6,1.2,1.25,1)
    window(m,lod,w,-.6,5.9,.9,.75)
    e=('u',25.5,1)
    face(m,e,[(-7.9,-.9),(3.45,-.9),(3.45,3.72),(-7.9,3.72)],'clapboard',SID)
    for v,ww,n in ((-5.6,1.5,2),(-2.2,1.0,1),(1.4,1.5,2)):window(m,lod,e,v,1.1,ww,1.35,n)
    if lod==0:
        for f,ss,top in ((w,(-6.35,5.01),3.2),(e,(-7.9,3.31),3.5)):
            for s in ss:box(m,f,s,s+.14,0,.04,.14,top,'paint',TRM)
        box(m,w,-6.35,5.15,0,.05,-.04,.14,'paint',TRM);box(m,e,-7.9,3.45,0,.05,-.04,.14,'paint',TRM)
        box(m,w,-6.35,5.15,0,.025,-.9,-.04,'concrete',FND);box(m,e,-7.9,3.45,0,.025,-.9,-.04,'concrete',FND)
        # electric meters on the west end, downspouts, wall vents, roof pipes
        for k in range(4):
            box(m,w,-5.9+k*.36,-5.62+k*.36,0,.13,.75,1.15,'metal','#8e9294');box(m,w,-5.84+k*.36,-5.68+k*.36,.13,.18,.88,1.05,'glass','#9fb0b6')
        box(m,w,-5.8,-5.74,0,.06,-.7,.75,'metal','#70736f')
        for x,v,o,top in ((-27.85,5.15,1,3.5),(-27.85,-6.35,-1,3.5),(-22.55,-6.35,-1,3.5),(-14.9,-6.65,-1,3.9),(2.1,-6.65,-1,3.9),(-10.35,4.45,1,3.9),(17.45,3.45,1,3.6)):
            drain(m,lod,('v',v,o),x,top)
        for x,v,o in ((-27.0,-6.35,-1),(-11.2,-6.65,-1),(1.3,-6.65,-1),(16.4,-7.9,-1),(21.2,-7.9,-1)):
            box(m,('v',v,o),x,x+.26,0,.06,2.35,2.57,'metal','#d6d5cf');box(m,('v',v,o),x+.04,x+.22,.06,.07,2.4,2.52,'metal','#6f7170')
        for u,v,vr,zr in ((-25.5,-3,-.6,7.95),(-14.5,-3.4,-1.15,8.25),(-11,-4,-1.15,8.25),(-1.5,-3.6,-1.15,8.25),(1,-2.8,-1.15,8.25),(13,-4.6,-2.35,8.2),(16.5,-5.2,-2.35,8.2),(12,.2,-2.35,8.2)):
            z=zmain(v,vr,zr);m.tube((u,v,z-.06),(u,v,z+.4),.07,n=8,slot='metal',color=MET)

    # ------------------------------------------------ patios and south decks, at the ground
    for uc,kind in ((-25.2,'deck'),(-18.75,'brick'),(-12.6,'brick'),(-6.6,'deck'),(-.4,'brick'),(5.9,'brick'),(14.4,'deck'),(21.0,'brick')):
        vw=-6.35 if uc<-22 else (-7.6 if uc in (-18.75,-6.6,5.9) else (-7.9 if uc>10 else -6.65))
        g=ground(uc,GS);s=('v',vw,-1)
        if kind=='brick':
            box(m,s,uc-2.3,uc+2.3,0,2.4,g-.25,g+.05,'brick',PAVE)
        else:
            top=max(g+.14,-.06)
            box(m,s,uc-2.2,uc+2.2,0,2.4,top-.14,top,'wood',DECK)
            box(m,s,uc-2.1,uc+2.1,0,2.3,g-.2,top-.14,'wood','#6f6a5f','ud')
    # steps at the sliders, where the ground lies lower
    for x,v in ((-25.9,-6.35),(-17.4,-7.6),(-5.25,-7.6),(7.25,-7.6),(14.4,-7.9)):
        steps(m,lod,('v',v,-1),x,1.75,0,ground(x,GS)+.05)
    mm.add(m,yaw=math.radians(TURN))
