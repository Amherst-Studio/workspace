"""Spirit Haus, the beer, wine and spirits store on College Street in East Amherst, with apartments (toa-9138).
A long front range under one brown gable roof with a red arcade porch, a cross-gable dormer, a north wing and a
low back porch in the north-west.

MEASURED  Outline from records/buildings.json (frame u along College Street, turned -1.25 degrees); ground from
          scan/ground-east-amherst.txt (flat, within 0.15 m). Planes fitted to the laser scan: front roof south
          slope z = 11.04 + 0.581 v (eave 3.1), north slope z = 7.0 - 0.271 v (eave 6.05), ridge 8.3; dormer ridge
          7.95 at u -7.8, eaves about 5.9, face near v -12; the shallow north slope is a shed dormer west of u -3.6, east
          of it the slope is as steep as the front; north wing ridge at u 3.8, 7.7 high up to v 10.7, 7.4 beyond; north-west
          lean-to z = 4.83 - 0.30 v. Front bay widths, door, window, post and sign sizes scaled from a photo of the front.
FOUND     Name and business at this outline: https://www.openstreetmap.org/way/217239814
          Front photo (east 12 m of the College Street side: tan shingle roof, framed sign with a light bar, red
          vertical boards, arcade porch with shaped arches, two plank doors with diamond lights, small-paned shop
          windows with neon, ice chest, sandwich board, string lights, flue): https://liquor-stores.cmac.ws/spirit-haus/50341/
          Roof plan and roof colours from above: Esri World Imagery (server.arcgisonline.com).
INFERRED  The arcade carries on over the west half of the front, which the photo does not reach.
MADE UP   The west bays of the front, both gable ends, the dormer's windows, the north wing and back porch walls with all
          their windows and doors, gutters, downspouts, meters, vents, wall lamps and cooling units.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import uv,turned,face
import common_east_parts as P
from common_east_parts import rect,bx,q
from mesh import Mesh
from letters import sign

NAME='cloud_east_amherst_spirit_haus';IDS=['toa-9138'];A=-1.25;FOOT=-.6
RED='#c46b6b';RED2='#b56261';POST='#c56c6b';DARK='#673634';TRIM='#a04d4c';ROOF='#c2a076';ROOF2='#b29370';BACKR='#8f7c69';LEANR='#8f4a41'
GLASS='#3b464c';CREAM='#d9d2bd';WOOD='#a9713f';WOOD2='#bd8650';WOOD3='#8f5c33';WALK='#a5a29a';METAL='#8b9092';IRON='#2e2c2b'
SIGNBG='#4a3426';GOLD='#e6d6a2';WHITE='#e8e8e4';BLUE='#2a62a8';GUT='#4a2c28'

U0,U1=-15.75,13.1            # gable ends of the front range
VS,VP,VN=-13.4,-11.8,3.45    # line of posts, shop wall, north wall of the front range
PH=3.0                       # porch ceiling and ground-floor height
def zs(v):return 11.04+.581*v
def zn(v):return 7.0-.271*v
def zf(v):return min(zs(v),zn(v))
RV=-4.74;RZ=zs(RV)
def zm(v):return RZ-.581*(v-RV)   # steep north slope, east of the shed dormer (RZ, RV below)
US,VJ=-3.6,10.7               # west end of the steep slope; step in the north wing's roof
WR=3.81
def zw(u,h=0):return 5.18+.572*u+h   # north wing, west slope; h=.35 on its taller south half
def ze(u,h=0):return 9.47-.555*u+h   # east slope
def zl(v):return 4.83-.30*v   # back porch roof

def plane(m,pts,color,slot='roof_asphalt',lod=0,edge=(),th=.15,fascia=DARK):
    m.poly(pts,slot,color)
    if lod:return
    m.poly([(x,y,z-th) for x,y,z in pts][::-1],'wood',fascia)
    for i in edge:
        a,b=pts[i],pts[(i+1)%len(pts)]
        m.poly([(a[0],a[1],a[2]-th),(b[0],b[1],b[2]-th),b,a],'wood',fascia)
def pipe(m,a,b,r=.05,color=GUT,n=6):m.tube(a,b,r,n=n,slot='metal',color=color,caps=False)

# ------------------------------------------------------------ openings (wall frame: x along, -y out)
def window(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];k=o.get('kind','sash');dp=.14
    P.reveals(f,o,dp,DARK,'wood',o.get('glass',GLASS))
    for a,b,c,d in ((x0-.1,x0,z0,z1),(x1,x1+.1,z0,z1),(x0-.13,x1+.13,z1,z1+.13)):bx(f,a,b,0,.05,c,d,TRIM,'wood')
    bx(f,x0-.14,x1+.14,0,.1,z0-.09,z0,TRIM,'wood')
    y=-dp+.02
    if k=='shop':                                      # small dark panes, two red mullions
        w=x1-x0;n=max(4,round(w/.36))
        for i in range(n+1):
            x=x0+w*i/n;q(f,max(x0,x-.018),min(x1,x+.018),z0,z1,.035-dp,'#171616','metal')
        for i in range(1,5):z=z0+(z1-z0)*i/5;q(f,x0,x1,z-.015,z+.015,.03-dp,'#171616','metal')
        for x in (x0+w/3,x0+2*w/3):bx(f,x-.055,x+.055,-dp+.005,-.02,z0+.006,z1-.126,POST,'wood')
        bx(f,x0+.004,x1-.004,-dp,-.04,z1-.12,z1-.004,DARK,'wood')
    else:                                              # one over one with a cream sash
        for a,b in ((x0,x0+.06),(x1-.06,x1)):q(f,a,b,z0,z1,y,CREAM,'wood')
        for c,d in ((z0,z0+.07),(z1-.06,z1),((z0+z1)/2-.03,(z0+z1)/2+.03)):q(f,x0+.06,x1-.06,c,d,y,CREAM,'wood')
        q(f,(x0+x1)/2-.015,(x0+x1)/2+.015,z0+.07,z1-.06,y-.004,CREAM,'wood')

def plank_door(f,o):
    """The store's two plank doors: chevron boards round a diamond light."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.16;cx=(x0+x1)/2;cz=z0+1.45
    P.reveals(f,o,dp,WOOD3,'wood',WOOD,'wood')
    y=dp                                              # the door face, set back in its reveal
    def d(r,color,slot,off):f.poly([(cx,y-off,cz-r),(cx+r,y-off,cz),(cx,y-off,cz+r),(cx-r,y-off,cz)],slot,color)
    d(.36,WOOD3,'wood',.02);d(.29,o.get('lite','#242a2c'),'glass',.03);d(.11,'#c9a95a' if o.get('lite') else '#343b3d','glass',.038)
    z=z0+.22
    k=0
    while z<z0+.85:                                    # chevrons below the light
        for s in (-1,1):P.bar(f,(cx,z),(cx+s*(x1-x0-.24)/2,z+.34),.06,y-.012-.002*s,WOOD2 if k%2 else WOOD3,'wood')
        z+=.2;k+=1
    for a,b in ((x0,x0+.07),(x1-.07,x1)):q(f,a,b,z0,z1,.035-dp,WOOD3,'wood')
    bx(f,x1-.17,x1-.12,-dp+.01,-dp+.09,z0+.95,z0+1.15,IRON,'metal')

