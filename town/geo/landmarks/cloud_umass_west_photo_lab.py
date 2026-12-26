"""Photo Laboratory, UMass Amherst (toa-10763): a small brick building of 1907 with a hip roof, built into a steep bank.

MEASURED (2015 public laser scan): main hip roof with its ridge at 13.45 m and eaves at about 9.9 m, two dormers on the
 south-east slope and one larger on the north-west slope, the lean-to roof (7.3 to 5.6 m) and the flat low block (3.3 m) at
 the north-east end, ground 7.4 m on the Hicks Way side and about -0.4 m on the north-west side.
MEASURED (record): outline.
FOUND (University of Massachusetts Amherst Libraries, YouMass wiki, "Photo Laboratory", quoting the Massachusetts Historical
 Commission survey of 2009, read as search-result text only, no photograph seen): brick, built 1907, hip roof with hip
 dormers, nine bays by four on the main storey, one and a half storeys on the south-east side and two and a half elsewhere,
 four six-over-six windows and a recessed entrance partly closed by a knee wall on the south-east side, two basement windows
 there, two symmetrical dormers with plain pilasters, slate on the north-east and north-west slopes, shingles south-east.
FOUND (MassGIS aerials 2019 to 2025): roof shape and tones, the low block at the north-east end.
INFERRED: the place of each window along the walls, the window and door sizes.
MADE UP: all colours of walls and trim, the stone base and its windows and door, the lower windows of both ends and the
 north-west side, the walls of the lean-to and the low block, lamps, rails and downpipes.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from old_campus_common import face,q,bx,turned

NAME='cloud_umass_west_photo_lab';IDS=['toa-10763'];SEAT={'toa-10763':-1.18}
BRICK='#96594a';BRICK2='#8e5446';STONE='#8a8076';SILL='#aca698';FRAME='#d3cec0';TRIM='#cdc7b8';SLATE='#5b6165';SHINGLE='#7d7a73'
GL=('#2e3b41','#394850','#33424a','#43535a');DOORC='#4a3b32';IRON='#2b2d2e';METAL='#777d80';CONC='#a39e93';BLOCK='#9b978e'
UA,UB,VF,VB=-15.83,10.26,-6.95,6.02
UM=-2.8;VR=-.47;RZ=13.45;EZ=9.9;R1,R2=-9.5,4.3;FL=7.42

def interp(tab,t):
    if t<=tab[0][0]:return tab[0][1]
    for (a,x),(b,y) in zip(tab,tab[1:]):
        if t<=b:return x+(y-x)*(t-a)/(b-a)
    return tab[-1][1]
GN=[(-16,-.65),(10,-.2)]                                             # north-west, by u
GS=[(-16,7.3),(-2,7.35),(10,8.1)]                                    # Hicks Way, by u
GW=[(-7,7.2),(-4,6.9),(-2,5.6),(0,4.5),(2,4.4),(4,3.0),(5.6,-.6)]    # south-west end, by v
GE=[(-7,7.4),(-4,5.0),(-2,3.6),(0,1.0),(2,0.),(6,-.2)]               # north-east end, by v

def reveal(f,x0,x1,z0,z1,dp,slot,col):
    for p in ([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],
              [(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],[(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)]):f.poly(p,slot,col)

def sash(f,x0,x1,z0,z1,d,h,over=3):
    """Six over six (or fewer lights) in a painted frame, at depth d."""
    zm=(z0+z1)/2
    for a,b,c,e in ((x0,x0+.07,z0,z1),(x1-.07,x1,z0,z1),(x0+.07,x1-.07,z1-.07,z1),(x0+.07,x1-.07,z0,z0+.09),(x0+.07,x1-.07,zm-.035,zm+.035)):
        q(f,a,b,c,e,d,FRAME,'paint')
    for c,e in ((z0+.09,zm-.035),(zm+.035,z1-.07)):
        for i in range(1,over):t=x0+(x1-x0)*i/over;q(f,t-.012,t+.012,c,e,d-.006,FRAME,'paint')
        t=(c+e)/2;q(f,x0+.07,x1-.07,t-.012,t+.012,d-.002,FRAME,'paint')

def window(f,o,col,slot):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.17;h=int(abs(x0*7+z0*3))
    reveal(f,x0,x1,z0,z1,dp,slot,col);q(f,x0,x1,z0,z1,-dp,GL[h%4],'glass');sash(f,x0,x1,z0,z1,-dp+.025,h,o.get('over',3))
    bx(f,x0-.08,x1+.08,0,.09,z0-.13,z0,SILL,'stone','b');bx(f,x0-.1,x1+.1,0,.045,z1,z1+.22,SILL,'stone','b')

def door(f,o,col,slot):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.2;zt=z0+2.12
    reveal(f,x0,x1,z0,z1,dp,'paint',TRIM);q(f,x0,x1,z0,z1,-dp,'#1e2427','glass')
    n=2 if x1-x0>1.3 else 1;w=(x1-x0)/n;d=-dp+.05
    for i in range(n):
        a,b=x0+i*w+.012,x0+(i+1)*w-.012;s,t=a+.13,b-.13
        for c,e,g,h in ((a,s,z0+.02,zt),(t,b,z0+.02,zt),(s,t,z0+.02,z0+.95),(s,t,zt-.15,zt)):q(f,c,e,g,h,d,DOORC,'paint')
        q(f,s,t,z0+.95,zt-.15,d-.025,'#465458','glass');q(f,s+.05,t-.05,z0+.2,z0+.8,d+.012,'#564539','paint')
        for g,h in ((s-.001+(t-s)/2-.012,s+(t-s)/2+.012),):q(f,g,h,z0+.95,zt-.15,d-.012,DOORC,'paint')
        k=b-.1 if (i==0 and n==2) else a+.07
        bx(f,k,k+.035,d+.04,d+.075,z0+.95,z0+1.2,'#a89460','metal','')
        for z in (z0+.97,z0+1.16):bx(f,k,k+.035,d,d+.04,z,z+.03,'#a89460','metal','bf')
    if z1-zt>.15:q(f,x0,x1,zt,zt+.08,d+.02,TRIM,'paint');q(f,x0+.06,x1-.06,zt+.08,z1-.05,d-.02,GL[1],'glass')
    for a,b,c,e in ((x0-.1,x0,z0,z1),(x1,x1+.1,z0,z1),(x0-.1,x1+.1,z1,z1+.1)):q(f,a,b,c,e,.022,TRIM,'paint')

def wall(f,L,z0,z1,ops,lod,col=BRICK,slot='brick'):
    ops=[o for o in ops if o['z0']>z0 and o['x0']>.01 and o['x1']<L-.01 and o['z1']<z1]
    if lod:
        q(f,0,L,z0,z1,0,col,slot)
        for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,DOORC if o.get('door') else GL[0],'paint' if o.get('door') else 'glass')
        return
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,col,slot);z=max(z,o['z1'])
        q(f,a,b,z,z1,0,col,slot)
    for o in ops:(door if o.get('door') else window)(f,o,col,slot)

def W(x,w,z0,z1,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,**k)

def lamp(f,x,z):
    bx(f,x-.035,x+.035,0,.12,z+.2,z+.24,IRON,'metal','b')
    bx(f,x-.08,x+.08,.05,.2,z-.1,z+.18,'#e8dfb8','lit_glass','');bx(f,x-.11,x+.11,.02,.23,z+.18,z+.25,IRON,'metal','')

def rail(m,pts,h=.98):
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        for k in (h,h*.5):m.tube((a[0],a[1],a[2]+k),(b[0],b[1],b[2]+k),.026,n=4,slot='metal',color=IRON,caps=False)
        n=max(1,round(math.dist(a[:2],b[:2])/1.3))
        for i in range(1 if j else 0,n+1):
            t=i/n;p=[a[c]+(b[c]-a[c])*t for c in range(3)];m.tube(p,(p[0],p[1],p[2]+h+.02),.03,n=4,slot='metal',color=IRON)

BAYS=[UM+2.9*k for k in range(-4,5)]                # nine bays of the main storey
ENDS=[-5.3,-2.07,1.13,4.37]                         # four of the ends
MAIN=(8.0,9.55);MID=(4.75,6.4);LOWZ=(1.25,2.55);BASE=3.6
RE0,RE1=UM-1.75,UM+1.75                             # the recessed entrance

def sides(m,lod):
    def run(p0,p1,fn):face(m,p0,p1,fn)
    # Hicks Way (south-east): x = u - UA
    def se(a,e):
        def fn(f,L):
            ops=[W(u-a,1.05,*MAIN) for u in (-12.3,-7.9,2.3,6.7) if a<u<e]
            wall(f,L,5.9,9.86,ops,lod)
            if lod:return
            for u in (-10.1,4.5):
                if a<u<e:
                    g=interp(GS,u);x=u-a
                    q(f,x-.55,x+.55,g+.05,g+.45,.012,GL[0],'glass')
                    for c,d in ((x-.6,x-.53),(x-.03,x+.03),(x+.53,x+.6)):q(f,c,d,g+.05,g+.45,.03,FRAME,'paint')
                    q(f,x-.6,x+.6,g+.45,g+.52,.03,FRAME,'paint');bx(f,x-.68,x+.68,0,.06,g+.52,g+.7,SILL,'stone','b')
            x=UA+.3 if a==UA else UB-.3
            f.tube((x-a,-.1,interp(GS,x)),(x-a,-.1,9.7),.05,n=6,slot='metal',color=METAL,caps=False)
        run((a,VF),(e,VF),fn)
    se(UA,RE0);se(RE1,UB)
    if not lod:
        for a,e in ((UA,RE0-.3),(RE1+.3,UB)):              # a soldier course under the eaves and the iron fence at the front
            bx(m_:=Mesh(),0,e-a,0,.03,9.66,9.84,'#7f4a3e','brick','blr');m.add(m_,at=(a,VF,0))
        for a,e in ((UA,UM-2.4),(UM+2.4,UB)):
            z=interp(GS,(a+e)/2);y=VF-2.1
            for k in (.95,.18):m.tube((a,y,interp(GS,a)+k),(e,y,interp(GS,e)+k),.02,n=4,slot='metal',color=IRON,caps=False)
            n=round((e-a)/.22)
            for i in range(n+1):
                x=a+(e-a)*i/n;g=interp(GS,x);r=.03 if i%8==0 else .012
                m.tube((x,y,g-.1),(x,y,g+(1.12 if i%8==0 else 1.02)),r,n=3 if i%8 else 4,slot='metal',color=IRON,caps=i%8==0)
    D=.95
    def back(f,L):
        wall(f,L,6.9,9.86,[W(L/2,1.7,FL,9.6,door=True)],lod)
        if not lod:lamp(f,L/2-1.25,9.0);lamp(f,L/2+1.25,9.0)
    run((RE0,VF+D),(RE1,VF+D),back)
    for p0,p1 in (((RE0,VF),(RE0,VF+D)),((RE1,VF+D),(RE1,VF))):run(p0,p1,lambda f,L:q(f,0,L,6.9,9.86,0,BRICK2))
    m.poly([(RE0,VF,9.66),(RE0,VF+D,9.66),(RE1,VF+D,9.66),(RE1,VF,9.66)],'paint',TRIM)
    q_=[(RE0,VF-1.25,FL),(RE1,VF-1.25,FL),(RE1,VF+D,FL),(RE0,VF+D,FL)];m.poly(q_,'concrete',CONC)
    m.box(RE0,RE1,VF-1.25,VF-.001,6.5,FL,'concrete',CONC,'ubd')
    if not lod:m.box(UM-1.0,UM+1.0,VF+D-.32,VF+D-.001,FL,FL+.07,'stone',SILL,'db')
    for u0,u1 in ((RE0-.3,RE0+.02),(RE1-.02,RE1+.3)):       # the knee wall
        m.box(u0,u1,VF-1.3,VF-.001,6.6,FL+.72,'brick',BRICK2,'db')
        m.box(u0-.05,u1+.05,VF-1.36,VF-.001,FL+.72,FL+.84,'stone',SILL,'b')
    m.box(RE0-.12,RE1+.12,VF-.12,VF-.001,9.6,9.79,'stone',SILL,'b')
    # south-west end: x runs from the north corner
    def sw(f,L):
        ops=[]
        for v in ENDS:
            x=VB-v;g=interp(GW,v);ops.append(W(x,1.05,*MAIN))
            if g<MID[0]-.15:ops.append(W(x,1.05,max(MID[0],g+.2),MID[1]))
        if interp(GW,4.37)<LOWZ[0]:ops.append(W(VB-4.37,.9,*LOWZ))
        wall(f,L,-1.1,9.86,ops,lod,BRICK2)
        if not lod:
            x=VB-4.9;f.tube((x+.7,-.1,3.1),(x+.7,-.1,9.7),.05,n=6,slot='metal',color=METAL,caps=False)
    run((UA,VB),(UA,VF),sw)
    # north-east end: x runs from the south corner
    def ne(f,L):
        ops=[W(v-VF,1.05,*MAIN) for v in ENDS]
        ops+=[W(v-VF,1.05,*MID) for v in ENDS[:1] if interp(GE,v)<MID[0]-.15]
        wall(f,L,-.8,9.86,ops,lod,BRICK2)
    run((UB,VF),(UB,VB),ne)
    # north-west: x runs from the north corner
    def nw(f,L):
        xs=[UB-u for u in BAYS]
        wall(f,L,BASE,9.86,[W(x,1.05,*r) for x in xs for r in (MAIN,MID)],lod)
        if not lod:
            for x in (.3,L-.3):f.tube((x,-.12,-.4),(x,-.12,9.7),.05,n=6,slot='metal',color=METAL,caps=False)
    run((UB,VB),(UA,VB),nw)
    def base(f,L):
        xs=[UB-u for u in BAYS]
        ops=[W(xs[i],.9,*LOWZ) for i in (0,1,3,5,6,8)]+[W(xs[2],1.1,-.42,2.15,door=True)]
        q_=[o for o in ops]
        wall(f,L,-1.15,BASE,q_,lod,STONE,'stone')
        if lod:return
        x=xs[2];bx(f,x-1.0,x+1.0,0,.75,2.45,2.6,CONC,'concrete','b');lamp(f,x+1.0,1.5)
    run((UB,VB),(UA,VB),base)
    if not lod:
        m.box(UA-.03,UB+.02,VB+.001,VB+.09,BASE-.02,BASE+.16,'stone',SILL,'b')
        x=UB-BAYS[2];u=UB-x;m.box(u-.9,u+.9,VB+.01,VB+1.2,-.9,-.42,'concrete',CONC,'d')

def slope(u,v):
    return min(EZ+(RZ-EZ)*(VB-v)/(VB-VR),EZ+(RZ-EZ)*(v-VF)/(VR-VF),EZ+.56*(u-UA),EZ+.6*(UB-u),RZ)

def roof(m,lod):
    o=.45;ks=(RZ-EZ)/(VR-VF);kn=(RZ-EZ)/(VB-VR);z=EZ-o*ks
    A,B,C,D=(UA-o,VF-o,z),(UB+o,VF-o,z),(UB+o,VB+o,z),(UA-o,VB+o,z);P,Q=(R1,VR,RZ),(R2,VR,RZ)
    m.poly([A,B,Q,P],'roof_asphalt',SHINGLE);m.poly([B,C,Q],'roof_slate',SLATE);m.poly([C,D,P,Q],'roof_slate',SLATE);m.poly([D,A,P],'roof_slate',SLATE)
    for a,b in ((A,B),(B,C),(C,D),(D,A)):
        m.poly([(a[0],a[1],z-.18),(b[0],b[1],z-.18),(b[0],b[1],z),(a[0],a[1],z)],'paint',TRIM)
    E=[(UA-o,VF-o),(UB+o,VF-o),(UB+o,VB+o),(UA-o,VB+o)];I=[(UA+.01,VF+.01),(UB-.01,VF+.01),(UB-.01,VB-.01),(UA+.01,VB-.01)]
    for i in range(4):
        j=(i+1)%4;m.poly([(*E[j],z-.18),(*E[i],z-.18),(*I[i],z-.18),(*I[j],z-.18)],'paint',TRIM)
    if lod:return
    for a,b in ((P,Q),(A,P),(D,P),(B,Q),(C,Q)):
        m.tube((a[0],a[1],a[2]+.03),(b[0],b[1],b[2]+.03),.07,n=5,slot='metal',color=METAL)

def dormer(m,lod,uc,s,vf,w,ez,top,pil=True):
    """Hip dormer on the slope facing s (-1 south-east, +1 north-west); its front wall at v=vf."""
    u0,u1=uc-w/2,uc+w/2;zb=min(slope(uc,vf),ez-.3)-.12
    k=(RZ-EZ)/((VR-VF) if s<0 else (VB-VR))
    vback=lambda z:(VF+(z-EZ)/k) if s<0 else (VB-(z-EZ)/k)
    p0,p1=((u0,vf),(u1,vf)) if s<0 else ((u1,vf),(u0,vf))
    def fn(f,L):
        ops=[W(L/2+d,.7,ez-.95,ez-.15,over=2) for d in (-.42,.42)]
        wall(f,L,zb,ez,ops,lod,TRIM,'paint')
        if pil and not lod:
            for x in (.02,L-.26):bx(f,x,x+.24,0,.07,zb,ez-.14,FRAME,'paint','bd');bx(f,x-.03,x+.27,0,.1,ez-.14,ez,FRAME,'paint','b')
    face(m,p0,p1,fn)
    for u,side in ((u0,-1),(u1,1)):                           # cheeks
        pts=[(u,vf,zb),(u,vback(ez),ez),(u,vf,ez)]
        n=(pts[1][1]-pts[0][1])*(pts[2][2]-pts[0][2])-(pts[1][2]-pts[0][2])*(pts[2][1]-pts[0][1])
        m.poly(pts if n*side>0 else pts[::-1],'roof_slate',SLATE)
    o=.28;a0,a1=u0-o,u1+o;vo=vf+s*o;ze=ez-.02;rise=top-ez;vr=vf-s*.9
    F0,F1=(a0,vo,ze),(a1,vo,ze);K=(uc,vr,top);Kb=(uc,vback(top),top);B0,B1=(a0,vback(ze),ze),(a1,vback(ze),ze)
    col=SHINGLE if s<0 else SLATE;slot='roof_asphalt' if s<0 else 'roof_slate'
    for pts in ([F0,F1,K],[F0,K,Kb,B0],[F1,B1,Kb,K]):
        n=0
        for i in range(len(pts)):
            a,b=pts[i],pts[(i+1)%len(pts)];n+=a[0]*b[1]-b[0]*a[1]
        m.poly(pts if n>0 else pts[::-1],slot,col)
    for a,b in ((F0,F1),(B0,F0),(F1,B1)) if s<0 else ((F1,F0),(F0,B0),(B1,F1)):
        pts=[(a[0],a[1],ze-.14),(b[0],b[1],ze-.14),(b[0],b[1],ze),(a[0],a[1],ze)]
        if s>0:pts=pts[::-1]
        m.poly(pts,'paint',TRIM)
    und=[(a0,vo,ze-.14),(a0,vf-s*.05,ze-.14),(a1,vf-s*.05,ze-.14),(a1,vo,ze-.14)]
    m.poly(und if s<0 else und[::-1],'paint',TRIM)

def addition(m,lod):
    """Lean-to and the low flat block at the north-east end."""
    u0,u1,v0,v1=UB,14.05,-1.74,5.29;hi,lo=7.45,5.6
    def fn(f,L):
        f.poly([(0,0,-.8),(L,0,-.8),(L,0,lo),(0,0,hi)],'brick',BRICK2)
        if not lod:
            x=1.9;g=interp(GE,v0)
            for d in (0,):
                q(f,x-.5,x+.5,4.1,5.2,.015,GL[2],'glass');sash(f,x-.5,x+.5,4.1,5.2,.035,0,2);bx(f,x-.58,x+.58,0,.09,3.97,4.1,SILL,'stone','b')
    face(m,(u0,v0),(u1,v0),fn)
    def fn(f,L):
        f.poly([(0,0,-.8),(L,0,-.8),(L,0,hi),(0,0,lo)],'brick',BRICK2)
    face(m,(u1,v1),(u0,v1),fn)
    def end(f,L):
        wall(f,L,-.8,lo,[W(L/2-1.6,.9,3.8,4.9),W(L/2+1.4,.9,3.8,4.9)],lod,BRICK2)
    face(m,(u1,v0),(u1,v1),end)
    m.poly([(u0,v0-.2,hi+.02),(u1+.25,v0-.2,lo-.1),(u1+.25,v1+.2,lo-.1),(u0,v1+.2,hi+.02)],'roof_slate',SLATE)
    m.poly([(u0,v1+.2,hi-.1),(u1+.25,v1+.2,lo-.22),(u1+.25,v0-.2,lo-.22),(u0,v0-.2,hi-.1)],'paint',TRIM)
    for a,b in (((u0,v0-.2),(u1+.25,v0-.2)),((u1+.25,v1+.2),(u0,v1+.2))):
        za=hi+.02 if a[0]<12 else lo-.1;zc=hi+.02 if b[0]<12 else lo-.1
        m.poly([(*a,za-.12),(*b,zc-.12),(*b,zc),(*a,za)],'metal',METAL)
    m.poly([(u1+.25,v0-.2,lo-.22),(u1+.25,v1+.2,lo-.22),(u1+.25,v1+.2,lo-.1),(u1+.25,v0-.2,lo-.1)],'metal',METAL)
    # flat block
    a0,a1,b0,b1=14.05,20.55,.52,5.94;top=3.3
    for p0,p1,ops in (((a0,b0),(a1,b0),[W(3.2,1.15,.05,2.3,door=True)]),((a1,b0),(a1,b1),[W(2.7,1.1,1.4,2.4,over=2)]),((a1,b1),(a0,b1),[W(3.2,1.1,1.4,2.4,over=2)])):
        face(m,p0,p1,lambda f,L,ops=ops:wall(f,L,-.9,top,ops,lod,BLOCK,'block'))
    face(m,(a0,b1),(a0,v1),lambda f,L:q(f,0,L,-.9,top,0,BLOCK,'block'))
    m.poly([(a0,b0,top-.12),(a1,b0,top-.12),(a1,b1,top-.12),(a0,b1,top-.12)],'roof_membrane','#55565a')
    for x0,x1,y0,y1 in ((a0,a1+.08,b0-.08,b0+.12),(a1-.12,a1+.08,b0+.12,b1-.12),(a0,a1+.08,b1-.12,b1+.08)):
        m.box(x0,x1,y0,y1,top,top+.1,'metal',METAL,'')
    if not lod:m.box(a0+3.2-.8,a0+3.2+.8,b0-.9,b0-.01,-.6,.05,'concrete',CONC,'d')

def draw(m,b,lod,pieces):
    sides(m,lod);roof(m,lod);addition(m,lod)
    for uc in (-10.35,4.75):dormer(m,lod,uc,-1,-6.1,2.6,11.6,12.4)
    dormer(m,lod,6.0,1,5.2,3.0,11.4,12.05,False)

draw.angle=37.2
build=turned(draw)
