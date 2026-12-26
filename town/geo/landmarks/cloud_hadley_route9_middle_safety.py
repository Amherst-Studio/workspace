"""Hadley Public Safety Complex (police and fire), East Street, Hadley (ma-110760_900796).

MEASURED  Footprint ring and the 2015 laser scan (scan/ma-110760_900796.npz), in a frame turned 2.4 degrees (the scan sits about
          .7 m south of the ring in that frame and is followed): south hall u -14.6..20.4, v -18.4..-2.8, ridge 10.8; north hall
          u -14.6..9.6, v 5.9..20.9, ridge 10.95; link between them u -14.4..1.6, ridge 9.2 running north, eaves about 3.5; pitch about
          37 degrees; three wall gables on the south eave (peaks 8.8), one dormer on the north slope of the south hall (9.4), two
          small ones on the link; porch roof on the south side (4.3 falling to 3.3); lattice radio mast just west (top 24.4).
FOUND     Look, for reference only, no pixel used: newspaper photos (gazettenet.com) of the east gable end
          (four upper windows, louvre, two deep porch bays, glazed middle entrance, name board, flag pole) and of the fire bays
          (three doors, four tall louvres above, goose-neck lamps) beside the link's east face with its dormer; MassGIS aerial
          pictures of 2021 and 2025 (grey metal roofs, dormers, porch, mast). The town's police and fire departments are here
          (OpenStreetMap, src/map.json).
INFERRED  The front is the east gable end of the south hall, toward East Street. The name board leaves out the person the complex
          is named after.
MADE UP   Windows and doors of the south, west and north sides, things on the ground at the back, the mast's bracing and aerials.
"""
import math,os,sys
import shapely as S
from shapely.geometry import Polygon,box
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned,face,q,bx,opening,shade,lamp,downpipe,louvre,column
from letters import sign

NAME='cloud_hadley_route9_middle_safety';IDS=['ma-110760_900796']
SID='#bbb09d';SID2='#b2a794';TRIM='#dcd9d0';ROOF='#8b9398';RIB='#9aa1a6';GL='#2c3940';GL2='#3d4a50';CONC='#9c998f';DOOR='#cfcdc4';IRON='#303335';FOOT=-1.0

# ------------------------------------------------------------ helpers (also used by the other files of this batch)
def polys(g):return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.004]

def gwall(f,outline,color,holes=(),slot='clapboard'):
    """Wall face at y=0 with any outline [(x,z)] and rectangular holes (x0,x1,z0,z1). Cut into upright strips, so no piece has a hole."""
    g=Polygon(outline).buffer(0)
    for x0,x1,z0,z1 in holes:g=g.difference(box(x0,z0,x1,z1))
    a,b,c,d=g.bounds;xs=sorted({a,c,*[h[0] for h in holes],*[h[1] for h in holes],*[p[0] for p in outline]})
    for u,w in zip(xs,xs[1:]):
        if w-u<.004:continue
        for p in polys(g.intersection(box(u,b-1,w,d+1))):
            C=list(S.geometry.polygon.orient(p.simplify(.001)).exterior.coords)[:-1]
            f.poly([(x,0,z) for x,z in C],slot,color)

def casing(f,x0,x1,z0,z1,color=TRIM,w=.11,d=.05,sill=True):
    bx(f,x0-w,x0,0,d,z0,z1,color,'wood','b');bx(f,x1,x1+w,0,d,z0,z1,color,'wood','b')
    bx(f,x0-w,x1+w,0,d+.02,z1,z1+w*1.3,color,'wood','b')
    if sill:bx(f,x0-w-.03,x1+w+.03,0,d+.05,z0-w,z0,color,'wood','b')

def windows(f,color,wins,lod,slot='clapboard',trim=TRIM,frame=TRIM,glass=GL,depth=.16):
    """wins: (x, width, z0, z1, mullions, transoms). Holes must have been left in the wall by the caller."""
    for x,w,z0,z1,nv,nh in wins:
        o=dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,bars=(nv,nh),depth=depth,frame=frame,glass=glass,sill=False,head=None)
        if lod:q(f,o['x0'],o['x1'],z0,z1,.012,glass,'glass');continue
        opening(f,o,color,slot);casing(f,o['x0'],o['x1'],z0,z1,trim)

