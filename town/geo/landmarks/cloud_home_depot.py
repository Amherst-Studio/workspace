"""The Home Depot, Russell Street (Route 9), Hadley (ma-113334_901587), as it really is. Replaces home_store in route9_boxes.py.

MEASURED  state laser scan of spring 2024 (USGS MA_Western_1_B24, tile 18TYM700692), heights above the front walk:
          wall tops 8.72, roof 7.58 at the ridge (v -4) falling to 6.7 north and 7.05 south; entrance gable 37 m wide,
          ridge 12.28 at u -16.6, pitch 22.5 degrees, it ends at the store wall; lean-to over the walk 5.1 to 6.6;
          loading canopy 23 x 17.6 m, ridge 9.85, eaves 4.95; green shade roof of the yard 7.15 to 7.5; garden pavilion
          4.2 with six white points 6.1 m apart, tops 5.85; yard fence about 7; service yard fence 3.1; docks 1.0 deep;
          flag to 16.8. State aerial pictures 2009, 2014, 2019, 2021, 2023, 2025: garden centre WEST, truck docks west of
          the north-west corner, loading canopy and lumber end EAST, green metal roofs, 17 light strips in the shade
          roof, white roof, thirteen large roof units, red-brown walls on all sides, hatched paving, fenced yard north-east.
SEEN      the owner's picture as written down in town/batches/home-depot.md: tan lap siding, oval louvre, white raking
          boards, letters, white beam on round columns, dark shop windows on a red block base, brick pavilion, netting.
INFERRED  the loading canopy wears the entrance gable's siding, boards and columns (only its roof is measured); how far
          the windows run along the walk; the overhead door behind the loading canopy.
GUESSED   column spacing, doors in the back and the east wall, bands in the block walls, goods.
"""
import math,os,sys
import shapely
from shapely.geometry import box as sbox
from shapely.geometry.polygon import orient
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import _strokes,sign
NAME='cloud_home_depot';IDS=['ma-113334_901587'];A=9.0

RED='#a66a55';RED2='#94594a';COPE='#7d5145';TAN='#b59a74';WHT='#e4dfd1';WHT2='#cfcabc';GRN='#3f6d5c';GRN2='#294a3f';MEM='#d9d8d2'
GLS='#33443f';ORG='#e47a4c';NET='#2c312f';STL='#8b8f8e';TANK='#eceae2';FOOT=-1.2;TOP=8.72
U0,U1,V0,V1=-51.3,79.0,-34.3,42.3                    # the store; the north-west part reaches UW, the east part UE
UW,UE=-61.6,91.5
MAIN=[(U0,V0),(U1,V0),(U1,-29.2),(UE,-29.2),(UE,15.0),(U1,15.0),(U1,V1),(UW,V1),(UW,26.3),(U0,26.3)]
GU,GZ,GS=-16.6,12.28,.415                            # entrance gable: ridge, height, rise
LU,LZ,LS=52.0,9.85,.425                              # loading canopy
CF=-39.5                                             # front edge of the canopies
gz=lambda u:GZ-GS*abs(u-GU)
lz=lambda u:LZ-LS*abs(u-LU)
sz=lambda v:5.1+.288*(v-CF)                          # lean-to
deck=lambda u,v:7.58-(.0195*(v+4) if v>-4 else .0177*(-4-v))
BEAM=(3.72,4.42)

def stencil(m,text,cx,v,z,h,depth,face_,side_):
    """Heavy slab capitals with the thin bridges of a stencil, raised off a wall that faces -v."""
    x=0;out=[]
    for ch in text:
        if ch==' ':x+=.5;continue
        w,S=_strokes(ch,.27,.2);g=shapely.union_all(S).intersection(sbox(-.05,0,w+.05,1))
        if ch in 'HMP':g=g.union(sbox(-.05,0,.32,.13)).union(sbox(-.05,.87,.3,1))
        if ch in 'HM':g=g.union(sbox(w-.32,0,w+.05,.13)).union(sbox(w-.3,.87,w+.05,1))
        if ch=='T':g=g.union(sbox(w/2-.23,0,w/2+.23,.13)).union(sbox(0,.68,.12,1)).union(sbox(w-.12,.68,w,1))
        if ch=='O':g=g.difference(sbox(w/2-.03,-.1,w/2+.03,1.1))
        if ch in 'DP':g=g.difference(sbox(.31,-.1,.36,1.1))
        if ch in 'EH':g=g.difference(sbox(.31,.3,.36,.7))
        out.append((x,shapely.set_precision(g,.004).simplify(.012)));x+=w+.13
    W_=(x-.13)*h
    for at,g in out:
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon' or p.area<1e-3:continue
            p=orient(p);X=lambda c:cx-W_/2+(at+c)*h
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                t=orient(t);m.poly([(X(a),v-depth,z+b*h) for a,b in list(t.exterior.coords)[:3]],'metal',face_)
            for r in (p.exterior,*p.interiors):
                C=list(r.coords)
                for a,b in zip(C,C[1:]):m.poly([(X(a[0]),v,z+a[1]*h),(X(b[0]),v,z+b[1]*h),(X(b[0]),v-depth,z+b[1]*h),(X(a[0]),v-depth,z+a[1]*h)],'metal',side_)
    return W_