def door(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.14
    P.reveals(f,o,dp,DARK,'wood',o.get('leaf','#d5d0c2'),'wood')
    for a,b,c,d in ((x0-.1,x0,z0,z1),(x1,x1+.1,z0,z1),(x0-.12,x1+.12,z1,z1+.12)):bx(f,a,b,0,.05,c,d,TRIM,'wood')
    q(f,x0+.2,x1-.2,z0+1.25,z1-.2,.01-dp,GLASS,'glass')
    for c,d in ((z0+.2,z0+.5),(z0+.62,z0+1.0)):bx(f,x0+.16,x1-.16,-dp,-dp+.015,c,d,'#c4bfb1','wood')
    bx(f,x1-.15,x1-.09,-dp,-dp+.07,z0+.98,z0+1.08,METAL,'metal')
    bx(f,x0-.12,x1+.12,0,.3,z0-.08,z0,WALK,'concrete')

def opening(f,o):
    k=o.get('kind')
    if k=='plank':plank_door(f,o)
    elif k=='door':door(f,o)
    else:window(f,o)

def wall(m,p0,p1,top,ops,lod,color=RED,extra=None,corner=True,low=FOOT):
    def fn(f,L):
        P.wall(f,L,low,top,lambda x,z:color,ops,lod,'board_batten',opening)
        if lod:return
        if corner and L>1.2:
            for a,b in ((0,.13),(L-.13,L)):bx(f,a,b,0,.04,max(.16,low),top,TRIM,'wood')
        if L>1.2 and low<0:bx(f,0,L,0,.03,low,.16,'#8f8c84','concrete')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.05,z,z+.24,IRON,'metal');bx(f,x-.1,x+.1,.05,.22,z-.02,z+.2,'#d8c98a','lit_glass');bx(f,x-.13,x+.13,.02,.26,z+.2,z+.26,IRON,'metal','')