def holes_of(wins):return [(x-w/2,x+w/2,z0,z1) for x,w,z0,z1,*_ in wins]

def doorway(f,x,w,z0,z1,lod,depth=.25,frame=TRIM,glass=GL,leaves=2,color=SID,trim=TRIM):
    """Glazed doors set back in the wall (hole x-w/2..x+w/2, z0..z1)."""
    a,b=x-w/2,x+w/2
    if lod:q(f,a,b,z0,z1,.012,glass,'glass');return
    d=-depth
    q(f,a,b,z0,z1,d,glass,'glass')
    f.poly([(a,depth,z1),(b,depth,z1),(b,0,z1),(a,0,z1)],'wood',trim)
    f.poly([(a,0,z0),(a,depth,z0),(a,depth,z1),(a,0,z1)],'wood',trim)
    f.poly([(b,0,z0),(b,depth,z0),(b,depth,z1),(b,0,z1)][::-1],'wood',trim)
    bx(f,a+.003,b-.003,-depth,.02,z0-.02,z0+.03,CONC,'concrete','')
    zt=min(z1,z0+2.15);lw=w/leaves
    for i in range(leaves):
        u,v=a+i*lw+.006,a+(i+1)*lw-.006
        for p,r in ((u,u+.09),(v-.09,v)):bx(f,p,r,-depth,-depth+.05,z0,zt,frame,'metal','bd')
        bx(f,u+.09,v-.09,-depth,-depth+.05,z0+.035,z0+.24,frame,'metal','b');bx(f,u+.09,v-.09,-depth,-depth+.05,zt-.1,zt-.006,frame,'metal','b')
        bx(f,u+.09,v-.09,-depth,-depth+.03,z0+1.0,z0+1.06,frame,'metal','b')
        h=v-.17 if i%2==0 else u+.13
        bx(f,h,h+.04,-depth+.06,-depth+.11,z0+.9,z0+1.3,'#b8b6ae','metal','')
    casing(f,a,b,z0,z1,trim,sill=False)

def slab(m,pts,slot,color,thick=.12,under=TRIM,lod=0):
    """A roof plane (corners counter-clockwise from above) with its underside."""
    m.poly(pts,slot,color)
    if not lod:m.poly([(x,y,z-thick) for x,y,z in pts][::-1],'wood',under)

def band(m,a,b,h=.2,color=TRIM,slot='wood'):
    """Fascia board hanging under the edge a -> b (seen from outside with a on the left)."""
    m.poly([(a[0],a[1],a[2]-h),(b[0],b[1],b[2]-h),(b[0],b[1],b[2]),(a[0],a[1],a[2])],slot,color)

def gable_roof(m,axis,a0,a1,c,ze_lo,zr,wlo,whi,lod,color=ROOF,rib=RIB,seam=.62,slot='roof_seam',ends=(True,True),ridge=True,trim=TRIM):
    """Gable roof; ridge along axis ('u' or 'v') from a0 to a1 at cross coordinate c, height zr; eaves wlo / whi to the low / high side
    of the cross coordinate, edge heights ze_lo=(z low side, z high side)."""
    P=(lambda a,t,z:(a,c+t,z)) if axis=='u' else (lambda a,t,z:(c-t,a,z))
    zl,zh=ze_lo
    for s,w,ze in ((-1,wlo,zl),(1,whi,zh)):
        e0,e1,r1,r0=P(a0,s*w,ze),P(a1,s*w,ze),P(a1,0,zr),P(a0,0,zr)
        slab(m,[e0,e1,r1,r0] if s<0 else [e1,e0,r0,r1],slot,color,.12,trim,lod)
        band(m,e0,e1,.2,trim) if s<0 else band(m,e1,e0,.2,trim)
        if lod:continue
        for i,end in enumerate((a0,a1)):
            if not ends[i]:continue
            A,B=P(end,s*w,ze),P(end,0,zr)
            if (s<0)==(i==0):band(m,B,A,.22,trim)
            else:band(m,A,B,.22,trim)
        if seam:
            n=int((a1-a0)/seam)
            for k in range(1,n):
                a=a0+(a1-a0)*k/n;Q=[P(a-.025,s*w,ze+.035),P(a+.025,s*w,ze+.035),P(a+.025,0,zr+.035),P(a-.025,0,zr+.035)]
                m.poly(Q if s<0 else Q[::-1],'metal',rib)
    if ridge and not lod:
        p,r=P(a0,0,zr),P(a1,0,zr)
        m.box(min(p[0],r[0])-(.08 if axis=='v' else 0),max(p[0],r[0])+(.08 if axis=='v' else 0),min(p[1],r[1])-(.08 if axis=='u' else 0),max(p[1],r[1])+(.08 if axis=='u' else 0),zr-.02,zr+.1,'metal',rib,'d')

