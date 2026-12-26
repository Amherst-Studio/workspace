"""The connected farmstead of Amethyst Farm on North East Street, East Amherst (toa-10001): Greek Revival farmhouse,
two-storey ell, low shed with paired doors, the tall white barn with a lean-to behind it, and the long low east wing.

MEASURED  Outline from records/buildings.json (frame u along the long axis, turned -7.2 degrees; u east, v north), ground
          from scan/ground-east-amherst.txt (-0.55 to +0.14, default seat). Laser scan: house ridge 8.75 m (about 29 degrees),
          ell ridge 7.65, shed ridge 4.05, barn ridge 9.8 running north-south (33 degrees), lean-to 4.2 to 2.7, east wing
          ridge 5.9 with two ventilators, west porch roof about 3.75. The trees over the house are left out.
FOUND     Connected farm; record use line (fuel tanks) is wrong. Farm name and place: https://amethystfarm.org/ and https://www.openstreetmap.org/way/217239424
          Outside photos (farmstay listing): https://www.airbnb.com/rooms/2984361 : the pedimented west front with its
          porch, columns, three upper windows and maroon door; the south side with bay window, oval window, meters,
          porch with deck, the ell's square upper windows, standing-seam roof with solar panels; the shed's paired
          doors with small panes; the barn's south gable with its sliding doors, strip light, dial drawing, gable
          window, black door leaf and rafter brackets; the east wing's small windows; white clapboards and boards.
          Roof plan and colours: ESRI World Imagery (https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer).
INFERRED  Window positions and sizes scaled from the photos against the scan's widths and heights; the porch spans.
MADE UP   All north walls, the east gable end of the wing, the lean-to's doors and windows, the barn's north and side
          windows, the exact number of solar panels, gutters, lamps and vents. No house number, mailbox or signs.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import q,bx,face,turned,shade

NAME='cloud_east_amherst_amethyst_farm';IDS=['toa-10001'];FOOT=-.9
WH='#e4e5de';WH2='#dedfd8';BOARD='#dfe0da';TRIM='#eeeee7';ROOF='#dce0de';ELLR='#787d81';BARNR='#e9ecea';PORCHR='#5d6164'
MAROON='#6e3236';GLASS='#2e383e';DARK='#2c2e2f';STONE='#8d897f';CONC='#99968d';DECK='#96704f';METAL='#83888a';BRICK='#8b4c3b'

# ------------------------------------------------------------ openings (wall frame: x along, -y out)
def casing(f,x0,x1,z0,z1,t=.11):
    bx(f,x0-t,x0,0,.045,z0,z1,TRIM,'paint');bx(f,x1,x1+t,0,.045,z0,z1,TRIM,'paint')
    bx(f,x0-t-.03,x1+t+.03,0,.075,z1,z1+t+.02,TRIM,'paint');bx(f,x0-t-.04,x1+t+.04,0,.1,z0-.08,z0,TRIM,'paint')

def lights(f,x0,x1,z0,z1,nx,nz,d,t=.028,color=TRIM):
    for i in range(1,nx):
        x=x0+(x1-x0)*i/nx;q(f,x-t/2,x+t/2,z0,z1,d,color,'paint')
    for i in range(1,nz):
        z=z0+(z1-z0)*i/nz;q(f,x0,x1,z-t/2,z+t/2,d+.004,color,'paint')

def window(f,o,depth):
    """depth>0: recessed in a cut wall; 0: set on a gable (no hole there)."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];nx,nz=o.get('bars',(2,2))
    if depth:
        f.poly([(x0,depth,z1),(x1,depth,z1),(x1,0,z1),(x0,0,z1)],'paint',TRIM);f.poly([(x0,0,z0),(x1,0,z0),(x1,depth,z0),(x0,depth,z0)],'paint',TRIM)
        f.poly([(x0,depth,z0),(x0,depth,z1),(x0,0,z1),(x0,0,z0)],'paint',TRIM);f.poly([(x1,0,z0),(x1,0,z1),(x1,depth,z1),(x1,depth,z0)],'paint',TRIM)
        d=-depth
    else:d=.008
    q(f,x0,x1,z0,z1,d,GLASS,'glass')
    for a,b,c,e in ((x0,x0+.05,z0,z1),(x1-.05,x1,z0,z1),(x0+.05,x1-.05,z0,z0+.06),(x0+.05,x1-.05,z1-.05,z1)):q(f,a,b,c,e,d+.02,TRIM,'paint')
    if o.get('sash',True):q(f,x0+.05,x1-.05,(z0+z1)/2-.03,(z0+z1)/2+.03,d+.028,TRIM,'paint')
    lights(f,x0+.05,x1-.05,z0+.06,z1-.05,nx,nz if not o.get('sash',True) else nz*2,d+.012)
    casing(f,x0,x1,z0,z1,o.get('t',.11))

