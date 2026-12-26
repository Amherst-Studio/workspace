"""Franklin Hampshire Juvenile Court, Russell Street (Route 9), Hadley (ma-109812_899687): the brick courthouse of about 2003.

FOUND: the Juvenile Court's Hadley building on Route 9, two storeys of red brick, facing south, a tall white portico on four
 supports, hipped roof and a white cupola (courthouses.co, Hampshire County, Hadley page, text and photographs; its sign reads
 "Franklin Hampshire Juvenile Court, Hadley, Massachusetts"; courtreference.com and Massachusetts court directories give the
 court at this spot; OpenStreetMap has the building at the same position). Record: 2003, two storeys, 1090 m2.
SEEN (photographs of the courthouses.co page): the south front from south-west, south and south-east; the west side in part; the
 south and east sides of the east wing. Sage-green shingle skirt roof, white frieze and downpipes, brick band course, small-paned
 windows with sage shutters and brick heads, white clapboard entrance bay with narrow side windows, two-floor glazing, green
 and gold sign, lanterns, paired square posts, louvred cupola with an eagle vane, the small hip canopy at the east door, two white
 bays with round-headed windows near the north end of the west side, black goose-neck lamp posts, a dark green screen north of
 the east end.
MEASURED (2015 public laser scan): skirt roof with eaves 8.1 m and slope .70 (portico .63), ridge 10.65 m, flat roof behind it
 falling from 10.5 m south to 9.7 m north, portico ridge about 10.8 m, cupola top, roof machines, both door canopies, the two
 walls of the north-east yard. Wall lines were set .45 m inside the measured eaves (up to 1.2 m east of the record outline).
INFERRED: window sizes and heights (from the photographs, within about .3 m), window places along the walls.
INVENTED: the whole north side (windows, back door, meters, machines), the lower floor of the west side behind a tree, the
 colours' exact values, vents, the yard's inside, the parking signs' places.
SEAT: 0; the ground is within .35 m of the floor. No street number is modelled.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_commercial_2003';IDS=['ma-109812_899687'];A=4.03;SEAT={'ma-109812_899687':0.}
BRK='#b37163';BRKD='#955a50';WHT='#dedfda';WHT2='#cbccc6';FR='#e4e4de';RF='#80957a';DECK='#d0d0ca'
SAGE='#9b996f';IRON='#24272a';GLD='#c8a64c';GRN='#2f4a3c';CONC='#aaa79e'
GL=('#2b3940','#37474f','#243238','#40535c')

UW,UE,VN,VS,VW,UI=-18.8,23.75,10.9,-4.95,-16.0,4.15      # brick faces
BU0,BU1,BV=-10.75,-3.25,-18.5                            # the white entrance bay
PF,PC=-21.15,-7.0                                        # front of the portico, its centre line
EW,EE,EN,ESE,ESW,EI=-19.25,24.2,11.35,-5.4,-16.5,4.6     # eaves
ZE,S,ZR=8.1,.70,10.65
FLAT=(0,-.035,10.05)

def bodies():
    k=dict(slot='roof_asphalt',color=RF,trim=WHT,thick=.2)
    W=(S,0,ZE-S*EW);E=(-S,0,ZE+S*EE);N=(0,-S,ZE+S*EN);So=(0,S,ZE-S*ESW);Se=(0,S,ZE-S*ESE);I=(-S,0,ZE+S*EI);B=1.2;d=(ZR-ZE)/S
    west=Body((EW,EW+d+1.1,ESW,EN),[W,So,N,(-B,0,ZR+B*(EW+d))],**k)
    south=Body((EW,EI,ESW,ESW+d+1.1),[So,W,I,(0,-B,ZR+B*(ESW+d))],**k)
    inner=Body((EI-d-1.1,EI,ESW,ESE+d+.9),[I,So,(B,0,ZR-B*(EI-d)),(0,-B,ZR+B*(ESE+d))],**k)
    wing=Body((EI-d-1.0,EE,ESE,ESE+d+1.1),[Se,E,(0,-B,ZR+B*(ESE+d)),(B,0,ZR-B*(EI-d))],**k)
    east=Body((EE-d-1.1,EE,ESE,EN),[E,Se,N,(B,0,ZR-B*(EE-d))],**k)
    north=Body((EW,EE,7.2,EN),[N,W,E,FLAT],**k)
    f=dict(slot='roof_membrane',color=DECK,trim=WHT,thick=.15)
    f1=Body((EW+d,EI-d,ESW+d,9.0),[FLAT],**f);f2=Body((EI-d,EE-d,ESE+d,9.0),[FLAT],**f)
    port=Body((PC-4.35,PC+4.35,PF-.35,-12.6),[(.63,0,ZE-.63*(PC-4.35)),(-.63,0,ZE+.63*(PC+4.35))],**k)
    for bd,off in ((south,-.012),(inner,-.024),(wing,-.013),(east,-.026),(north,-.038)):        # shared planes, a hair apart
        bd.planes=[(a,b,c+off) if (a,b)!=(0,FLAT[1]) else (a,b,c) for a,b,c in bd.planes]
    return [west,south,inner,wing,east,north,f1,f2,port],port

# ------------------------------------------------------------ pieces of the walls
def win(x,z0,z1,w=1.1,k=0):return shop(x,w,z0,z1,2,3,FR,glass=GL[k%4],depth=.14)

def shutter(f,o,w=.38):
    z0,z1=o['z0'],o['z1']
    for x in (o['x0']-.07-w,o['x1']+.07):
        bx(f,x,x+w,0,.035,z0,z1,SAGE,'wood','b')
        for z in (z0+.04,(z0+z1)/2-.04,z1-.12):bx(f,x+.04,x+w-.04,.035,.05,z,z+.08,shade(SAGE,1.12),'wood','b')
        z=z0+.17
        while z<z1-.18:
            if abs(z-(z0+z1)/2)>.09:q(f,x+.05,x+w-.05,z,z+.035,.037,shade(SAGE,.78),'wood')
            z+=.1

def brickhead(f,o,shut=True):
    """Upright bricks over a window, a brick sill under it, its white frame and shutters."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];n=max(3,int((x1-x0+.1)/.115))
    for i in range(n):
        x=x0-.05+(x1-x0+.1)*i/n;q(f,x+.008,x+(x1-x0+.1)/n-.008,z1+.07,z1+.31,.014+.002*(i%2),shade(BRKD,1.0 if i%3 else .9),'brick')
    bx(f,x0-.08,x1+.08,0,.07,z0-.12,z0,BRKD,'brick','b')
    for a,b,c,d in ((x0-.06,x0,z0,z1),(x1,x1+.06,z0,z1),(x0-.06,x1+.06,z1,z1+.065)):bx(f,a,b,0,.028,c,d,FR,'wood','b')
    if shut:shutter(f,o)