def corner(f,L,z0,zl,zr,color=TRIM,w=.18):
    bx(f,0,w,0,.045,z0,zl,color,'wood','b');bx(f,L-w,L,0,.045,z0,zr,color,'wood','b')

# ------------------------------------------------------------ this building
SR=(-10.75,10.8);NR=(13.25,10.95);K=.74        # ridge v and height of the two halls
def zs(v):return SR[1]-K*abs(v-SR[0])
def zn(v):return NR[1]-K*abs(v-NR[0])

def south_side(m,lod):
    u0,u1,v=-14.6,20.4,-18.4;L=u1-u0;eave=zs(v)-.04;D=[-5.2,3.0,11.1]
    def fn(f,L):
        X=lambda u:u-u0
        wins=[(X(u),1.1,.85,2.45,0,1) for u in (-13.0,-11.6,.2,2.1,6.4,8.3,13.2,15.1,18.2)]
        wins+=[(X(u),1.3,5.55,6.95,1,1) for u in D]+[(X(u),1.0,.95,2.35,0,1) for u in (-9.6,-4.4)]
        top=[(L,eave)]
        for u in D[::-1]:top+=[(X(u)+2.1,eave),(X(u)+2.1,7.1),(X(u),8.72),(X(u)-2.1,7.1),(X(u)-2.1,eave)]
        gwall(f,[(0,FOOT),(L,FOOT),*top,(0,eave)],SID,holes_of(wins)+[(X(-7.9),X(-6.1),0,2.45)])
        windows(f,SID,wins,lod);doorway(f,X(-7.0),1.8,0,2.45,lod)
        if lod:return
        for a,b in ((.21,X(-10.7)),(X(-3.2),L-.21)):bx(f,a,b,0,.05,3.22,3.4,TRIM,'wood','b')
        bx(f,.21,X(-8.05),0,.06,FOOT,.22,CONC,'concrete','b');bx(f,X(-5.95),L-.21,0,.06,FOOT,.22,CONC,'concrete','b')
        corner(f,L,.2,eave,eave)
        for x in (.45,X(-.9),X(7.0),X(19.8)):downpipe_(f,x,eave)
        lamp(f,X(-5.6),2.1)
    face(m,(u0,v),(u1,v),fn)
    for u in D:                                                     # wall gables: two roof planes back to the hall roof
        vf=v-.28;vr=SR[0]-(SR[1]-8.8)/K;ze=8.8-2.35*.77;vc=SR[0]-(SR[1]-ze)/K
        slab(m,[(u,vf,8.8),(u-2.35,vf,ze),(u-2.35,vc,ze),(u,vr,8.8)],'roof_seam',ROOF,.1,TRIM,lod)
        slab(m,[(u+2.35,vf,ze),(u,vf,8.8),(u,vr,8.8),(u+2.35,vc,ze)],'roof_seam',ROOF,.1,TRIM,lod)
        band(m,(u-2.35,vf,ze),(u,vf,8.8),.2);band(m,(u,vf,8.8),(u+2.35,vf,ze),.2)
        for s in (-1,1):                                            # cheeks
            x=u+s*2.1;P=[(x,v,zs(v)),(x,SR[0]-(SR[1]-7.1)/K,7.1),(x,v,7.1)]
            m.poly(P if s>0 else P[::-1],'clapboard',SID)

