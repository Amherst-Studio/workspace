"""Pet Hotel Hadley, Russell Street (Route 9), Hadley (ma-110479_899626): the beige dog and cat boarding house of 2012.

The record says "Medical Office Buildings"; the building at this spot is a pet boarding and daycare house.
FOUND: pethotelhadley.com (home, contact and questions pages; its photographs of the front, straight on and from north-east);
 OpenStreetMap has the outline of this building under the name Pet Hotel Hadley.
SEEN (those photographs): beige lap siding with white corner boards, water table and frames; grey-tan shingles; the drive-through
 porch with two tapered white posts on stacked stone, its gable with a dark sign "Pet Hotel HADLEY" under two white barn lamps, a
 hanging bone, a clearance board; glass double door with transom between two narrow windows; two paired windows each side with
 small panes above; black lanterns; white cupola with a dog weathervane; two bent steel ducts and pipes on the east roof; the
 north-east corner with meters, air unit, downpipes, a small yellow hydrant; flower pots with flags. Aerials of 2021 and 2025:
 fenced run along the south, air units at the south-east, walks, parking.
MEASURED (2015 public laser scan): main roof (ridge 8.6, slopes .50), front part (side slopes .38, front slope .51), the two low
 ends (ridge 7.3, slope .50), porch gable (ridge 5.9, slope .505).
INFERRED: wall lines, window and door sizes (photographs, within about .3 m), places of the roof pipes.
INVENTED: all openings of the west, east-end and south walls, the two side doors, details of the fenced run, back meters.
SEAT: 0; the ground is within .35 m of the floor. No street number is modelled.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_medical';IDS=['ma-110479_899626'];A=4.23;SEAT={'ma-110479_899626':0.}
SID='#c5c0ae';WHT='#e6e5de';WH2='#d2d1ca';RF='#979080';CONC='#a7a49b';IRON='#222427';STONE_='#6f665c';STEEL='#b7bcbe';NAVY='#1b2338'
GL=('#26333a','#324048','#202d33','#394850')

W0,E0,VS,VN=-12.05,12.5,-12.2,10.2          # core walls
WW,EE,VW,VE=-14.95,15.15,1.2,.55            # low ends and their north walls
PC=.35;PV=18.72                             # porch: centre line, gable face

def bodies():
    k=dict(slot='roof_asphalt',color=RF,trim=WHT,thick=.2)
    main=Body((W0-.4,E0+.3,VS-.45,3.6),[(0,.5,11.35),(0,-.5,5.85)],**k)
    front=Body((W0-.4,E0+.45,-5.5,10.75),[(.38,0,8.53),(-.38,0,8.73),(0,-.51,9.2)],**k)
    west=Body((WW-.3,W0+.05,VS-.3,VW+.45),[(0,.5,10.05),(0,-.5,4.45)],**k)
    east=Body((E0-.05,EE+.3,VS-.45,VE+.7),[(0,.5,10.05),(0,-.5,4.45)],**k)
    porch=Body((PC-4.5,PC+4.5,6.0,19.12),[(.505,0,5.9-.505*PC),(-.505,0,5.9+.505*PC)],**k)
    return main,front,west,east,porch

# ------------------------------------------------------------ openings and wall pieces
def twin(x,w=1.9,z0=.75,z1=2.78,i=0):return dict(shop(x,w,z0,z1,0,0,WHT,glass=GL[i%4],depth=.12),set='twin')
def one(x,w=.92,z0=.75,z1=2.78,i=0):return dict(shop(x,w,z0,z1,0,0,WHT,glass=GL[i%4],depth=.12),set='one')

def lites(f,o):
    """Sashes, the rail under the small top panes and the glazing bars."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];n=2 if o['set']=='twin' else 1;w=(x1-x0)/n;zt=z1-.52;zm=(z0+zt)/2
    for i in range(n):
        a,b=x0+w*i,x0+w*(i+1)
        for p,r,c,d in ((a,a+.05,z0,z1),(b-.05,b,z0,z1),(a+.05,b-.05,z0,z0+.06),(a+.05,b-.05,z1-.05,z1),(a+.05,b-.05,zt-.05,zt+.05),(a+.05,b-.05,zm-.025,zm+.025)):q(f,p,r,c,d,-.075,WHT,'wood')
        for j in (1,2):
            x=a+w*j/3;q(f,x-.012,x+.012,zt+.05,z1-.05,-.085,WHT,'wood');q(f,x-.008,x+.008,z0+.06,zt-.05,-.095,WH2,'wood')
        for z in ((z0+zm)/2,(zm+zt)/2):q(f,a+.05,b-.05,z-.008,z+.008,-.092,WH2,'wood')
    if n==2:bx(f,(x0+x1)/2-.055,(x0+x1)/2+.055,-.1,.02,z0,z1,WHT,'wood','bud')

