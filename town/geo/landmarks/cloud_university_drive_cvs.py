"""CVS Pharmacy on University Drive, Amherst (toa-16876): a free-standing brick drugstore with a flat roof behind a
parapet, a square corner block with a hipped roof at the south-east, a taller strip along the west, a drive-thru
canopy at the north-west and a walled service yard on the west. NO PICTURE OF ANY WALL WAS FOUND: walls look unproven.

MEASURED  Frame turned -4.2 degrees. Laser scan: main roof 5.2 with parapet 6.3; west strip 6.78 to 6.99; corner
          block eave about 6.95, hip with a short ridge at 9.7; drive-thru canopy top 4.65; yard wall 2.3 to 2.75;
          the roof units. SEAT default: the scan's ground along the walls is within -0.49..0.09 of the floor.
FOUND     Name, pharmacy and outline: OpenStreetMap (https://www.openstreetmap.org/way/111069644). A drive-thru
          pharmacy: plain web search result (less sure). Public aerials of 2023 and 2025 (MassGIS,
          https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services): roof colours, hipped corner roof,
          canopy, walk round the south and east with its widening, crosswalk to the corner block, four bollards at
          the south-west, fenced yard with equipment on the west.
INFERRED  Entrance on the south face of the corner block (the crosswalk from the car park arrives there).
MADE UP   Every wall: brick colour, stone bands, piers, windows, doors, signs and their lettering, lamps,
          downspouts, meters, drive-thru window, what stands in the yard.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from common_east_parts import face,q,bx,rect,wall,reveals
from letters import sign,width

NAME='cloud_university_drive_cvs';IDS=['toa-16876']
BRICK='#96594a';BRICK2='#8b5145';BRICK3='#9f6252';MORT='#b3a597';STONE='#cfc4ad';CREAM='#e4ddca';CAP='#b9b4a8';WHITE='#dddcd4'
GLASS='#29343b';ALU='#4a4d4f';SILVER='#a9adaf';CONC='#aaa89f';MEMB='#565e63';SHINGLE='#868c88';HIP='#9da29c';RED='#b3151d';UNIT='#c3c5c2';IRON='#333537'
FOOT=-.65
W0,W1,E1,TW,TE=-21.15,-13.25,20.35,7.0,20.4        # west strip, main east wall, corner block
S,SW,N,TS,TN=-11.45,-11.35,11.85,-13.6,1.3
R=5.2;PAR=6.3;EAVE=6.95;APEX=9.7

def tone(x,z):return (BRICK,BRICK,BRICK3,BRICK,BRICK2)[int((x+.7)//2.9)%5]

# ------------------------------------------------------------ openings
def opening(f,o,lod_=0):
    x0,x1,z0,z1,k=o['x0'],o['x1'],o['z0'],o['z1'],o.get('kind','win')
    if k=='door':
        reveals(f,o,.14,MORT,'brick','#6f6a62','metal')
        for a,b in ((x0,x0+.07),(x1-.07,x1)):bx(f,a,b,-.14,.02,z0,z1,IRON,'metal')
        bx(f,x0+.07,x1-.07,-.14,.02,z1-.07,z1,IRON,'metal')
        bx(f,x1-.26,x1-.14,-.14,-.08,z0+1.0,z0+1.06,SILVER,'metal');bx(f,x0+.12,x1-.12,-.14,-.125,z0+.03,z0+.3,SILVER,'metal')
        bx(f,x0-.15,x1+.15,0,.06,z1,z1+.18,STONE,'stone')
        bx(f,x0-.2,x1+.2,0,.55,FOOT,z0-.005,CONC,'concrete')
        return
    if k=='entry':                                   # two sliding leaves, side lights and a transom
        reveals(f,o,.22,CREAM,'paint',GLASS)
        c=(x0+x1)/2;dt=z0+2.1
        for u in (x0,c-1.05,c-.04,c+.97,x1-.08):bx(f,u,u+.08,-.2,-.1,z0,z1 if u in (x0,x1-.08) else dt,SILVER,'metal')
        bx(f,x0+.08,x1-.08,-.2,-.06,dt,dt+.14,SILVER,'metal');bx(f,x0+.08,x1-.08,-.2,-.11,z1-.08,z1,SILVER,'metal')
        for u in (c-.86,c,c+.86):bx(f,u-.03,u+.03,-.2,-.14,dt+.14,z1-.08,SILVER,'metal')
        for u,v in ((c-.97,c-.04),(c+.04,c+.97)):
            bx(f,u,v,-.19,-.12,z0+.02,z0+.14,SILVER,'metal');bx(f,u,v,-.19,-.16,z0+1.0,z0+1.05,SILVER,'metal')
        for u in (c-.14,c+.08):bx(f,u,u+.06,-.16,-.09,z0+.9,z0+1.3,'#d6d8d6','metal','')
        sign(f,'ENTRANCE',c,.05,dt+.025,.095,0,.006,'paint',RED)
        bx(f,x0,x1,-.2,.06,z0-.03,z0+.045,'#7d8083','metal')
        return
    if k=='drive':
        reveals(f,o,.1,CREAM,'paint',GLASS)
        for a,b in ((x0,x0+.07),((x0+x1)/2-.04,(x0+x1)/2+.04),(x1-.07,x1)):bx(f,a,b,-.09,-.02,z0,z1,SILVER,'metal')
        bx(f,x0+.07,x1-.07,-.09,-.03,z1-.07,z1,SILVER,'metal')
        bx(f,x0-.05,x1+.05,0,.28,z0-.14,z0,SILVER,'metal','')
        bx(f,x0+.4,x0+1.0,.28,.42,z0-.22,z0-.12,IRON,'metal','')
        return
    reveals(f,o,.14,MORT,'brick',GLASS)
    for a,b in ((x0,x0+.06),(x1-.06,x1)):bx(f,a,b,-.13,-.07,z0,z1,ALU,'metal')
    for a,b in ((z0,z0+.06),(z1-.06,z1)):bx(f,x0+.06,x1-.06,-.13,-.07,a,b,ALU,'metal')
    n=max(2,round((x1-x0)/.8))
    for i in range(1,n):x=x0+(x1-x0)*i/n;bx(f,x-.025,x+.025,-.13,-.085,z0+.06,z1-.06,ALU,'metal')
    if z1-z0>1.5:bx(f,x0+.06,x1-.06,-.13,-.078,z1-.65,z1-.6,ALU,'metal')
    bx(f,x0-.1,x1+.1,0,.09,z0-.13,z0,STONE,'stone')
    bx(f,x0-.1,x1+.1,0,.04,z1,z1+.22,STONE,'stone')

def side(m,p0,p1,z0,top,ops,lod,extra=None,base=True,far=None):
    def fn(f,L):
        wall(f,L,z0,top,tone,ops,lod,'brick',opening)
        if lod:
            if far:nameboard(f,*far,1)
            return
        if base:
            gaps=sorted((o['x0']-.22,o['x1']+.22) for o in ops if o.get('kind') in ('door','entry'));prev=0
            for a,b in gaps+[(L,L)]:
                if a>prev:
                    bx(f,prev,a,0,.05,z0,.6,'#a79f91','concrete','bd');bx(f,prev,a,0,.08,.6,.7,STONE,'stone')
                prev=max(prev,b)
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def pier(f,x,top,w=.55):
    bx(f,x-w/2,x+w/2,0,.14,.7,top,BRICK2,'brick','bd')
    bx(f,x-w/2-.05,x+w/2+.05,0,.19,.55,.78,STONE,'stone')
    bx(f,x-w/2-.04,x+w/2+.04,0,.18,top,top+.14,STONE,'stone')

def lamp(f,x,z):
    bx(f,x-.09,x+.09,.14,.3,z,z+.28,IRON,'metal','')
    q(f,x-.06,x+.06,z+.05,z+.2,.305,'#e8dfbe','lit_glass')

def spout(f,x,top,out=0):
    bx(f,x-.14,x+.14,out,out+.2,top-.4,top-.15,IRON,'metal','b')
    f.tube((x,-out-.1,-.25),(x,-out-.1,top-.38),.055,n=6,slot='metal',color='#8d9294',caps=False)

def nameboard(f,text,cx,z0,z1,w,h,lod,d=0):
    bx(f,cx-w/2-.08,cx+w/2+.08,d,d+.05,z0-.08,z1+.08,STONE,'stone')
    bx(f,cx-w/2,cx+w/2,d,d+.09,z0,z1,CREAM,'paint')
    h=min(h,(w-.6)/width(text,1))
    sign(f,text,cx,-d-.09,(z0+z1)/2-h*.42,h,0,.05,'paint',RED,lod=lod)

# ------------------------------------------------------------ walls
def walls(m,lod):
    w=lambda x,ww,z0,z1,**k:rect(x,ww,z0,z1,**k)
    door=lambda x,z0=0,**k:w(x,1.05,z0,z0+2.1,kind='door',**k)
    # corner block, south: entrance and shop windows
    L=TE-TW
    def ts(f,L):
        for x in (.3,6.15,9.75,L-.3):pier(f,x,6.45)
        nameboard(f,'CVS pharmacy',L/2+.05,3.95,5.55,7.0,.95,lod,.14)
        bx(f,.9,5.5,0,.95,3.3,3.46,ALU,'metal','b');bx(f,.87,5.53,.9,.98,3.24,3.52,RED,'metal','')
        for x in (1.0,5.4):f.tube((x,-.9,3.45),(x,-.02,4.1),.025,n=5,slot='metal',color=IRON,caps=False)
        for x in (6.15,9.75):lamp(f,x,2.55)
        bx(f,0,L,0,.06,6.2,6.42,STONE,'stone')
    side(m,(TW,TS),(TE,TS),FOOT,6.72,[w(3.2,3.9,0,3.05,kind='entry'),w(7.95,2.6,.85,3.15),w(11.55,2.6,.85,3.15),w(1.6,.7,4.2,5.5),w(11.9,1.3,4.2,5.5)],lod,ts,
         far=('CVS pharmacy',L/2+.05,3.95,5.55,7.0,.95))
    # corner block, east: toward University Drive
    def te(f,L):
        for x in (.3,3.75,11.15,L-.3):pier(f,x,6.45)
        nameboard(f,'CVS pharmacy',7.45,3.95,5.55,6.6,.9,lod,.0)
        for x in (3.75,11.15):lamp(f,x,2.6)
        bx(f,0,L,0,.06,6.2,6.42,STONE,'stone')
    side(m,(TE,TS),(TE,TN),FOOT,6.72,[w(2.05,2.4,.85,3.15),w(5.6,2.4,.85,3.15),w(9.3,2.4,.85,3.15),w(13.0,2.4,.85,3.15),
                                        w(2.05,1.4,4.2,5.5),w(13.0,1.4,4.2,5.5)],lod,te,far=('CVS pharmacy',7.45,3.95,5.55,6.6,.9))
    # corner block, the short west return and the faces above the low roof
    side(m,(TW,S),(TW,TS),FOOT,6.72,[],lod,lambda f,L:bx(f,0,L,0,.06,6.2,6.42,STONE,'stone'))
    side(m,(TW,TN),(TW,S),R,6.72,[],lod,base=False)
    side(m,(TE,TN),(TW,TN),R,6.72,[],lod,base=False)
    # long south wall of the low hall
    def sm_(f,L):
        for x in (.35,4.3,8.3,12.3,16.3):pier(f,x,5.55)
        for x in (4.3,12.3):lamp(f,x,2.7)
        lamp(f,19.6,2.7)
        bx(f,0,L,0,.1,5.82,6.02,STONE,'stone');bx(f,0,L,0,.16,6.02,6.24,WHITE,'metal')
    side(m,(W1,S),(TW,S),FOOT,6.24,[w(x,2.7,2.45,3.95) for x in (2.3,6.3,10.3,14.3,18.25)],lod,sm_)
    # taller west strip, south
    def ws(f,L):
        for x in (.3,3.95,L-.3):pier(f,x,6.2)
        nameboard(f,'CVS',2.1,3.9,5.35,2.6,.95,lod)
        bx(f,0,L,0,.06,6.05,6.27,STONE,'stone')
    side(m,(W0,SW),(W1,SW),FOOT,6.76,[w(2.1,2.2,1.0,2.9),w(5.95,2.2,1.0,2.9),w(5.95,2.2,3.9,5.35)],lod,ws,far=('CVS',2.1,3.9,5.35,2.6,.95))
    side(m,(W1,SW),(W1,S),FOOT,6.9,[],lod,base=False)
    side(m,(W1,S),(W1,N),R,6.9,[],lod,base=False)
    # main east wall, beside the drive
    def em(f,L):
        for x in (3.6,7.1,L-.35):pier(f,x,5.55)
        lamp(f,7.1,2.7);bx(f,0,L,0,.1,5.82,6.02,STONE,'stone');bx(f,0,L,0,.16,6.02,6.24,WHITE,'metal')
    side(m,(E1,TN),(E1,N),FOOT,6.24,[w(x,2.3,2.45,3.95) for x in (1.85,5.3,8.7)],lod,em)
    # north wall of the low hall (drive-thru lane)
    def nm(f,L):
        for x in (.35,8.6,17.0,25.4,L-.3):pier(f,x,5.55,.5)
        for x in (8.0,24.8):spout(f,x,5.9)
        for x in (12.8,29.5):lamp(f,x,2.8)
        bx(f,0,L,0,.1,5.82,6.02,STONE,'stone');bx(f,0,L,0,.16,6.02,6.24,WHITE,'metal')
        for k in range(3):                                   # meters and their pipes
            x=19.0+k*.45;bx(f,x,x+.32,0,.16,1.0,1.5,'#8b9094','metal');q(f,x+.08,x+.24,1.22,1.38,.165,GLASS,'glass')
            f.tube((x+.16,-.07,-.2),(x+.16,-.07,1.0),.03,n=5,slot='metal',color=SILVER,caps=False)
        bx(f,21.0,22.3,0,.3,.8,2.1,'#7f8486','metal_panel');bx(f,21.62,21.66,.3,.32,.9,2.0,IRON,'metal')
    side(m,(E1,N),(W1,N),FOOT,6.24,[w(4.5,2.2,2.6,3.8),w(12.8,2.2,2.6,3.8),door(27.2),w(30.5,1.6,2.6,3.8)],lod,nm)
    # north wall of the west strip: the drive-thru window
    def nw(f,L):
        if lod:return
        spout(f,L-.35,6.75)
        bx(f,4.25,4.55,0,.12,1.0,1.5,IRON,'metal');q(f,4.3,4.5,1.22,1.42,.125,'#9fb6c4','glass')
        bx(f,0,L,0,.06,6.05,6.27,STONE,'stone')
    side(m,(W1,N),(W0,N),FOOT,6.76,[w(2.85,1.9,.95,2.3,kind='drive'),w(6.2,1.4,4.4,5.4)],lod,nw)
    # west wall behind the yard
    def ww(f,L):
        for x in (.35,8.0,15.6,L-.35):spout(f,x,6.75)
        bx(f,0,L,0,.06,6.05,6.27,STONE,'stone')
        for x in (4.3,18.6):lamp(f,x,2.4)
    side(m,(W0,N),(W0,SW),FOOT,6.76,[door(4.3),w(9.6,1.2,3.4,4.3),w(13.0,1.2,3.4,4.3),w(17.2,2.0,0,2.3,kind='door'),door(19.6)],lod,ww,base=False)

# ------------------------------------------------------------ roofs
def roofs(m,lod):
    m.poly([(W1,S,R),(TW,S,R),(TW,TN,R),(E1,TN,R),(E1,N,R),(W1,N,R)],'roof_membrane',MEMB)
    # parapet: inner faces and cap (the outer face is the wall itself)
    for x0,x1,y0,y1,sk in ((W1,TW,S,S+.45,'fd'),(W1,E1,N-.45,N,'bd'),(E1-.45,E1,TN,N-.45,'rd')):
        m.box(x0,x1,y0,y1,R,6.24,'brick',BRICK2,sk+'u')
        m.box(x0,x1,y0-(.16 if sk[0]=='f' else 0),y1+(.16 if sk[0]=='b' else 0),6.24,PAR+.04,'metal',WHITE,'' )
    # taller strip: one very flat slope rising to the east
    z=lambda x:7.35+.0272*x
    m.poly([(W0,SW,z(W0)),(W1,SW,z(W1)),(W1,N,z(W1)),(W0,N,z(W0))],'roof_membrane',MEMB)
    for y,o in ((SW,-1),(N,1)):
        P=[(W0,y+o*.07,6.74),(W1,y+o*.07,6.88),(W1,y+o*.07,z(W1)+.12),(W0,y+o*.07,z(W0)+.12)]
        m.poly(P if o<0 else P[::-1],'metal',CAP)
        t=[(W0,y+o*.07,z(W0)+.12),(W1,y+o*.07,z(W1)+.12),(W1,y-o*.2,z(W1)+.12),(W0,y-o*.2,z(W0)+.12)]
        m.poly(t if o<0 else t[::-1],'metal',CAP)
    m.box(W0-.07,W0+.2,SW-.05,N+.05,6.74,z(W0)+.12,'metal',CAP,'d')
    m.box(W1-.2,W1+.07,SW-.05,N+.05,6.86,z(W1)+.12,'metal',CAP,'')
    # corner block: hipped roof with a short ridge
    a,b,c,d,ze=6.5,20.75,-14.0,1.75,EAVE
    xm=(a+b)/2;h=(b-a)/2;r0,r1=c+h,d-h
    SW_,SE,NE,NW=(a,c,ze),(b,c,ze),(b,d,ze),(a,d,ze);P0,P1=(xm,r0,APEX),(xm,r1,APEX)
    m.poly([SW_,SE,P0],'roof_asphalt',HIP)
    m.poly([SE,NE,P1,P0],'roof_asphalt',SHINGLE)
    m.poly([NE,NW,P1],'roof_asphalt',SHINGLE)
    m.poly([NW,SW_,P0,P1],'roof_asphalt',HIP)
    for p,p2 in ((SW_,SE),(SE,NE),(NE,NW),(NW,SW_)):              # fascia and gutter board
        m.poly([(p[0],p[1],ze-.3),(p2[0],p2[1],ze-.3),p2,p],'paint',CREAM)
    m.poly([(a,c,ze-.3),(a,d,ze-.3),(b,d,ze-.3),(b,c,ze-.3)],'paint','#c6bfad')
    if lod:return
    for p,p2 in ((SW_,P0),(SE,P0),(NE,P1),(NW,P1),(P0,P1)):
        m.tube((p[0],p[1],p[2]+.02),(p2[0],p2[1],p2[2]+.02),.07,n=5,slot='metal',color='#777d79',caps=False)
    for i in range(1,28):                                      # dentils under the south and east eaves
        x=a+.25+(b-a-.5)*i/28
        m.box(x-.07,x+.07,TS-.2,TS,6.5,6.65,'paint',CREAM,'bu')
        y=c+.25+(d-c-.5)*i/28
        m.box(TE,TE+.2,y-.07,y+.07,6.5,6.65,'paint',CREAM,'lu')

def units(m,lod):
    for x0,x1,y0,y1,top in ((.6,2.9,-2.6,-.1,6.72),(-2.5,-.75,-2.75,-.25,6.72),(-9.0,-7.4,-2.2,-.1,6.4),(-8.5,-7.5,-6.5,-5.25,5.85),
                            (14.3,15.7,7.8,8.75,6.05)):
        m.box(x0,x1,y0,y1,R+.18,top,'metal_panel',UNIT,'d')
        if lod:continue
        m.box(x0+.1,x1-.1,y0+.1,y1-.1,R,R+.18,'metal',IRON,'du')
        m.tube(((x0+x1)/2,(y0+y1)/2,top),((x0+x1)/2,(y0+y1)/2,top+.02),min(x1-x0,y1-y0)*.3,n=10,slot='metal',color='#54595b')
        for i in range(4):
            z=R+.35+i*.15
            if z+.06<top:m.box(x0+.15,x0+(x1-x0)*.55,y0-.02,y0,z,z+.06,'metal','#80868a','b')
    if lod:return
    for x,y in ((-10,5),(-6,8),(4,-8),(12,5),(17,9.5)):
        m.tube((x,y,R),(x,y,R+.45),.1,n=8,slot='metal',color=SILVER,caps=False)
        m.lathe([(.19,R+.4),(.19,R+.5),(.02,R+.58)],n=8,center=(x,y),slot='metal',color=SILVER)
    m.box(-18.3,-17.3,-2.0,-.9,7.0-.14,7.2,'metal',UNIT,'d')   # roof hatch on the west strip

# ------------------------------------------------------------ canopy, yard, walk
def canopy(m,lod):
    x0,x1,y0,y1=-18.6,-13.55,N,15.75
    m.box(x0,x1,y0,y1,3.75,4.55,'paint',CREAM,'fu')
    m.poly([(x0,y0,4.55),(x1,y0,4.55),(x1,y1,4.55),(x0,y1,4.55)],'roof_membrane',MEMB)
    for a,b,c,d in ((x0-.06,x0+.14,y0,y1+.06),(x1-.14,x1+.06,y0,y1+.06),(x0+.14,x1-.14,y1-.14,y1+.06)):
        m.box(a,b,c,d,4.52,4.68,'metal',WHITE,'d')
    if lod:return
    h=.3;sign(m,'DRIVE-THRU PHARMACY',(x0+x1)/2,y1+.001,4.0,min(h,(x1-x0-.6)/width('DRIVE-THRU PHARMACY',1)),math.pi,.012,'paint',RED)
    for x in (x0+1.2,x1-1.2):
        for y in (13.0,14.6):m.box(x-.16,x+.16,y-.16,y+.16,3.73,3.75,'lit_glass','#e8e1c4','u')
    for x in (x0+.4,x1-.4):                                     # guard posts at the window
        m.tube((x,12.25,-.45),(x,12.25,.95),.09,n=8,slot='paint',color='#d6a81f')

def yard(m,lod):
    xa,xb=-24.85,-24.55
    for y0,y1,top in ((-9.75,-2.0,2.72),(-2.0,6.5,2.3),(6.5,9.85,2.72)):
        m.box(xa,xb,y0,y1,FOOT,top,'brick',BRICK,'du')
        m.box(xa-.04,xb+.04,y0,y1,top,top+.09,'concrete',CAP,'d')
    for y0,y1,top,gate in ((-9.75,-9.45,2.72,True),(9.55,9.85,2.72,False)):
        a=xb if not gate else -22.6
        if gate:
            m.box(xb,xb+.3,y0,y1,FOOT,top,'brick',BRICK,'du');m.box(xb,xb+.34,y0-.04,y1+.04,top,top+.09,'concrete',CAP,'d')
            m.box(xb+.3,W0-.05,y0+.1,y1-.1,-.15,2.0,'metal_panel','#5d554c','')
            if not lod:
                for k in range(11):
                    x=xb+.4+k*.28;m.box(x,x+.05,y0+.06,y0+.1,-.1,1.95,'metal',IRON,'b')
        else:
            m.box(xb,W0,y0,y1,FOOT,top,'brick',BRICK,'dulr');m.box(xb,W0,y0-.04,y1+.04,top,top+.09,'concrete',CAP,'dlr')
    if lod:return
    for y in (-8.6,-5.8,-3.0,.2,3.4,6.0,8.9):m.box(xa-.1,xa,y-.25,y+.25,FOOT,2.2,'brick',BRICK2,'dr')
    for y0 in (-8.6,-6.2):                                       # dumpsters
        m.box(-24.3,-22.3,y0,y0+1.9,-.3,1.2,'metal_panel','#3f5146','d')
        m.box(-24.35,-22.25,y0-.05,y0+1.95,1.2,1.3,'metal','#2c3230','d')
    for y0 in (.2,1.9,3.6):                                      # condensers
        m.box(-23.8,-22.6,y0,y0+1.2,-.3,.85,'metal_panel',UNIT,'d')
        m.tube((-23.2,y0+.6,.85),(-23.2,y0+.6,.88),.42,n=10,slot='metal',color='#54595b')
    m.box(-24.0,-22.4,6.8,8.6,-.3,1.5,'metal_panel','#4f6152','d')

def walk(m,lod):
    top=.03                                                    # one slab: south walk, the widening and the east side
    pts=[(W0,-13.3),(4.6,-13.3),(6.2,-14.9),(17.0,-14.9),(18.2,-14.3),(21.9,-14.3),(21.9,N),(TE-.02,N),(TE-.02,TS+.02),
         (TW+.02,TS+.02),(TW+.02,S+.02),(W1,S+.02),(W1,SW+.02),(W0,SW+.02)]
    m.poly([(x,y,top) for x,y in pts],'concrete',CONC)
    for a,b in zip(pts[:7],pts[1:8]):
        m.poly([(a[0],a[1],FOOT),(b[0],b[1],FOOT),(b[0],b[1],top),(a[0],a[1],top)],'concrete','#8f8c83')
    m.poly([(W0,SW,FOOT),(W0,-13.3,FOOT),(W0,-13.3,top),(W0,SW,top)],'concrete','#8f8c83')
    if lod:return
    for k in range(4):                                           # bollards at the south-west
        x=-20.4+k*1.2
        m.tube((x,-12.6,top),(x,-12.6,.9),.08,n=8,slot='paint',color='#d6a81f')
        m.lathe([(.08,.9),(.06,.96),(.01,.99)],n=8,center=(x,-12.6),slot='paint',color='#d6a81f')
    for x in (8.3,12.0):                                        # posts beside the doors
        m.tube((x,-14.55,top),(x,-14.55,.95),.09,n=8,slot='paint',color=RED)
    for x in [-18+k*2.4 for k in range(10)]:m.box(x,x+.02,-13.25,-11.5,top,top+.003,'concrete','#86837b','d')
    # baskets, a litter bin and an ice chest by the door and on the walk
    m.lathe([(.24,top),(.27,.9),(.3,.95),(.15,1.05),(.02,1.05)],n=10,center=(14.2,-14.3),slot='metal',color='#3b3f41')
    m.box(-1.5,.3,-12.15,-11.55,top,1.5,'metal_panel','#dfe3e4','d')
    m.box(-1.4,.2,-12.18,-12.15,.25,1.35,'metal','#c3ccd2','b')
    sign(m,'ICE',-.6,-12.18,.65,.34,0,.008,'paint','#2457a0')

def draw(m,lod):
    walls(m,lod);roofs(m,lod);units(m,lod);canopy(m,lod);yard(m,lod);walk(m,lod)

def build(b,lod,m,pieces):
    f=Mesh();draw(f,lod);m.add(f,yaw=math.radians(-4.2))