def rake(m,ridge,zr,sl,half,v,wd=.62,th=.3):
    """The two broad raking boards of a gable that faces -v, with the green roof edge as a thin line on top."""
    for s in (-1,1):
        a=(ridge,zr-.02);b=(ridge+s*half,zr-sl*half-.02)
        P=[(a[0],a[1]-wd),(b[0],b[1]-wd),b,a]
        if s<0:P=[b,(b[0],b[1]-wd),(a[0],a[1]-wd),a]
        m.poly([(u,v,z) for u,z in P],'wood',WHT)
        lo=[(a[0],a[1]-wd),(b[0],b[1]-wd)] if s<0 else [(b[0],b[1]-wd),(a[0],a[1]-wd)]
        (x0,z0),(x1,z1)=lo;m.poly([(x0,v,z0),(x1,v,z1),(x1,v+th,z1),(x0,v+th,z0)][::-1] if x0<x1 else [(x0,v,z0),(x1,v,z1),(x1,v+th,z1),(x0,v+th,z0)],'wood',WHT2)
        P=[(ridge,zr),(ridge+s*half,zr-sl*half)];(x0,z0),(x1,z1)=P if s>0 else P[::-1]
        m.poly([(x0,v-.05,z0-.13),(x1,v-.05,z1-.13),(x1,v-.05,z1),(x0,v-.05,z0)],'metal',GRN2)
        e=ridge+s*half;ze=zr-sl*half                                              # cut end of the board
        m.poly([(e,v,ze-.02-wd),(e,v+th,ze-.02-wd),(e,v+th,ze-.02),(e,v,ze-.02)][::s],'wood',WHT2)

def col(m,u,v,z1,lod,r=.3):
    if lod:m.box(u-r,u+r,v-r,v+r,0,z1,'paint',WHT,'du');return
    m.box(u-r*1.4,u+r*1.4,v-r*1.4,v+r*1.4,-.1,.32,'paint',WHT,'d');m.tube((u,v,.32),(u,v,z1-.3),r,r*.9,12,'paint',WHT,False)
    m.box(u-r*1.35,u+r*1.35,v-r*1.35,v+r*1.35,z1-.3,z1,'paint',WHT,'u')

def beam(m,p0,p1,z0,z1,lod,w=.5):
    """White beam between two points along u or v, with a small moulding near its top."""
    (a,b),(c,d)=p0,p1;h=w/2;x0,x1=(min(a,c),max(a,c)) if b==d else (a-h,a+h);y0,y1=(min(b,d),max(b,d)) if a==c else (b-h,b+h)
    m.box(x0,x1,y0,y1,z0,z1,'paint',WHT,'')
    if not lod:m.box(x0-.07,x1+.07,y0-.07,y1+.07,z1-.16,z1-.04,'paint',WHT2,'')

def oval(m,u,z,v,rx,rz):
    n=16;P=[(u+rx*math.cos(2*math.pi*i/n),z+rz*math.sin(2*math.pi*i/n)) for i in range(n)];Q=[(u+(x-u)*1.22,z+(y-z)*1.14) for x,y in P]
    m.poly([(x,v-.12,y) for x,y in P],'paint','#c9c4b5')
    for i in range(n):
        j=(i+1)%n;m.poly([(*Q[i][:1],v-.16,Q[i][1]),(Q[j][0],v-.16,Q[j][1]),(P[j][0],v-.16,P[j][1]),(P[i][0],v-.16,P[i][1])],'paint',WHT)
        m.poly([(Q[i][0],v,Q[i][1]),(Q[j][0],v,Q[j][1]),(Q[j][0],v-.16,Q[j][1]),(Q[i][0],v-.16,Q[i][1])],'paint',WHT2)
    k=-rz+.16
    while k<rz-.1:
        hw=rx*math.sqrt(max(0,1-(k/rz)**2))-.03
        if hw>.12:m.poly([(u-hw,v-.155,z+k),(u+hw,v-.155,z+k),(u+hw,v-.125,z+k+.09),(u-hw,v-.125,z+k+.09)],'paint',WHT)
        k+=.17

def goods(m,u,v,z,w,d,h,color,tint=None):
    """A pallet of stacked sacks or boxes."""
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,z,z+.13,'wood','#9a7c56','du');m.box(u-w/2+.02,u+w/2-.02,v-d/2+.02,v+d/2-.02,z+.13,z+h,'paint',color,'d')
    if tint:m.box(u-w/2-.005,u+w/2+.005,v-d/2-.005,v+d/2+.005,z+h*.45,z+h*.62,'paint',tint,'du')

def fence(m,p0,p1,h,lod,step=6.0,color=NET,z0=.02,ends=(1,1)):
    """Dark netting on posts, seen from both sides."""
    L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
    for a,b in ((p0,p1),(p1,p0)):m.poly([(*a,z0),(*b,z0),(*b,h-.1),(*a,h-.1)],'metal',color)
    if lod:return
    n=max(1,round(L/step))
    for i in range(1-ends[0],n+ends[1]):
        x,y=p0[0]+ux*L*i/n,p0[1]+uy*L*i/n;m.box(x-.07,x+.07,y-.07,y+.07,-.2,h,'metal','#1f2422','d')
    for z in (h-.1,h*.5):
        e=.045;x0,x1=sorted((p0[0],p1[0]));y0,y1=sorted((p0[1],p1[1]));k=.08;m.box(*((x0+k,x1-k,y0-e,y1+e) if x1-x0>1 else (x0-e,x1+e,y0+k,y1-k)),z,z+.08,'metal','#1f2422','lr' if x1-x0>1 else 'fb')