def downpipe_(f,x,z1,z0=.1):
    bx(f,x-.05,x+.05,.02,.12,z0,z1-.1,TRIM,'metal','b')

def east_gable_police(m,lod):
    """The front: gable end with the name board, two deep porch bays and the glazed entrance."""
    u=20.4;v0,v1=-18.4,-2.8;L=v1-v0;mid=SR[0]-v0
    def fn(f,L):
        za,zb=zs(v0)-.04,zs(v1)-.04
        bays=[(mid-7.0,mid-2.55,0,4.7),(mid+2.55,mid+7.0,0,4.7)]
        wins=[(mid+d,1.1,5.2,7.15,0,1) for d in (-3.4,-1.15,1.15,3.4)]
        gwall(f,[(0,FOOT),(L,FOOT),(L,zb),(mid,SR[1]-.04),(0,za)],SID,holes_of(wins)+bays+[(mid-1.4,mid+1.4,0,2.8)])
        windows(f,SID,wins,lod,depth=.45,frame='#b9b7b0')
        doorway(f,mid,2.8,0,2.8,lod,.35,frame='#8d7f62',leaves=2)
        for a,b,c,d in bays:
            back=1.7;w=[((a+b)/2+(-.9 if a<mid else .9),1.05,.8,2.7,0,1)]
            if lod:
                q(f,a,b,c,d,-back,SID2,'clapboard')
            else:
                bk=type(f)();gwall(bk,[(a,FOOT),(b,FOOT),(b,d),(a,d)],SID2,holes_of(w));windows(bk,SID2,w,0);f.add(bk,at=(0,back,0))
            f.poly([(a,0,FOOT),(a,back,FOOT),(a,back,d),(a,0,d)],'clapboard',SID)
            f.poly([(b,back,FOOT),(b,0,FOOT),(b,0,d),(b,back,d)],'clapboard',SID)
            f.poly([(a,back,d),(b,back,d),(b,0,d),(a,0,d)],'wood',TRIM)
            f.poly([(a,0,.03),(b,0,.03),(b,back,.03),(a,back,.03)],'concrete',CONC)
            if lod:continue
            casing(f,a,b,0,d,TRIM,.2,.07,False)
            bx(f,a,b,-back,-back+.06,3.2,3.42,TRIM,'wood','b')
        if lod:
            q(f,mid-2.15,mid+2.15,4.0,4.95,.04,TRIM,'paint');q(f,mid-.7,mid+.7,8.0,9.35,.03,'#8f8d86','metal');return
        for a,b in ((.21,mid-7.25),(mid-2.3,mid-1.6),(mid+1.6,mid+2.3),(mid+7.25,L-.21)):bx(f,a,b,0,.05,3.22,3.4,TRIM,'wood','b')
        bx(f,.21,mid-7.25,0,.06,FOOT,.22,CONC,'concrete','b');bx(f,mid+7.25,L-.21,0,.06,FOOT,.22,CONC,'concrete','b')
        corner(f,L,.2,za,zb)
        casing(f,mid-.7,mid+.7,8.0,9.35,TRIM,.12);q(f,mid-.7,mid+.7,8.0,9.35,.012,'#4d4f4c','metal')
        z=8.1
        while z<9.3:
            f.poly([(mid-.66,-.07,z),(mid+.66,-.07,z),(mid+.66,-.015,z+.1),(mid-.66,-.015,z+.1)],'wood',TRIM);z+=.16
        bx(f,mid-2.2,mid+2.2,0,.09,3.96,5.0,'#e2e0d8','paint','b')
        for z0,z1 in ((3.93,3.98),(4.98,5.03)):bx(f,mid-2.24,mid+2.24,0,.11,z0,z1,IRON,'metal','b')
        sign(f,'PUBLIC SAFETY COMPLEX',mid,-.095,4.35,.232,0,.02,'paint','#24262a',style='serif',lod=0)
        for s in (-1,1):bx(f,mid+s*1.95-.09,mid+s*1.95+.09,0,.16,2.3,2.62,'#e3d9b0','lit_glass','b')
        # flag pole in front
        x=mid+1.6;d=4.2
        f.tube((x,-d,-.3),(x,-d,11.0),.085,.05,8,'metal','#b9bcbc')
        f.tube((x,-d,11.0),(x,-d,11.14),.09,n=6,slot='metal',color='#b59a52')
        for i in range(7):
            z0=9.55+i*.17;c='#8f3a3a' if i%2==0 else '#d5d2c9'
            for s in (1,-1):
                P=[(x+.07,-d-.012*s,z0),(x+.95,-d-.012*s,z0-.35),(x+.95,-d-.012*s,z0-.18),(x+.07,-d-.012*s,z0+.17)];f.poly(P if s>0 else P[::-1],'paint',c)
        for s in (1,-1):
            P=[(x+.07,-d-.024*s,10.06),(x+.45,-d-.024*s,9.91),(x+.45,-d-.024*s,10.43),(x+.07,-d-.024*s,10.58)];f.poly(P if s>0 else P[::-1],'paint','#2e3c60')
        bx(f,mid-1.7,mid+1.7,0,3.2,-.3,.025,CONC,'concrete','bd')
    face(m,(u,v0),(u,v1),fn)

