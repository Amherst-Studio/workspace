"""Fernald Hall, UMass Amherst, toa-10696.

The record is named "Fernald Hall Greenhouse". The outline and the scan are the brick hall itself, not a greenhouse, so the hall
 is modelled.
READ (text only): built 1909-11, architect C. P. Hoyt of Boston; two storeys over a raised basement, brick, H-shaped plan, eleven bays
 by nine; slate hip roof with broad eaves on tapered brackets, granite foundation, string courses, stone and wood trim, skylights
 over the hallways.
MEASURED (2015 public laser scan): eaves at 12.0 m, all slopes .655 up per metre in; wing ridges 15.6 m, centre ridge 16.1 m at
 6.1 m from the west eave; the shallow roof behind it from 14.3 to 13.5 m and its 1.8 m step; flat court roofs 11.7 and 11.35 m with
 a 12.1 m parapet; two wide stacks to 17.6 m; the front steps (landing 1.7 m) between low walls, the two court stairs and the
 2.5 m side entrance at the south-east.
MEASURED (record): the outline, which follows the eaves. INFERRED: walls stand .85 m inside it; bays from the text.
INVENTED: window sizes and panes, the door surround, side door, clerestory lights in the roof step, trim and colours. No photograph.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_outer import *

NAME='cloud_umass_outer_fernald';IDS=['toa-10696'];A=13.5
BRICK='#8f4a38';BRICK2='#7c3f31';GRAN='#a9a59b';LIME='#cfc7b4';TRIM='#e4dfd2';ROOF='#4f555a';ROOF2='#565c61';GL=('#2c3b44','#34464f')
E,K,B0,WT=12.0,.655,1.6,11.7                                    # eave, slope, top of the granite, wall top under the soffit
U0,U1,V1,V0=-15.75,16.65,19.4,8.42                              # eaves of the north wing; the south wing mirrors it
UC,UR=-12.3,-6.1                                                # west eave and ridge of the centre
O=.85;W0,W1,X1,X0,WC=U0+O,U1-O,V1-O,V0+O,UC+O
WALL=[(W0,-X1),(W1,-X1),(W1,-X0),(14.9,-X0),(14.9,-7.3),(8.6,-7.3),(8.6,7.4),(14.9,7.4),(14.9,X0),(W1,X0),(W1,X1),(W0,X1),(W0,X0),(WC,X0),(WC,-X0),(W0,-X0)]
N={0:9,1:3,4:2,5:5,6:2,9:3,10:9,11:3,13:5,15:3}                      # bays by wall
G={8:[-.28,.08],9:[.08,.05,.11],10:[.11,-.20],13:[-.27,-.07,-.04],14:[-.04,.07,.12,.03,-.04,.10,-.02],15:[-.02,.08,.03],16:[.03,.01],17:[.01,-.14,.03,.04],18:[.04,-.05],19:[-.05,-.15,-.46],20:[-.46,-.35,-.3,-.24,-.18,-.24,-.3],21:[-.3,-.29],3:[-.3,-.31]}
FW,FC=1.72,2.05                                                 # front landing, court landings

def roof(m,s,lod):
    """North half of the roofs (s=1) or its mirror image (s=-1)."""
    def P(p,c,slot='roof_slate'):
        p=[(u,v*s,z) for u,v,z in p];m.poly(p if s>0 else p[::-1],slot,c)
    h=(V1-V0)/2;vm=(V0+V1)/2;zr=E+h*K;zc=E+(UR-UC)*K;a,b=U0+h,U1-h
    P([(U1,V1,E),(U0,V1,E),(a,vm,zr),(b,vm,zr)],ROOF);P([(U0,V0,E),(U1,V0,E),(b,vm,zr),(a,vm,zr)],ROOF)
    P([(U0,V1,E),(U0,V0,E),(a,vm,zr)],ROOF2);P([(U1,V0,E),(U1,V1,E),(b,vm,zr)],ROOF2)
    k=(zc-zr)/K;P([(UR-k,vm,zr),(UR+k*1.005,vm,zr),(UR,vm-k,zc)][::-1],ROOF)
    for u0,u1,v,z0 in ((U0,UC,V0,E-.28),(0,14.9,V0,11.3),(14.9,U1,V0,E-.28)):P([(u0,v,z0),(u1,v,z0),(u1,v,E),(u0,v,E)],TRIM,'wood')
    P([(U1,V1,E-.28),(U0,V1,E-.28),(U0,V1,E),(U1,V1,E)],TRIM,'wood');P([(U0,V1,E-.28),(U0,V0,E-.28),(U0,V0,E),(U0,V1,E)],TRIM,'wood');P([(U1,V0,E-.28),(U1,V1,E-.28),(U1,V1,E),(U1,V0,E)],TRIM,'wood')
    if lod:return
    R=lambda p,q_:m.tube((p[0],p[1]*s,p[2]+.02),(q_[0],q_[1]*s,q_[2]+.02),.06,n=6,slot='metal',color=COPPER)
    R((a,vm,zr),(UR-k,vm,zr));R((UR+k,vm,zr),(b,vm,zr))
    for p,q_ in (((U0,V1,E),(a,vm,zr)),((U0,V0,E),(a,vm,zr)),((U1,V0,E),(b,vm,zr)),((U1,V1,E),(b,vm,zr))):R(p,q_)
    g=.13                                                       # copper gutter on the fascia
    for (u0,v0),(u1,v1) in (((U1,V1),(U0,V1)),((U0,V1),(U0,V0)),((U1,V0),(U1,V1)),((U0,V0),(UC,V0))):
        c0,c1=sorted((v0,v1));d=(g if v0==V1 else 0,g if v0==V0 else 0) if v0==v1 else (0,0);e=(g if u0==U0 else 0,g if u0==U1 else 0) if u0==u1 else (0,0)
        y0,y1=(c0-d[1],c1+d[0]);y0,y1=sorted((y0*s,y1*s));x0,x1=sorted((u0,u1));m.box(x0-e[0],x1+e[1],y0,y1,E-.12,E-.01,'metal',COPPER,'')

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G);n=len(WALL)
    for i in range(n):
        p0,p1=WALL[i],WALL[(i+1)%n];L=math.dist(p0,p1);court=2<=i<=8;top=12.1 if court and i not in(2,8) else WT if not court else 12.1;lo,hi=[],[]
        nb=N.get(i,0);X=bays(L,nb) if nb>2 or i in(4,6) else []
        front=i==13;stairw=i in(4,6);xs=(L-1.05 if i==4 else 1.05) if stairw else L/2
        for x in X:
            mid=front and abs(x-L/2)<.1
            if stairw and abs(x-xs)<1.4:x=xs;mid=True
            w=1.35 if stairw else 1.55
            if not mid and not (stairw and x==xs):lo.append(W(x,w,.42,1.42,bars=(2,0),head=None,frame=TRIM,glass=GL[0]))
            if mid:hi.append(W(x,2.0 if front else 1.5,FW if front else FC,5.0 if front else 4.75,door=True,frame=TRIM,leaf='#4a3527',head=None,depth=.45))
            else:hi.append(W(x,w,2.75,5.35,bars=(2,2),head='key',frame=TRIM,glass=GL[0]))
            hi.append(W(x,w,7.2,9.75,bars=(2,2),head='key' if not lod else None,frame=TRIM,glass=GL[1]))
        lo=clear(lo,p0,p1,g,.12)
        def fn(f,L):
            wall(f,L,-1.2,B0,GRAN,lo,lod,'stone');wall(f,L,B0,top,BRICK,hi,lod)
            if lod:return
            a=0
            for x0,x1 in sorted((o['x0'],o['x1']) for o in hi if o.get('door'))+[(L,L)]:
                if x0-a>.05:bx(f,a,x0,0,.09,B0-.02,B0+.16,GRAN,'stone','b')
                a=x1
            bx(f,0,L,0,.08,6.3,6.52,LIME,'stone','b');bx(f,0,L,0,.05,10.35,10.5,LIME,'stone','b')
            if not court:
                bx(f,0,L,0,.1,11.28,11.68,TRIM,'wood','bu')     # frieze board, with a bracket at every .95 m
                k=max(1,round(L/.95))
                for t in range(k+1):
                    x=min(max(L*t/k,.09),L-.09);y0,y1=.1,O-.06;s=.07
                    for sg in (-1,1):
                        p=[(x+sg*s,-y0,11.36),(x+sg*s,-y1,11.6),(x+sg*s,-y1,11.71),(x+sg*s,-y0,11.71)]
                        f.poly(p[::-1] if sg>0 else p,'wood',TRIM)
                    f.poly([(x-s,-y0,11.36),(x-s,-y1,11.6),(x+s,-y1,11.6),(x+s,-y0,11.36)],'wood',TRIM);q(f,x-s,x+s,11.6,11.71,y1,TRIM,'wood')
            else:bx(f,0,L,0,.1,11.86,12.104,LIME,'stone','b')
            if front:
                x=L/2                                           # stone door surround with a pediment
                for sg in (-1,1):
                    c=x+sg*1.45;bx(f,c-.27,c+.27,0,.3,FW,5.1,LIME);bx(f,c-.34,c+.34,0,.37,5.1,5.32,LIME);bx(f,c-.34,c+.34,0,.37,FW-.02,FW+.3,LIME);lamp(f,x+sg*2.15,3.6)
                bx(f,x-1.95,x+1.95,0,.4,5.32,5.85,LIME);bx(f,x-2.1,x+2.1,0,.55,5.85,6.0,LIME)
                f.poly([(x-2.1,-.5,6.0),(x+2.1,-.5,6.0),(x,-.5,6.95)],'stone',LIME)
                for sg in (-1,1):
                    p=[(x+sg*2.1,-.5,6.0),(x,-.5,6.95),(x,0,6.95),(x+sg*2.1,0,6.0)];f.poly(p if sg<0 else p[::-1],'stone',LIME)
            if stairw:
                bx(f,xs-1.05,xs+1.05,0,1.0,5.0,5.18,COPPER,'metal','b')
                for sg in (-1,1):f.tube((xs+sg*.9,-.05,4.3),(xs+sg*.9,-.9,5.0),.04,n=5,slot='metal',color=IRON,caps=False)
                lamp(f,xs+(1.15 if i==6 else -1.15),3.9)
        face(m,p0,p1,fn)
    # ---- roofs
    for s in (1,-1):roof(m,s,lod)
    zc=E+(UR-UC)*K;h=(V1-V0)/2;vm=(V0+V1)/2;zr=E+h*K;k=(zc-zr)/K
    ue,ze,zf=-3.4,14.3,13.5;vv=lambda z:V0+(z-E)/K
    m.poly([(UC,V0,E),(UC,-V0,E),(UR-k,-vm,zr),(UR,k-vm,zc),(UR,vm-k,zc),(UR-k,vm,zr)],'roof_slate',ROOF2)
    m.poly([(UR,k-vm,zc),(UR+k*1.005,-vm,zr),(ue,-vv(ze),ze),(ue,vv(ze),ze),(UR+k*1.005,vm,zr),(UR,vm-k,zc)],'roof_slate',ROOF2)
    m.poly([(ue,-vv(ze),ze),(0,-vv(zf),zf),(0,vv(zf),zf),(ue,vv(ze),ze)],'roof_seam','#6f7a78')
    m.poly([(0,-V0,11.3),(0,V0,11.3),(0,vv(zf),zf),(0,-vv(zf),zf)],'wood',TRIM)
    m.poly([(UC,V0,E-.28),(UC,-V0,E-.28),(UC,-V0,E),(UC,V0,E)],'wood',TRIM)
    court=Polygon([(0,-V0),(14.9,-V0),(14.9,-7.3),(8.6,-7.3),(8.6,7.4),(14.9,7.4),(14.9,V0),(0,V0)])
    if lod:flat(m,court,11.8,'roof_membrane',MEMB)
    else:
        line=S.LineString([(14.9,-V0),(14.9,-7.3),(8.6,-7.3),(8.6,7.4),(14.9,7.4),(14.9,V0)]).buffer(.32,cap_style=2,join_style=2).intersection(court)
        flat(m,line,12.1,'stone',LIME);inn=court.difference(line);low=S.union_all([box(8.28,-9,20,9),box(-1,7.4,20,9),box(-1,-9,20,-7.3)])
        flat(m,inn.difference(low),11.7,'roof_membrane',MEMB);flat(m,inn.intersection(low),11.35,'roof_membrane',MEMB)
        for p in parts(inn):
            C=list(S.geometry.polygon.orient(p).exterior.coords)
            for a,c in zip(C,C[1:]):
                M=Point((a[0]+c[0])/2,(a[1]+c[1])/2)
                if math.dist(a,c)>.02 and line.distance(M)<.01 and court.boundary.distance(M)>.02:m.poly([(*c,11.3),(*a,11.3),(*a,12.1),(*c,12.1)],'brick',BRICK2)
        for s in (-1,1):
            v=7.4 if s>0 else -7.3;p=[(0,v,11.35),(8.28,v,11.35),(8.28,v,11.7),(0,v,11.7)];m.poly(p[::-1] if s>0 else p,'metal',DARK)
        eaves=S.union_all([box(U0,V0,U1,V1),box(U0,-V1,U1,-V0),box(UC,-V0-.1,0,V0+.1)]);flat(m,eaves.difference(Polygon(WALL)).difference(box(0,-9.3,14.95,9.3)),E-.28,'wood',TRIM,up=False)
        m.box(UC-.13,UC,.132-V0,V0-.132,E-.12,E-.01,'metal',COPPER,'')
        m.tube((UR,k-vm,zc+.02),(UR,vm-k,zc+.02),.07,n=6,slot='metal',color=COPPER)
        def clere(f,L):                                         # lights over the hall in the step of the roof
            for x in bays(L,7,.6):q(f,x-.95,x+.95,12.2,13.15,.05,GL[1],'glass');q(f,x-.03,x+.03,12.2,13.15,.06,TRIM,'wood')
            for x in bays(L+0,7,.6):bx(f,x-1.02,x+1.02,0,.08,12.1,12.2,TRIM,'wood');bx(f,x-1.02,x+1.02,0,.08,13.15,13.25,TRIM,'wood')
        face(m,(0,-7.2),(0,7.2),clere)
        for u,v in ((4.3,-3.2),(4.3,3.2)):                      # flat skylights
            m.box(u-1.3,u+1.3,v-1.0,v+1.0,11.7,11.95,'metal',DARK,'du');m.box(u-1.25,u+1.25,v-.95,v+.95,11.95,12.0,'glass',GL[1],'d')
    for v0,v1 in ((7.45,9.95),(-9.85,-7.35)):                   # the two wide stacks
        m.box(-8.25,-4.35,v0,v1,13.0,17.4,'brick',BRICK2,'d')
        if lod:continue
        m.box(-8.4,-4.2,v0-.15,v1+.15,16.75,17.0,'stone',LIME,'');m.box(-8.37,-4.23,v0-.12,v1+.12,17.4,17.56,'stone',LIME,'')
        for j in range(4):m.tube((-7.6+j*.87,(v0+v1)/2,17.56),(-7.6+j*.87,(v0+v1)/2,17.85),.2,.16,8,'brick','#9c5a44')
        for u in (-6.3,):
            for s,y in ((-1,v0),(1,v1)):
                p=[(u-1.2,y+s*.03,14.4 if s*(v0+v1)<0 else 15.9),(u+1.2,y+s*.03,14.4 if s*(v0+v1)<0 else 15.9),(u+1.2,y+s*.03,16.5),(u-1.2,y+s*.03,16.5)]
                m.poly(p if s<0 else p[::-1],'brick',BRICK)
    # ---- side entrance at the south-east, as the scan and the outline show it
    m.box(W1,18.2,-15.9,-12.65,-1.0,2.42,'brick',BRICK,'dul' if not lod else 'dl');gz=-.28
    if not lod:
        m.box(W1,18.32,-16.02,-12.53,2.42,2.62,'stone',LIME,'l')
        def side_(f,L):
            q(f,L/2-.6,L/2+.6,gz+.1,2.1,.03,'#4a3527','wood');q(f,L/2-.4,L/2+.4,1.2,1.9,.045,GL[0],'glass');bx(f,L/2-.72,L/2+.72,0,.08,2.1,2.22,LIME);bx(f,L/2-.9,L/2+.9,0,.9,gz-.4,gz+.09,GRAN,'stone','bd');lamp(f,L/2+1.0,1.75)
        face(m,(18.2,-15.9),(18.2,-12.65),side_)
    # ---- front steps between low walls, and the two court stairs
    def front(f,L):
        x=L/2;bx(f,x-2.0,x+2.0,0,1.75,-.8,FW,GRAN,'stone','bd')
        if lod:bx(f,x-2.0,x+2.0,1.75,4.4,-.8,.9,GRAN,'stone','bd')
        else:stair(f,x,4.0,FW,.05,1.75,False,GRAN,.29)
        for s in (-1,1):
            a,c=sorted((x+s*2.0,x+s*3.4));bx(f,a,c,0,3.0,-.8,2.1,GRAN,'stone','bd');bx(f,a+.05,c-.05,3.0,4.75,-.8,1.55,GRAN,'stone','bd')
            if lod:continue
            bx(f,a-.05,c+.05,0,3.06,2.1,2.24,LIME,'stone','bd');bx(f,a,c,3.06,4.82,1.55,1.68,LIME,'stone','bd')
            for d in (.35,2.7):f.tube((x+s*1.85,-d,FW if d<1 else FW-.6),(x+s*1.85,-d,FW+.95 if d<1 else FW+.4),.03,n=5,slot='metal',color=IRON,caps=False)
            f.tube((x+s*1.85,-.2,FW+.95),(x+s*1.85,-1.75,FW+.95),.032,n=5,slot='metal',color=IRON,caps=False);f.tube((x+s*1.85,-1.75,FW+.95),(x+s*1.85,-4.4,1.0),.032,n=5,slot='metal',color=IRON,caps=False)
    face(m,(WC,X0),(WC,-X0),front)
    for i,x in ((4,lambda L:L-1.05),(6,lambda L:1.05)):
        def cs(f,L):
            c=x(L);bx(f,c-.95,c+.95,0,1.2,-.8,FC,GRAN,'stone','bd')
            if lod:bx(f,c-.95,c+.95,1.2,4.2,-.8,1.1,GRAN,'stone','bd');return
            stair(f,c,1.6,FC,.1,1.2,True,GRAN,.3)
            for e in ((c-.95,c-.8),(c+.8,c+.95)):               # stringer walls, stepping down with the flight
                for j in range(4):bx(f,e[0],e[1],1.2+j*.9,1.2+(j+1)*.9,-.8,FC-.1-j*.5,GRAN,'stone','bd')
        face(m,WALL[i],WALL[i+1],cs)
draw.angle=A
build=turned(draw)