def mower(m,u,v,c,ride=False):
    if ride:
        m.box(u-.45,u+.45,v-.8,v+.15,.3,.75,'paint',c,'d');m.box(u-.55,u+.55,v+.15,v+.85,.28,.6,'paint',c,'d');m.box(u-.24,u+.24,v+.3,v+.78,.6,1.05,'paint','#2a2a2a','d')
        for s in (-1,1):m.box(u+s*.48-.12,u+s*.48+.12,v+.3,v+.83,0,.56,'metal','#232323','d')
    else:
        m.box(u-.33,u+.33,v-.55,v+.1,.12,.5,'paint',c,'d');m.box(u-.2,u+.2,v-.3,v+.05,.5,.85,'paint','#2b2b2b','d')
        m.poly([(u-.3,v+.1,.5),(u+.3,v+.1,.5),(u+.3,v+.75,1.0),(u-.3,v+.75,1.0)],'metal','#3a3a3a');m.poly([(u+.3,v+.1,.5),(u-.3,v+.1,.5),(u-.3,v+.75,1.0),(u+.3,v+.75,1.0)],'metal','#3a3a3a')

def shell(m,lod):
    n=len(MAIN)
    for i in range(n):
        p0,p1=MAIN[i],MAIN[(i+1)%n];L=math.dist(p0,p1)
        def fn(f,L,i=i,p0=p0):
            ops=[];X=lambda u:u-U0
            if i==0:
                for k in range(-4,5):                                              # shop windows left and right of the doors
                    if abs(k)>1:ops.append(W(X(GU+k*3.7),3.42,.85,3.55,bars=(1,1),head=None,sill=False,frame=WHT,glass=GLS,depth=.16))
                ops+=[W(X(GU-3.25),3.9,.02,3.55,bars=(2,1),head=None,sill=False,frame=WHT,glass=GLS,depth=.16),W(X(GU+3.25),3.9,.02,3.55,bars=(2,1),head=None,sill=False,frame=WHT,glass=GLS,depth=.16)]
                for u in (4.4,8.1,11.8,20.0,23.7,27.4):ops.append(W(X(u),3.42,.85,3.55,bars=(1,1),head=None,sill=False,frame=WHT,glass=GLS,depth=.16))
                ops.append(W(X(48.6),3.9,.02,3.4,bars=(2,1),head=None,sill=False,frame=WHT,glass=GLS,depth=.16))
            wall(f,L,FOOT,TOP,RED,ops,lod,'block')
            E=[(o['x0']-.25,o['x1']+.25) for o in ops if o['z0']<.8]
            E+={0:[(X(55.2)-2.6,X(55.2)+2.6)],6:[(x-.62,x+.62) for x in (11,47,84,121)]+[(L-26.18,L-21.82)],3:[(x-.62,x+.62) for x in (9.0,36.0)],7:[(x-1.75,x+1.75) for x in (2.7,7.3,11.6)]}.get(i,[])
            t=0
            for a,b in [*sorted(E),(L,L)]:                                         # rusticated base course, stops at the doors
                if a-t>.05 and not lod:bx(f,t,a,0,.08,FOOT,.8,RED2,'block','bd')
                t=b
            if lod:return
            lo,hi=(0,L)
            for z in ((5.55,5.85),):                                              # one smooth band
                if i!=0:bx(f,lo,hi,0,.035,*z,shade(RED,1.12),'block','b')
            bx(f,0,L,0,.09,TOP-.22,TOP+.02,COPE,'metal','bu')
            if i==0:
                for u in (GU-3.25,GU+3.25):                                       # white portals of the sliding doors
                    x=X(u)
                    for s in (-1,1):bx(f,x+s*2.06-.11,x+s*2.06+.11,0,.14,0,3.68,WHT,'paint','bd')
                    bx(f,x-1.95,x+1.95,0,.14,3.55,3.68,WHT,'paint','b');bx(f,x-1.9,x+1.9,-.12,-.04,2.35,2.5,WHT,'metal','b')
                for u,c in ((GU-5.6+.0,ORG),(GU+5.6,ORG)):bx(f,X(u)-.22,X(u)+.22,.0,.06,1.5,2.1,c,'paint','b')
                x=X(55.2);q(f,x-2.4,x+2.4,.02,4.3,.02,'#8f938f','metal_panel')            # overhead door to the lumber aisle
                for k in range(1,7):bx(f,x-2.4,x+2.4,.02,.045,k*.61,k*.61+.04,'#767a77','metal','b')
                for s in (-1,1):bx(f,x+s*2.5-.1,x+s*2.5+.1,0,.1,0,4.4,WHT,'paint','bd')
                bx(f,x-2.4,x+2.4,0,.1,4.3,4.4,WHT,'paint','b')
            if i==6:                                                               # back: service doors, wall lamps (guessed)
                for x in (11,47,84,121):
                    bx(f,x-.62,x+.62,0,.05,0,2.25,'#6f7371','metal','bd');q(f,x-.5,x+.5,.03,2.15,.06,'#a3a6a2','metal');bx(f,x-.25,x+.25,0,.22,2.75,2.98,'#3b3d3e','metal','b')
                x=L-24;q(f,x-2,x+2,.02,4.2,.02,'#8f938f','metal_panel')
                for k in range(1,6):bx(f,x-2,x+2,.02,.045,k*.7,k*.7+.04,'#767a77','metal','b')
                for s in (-1,1):bx(f,x+s*2.09-.09,x+s*2.09+.09,0,.08,0,4.3,'#6f7371','metal','bd')
                bx(f,x-2,x+2,0,.08,4.2,4.3,'#6f7371','metal','b')
                for x in (29,66,103,132):bx(f,x-.3,x+.3,0,.25,5.0,5.25,'#3b3d3e','metal','b')
            if i==7:                                                               # truck docks, west wall
                for x in (2.7,7.3,11.6):
                    q(f,x-1.35,x+1.35,.12,2.9,.03,'#b9bab3','metal_panel');bx(f,x-1.75,x-1.35,0,.28,-.3,3.3,'#2a2c2b','metal','bd');bx(f,x+1.35,x+1.75,0,.28,-.3,3.3,'#2a2c2b','metal','bd')
                    bx(f,x-1.75,x+1.75,0,.28,3.3,3.75,'#2a2c2b','metal','b')
                    for s in (-1,1):bx(f,x+s*.9-.15,x+s*.9+.15,0,.16,-.3,.1,'#d0a92c','metal','b')
            if i==3:
                for x in (9.0,36.0):bx(f,x-.62,x+.62,0,.05,0,2.25,'#6f7371','metal','bd');q(f,x-.5,x+.5,.03,2.15,.06,'#a3a6a2','metal');bx(f,x-.25,x+.25,0,.22,2.75,2.98,'#3b3d3e','metal','b')
                for x in (4,22,40):bx(f,x-.3,x+.3,0,.25,5.0,5.25,'#3b3d3e','metal','b')
        face(m,p0,p1,fn)
    # ---- roof inside its parapets
    I=offset(MAIN,-.35)
    P=shapely.Polygon(I);
    for lo,hi in ((-60,-4),(-4,60)):
        g=P.intersection(sbox(-100,lo,120,hi))
        for p in getattr(g,'geoms',[g]):
            if p.geom_type=='Polygon':m.poly([(u,v,deck(u,v)) for u,v in list(orient(p).exterior.coords)[:-1]],'roof_membrane',MEM)
    for i in range(n):
        j=(i+1)%n;a,b=I[i],I[j]
        m.poly([(*MAIN[i],TOP+.02),(*MAIN[j],TOP+.02),(*b,TOP+.02),(*a,TOP+.02)],'metal',COPE)
        zs=[deck(*a),deck(*b)]
        if (a[1]+4)*(b[1]+4)<0:
            k=(-4-a[1])/(b[1]-a[1]);c=(a[0]+(b[0]-a[0])*k,-4);m.poly([(*b,zs[1]),(*c,7.58),(*c,TOP+.02),(*b,TOP+.02)],'roof_membrane',shade(MEM,.93));m.poly([(*c,7.58),(*a,zs[0]),(*a,TOP+.02),(*c,TOP+.02)],'roof_membrane',shade(MEM,.93))
        else:m.poly([(*b,zs[1]),(*a,zs[0]),(*a,TOP+.02),(*b,TOP+.02)],'roof_membrane',shade(MEM,.93))