def east_gable_fire(m,lod):
    u=9.6;v0,v1=5.9,20.9;mid=NR[0]-v0
    def fn(f,L):
        za,zb=zn(v0)-.04,zn(v1)-.04;doors=[2.55,7.45,12.35];dw=3.7;dh=4.05
        lv=[mid+d for d in (-3.45,-1.15,1.15,3.45)]
        gwall(f,[(0,FOOT),(L,FOOT),(L,zb),(mid,NR[1]-.04),(0,za)],SID,[(x-dw/2,x+dw/2,0,dh) for x in doors])
        for x in doors:
            a,b=x-dw/2,x+dw/2
            if lod:q(f,a,b,0,dh,.012,DOOR,'metal_panel');q(f,a+.2,b-.2,1.75,2.25,.02,GL,'glass');continue
            d=.22
            f.poly([(a,d,dh),(b,d,dh),(b,0,dh),(a,0,dh)],'wood',TRIM)
            f.poly([(a,0,0),(a,d,0),(a,d,dh),(a,0,dh)],'wood',TRIM);f.poly([(b,d,0),(b,0,0),(b,0,dh),(b,d,dh)],'wood',TRIM)
            for i in range(8):
                z0=i*dh/8;q(f,a,b,z0+.02,z0+dh/8,-d,DOOR,'metal_panel');q(f,a,b,z0,z0+.02,-d-.015,'#8d8b84','metal')
            for k in range(4):
                wx=a+.22+k*(dw-.44)/4;bx(f,wx+.06,wx+(dw-.44)/4-.06,-d,-d+.012,1.66,2.02,GL,'glass','bd')
            casing(f,a,b,0,dh,TRIM,.16,.07,False)
            bx(f,a-.1,b+.1,0,2.2,-.3,.02,CONC,'concrete','bd')
        for x in lv:
            if lod:q(f,x-.4,x+.4,5.15,7.3,.02,TRIM,'metal');continue
            casing(f,x-.4,x+.4,5.15,7.3,TRIM,.11,.06);q(f,x-.4,x+.4,5.15,7.3,.012,'#55574f','metal')
            z=5.22
            while z<7.25:
                f.poly([(x-.38,-.07,z),(x+.38,-.07,z),(x+.38,-.015,z+.11),(x-.38,-.015,z+.11)],'metal','#cdcac0');z+=.17
        if lod:return
        for x in (.35,5.0,9.9,14.65):                          # goose-neck lamps between the doors
            f.tube((x,-.03,4.75),(x,-.45,4.9),.028,n=5,slot='metal',color=IRON,caps=False)
            f.tube((x,-.45,4.93),(x,-.45,4.66),.07,.2,8,'metal','#d8d7d0')
        for x in (.45,L-.45):
            for s in (-.25,.25):f.tube((x+s,-.55,-.2),(x+s,-.55,1.0),.08,n=8,slot='metal',color='#c2a23a')
        corner(f,L,.0,za,zb)
    face(m,(u,v0),(u,v1),fn)