def W(u,w,z0,z1,x_of,**k):return rect(x_of(u),w,z0,z1,**k)

# ------------------------------------------------------------ the College Street front
POSTS=[12.92,9.45,5.55,1.65,-2.65,-6.95,-11.25,-15.55]

def front(m,lod):
    x=lambda u:u-U0
    ops=[W(11.15,2.6,.65,2.5,x,kind='shop'),W(6.55,1.12,.07,2.22,x,kind='plank'),W(8.45,1.12,.07,2.22,x,kind='plank',lite='#4e6a55'),
         W(3.6,2.9,.65,2.5,x,kind='shop'),W(-.5,3.1,.65,2.5,x,kind='shop'),W(-4.8,3.1,.65,2.5,x,kind='shop'),
         W(-9.1,1.0,.07,2.17,x,kind='door'),W(-13.4,3.1,.65,2.5,x,kind='shop')]
    def ex(f,L):
        a,b=x(5.75),x(9.25)                            # board surround of the entrance
        xx=a
        i=0
        while xx<b-.05:
            e=min(b,xx+.2)
            for c,d in ((a,x(5.99)),(x(7.11),x(7.89)),(x(9.01),b)):
                s,t=max(xx,c),min(e,d)
                if t-s>.02:bx(f,s,t,0,.025+.006*(i%2),.1,2.55,(WOOD,WOOD2,WOOD3)[i%3],'wood')
            xx=e;i+=1
        bx(f,a-.012,b+.012,0,.06,2.3,2.62,WOOD3,'wood')
        for u in (5.87,7.5,9.13):bx(f,x(u)-.04,x(u)+.04,.02,.07,.1,2.3,WOOD3,'wood')
        lamp(f,x(-8.2),1.9)
        # neon in the shop windows
        def neon(u,z,w,h,c):
            for s,t,c0,c1 in ((-w/2,w/2,z,z+.03),(-w/2,w/2,z+h,z+h+.03),(-w/2,-w/2+.03,z,z+h),(w/2-.03,w/2,z,z+h)):
                q(f,x(u)+s,x(u)+t,c0,c1,-.01,c,'lit_glass')
        neon(10.4,1.62,.62,.42,'#d8423a');neon(11.45,1.75,.55,.36,'#4a78d8');neon(3.0,1.7,.7,.3,'#d8423a');neon(-4.2,1.6,.8,.34,'#4cae62')
        sign(f,'OPEN',x(11.9),.02,1.25,.16,0,.012,'lit_glass','#e0584c')
        sign(f,'BEER',x(-.5),.02,1.7,.2,0,.012,'lit_glass','#e8c060')
        sign(f,'WINE',x(-13.4),.02,1.7,.2,0,.012,'lit_glass','#c86a9a')
        for u,z in ((11.0,.75),(12.0,.75)):
            f.tube((x(u),-.03,z),(x(u),-.03,z+.28),.07,n=8,slot='glass',color='#5f7a40');f.tube((x(u),-.03,z+.28),(x(u),-.03,z+.45),.025,n=6,slot='glass',color='#5f7a40')
        bx(f,x(1.95),x(2.55),.02,.04,1.25,1.95,WHITE,'paint')
        for t,z in (('SALE',1.72),('TODAY',1.45)):sign(f,t,x(2.25),.04,z,.13,0,.008,'paint','#8a2a28')
    wall(m,(U0,VP),(U1,VP),PH,ops,lod,extra=ex,corner=False)
    # walk and porch ceiling
    m.box(U0,U1,-13.75,VP,FOOT,.05,'concrete',WALK,'dblr')
    m.poly([(U0,VS-.05,PH),(U0,VP,PH),(U1,VP,PH),(U1,VS-.05,PH)],'wood',DARK)
    # posts and shaped arches
    for i,u in enumerate(POSTS):
        m.box(u-.13,u+.13,VS-.13,VS+.13,.05,3.14,'wood',POST,'du')
        if not lod:
            m.box(u-.19,u+.19,VS-.19,VS+.19,.05,.36,'wood',RED2,'d');m.box(u-.17,u+.17,VS-.17,VS+.17,.36,.42,'wood',DARK,'d')
            m.box(u-.16,u+.16,VS-.16,VS+.16,2.18,2.28,'wood',TRIM,'')
    y=VS-.06
    ends=[U1]+POSTS[1:-1]+[U0]
    for hi,lo in zip(ends,ends[1:]):
        a,b=lo+(.1 if lo!=U0 else 0),hi-(.1 if hi!=U1 else 0)
        pts=[(a,2.22),(a+.3,2.48),(a+.75,2.7),(a+1.15,2.76),(b-1.15,2.76),(b-.75,2.7),(b-.3,2.48),(b,2.22),(b,3.16),(a,3.16)]
        if lod:m.poly([(a,y,2.6),(b,y,2.6),(b,y,3.16),(a,y,3.16)],'board_batten',RED);continue
        m.poly([(px,y,z) for px,z in pts],'board_batten',RED)
        m.poly([(px,y+.1,z) for px,z in pts][::-1],'board_batten',RED2)
        for (p,z0),(r,z1) in zip(pts[:7],pts[1:8]):
            m.poly([(p,y+.1,z0),(r,y+.1,z1),(r,y,z1),(p,y,z0)],'wood',DARK)
            pipe(m,(p,y-.025,z0-.015),(r,y-.025,z1-.015),.008,IRON,4)      # string of small lights
            for t in (.25,.75):
                px,pz=p+(r-p)*t,z0+(z1-z0)*t-.06
                m.box(px-.018,px+.018,y-.05,y-.015,pz-.025,pz+.015,'lit_glass','#efe6c0','b')
    if not lod:                                        # beam ends of the porch
        for u in (U0+.02,U1-.02):m.box(u-.06,u+.06,VS+.06,VP-.03,2.72,PH-.01,'wood',RED2,'')