RTU=[(-34.5,28),(-11,28),(23,28),(55,28),(-34.5,9),(-4.5,9),(31,9),(59.5,9),(-32.5,-23),(-.5,-23),(31.5,-23),(59,-23)]
SMALL=[(-54.5,36),(87,9),(87,4.5),(82,-6),(87,-7),(84.5,-23)]
def roofplant(m,lod):
    for u,v in RTU:
        z=deck(u,v)
        if lod:m.box(u-1.0,u+1.0,v-1.7,v+1.7,z,z+1.45,'metal_panel','#a6aaa6','d');continue
        m.box(u-2.1,u+2.1,v-2.0,v+2.0,z-.1,z+.05,'roof_membrane','#cdb98f','d');m.box(u-1.0,u+1.0,v-1.7,v+1.7,z+.05,z+1.45,'metal_panel','#a6aaa6','d')
        m.box(u-1.0,u+1.0,v-2.35,v-1.7,z+.45,z+1.3,'metal','#8b908d','b')
        for k in (-.55,.55):m.tube((u,v+.55+k,z+1.45),(u,v+.55+k,z+1.6),.42,n=8,slot='metal',color='#5d6260')
        m.box(u+1.0,u+1.03,v-1.3,v+1.3,z+.35,z+1.1,'metal','#777c79','l')
    for u,v in SMALL:
        z=deck(u,v);m.box(u-.65,u+.65,v-.65,v+.65,z,z+.9,'metal_panel','#a6aaa6','d')
        if not lod:m.box(u-1.3,u+1.3,v-1.3,v+1.3,z-.1,z+.04,'roof_membrane','#cdb98f','d');m.tube((u,v,z+.9),(u,v,z+1.05),.4,n=8,slot='metal',color='#5d6260')
    if lod:return
    for u,v in ((-38.5,-2.5),(6,-2.5),(44.5,-2.5)):
        m.tube((u,v,7.4),(u,v,8.1),.42,n=10,slot='metal',color='#9a9e9b',caps=False);m.tube((u,v,8.1),(u,v,8.45),.7,.25,n=10,slot='metal',color='#8b908d')
    for u in (-20,14,50):                                                          # gas line on blocks
        m.box(u,u+.08,-30,38,7.62,7.7,'metal','#c9b53c','d')