def frieze(f,L,z=7.55):
    a,b=f.ends;a+=.003;b-=.003
    for p,r in f.top:
        x0,x1=max(a,p[0]),min(b,r[0])
        if x1-x0<.01:continue
        h=lambda x:p[1]+(r[1]-p[1])*(x-p[0])/(r[0]-p[0])-.03
        f.poly([(x0,-.035,z),(x1,-.035,z),(x1,-.035,max(z,h(x1))),(x0,-.035,max(z,h(x0)))],'wood',WHT)
    bx(f,a,b,0,.075,z-.04,z+.07,WHT,'wood','b');bx(f,a,b,0,.055,z+.3,z+.36,WHT2,'wood','b')

def pipe(f,x,z1=7.85):
    z0=f.g(x,.15)+.15
    f.tube((x,-.09,z0),(x,-.09,z1),.05,n=6,slot='metal',color=WHT,caps=False);bx(f,x-.055,x+.055,.04,.36,z0-.07,z0+.03,WHT,'metal','')
    bx(f,x-.11,x+.11,.04,.2,z1-.06,z1+.12,WHT,'metal','b')
    for z in (2.2,4.9):bx(f,x-.07,x+.07,0,.15,z,z+.04,WHT2,'metal','b')

def lantern(f,x,z,d=.34):
    bx(f,x-.09,x+.09,0,.04,z-.42,z-.12,IRON,'metal','b');f.tube((x,-.02,z-.3),(x,-d,z-.2),.025,n=5,slot='metal',color=IRON,caps=False)
    f.lathe([(.04,z-.22),(.11,z-.14),(.18,z+.22),(.21,z+.25),(.08,z+.34),(.04,z+.4),(0,z+.44)],6,(x,-d),'metal',IRON,False)
    f.lathe([(.115,z-.13),(.175,z+.21)],6,(x,-d),'lit_glass','#d8cf9a',False)
    for i in range(6):
        t=math.pi*i/3;c,s=math.cos(t),math.sin(t);f.tube((x+.118*c,-d+.118*s,z-.14),(x+.185*c,-d+.185*s,z+.22),.012,n=4,slot='metal',color=IRON,caps=False)