def the_sign(m,lod):
    u,v,z0,z1=7.5,-12.62,3.68,4.76
    m.box(u-1.6,u+1.6,v,v+.1,z0,z1,'wood',TRIM,'')
    m.poly([(u-1.48,v-.008,z0+.12),(u+1.48,v-.008,z0+.12),(u+1.48,v-.008,z1-.12),(u-1.48,v-.008,z1-.12)],'wood',SIGNBG)
    sign(m,'Spirit Haus',u,v-.01,z0+.36,.385,0,.02,'paint',GOLD,'serif',lod)
    if lod:return
    for x in (u-1.25,u+1.25):pipe(m,(x,v+.08,z1-.1),(x,-11.0,zs(-11.0)),.025,IRON,5)
    for x in (u-1.2,u,u+1.2):pipe(m,(x,v,z1),(x,v-.28,z1+.14),.015,IRON,5)
    m.tube((u-1.35,v-.28,z1+.14),(u+1.35,v-.28,z1+.14),.06,n=8,slot='metal',color='#c9cccd')

def street_things(m,lod):
    # ice chest, sandwich board, bin
    m.box(3.3,4.15,-12.55,-11.95,.05,1.55,'metal',WHITE,'d')
    m.box(3.45,4.0,-12.5,-12.0,1.55,1.95,'metal',WHITE,'d')
    if not lod:
        m.poly([(3.34,-12.56,.55),(4.11,-12.56,.55),(4.11,-12.56,1.3),(3.34,-12.56,1.3)],'paint',BLUE)
        sign(m,'ICE',3.72,-12.57,.75,.36,0,.01,'paint',WHITE)
        m.box(1.95,2.4,-12.4,-11.95,.05,.95,'metal','#3c3f40','d')
        a,b=2.35,3.15
        m.poly([(a,-13.42,.08),(b,-13.42,.08),(b,-13.42,1.1),(a,-13.42,1.1)],'paint',WHITE)
        m.poly([(b,-13.11,.08),(a,-13.11,.08),(a,-13.4,1.1),(b,-13.4,1.1)],'paint',WHITE)
        for x in (a,b):pipe(m,(x,-13.43,.05),(x,-13.43,1.12),.025,'#c23a32',5);pipe(m,(x,-13.1,.05),(x,-13.4,1.12),.025,'#c23a32',5)
        for t,z,s,c in (('BEER',.72,.17,'#b0302c'),('OF THE MONTH',.56,.062,'#2a4f8a')):
            sign(m,t,2.75,-13.422,z,s,0,.004,'paint',c)
        for x in (-12.3,-11.95):                        # bike hoop beside the west bay (made up)
            pipe(m,(x,-13.0,.05),(x,-13.0,.8),.03,METAL);pipe(m,(x,-12.4,.05),(x,-12.4,.8),.03,METAL);pipe(m,(x,-13.0,.8),(x,-12.4,.8),.03,METAL)