def door(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.14;c=o.get('leaf',MAROON)
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],'paint',TRIM)
    f.poly([(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],'paint',TRIM);f.poly([(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)],'paint',TRIM)
    f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'stone',STONE)
    q(f,x0,x1,z0,z1,-dp,c,'paint');w=x1-x0;m=(x0+x1)/2
    if o.get('glazed'):
        q(f,x0+.18,x1-.18,z0+1.0,z1-.2,-dp+.012,GLASS,'glass');lights(f,x0+.18,x1-.18,z0+1.0,z1-.2,2,3,-dp+.02,.025,TRIM)
    else:
        for c0,c1 in ((.18,.75),(.95,1.55),(1.7,1.95)):
            for a,b in ((x0+.12,m-.05),(m+.05,x1-.12)):
                bx(f,a,b,-dp,-dp+.02,z0+c0,z0+c1,shade(c,.85),'paint')
    bx(f,x1-.14,x1-.08,-dp,-dp+.07,z0+.98,z0+1.06,'#2f2d2a','metal')
    casing_t=.13;bx(f,x0-casing_t,x0,0,.05,z0,z1,TRIM,'paint');bx(f,x1,x1+casing_t,0,.05,z0,z1,TRIM,'paint');bx(f,x0-.17,x1+.17,0,.085,z1,z1+.18,TRIM,'paint')