def lantern(f,x,z=2.45):
    bx(f,x-.09,x+.09,0,.03,z-.18,z+.2,IRON,'metal','b')
    bx(f,x-.11,x+.11,.04,.24,z-.14,z+.15,'#e9e3c8','lit_glass','')
    for a in (x-.125,x+.105):
        for d in (.035,.225):bx(f,a,a+.02,d,d+.02,z-.16,z+.17,IRON,'metal','ud')
    bx(f,x-.15,x+.15,.02,.28,z+.17,z+.23,IRON,'metal','');bx(f,x-.13,x+.13,.03,.26,z-.2,z-.15,IRON,'metal','')

def pipe(f,x,z1=None):
    z1=at(f.top,x)-.28 if z1 is None else z1;z0=f.g(x,.15)+.12
    bx(f,x-.055,x+.055,.035,.11,z0,z1,WHT,'metal','d');bx(f,x-.055,x+.055,.035,.36,z0-.08,z0,WHT,'metal','')
    bx(f,x-.065,x+.065,.02,.2,z1,z1+.13,WHT,'metal','')

def door2(f,o):
    """White glazed pair: stiles, rails, meeting stile, push handles and the transom above."""
    a,b,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];c=(a+b)/2
    for p,r,u,v in ((a,a+.11,z0,z1),(b-.11,b,z0,z1),(c-.1,c+.1,z0,z1),(a+.11,c-.1,z0,z0+.24),(c+.1,b-.11,z0,z0+.24),(a+.11,c-.1,z1-.11,z1),(c+.1,b-.11,z1-.11,z1)):q(f,p,r,u,v,-.15,WHT,'metal')
    q(f,c-.006,c+.006,z0,z1,-.148,'#8b8d88','metal')
    for p,r in ((a+.11,c-.1),(c+.1,b-.11)):q(f,p,r,z0+.24,z1-.11,-.165,'#2b383f','glass')
    for x in (c-.17,c+.1):bx(f,x,x+.07,-.15,-.09,.92,1.28,'#9a9d9c','metal','b')

def side_door(f,o):
    bx(f,o['x1']-.16,o['x1']-.08,-.14,-.05,.98,1.08,'#8d8f88','metal','b')

def plate(f,x,z,w=.3,h=.4,color='#b9bcb8',d=.12):bx(f,x-w/2,x+w/2,0,d,z,z+h,color,'metal','b')

# ------------------------------------------------------------ porch
def taper(m,u,v,z0,z1,a,b,color,slot):
    P=[(u-a,v-a,z0),(u+a,v-a,z0),(u+a,v+a,z0),(u-a,v+a,z0)];Q=[(u-b,v-b,z1),(u+b,v-b,z1),(u+b,v+b,z1),(u-b,v+b,z1)]
    for i in range(4):j=(i+1)%4;m.poly([P[i],P[j],Q[j],Q[i]],slot,color)