# ------------------------------------------------------------ front range: gable ends, rear wall, roof
def gable_end(m,u,east,lod):
    """Gable end above the ground floor, with the upper windows of the flats."""
    p0,p1=((u,VS),(u,VN)) if east else ((u,VN),(u,VS))
    xv=(lambda v:v-VS) if east else (lambda v:VN-v)
    def fn(f,L):
        ops=[rect(xv(v),.95,3.85,5.1) for v in ((-7.6,-4.7,-1.8) if east else (-7.6,-4.7,-1.8,1.4))]
        zt=5.25;north=zm if east else zn
        va=(zt+.15-11.04)/.581                         # flat-topped part that holds the windows
        vb=RV+(RZ-zt-.15)/.581 if east else VN
        a,b=sorted((xv(va),xv(vb)))
        g=Mesh();P.wall(g,b-a,PH,zt,lambda x,z:RED,[dict(o,x0=o['x0']-a,x1=o['x1']-a) for o in ops],lod,'board_batten',opening);f.add(g,at=(a,0,0))
        e=xv(VS)
        f.poly([(x_,0,z_) for x_,z_ in sorted_ccw([(e,PH),(xv(va),PH),(xv(va),zt),(e,zf(VS)-.02)])],'board_batten',RED)
        top=[(xv(va),zt),(xv(vb),zt),(xv(RV),RZ-.02)]+([] if east else [(xv(VN),zn(VN)-.02)])
        f.poly([(x_,0,z_) for x_,z_ in sorted_ccw(top)],'board_batten',RED)
        if east:f.poly([(x_,0,z_) for x_,z_ in sorted_ccw([(xv(vb),PH),(xv(VN),PH),(xv(VN),zm(VN)-.02),(xv(vb),zt)])],'board_batten',RED)
        if lod:return
        bx(f,.03,L-.03,0,.05,PH-.08,PH+.1,TRIM,'wood')
        o=rect(xv(RV),.7,5.95,6.7)
        bx(f,o['x0'],o['x1'],0,.02,o['z0'],o['z1'],'#3a2422','wood')
        z=o['z0']+.08
        while z<o['z1']-.05:bx(f,o['x0'],o['x1'],.02,.05,z,z+.05,CREAM,'wood');z+=.14
    face(m,p0,p1,fn)

def sorted_ccw(p):
    cx=sum(a for a,b in p)/len(p);cz=sum(b for a,b in p)/len(p)
    return sorted(p,key=lambda t:math.atan2(t[1]-cz,t[0]-cx))

