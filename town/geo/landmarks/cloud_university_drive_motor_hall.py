"""The long green-roofed workshop hall behind a European-car repair shop on the south side of Route 9, just south of
the shop's small front building (ma-114744_902145), 2006, Amherst: an ivory ribbed-steel pole barn with a dark green
wainscot, white carriage-style overhead doors under clipped green trim, a green metal gable roof and two cupolas.

MEASURED  Laser scan: one gable, ridge 7.38 running 6 degrees off north, pitch 4 in 12, roof edge to edge 14.05 m
          across and 33 m long; two raised pieces on the ridge, 16.8 m apart, tops near 8.7. The records' outline sits
          about 2 to 3 m west and north of what the scan and the aerial show; the model follows the scan.
          From two photos of the east wall (sizes scaled by one another, about): person door 0.9 x 2.1, narrower
          overhead door 1.9 x 3, two big ones 3.05 x 3.4, their places along the wall, wainscot about 1 m.
FOUND     Zoning decision of 2005 for the lot (front building 36 x 55 ft by a pole-barn maker, dark green roof and
          trim, ivory siding): https://www.amherstmarec.org/Archive/ViewFile/Item/935
          East wall with its doors, hinges, handles, windows, wainscot, wall light, downspout, pipe bollards:
          photos on the repair shop's own website (address left out, it holds a family name).
          Both green roofs, the two dark pieces on the long ridge, the gravel yard east of the hall:
          public aerial (Esri World Imagery).
INFERRED  The photographed wall is this hall's east side (woods beyond its left end, gravel yard, roof edge along
          the top). The raised pieces are cupolas. The narrower door's and person door's exact places.
MADE UP   The north and south ends and the whole west side; the window near the north end of the east side;
          the cupolas' louvres and finials; meters, conduit, the second and third wall lights.
          No lettering: the business's name holds a family name, and its sign is on the other building.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from common_east_parts import face,q,bx,strip

NAME='cloud_university_drive_motor_hall';IDS=['ma-114744_902145']
ANGLE=-6.03
SID='#e0ded5';RIB='#d9d7ce';GRN='#21493f';GRN2='#295449';ROOF='#3c6556';SEAM='#4a7565';DOOR='#e3e6e6';GROOVE='#b9bfc1'
TRIMW='#e6e5df';BLACK='#1b1d1e';GLASS='#2b363c';GALV='#a3a9ac';METAL='#8d9294';CONC='#9d9a92';LAMP='#33312e'

UW,UE,VS,VN=-4.7,8.65,-18.9,13.15          # wall faces
UR,H,SL=1.83,7.38,1/3                      # ridge
EW,EE,GS,GN=-5.05,9.0,-19.35,13.6          # roof edges
FOOT=-.55;WZ=1.02                          # wall foot, top of wainscot
CUP=(-10.6,6.2)

def zr(u):return H-SL*abs(u-UR)

def up(P):
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
    return P if a>0 else P[::-1]

# ------------------------------------------------------------ walls
def siding(f,L,top,brk,ops,lod):
    """Ivory sheet above a green wainscot, up to the profile top(x), holes for ops, ribs on the near model."""
    cuts=sorted({0,L,*[b for b in brk if 0<b<L],*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003:continue
        hole=[o for o in ops if o['x0']<a+.001 and o['x1']>b-.001]
        z=FOOT
        for o in sorted(hole,key=lambda o:o['z0'])+[None]:
            z1=o['z0'] if o else None
            if o:
                if z1>z+.002:
                    q(f,a,b,z,min(z1,WZ),0,GRN,'metal_panel')
                    if z1>WZ:q(f,a,b,max(z,WZ),z1,0,SID,'metal_panel')
                z=o['z1']
            else:
                if z<WZ:q(f,a,b,z,WZ,0,GRN,'metal_panel');z=WZ
                f.poly([(a,0,z),(b,0,z),(b,0,top(b)),(a,0,top(a))],'metal_panel',SID)
    if lod:return
    n=int((L-.2)/.29)
    for i in range(n+1):
        x=.1+i*(L-.2)/n
        gaps=sorted((o['z0']-o.get('pad',.1),o['z1']+o.get('pad',.1)-max(0,o.get('c',0)-max(0,min(x-o['x0'],o['x1']-x))))
                    for o in ops if o['x0']-o.get('pad',.1)-.02<x<o['x1']+o.get('pad',.1)+.02)
        z=FOOT+.02
        for g0,g1 in gaps+[(top(x)-.04,99)]:
            for a,b,c in ((z,min(g0,WZ-.03),GRN2),(max(z,WZ+.03),g0,RIB)):
                if b-a>.06:f.box(x-.017,x+.017,-.022,0,a,b,'metal_panel',c,'bud')
            z=max(z,g1)
    # flashing on top of the wainscot
    gaps=sorted((o['x0']-o.get('pad',.1),o['x1']+o.get('pad',.1)) for o in ops if o['z0']<WZ+.05)
    prev=0
    for a,b in gaps+[(L,L)]:
        if a>prev:bx(f,prev,a,0,.035,WZ-.03,WZ+.035,GRN,'metal')
        prev=max(prev,b)

def outline(o):
    x0,x1,z0,z1,c=o['x0'],o['x1'],o['z0'],o['z1'],o['c']
    return [(x0,z0),(x0,z1-c),(x0+c,z1),(x1-c,z1),(x1,z1-c),(x1,z0)]

def overhead(f,o,lod):
    """White carriage door set back under clipped green trim."""
    x0,x1,z0,z1,c=o['x0'],o['x1'],o['z0'],o['z1'],o['c'];A=outline(o);t=.22;d=.11
    for P in ([(x0,z1-c),(x0+c,z1),(x0,z1)],[(x1,z1),(x1-c,z1),(x1,z1-c)]):
        f.poly([(x,0,z) for x,z in P],'metal_panel',SID)
    if lod:
        f.poly([(x,-.02,z) for x,z in A][::-1],'paint',DOOR)
        q(f,x0+.3,x1-.3,z1-.65,z1-.16,.03,GLASS,'glass');return
    B=[(x0-t,z0),(x0-t,z1-c+t*.41),(x0+c-t*.41,z1+t),(x1-c+t*.41,z1+t),(x1+t,z1-c+t*.41),(x1+t,z0)]
    strip(f,A,B,.06,GRN,'metal')
    for (ax,az),(bx_,bz) in zip(A,A[1:]):                    # reveals
        f.poly([(ax,-.06,az),(ax,d,az),(bx_,d,bz),(bx_,-.06,bz)],'metal',GRN)
    f.poly([(x,d,z) for x,z in A][::-1],'paint',DOOR)
    w=x1-x0;big=w>2.5;top=z1-.14;wz=top-(.47 if big else .55);n=3 if big else 2
    # section joints and raised panels
    step=(wz-.1-z0)/5
    for i in range(1,6):bx(f,x0+.02,x1-.02,-d,-d+.012,z0+i*step-.012,z0+i*step+.012,GROOVE,'paint')
    pw=w/(8 if big else 4)
    for i in range(5):
        for k in range(8 if big else 4):
            bx(f,x0+k*pw+.06,x0+(k+1)*pw-.06,-d,-d+.018,z0+i*step+.075,z0+(i+1)*step-.075,DOOR,'paint')
    # windows, the outer ones arched down to the sides
    ww=(w-.14)/n
    for k in range(n):
        a=x0+.07+k*ww+.08;b=a+ww-.16
        if k==0:P=[(a,wz),(b,wz),(b,top),(a+(b-a)*.6,top-.03),(a+(b-a)*.25,top-.09),(a,top-.19)]
        elif k==n-1:P=[(a,wz),(b,wz),(b,top-.19),(b-(b-a)*.25,top-.09),(b-(b-a)*.6,top-.03),(a,top)]
        else:P=[(a,wz),(b,wz),(b,top),(a,top)]
        f.poly([(x,d-.012,z) for x,z in P],'glass',GLASS)
        for i in range(5):
            x=a+(b-a)*i/4;hi=top
            if i in(0,1) and k==0:hi=top-(.19 if i==0 else .09)
            if i in(3,4) and k==n-1:hi=top-(.19 if i==4 else .09)
            bx(f,x-.017,x+.017,-d,-d+.035,wz,hi,DOOR,'paint')
        for z in (wz,wz+(top-wz)/3,wz+(top-wz)*2/3):bx(f,a,b,-d,-d+.03,z-.015,z+.015,DOOR,'paint')
        for (ax,az),(bx_,bz) in zip(P[2:],P[3:]+P[:1]):
            if az>bz-.3 and abs(ax-bx_)>.02:
                f.poly([(ax,d-.04,az-.015),(bx_,d-.04,bz-.015),(bx_,d-.04,bz+.035),(ax,d-.04,az+.035)][::-1],'paint',DOOR)
    # black strap hinges and pull handles
    if big:
        for z in (z0+.72,wz-.2):
            for x,s in ((x0,1),(x1,-1)):
                bx(f,x+s*.03,x+s*.36,-d,-d+.025,z-.022,z+.022,BLACK,'metal')
                f.poly([(x+s*.36,d-.026,z-.05),(x+s*.46,d-.026,z),(x+s*.36,d-.026,z+.05)][::s],'metal',BLACK)
    for x in ((x0+w*.34,x0+w*.66) if big else (x0+w/2-.14,x0+w/2+.14)):
        for u in (x-.04,x+.04) if big else (x,):
            bx(f,u-.015,u+.015,-d,-d+.06,z0+1.02,z0+1.34,BLACK,'metal')
            bx(f,u-.035,u+.035,-d,-d+.03,z0+.98,z0+1.05,BLACK,'metal')
    bx(f,x0,x1,-d,.02,z0-.02,z0+.04,'#4a4d4e','metal')
    bx(f,x0-.25,x1+.25,0,.5,FOOT,z0-.01,CONC,'concrete','bd')

def steel_door(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod:q(f,x0,x1,z0,z1,.02,DOOR,'paint');return
    for a,b in ((x0-.09,x0),(x1,x1+.09)):bx(f,a,b,0,.05,z0,z1+.09,GRN,'metal')
    bx(f,x0,x1,0,.05,z1,z1+.09,GRN,'metal')
    for a,b in (((x0,z0),(x0,z1)),((x0,z1),(x1,z1)),((x1,z1),(x1,z0))):
        f.poly([(a[0],0,a[1]),(a[0],.09,a[1]),(b[0],.09,b[1]),(b[0],0,b[1])],'metal',GRN)
    q(f,x0,x1,z0,z1,-.09,DOOR,'paint')
    q(f,x0+.2,x1-.2,z0+1.35,z0+1.85,-.085,GLASS,'glass')
    for a,b,c,e in ((x0+.17,x1-.17,z0+1.32,z0+1.35),(x0+.17,x1-.17,z0+1.85,z0+1.88),(x0+.17,x0+.2,z0+1.35,z0+1.85),
                    (x1-.2,x1-.17,z0+1.35,z0+1.85),((x0+x1)/2-.012,(x0+x1)/2+.012,z0+1.35,z0+1.85)):
        bx(f,a,b,-.09,-.07,c,e,TRIMW,'paint')
    bx(f,x1-.17,x1-.07,-.09,-.04,z0+.98,z0+1.04,METAL,'metal');bx(f,x0,x1,-.09,.04,z0-.02,z0+.03,METAL,'metal')
    bx(f,x0-.15,x1+.15,0,.8,FOOT,z0-.01,CONC,'concrete','bd')

def window(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod:q(f,x0,x1,z0,z1,.02,GLASS,'glass');return
    for a,b,c,e in ((x0-.09,x0,z0-.09,z1+.09),(x1,x1+.09,z0-.09,z1+.09),(x0,x1,z1,z1+.09),(x0,x1,z0-.09,z0)):
        bx(f,a,b,0,.05,c,e,GRN,'metal')
    P=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    for (ax,az),(bx_,bz) in zip(P,P[1:]+P[:1]):
        f.poly([(ax,0,az),(bx_,0,bz),(bx_,.09,bz),(ax,.09,az)],'paint',TRIMW)
    q(f,x0,x1,z0,z1,-.09,GLASS,'glass')
    for i in range(5):x=x0+(x1-x0)*i/4;bx(f,x-.018,x+.018,-.09,-.06,z0,z1,TRIMW,'paint')
    for i in range(4):z=z0+(z1-z0)*i/3;bx(f,x0,x1,-.09,-.065,z-.015,z+.015,TRIMW,'paint')
    bx(f,x0-.12,x1+.12,0,.09,z0-.12,z0-.09,GRN,'metal')

def lamp(f,x,z):
    bx(f,x-.19,x+.19,0,.16,z,z+.2,LAMP,'metal');bx(f,x-.15,x+.15,.02,.14,z-.03,z,'#e6dcb4','lit_glass','bu')
def spout(f,x,z1):
    c=TRIMW
    f.tube((x,-.09,.12),(x,-.09,z1-.35),.055,n=6,slot='metal',color=c,caps=False)
    f.tube((x,-.09,z1-.35),(x,-.3,z1),.055,n=6,slot='metal',color=c,caps=False)
    f.tube((x,-.09,.12),(x,-.34,-.02),.055,n=6,slot='metal',color=c,caps=False)
    for z in (.9,2.4,3.8):bx(f,x-.08,x+.08,0,.15,z,z+.04,METAL,'metal')
def bollard(f,x,d=.42):
    f.tube((x,-d,-.3),(x,-d,1.12),.15,n=10,slot='metal',color=GALV)
    for i in range(8):z=.05+i*.135;f.tube((x,-d,z),(x,-d,z+.045),.166,n=10,slot='metal',color='#b9bec0',caps=False)
def louvre(f,x,z,w,h):
    for a,b,c,e in ((x-w/2-.08,x-w/2,z-.08,z+h+.08),(x+w/2,x+w/2+.08,z-.08,z+h+.08),(x-w/2,x+w/2,z+h,z+h+.08),(x-w/2,x+w/2,z-.08,z)):
        bx(f,a,b,0,.07,c,e,GRN,'metal')
    q(f,x-w/2,x+w/2,z,z+h,.028,'#55574f','metal')
    for i in range(6):bx(f,x-w/2,x+w/2,.03,.06,z+.03+i*h/6,z+.1+i*h/6,TRIMW,'metal')

def R(cx,w,z0,z1,kind,**k):return dict(x0=cx-w/2,x1=cx+w/2,z0=z0,z1=z1,kind=kind,**k)
def big(cx):return R(cx,3.05,.03,3.44,'over',c=.46,pad=.22)
def win(cx,z=1.55,w=1.1,h=.85):return R(cx,w,z,z+h,'win')
def man(cx):return R(cx,.92,.03,2.13,'door')

def side(m,p0,p1,top,lod,ops,brk=(),extra=None):
    def fn(f,L):
        siding(f,L,top,brk,ops,lod)
        for o in ops:{'over':overhead,'door':steel_door,'win':window}[o['kind']](f,o,lod)
        if lod:return
        for x in (.04,L-.04):
            bx(f,x-.07,x+.07,0,.04,FOOT+.02,WZ,GRN,'metal','bd');bx(f,x-.07,x+.07,0,.04,WZ,top(x)-.02,TRIMW,'metal','bd')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def walls(m,lod):
    ue,uw=(lambda x:zr(UE)-.09),(lambda x:zr(UW)-.09)
    # east: the yard side, measured along the wall from the south corner
    bigs=(15.0,23.85)
    def east(f,L):
        spout(f,.3,zr(UE)-.2);spout(f,L-.3,zr(UE)-.2)
        for x in (10.7,19.45):lamp(f,x,4.05)
        lamp(f,2.9,2.55)
        for c in bigs:
            for s in (-1,1):bollard(f,c+s*(3.05/2+.48))
        bx(f,4.2,4.5,0,.12,1.15,1.55,METAL,'metal');f.tube((4.35,-.06,1.55),(4.35,-.06,3.0),.022,n=5,slot='metal',color=METAL,caps=False)
    side(m,(UE,VS),(UE,VN),ue,lod,[man(2.9),R(7.3,1.9,.03,3.0,'over',c=.32,pad=.22),big(bigs[0]),big(bigs[1]),win(29.0,1.55)],extra=east)
    def gable(u0,sgn):return lambda x:zr(u0+sgn*x)-.09
    # south end
    def south(f,L):
        louvre(f,UR-UW,5.55,.9,.75);lamp(f,L/2,3.25)
    side(m,(UW,VS),(UE,VS),gable(UW,1),lod,[win(3.0),win(6.7),man(10.3)],brk=[UR-UW],extra=south)
    # north end, over the small front building's roof from Route 9
    def north(f,L):
        louvre(f,UE-UR,5.55,.9,.75);lamp(f,3.55,2.55)
    side(m,(UE,VN),(UW,VN),gable(UE,-1),lod,[man(2.6),win(6.2),win(10.2)],brk=[UE-UR],extra=north)
    # west: towards the fence
    def west(f,L):
        for x in (.3,L/2+1.0,L-.3):spout(f,x,zr(UW)-.2)
        lamp(f,22.0,2.55)
        for k in range(3):
            x=23.6+k*.55;bx(f,x,x+.36,0,.15,1.1,1.6,METAL,'metal')
            f.tube((x+.18,-.07,FOOT+.1),(x+.18,-.07,1.1),.028,n=5,slot='metal',color=METAL,caps=False)
        f.tube((25.0,-.07,1.6),(25.0,-.07,zr(UW)-.3),.035,n=6,slot='metal',color=METAL,caps=False)
        bx(f,26.4,27.2,.05,.45,.15,.95,'#a7aba8','metal_panel');bx(f,26.3,27.3,0,.6,FOOT,.12,CONC,'concrete','bd')
    side(m,(UW,VN),(UW,VS),uw,lod,[win(x) for x in (2.8,7.4,12.0,18.6,29.0)]+[man(21.0)],extra=west)

# ------------------------------------------------------------ roof
def roof(m,lod):
    for a,b in ((EW,UR),(UR,EE)):
        P=[(a,GS),(b,GS),(b,GN),(a,GN)]
        m.poly([(u,v,zr(u)) for u,v in up(P)],'roof_seam',ROOF)
        if not lod:m.poly([(u,v,zr(u)-.1) for u,v in up(P)][::-1],'paint',TRIMW)
    if lod:return
    n=int((GN-GS)/.46)
    for i in range(n+1):
        v=GS+.05+i*(GN-GS-.13)/n
        for a,b in ((EW,UR-.1),(UR+.1,EE)):
            za,zb=zr(a)+.035,zr(b)+.035
            m.poly([(a,v,za),(b,v,zb),(b,v+.04,zb),(a,v+.04,za)],'roof_seam',SEAM)
            m.poly([(a,v,za-.04),(b,v,zb-.04),(b,v,zb),(a,v,za)],'roof_seam',SEAM)
    for s,a,b in ((-1,UR,EW),(1,UR,EE)):                     # ridge cap halves
        u=UR+s*.2
        m.poly([(x,v,z) for x,v,z in ((UR,GS,H+.07),(u,GS,zr(u)+.05),(u,GN,zr(u)+.05),(UR,GN,H+.07))][::-s],'metal',GRN2)
    for u,s in ((EW,-1),(EE,1)):                             # fascia and gutter
        z=zr(u);m.box(u-.02,u+.02,GS,GN,z-.2,z+.02,'metal',GRN)
        m.box(*sorted((u+s*.02,u+s*.13)),GS,GN,z-.15,z-.02,'metal',GRN2)
    for v,s in ((GS,-1),(GN,1)):                             # rake boards
        for a,b in ((EW,UR),(UR,EE)):
            A=[(a,zr(a)+.05),(b,zr(b)+.05)];B=[(u,z-.24) for u,z in A]
            for y,o in ((v+s*.04,s),(v,-s)):
                P=[(B[0][0],y,B[0][1]),(B[1][0],y,B[1][1]),(A[1][0],y,A[1][1]),(A[0][0],y,A[0][1])]
                m.poly(P if o<0 else P[::-1],'metal',GRN)
            y0,y1=sorted((v,v+s*.04))
            m.poly([(a,y0,A[0][1]),(b,y0,A[1][1]),(b,y1,A[1][1]),(a,y1,A[0][1])],'metal',GRN)
            m.poly([(a,y1,B[0][1]),(b,y1,B[1][1]),(b,y0,B[1][1]),(a,y0,B[0][1])],'metal',GRN)

def cupola(m,v,lod):
    h=.6;top=H+.78;u0,u1,v0,v1=UR-h,UR+h,v-h,v+h
    base=zr(u0)-.03
    for a,b in (((u0,v0),(u1,v0)),((u1,v0),(u1,v1)),((u1,v1),(u0,v1)),((u0,v1),(u0,v0))):
        def fn(f,L):
            f.poly([(0,0,base),(L,0,base),(L,0,top),(0,0,top)],'paint',SID)
            if lod:return
            louvre(f,L/2,H+.13,.7,.48)
            for x in (.05,L-.05):bx(f,x-.06,x+.06,0,.04,base,top,TRIMW,'paint')
            bx(f,-.05,L+.05,0,.07,top-.07,top+.02,TRIMW,'paint')
        face(m,a,b,fn)
    o=h+.2;C=[(UR-o,v-o),(UR+o,v-o),(UR+o,v+o),(UR-o,v+o)];apex=(UR,v,top+.62)
    for i in range(4):
        a,b=C[i],C[(i+1)%4];m.poly([(*a,top),(*b,top),apex],'roof_seam',ROOF)
    m.poly([(x,y,top) for x,y in C][::-1],'paint',TRIMW)
    if lod:return
    m.tube((UR,v,top+.55),(UR,v,top+1.05),.025,n=5,slot='metal',color=BLACK)
    m.lathe([(0,top+.66),(.09,top+.73),(0,top+.8)],n=8,center=(UR,v),slot='metal',color=BLACK)
    m.box(UR-.28,UR+.28,v-.012,v+.012,top+.92,top+.95,'metal',BLACK)

def build(b,lod,m,pieces):
    f=Mesh();walls(f,lod);roof(f,lod)
    for v in CUP:cupola(f,v,lod)
    m.add(f,yaw=math.radians(ANGLE))
