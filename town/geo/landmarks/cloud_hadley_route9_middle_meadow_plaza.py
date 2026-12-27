"""Eastern of the two one-storey white shop-and-office buildings off Route 9, Hadley (ma-111235_899886), built about 2017:
NEWER THAN THE 2015 LASER SCAN, which shows nothing here, so no height is from the scan.

MEASURED  Record ring; roof outline and hip ridge in the 2025 MassGIS aerial picture.
FOUND     A dentist's published floor plan of the end unit (13.0 m front, 15.3 m deep, porch posts 1.4 m out, three-part
          windows, double door with side lights, bay window in the end wall, back windows and door) and one front photograph:
          white clapboards, black windows and doors, ten round white posts 4.34 m apart, three front gables with round
          discs, grey shingle hip roof, black lanterns. Ridge use of the unit: out/research/ma-111235_899886.md.
INFERRED  Heights, fitted from that photograph to the plan's widths (gutter 2.85 m, gable tops 4.95 m, ridge 7.2 m; the
          record says 8 m); that all three units repeat the plan.
MADE UP   South end and its bay (mirrored from the north), back of units two and three, downpipe places, ridge vent.
The ring is drawn about 4 m north of the building seen from the air; the model follows the ring. The tenant sign in the
photograph is left off: that practice has since moved.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
from mesh import Mesh
from old_campus_common import q,bx
from cloud_hadley_route9_middle_safety import gwall

NAME='cloud_hadley_route9_middle_meadow_plaza';IDS=['ma-111235_899886']
WALL='#dddfdb';TRIM='#e9e9e4';FR='#26282a';GL=('#2b3940','#34464f','#26343b');ROOF='#8a8883';CONC='#a9a7a0'
L=39.02;D=15.31;U=L/3;FOOT=-1.3;TOP=2.95;EZ=2.85;FY=-1.75;BY=D+.3;X0=-.35;X1=L+.35;PITCH=.5
HALF=(BY-FY)/2;RZ=EZ+HALF*PITCH;RY=(FY+BY)/2

def window(f,x,w,z0,z1,lod,n=3):
    """Black framed window in a wall at y=0 of its own frame, outward -y."""
    x0,x1=x-w/2,x+w/2
    if lod:q(f,x0,x1,z0,z1,.02,GL[0],'glass');return
    for i in range(n):q(f,x0+w*i/n,x0+w*(i+1)/n,z0,z1,-.07,GL[i%3],'glass')
    for i in range(n+1):
        a=min(max(x0+w*i/n,x0+.05),x1-.05);bx(f,a-.05,a+.05,-.07,.04,z0+.1,z1-.1,FR,'metal','bdu')
    bx(f,x0,x1,-.07,.045,z0,z0+.1,FR,'metal','b');bx(f,x0,x1,-.07,.045,z1-.1,z1,FR,'metal','b')
    for i in range(n):                                                   # glazing bars
        a=x0+w*i/n;b=x0+w*(i+1)/n;c=(a+b)/2;bx(f,c-.012,c+.012,-.07,-.05,z0+.1,z1-.1,FR,'metal','bdu')
        for k in (1,2):
            z=z0+(z1-z0)*k/3;q(f,a+.05,c-.012,z-.012,z+.012,-.048,FR,'metal');q(f,c+.012,b-.05,z-.012,z+.012,-.048,FR,'metal')
    bx(f,x0-.08,x1+.08,0,.07,z0-.07,z0,TRIM,'paint','b');bx(f,x0-.08,x1+.08,0,.06,z1,z1+.09,TRIM,'paint','b')

def door(f,x,w,z1,lod,leaves=2,side=True):
    x0,x1=x-w/2,x+w/2
    if lod:q(f,x0,x1,0,z1,.02,GL[2],'glass');return
    q(f,x0,x1,0,z1,-.1,GL[2],'glass')
    cuts=[x0,x0+.38,x-.04,x1-.38,x1] if side else [x0,x1]
    if not side:cuts=[x0,x1]
    for a in cuts:
        a=min(max(a,x0+.05),x1-.05);bx(f,a-.05,a+.05,-.1,.03,.16,z1-.1,FR,'metal','bdu')
    if side:bx(f,x+.01,x+.09,-.1,.0,.16,z1-.1,FR,'metal','bdu')
    bx(f,x0,x1,-.1,.035,z1-.1,z1,FR,'metal','b');bx(f,x0,x1,-.1,.03,0,.16,FR,'metal','b')
    for s in ((-.14,.18) if leaves==2 else (w/2-.2,)):bx(f,x+s-.02,x+s+.02,-.06,-.02,.85,1.35,'#9a9c9d','metal','b')

def lantern(f,x,z):
    bx(f,x-.04,x+.04,0,.16,z+.2,z+.25,FR,'metal','b')
    bx(f,x-.09,x+.09,.07,.25,z-.14,z+.14,'#e6d9a8','lit_glass','')
    bx(f,x-.14,x+.14,.03,.29,z+.14,z+.2,FR,'metal','');bx(f,x-.11,x+.11,.05,.27,z-.2,z-.14,FR,'metal','')

def wall(m,p0,p1,openings,lod):
    """openings: (kind, centre along the wall, width)."""
    f=Mesh();Ln=math.dist(p0,p1)
    holes=[(x-w/2,x+w/2,0 if k!='w' else .7,2.28) for k,x,w in openings]
    gwall(f,[(0,FOOT),(Ln,FOOT),(Ln,TOP),(0,TOP)],WALL,holes,'clapboard')
    for k,x,w in openings:
        if k=='w':window(f,x,w,.7,2.28,lod,3 if w>2 else 2)
        else:door(f,x,w,2.28,lod,2 if w>1.5 else 1,w>2)
        if lod:continue
        for a in (x-w/2,x+w/2):                                          # reveals
            z0=.7 if k=='w' else 0
            P=[(a,0,z0),(a,.1,z0),(a,.1,2.28),(a,0,2.28)];f.poly(P if a<x else P[::-1],'paint',TRIM)
    if not lod:
        for x in (0,Ln-.12):bx(f,x,x+.12,0,.03,FOOT,TOP,TRIM,'paint','b')
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))

def bay(m,xw,sign,lod):
    """Bay window on an end wall; sign -1 = north end (towards -x)."""
    c=7.45;out=.92;half=2.36
    P=[(xw,c+half),(xw+sign*out,c+half-out),(xw+sign*out,c-half+out),(xw,c-half)]
    if sign>0:P=P[::-1]
    for i,(a,b) in enumerate(zip(P,P[1:])):
        Ln=math.dist(a,b);wall(m,a,b,[('w',Ln/2,2.74 if i==1 else .9)],lod)
    # shingled cap under the eave
    e=[(x+sign*.12 if abs(x-xw)>.1 else x,y+(.14 if y>c else -.14)) for x,y in P]
    mid=(xw,c,3.45)
    for a,b in zip(e,e[1:]):
        m.poly([(a[0],a[1],2.82),(b[0],b[1],2.82),mid],'roof_asphalt',ROOF)
    m.poly([(x,y,2.82) for x,y in e][::-1],'paint',TRIM)

def roof(m,lod):
    a,b=(X0,FY,EZ),(X1,FY,EZ);c,d=(X1,BY,EZ),(X0,BY,EZ)
    r0,r1=(X0+HALF,RY,RZ),(X1-HALF,RY,RZ)
    for P in ([a,b,r1,r0],[b,c,r1],[c,d,r0,r1],[d,a,r0]):m.poly(P,'roof_asphalt',ROOF)
    m.poly([d,c,b,a],'paint',TRIM)                                       # soffit
    for p,r in ((a,b),(b,c),(c,d),(d,a)):                                # fascia and gutter
        ux,uy=r[0]-p[0],r[1]-p[1];l=math.hypot(ux,uy);nx,ny=uy/l*.07,-ux/l*.07
        m.poly([(p[0]+nx,p[1]+ny,EZ-.14),(r[0]+nx,r[1]+ny,EZ-.14),(r[0]+nx,r[1]+ny,EZ),(p[0]+nx,p[1]+ny,EZ)],'metal',TRIM)
        m.poly([(p[0]+nx,p[1]+ny,EZ),(r[0]+nx,r[1]+ny,EZ),(r[0],r[1],EZ),(p[0],p[1],EZ)],'metal',TRIM)
        m.poly([(p[0],p[1],EZ-.14),(r[0],r[1],EZ-.14),(r[0]+nx,r[1]+ny,EZ-.14),(p[0]+nx,p[1]+ny,EZ-.14)],'metal',TRIM)
    if not lod:
        m.tube((r0[0],RY,RZ+.02),(r1[0],RY,RZ+.02),.07,n=5,slot='roof_asphalt',color='#646260')
        m.box(19.2,19.9,RY-.35,RY+.35,RZ-.05,RZ+.35,'metal','#55575a','d')

def gable(m,cx,lod):
    half=3.35;top=4.95;yf=-1.92;yb=FY+(top-EZ)/PITCH
    apex=(cx,yf,top+.02);back=(cx,yb,top+.02)
    for s in (-1,1):
        e=(cx+s*half,yf,EZ+.02)
        P=[apex,back,e] if s<0 else [apex,e,back]
        m.poly(P,'roof_asphalt',ROOF)
        T=[(cx+s*half,yf,EZ-.15),(cx,yf,top-.17),apex,e]                 # rake board
        m.poly(T if s>0 else T[::-1],'paint',TRIM)
        U_=[(cx+s*half,yf,EZ-.15),(cx+s*half,-1.6,EZ-.15),(cx,-1.6,top-.17),(cx,yf,top-.17)]
        m.poly(U_ if s>0 else U_[::-1],'paint',TRIM)
    tri=[(cx-half+.15,-1.6,EZ-.02),(cx+half-.15,-1.6,EZ-.02),(cx,-1.6,top-.14)]
    m.poly(tri,'clapboard',WALL)
    f=Mesh();bx(f,cx-half+.3,cx+half-.3,1.6,1.66,EZ+.02,EZ+.17,'#4b4a48','roof_asphalt','b');m.add(f)
    n=10 if lod else 20;R=.42
    P=[(cx+R*math.cos(2*math.pi*i/n),-1.63,3.94+R*math.sin(2*math.pi*i/n)) for i in range(n)]
    m.poly(P,'paint','#f2f2ee')
    if not lod:
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
            m.tube((cx+R*math.cos(a),-1.65,3.94+R*math.sin(a)),(cx+R*math.cos(b),-1.65,3.94+R*math.sin(b)),.04,n=4,slot='paint',color='#c9cac6',caps=False)

def porch(m,lod):
    m.box(-.2,L+.2,-1.8,0,FOOT,.08,'concrete',CONC,'d')
    m.box(-.2,L+.2,-1.62,-1.3,2.45,2.72,'paint',TRIM,'')
    for i in range(10):
        x=min(max(i*U/3,.14),L-.14);y=-1.42
        if lod:m.tube((x,y,.08),(x,y,2.45),.14,n=6,slot='paint',color=TRIM,caps=False);continue
        m.box(x-.2,x+.2,y-.2,y+.2,.08,.2,'paint',TRIM,'d')
        m.tube((x,y,.2),(x,y,2.33),.15,.125,12,'paint',TRIM,False)
        m.box(x-.18,x+.18,y-.18,y+.18,2.33,2.45,'paint',TRIM,'')
    if not lod:
        for x in (U,2*U+U/3):
            m.tube((x+.22,-1.72,2.72),(x+.22,-1.55,2.35),.045,n=6,slot='metal',color=TRIM,caps=False)
            m.tube((x+.22,-1.55,2.35),(x+.22,-1.55,.12),.045,n=6,slot='metal',color=TRIM,caps=False)

def local(m,lod):
    front=[];back=[]
    for k in range(3):
        x=k*U;front+=[('w',x+2.18,2.74),('d',x+6.55,2.74),('w',x+10.92,2.74)]
        # seen from behind, the wall frame runs from the south end
        back+=[('w',L-(x+2.52),2.74),('w',L-(x+7.81),2.74),('d',L-(x+10.92),.95)]
    ends=[('w',2.49,2.74),('w',12.4,2.74)]
    wall(m,(0,0),(L,0),front,lod)
    wall(m,(L,D),(0,D),back,lod)
    wall(m,(0,D),(0,0),[(k,D-x,w) for k,x,w in ends],lod)
    wall(m,(L,0),(L,D),ends,lod)
    bay(m,0,-1,lod);bay(m,L,1,lod)
    porch(m,lod);roof(m,lod)
    for k in range(3):
        gable(m,6.55+k*U,lod)
        if not lod:
            f=Mesh()
            for x in (k*U+4.95,k*U+8.15):lantern(f,x,2.12)
            m.add(f)

def build(b,lod,m,pieces):
    f=Mesh();local(f,lod)
    nw,ne=(-14.06,17.48),(2.76,22.27);sw=(-2.76,-22.26)
    sx,sy=sw[0]-nw[0],sw[1]-nw[1];l=math.hypot(sx,sy);sx,sy=sx/l,sy/l      # along the front, southwards
    ix,iy=-sy,sx                                                            # into the building (east)
    m.add(f,at=(nw[0]+sx*1.15+ix*1.9,nw[1]+sy*1.15+iy*1.9,0),yaw=math.atan2(sy,sx))