def boards(f,ops,x0,x1,z0,z1,d=.03):
    """White clapboard panel on a brick wall, left out at the openings."""
    cuts=sorted({x0,x1,*[o[k] for o in ops for k in('x0','x1') if x0<o[k]<x1]})
    for a,b in zip(cuts,cuts[1:]):
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            if o['z0']>z:q(f,a,b,z,o['z0'],d,WHT,'clapboard')
            z=o['z1']
        q(f,a,b,z,z1,d,WHT,'clapboard')
    for x in (x0,x1-.11):bx(f,x,x+.11,0,d+.03,z0,z1,WHT,'wood','bd')

def plate(f,x,z,w=.24,h=.34,color='#dfdfd8'):bx(f,x-w/2,x+w/2,0,.03,z,z+h,color,'metal','b')

def sign_board(f,x,lod):
    d=.1
    bx(f,x-1.12,x+1.12,.02,d,3.32,4.22,GRN,'wood','b')
    P=[(x-.5,4.22),(x+.5,4.22),(x+.42,4.34),(x+.18,4.46),(x-.18,4.46),(x-.42,4.34)]
    f.poly([(a,-d,z) for a,z in P],'wood',GRN);f.poly([(a,-.02,z) for a,z in P[::-1]],'wood',GRN)
    for (a,z),(b,w) in zip(P[1:],P[2:]+P[:1]):f.poly([(a,-d,z),(a,-.02,z),(b,-.02,w),(b,-d,w)],'wood',GLD)
    for a,b,c,e in ((x-1.07,x+1.07,3.36,3.385),(x-1.07,x+1.07,4.155,4.18),(x-1.07,x-1.045,3.385,4.155),(x+1.045,x+1.07,3.385,4.155)):q(f,a,b,c,e,d+.004,GLD,'paint')
    if lod:return
    o=[(x+.17*math.cos(math.pi*i/6),4.24+.17*math.sin(math.pi*i/6)) for i in range(12)]
    f.poly([(a,-d-.006,z) for a,z in o],'paint','#d5d2c2')
    def t(s,c,z,h,color=GLD):letters(f,s,c,-d-.004,z,h,0,.008,'paint',color,'serif',lod)
    t('FRANKLIN',x-.62,3.98,.095);t('HAMPSHIRE',x+.62,3.98,.095);t('JUVENILE COURT',x,3.69,.165);t('HADLEY MASSACHUSETTS',x,3.46,.085)

# ------------------------------------------------------------ free standing parts
def canopy(m,wall,out,v0,v1,lod):
    """Small hipped hood over a side door: wall is the brick face, out +1 (east) or -1 (west)."""
    u=wall+out*1.95;vc=(v0+v1)/2;z=2.65;zt=3.5
    a,b=(u,v0,z),(u,v1,z);c,d=(wall,v1,z),(wall,v0,z);p,r=(wall,vc-.45,zt),(wall,vc+.45,zt)
    for P in ([a,b,r,p],[d,a,p],[b,c,r]):
        m.poly(P if out>0 else P[::-1],'roof_asphalt',RF)
    for s,e in ((d,a),(a,b),(b,c)):
        P=[(s[0],s[1],z-.18),(e[0],e[1],z-.18),e,s];m.poly(P if out>0 else P[::-1],'wood',WHT)
    P=[(a[0],a[1],z-.18),(d[0],d[1],z-.18),(c[0],c[1],z-.18),(b[0],b[1],z-.18)];m.poly(P if out>0 else P[::-1],'wood',WHT2)
    for v in (v0+.22,v1-.22):
        x=u-out*.18;m.box(x-.08,x+.08,v-.08,v+.08,-.35,z-.18,'wood',WHT,'du')
        if not lod:m.box(x-.11,x+.11,v-.11,v+.11,-.35,.18,'wood',WHT,'d')
    x0,x1=sorted((wall,u+out*.2));m.box(x0,x1,v0-.1,v1+.1,-.5,.015,'concrete',CONC,'d')