def stonepier(m,u,v,lod):
    h=.66
    if lod:m.box(u-h,u+h,v-h,v+h,-.45,1.12,'stone',STONE_,'d');return
    m.box(u-h+.035,u+h-.035,v-h+.035,v+h-.035,-.45,1.1,'stone','#4d463f','d')
    tones=('#7b7165','#625a51','#857a6c','#55504a','#6e6257')
    for row in range(10):
        z=-.05+row*.115
        for s,(a,b) in enumerate((((u-h,v-h),(u+h,v-h)),((u+h,v-h),(u+h,v+h)),((u+h,v+h),(u-h,v+h)),((u-h,v+h),(u-h,v-h)))):
            def fn(f,L,row=row,s=s):
                x=0;i=0
                while x<L-.02:
                    w=.22+.09*((row*7+i*5+s*3)%4);e=min(L,x+w)
                    if L-e<.12:e=L
                    d=.004+.01*((row+i*3+s)%3)
                    bx(f,x+.006,e-.006,-.04,d-.012*(s%2)*0,z,z+.105,tones[(row*3+i+s*2)%5],'stone','b');x=e;i+=1
            face(m,a,b,fn)
    m.box(u-h-.04,u+h+.04,v-h-.04,v+h+.04,1.1,1.2,'concrete','#b4b0a6','')

def boxlamp(m,u,v,z,axis,lod):
    """Lantern on a post face; axis: (du,dv) pointing away from the post."""
    du,dv=axis
    def fn(f,L):lantern(f,L/2,z)
    face(m,(u+dv*.3,v-du*.3),(u-dv*.3,v+du*.3),fn)