def front(m,lod):
    gl,gr=GU-18.75,GU+18.75
    zl=gz(gl)
    # roofs: gable, lean-to, loading canopy, cut where they meet
    cu=lambda v:GU+(GZ-sz(v))/GS                                                   # gable meets lean-to
    cl=lambda v:LU-(LZ-sz(v))/LS                                                   # lean-to meets loading canopy
    v1=V0-.0;vf=CF-.12
    m.poly([(gl,vf,zl),(GU,vf,GZ),(GU,v1,GZ),(gl,v1,zl)],'roof_seam',GRN)
    m.poly([(GU,vf,GZ),(cu(CF),vf,gz(cu(CF))),(cu(CF),CF,sz(CF)),(cu(v1),v1,sz(v1)),(GU,v1,GZ)],'roof_seam',GRN)
    m.poly([(cu(CF),CF,sz(CF)),(cl(CF),CF,sz(CF)),(cl(v1),v1,sz(v1)),(cu(v1),v1,sz(v1))],'roof_seam',shade(GRN,1.1))
    vl=-51.95;ll,lr=LU-11.6,LU+11.6
    m.poly([(ll,vl,lz(ll)),(LU,vl,LZ),(LU,v1,LZ),(cl(v1),v1,sz(v1)),(cl(CF),CF,sz(CF)),(ll,CF,lz(ll))],'roof_seam',GRN)
    m.poly([(LU,vl,LZ),(lr,vl,lz(lr)),(lr,v1,lz(lr)),(LU,v1,LZ)],'roof_seam',GRN)
    if not lod:                                                                    # standing seams, as low ribs
        def ribs(ridge,zr,sl,s,half,va,vb,step):                                 # seams run from ridge to eave = along u
            v=va
            while v<vb-.1:
                a,b=(ridge+s*.1,zr-sl*.1+.045),(ridge+s*half,zr-sl*half+.045)
                P=[(a[0],v-.03,a[1]),(b[0],v-.03,b[1]),(b[0],v+.03,b[1]),(a[0],v+.03,a[1])]
                m.poly(P if s>0 else P[::-1],'metal',shade(GRN,1.18));v+=step
        ribs(GU,GZ,GS,-1,18.75,CF+.5,V0,.72);ribs(LU,LZ,LS,1,11.6,vl+.5,V0,.72);ribs(LU,LZ,LS,-1,11.6,vl+.5,CF-.2,.72)
        v=CF+.5
        while v<V0:
            h=(GZ-sz(v))/GS;P=[(GU+.1,v-.03,GZ),(GU+h-.05,v-.03,gz(GU+h)+.045),(GU+h-.05,v+.03,gz(GU+h)+.045),(GU+.1,v+.03,GZ)];m.poly(P,'metal',shade(GRN,1.18));v+=.72
        u=3.0
        while u<cl(CF)-.2:
            m.poly([(u-.03,CF+.05,sz(CF+.05)+.045),(u+.03,CF+.05,sz(CF+.05)+.045),(u+.03,V0,sz(V0)+.045),(u-.03,V0,sz(V0)+.045)],'metal',shade(GRN,1.26));u+=.9
        for r,z,a,b in ((GU,GZ,vf,V0),(LU,LZ,vl,V0)):m.box(r-.16,r+.16,a,b,z-.05,z+.08,'metal',GRN2,'d')
    # gable fields
    F=CF+.2
    zb=BEAM[1]
    def field(ridge,zr,sl,half,v,z0):
        h=min(half,(zr-.1-z0)/sl);P=[(ridge-h,z0),(ridge+h,z0)]
        if zr-.1-sl*h>z0+.01:P+=[(ridge+h,zr-.1-sl*h)]
        P+=[(ridge,zr-.1)]
        if zr-.1-sl*h>z0+.01:P+=[(ridge-h,zr-.1-sl*h)]
        m.poly([(u,v,z) for u,z in P],'clapboard',TAN)
        m.poly([(u,v+.12,z) for u,z in P][::-1],'clapboard',shade(TAN,.8))
    field(GU,GZ,GS,18.75,F,zb);rake(m,GU,GZ,GS,18.75,CF-.1)
    m.poly([(GU+(GZ-TOP)/GS,V0+.35,TOP),(GU-(GZ-TOP)/GS,V0+.35,TOP),(GU,V0+.35,GZ)],'metal_panel','#8f9593')
    m.poly([(GU-(GZ-TOP)/GS,V0,TOP),(GU,V0,GZ),(GU,V0+.35,GZ),(GU-(GZ-TOP)/GS,V0+.35,TOP)][::-1],'metal',GRN2);m.poly([(GU,V0,GZ),(GU+(GZ-TOP)/GS,V0,TOP),(GU+(GZ-TOP)/GS,V0+.35,TOP),(GU,V0+.35,GZ)],'metal',GRN2)
    LF=vl+.35;field(LU,LZ,LS,11.6,LF,zb+.3);rake(m,LU,LZ,LS,11.6,vl+.05)
    # beams and columns
    beam(m,(gl+.2,CF+.35),(ll+.35,CF+.35),*BEAM,lod);zz=(BEAM[0]+.3,BEAM[1]+.3)
    m.box(1.0,ll+.2,CF+.12,CF+.5,BEAM[1],sz(CF)-.1,'paint',WHT,'du')                  # frieze and gutter under the lean-to
    if not lod:m.box(.6,ll+.4,CF-.16,CF+.02,sz(CF)-.2,sz(CF)-.02,'metal',WHT2,'')
    for u in (ll+.35,lr-.35):beam(m,(u,vl+.6),(u,V0-.0),*zz,lod)
    beam(m,(ll+.6,LF+.2),(lr-.6,LF+.2),*zz,lod)
    pr=lambda c:(c-.55,c+.55)
    cs=[gl+.55,*pr(GU-12.2),*pr(GU-5.9),*pr(GU+5.9),*pr(GU+12.2),*pr(gr+.3),8.6,15.0,21.4,27.8,34.2]
    for u in cs:col(m,u,CF+.35,BEAM[0],lod)
    for u in (ll+.35,lr-.35):
        for v in (LF+.2,LF+1.35,-45.4,-40.0):col(m,u,v,zz[0],lod)
    # ceilings
    m.box(gl+.3,ll+.1,CF+.6,V0,zb-.02,zb+.05,'paint','#d6d2c6','flrbu') if lod else m.poly([(gl+.3,V0,zb),(ll+.1,V0,zb),(ll+.1,CF+.6,zb),(gl+.3,CF+.6,zb)],'paint','#d6d2c6')
    m.poly([(ll+.6,V0,zz[1]),(lr-.6,V0,zz[1]),(lr-.6,LF+.45,zz[1]),(ll+.6,LF+.45,zz[1])],'paint','#d6d2c6')
    m.poly([(gl,V0,zl),(gl,CF,zl),(gl,CF,zb),(gl,V0,zb)],'wood',WHT2)                    # west end of the entrance roof
    for u,s in ((ll,-1),(lr,1)):                                                    # eave boards of the loading canopy
        z=lz(u);u+=s*.02;y0,y1=(vl+.05,V0) if s>0 else (vl+.05,CF)
        P=[(u,y0,z-.3),(u,y1,z-.3),(u,y1,z),(u,y0,z)];m.poly(P if s>0 else P[::-1],'metal',WHT2)
    m.poly([(LU+(LZ-TOP)/LS,V0+.35,TOP),(LU-(LZ-TOP)/LS,V0+.35,TOP),(LU,V0+.35,LZ)],'metal_panel','#8f9593')
    m.poly([(LU,V0,LZ),(LU+(LZ-TOP)/LS,V0,TOP),(LU+(LZ-TOP)/LS,V0+.35,TOP),(LU,V0+.35,LZ)],'metal',GRN2);m.poly([(LU-(LZ-TOP)/LS,V0,TOP),(LU,V0,LZ),(LU,V0+.35,LZ),(LU-(LZ-TOP)/LS,V0+.35,TOP)],'metal',GRN2)
    # letters, louvre, flag
    if lod:
        w=17.4;m.poly([(GU-w/2,F-.1,5.55),(GU+w/2,F-.1,5.55),(GU+w/2,F-.1,6.9),(GU-w/2,F-.1,6.9)],'metal',shade(ORG,.93));m.box(GU-.5,GU+.5,F-.1,F,8.9,10.4,'paint',WHT,'b')
    else:
        stencil(m,'THE HOME DEPOT',GU,F,5.3,1.82,.18,ORG,'#5a2f22');oval(m,GU,9.75,F,.55,.88);oval(m,LU,7.7,LF,.45,.72)
    m.tube((GU,V0+.8,TOP-1.6),(GU,V0+.8,16.9),.075,.05,n=8,slot='metal',color='#d5d6d2',caps=True);flag(m,GU,V0+.85,14.75,lod)