def post(m,u,v,lod):
    m.box(u-.14,u+.14,v-.14,v+.14,-.1,7.16,'wood',WHT,'du')
    if lod:return
    m.box(u-.18,u+.18,v-.18,v+.18,-.05,.75,'wood',WHT,'d')
    for z in (.75,1.02,6.55):m.box(u-.168,u+.168,v-.168,v+.168,z,z+.07,'wood',WHT2,'')
    m.box(u-.18,u+.18,v-.18,v+.18,6.98,7.149,'wood',WHT,'')

def portico(m,lod,port):
    for u in (BU0+.16,BU1-.16):
        for v in (PF+.18,PF+.56):post(m,u,v,lod)
    m.box(BU0-.03,BU1+.03,PF,PF+.4,7.16,8.12,'wood',WHT,'')
    for u0,u1 in ((BU0-.02,BU0+.3),(BU1-.3,BU1+.02)):m.box(u0,u1,PF+.4,BV,7.16,port.z(u0 if u0<PC else u1,PF)-.04,'wood',WHT,'')
    m.poly([(BU0+.3,PF+.4,7.3),(BU0+.3,BV,7.3),(BU1-.3,BV,7.3),(BU1-.3,PF+.4,7.3)],'wood',WHT2)
    if not lod:
        m.box(BU0-.09,BU1+.09,PF-.07,PF,7.95,8.13,'wood',WHT,'');m.box(BU0-.05,BU1+.05,PF-.03,PF,7.5,7.57,'wood',WHT2,'')
    # the white boarded gable
    u0,u1=BU0-.25,BU1+.25;zr=lambda u:port.z(u,PF)-.17
    P=[(u0,PF,8.12),(u1,PF,8.12),(u1,PF,zr(u1)),(PC,PF,zr(PC)),(u0,PF,zr(u0))]
    m.poly(P,'clapboard',WHT);m.poly([(a,b+.1,c) for a,b,c in P[::-1]],'wood',WHT2)
    if not lod:
        for a,b in ((PC-4.3,PC),(PC,PC+4.3)):
            za,zb=port.z(a,PF)-.02,port.z(b,PF)-.02
            Q=[(a,PF-.06,za-.3),(b,PF-.06,zb-.3),(b,PF-.06,zb-.14),(a,PF-.06,za-.14)];m.poly(Q,'wood',WHT)
            m.poly([(a,PF,za-.3),(b,PF,zb-.3),(b,PF-.06,zb-.3),(a,PF-.06,za-.3)],'wood',WHT2)
    # walk and floor
    m.box(BU0-1.0,BU1+1.0,PF-.7,BV,-.75,.012,'concrete',CONC,'d')
    if lod:return
    # hanging lantern
    v=(PF+BV)/2;m.tube((PC,v,7.3),(PC,v,6.2),.012,n=4,slot='metal',color=IRON,caps=False)
    m.lathe([(0,5.5),(.1,5.58),(.15,5.64),(.22,6.05),(.25,6.09),(.06,6.2),(0,6.24)],6,(PC,v),'metal',IRON,False)
    m.lathe([(.158,5.66),(.222,6.03)],6,(PC,v),'lit_glass','#d8cf9a',False)