def front_range(m,lod):
    # east and west ground floors
    wall(m,(U1,VP),(U1,VN),PH,[rect(v-VP,1.0,1.0,2.3) for v in (-8.6,-3.4,.6)],lod)
    def meters(f,L):
        for i in range(3):bx(f,9.0+i*.42,9.3+i*.42,0,.13,1.05,1.5,METAL,'metal');pipe(f,(9.15+i*.42,-.07,.1),(9.15+i*.42,-.07,1.05),.025,METAL)
        bx(f,10.35,10.75,0,.16,.9,1.6,'#777c7e','metal');pipe(f,(10.55,-.07,1.6),(10.55,-.07,3.0),.03,METAL)
    wall(m,(U0,4.0),(U0,VP),PH,[rect(4.0-v,w,z0,z1,**k) for v,w,z0,z1,k in
        ((-8.8,1.1,1.0,2.35,{}),(-5.4,1.1,1.0,2.35,{}),(1.6,.95,.07,2.17,dict(kind='door')))],lod,extra=meters)
    gable_end(m,U1,True,lod);gable_end(m,U0,False,lod)
    # wall behind the porch at its two ends, up to the ceiling
    for u,east in ((U1,True),(U0,False)):
        p0,p1=((u,VS+.13),(u,VP)) if east else ((u,VP),(u,VS+.13))
        if not lod:
            def side(f,L):q(f,0,L,.05,.9,0,RED,'board_batten');bx(f,0,L,0,.06,.9,1.0,TRIM,'wood')
            face(m,p0,p1,side)
    # north wall above the back porch, and the short stretch east of the wing
    wall(m,(-3.6,VN),(U0,VN),zn(VN)-.02,[rect(-3.6-u,1.0,4.3,5.55) for u in (-13.6,-10.6,-7.6,-5.1)],lod,low=3.35)
    wall(m,(U1,VN),(11.8,VN),zm(VN)-.02,[],lod,corner=False)
    # roof: south slope to the front, long shallow slope to the north
    ve=-13.72;a,b=U0-.2,U1+.15;vn=VN+.2
    plane(m,[(a,ve,zs(ve)),(b,ve,zs(ve)),(b,RV,RZ),(a,RV,RZ)],ROOF,lod=lod,edge=(0,1,3))
    plane(m,[(US,vn,zn(vn)),(a,vn,zn(vn)),(a,RV,RZ),(US,RV,RZ)],ROOF2,lod=lod,edge=(0,1,3))
    plane(m,[(b,VN,zm(VN)),(US,VN,zm(VN)),(US,RV,RZ),(b,RV,RZ)],ROOF2,lod=lod,edge=(0,2))
    t=[(US,-4.2,zm(-4.2)),(US,VN,zm(VN)-.02),(US,VN,zn(VN)-.15)]   # side of the shed dormer
    m.poly(t,'board_batten',RED2)
    if not lod:
        m.box(a,b,RV-.12,RV+.12,RZ-.02,RZ+.05,'roof_asphalt',ROOF2,'d')
        m.box(a,b,ve-.1,ve+.02,zs(ve)-.17,zs(ve)-.04,'metal',GUT,'')
        for u in (U0+.05,U1-.05):
            pipe(m,(u,ve-.04,zs(ve)-.15),(u,VS-.21,2.75));pipe(m,(u,VS-.21,2.75),(u,VS-.21,.15))
        m.tube((8.7,-4.1,RZ-.6),(8.7,-4.1,9.05),.13,n=10,slot='metal',color='#5a5452')
        m.tube((8.7,-4.1,9.05),(8.7,-4.1,9.2),.19,n=10,slot='metal',color=IRON)
        for u,v in ((-1.0,-3.2),(2.0,-2.8),(-12.5,-2.0)):m.tube((u,v,zn(v)-.1),(u,v,zn(v)+.3),.07,n=8,slot='metal',color=IRON)

def dormer(m,lod):
    u0,u1,uc,v=-11.2,-4.3,-7.75,-12.0
    zr=7.95;e0=12.43+.575*u0;e1=3.54-.566*u1;eave=min(e0,e1)-.06
    zb=zs(v)-.03;L=u1-u0
    def fn(f,L):
        ops=[rect(uc-u0+s,1.05,4.45,5.6) for s in (-1.7,0,1.7)]
        P.wall(f,L,zb,eave,lambda x,z:RED,ops,lod,'board_batten',opening)
        f.poly([(0,0,eave),(L,0,eave),(uc-u0,0,zr-.08)],'board_batten',RED)
        if lod:return
        for a in (0,L-.12):bx(f,a,a+.12,0,.04,zb,eave,TRIM,'wood')
        bx(f,0,L,0,.05,eave-.02,eave+.12,TRIM,'wood')
        o=rect(uc-u0,.55,6.5,7.1)
        bx(f,o['x0']-.07,o['x1']+.07,0,.03,o['z0']-.07,o['z1']+.07,TRIM,'wood');q(f,o['x0'],o['x1'],o['z0'],o['z1'],.04,GLASS,'glass')
        q(f,uc-u0-.02,uc-u0+.02,o['z0'],o['z1'],.045,CREAM,'wood')
    face(m,(u0,v),(u1,v),fn)
    vr=(zr-11.04)/.581;ve=(eave-11.04)/.581
    for u,east in ((u0,False),(u1,True)):              # cheeks
        t=[(u,v,zb),(u,ve,eave),(u,v,eave)]
        m.poly(t if east else t[::-1],'board_batten',RED2)
    a,b=u0-.25,u1+.25;za=12.43+.575*a;zc=3.54-.566*b;vf=v-.35
    va=(za-11.04)/.581;vc=(zc-11.04)/.581
    plane(m,[(a,vf,za),(uc,vf,zr),(uc,vr,zr),(a,va,za)],ROOF2,lod=lod,edge=(0,3))
    plane(m,[(uc,vf,zr),(b,vf,zc),(b,vc,zc),(uc,vr,zr)],ROOF,lod=lod,edge=(0,1))