def flag(m,u,v,z,lod):
    """The flag beside its pole, stiff and a little askew."""
    W_,H=3.6,1.95;n=13;e=lambda t:(u+.08+t*W_*.9,v+t*W_*.42)
    def pane(t0,t1,z0,z1,c,d=0):
        a,b=e(t0),e(t1);nx,ny=.42*d,-.9*d;nx2,ny2=-nx,-ny
        m.poly([(a[0]+nx,a[1]+ny,z0),(b[0]+nx,b[1]+ny,z0),(b[0]+nx,b[1]+ny,z1),(a[0]+nx,a[1]+ny,z1)],'paint',c)
        m.poly([(b[0]+nx2,b[1]+ny2,z0),(a[0]+nx2,a[1]+ny2,z0),(a[0]+nx2,a[1]+ny2,z1),(b[0]+nx2,b[1]+ny2,z1)],'paint',c)
    if lod:pane(0,1,z,z+H,'#c98c88');pane(0,.4,z+H*.46,z+H,'#2f3a63',.02);return
    for i in range(n):pane(.4 if i>5 else 0,1,z+H*i/n,z+H*(i+1)/n,'#a8323a' if i%2==0 else '#ece9e2')
    pane(0,.4,z+H*6/n,z+H,'#2f3a63')