def porch_(m,porch,lod):
    zr=lambda u:porch.z(u,PV)
    u0,u1=PC-3.55,PC+3.55;bz0,bz1=3.32,3.78
    for u in (PC-2.85,PC+2.85):
        v=18.05
        stonepier(m,u,v,lod)
        taper(m,u,v,1.2,bz0,.55,.4,WHT,'wood')
        if lod:continue
        m.box(u-.59,u+.59,v-.59,v+.59,1.2,1.29,'wood',WHT,'d');taper(m,u,v,bz0-.12,bz0-.003,.45,.45,WH2,'wood')
    # beams and ceiling
    m.box(u0,u1,PV-.42,PV,bz0,bz1,'wood',WHT,'')
    for a,b in ((u0,u0+.32),(u1-.32,u1)):m.box(a,b,VN+.002,PV-.42,bz0+.004,bz1-.004,'wood',WHT,'')
    m.poly([(u0+.32,VN,bz1-.14),(u0+.32,PV-.42,bz1-.14),(u1-.32,PV-.42,bz1-.14),(u1-.32,VN,bz1-.14)],'wood',WH2)
    # gable: siding, its white frame and the returns at the eaves
    g0,g1=PC-3.55,PC+3.55
    P=[(g1,PV-.03,bz1),(g0,PV-.03,bz1),(g0,PV-.03,zr(g0)-.19),(PC,PV-.03,zr(PC)-.19),(g1,PV-.03,zr(g1)-.19)]
    m.poly(P,'clapboard',SID)
    m.poly([(x,y-.14,z) for x,y,z in P[::-1]],'wood',WH2)
    # sign
    s0,s1,z0,z1=PC-1.18,PC+1.18,3.93,4.98
    m.box(s0,s1,PV-.02,PV+.05,z0,z1,'wood',WHT,'')
    m.box(s0+.09,s1-.09,PV+.05,PV+.065,z0+.09,z1-.09,'paint',NAVY,'f')
    letters(m,'Pet Hotel',PC,PV+.068,4.46,.34,math.pi,.012,'paint','#f0efe8','serif',lod)
    letters(m,'HADLEY',PC,PV+.068,4.11,.22,math.pi,.012,'paint','#f0efe8','serif',lod)
    if lod:return
    # white boards under the rakes, eave returns and the trim over the beam
    for p,r in ((PC-4.45,PC),(PC,PC+4.45)):
        za,zb=zr(p)-.19,zr(r)-.19
        m.poly([(r,PV+.1,zb-.3),(p,PV+.1,za-.3),(p,PV+.1,za+.01),(r,PV+.1,zb+.01)],'wood',WHT)
        m.poly([(p,PV+.1,za-.3),(r,PV+.1,zb-.3),(r,PV-.03,zb-.3),(p,PV-.03,za-.3)],'wood',WH2)
    for s,u in ((-1,g0),(1,g1)):
        a,b=sorted((u-s*.02,u+s*.82));m.box(a,b,PV-.03,PV+.13,3.42,3.72,'wood',WHT,'')
    m.box(g0+.01,g1-.01,PV,PV+.14,bz1-.08,bz1+.07,'wood',WHT,'')
    # barn lamps over the sign
    for u in (PC-.62,PC+.62):
        pts=[(u,PV-.03,5.28),(u,PV+.12,5.45),(u,PV+.3,5.44),(u,PV+.36,5.31)]
        for a,b in zip(pts,pts[1:]):m.tube(a,b,.022,n=5,slot='metal',color=WHT,caps=False)
        m.lathe([(.17,5.14),(.15,5.2),(.07,5.29),(.04,5.34),(0,5.35)],10,(u,PV+.36),'metal',WHT,False)
        m.lathe([(0,5.155),(.165,5.145)],10,(u,PV+.36),'lit_glass','#e9e3c8',False)
    for u in (PC-2.85,PC+2.85):
        boxlamp(m,u,18.05+.47,2.5,(0,1),lod)
        s=1 if u<PC else -1;boxlamp(m,u+s*.47,18.05,2.5,(s,0),lod)
    # the hanging bone
    zb=2.98
    for u in (PC-.55,PC+.55):m.tube((u,18.5,zb+.05),(u,18.5,bz0+.03),.008,n=4,slot='metal',color=IRON,caps=False)
    m.box(PC-.6,PC+.6,18.47,18.53,zb-.1,zb+.1,'wood','#4a3526','lr')
    for u in (PC-.66,PC+.66):
        for dz,e in ((-.1,0),(.1,.005)):m.tube((u,18.462-e,zb+dz),(u,18.538+e,zb+dz),.13,n=10,slot='wood',color='#4a3526')
    # clearance board near the door
    for u in (PC-.6,PC+.6):m.tube((u,11.6,3.08),(u,11.6,bz1-.13),.008,n=4,slot='metal',color=IRON,caps=False)
    m.box(PC-.75,PC+.75,11.57,11.63,2.9,3.12,'wood','#cfc4ad','')
    letters(m,'CLEARANCE 10 FT',PC,11.632,2.95,.11,math.pi,.006,'paint','#4a3526','sans',lod)
    # ceiling lights
    for u in (PC-1.6,PC+1.6):
        for v in (12.6,15.0,17.2):m.box(u-.13,u+.13,v-.13,v+.13,bz1-.165,bz1-.141,'lit_glass','#e9e3c8','u')
    # flower pots with little flags
    for u in (PC-1.45,PC+1.5):
        m.lathe([(0,-.1),(.22,-.1),(.3,.4),(.33,.44),(.33,.5),(0,.47)],10,(u,18.15),'paint','#8a3f31',False)
        for du,dz in ((-.1,.0),(.1,.08)):
            x=u+du;m.tube((x,18.15,.45),(x,18.15,1.0+dz),.008,n=4,slot='metal',color='#c9c7bd',caps=False)
            for Q,c in ((((x,.82),(x+.26,.82),(x+.26,.98),(x,.98)),'#a83a34'),(((x,.9),(x+.12,.9),(x+.12,.98),(x,.98)),'#2b3a66')):
                off=.002 if c=='#2b3a66' else 0
                for s in (1,-1):
                    P=[(a,18.15+s*(.002+off),z+dz) for a,z in Q];m.poly(P if s<0 else P[::-1],'paint',c)