def cupola_(m,lod):
    u,v=PC-.05,-17.4
    def box_(h,z0,z1,color=WHT,skip='d'):m.box(u-h,u+h,v-h,v+h,z0,z1,'wood',color,skip)
    box_(.78,10.2,11.3);box_(.9,11.3,11.45,WHT,'');box_(.66,11.45,12.6)
    box_(.8,12.6,12.72,WHT,'')
    e=.84;P=[(u-e,v-e,12.72),(u+e,v-e,12.72),(u+e,v+e,12.72),(u-e,v+e,12.72)];top=(u,v,13.3)
    for i in range(4):m.poly([P[i],P[(i+1)%4],top],'roof_seam','#4c5254')
    m.tube((u,v,13.2),(u,v,14.25),.025,n=5,slot='metal',color=IRON,caps=False)
    if lod:return
    for a,b in (((u-.66,v-.66),(u+.66,v-.66)),((u+.66,v-.66),(u+.66,v+.66)),((u+.66,v+.66),(u-.66,v+.66)),((u-.66,v+.66),(u-.66,v-.66))):
        def fn(f,L):
            q(f,.16,L-.16,11.62,12.45,.006,'#9da09c','wood')
            for i in range(7):
                z=11.65+i*.115;f.poly([(.17,-.008,z+.07),(L-.17,-.008,z+.07),(L-.17,-.04,z),(.17,-.04,z)][::-1],'wood',WHT)
            for x in (.1,L-.16):bx(f,x,x+.06,0,.045,11.56,12.51,WHT,'wood','b')
        face(m,a,b,fn)
    m.lathe([(0,13.42),(.09,13.5),(0,13.58)],6,(u,v),'metal','#6b6347',False)
    for du,dv in ((.34,0),(0,.34)):
        for s in (1,-1):m.tube((u,v,13.72),(u+du*s,v+dv*s,13.72),.012,n=4,slot='metal',color=IRON,caps=False)
    m.tube((u-.5,v,13.93),(u+.45,v,13.93),.022,n=4,slot='metal',color=IRON,caps=False)
    for s in (1,-1):        # the eagle, both faces
        for Q in ([(-.16,14.12),(.14,14.1),(.2,14.24),(-.1,14.22)],[(-.02,14.2),(.16,14.22),(.42,14.55),(.2,14.5)],[(.14,14.1),(.3,14.2),(.3,14.3),(.2,14.24)],[(-.16,14.12),(-.1,14.22),(-.34,14.14)]):
            P=[(u+a,v-.006*s,z) for a,z in Q];m.poly(P if s>0 else P[::-1],'metal','#3b3a30')

def lamppost(m,u,v,du,lod):
    m.tube((u,v,-.3),(u,v,.45),.2,n=8,slot='concrete',color='#b4b0a6');m.tube((u,v,.45),(u,v,4.9),.075,.055,8,'metal',IRON,caps=False)
    if lod:return
    P=[(u+du*(.45-.45*math.cos(math.pi*i/8)),v,4.9+.42*math.sin(math.pi*i/8)) for i in range(9)]
    for a,b in zip(P,P[1:]):m.tube(a,b,.045,n=5,slot='metal',color=IRON,caps=False)
    x=P[-1][0];m.tube((x,v,4.9),(x,v,4.7),.04,n=5,slot='metal',color=IRON,caps=False)
    m.lathe([(.26,4.3),(.24,4.38),(.12,4.62),(.05,4.72),(0,4.74)],8,(x,v),'metal',IRON,False)
    m.lathe([(0,4.22),(.14,4.3),(.25,4.31)],8,(x,v),'lit_glass','#d8cf9a',False)

def parksign(m,u,v,color='#2d5a9c'):
    m.tube((u,v,-.35),(u,v,1.55),.028,n=5,slot='metal',color='#77807c',caps=False)
    m.box(u-.16,u+.16,v-.045,v-.03,1.55,2.0,'paint',color,'');m.box(u-.1,u+.1,v-.052,v-.046,1.67,1.88,'paint','#dfe3e6','')

def yard(m,lod):
    """The screened yard north of the east end."""
    col='#3d5a4b'
    for u in (13.5,22.9):
        m.box(u-.05,u+.05,VN,19.55,-.3,2.9,'wood',col,'d')
        if lod:continue
        k=4
        for i in range(k+1):
            v=VN+.12+(19.6-VN-.2)*i/k;m.box(u-.11,u+.11,v-.08,v+.08,-.4,3.02,'wood',shade(col,.85),'d')
        for z in (.35,2.55):
            for s in (-1,1):
                a,b=sorted((u+s*.05,u+s*.09));m.box(a,b,VN+.2,19.55,z,z+.1,'wood',shade(col,.9),'')
    m.box(13.55,22.85,VN,19.7,-.5,.027,'concrete','#8d8c86','d')
    if lod:return
    for u0,c in ((14.3,'#3f5d49'),(16.6,'#3f5d49')):
        m.box(u0,u0+1.8,17.5,18.9,.02,1.35,'metal_panel',c,'d');m.box(u0-.05,u0+1.85,17.45,18.95,1.35,1.43,'metal',IRON,'')