def garden(m,lod):
    a,b=-87.9,U0;f,k=-33.95,-21.6;mid=-69.7
    zr=lambda v:4.26+(v-f)*(-.0208)
    m.poly([(a,f,zr(f)),(b,f,zr(f)),(b,k,zr(k)),(a,k,zr(k))],'metal_panel','#e9e8e3')
    m.box(a,b,f,k,3.72,3.98,'metal',WHT,'ur' if not lod else 'udr')
    for p,q_ in (((a,f),(b,f)),((b,k),(a,k)),((a,k),(a,f))):
        z0,z1=zr(p[1]),zr(q_[1]);m.poly([(*p,3.98),(*q_,3.98),(*q_,z1),(*p,z0)],'metal',WHT2)
    if not lod:
        for i in range(4):u=a+2.3+i*4.55;m.poly([(u,f+1.8,zr(f+1.8)+.02),(u+.9,f+1.8,zr(f+1.8)+.02),(u+.9,k-.6,zr(k-.6)+.02),(u,k-.6,zr(k-.6)+.02)],'glass','#cfd3bf')
    pitch=(b-a)/6
    for i in range(6):                                                              # the six white points
        u0,u1=a+i*pitch,a+(i+1)*pitch;c=(u0+u1)/2;x0,x1=u0+.12,u1-.12;z=4.3;t=5.88;va,vb,vc=f-.12,f+.75,f+2.0
        m.poly([(x0,va,z),(x1,va,z),(c,va,t)],'paint',TANK)
        m.poly([(x1,va,z),(x1,vb,z),(c,vb,t),(c,va,t)],'paint',TANK);m.poly([(x0,vb,z),(x0,va,z),(c,va,t),(c,vb,t)],'paint',TANK)
        m.poly([(x1,vb,z),(c,vc,z-.02),(c,vb,t)],'paint',TANK);m.poly([(c,vc,z-.02),(x0,vb,z),(c,vb,t)],'paint',TANK)
    # brick pavilion under the eastern half
    def fn(f_,L):
        ops=[]
        if L>12:
            n=6;w=L/n
            for i in range(n):
                if i in(2,3):ops.append(W(w*(i+.5),w-.45,.02,3.5,bars=(2,1),head=None,sill=False,frame=STL,glass=GLS,depth=.12))
                else:ops.append(W(w*(i+.5),w-.6,1.25,3.5,bars=(1,1),head=None,sill=False,frame=STL,glass=GLS,depth=.12))
        else:ops=[W(L*t,3.0,1.25,3.5,bars=(1,1),head=None,sill=False,frame=STL,glass=GLS,depth=.12) for t in (.2,.5,.8)]
        wall(f_,L,FOOT,3.72,'#8a4f3f',ops,lod)
        if L>12 and not lod:
            for o in ops[2:4]:bx(f_,o['x0'],o['x1'],0,.05,2.3,2.42,WHT,'metal','b')
    for p,q_ in (((mid,f+.35),(b,f+.35)),((b,k-.35),(mid,k-.35)),((mid,k-.35),(mid,f+.35))):face(m,p,q_,fn)
    for u in ([a+.45] if lod else [a+.45,a+pitch,a+2*pitch]):
        for v in (f+.62,k-.25):m.box(u-.12,u+.12,v-.12,v+.12,-.2,3.72,'metal',STL,'du')
    fence(m,(a+.2,f+.3),(mid,f+.3),3.3,lod,pitch,ends=(1,0))
    # netting round the yard, with its gate on the west and racks of pallets inside
    fw,fn_=-94.6,25.6
    fence(m,(fw,f+.3),(fw,1.2),6.9,lod,ends=(1,0));fence(m,(fw,7.2),(fw,fn_),6.9,lod,ends=(0,1));fence(m,(fw,1.2),(fw,7.2),2.6,lod,3.0,'#3c4340',ends=(0,0))
    fence(m,(fw,fn_),(-67.0,fn_),6.9,lod,ends=(0,0));fence(m,(fw,f+.3),(a+.2,f+.3),3.3,lod,3.4,ends=(0,0))
    if not lod:
        for v in (1.2,7.2):m.box(fw-.1,fw+.1,v-.1,v+.1,0,7.0,'metal','#1f2422','d')
        m.box(fw-.06,fw+.06,1.3,7.1,6.5,6.62,'metal','#1f2422','')
    # green shade roof with its light strips
    su=lambda u:7.13+(u+67.0)*.0236
    s0,s1,t0,t1=-67.2,U0,-21.45,26.25
    m.poly([(s0,t0,su(s0)),(s1,t0,su(s1)),(s1,t1,su(s1)),(s0,t1,su(s0))],'roof_seam',GRN)
    m.poly([(s0,t1,su(s0)-.35),(s1,t1,su(s1)-.35),(s1,t0,su(s1)-.35),(s0,t0,su(s0)-.35)],'metal_panel','#b9bdb6')
    m.poly([(s0,t1,su(s0)-.35),(s0,t0,su(s0)-.35),(s0,t0,su(s0)),(s0,t1,su(s0))],'metal',GRN2)
    m.poly([(s0,t0,su(s0)-.35),(s1,t0,su(s1)-.35),(s1,t0,su(s1)),(s0,t0,su(s0))],'metal',GRN2);m.poly([(s1,t1,su(s1)-.35),(s0,t1,su(s0)-.35),(s0,t1,su(s0)),(s1,t1,su(s1))],'metal',GRN2)
    for i in range(17):
        v=t0+1.35+i*2.8;x0,x1=s0+2.3,s1-1.7
        if lod and i%2:continue
        m.poly([(x0,v-.45,su(x0)+.03),(x1,v-.45,su(x1)+.03),(x1,v+.45,su(x1)+.03),(x0,v+.45,su(x0)+.03)],'glass','#c9cdbb')
    for v in ([t0+.3,2.4,t1-.3] if lod else [t0+.3+i*(t1-t0-.6)/6 for i in range(7)]):
        m.box(s0+.15,s0+.45,v-.15,v+.15,-.2,su(s0)-.35,'metal',STL,'du')
        if not lod:m.box(s0+.45,s1,v-.09,v+.09,6.45,6.75,'metal',STL,'lr')
    if lod:
        for v,h in ((16.5,1.4),(2,1.3),(-11,1.6)):m.box(-90.5,-70,v-4.5,v+4.5,0,h*.6,'wood','#5d6b48','d')
        return
    # stock in the yard
    G_=('#4d6a3e','#5f7a46','#6d7c4a','#48613f','#7a5a4c')
    for r,(v0,v1,n,h) in enumerate(((11.5,22.3,9,1.5),(-2.0,5.6,7,1.2),(-17.5,-5.5,7,1.1))):
        for i in range(n):
            u=-90.0+i*(20.0/(n-1));m.box(u-.55,u+.55,v0,v1,.0,.42,'wood','#8a7a62','d')
            k=v0
            while k<v1-.6:
                hh=h*(.75+.25*((i*7+int(k*3))%5)/4);m.box(u-.48,u+.48,k+.08,min(v1,k+2.1),.42,.42+hh,'wood',G_[(i*3+int(k)+r)%5],'d');k+=2.25
    P_=('#7c5a43','#a4473a','#e6e2d8','#c9a24a','#6d7f6a','#e6e2d8')
    for i in range(11):
        v=-31.5+i*2.75
        if not(0<v<8.6):goods(m,fw+.85,v,.0,1.15,2.4,1.6+.35*(i%3),P_[i%6],'#d8d4c8' if i%3==0 else None);goods(m,fw+.85,v,2.9,1.15,2.4,1.3+.3*((i+1)%3),P_[(i+3)%6])
    for i in range(8):goods(m,-91.5+i*3.0,fn_-.85,.0,2.4,1.15,1.7+.3*(i%3),P_[(i+2)%6]);goods(m,-91.5+i*3.0,fn_-.85,2.9,2.4,1.15,1.3+.3*(i%2),P_[(i+4)%6])
    m.box(-89.3,-89.0,-30.5,-23.5,0,2.2,'metal','#51605a','d')