def plain_wall(m,p0,p1,top,wins,lod,doors=(),extra=None,color=SID,band_z=3.22,pipes=()):
    """Side wall: top is a height or an outline function of L; doors: (x, width, z1, leaves)."""
    def fn(f,L):
        W=wins(L) if callable(wins) else wins
        out=top(L) if callable(top) else [(L,top),(0,top)]
        gwall(f,[(0,FOOT),(L,FOOT),*out],color,holes_of(W)+[(x-w/2,x+w/2,0,z) for x,w,z,n in doors])
        windows(f,color,W,lod)
        for x,w,z,n in doors:doorway(f,x,w,0,z,lod,leaves=n,frame='#7b7d7a')
        if extra:extra(f,L)
        if lod:return
        if band_z:
            t=0
            for a,b in sorted([(x-w/2-.12,x+w/2+.12) for x,w,z,n in doors if z>band_z-.1]+[(x-w/2-.12,x+w/2+.12) for x,w,z0,z1,*_ in W if z0<band_z+.18 and z1>band_z])+[(L,L)]:
                if min(a,L-.19)-max(t,.19)>.1:bx(f,max(t,.19),min(a,L-.19),0,.05,band_z,band_z+.18,TRIM,'wood','b')
                t=max(t,b)
        zl,zr=out[-1][1],out[0][1];corner(f,L,.2,zl,zr)
        for x in pipes:downpipe_(f,x,min(zl,zr))
    face(m,p0,p1,fn)