# ------------------------------------------------------------ north wing
def north_wing(m,lod):
    a,b,n=-3.6,11.8,18.1
    # the taller south half has its eaves about .35 higher
    wall(m,(a,n),(a,VJ),3.05,[rect(n-15.6,1.0,1.0,2.3),rect(n-12.2,1.0,.07,2.17,kind='door')],lod)
    wall(m,(a,VJ),(a,6.9),3.4,[rect(VJ-9.0,1.0,1.0,2.3)],lod)
    def units(f,L):
        for x in (2.0,3.5):
            bx(f,x,x+.95,.25,1.0,.08,.85,'#b4b8b6','metal','d');f.tube((x+.47,-.62,.85),(x+.47,-.62,.9),.3,n=10,slot='metal',color=IRON)
            pipe(f,(x+.2,-.25,.5),(x+.2,0,.9),.025,IRON)
    wall(m,(b,VN),(b,VJ),3.22,[rect(v-VN,1.0,1.0,2.3) for v in (6.4,9.4)],lod,extra=units)
    wall(m,(b,VJ),(b,n),2.88,[rect(14.0-VJ,1.0,1.0,2.3),rect(16.6-VJ,.95,.07,2.17,kind='door')],lod)
    def end(f,L):
        x=lambda u:b-u
        ops=[rect(x(u),1.05,1.0,2.35) for u in (8.6,5.2,-1.0)]+[rect(x(1.9),1.0,.07,2.17,kind='door')]
        P.wall(f,L,FOOT,2.88,lambda x_,z:RED,ops,lod,'board_batten',opening)
        ups=[rect(x(u),.95,3.45,4.7) for u in (2.3,5.0)]
        g=Mesh();c0,c1=x(7.0),x(0.3)
        P.wall(g,c1-c0,2.88,4.95,lambda x_,z:RED,[dict(o,x0=o['x0']-c0,x1=o['x1']-c0) for o in ups],lod,'board_batten',opening);f.add(g,at=(c0,0,0))
        f.poly([(0,0,2.88),(c0,0,2.88),(c0,0,ze(7.0,0)-.04),(0,0,ze(b)-.04)],'board_batten',RED)
        f.poly([(c1,0,2.88),(L,0,2.88),(L,0,zw(a)-.04),(c1,0,zw(.3)-.04)],'board_batten',RED)
        f.poly([(c0,0,4.95),(c1,0,4.95),(c1,0,zw(.3)-.04),(x(WR),0,zw(WR)-.05),(c0,0,ze(7.0)-.04)],'board_batten',RED)
        if lod:return
        bx(f,0,L,0,.05,2.82,2.98,TRIM,'wood')
        for s in (0,L-.13):bx(f,s,s+.13,0,.04,FOOT,2.85,TRIM,'wood')
        lamp(f,x(1.9)+.85,1.9)
        P.reveals(f,rect(x(WR),.5,5.6,6.2),.06,TRIM,'wood','#3a2422','wood')
    face(m,(b,n),(a,n),end)
    ua,ub,vv=a-.3,b+.06,n+.35
    vr=RV+(RZ-zw(WR,.35))/.581                         # where the ridge runs into the front roof
    i0=(zm(VN)-zw(0,.35))/.572;i1=(ze(0,.35)-zm(VN))/.555
    h=.35
    plane(m,[(ua,VJ,zw(ua,h)),(ua,VN,zw(ua,h)),(i0,VN,zm(VN)),(WR,vr,zw(WR,h)),(WR,VJ,zw(WR,h))],BACKR,lod=lod,edge=(0,4))
    plane(m,[(ub,VN,ze(ub,h)),(ub,VJ,ze(ub,h)),(WR,VJ,ze(WR,h)),(WR,vr,ze(WR,h)),(i1,VN,zm(VN))],BACKR,lod=lod,edge=(0,1))
    plane(m,[(ua,vv,zw(ua)),(ua,VJ,zw(ua)),(WR,VJ,zw(WR)),(WR,vv,zw(WR))],BACKR,lod=lod,edge=(0,3))
    plane(m,[(ub,VJ,ze(ub)),(ub,vv,ze(ub)),(WR,vv,ze(WR)),(WR,VJ,ze(WR))],BACKR,lod=lod,edge=(0,1))
    for us,zz in ((ua,zw),(ub,ze)):                    # the step between the two roofs, facing north
        t=[(us,VJ,zz(us)-.14),(us,VJ,zz(us,h)-.14),(WR,VJ,zz(WR,h)-.14),(WR,VJ,zz(WR)-.14)]
        m.poly(t if us>WR else t[::-1],'board_batten',RED)
    if not lod:
        for u,s_ in ((ua,-1),(ub,1)):
            z=(zw(u) if s_<0 else ze(u))
            m.box(u-.06,u+.06,VJ+.1,vv-.06,z-.17,z-.05,'metal',GUT,'')
            m.box(u-.06,u+.06,VN+.2,VJ-.05,z+h-.17,z+h-.05,'metal',GUT,'')
            pipe(m,(u,n-.1,z-.14),(u-s_*.24,n-.1,z-.5));pipe(m,(u-s_*.24,n-.1,z-.5),(u-s_*.24,n-.1,.12))
        for v,u in ((9.0,1.6),(13.5,5.8)):
            hh=h if v<VJ else 0;z=zw(u,hh) if u<WR else ze(u,hh);m.tube((u,v,z-.1),(u,v,z+.35),.08,n=8,slot='metal',color=IRON)