# ------------------------------------------------------------ roof things
def gooseneck(m,u,v,z,h,r,d,lod):
    zt=z+h;m.tube((u,v,z-.25),(u,v,zt),r,n=8 if lod else 10,slot='metal',color=STEEL,caps=False)
    if lod:return
    R=r*1.7;P=[(u+R-R*math.cos(math.pi*i/6),v,zt+R*math.sin(math.pi*i/6)) for i in range(7)]
    P=[(u+(x-u)*d,y,z_) for x,y,z_ in P]
    for a,b in zip(P,P[1:]):m.tube(a,b,r,n=10,slot='metal',color=STEEL,caps=False)
    for a in P[1:-1]:m.tube((a[0]-.001,a[1],a[2]),(a[0]+.001,a[1],a[2]),r*1.06,n=10,slot='metal',color='#6f7578',caps=False)
    x=P[-1][0];m.tube((x,v,zt),(x,v,zt-.16),r,r*1.12,10,'metal',STEEL,caps=False);m.tube((x,v,zt-.15),(x,v,zt-.14),r*1.05,n=10,slot='metal',color='#2d3133')

def roofthings(m,front,lod):
    zf=front.z
    for u,v,h in ((6.6,.8,1.5),(8.3,2.4,.8)):gooseneck(m,u,v,zf(u,v),h,.19,-1,lod)
    cupola(m,-.3,-5.5,8.25,10.0,1.05,WHT,'#4f4a45',lod,.6)
    u,v=-.3,-5.5
    m.tube((u,v,10.5),(u,v,11.3),.02,n=5,slot='metal',color=IRON,caps=False)
    if lod:return
    m.box(u-.62,u+.62,v-.62,v+.62,9.9,10.02,'wood',WHT,'')
    for du,dv in ((.28,0),(0,.28)):m.tube((u-du,v-dv,10.75),(u+du,v+dv,10.75),.012,n=4,slot='metal',color=IRON,caps=False)
    for Q in ([(-.26,11.08),(.16,11.08),(.2,11.22),(-.22,11.2)],[(.14,11.18),(.3,11.3),(.42,11.26),(.4,11.34),(.24,11.42),(.14,11.3)],[(-.2,11.18),(-.3,11.2),(-.44,11.42),(-.36,11.42),(-.2,11.26)],
              [(-.24,10.96),(-.18,10.96),(-.14,11.1),(-.22,11.1)],[(.1,10.96),(.16,10.96),(.18,11.1),(.08,11.1)]):
        for s in (1,-1):
            P=[(u+a,v-.008*s,z) for a,z in Q];m.poly(P if s>0 else P[::-1],'metal','#38342c')
    for u,v,h,r in ((4.6,6.4,.95,.08),(9.6,5.4,.35,.09),(-3.6,-3.0,.4,.07),(6.0,-8.0,.4,.09),(-9.0,-3.0,.35,.08)):
        z=max(front.z(u,v) if v>-5.5 else 0,min(.5*v+11.35,-.5*v+5.85))
        m.tube((u,v,z-.2),(u,v,z+h),r,n=8,slot='metal',color=STEEL);m.tube((u,v,z+h+.03),(u,v,z+h+.09),r*1.7,r*.5,8,'metal','#8f9496')

# ------------------------------------------------------------ ground things
def run_(m,g,lod):
    """The fenced dog run along the south wall."""
    u0,u1,v0,v1=-14.7,3.4,-14.65,VS-.14;col='#54585a'
    m.box(u0-.2,13.0,v0-.15,VS,-.9,-.02,'concrete',CONC,'d')
    if lod:
        for z in (1.0,1.85):m.box(u0,u1,v0,v0+.05,z,z+.06,'metal',col,'')
        return
    n=10
    X=[u0+(u1-u0)*i/n for i in range(n+1)]
    for x in X:
        m.box(x-.035,x+.035,v0,v0+.07,-.05,2.02,'metal',col,'d')
        m.box(x-.02,x+.02,v0+.07,v1,1.95,1.99,'metal',col,'')
    for u in (u0,u1):
        for z in (.12,1.05,1.9):m.box(u-.02,u+.02,v0+.07,v1,z,z+.05,'metal',col,'')
        v=v0+.3
        while v<v1:m.box(u-.008,u+.008,v,v+.016,.13,1.91,'metal',col,'ud');v+=.28
    for z in (.12,1.05,1.9):
        for a,b in zip(X,X[1:]):m.box(a+.035,b-.035,v0+.015,v0+.055,z,z+.05,'metal',col,'lr')
    x=u0+.2
    while x<u1:m.box(x,x+.016,v0+.028,v0+.042,.12,1.9,'metal',col,'ud');x+=.24