def draw(m,b,lod,pieces):
    south_side(m,lod);east_gable_police(m,lod);east_gable_fire(m,lod)
    # north side of the south hall, seen across the court and behind the link
    u0,u1,v=20.4,-14.6,-2.8;X=lambda u:u0-u
    plain_wall(m,(u0,v),(u1,v),zs(v)-.04,[(X(u),1.1,.85,2.45,0,1) for u in (17.6,15.6,12.4,10.4,5.2)],lod,doors=[(X(7.8),1.1,2.3,1)],pipes=(.45,X(2.3)))
    # west end of the south hall (back)
    v0,v1=-2.8,-18.4;mid=v0-SR[0];u=-14.6
    plain_wall(m,(u,v0),(u,v1),lambda L:[(L,zs(v1)-.04),(mid,SR[1]-.04),(0,zs(v0)-.04)],
        [(3.0,1.1,.85,2.45,0,1),(6.2,1.1,.85,2.45,0,1),(12.6,1.1,.85,2.45,0,1),(mid-1.3,1.0,5.3,6.9,0,1),(mid+1.3,1.0,5.3,6.9,0,1)],lod,doors=[(9.6,1.1,2.3,1)])
    # north hall: north side, west end, south side
    u0,u1,v=9.6,-14.6,20.9
    plain_wall(m,(u0,v),(u1,v),zn(v)-.04,[(x,1.1,.95,2.4,0,1) for x in (2.2,4.0,9.0,10.8,17.0,18.8,21.8)],lod,doors=[(13.6,1.1,2.3,1)],pipes=(.45,23.7))
    v0,v1=20.9,5.9;mid=v0-NR[0]
    plain_wall(m,(-14.6,v0),(-14.6,v1),lambda L:[(L,zn(v1)-.04),(mid,NR[1]-.04),(0,zn(v0)-.04)],
        [(2.6,1.1,.95,2.4,0,1),(mid-1.0,.9,5.4,6.6,0,0),(mid+1.0,.9,5.4,6.6,0,0)],lod,doors=[(9.0,3.2,3.6,3),(12.6,1.1,2.3,1)])
    u0,u1,v=-14.6,9.6,5.9;X=lambda u:u-u0
    plain_wall(m,(u0,v),(u1,v),zn(v)-.04,[(X(u),1.1,.95,2.4,0,1) for u in (3.2,5.4,7.8)],lod)
    # link
    def east(L):
        return [(x,.68,.95,2.35,0,1) for x in (2.6,3.55,4.9,5.85,7.05,8.0)]+[(1.1,1.2,3.0,3.55,1,0)]
    def porchlet(f,L):
        if lod:return
        slab(f,[(.1,-1.3,2.62),(2.2,-1.3,2.62),(2.2,0,2.92),(.1,0,2.92)],'roof_seam',ROOF,.1)
        band(f,(.1,-1.3,2.62),(2.2,-1.3,2.62),.18)
        for x in (.25,2.05):bx(f,x-.06,x+.06,1.1,1.22,0,2.45,TRIM,'wood','d')
        bx(f,.1,2.2,0,1.5,-.3,.02,CONC,'concrete','bd')
    plain_wall(m,(1.6,-2.8),(1.6,5.9),3.45,east,lod,doors=[(1.15,1.05,2.3,1)],extra=porchlet,band_z=2.55,pipes=(.3,8.45))
    plain_wall(m,(-14.4,5.9),(-14.4,-2.8),3.45,[(1.8,1.1,.95,2.35,0,1),(3.6,1.1,.95,2.35,0,1)],lod,doors=[(6.6,1.1,2.3,1)],band_z=2.55,pipes=(.3,))
    # roofs
    gable_roof(m,'u',-14.95,20.75,SR[0],(zs(-18.75),zs(-2.45)),SR[1],8.0,8.3,lod)
    gable_roof(m,'u',-14.95,9.95,NR[0],(zn(5.55),zn(21.25)),NR[1],7.7,8.0,lod)
    gable_roof(m,'v',SR[0],NR[0],-6.2,(3.3,3.3),9.2,8.0,8.0,lod,ends=(False,False))
    # dormer on the north slope of the south hall (louvred front) and the two small ones on the link
    u=14.5;vf=-4.4;zf=zs(vf);pk=9.4;w=1.9;ze=pk-w*.76;vr=SR[0]+(SR[1]-pk)/K;vc=SR[0]+(SR[1]-ze)/K
    def dorm(f,L):
        gwall(f,[(.0,zf-.1),(2*w,zf-.1),(2*w,ze),(w,pk-.04),(0,ze)],SID)
        if lod:return
        casing(f,w-.45,w+.45,6.75,7.9,TRIM,.1);louvre(f,w,.9,6.75,7.9)
    face(m,(u+w,vf),(u-w,vf),dorm)
    slab(m,[(u,vf+.25,pk),(u,vr,pk),(u-w-.2,vc,ze-.15),(u-w-.2,vf+.25,ze-.15)],'roof_seam',ROOF,.1,TRIM,lod)
    slab(m,[(u,vr,pk),(u,vf+.25,pk),(u+w+.2,vf+.25,ze-.15),(u+w+.2,vc,ze-.15)],'roof_seam',ROOF,.1,TRIM,lod)
    for s in (-1,1):
        x=u+s*w;P=[(x,vf,zf),(x,vf,ze),(x,vc,ze)];m.poly(P if s>0 else P[::-1],'clapboard',SID)
        a,b=(x+s*.2,vf+.25,ze-.15),(u,vf+.25,pk)
        band(m,a,b,.18) if s>0 else band(m,b,a,.18)
    rz=lambda x:9.2-(9.2-3.3)/8.0*abs(x+6.2)
    for s,uf in ((1,-2.3),(-1,-10.1)):
        v=1.2;w=1.15;ze=7.35;pk=8.2;ur=-6.2+s*(9.2-pk)/(5.9/8);uc=-6.2+s*(9.2-ze)/(5.9/8);z0=rz(uf)
        P=[(uf,v-s*w,z0),(uf,v+s*w,z0),(uf,v+s*w,ze),(uf,v,pk),(uf,v-s*w,ze)];m.poly(P,'clapboard',SID)
        o=uf+s*.2
        A=[(o,v-s*(w+.15),ze-.1),(o,v,pk),(ur,v,pk),(uc,v-s*(w+.15),ze-.1)];B=[(o,v,pk),(o,v+s*(w+.15),ze-.1),(uc,v+s*(w+.15),ze-.1),(ur,v,pk)]
        for Q in (A,B):slab(m,Q,'roof_seam',ROOF,.08,TRIM,lod)
        for y in (v-s*w,v+s*w):
            T=[(uf,y,z0),(uf,y,ze),(uc,y,ze)];m.poly(T if (y-v)*s*s>0 else T[::-1],'clapboard',SID)
        if not lod:m.box(uf-.02 if s>0 else uf-.06,uf+.06 if s>0 else uf+.02,v-.4,v+.4,7.0,7.55,'metal','#cdcac0','')
    # porch on the south side
    u0,u1=-10.6,-3.3;vf=-22.1;v=-18.4
    slab(m,[(u0,vf,3.3),(u1,vf,3.3),(u1,v,4.3),(u0,v,4.3)],'roof_seam',ROOF,.12,TRIM,lod)
    band(m,(u0,vf,3.3),(u1,vf,3.3),.3);band(m,(u0,v,4.3),(u0,vf,3.3),.3);band(m,(u1,vf,3.3),(u1,v,4.3),.3)
    for x in (u0+.25,-8.4,-5.6,u1-.25):m.box(x-.09,x+.09,vf+.2,vf+.38,-.3,3.0,'wood',TRIM,'d')
    m.box(u0-.1,u1+.1,vf-.1,v,-.3,.02,'concrete',CONC,'d')
    if not lod:
        for i,u in enumerate((-14.0,-12.9)):                        # air conditioners on a pad by the south wall
            m.box(u,u+.85,-19.45,-18.75,0,.85,'metal','#b4b6b2','d');m.tube((u+.43,-19.1,.85),(u+.43,-19.1,.9),.3,n=10,slot='metal',color='#5a5d5b')
    # at the back: standby generator and the radio mast
    m.box(-17.0,-15.2,-.4,3.4,-.2,2.0,'metal_panel','#b9bab3','d')
    if not lod:
        m.box(-17.2,-15.0,-.6,3.6,-.3,.05,'concrete',CONC,'d');m.tube((-16.1,2.6,2.0),(-16.1,2.6,2.6),.12,n=8,slot='metal',color=IRON)
        for k in range(6):m.box(-17.02,-17.0,0+k*.5,.3+k*.5,.4,1.6,'metal','#6d706c','r')
    mast(m,-19.3,-6.4,lod)