# ------------------------------------------------------------ back porch in the north-west
def back_porch(m,lod):
    wall(m,(-14.7,4.0),(U0,4.0),PH+.55,[],lod,corner=False)
    wall(m,(-14.7,5.4),(-14.7,4.0),3.1,[],lod,corner=False)
    wall(m,(-7.3,5.4),(-14.7,5.4),3.1,[rect(1.5,1.0,1.0,2.3),rect(3.9,.95,.07,2.17,kind='door'),rect(6.0,1.0,1.0,2.3)],lod)
    wall(m,(-7.3,6.9),(-7.3,5.4),2.7,[],lod,corner=False)
    wall(m,(-3.6,6.9),(-7.3,6.9),2.7,[rect(1.85,.95,.07,2.17,kind='door')],lod,extra=None if lod else lambda f,L:lamp(f,2.85,1.85))
    a,b,v0,v1=U0-.15,-3.6,VN,7.35
    plane(m,[(a,v0,zl(v0)),(b,v0,zl(v0)),(b,v1,zl(v1)),(a,v1,zl(v1))],LEANR,lod=lod,edge=(2,3))
    for u,east in ((-3.6,True),):                       # end of the porch roof against the north wing
        t=[(u,VN,zw(u,.35)-.1),(u,6.2,zw(u,.35)-.1),(u,VN,zl(VN)-.02)]
        m.poly(t[::-1],'board_batten',RED2)
        m.poly([(a+.2,4.0,zl(4.0)-.14),(a+.2,4.0,3.5),(a+.2,7.0,2.6),(a+.2,7.0,zl(7.0)-.14)],'board_batten',RED2) if lod else None
    for u in (-15.6,-12.0,-8.6):
        m.box(u-.08,u+.08,7.02,7.18,FOOT,zl(7.18)-.12,'wood',POST,'d')
    m.box(-15.7,-7.3,5.43,7.25,FOOT,.04,'concrete',WALK,'df')
    if not lod:
        pipe(m,(-15.6,7.1,zl(7.1)-.22),(-3.7,7.1,zl(7.1)-.22),.07,DARK)

def draw(m,b,lod,pieces):
    front(m,lod);the_sign(m,lod);street_things(m,lod);front_range(m,lod);dormer(m,lod);north_wing(m,lod);back_porch(m,lod)
draw.angle=A
build=turned(draw)