def units(m,lod):
    def unit(u,v,w=.85,h=.85):
        m.box(u-w/2-.08,u+w/2+.08,v-w/2-.08,v+w/2+.08,-.5,.06,'concrete','#9d9a92','d')
        m.box(u-w/2,u+w/2,v-w/2,v+w/2,.06,h,'metal_panel','#a7aba8','d')
        if lod:return
        m.tube((u,v,h),(u,v,h+.04),w*.38,n=12,slot='metal',color='#4f5456')
        for i in range(1,8):
            z=.08+(h-.16)*i/8
            for s in (-1,1):m.box(u-w*.42,u+w*.42,v+s*w/2,v+s*(w/2+.008),z,z+.03,'metal','#6c7173','')
    for u in (8.0,9.4,10.8):unit(u,-13.25)
    unit(13.3,1.45,.8,.8)

def hydrant(m,u,v):
    m.lathe([(0,-.25),(.16,-.25),(.14,.06),(.13,.52),(.17,.55),(.17,.6),(0,.6)],10,(u,v),'metal','#c7a838',False)
    m.lathe([(.14,.6),(.11,.72),(.05,.78),(.05,.83),(0,.84)],10,(u,v),'metal','#8a4a2a',False)
    for s in (-1,1):m.tube((u,v,.4),(u+s*.23,v,.4),.07,n=8,slot='metal',color='#8a4a2a')

def site(m,lod):
    # walk at the front, curb along it, the side walks
    m.box(W0-.7,E0+.5,VN,11.35,-.7,.012,'concrete',CONC,'d')
    m.box(E0,19.2,7.3,8.8,-.7,.008,'concrete',CONC,'d')
    m.box(-19.0,W0-.7,9.2,10.7,-.7,.004,'concrete',CONC,'d')
    m.box(-17.4,-15.2,-12.0,1.4,-.7,-.03,'concrete','#57473a','d')
    if lod:return
    units_=None
    hydrant(m,15.3,4.2)
    m.tube((14.3,2.6,-.3),(14.3,2.6,.95),.085,n=10,slot='metal',color=IRON);m.tube((14.3,2.6,.95),(14.3,2.6,1.04),.11,n=10,slot='metal',color=IRON)
    for i,(u,v) in enumerate(((-16.2,-10.4),(-16.3,-8.0),(-16.1,-5.4),(-16.4,-2.6),(-16.2,.0))):
        m.lathe([(0,-.15),(.34,-.02),(.42,.2),(.3,.46+.05*(i%2)),(0,.56+.05*(i%2))],8,(u,v),'paint',('#4d5c3c','#5b6440','#6b5b3d')[i%3],False)