def mast(m,x,y,lod,top=22.6):
    steel='#9a9fa0';n=4 if lod else 14
    def at(i,z):
        r=1.05-(.75*z/top);a=math.pi/4+i*math.pi/2;return (x+r*math.cos(a),y+r*math.sin(a),z)
    for i in range(4):m.tube(at(i,-.2),at(i,top),.07 if lod else .055,n=3 if lod else 4,slot='metal',color=steel,caps=False)
    if lod:return
    for k in range(n):
        z0,z1=top*k/n,top*(k+1)/n
        for i in range(4):
            m.tube(at(i,z0),at((i+1)%4,z1),.022,n=3,slot='metal',color=steel,caps=False)
            m.tube(at(i,z1),at((i+1)%4,z1),.022,n=3,slot='metal',color=steel,caps=False)
    for dx,dy,h in ((0,0,24.4),(.28,.28,23.9),(-.3,-.2,23.4)):
        m.tube((x+dx,y+dy,top-.1),(x+dx,y+dy,h),.035,n=4,slot='metal',color='#c9ccca')
    m.tube((x-1.0,y,18.6),(x+1.0,y,18.6),.04,n=4,slot='metal',color=steel)
    for s in (-1,1):m.tube((x+s*1.0,y,18.0),(x+s*1.0,y,19.8),.045,n=5,slot='metal',color='#d5d7d4')
    m.box(x-1.2,x+1.2,y-1.2,y+1.2,-.3,.08,'concrete',CONC,'d')
draw.angle=2.4
build=turned(draw)
