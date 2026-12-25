"""Sustainable Engineering Laboratories, University of Massachusetts Amherst, opened in 2026 (UMass). There is no scan from after it was built.
Read: 74,415 square feet; a raised mass over an open ground floor, darker panels, folded gill-like walls with fins that stand out beside the office
 windows, large glass openings of the Commons that line up with the front edge of the fins, light from above in the Commons (architect Payette);
 three storeys, upright metal siding, large windows, clear glass on the ground floor, curtain walls and window frames of timber (Suffolk
 Construction, partly in the caption of a picture); three storeys (OpenStreetMap); brown and glass outside (UMass Building Authority, caption).
Measured: only the outline of the map and the ground at its corners.
Inferred: heights of the storeys (4.7 m, 4.4 m, 4.4 m) from the floor area and the use, parapet at 14.7 m.
Invented: shade of brown, number and depth of the folds, place and size of the great windows, setback of the ground floor, columns, doors, the
 housing for machines on the roof, roof lights. Whether there are solar panels on the roof stands on no page, so there are none."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_common import *
NAME,IDS='cloud_newer_2_sel',['ma-115302_905221']
ORIGIN=(-1128.17,-322.27);ZERO=-24.85;A=24.6
_r,_z=outline(IDS[0],ORIGIN);SEAT={IDS[0]:seat_of(_z,ZERO)};g=turned_ground(_r,[z-ZERO for z in _z],A)
CO=('#6b5747','#715c4b','#64513f','#6e5a4d');CD='#4a3d34';DK='#2c2a29';WO='#a97c4d';GLS='#3f5259';GLZ=('#40545b','#4a5f66','#384b52','#536970');MB=('roof_membrane','#bcbeba')
Z0,Z1,Z2,ZT=4.75,9.3,13.7,14.7;R=[(-23.69,-25.3),(25.46,-16.13),(25.46,20.9),(-23.69,20.9)];D=.55
# great windows of the Commons: side, from, to (metres along the side, anti-clockwise), sill, head
BIG=[(0,31.5,42.5,Z0+.35,13.3),(1,9.0,16.5,Z0+.35,13.3),(2,20.0,28.0,Z0+.35,13.3),(3,27.0,36.5,Z0+.35,13.3)]

def folds():
    """The folded outline: list of (p0, p1, kind, side, index); kinds: panel, fin, big."""
    o=[]
    for s in range(4):
        a,b=R[s],R[(s+1)%4];L=math.dist(a,b);t=((b[0]-a[0])/L,(b[1]-a[1])/L);at=lambda x,d:(a[0]+t[0]*x+t[1]*d,a[1]+t[1]*x-t[0]*d)
        big=[k for k in BIG if k[0]==s][0];x=0.;i=0
        for x1,kind in ((big[1],'p'),(big[2],'big'),(L,'p')):
            if kind=='big':
                o+=[(at(x,0),at(x,D),'fin',s,i),(at(x,D),at(x1,D),'big',s,i),(at(x1,D),at(x1,0),'fin',s,i)]
            else:
                n=max(1,round((x1-x)/3.15));w=(x1-x)/n
                for k in range(n):p,r=x+k*w,x+(k+1)*w;i+=1;last=k==n-1 and x1<L;o.append((at(p,0),at(r,0 if last else D),'panel',s,i));o+=[] if last else [(at(r,D),at(r,0),'fin',s,i)]
            x=x1
    return o

def draw(m,b,lod,pieces):
    F=folds();P=Polygon([f[0] for f in F]).buffer(0)
    for p0,p1,kind,s,i in F:
        big=[k for k in BIG if k[0]==s][0]
        def fn(f,L):
            f.ends=(0,L)
            if kind=='fin':q(f,0,L,Z0,ZT,0,CD,'metal_panel');return
            if kind=='big':
                z0,z1=big[3:];q(f,0,L,Z0,z0,0,CD,'metal_panel');q(f,0,L,z1,ZT,0,CD,'metal_panel');q(f,0,.35,z0,z1,0,CD,'metal_panel');q(f,L-.35,L,z0,z1,0,CD,'metal_panel')
                curtain(f,.35,L-.35,z0,z1,max(3,round(L/1.5)),[z for z in (Z0+3.2,Z1,Z1+3.1) if z>z0+.5],WO,GLZ,y=.18,lod=lod,seed=i,depth=.16,w=.09,slot='wood')
                if not lod:
                    for x0,x1 in ((.3,.35),(L-.35,L-.3)):bx(f,x0,x1,-.18,.12,z0,z1,CD,'metal_panel')
                    bx(f,.3,L-.3,-.18,.12,z1,z1+.06,CD,'metal_panel','');bx(f,.3,L-.3,-.18,.12,z0-.06,z0,CD,'metal_panel','')
                return
            c=CO[(i*3+s)%4];o=[]
            for j,z in enumerate((Z0,Z1)):
                if (i*5+j*3+s)%7!=3:w=1.55 if (i+j)%3 else 1.05;o.append(W(L-w/2-.22,w,z+.95,z+3.45,bars=(1 if w>1.3 else 0,0),frame=WO,glass=GLS,sill=False,head=None,depth=.2))
            wall(f,L,Z0,ZT,c,o,lod,'metal_panel')
            if lod:return
            for x in [k*.42+.2 for k in range(int((L-.2)/.42))]:             # standing seams of the siding
                e=sorted((d['z0'],d['z1']) for d in o if d['x0']-.03<x<d['x1']+.03);z=Z0
                for h0,h1 in e+[(ZT,ZT)]:q(f,x-.02,x+.02,z,h0,.025,CD,'metal_panel') if h0-z>.1 else None;z=h1
            q(f,0,L,Z1-.06,Z1+.06,.03,CD,'metal_panel')
        face(m,p0,p1,fn)
        if kind=='panel' and not lod and math.dist(p0,p1)>1:                # the fin: a thin blade on the front edge of the fold
            L=math.dist(p0,p1);t=((p1[0]-p0[0])/L,(p1[1]-p0[1])/L)
            def fin(f,L_):bx(f,L_-.07,L_,0,.3,Z0+.05,ZT-.05,WO if (i+s)%5==0 else CD,'metal_panel','')
            face(m,p0,p1,fin)
    flat(m,P,Z0,'wood',WO,up=False)
    I=P.buffer(-.75,join_style=2).simplify(.4);I=P.buffer(-.9).simplify(.8).intersection(P.buffer(-.4,join_style=2)) if not I.is_valid else I
    flat(m,I,Z2+.1,*MB);flat(m,P.difference(I),ZT,'metal',CD)
    C=list(shp.geometry.polygon.orient(I).exterior.coords)
    for a,b_ in zip(C,C[1:]):m.poly([(*b_,Z2+.1),(*a,Z2+.1),(*a,ZT),(*b_,ZT)],'metal_panel','#8b8f8f')
    # ---- ground floor: timber and glass, set back under the raised mass; solid along the laboratories on the north side
    G=[(-21.6,-22.9),(23.4,-14.5),(23.4,20.3),(-21.6,20.3)]
    for s in range(4):
        a,b_=G[s],G[(s+1)%4];L=math.dist(a,b_);t=((b_[0]-a[0])/L,(b_[1]-a[1])/L);gz=lambda x:g(a[0]+t[0]*x+t[1]*.4,a[1]+t[1]*x-t[0]*.4)
        def fn(f,L):
            f.ends=(0,L);runs_=dict([(0,[(0,L)]),(1,[(0,L*.72)]),(2,[(L*.36,L*.64)]),(3,[(L*.42,L)])])[s];o=[]
            if s:
                x=runs_[0][1] if s==1 else .0;r0,r1=runs_[0]
                for c in [k*4.2+2.4 for k in range(int(L/4.2))]:
                    if c-1.4>r1 or c+1.4<r0:o.append(W(c,2.2,1.3,3.7,bars=(1,0),frame=WO,glass=GLS,sill=False,head=None,depth=.18))
                if s==2:o=[d for d in o if d['x0']>4.6];o.append(W(2.6,3.4,round(gz(2.6)+.05,2),3.4,bars=(0,4),glass='#777a78',frame='#6b6e6c',sill=False,head=None,depth=.15))
                wall(f,L,-1.6,Z0,CD,o,lod,'metal_panel')
            else:q(f,0,L,-1.6,Z0,0,CD,'metal_panel')
            for a0,a1 in runs_:
                z0=round(max(gz(a0+.1),gz(a1-.1),gz((a0+a1)/2))+.12,2);n=round((a1-a0)/1.6);curtain(f,a0+.05,a1-.05,z0,Z0-.15,n,(2.75,),WO,GLZ,y=-.06,lod=lod,seed=s*3,depth=.14,w=.09,slot='wood')
                bx(f,a0,a1,0,.12,-1.6,z0,'#a3a09a','concrete','')
                if not lod:
                    for x in dict([(0,(36.4,38.6)),(1,(9.5,)),(2,((a0+a1)/2,)),(3,(a1-9.2,))])[s]:doors(f,x,z0,2.0,2.5,frame=DK,d=.2);bx(f,x-1.5,x+1.5,.12,2.0,z0-.7,z0-.01,'#a3a09a','concrete')
        face(m,a,b_,fn)
    for s in (0,1,3):                                                     # columns under the edge
        a,b_=R[s],R[(s+1)%4];L=math.dist(a,b_);t=((b_[0]-a[0])/L,(b_[1]-a[1])/L)
        for k in range(1,6 if s!=1 else 5):x=L*k/(6 if s!=1 else 5);u,v=a[0]+t[0]*x-t[1]*.7,a[1]+t[1]*x+t[0]*.7;m.tube((u,v,-1.4),(u,v,Z0),.2,n=6 if lod else 12,slot='concrete',color='#b0ada6',caps=False)
    # ---- roof: housing for the machines, fans, roof lights over the Commons
    H=(-17.5,7.5,1.5,15.5);zt=17.9
    m.box(H[0],H[1],H[2],H[3],Z2,zt,'metal_panel','#5b4d42','d')
    if not lod:
        for k in range(12):
            z=Z2+1.0+k*.24;m.box(H[0]+1,H[0]+9,H[2]-.07,H[2]-.005,z,z+.12,'metal',CD,'');m.box(H[1]+.005,H[1]+.07,H[2]+2,H[3]-2,z,z+.12,'metal',CD,'')
        m.box(H[0]-.05,H[1]+.05,H[2]-.05,H[3]+.05,zt,zt+.12,'metal',CD,'')
    for u0,u1,v0,v1,f_ in ((-15.5,-9.5,-7.5,-3.5,2),(-7.5,-2.0,-7.0,-3.5,2),(10.5,14.5,9,16,0)):unit(m,u0,u1,v0,v1,Z2+.08,Z2+2.3,lod=lod,fans=0 if lod else f_)
    for u0 in (7.0,10.6,14.2,17.8):
        v0,v1=-11.0,-4.0;m.box(u0,u0+2.4,v0,v1,Z2+.05,Z2+.6,'metal_panel','#8b8f8f','du');m.poly([(u0,v0,Z2+.6),(u0+2.4,v0,Z2+.6),(u0+2.4,v1,Z2+.6),(u0,v1,Z2+.6)],'glass',GLZ[1])
draw.angle=A
build=turned(draw)