# ------------------------------------------------------------ the model
def draw(m,b,lod,pieces):
    gr=ground(IDS[0],uv(b['ring'],A),0.)
    main,front,west,east,porch=bodies()
    def Z(name,u0,u1,v0,v1,bod,**o):
        return dict(name=name,poly=shp.geometry.polygon.orient(box(u0,v0,u1,v1)),deck=0,top=.4,roof=True,o=dict(bodies=bod,**o))
    zones=[Z('core',W0,E0,VS,VN,[main,front,porch]),Z('west',WW,W0,VS,VW,[west]),Z('east',E0,EE,VS,VE,[east]),
           Z('porch',PC-3.6,PC+3.6,VN,PV,[porch],open=True)]
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda c,w:lo+w/2+.14<c<hi-w/2-.14
        T=lambda cs,**k:[twin(X(c),i=i,**k) for i,c in enumerate(cs) if inside(c,k.get('w',1.9))]
        D=lambda c,w=1.0,leaf=WHT:[dict(door(X(c),.02,w,2.12,leaf,WHT,False,nostep=True),set='side')] if inside(c,w) else []
        if n=='core':
            if s=='N':
                o=T((6.75,10.15,-6.15,-9.55))
                o+=[one(X(c),i=i) for i,c in enumerate((PC-2.3,PC+2.3)) if inside(c,.92)]
                if inside(PC,1.75):
                    o+=[dict(door(X(PC),.02,1.72,2.12,WHT,WHT,True,nostep=True),set='door'),dict(shop(X(PC),1.72,2.2,2.6,0,0,WHT,glass=GL[1],depth=.12),set='transom')]
            elif s=='E':o=D(8.0)+[one(X(c),.8,1.5,2.4,1) for c in (4.0,) if inside(c,.8)]
            elif s=='W':o=D(7.6)+T((4.0,))
            elif s=='S':o=D(-8.2,1.0,'#b9b8b0')+D(0.2,1.0,'#b9b8b0')+D(6.4,1.0,'#b9b8b0')+[one(X(c),1.1,2.2,2.95,i) for i,c in enumerate((-11.0,-5.6,-3.0,2.6,9.4)) if inside(c,1.1)]
        elif n=='west':
            if s=='W':o=T((-8.6,-3.2),w=1.7,z0=.9,z1=2.65)
            elif s=='N':o=[one(X(-13.5),i=2)]
        elif n=='east':
            if s=='E':o=T((-8.6,-3.2),w=1.7,z0=.9,z1=2.65)
        def dress(f,L,o):
            a,b_=f.ends
            if lod:return
            low=max(at(f.low,0),at(f.low,L,False))<.5
            if low:
                band(f,o,-.06,.1,'#8b887f',.02,'concrete',a,b_)
                band(f,o,.1,.34,WHT,.028,'wood',a,b_)
                splash(f,o,'#b9b4a2','clapboard',.62,.006)
                if not(n=='core' and s=='S'):corner_boards(f,.34,min(at(f.top,0),at(f.top,L,False))-.04,WHT,.19,.04)
                # the white board under the eave
                t0,t1=min(at(f.top,0),at(f.top,L,False)),max(at(f.top,L/2),0)
                if abs(at(f.top,0)-at(f.top,L,False))<.05 and abs(t1-t0)<.05:band(f,o,t0-.3,t0-.06,WHT,.03,'wood',a+.2,b_-.2)
            for w in o:
                k=w.get('set')
                if k in('twin','one'):lites(f,w);casing(f,w,WHT,.1,.04)
                elif k=='door':door2(f,w);casing(f,w,WHT,.14,.045)
                elif k=='transom':casing(f,dict(w,door=True),WHT,.14,.045)
                elif k=='side':side_door(f,w);casing(f,w,WHT,.11,.04);lantern(f,w['x1']+.45,2.3) if w['x1']+.7<L else None
            if n=='core' and s=='N':
                for c in (8.45,PC+1.35,PC-1.35,-7.85):
                    if lo+.3<c<hi-.3:lantern(f,X(c))
                if hi>E0-.1:pipe(f,.24)
                if lo<W0+.1:pipe(f,L-.24)
                if lo+.3<4.5<hi-.3:plate(f,X(4.5),.45,.18,.14,'#8d8f88',.06)
                for c,sd,k in ((8.1,3,3),(-8.1,7,2)):
                    if lo+.6<c<hi-.6:streaks(f,X(c)-.5,X(c)+.5,.72,SID,'clapboard',sd,k,d=.018)
            if n=='core' and s=='E' and hi>5:
                for c,z,w,h in ((9.3,1.1,.34,.5),(9.0,1.7,.42,.36),(6.4,.9,.36,.6),(2.4,1.2,.5,.65)):
                    if lo+.4<c<hi-.4:plate(f,X(c),z,w,h)
                for c,z in ((9.3,1.1),(6.4,.9),(2.55,1.2)):
                    if lo+.4<c<hi-.4:f.tube((X(c),-.06,f.g(X(c))-.1),(X(c),-.06,z),.028,n=6,slot='metal',color='#8b9092',caps=False)
                if lo+.3<9.85<hi:pipe(f,X(9.85))
                if lo+.4<3.1<hi-.4:hood(f,X(3.1),3.0)
            if n=='core' and s=='W' and hi>5:
                if lo+.3<9.85<hi:pipe(f,X(9.85))
                if lo+.4<5.9<hi-.4:meter(f,X(5.9),n=2)
            if n=='east' and s=='N':
                if inside(14.0,.6):lantern(f,X(14.4),2.4)
                pipe(f,.22)
            if n=='east' and s=='E' and L>6:pipe(f,.22);pipe(f,L-.22);streaks(f,X(-9.4),X(-7.8),.82,SID,'clapboard',5,3,d=.018)
            if n=='west' and s=='W' and L>6:pipe(f,.22);pipe(f,L-.22);streaks(f,X(-3.9),X(-2.5),.82,SID,'clapboard',2,3,d=.018)
            if n=='core' and s=='S':
                for c in (-10.0,-1.8,7.6):
                    if lo+.3<c<hi-.3:hood(f,X(c),1.3,.3)
                for c in (-7.2,1.2,7.4):
                    if lo+.3<c<hi-.3:pack(f,X(c),2.45)
                if lo+1<11.0<hi-.6:meter(f,X(11.2),n=2)
                for c in (-12.0,-1.0,12.4):
                    if lo+.1<c<hi-.1:pipe(f,min(max(X(c),.22),L-.22))
        return dict(color=SID,slot='clapboard',ops=o,extra=dress)
    stand(m,zones,lod,-.7,look,cope=WHT,g=gr)
    porch_(m,porch,lod);roofthings(m,front,lod);run_(m,gr,lod);units(m,lod);site(m,lod)
    if lod:return
    # the low roofs go on under the overhang of the main gable ends
    low=lambda v:min(.5*v+10.05,-.5*v+4.45)-.014
    for u0,u1,v1 in ((W0-.402,W0+.01,VW+.45),(E0-.01,E0+.302,VE+.7)):
        for va,vb in ((VS-.3,-5.5),(-5.5,v1)):
            P=[(u0,va,low(va)),(u1,va,low(va)),(u1,vb,low(vb)),(u0,vb,low(vb))];m.poly(P,'roof_asphalt',RF)
    for u,v,s in ((W0-.4,VS-.3,-1),(E0+.3,VS-.3,-1),(W0-.4,VW+.45,1),(E0+.3,VE+.7,1)):
        a,b=(u,u+.41) if u<0 else (u-.31,u);z=low(v)
        P=[(a,v,z-.2),(b,v,z-.2),(b,v,z),(a,v,z)];m.poly(P if s<0 else P[::-1],'wood',WHT)
    # gutters
    gw=lambda u0,u1,v,z,out:gutter(m,u0,u1,v,z,out,WHT,.11,.13)
    zn=9.2-.51*10.75
    gw(W0-.4,PC-4.52,10.75,zn-.02,1);gw(PC+4.52,E0+.45,10.75,zn-.02,1)
    gw(W0-.4,E0+.3,VS-.45,.5*(VS-.45)+11.35-.02,-1)
    for u0,u1,v1 in ((WW-.3,W0-.42,VW+.45),(E0+.32,EE+.3,VE+.7)):
        gw(u0,u1,VS-.3 if u0<0 else VS-.45,.5*(VS-.3)+10.03,-1);gw(u0,u1,v1,-.5*v1+4.43,1)
    for u,s,v0,v1,z in ((W0-.4,-1,3.62,10.75,.38*(W0-.4)+8.53),(E0+.45,1,3.62,10.75,-.38*(E0+.45)+8.73),(PC-4.5,-1,10.85,18.8,5.9-.505*4.5),(PC+4.5,1,10.85,18.8,5.9-.505*4.5)):
        m.box(u+s*.004,u+s*.11,v0,v1,z-.15,z-.02,'metal',WHT,'')
    ridgecap(m,W0-.38,-1.0,-5.5,8.6,.5,RF,.2);ridgecap(m,.4,E0+.28,-5.5,8.6,.5,RF,.2)

draw.angle=A
build=turned(draw)