def walk(m):
    """What stands along the front: mowers with price cards, sacks, tanks, baskets, bollards, the banner, the cart shelter."""
    C=('#e0742f','#d9b62c','#b23a2e','#2f6b46')
    for i in range(9):mower(m,-34.2+i*1.25,-41.2,C[i%2],False)
    for i in range(6):mower(m,-6.4+i*1.65,-41.2,C[(i//2)%3],True)
    for u in (-33.6,-29.9,-26.2,-5.6,-2.3,1.0):m.box(u-.3,u+.3,-42.35,-42.31,.55,1.35,'paint','#f2f0ea','d');m.box(u-.03,u+.03,-42.31,-42.27,.0,1.3,'metal','#4a4d4c','d')
    P_=('#7c5a43','#a4473a','#e6e2d8','#7c5a43','#c9a24a','#a4473a')
    for i in range(10):goods(m,-86.0+i*1.75,-36.2,0,1.25,1.05,1.15+.18*(i%3),P_[i%6],'#e2ded2' if i%2 else None)
    for i in range(3):                                                             # white water tanks
        u=-49.4+i*1.5;m.box(u-.55,u+.55,-36.6,-35.5,.0,.14,'wood','#9a7c56','d');m.box(u-.52,u+.52,-36.57,-35.53,.14,1.15,'paint',TANK,'d');m.tube((u,-36.05,1.15),(u,-36.05,1.22),.16,n=8,slot='metal',color='#c33d2c')
    for u in (-44.0,-40.4):                                                        # baskets on a white frame
        for x in (u-1.3,u+1.3):m.box(x-.04,x+.04,-36.4,-36.32,0,2.1,'metal','#efeee8','d')
        m.box(u-1.34,u+1.34,-36.4,-36.32,2.1,2.18,'metal','#efeee8','')
        for k in range(4):x=u-.98+k*.65;m.tube((x,-36.36,1.3),(x,-36.36,1.62),.13,.26,n=6,slot='wood',color='#6d4d38',caps=False);m.tube((x,-36.36,1.6),(x,-36.36,1.95),.3,.12,n=6,slot='wood',color=('#c85a7a','#5f8a4a','#d9a63c','#8a5aa6')[k])
    for u in (GU-4.6,GU-2.3,GU+2.3,GU+4.6,LU-11.9,LU-9.0,LU+9.0,LU+11.9):          # yellow bollards
        v=-41.9 if u<20 else -53.0;m.tube((u,v,-.1),(u,v,1.05),.09,n=8,slot='metal',color='#d8b02a')
    for u in (71.0,73.5,76.0):m.tube((u,-46.0,-.1),(u,-46.0,1.05),.09,n=8,slot='metal',color='#d8b02a')
    u=GU-9.05;m.box(u-1.9,u+1.9,CF+.33,CF+.37,2.55,3.35,'paint','#e07035','');sign(m,'NOW HIRING',u,CF+.33,2.8,.34,0,.01,'paint','#f4f1ea')
    for i in range(5):goods(m,66.5+i*2.4,-36.0,0,2.2,1.15,.8+.5*(i%3),('#c9ad79','#d8c394','#b9975f')[i%3])
    for i in range(3):goods(m,82.0+i*2.7,-31.2,0,2.4,1.2,.9+.4*(i%2),('#d8c394','#c9ad79')[i%2])
    u=-90.7;                                                                       # cart shelter, small and green
    m.box(u-1.1,u+1.1,-38.6,-35.0,2.0,2.12,'metal',GRN,'')
    for x in (u-1.0,u+1.0):
        for v in (-38.5,-35.1):m.box(x-.05,x+.05,v-.05,v+.05,0,2.0,'metal',GRN2,'du')

def service(m,lod):
    a,b,c=92.4,15.3,42.2                                                           # fenced yard at the north-east corner
    fence(m,(a,b),(a,c),3.1,lod,4.5,'#5c625f');fence(m,(a,c),(U1,c),3.1,lod,4.5,'#5c625f',ends=(0,0))
    m.box(-85.0,UW,42.05,42.3,FOOT,1.0,'block',RED,'dr');m.box(-85.05,UW,42.0,42.35,1.0,1.1,'metal',COPE,'dr')
    m.box(-75.5,-62.6,28.35,30.2,FOOT,1.65,'metal','#3f6350','d')                      # compactor
    if lod:return
    m.box(-71.0,-70.8,28.2,30.35,-.6,1.72,'metal','#2c473a','d');m.box(-62.6,UW,28.7,29.9,.1,1.5,'metal','#3b3d3e','')
    for i in range(6):m.box(90.6,91.8,17.0+i*4.0,20.4+i*4.0,0,1.2+.5*(i%3),'wood',('#c9ad79','#a9aba5','#d8d4c8')[i%3],'d')
    for i in range(3):goods(m,81.0,19.0+i*3.2,0,1.2,2.6,1.6,('#a9aba5','#d8c394','#8c908c')[i])

def draw(m,b,lod,pieces):
    shell(m,lod);roofplant(m,lod);front(m,lod);garden(m,lod);service(m,lod)
    if not lod:walk(m)
draw.angle=A
build=turned(draw)