def units(m,lod):
    zf=lambda v:10.05-.035*v
    for u,v,w,d,h in ((-5.4,-5.6,3.2,1.6,1.45),(-5.3,-3.0,2.8,1.5,1.5),(-5.4,.9,3.6,1.8,1.4),(-9.4,-7.2,1.0,1.0,1.2),(.8,2.2,1.9,1.1,.95),
            (4.4,3.6,2.0,1.6,1.3),(11.2,3.8,2.6,1.4,1.35),(-13.8,6.8,1.8,1.6,.75),(-2.2,7.2,1.6,1.4,1.15)):
        z=zf(v)
        for du in (-.35,.35):m.box(u+du*w-.08,u+du*w+.08,v-d/2,v+d/2,z-.1,z+.2,'metal','#6d7072','d')
        m.box(u-w/2,u+w/2,v-d/2,v+d/2,z+.2,z+h,'metal_panel','#b9bbb4','d')
        if lod:continue
        m.tube((u-w*.2,v,z+h),(u-w*.2,v,z+h+.08),min(.45,d*.36),n=10,slot='metal',color='#585d5e')
        m.box(u+w*.1,u+w*.45,v-d/2-.02,v-d/2,z+.35,z+h-.15,'metal','#6a6f70','')
    if lod:return
    for u,v in ((-11.5,-7.9),(-9.8,2.0),(7.5,5.0),(16.5,4.2),(-2.0,-9.5),(-12.0,-2.0)):
        m.tube((u,v,zf(v)-.1),(u,v,zf(v)+.45),.09,n=7,slot='metal',color='#8b9092')