def wall(m,p0,p1,top,ops,lod,color=WH,slot='clapboard',base=.32,corners=True,extra=None):
    """Wall p0->p1 (outside on the right). top: [(x,z)...] along the wall. Openings under the lowest top point are cut."""
    def fn(f,L):
        T=[(min(x,L),z) for x,z in top];zt=min(z for _,z in T)
        cut=[o for o in ops if o['z1']<zt-.06];high=[o for o in ops if o not in cut]
        def upper():
            if max(z for _,z in T)>zt+.02:
                pts=[(0,0,zt),(L,0,zt)]+[(x,0,z) for x,z in reversed(T) if z>zt+.001]
                f.poly(pts,slot,color)
        if lod:
            q(f,0,L,FOOT,zt,0,color,slot);upper()
            for o in ops:
                if (o['x1']-o['x0'])*(o['z1']-o['z0'])>.9:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,o.get('leaf',MAROON) if o.get('door') else GLASS,'paint' if o.get('door') else 'glass')
            return
        xs=sorted({0,L,*[o['x0'] for o in cut],*[o['x1'] for o in cut]})
        for a,b in zip(xs,xs[1:]):
            if b-a<.002:continue
            z=FOOT
            for o in sorted((o for o in cut if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
                q(f,a,b,z,o['z0'],0,color,slot);z=max(z,o['z1'])
            q(f,a,b,z,zt,0,color,slot)
        upper()
        for o in cut:
            if o.get('door'):door(f,o)
            else:window(f,o,.1)
        for o in high:window(f,o,0)
        if base:
            t=0.
            for a,b in sorted((o['x0']-.14,o['x1']+.14) for o in cut if o['z0']<base)+[(L,L)]:
                if a-t>.03:bx(f,t,a,0,.025,FOOT,base,CONC,'concrete','bd')
                t=max(t,b)
        if corners:
            for a,b,z in ((-.012,.16,T[0][1]),(L-.16,L+.012,T[-1][1])):bx(f,a,b,0,.035,base,z-.03,TRIM,'paint','bd')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def win(x,z0,w=.85,h=1.5,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+h,**k)
def dr(x,z0,w=1.0,h=2.1,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+h,door=True,**k)

# ------------------------------------------------------------ roofs
def slab(m,pts,color,slot,lod,edges=(),th=.17):
    """Roof plane (counter-clockwise from above); edges: indices i of sides i->i+1 that get the fascia board."""
    m.poly(pts,slot,color)
    if lod:return
    m.poly([(x,y,z-th) for x,y,z in pts][::-1],'paint',shade(TRIM,.93))
    for i in edges:
        a,b=pts[i],pts[(i+1)%len(pts)]
        m.poly([(a[0],a[1],a[2]-th),(b[0],b[1],b[2]-th),b,a],'paint',TRIM)

def gable_u(m,u0,u1,va,vb,vr,zr,ss,sn,color,lod,slot='roof_seam'):
    """Ridge along u at (vr,zr); eaves at va (south) and vb (north)."""
    zs,zn=zr-ss*(vr-va),zr-sn*(vb-vr)
    slab(m,[(u0,va,zs),(u1,va,zs),(u1,vr,zr),(u0,vr,zr)],color,slot,lod,(0,1,3))
    slab(m,[(u1,vb,zn),(u0,vb,zn),(u0,vr,zr),(u1,vr,zr)],color,slot,lod,(0,1,3))
    if not lod:m.box(u0,u1,vr-.09,vr+.09,zr-.03,zr+.05,'metal',shade(color,.9),'d')

def downpipe(f,x,top,c=TRIM):
    f.tube((x,-.09,.12),(x,-.09,top),.045,n=6,slot='metal',color=c,caps=False);f.tube((x,-.09,.14),(x,-.34,.06),.045,n=6,slot='metal',color=c)

def lantern(f,x,z):
    bx(f,x-.04,x+.04,0,.12,z+.235,z+.27,DARK,'metal');bx(f,x-.09,x+.09,.05,.23,z-.08,z+.22,'#e6d49c','lit_glass','');bx(f,x-.12,x+.12,.02,.26,z+.22,z+.3,DARK,'metal','')

def post(m,u,v,z0,z1,w=.2):
    m.box(u-w/2,u+w/2,v-w/2,v+w/2,z0,z1,'paint',TRIM,'d')
    m.box(u-w/2-.04,u+w/2+.04,v-w/2-.04,v+w/2+.04,z0,z0+.18,'paint',TRIM,'d');m.box(u-w/2-.045,u+w/2+.045,v-w/2-.045,v+w/2+.045,z1-.16,z1-.02,'paint',TRIM,'')

# ------------------------------------------------------------ the house
HU0,HU1,HV0,HV1,HVR,HZR,HS=-33.1,-22.6,-8.1,-.55,-4.325,8.75,.556
def house(m,lod):
    top=HZR-HS*(HVR-HV0)-.04
    # west front: x=0 at the north end
    L=HV1-HV0
    up=[win(HV1-v,4.2,.86,1.55,bars=(3,1)) for v in (-2.1,-4.33,-6.55)]
    low=[win(1.55,.72,1.05,2.2,bars=(2,2)),win(3.55,.72,1.05,2.2,bars=(2,2)),
         dr(5.92,.64,1.08,2.2),win(5.02,.72,.3,2.05,bars=(1,3),t=.05,sash=False),win(6.77,.72,.3,2.05,bars=(1,3),t=.05,sash=False)]
    wall(m,(HU0,HV1),(HU0,HV0),[(0,top),(L,top)],up+low,lod,base=.6,corners=False,
         extra=lambda f,L:(lantern(f,4.55,2.45),bx(f,0,.34,0,.06,.6,5.95,TRIM,'paint','bd'),bx(f,L-.34,L,0,.06,.6,5.95,TRIM,'paint','bd'),
                           bx(f,-.05,L+.05,0,.09,5.95,6.3,TRIM,'paint','bd')))
    # south side: x = u - HU0
    bay=(2.1,4.5)
    up=[win(x,4.2,.8,1.55,bars=(3,1)) for x in (1.3,3.3,7.8,9.55)]
    low=[win(6.6,1.0,.85,1.65,bars=(2,1))]
    def south(f,L):
        bx(f,.55,1.25,0,.2,1.05,2.6,'#9ca0a0','metal');f.tube((.9,-.1,2.6),(.9,-.1,6.0),.03,n=5,slot='metal',color=METAL,caps=False)
        for z in (1.3,1.75,2.2):f.tube((.9,-.2,z),(.9,-.25,z),.14,n=8,slot='glass',color='#c2cacd')
        bx(f,5.35,5.75,0,.16,1.35,2.15,'#9ca0a0','metal')
        casing(f,4.55,5.35,4.2,5.75,.07);bx(f,4.93,4.97,0,.03,4.2,5.75,TRIM,'paint')                  # the blind panel
        n=14;ring=[(6.45+.3*math.cos(i*2*math.pi/n),4.95+.42*math.sin(i*2*math.pi/n)) for i in range(n)]   # oval window
        f.poly([(x,-.02,z) for x,z in ring],'glass',GLASS)
        for (a,za),(b,zb) in zip(ring,ring[1:]+ring[:1]):f.tube((a,-.035,za),(b,-.035,zb),.05,n=5,slot='paint',color=TRIM,caps=False)
        bx(f,6.43,6.47,.02,.04,4.55,5.35,TRIM,'paint');bx(f,6.17,6.73,.02,.042,4.93,4.97,TRIM,'paint')
        bx(f,-.02,L,0,.08,5.95,6.3,TRIM,'paint','bd');downpipe(f,.28,6.2,'#9ca0a0')
    wall(m,(HU0,HV0),(HU1,HV0),[(0,top),(HU1-HU0,top)],up+low,lod,base=.45,extra=south)
    # north (invented)
    zn=HZR-HS*(HV1-HVR)-.04
    ops=[win(x,4.2,.82,1.5,bars=(3,1)) for x in (1.2,3.2,5.25,7.3,9.3)]+[win(x,1.1,.85,1.5,bars=(3,1)) for x in (1.2,3.2,7.3)]+[dr(5.25,.3,.95,2.1,glazed=True,leaf=TRIM)]
    wall(m,(HU1,HV1),(HU0,HV1),[(0,zn),(HU1-HU0,zn)],ops,lod,extra=lambda f,L:(bx(f,0,L,0,.08,5.95,6.3,TRIM,'paint','bd'),
         bx(f,4.55,5.95,0,.8,-.3,.28,STONE,'stone','bd'),downpipe(f,L-.3,6.2)))
    # east gable over the ell
    m.poly([(HU1,HV0,0),(HU1,HV1,0),(HU1,HV1,top),(HU1,HVR,HZR-.12),(HU1,HV0,top)],'clapboard',WH2)
    # tympanum of the pediment and its mouldings
    m.poly([(HU0,HV1,top),(HU0,HV0,top),(HU0,HVR,HZR-.12)],'paint',WH)
    if not lod:
        m.box(HU0-.3,HU0,HV0-.22,HV1+.22,6.28,6.46,'paint',TRIM,'r')
        m.box(HU0-.2,HU0,HV0-.1,HV1+.1,6.46,6.55,'paint',shade(TRIM,.95),'r')
        a,b,c=(HV0+1.15,6.85),(HV1-1.15,6.85),(HVR,HZR-.75)
        for (v0,z0),(v1,z1) in ((a,b),(b,c),(c,a)):m.tube((HU0-.02,v0,z0),(HU0-.02,v1,z1),.055,n=4,slot='paint',color=TRIM,caps=True)
        for s,e in ((-1,HV0-.3),(1,HV1+.3)):                                                      # deep raking cornice
            ze=HZR-HS*abs(e-HVR)-.17
            P=[(HU0-.3,e,ze-.2),(HU0-.3,HVR,HZR-.37),(HU0-.3,HVR,HZR-.17),(HU0-.3,e,ze)]
            m.poly(P if s>0 else P[::-1],'paint',TRIM)
            B=[(HU0-.3,e,ze-.2),(HU0,e,ze-.2),(HU0,HVR,HZR-.37),(HU0-.3,HVR,HZR-.37)]
            m.poly(B if s>0 else B[::-1],'paint',shade(TRIM,.93))
    gable_u(m,HU0-.32,HU1+.2,HV0-.3,HV1+.3,HVR,HZR,HS,HS,ROOF,lod)
    # chimney
    m.box(-27.9,-27.35,HVR-.28,HVR+.28,8.45,9.6,'brick',BRICK,'d')
    if not lod:
        m.box(-27.96,-27.29,HVR-.34,HVR+.34,9.45,9.55,'brick',shade(BRICK,.85),'');m.tube((-27.62,HVR,9.6),(-27.62,HVR,9.95),.11,n=8,slot='metal',color=DARK)

def front_porch(m,lod):
    u0=-34.85;va,vb=HV0,HV1;D=.62
    m.box(u0,HU0,va,vb,D-.14,D,'paint',DECK,'r');m.box(u0+.1,HU0,va+.1,vb-.1,FOOT,D-.14,'paint',shade(WH,.8),'ru')
    for v in (va+.16,-5.85,-3.0,vb-.16):post(m,u0+.14,v,D,3.02) if not lod else m.box(u0+.04,u0+.24,v-.1,v+.1,D,3.02,'paint',TRIM,'du')
    # entablature and low hip
    z0,z1=3.02,3.42
    m.box(u0-.02,u0+.3,va-.04,vb+.04,z0,z1,'paint',TRIM,'u')
    for v in (va-.04,vb-.26):m.box(u0+.3,HU0,v,v+.3,z0,z1,'paint',TRIM,'lru')
    a,b,c,d=u0-.22,va-.24,vb+.24,z1
    A=(a,b,d);B=(a,c,d);C=(HU0,vb,3.85);E=(HU0,va,3.85);A1=(HU0,b,d);B1=(HU0,c,d)
    slab(m,[B,A,E,C],PORCHR,'roof_seam',lod,(0,));slab(m,[A,A1,E],PORCHR,'roof_seam',lod,(0,));slab(m,[B1,B,C],PORCHR,'roof_seam',lod,(0,))
    if lod:return
    m.poly([(u0+.3,va+.26,z0+.14),(u0+.3,vb-.26,z0+.14),(HU0,vb-.26,z0+.14),(HU0,va+.26,z0+.14)],'paint',TRIM)
    # steps before the door bay, with stone cheeks
    for k in range(3):m.box(u0-.32*(k+1),u0-.32*k,-7.6,-5.95,FOOT,D-.155*(k+1),'stone',STONE if k%2 else shade(STONE,1.07),'d')
    for v0 in (-7.84,-5.93):m.box(u0-1.0,u0,v0,v0+.22,FOOT,.34,'stone',shade(STONE,.9),'d')
    for a,b in ((-5.7,-3.15),(-2.85,vb-.3)):m.box(u0+.06,u0+.2,a,b,D+.06,D+.72,'paint',TRIM,'')   # solid rail panels
    m.box(u0+.2,HU0,va+.08,va+.2,D+.06,D+.72,'paint',TRIM,'')
    m.box(HU0-.55,HU0-.12,-3.9,-2.3,D+.4,D+.46,'wood','#b07a3a','')                              # the bench
    for k in range(3):m.box(HU0-.17,HU0-.12,-3.86,-2.34,D+.54+k*.14,D+.63+k*.14,'wood','#b07a3a','')
    for v in (-3.82,-3.1,-2.42):m.box(HU0-.16,HU0-.11,v,v+.04,D+.46,D+.91,'metal',DARK,'d')
    for v in (-3.85,-2.38):m.box(HU0-.53,HU0-.16,v,v+.05,D,D+.39,'metal',DARK,'du')

def bay_window(m,lod):
    cu=HU0+3.3;y=HV0;P=[(cu-1.25,y),(cu-.75,y-.62),(cu+.75,y-.62),(cu+1.25,y)]
    for (a,b),(c,d) in zip(P,P[1:]):
        def fn(f,L):
            q(f,0,L,.72,3.0,0,WH,'clapboard')
            w=.48 if L<1 else .56
            for x in ([L/2] if L<1 else [L/2-.36,L/2+.36]):
                if lod:q(f,x-w/2,x+w/2,1.05,2.75,.02,GLASS,'glass')
                else:window(f,win(x,1.05,w,1.7,bars=(2,1),t=.05),0)
            if not lod:bx(f,0,L,0,.05,.72,.86,TRIM,'paint','b');bx(f,0,L,0,.07,2.86,3.0,TRIM,'paint','b')
        face(m,(a,b),(c,d),fn)
    hub=(cu,y,3.5);E=[(cu-1.38,y,3.0),(cu-.82,y-.76,3.0),(cu+.82,y-.76,3.0),(cu+1.38,y,3.0)]
    for i in range(3):slab(m,[E[i],E[i+1],hub],PORCHR,'roof_seam',lod,(0,),.1)
    low=(cu,y,.18)                                                                              # the curved apron below
    for i in range(3):m.poly([(*P[i],.72),low,(*P[i+1],.72)],'paint',shade(TRIM,.86))

def side_porch(m,lod):
    u0,u1,vw,vf=-25.7,-17.4,-8.02,-10.05;D=.45
    m.box(u0,u1,vf,vw,D-.16,D,'paint',DECK,'b');m.box(u0+.1,u1-.1,vf+.12,vw,FOOT,D-.16,'paint',shade(DARK,1.2),'bu')
    for u in (u0+.15,-23.0,-20.25,u1-.15):
        if lod:m.box(u-.1,u+.1,vf+.07,vf+.27,D,2.75,'paint',TRIM,'du')
        else:post(m,u,vf+.17,D,2.75)
    m.box(u0,u1,vf+.02,vf+.3,2.75,3.05,'paint',TRIM,'u')
    slab(m,[(u0-.2,vf-.22,3.05),(u1+.2,vf-.22,3.05),(u1+.2,vw,3.62),(u0-.2,vw,3.62)],PORCHR,'roof_seam',lod,(0,1,3))
    for u,s in ((u0+.02,-1),(u1-.02,1)):                                                         # the boxed ends
        P=[(u,vw,2.75),(u,vf+.02,2.75),(u,vf+.02,2.92),(u,vw,3.46)]
        m.poly(P if s<0 else P[::-1],'paint',WH)
    if lod:return
    m.box(u0,u1,vf-.34,vf,FOOT,D-.22,'stone',STONE,'d')
    for u,c in ((-24.9,'#4b5a3e'),(-19.4,'#4b5a3e')):                                            # porch seats
        m.box(u-.5,u+.5,-8.75,-8.2,D+.38,D+.5,'paint',c,'');m.box(u-.5,u+.5,-8.3,-8.2,D+.5,D+.95,'paint',c,'')
        for x in (u-.48,u+.42):m.box(x,x+.06,-8.73,-8.23,D,D+.37,'metal',DARK,'du')

# ------------------------------------------------------------ the ell
EU0,EU1,EV0,EV1,EVR,EZR,ES=HU1,-10.2,-7.95,-.45,-4.2,7.65,.555
def ell(m,lod):
    top=EZR-ES*(EVR-EV0)-.04;X=lambda u:u-EU0
    up=[win(X(u),4.25,w,.82,bars=(1,1),sash=False) for u,w in ((-21.3,.7),(-19.3,.75),(-16.7,.9),(-14.2,.9),(-11.8,.9))]
    low=[dr(X(-21.1),.45,.95,2.1,glazed=True,leaf=TRIM),dr(X(-19.6),.45,1.0,2.15,glazed=True),win(X(-18.25),1.25,1.35,1.2,bars=(3,1),sash=False),
         *[win(X(u),.95,.85,1.5,bars=(1,1)) for u in (-16.1,-13.9,-11.7)]]
    wall(m,(EU0,EV0),(EU1,EV0),[(0,top),(EU1-EU0,top)],up+low,lod,
         extra=lambda f,L:(downpipe(f,L-.22,top),lantern(f,X(-20.2),1.9),lantern(f,X(-22.0),1.9),
                           bx(f,X(-17.1),X(-10.9),.6,.95,-.3,.38,STONE,'stone','d'),bx(f,X(-15.6),X(-13.9),0,.42,.28,.4,'#8a7458','wood',''),
                           bx(f,X(-15.45),X(-15.25),.05,.35,-.2,.28,STONE,'stone','d'),bx(f,X(-14.25),X(-14.05),.05,.35,-.2,.28,STONE,'stone','d')))
    zn=EZR-ES*(EV1-EVR)-.04
    ops=[win(x,3.9,.8,1.1,bars=(2,1)) for x in (1.4,3.6,6.0,8.6,11.0)]+[win(x,1.0,.85,1.45,bars=(2,1)) for x in (1.4,3.6,8.6,11.0)]+[dr(6.1,.2,.95,2.1,glazed=True,leaf=TRIM)]
    wall(m,(EU1,EV1),(EU0,EV1),[(0,zn),(EU1-EU0,zn)],ops,lod,extra=lambda f,L:(downpipe(f,.25,zn),bx(f,5.4,6.8,0,.75,-.3,.18,STONE,'stone','bd'),lantern(f,7.0,1.85)))
    for u,s in ((EU1,1),(EU0,-1)):
        P=[(u,EV0,FOOT),(u,EV1,FOOT),(u,EV1,zn),(u,EVR,EZR-.12),(u,EV0,top)]
        if s>0:m.poly(P,'clapboard',WH2)
    gable_u(m,EU0,EU1+.22,EV0-.28,EV1+.25,EVR,EZR,ES,ES,ELLR,lod)
    zs=lambda v:EZR-ES*(EVR-v)
    for i in range(7 if not lod else 1):                                                         # solar panels
        a,b=(-20.4+i*1.12,-19.38+i*1.12) if not lod else (-20.4,-12.6)
        va,vb=-6.9,-5.0
        m.poly([(a,va,zs(va)+.09),(b,va,zs(va)+.09),(b,vb,zs(vb)+.09),(a,vb,zs(vb)+.09)],'glass','#232c38')
        if not lod:
            m.poly([(a,va,zs(va)),(b,va,zs(va)),(b,va,zs(va)+.09),(a,va,zs(va)+.09)],'metal',METAL)
            for u,d in ((a,-1),(b,1)):
                P=[(u,va,zs(va)),(u,vb,zs(vb)),(u,vb,zs(vb)+.09),(u,va,zs(va)+.09)];m.poly(P if d>0 else P[::-1],'metal',METAL)
    if not lod:
        m.tube((-15.3,EVR+.4,EZR-.35),(-15.3,EVR+.4,EZR+.7),.1,n=8,slot='metal',color='#a9adae');m.tube((-15.3,EVR+.4,EZR+.7),(-15.3,EVR+.4,EZR+.82),.17,n=8,slot='metal',color=METAL)

# ------------------------------------------------------------ the low shed with the paired doors
def paired(f,x,w,h,lod):
    """Two white leaves side by side, small panes in their upper part."""
    x0,x1=x-w/2,x+w/2
    if lod:q(f,x0,x1,.05,h,.03,'#c9cac4','paint');q(f,x0+.15,x1-.15,1.45,2.15,.04,GLASS,'glass');return
    casing(f,x0,x1,.05,h,.1)
    for a,b in ((x0,x-.012),(x+.012,x1)):
        q(f,a,b,.05,h,.015,'#dedfd8','paint');q(f,a+.12,b-.12,1.4,2.18,.022,GLASS,'glass');lights(f,a+.12,b-.12,1.4,2.18,3,3,.028,.03)
        bx(f,a+.04,b-.04,0,.035,1.18,1.28,TRIM,'paint');bx(f,a+.04,b-.04,0,.035,.16,.26,TRIM,'paint')
    bx(f,x-.11,x-.05,0,.07,1.02,1.12,DARK,'metal')

def shed(m,lod):
    u0,u1,v0,v1,vr,zr=EU1,-3.25,-7.31,-.43,-4.45,4.05;ss,sn=.45,.32
    zs,zn=zr-ss*(vr-v0)-.04,zr-sn*(v1-vr)-.04
    def south(f,L):
        paired(f,1.45,2.0,2.4,lod);paired(f,5.25,2.0,2.4,lod)
        if not lod:bx(f,2.9,3.7,0,.04,1.5,1.8,'#3a3d38','paint')
    wall(m,(u0,v0),(u1,v0),[(0,zs),(u1-u0,zs)],[],lod,base=.12,extra=south)
    wall(m,(u1,v1),(u0,v1),[(0,zn),(u1-u0,zn)],[win(1.6,1.0,.8,1.0,bars=(3,2),sash=False),dr(3.7,.15,.95,2.1,leaf='#cfd0ca'),win(5.5,1.0,.8,1.0,bars=(3,2),sash=False)],lod)
    slab(m,[(u0,v0-.3,zr-ss*(vr-v0+.3)),(u1,v0-.3,zr-ss*(vr-v0+.3)),(u1,vr,zr),(u0,vr,zr)],BARNR,'roof_seam',lod,(0,))
    slab(m,[(u1,v1+.25,zr-sn*(v1+.25-vr)),(u0,v1+.25,zr-sn*(v1+.25-vr)),(u0,vr,zr),(u1,vr,zr)],BARNR,'roof_seam',lod,(0,))

# ------------------------------------------------------------ the barn
BU0,BU1,BV0,BV1,BUR,BZR,BS=-3.25,9.3,-7.37,8.25,2.9,9.92,.65
def bz(u):return BZR-BS*abs(u-BUR)
def dial(f,x,z):
    """The dial drawn on the gable: a fan of dark lines from a pin down to a row of hour marks."""
    n=9
    bx(f,x-.035,x+.035,0,.09,z-.04,z+.04,DARK,'metal')
    for i in range(n):
        t=(i/(n-1)-.5)*2;x1,z1=x+t*1.0,z-1.0+.12*t*t
        f.tube((x,-.014,z),(x1,-.014,z1),.012,n=4,slot='metal',color=DARK,caps=False)
        bx(f,x1-.035,x1+.035,0,.015,z1-.18,z1-.05,DARK,'paint')
    f.tube((x-1.1,-.014,z),(x+1.1,-.014,z),.014,n=4,slot='metal',color=DARK,caps=False)
    f.tube((x,-.02,z),(x+.12,-.3,z+.45),.018,n=4,slot='metal',color=DARK)

def barn(m,lod):
    L=BU1-BU0;X=lambda u:u-BU0;eave=min(bz(BU0),bz(BU1))-.05
    T=[(0,bz(BU0)-.05),(X(BUR),BZR-.08),(L,bz(BU1)-.05)]
    def south(f,L):
        xr=X(BUR)
        if not lod:
            for a,b in ((0,6.55),(9.65,L)):bx(f,a,b,0,.05,eave-.12,eave+.02,TRIM,'paint','b')
            bx(f,6.55,9.65,0,.05,eave-.12,eave+.02,TRIM,'paint','b')
        # sliding doors: the doorway, one leaf shut, one pushed aside
        q(f,6.75,9.75,.02,3.55,.008,'#1d1b19','wood')
        for a,b,d in ((6.7,8.25,.07),(8.75,10.25,.11)):
            bx(f,a,b,d-.05,d,.06,3.55,'#dcddd6','paint')
            if lod:continue
            for c,e in ((a,a+.11),(b-.11,b)):bx(f,c,e,d,d+.025,.06,3.55,TRIM,'paint')
            for c,e in ((.06,.2),(1.72,1.86),(3.41,3.55)):bx(f,a+.11,b-.11,d,d+.022,c,e,TRIM,'paint')
            for c,e in ((.2,1.72),(1.86,3.41)):
                f.tube((a+.11,-d-.012,c),(b-.11,-d-.012,e),.05,n=4,slot='paint',color=TRIM,caps=False)
        bx(f,6.5,11.0,.02,.17,3.58,3.66,METAL,'metal')
        if lod:
            q(f,6.95,9.55,3.8,4.2,.02,GLASS,'glass');q(f,11.75,12.45,0,4.7,.03,DARK,'metal');q(f,xr-.35,xr+.35,7.55,8.75,.03,GLASS,'glass');return
        window(f,win(8.25,3.82,2.6,.36,bars=(9,1),sash=False,t=.08),0)
        bx(f,11.75,12.45,.06,.14,.05,4.75,'#35383a','metal_panel','');bx(f,11.6,12.55,.02,.2,4.78,4.86,METAL,'metal')
        window(f,win(3.2,1.55,1.05,.75,bars=(3,2),sash=False,t=.09),0)
        window(f,win(xr,7.55,.72,1.2,bars=(2,2),t=.09),0)
        bx(f,xr-.45,xr+.45,0,.06,8.87,8.95,TRIM,'paint')
        dial(f,xr+.2,7.1)
    wall(m,(BU0,BV0),(BU1,BV0),[(0,eave),(L,eave)],[],lod,color=BOARD,slot='board_batten',base=0,corners=False)
    def sgable(f,L):
        f.poly([(0,0,eave),(L,0,eave),(L,0,T[2][1]),(X(BUR),0,T[1][1]),(0,0,T[0][1])],'clapboard',WH)
        if not lod:
            for a,b in ((-.04,.18),(L-.18,L+.04)):bx(f,a,b,0,.04,0,eave,TRIM,'paint','bd')
        south(f,L)
    face(m,(BU0,BV0),(BU1,BV0),sgable)
    # north gable (invented), above and behind the lean-to
    wall(m,(BU1,BV1),(BU0,BV1),[(0,bz(BU1)-.05),(BU1-BUR,BZR-.08),(L,bz(BU0)-.05)],
         [win(BU1-BUR,6.9,.75,1.1,bars=(2,2))],lod,color=BOARD,slot='board_batten',base=0,corners=False)
    # west wall: all of it, the shed roof hides its lower south part
    zw=bz(BU0)-.05
    ops=[win(BV1-v,1.3,.95,.8,bars=(3,2),sash=False) for v in (5.8,2.6)]+[dr(BV1-.9,.1,1.0,2.15,leaf='#cfd0ca')]
    wall(m,(BU0,BV1),(BU0,BV0),[(0,zw),(BV1-BV0,zw)],ops,lod,color=BOARD,slot='board_batten',base=.2,corners=False,extra=lambda f,L:None if lod else lantern(f,BV1-1.85,2.2))
    ze=bz(BU1)-.05
    wall(m,(BU1,BV0),(BU1,BV1),[(0,ze),(BV1-BV0,ze)],[win(1.6,1.3,.9,.8,bars=(3,2),sash=False)],lod,color=BOARD,slot='board_batten',base=.2,corners=False)
    # roof
    ua,ub,va,vb=BU0-.38,BU1+.32,BV0-.35,BV1+.25
    slab(m,[(ua,vb,bz(ua)),(ua,va,bz(ua)),(BUR,va,BZR),(BUR,vb,BZR)],BARNR,'roof_seam',lod,(0,1,3),.18)
    slab(m,[(ub,va,bz(ub)),(ub,vb,bz(ub)),(BUR,vb,BZR),(BUR,va,BZR)],BARNR,'roof_seam',lod,(0,1,3),.18)
    if lod:return
    m.box(BUR-.1,BUR+.1,va,vb,BZR-.03,BZR+.06,'metal',shade(BARNR,.9),'d')
    for i in range(14):                                                                         # brackets under the west eave
        v=BV0+.25+i*1.15
        m.box(ua+.04,BU0,v-.05,v+.05,bz(ua)-.3,bz(ua)-.17,'paint',TRIM,'r')
        m.tube((BU0-.02,v,zw-.55),(ua+.1,v,bz(ua)-.28),.035,n=4,slot='paint',color=TRIM,caps=False)

def lean_to(m,lod):
    u0,u1,v0,v1=BU0,9.05,BV1,11.55;zh,zl=4.32,4.32-.44*(v1-v0)
    wall(m,(u1,v1),(u0,v1),[(0,zl-.04),(u1-u0,zl-.04)],[win(x,1.0,.8,.75,bars=(3,2),sash=False) for x in (2.0,5.2,8.4)]+[dr(10.8,.1,1.0,2.1,leaf='#cfd0ca')],
         lod,color=BOARD,slot='board_batten',base=.2)
    for p0,p1,za,zb in (((u0,v1),(u0,v0),zl,zh),((u1,v0),(u1,v1),zh,zl)):
        wall(m,p0,p1,[(0,za-.04),(v1-v0,zb-.04)],[],lod,color=BOARD,slot='board_batten',base=.2)
    slab(m,[(u1+.22,v1+.25,zl-.11),(u0-.22,v1+.25,zl-.11),(u0-.22,v0,zh),(u1+.22,v0,zh)],BARNR,'roof_seam',lod,(0,1,3))

# ------------------------------------------------------------ the east wing
WU0,WU1,WV0,WV1,WVR,WZR=BU1,26.72,-3.65,8.18,2.32,5.9
def wing(m,lod):
    ss,sn=.52,.50;zs,zn=WZR-ss*(WVR-WV0)-.04,WZR-sn*(WV1-WVR)-.04;L=WU1-WU0
    s=[win(x,.95,.78,.82,bars=(2,2),sash=False) for x in (1.3,3.7,6.1,8.5,10.9,13.3)]+[dr(15.9,.08,1.0,2.1,leaf='#cfd0ca',glazed=True)]
    wall(m,(WU0,WV0),(WU1,WV0),[(0,zs),(L,zs)],s,lod,base=.3,extra=lambda f,L:None if lod else (downpipe(f,L-.25,zs),lantern(f,15.0,1.9)))
    wall(m,(WU1,WV1),(WU0,WV1),[(0,zn),(L,zn)],[win(x,.95,.78,.82,bars=(2,2),sash=False) for x in (1.6,4.4,7.2,10.0,12.8,15.6)],lod,base=.3)
    H=WV1-WV0
    wall(m,(WU1,WV0),(WU1,WV1),[(0,zs),(WVR-WV0,WZR-.1),(H,zn)],[dr(3.4,.08,1.6,2.15,leaf='#cfd0ca'),win(8.3,1.0,.85,.9,bars=(2,2),sash=False),win(WVR-WV0,3.6,.7,.8,bars=(2,2),sash=False)],lod,base=.3)
    gable_u(m,WU0,WU1+.18,WV0-.2,WV1+.2,WVR,WZR,ss,sn,BARNR,lod)
    for u in (14.5,21.0):                                                                        # ridge ventilators
        m.box(u-.32,u+.32,WVR-.32,WVR+.32,WZR-.2,WZR+.55,'metal_panel','#8f9495','d')
        if not lod:
            m.tube((u,WVR,WZR+.55),(u,WVR,WZR+.72),.2,n=10,slot='metal',color=METAL,caps=False)
            m.tube((u,WVR,WZR+.72),(u,WVR,WZR+.95),.46,.04,n=10,slot='metal',color='#777c7e')

def draw(m,b,lod,pieces):
    house(m,lod);front_porch(m,lod);bay_window(m,lod);side_porch(m,lod);ell(m,lod);shed(m,lod);barn(m,lod);lean_to(m,lod);wing(m,lod)

draw.angle=-7.2
build=turned(draw)