# ------------------------------------------------------------ the model
def draw(m,b,lod,pieces):
    g=ground(IDS[0],uv(b['ring'],A),0.)
    B,port=bodies()
    def Z(name,u0,u1,v0,v1,bod,**o):
        return dict(name=name,poly=shp.geometry.polygon.orient(box(u0,v0,u1,v1)),deck=0,top=.4,roof=True,o=dict(bodies=bod,**o))
    west,south,inner,wing,east,north,f1,f2,_=B
    zones=[Z('west',UW,UI,VW,VN,[west,south,inner,wing,north,f1,f2,port]),Z('east',UI,UE,VS,VN,[inner,wing,east,north,f2]),
        Z('bay',BU0,BU1,BV,VW,[port,south]),Z('porch',BU0,BU1,PF-.35,BV,[port],open=True)]
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];dec={}
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda c,w=1.1:lo+w/2+.1<c<hi-w/2-.1
        def row(cs,floors=((1.0,2.75),(4.95,6.75)),w=1.1):
            return [win(X(c),z0,z1,w,i+j) for i,c in enumerate(cs) if inside(c,w) for j,(z0,z1) in enumerate(floors)]
        UP=((4.95,6.75),);LOW=((1.0,2.75),)
        wins=[];extra=[]
        if n=='bay':
            if s=='S':
                c=X(PC)
                extra=[dict(door(c,.02,1.05,2.15,FR,FR,True,nostep=True),set='door')]
                extra+=[shop(c+t,w,.1,2.17,n_,6,FR,glass=GL[0],depth=.14) for t,w,n_ in ((-1.2,1.05,2),(1.2,1.05,2))]
                extra+=[shop(c,1.05,2.27,2.95,2,1,FR,glass=GL[1],depth=.14)]+[shop(c+t,1.05,2.27,2.95,2,1,FR,glass=GL[1],depth=.14) for t in (-1.2,1.2)]
                extra+=[shop(c+t,1.1,4.75,6.95,2,4,FR,glass=GL[(i+1)%4],depth=.14) for i,t in enumerate((-1.18,0,1.18))]
            elif s in 'EW':extra=[shop(X(-17.3),.55,z0,z1,1,4,FR,glass=GL[2],depth=.1) for z0,z1 in ((1.0,2.95),(4.65,6.65))]
        elif n=='west':
            if s=='S':wins=row([-13.1]) if lo<-12 else row([-1.3])
            elif s=='E' and lo<-10:wins=row([-12.9,-8.2],UP)
            elif s=='W' and L>5:
                extra=[dict(shop(X(c),1.15,4.9,7.05,1,3,FR,glass=GL[1],depth=.14),set='arch') for c in (1.4,5.5)]
                extra+=[win(X(c),1.0,2.75,1.1,1) for c in (1.4,5.5)]
                wins=row([-13.6,-4.4],LOW)
                extra+=[dict(door(X(-9.5),.02,1.0,2.12,WHT,FR,False,nostep=True),set='side')]
            elif s=='N':
                wins=row([-16.2,-12.4,-8.6,-4.8,-1.0,2.8,6.6,10.4])
        elif n=='east':
            if s=='S':wins=row([6.6,10.2,13.8,17.4,21.0])
            elif s=='E' and L>5:
                wins=row([1.2,4.2],UP)+row([8.6],LOW)
                extra=[dict(door(X(2.2),.02,1.0,2.12,WHT,FR,False,nostep=True),set='side')]
            elif s=='N':
                wins=row([6.6,10.4],((4.95,6.75),(1.0,2.75)))+row([14.6,18.0,21.4],UP)
                if inside(17.0):extra=[dict(door(X(16.4),.02,1.0,2.12,'#7d8380',FR,False,nostep=True),set='side')]
        o=[w for w in wins+extra if w['x0']>.1 and w['x1']<L-.1]
        def dress(f,L,o):
            if n=='bay':
                if lod:
                    if s=='S':sign_board(f,X(PC),lod)
                    return
                frieze(f,L) if s in 'EW' else None
                corner_boards(f,0,7.5,WHT,.17,.035)
                if s=='S':
                    c=X(PC);sign_board(f,c,lod)
                    for t in (-2.25,2.25):lantern(f,c+t,2.55)
                    for p,r,z0,z1 in ((c-1.85,c+1.85,2.95,3.1),(c-1.85,c+1.85,6.95,7.1),(c-1.85,c+1.85,4.6,4.75)):bx(f,p,r,0,.05,z0,z1,WHT,'wood','b')
                    for x in (c-1.83,c-.64,c+.56,c+1.75):bx(f,x,x+.08,0,.045,.02,2.95,WHT,'wood','bd')
                    for w in o:
                        if w.get('set')=='door':
                            for a,b_,c0,c1 in ((w['x0'],w['x1'],.02,.95),(w['x0'],w['x0']+.12,.95,2.17),(w['x1']-.12,w['x1'],.95,2.17),(w['x0']+.12,w['x1']-.12,1.95,2.17)):
                                q(f,a,b_,c0,c1,-.11,WHT,'wood')
                            for a in (w['x0']+.17,w['x0']+.58):bx(f,a,a+.3,-.11,-.095,.2,.78,WHT2,'wood','b')
                            bx(f,w['x1']-.11,w['x1']-.05,-.11,-.04,.98,1.12,'#8d8f88','metal','b')
                    plate(f,c+2.9,1.2,.16,.2,'#8f2b24')
                else:
                    for w in o:casing(f,w,WHT,.09,.03)
                return
            if lod:
                q(f,f.ends[0],f.ends[1],7.55,8.35,.02,WHT,'wood');return
            a,b_=f.ends
            frieze(f,L)
            band(f,o,4.65,4.82,BRKD,.035,'brick',a,b_)
            band(f,o,.0,.12,'#8a8780',.02,'concrete',a,b_);band(f,o,.72,.88,BRKD,.022,'brick',a,b_)
            splash(f,o,BRK,'brick',.22,.008)
            for w in o:
                kind=w.get('set')
                if kind=='arch':continue
                if kind=='side':
                    brickhead(f,w,False);bx(f,w['x1']-.14,w['x1']-.08,-.14,-.04,.95,1.1,'#8d8f88','metal','b');continue
                brickhead(f,w,not(s=='W' and any(abs((w['x0']+w['x1'])/2-X(c))<.1 for c in (1.4,5.5))))
            has=lambda c,w=.3:lo+w<c<hi-w
            if s=='W' and n=='west' and L>5:
                for c in (1.4,5.5):
                    ab=[w for w in o if abs((w['x0']+w['x1'])/2-X(c))<.1];boards(f,ab,X(c)-1.0,X(c)+1.0,.12,7.5)
                    for w in ab:
                        if w.get('set')=='arch':rounded(f,w,WHT,'clapboard',WHT2,6)
                bx(f,X(10.85),X(8.0),0,.28,f.g(X(9.4))-.3,7.5,BRK,'brick','bd')
                pipe(f,X(-15.75));pipe(f,X(-.9));pipe(f,X(7.75))
                lantern(f,X(-8.55),2.3,.22)
            if n=='west' and s=='S':
                if lo<-12:pipe(f,.22);plate(f,X(-16.6),2.6,.12,.14,'#c9cac4')
                else:pipe(f,L-.2)
            if n=='west' and s=='E' and lo<-10:
                pipe(f,.2);pipe(f,L-.16);bx(f,X(-10.6),X(-10.0),0,.3,.25,.75,'#b7b9b3','metal','b');streaks(f,X(-11.5),X(-9.6),4.5,BRK,'brick',4,2)
            if n=='east' and s=='S':
                pipe(f,X(15.6));pipe(f,L-.35);streaks(f,X(7.6),X(9.4),4.5,BRK,'brick',8,2)
            if n=='east' and s=='E' and L>5:
                pipe(f,.3);pipe(f,L-.25)
                for c in (-2.6,9.9):
                    if has(c):bx(f,X(c)-.07,X(c)+.07,0,.28,3.35,3.47,'#d9dad4','metal','b')
                for c in (-4.0,-2.2,.0,4.6,6.4,10.0):
                    if has(c):plate(f,X(c),1.15)
                lantern(f,X(3.35),2.25,.2)
            if s=='N':
                for x in ([-18.4,3.6] if n=='west' else [4.6,12.7,23.3]):
                    if has(x,.1):pipe(f,X(x))
                if n=='west':
                    if has(-14.3):meter(f,X(-14.3),n=3)
                    for c in (.9,-2.9):
                        if has(c,.6):
                            x=X(c);z=f.g(x,.8);bx(f,x-.5,x+.5,.4,1.3,z-.5,z+.06,'#9d9a92','concrete','b');bx(f,x-.4,x+.4,.45,1.25,z+.06,z+.86,'#a9aca8','metal_panel','')
                            f.tube((x,-.85,z+.86),(x,-.85,z+.9),.3,n=10,slot='metal',color='#5f6362');bx(f,x+.05,x+.11,0,.45,z+.3,z+.36,'#d5d3ca','metal','')
                else:
                    if has(8.5):gas(f,X(8.5))
                    pk=[w for w in o if w.get('set')=='side']
                    for w in pk:pack(f,(w['x0']+w['x1'])/2,2.55)
                    streaks(f,X(19.0),X(20.6),4.5,BRK,'brick',12,2)
        return dict(color=WHT if n=='bay' else BRK,slot='clapboard' if n=='bay' else 'brick',ops=o,extra=dress)
    stand(m,zones,lod,-.8,look,cope=WHT,g=g)
    portico(m,lod,port);cupola_(m,lod);units(m,lod);yard(m,lod)
    canopy(m,UE,1,.45,3.95,lod);canopy(m,UW,-1,-11.2,-7.8,lod)
    lamppost(m,-22.2,-2.6,.8,lod);lamppost(m,9.5,-11.6,.8,lod)
    if lod:return
    # gutters at the eaves
    def gut(u0,u1,v0,v1):m.box(u0,u1,v0,v1,ZE-.19,ZE-.02,'metal',WHT,'')
    gut(EW-.09,EW-.004,ESW,EN);gut(EE+.004,EE+.09,ESE,EN);gut(EW,EE,EN+.004,EN+.09)
    gut(EI,EE,ESE-.09,ESE-.004);gut(EI+.004,EI+.09,ESW,ESE-.1);gut(EW,PC-4.36,ESW-.09,ESW-.004);gut(PC+4.36,EI,ESW-.09,ESW-.004)
    # beds along the fronts, parking signs, a hoop, the litter bin by the door
    for u0,u1,v0,v1 in ((-18.6,-11.6,-17.3,-16.02),(-2.4,4.0,-17.2,-16.02),(6.0,21.5,-7.0,-4.97)):
        m.box(u0,u1,v0,v1,-.6,-.014,'concrete','#5c4a39','d')
    for u in (7.4,11.6,16.4):parksign(m,u,-7.35)
    for u in (20.0,20.8):m.tube((u,-7.4,-.3),(u,-7.4,.8),.03,n=5,slot='metal',color=IRON,caps=False)
    m.tube((20.0,-7.4,.8),(20.8,-7.4,.8),.03,n=5,slot='metal',color=IRON,caps=False)
    m.box(-10.35,-9.75,-19.1,-18.55,-.3,.95,'concrete','#9b8a6c','d');m.box(-10.4,-9.7,-19.15,-18.53,.95,1.06,'metal','#5e564a','')

draw.angle=A
build=turned(draw)
