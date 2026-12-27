"""Amherst Crossing, the small plaza with Florence Bank on College Street (Route 9) in East Amherst (toa-9049), 2002.
One storey: a porch of paired brick piers before five shop fronts, the bank's gabled portico on white columns at the
east end, its drive-up canopy with a cupola, and grey shingle roofs round a flat deck with a white railing.

MEASURED  Outline from records/buildings.json (frame turned -1.27 degrees). Laser scan: eaves 5.15 m, roof pitch 0.63,
          deck 5.27 with the rim top at 7.0 and the railing to 7.85; hip roof of the bank end u 4.9..21.4 with its ridge
          at 10.33; portico gable ridge 8.48; canopy hip ridge 7.45; cupola top 9.7; six roof units. Heights and widths
          of doors, transoms, piers, sign band and cornice scaled from a photo of the shop fronts.
FOUND     Plaza name, year 2002, Florence Bank as anchor, drive-up at this branch:
          the New England Commercial Property listing site (its address holds a street number, so it is left out)
          https://www.florencebank.com/amherst (with a photo: portico, white columns, sign, canopy, cupola)
          Photos of the shop fronts, piers, signs and railing: commercial lease listings for this plaza
          (MLS listing photos; web addresses left out here because they hold street numbers).
          Roof plan, units, drive lanes: MassGIS aerial imagery of 2021 and 2023.
INFERRED  Which shop bay is which; the bank's window places from the oblique photo; canopy pier places.
MADE UP   The whole south (back) side and west side: doors, windows, meters, condensers, lamps, downspouts; the drive-up
          window and teller unit; details of the bank's east wall; blank sign panels where no present name is known.
          The bank's monogram in the gable is left off (no logos).
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import turned
import common_east_parts as P
from common_east_parts import rect,bx,q,face,bar
from letters import sign

NAME='cloud_east_amherst_crossing';IDS=['toa-9049'];A=-1.27;FOOT=-.6
STUC='#b4a98f';STUC2='#aa9f86';TRIM='#bfb59c';CORN='#c8bea5';BRICK='#ae6553';BRICK2='#9b5442';ROOF='#55585d';ROOF2='#5b5f64'
MEMB='#44474a';WHITE='#e2e4e1';FR='#d9dcda';GLASS='#2a343b';BLUE='#1f3d7a';METAL='#8b9094';IRON='#303234';CONC='#a5a29a';UNIT='#b9bcba'

E=5.15;S=.63                                  # eave height and pitch (rise per metre) of every roof
U0,U1,V0,VF=-25.05,21.37,-12.85,11.6          # eave lines: west, east, south, front
HU=4.94;HN=12.5;HM=(HU+U1)/2;HR=E+S*(U1-HU)/2 # the hip roof of the bank end
DECK=5.27;TOP=7.0;IN=(TOP-E)/S                # rim: inset of its top edge
WALL=9.3                                      # shop wall behind the porch
SOF=3.55                                      # porch soffit

# ------------------------------------------------------------ roofs
def slab(m,pts,color,lod,eaves=(),slot='roof_asphalt'):
    m.poly(pts,slot,color)
    if lod:return
    for i in eaves:
        a,b=pts[i],pts[(i+1)%len(pts)]
        m.poly([(a[0],a[1],a[2]-.16),(b[0],b[1],b[2]-.16),b,a],'wood',CORN)

def pipe(m,a,b,r,color,n=6):m.tube(a,b,r,n=n,slot='metal',color=color,caps=False)

def roofs(m,lod):
    zt=TOP;u_in=U0+IN;s_in=V0+IN;n_in=VF-IN;nx=HU+IN;sx=HU+IN
    slab(m,[(U0,VF,E),(U0,V0,E),(u_in,s_in,zt),(u_in,n_in,zt)],ROOF2,lod,(0,))
    slab(m,[(U0,V0,E),(HU,V0,E),(sx,s_in,zt),(u_in,s_in,zt)],ROOF,lod,(0,))
    slab(m,[(HU,VF,E),(U0,VF,E),(u_in,n_in,zt),(nx,n_in,zt)],ROOF,lod,(0,))
    # inner faces of the rim, down to the deck
    for a,b in (((u_in,n_in),(u_in,s_in)),((u_in,s_in),(sx,s_in)),((nx,n_in),(u_in,n_in))):
        m.poly([(a[0],a[1],DECK),(b[0],b[1],DECK),(b[0],b[1],zt),(a[0],a[1],zt)][::-1],'roof_membrane',MEMB)
    m.poly([(u_in,s_in,DECK),(HU+.2,s_in,DECK),(HU+.2,n_in,DECK),(u_in,n_in,DECK)],'roof_membrane',MEMB)
    # hip roof of the bank end
    w=(U1-HU)/2;r0,r1=V0+w,HN-w
    slab(m,[(HU,HN,E),(HU,V0,E),(HM,r0,HR),(HM,r1,HR)],ROOF2,lod)
    slab(m,[(U1,V0,E),(U1,HN,E),(HM,r1,HR),(HM,r0,HR)],ROOF,lod,(0,))
    slab(m,[(HU,V0,E),(U1,V0,E),(HM,r0,HR)],ROOF2,lod,(0,))
    slab(m,[(U1,HN,E),(HU,HN,E),(HM,r1,HR)],ROOF,lod,(0,))
    # portico gable running into the hip
    g0,g1,gm=8.01,18.4,13.2;gz=E+S*(g1-g0)/2
    slab(m,[(g1,7.0,E),(g1,15.0,E),(gm,15.0,gz),(gm,7.0,gz)],ROOF,lod,(0,1))
    slab(m,[(g0,15.0,E),(g0,7.0,E),(gm,7.0,gz),(gm,15.0,gz)],ROOF2,lod,(0,3))
    m.poly([(g1-.25,14.7,E),(g0+.25,14.7,E),(gm,14.7,gz-.17)],'stucco',STUC)
    # canopy hip over the drive-up lane
    a,b,c=-1.83,6.54,2.36;cz=7.45;ue=28.38;ur=24.8
    slab(m,[(ue,b,E),(21.0,b,E),(21.0,c,cz),(ur,c,cz)],ROOF,lod,(0,))
    slab(m,[(21.0,a,E),(ue,a,E),(ur,c,cz),(21.0,c,cz)],ROOF2,lod,(0,))
    slab(m,[(ue,a,E),(ue,b,E),(ur,c,cz)],ROOF2,lod,(0,))
    if lod:return
    # ridge caps and gutters
    for p,qq in (((HM,r0,HR),(HM,r1,HR)),((gm,7.6,gz),(gm,15.0,gz)),((21.6,c,cz),(ur,c,cz))):pipe(m,p,qq,.07,ROOF2,5)
    for p,qq in (((HM,r0,HR),(U1,V0,E)),((HM,r0,HR),(HU,V0,E)),((HM,r1,HR),(U1,HN,E)),((ur,c,cz),(ue,a,E)),((ur,c,cz),(ue,b,E)),
                 ((U0,V0,E),(u_in,s_in,zt)),((U0,VF,E),(u_in,n_in,zt))):pipe(m,p,qq,.06,'#46494e',5)
    for p,qq in (((U0,VF,E),(8.0,VF,E)),((U0,V0,E),(U1,V0,E)),((U0,V0,E),(U0,VF,E))):
        d=(0,.06,-.06) if p[1]>0 and qq[1]>0 else (0,-.06,-.06) if p[1]<0 and qq[1]<0 else (-.06,0,-.06)
        pipe(m,[p[i]+d[i] for i in range(3)],[qq[i]+d[i] for i in range(3)],.07,WHITE,6)

def railing(m,lod):
    """White railing on the rim top, west, south and front."""
    z=TOP;a=U0+IN+.05;s=V0+IN+.05;n=VF-IN-.05
    runs=(((HU+IN-.1,n),(a,n)),((a,n),(a,s)),((a,s),(HU+IN-.1,s)))
    for j,((x0,y0),(x1,y1)) in enumerate(runs):
        L=math.dist((x0,y0),(x1,y1))
        def fn(f,L):
            if lod:q(f,0,L,z+.66,z+.82,0,WHITE,'wood');f.poly([(L,0,z+.66),(0,0,z+.66),(0,0,z+.82),(L,0,z+.82)],'wood',WHITE);return
            for c0,c1 in ((.12,.2),(.72,.8)):bx(f,.04 if j==1 else 0,L-.04 if j==1 else L,-.035,.035,z+c0,z+c1,WHITE,'wood','')
            k=round(L/.24)
            for i in range(1,k):
                x=L*i/k
                for y,dx in ((-.02,(x-.025,x+.025)),(.02,(x+.025,x-.025))):
                    f.poly([(dx[0],y,z+.2),(dx[1],y,z+.2),(dx[1],y,z+.72),(dx[0],y,z+.72)],'wood',WHITE)
            k=max(1,round(L/3.1))
            for i in (range(1,k) if j==1 else range(k+1)):
                x=L*i/k;bx(f,x-.08,x+.08,-.08,.08,z-.05,z+.9,WHITE,'wood','d');bx(f,x-.11,x+.11,-.11,.11,z+.9,z+.96,WHITE,'wood','d')
        face(m,(x0,y0),(x1,y1),fn)

def units(m,lod):
    for u,v,w,d,h in ((-16.4,-4.0,2.0,1.6,1.0),(-12.9,-3.9,2.0,1.6,1.0),(-6.8,-3.75,2.0,1.7,1.0),(-3.2,-3.7,2.0,1.7,1.0),(1.65,-3.6,2.1,1.7,1.0),(-.45,1.7,2.6,2.1,1.45)):
        m.box(u-w/2,u+w/2,v-d/2,v+d/2,DECK,DECK+h,'metal_panel',UNIT,'d')
        if lod:continue
        m.box(u-w/2-.08,u+w/2+.08,v-d/2-.08,v+d/2+.08,DECK,DECK+.14,'metal',IRON,'d')
        m.tube((u-.35,v,DECK+h),(u-.35,v,DECK+h+.08),.42,n=10,slot='metal',color='#565b5d')
        for i in range(4):
            z=DECK+.3+i*.14;m.box(u-w*.4,u+w*.1,v-d/2-.02,v-d/2,z,z+.06,'metal','#6d7275','b')
    if lod:return
    for u,v in ((-19.5,3),(-9.5,4.5),(3.5,-7),(-17.2,-6.6),(4.4,7.1)):
        pipe(m,(u,v,DECK),(u,v,DECK+.55),.09,METAL,8);m.lathe([(.16,DECK+.52),(.16,DECK+.6),(.02,DECK+.66)],n=8,center=(u,v),slot='metal',color=METAL)

def cupola(m,lod):
    u,v=23.0,2.36
    m.box(u-.72,u+.72,v-.72,v+.72,6.8,7.75,'stucco',STUC,'d')
    m.box(u-.6,u+.6,v-.6,v+.6,7.75,8.65,'stucco',STUC,'d')
    z0,z1,h=8.72,9.65,.82
    C=[(u-h,v-h),(u+h,v-h),(u+h,v+h),(u-h,v+h)]
    for i in range(4):m.poly([(*C[i],z0),(*C[(i+1)%4],z0),(u,v,z1)],'roof_asphalt',ROOF2)
    m.box(u-h,u+h,v-h,v+h,8.6,8.72,'wood',CORN,'')
    if lod:return
    m.box(u-.8,u+.8,v-.8,v+.8,7.72,7.84,'wood',CORN,'')
    for i,(a,b) in enumerate(((( u-.6,v-.6),(u+.6,v-.6)),((u+.6,v-.6),(u+.6,v+.6)),((u+.6,v+.6),(u-.6,v+.6)),((u-.6,v+.6),(u-.6,v-.6)))):
        def fn(f,L):
            for x in (.34,.86):
                q(f,x-.17,x+.17,7.98,8.45,.012,GLASS,'glass')
                for x0,x1,za,zb in ((x-.21,x-.17,7.94,8.49),(x+.17,x+.21,7.94,8.49),(x-.17,x+.17,7.94,7.98),(x-.17,x+.17,8.45,8.49),(x-.015,x+.015,7.98,8.45),(x-.17,x+.17,8.2,8.23)):
                    bx(f,x0,x1,0,.03,za,zb,WHITE,'wood')
        face(m,a,b,fn)
    pipe(m,(u,v,9.6),(u,v,10.0),.025,IRON,5)

# ------------------------------------------------------------ porch: piers, entablature, soffit
def pier(m,u,v,w,lod,top=SOF):
    h=w/2
    m.box(u-h,u+h,v-h,v+h,FOOT,top,'brick',BRICK,'du')
    if lod:return
    for z0,z1,e,c in ((top-.3,top-.02,.035,BRICK2),(top-.09,top,.06,BRICK),(1.92,2.0,.015,BRICK2)):m.box(u-h-e,u+h+e,v-h-e,v+h+e,z0,z1,'brick',c,'')

def pair(m,u,lod,v=11.0):
    for s in (-.4,.4):pier(m,u+s,v,.68,lod)
    m.box(u-.82,u+.82,v-.42,v+.42,FOOT,.58,'brick',BRICK,'d')
    if not lod:m.box(u-.86,u+.86,v-.46,v+.46,.58,.66,'brick',BRICK2,'')

PROF=((-.7,SOF),(.05,SOF),(.05,3.65),(0,3.65),(0,4.45),(.09,4.45),(.09,4.62),(.04,4.62),(.04,4.82),(.18,4.82),(.18,4.96),(.24,4.96),(.24,E-.03),(-.5,E-.03))
def entablature(m,path,lod):
    """Frieze and stepped cornice from the soffit to the eave, mitred along the frieze face line path (outside right)."""
    def nrm(a,b):L=math.dist(a,b);return ((b[1]-a[1])/L,-(b[0]-a[0])/L)
    N=[nrm(a,b) for a,b in zip(path,path[1:])];M=[N[0]]
    for a,b in zip(N,N[1:]):k=1+a[0]*b[0]+a[1]*b[1];M.append(((a[0]+b[0])/k,(a[1]+b[1])/k))
    M.append(N[-1])
    def at(i,d,z):return (path[i][0]+M[i][0]*d,path[i][1]+M[i][1]*d,z)
    prof=((-.7,SOF),(0,SOF),(0,E-.03),(-.5,E-.03)) if lod else PROF
    for i in range(len(path)-1):
        for (d0,z0),(d1,z1) in zip(prof,prof[1:]+prof[:1]):
            col=TRIM if d0==d1 and d0<.05 else CORN
            m.poly([at(i,d0,z0),at(i+1,d0,z0),at(i+1,d1,z1),at(i,d1,z1)],'stucco',col)
    m.poly([at(0,d,z) for d,z in prof][::-1],'stucco',TRIM)
    m.poly([at(len(path)-1,d,z) for d,z in prof],'stucco',TRIM)

def signpanel(m,cu,v,text,lod,h=.3,w=4.2):
    """Board on the frieze of the front (faces +v)."""
    m.box(cu-w/2,cu+w/2,v,v+.04,3.76,4.34,'paint','#beb6a2','')
    if text:sign(m,text,cu,v+.04,3.92,h,math.pi,.025,'paint',BLUE,'serif',lod=lod)

# ------------------------------------------------------------ shop fronts
def arch_z(x,half,z0=2.72,rise=.45):return z0+rise*(1-(x/half)**2)

def storefront(f,c,lod):
    """Double glass door between two gridded sidelights under a segmental arch of three transoms. Cuts nothing: the wall
    strip leaves a rectangle c+-2.1, 0..3.17 which is filled here."""
    H=2.1
    if lod:
        q(f,c-H,c+H,FOOT,3.17,0,STUC,'stucco');q(f,c-1.95,c+1.95,.05,2.75,.03,GLASS,'glass');return
    xs=[-H+2*H*i/14 for i in range(15)]
    for a,b in zip(xs,xs[1:]):
        za,zb=arch_z(a,H),arch_z(b,H)
        f.poly([(c+a,0,za),(c+b,0,zb),(c+b,0,3.17),(c+a,0,3.17)],'stucco',STUC)
        f.poly([(c+a,0,za),(c+a,.14,za),(c+b,.14,zb),(c+b,0,zb)],'stucco',TRIM)
        f.poly([(c+a,.14,0),(c+b,.14,0),(c+b,.14,zb),(c+a,.14,za)],'glass',GLASS)
        P.bar(f,(c+a,za+.1),(c+b,zb+.1),.13,-.045,TRIM,'wood')
    for s in (-1,1):
        x=c+s*H
        f.poly([(x,0,0),(x,.14,0),(x,.14,2.72),(x,0,2.72)] if s<0 else [(x,.14,0),(x,0,0),(x,0,2.72),(x,.14,2.72)],'stucco',TRIM)
        bx(f,x-.07,x+.07,0,.05,0,2.82,TRIM,'wood')
    y=.1
    def r(x0,x1,z0,z1,color=FR,d=y):q(f,c+x0,c+x1,z0,z1,-d,color,'metal')
    for a,b in ((-2.1,-2.02),(-1.06,-.93),(.93,1.06),(2.02,2.1)):r(a,b,0,2.45)
    r(-2.1,2.1,2.45,2.55,d=.096)
    for x0,x1 in ((-2.02,-1.06),(1.06,2.02)):
        r(x0,x1,0,.14)
        for i in (1,2):x=x0+(x1-x0)*i/3;r(x-.014,x+.014,.14,2.45,d=.105)
        for i in range(1,6):z=.14+2.31*i/6;r(x0,x1,z-.014,z+.014,d=.108)
    for x0,x1 in ((-.93,0),(0,.93)):
        for a,b in ((x0+.01,x0+.09),(x1-.09,x1-.01)):r(a,b,0,2.16,d=.085)
        r(x0+.09,x1-.09,0,.2,d=.085);r(x0+.09,x1-.09,2.06,2.16,d=.085);r(x0+.09,x1-.09,1.05,1.09,d=.09)
        h=x1-.17 if x1<=.01 else x0+.13
        bx(f,c+h,c+h+.04,-.085,-.03,.9,1.3,METAL,'metal')
    r(-.93,.93,2.16,2.45,d=.104)
    r(-.82,.82,2.2,2.4,GLASS,d=.09)
    # transoms: centre light and two curved side lights
    for a,b in ((-1.05,-.97),(.97,1.05)):r(a,b,2.55,arch_z(a,H),d=.098)
    for x0,x1 in ((-2.1,-1.05),(-.97,.97),(1.05,2.1)):
        n=max(2,round((x1-x0)/.32))
        for i in range(1,n):
            x=x0+(x1-x0)*i/n;r(x-.012,x+.012,2.55,arch_z(x,H)-.03,d=.11)
        xx=[x0+(x1-x0)*i/6 for i in range(7)]
        for a,b in zip(xx,xx[1:]):
            P.bar(f,(c+a,arch_z(a,H)-.035),(c+b,arch_z(b,H)-.035),.07,.097,FR,'metal')
        P.bar(f,(c+x0,2.76),(c+x1,2.76),.024,.107,FR,'metal')
    bx(f,c-.93,c+.93,-.13,.02,-.02,.02,METAL,'metal')
    # lamp above the arch
    bx(f,c-.09,c+.09,0,.1,3.28,3.44,IRON,'metal');bx(f,c-.06,c+.06,.1,.14,3.3,3.4,'#d8d2b4','glass')

def front(m,lod):
    pitch=6.5;centres=[-20.95+pitch*i for i in range(5)]     # west to east
    x0=8.01
    def fn(f,L):
        xs=sorted(x0-c for c in centres);prev=0
        for x in xs:
            q(f,prev,x-2.1,FOOT,SOF+.05,0,STUC,'stucco');q(f,x-2.1,x+2.1,3.17,SOF+.05,0,STUC,'stucco')
            if not lod:q(f,x-2.1,x+2.1,FOOT,0,0,STUC2,'stucco')
            storefront(f,x,lod);prev=x+2.1
        q(f,prev,L,FOOT,SOF+.05,0,STUC,'stucco')
        if lod:return
        edges=[0]+[v for x in xs for v in (x-2.22,x+2.22)]+[L]
        for a,b in zip(edges[::2],edges[1::2]):
            if b-a<.1:continue
            bx(f,a,b,0,.04,.0,.36,TRIM,'stucco');bx(f,a,b,0,.035,2.38,2.45,TRIM,'stucco')
    face(m,(x0,WALL),(-24.8,WALL),fn)
    # soffit, recessed lights and the walk under the porch
    m.poly([(-24.8,WALL,SOF+.04),(-24.8,10.75,SOF+.04),(8.0,10.75,SOF+.04),(8.0,WALL,SOF+.04)],'stucco',STUC)
    m.box(-25.0,8.0,WALL,11.55,FOOT,.012,'concrete',CONC,'d')
    if not lod:
        for c in centres:
            for du in (-1.6,1.6):m.box(c+du-.14,c+du+.14,9.95,10.23,SOF-.005,SOF+.02,'metal','#d9d6c4','')
    # piers and the frieze with its boards
    for i in range(6):pair(m,-24.17+6.5*i if i<5 else 8.45,lod)
    entablature(m,[(8.14,11.35),(-24.9,11.35),(-24.9,WALL+.03)],lod)
    for c,t in zip(centres,('AMHERST FITNESS','','CHIROPRACTIC','','')):
        signpanel(m,c,11.35,t,lod,w=4.6)
    if lod:return
    # accessible parking sign on its post
    pipe(m,(-6.0,11.75,FOOT),(-6.0,11.75,1.9),.035,METAL)
    m.box(-6.17,-5.83,11.73,11.77,1.45,1.9,'paint','#2a5ca0','')
    for t,z,h in (('HANDICAP',1.72,.055),('PARKING',1.57,.055)):sign(m,t,-6.0,11.77,z,h,math.pi,.008,'paint',WHITE)

# ------------------------------------------------------------ plain walls with windows (bank, west, back)
def sash(f,o,lod_=0):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if o.get('kind')=='steel':
        P.reveals(f,o,.1,TRIM,'metal',o.get('leaf','#8f877a'),'metal')
        for a,b in ((x0-.08,x0),(x1,x1+.08)):bx(f,a,b,0,.04,z0,z1+.08,TRIM,'metal')
        bx(f,x0,x1,0,.04,z1,z1+.08,TRIM,'metal');bx(f,x1-.22,x1-.1,-.1,-.04,z0+.98,z0+1.06,METAL,'metal')
        bx(f,x0-.15,x1+.15,0,.55,z0-.14,z0-.01,CONC,'concrete');bx(f,x0-.05,x1+.05,0,.28,z1+.2,z1+.28,IRON,'metal','')
        return
    P.reveals(f,o,.14,TRIM,'wood',GLASS)
    y=-.11
    for a,b in ((x0,x0+.07),(x1-.07,x1)):q(f,a,b,z0,z1,y,FR,'wood')
    for a,b in ((z0,z0+.07),(z1-.07,z1)):q(f,x0+.07,x1-.07,a,b,y,FR,'wood')
    n=o.get('n',4)
    for i in range(1,n):x=x0+(x1-x0)*i/n;q(f,x-.016,x+.016,z0+.07,z1-.07,y+.004,FR,'wood')
    for i in (1,2):z=z0+(z1-z0)*i/3;q(f,x0+.07,x1-.07,z-.016,z+.016,y+.007,FR,'wood')
    for a,b,c,d in ((x0-.1,x0,z0,z1),(x1,x1+.1,z0,z1),(x0-.1,x1+.1,z1,z1+.12)):bx(f,a,b,0,.045,c,d,WHITE,'wood')
    bx(f,x0-.14,x1+.14,0,.1,z0-.09,z0,CORN,'stone')

def plain(m,p0,p1,ops,lod,top=E-.05,extra=None,band=True):
    def fn(f,L):
        P.wall(f,L,FOOT,top,lambda x,z:STUC,ops,lod,'stucco',sash)
        if lod:return
        steel=sorted((o['x0']-.15,o['x1']+.15) for o in ops if o.get('kind')=='steel');prev=0
        for a,b in steel+[(L,L)]:
            if a>prev:bx(f,prev,a,0,.04,.0,.36,TRIM,'stucco')
            prev=b
        if band:
            bx(f,0,L,0,.05,3.55,3.66,CORN,'wood');bx(f,0,L,0,.12,E-.42,E-.2,CORN,'wood');bx(f,0,L,0,.22,E-.2,E-.04,CORN,'wood')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.05,z-.06,z+.2,IRON,'metal');bx(f,x-.1,x+.1,.05,.22,z-.02,z+.16,'#d8d2b4','glass');bx(f,x-.13,x+.13,.02,.25,z+.16,z+.21,IRON,'metal','')

def bank(m,lod):
    # wall behind the portico and at the east corner
    X=21.1;vb=11.45
    def x(u):return X-u
    ops=[rect(x(10.9),1.7,.95,2.45,n=5),rect(x(17.1),1.5,.95,2.45,n=4)]
    def door(f,L):
        c=x(14.3)
        bx(f,c-1.3,c+1.3,0,.035,0,2.55,FR,'metal');q(f,c-1.2,c+1.2,.06,2.45,.04,GLASS,'glass')
        for a in (-1.24,-.82,-.03,.78,1.2):bx(f,c+a,c+a+.07,.035,.075,.008,2.45,FR,'metal')
        for z0,z1 in ((.004,.2),(2.12,2.22),(2.4,2.5)):bx(f,c-1.21,c+1.21,.035,.07,z0,z1,FR,'metal')
        for a in (-.14,.09):bx(f,c+a,c+a+.04,.075,.12,.9,1.3,METAL,'metal')
        xs=[-1.3+2.6*i/10 for i in range(11)]
        for a,b in zip(xs,xs[1:]):
            za,zb=arch_z(a,1.3,2.62,.5),arch_z(b,1.3,2.62,.5)
            f.poly([(c+a,-.02,2.55),(c+b,-.02,2.55),(c+b,-.02,zb),(c+a,-.02,za)],'glass',GLASS)
            P.bar(f,(c+a,za+.04),(c+b,zb+.04),.12,-.05,TRIM,'wood')
        for a in (-.9,-.45,0,.45,.9):bx(f,c+a-.014,c+a+.014,.02,.04,2.55,arch_z(a,1.3,2.62,.5),FR,'metal')
        bx(f,c-1.3,c+1.3,.02,.04,2.72,2.75,FR,'metal')
        lamp(f,c-1.75,2.2)
        # planter and bin beside the door
        f.lathe([(.18,0),(.3,.5),(.33,.52)],n=8,center=(c+1.75,-.55),slot='stone',color='#9a5b3c')
        f.lathe([(.3,.5),(.2,.8),(.02,.98)],n=8,center=(c+1.75,-.55),slot='paint',color='#3d5232')
        f.box(c-2.5,c-2.0,-.6,-.15,0,.95,'metal',IRON,'d')
    plain(m,(X,vb),(9.3,vb),ops,lod,extra=None if lod else door)
    plain(m,(9.3,vb),(9.3,WALL),[],lod,band=False)
    plain(m,(9.3,WALL),(8.0,WALL),[],lod,band=False)
    m.box(9.3,X,vb,12.5,FOOT,.012,'concrete',CONC,'d')
    # brick pier pair at the east corner
    for u in (19.55,20.85):pier(m,u,11.7,.78,lod)
    m.box(19.1,21.35,11.4,12.15,FOOT,.58,'brick',BRICK,'d')
    entablature(m,[(21.3,12.05),(18.5,12.05)],lod)
    # portico: two pairs of white columns, frieze on three sides, soffit
    for u in (8.95,9.95,16.45,17.45):
        v=14.25
        m.box(u-.29,u+.29,v-.29,v+.29,FOOT,.1,'stone',WHITE,'d')
        if lod:m.box(u-.2,u+.2,v-.2,v+.2,.1,SOF,'wood',WHITE,'du');continue
        m.lathe([(.27,.1),(.27,.2),(.22,.26),(.21,1.2),(.18,3.3),(.23,3.34),(.25,3.4)],n=12,center=(u,v),slot='paint',color=WHITE)
        m.box(u-.29,u+.29,v-.29,v+.29,3.4,SOF,'wood',WHITE,'')
    m.box(8.1,18.3,12.4,14.95,FOOT,.012,'concrete',CONC,'d')
    entablature(m,[(18.25,11.42),(18.25,14.6),(8.15,14.6),(8.15,11.42)],lod)
    m.poly([(8.2,11.45,SOF+.02),(8.2,14.55,SOF+.02),(18.2,14.55,SOF+.02),(18.2,11.45,SOF+.02)],'stucco',STUC)
    sign(m,'Florence Bank',13.2,14.62,3.83,.42,math.pi,.04,'paint',BLUE,'serif',lod=lod)
    if not lod:
        def ped(f,L):
            gz=E+S*(18.4-8.01)/2
            for a,b in (((0,E),(L/2,gz)),((L/2,gz),(L,E))):
                P.bar(f,(a[0],a[1]-.13),(b[0],b[1]-.13),.22,-.14,CORN,'wood')
                P.bar(f,(a[0],a[1]-.34),(b[0],b[1]-.34),.12,-.06,TRIM,'wood')
            bx(f,.1,L-.1,0,.16,E-.04,E+.13,CORN,'wood','')
        face(m,(18.4,14.72),(8.01,14.72),ped)

def east_back_west(m,lod):
    X=21.1;S0=-12.6
    # east: the bank's side, with the drive-up window under the canopy
    L0=lambda v:v-S0
    ops=[rect(L0(v),1.3,.95,2.45,n=3) for v in (-9.6,-5.2,9.0)]+[rect(L0(4.6),1.3,1.0,2.35,n=2),rect(L0(.6),.9,1.0,2.35,n=2)]
    def ex(f,L):
        c=L0(4.6)
        bx(f,c-.45,c+.45,0,.35,.82,.98,METAL,'metal','');bx(f,c-.8,c+.8,.0,.06,2.55,2.75,BLUE,'paint')
        for v in (-7.4,7.6):lamp(f,L0(v),2.3)
        bx(f,L0(-.9)-.25,L0(-.9)+.25,0,.12,.8,1.55,'#c9ccca','metal')
    plain(m,(X,S0),(X,11.45),ops,lod,extra=ex)
    # canopy: brick piers, frieze, soffit
    for v in (-1.35,6.05):
        pier(m,27.85,v,.85,lod)
        if not lod:m.box(27.3,28.4,v-.55,v+.55,FOOT,0,'concrete',CONC,'d')
    entablature(m,[(21.06,-1.65),(28.2,-1.65),(28.2,6.35),(21.06,6.35)],lod)
    m.poly([(21.1,-1.6,SOF+.02),(21.1,6.3,SOF+.02),(28.1,6.3,SOF+.02),(28.1,-1.6,SOF+.02)],'stucco',STUC)
    if not lod:
        for u,v in ((23.0,.8),(23.0,4.2),(26.0,.8),(26.0,4.2)):m.box(u-.2,u+.2,v-.2,v+.2,SOF-.03,SOF+.02,'metal','#d9d6c4','')
        # teller unit on its island in the lane
        m.box(26.6,27.7,.6,4.0,FOOT,0,'concrete',CONC,'d')
        m.box(26.85,27.45,1.7,2.5,0,1.55,'metal',BLUE,'d');m.box(26.8,27.5,1.65,2.55,1.55,1.68,'metal',IRON,'')
        m.box(26.83,26.85,1.85,2.35,.95,1.35,'glass',GLASS,'')
        for v in (.75,3.85):pipe(m,(27.0,v,0),(27.0,v,1.0),.08,'#c8a63a',8)
    # back: a steel door and a small window for each unit
    xb=lambda u:u+24.8
    ops=[]
    for u in (-21.0,-14.5,-8.0,-1.5,5.0,12.5):
        ops+=[dict(rect(xb(u),1.0,.03,2.13),kind='steel'),rect(xb(u)+2.0,.9,1.25,2.35,n=2)]
    ops+=[rect(xb(17.3),1.2,.95,2.45,n=3)]
    def back(f,L):
        for u in (-21.0,-14.5,-8.0,-1.5,5.0,12.5):
            c=xb(u)
            for k in range(2):
                x=c-1.7+k*.36;bx(f,x,x+.26,0,.14,1.1,1.5,METAL,'metal');q(f,x+.07,x+.19,1.3,1.42,.145,GLASS,'glass')
                bar(f,(x+.13,.05),(x+.13,1.1),.05,-.05,METAL,'metal')
            lamp(f,c+.75,2.35)
        for u in (-24.55,-11.2,1.8,20.6):
            x=xb(u);f.tube((x,-.1,-.1),(x,-.1,E-.3),.055,n=6,slot='metal',color=WHITE,caps=False)
    plain(m,(-24.8,S0),(X,S0),ops,lod,extra=back)
    for u in (9.0,10.4,14.9,16.3):
        m.box(u-.5,u+.5,-13.6,-12.95,FOOT,.75,'metal_panel',UNIT,'d')
        if not lod:m.tube((u,-13.28,.75),(u,-13.28,.8),.27,n=8,slot='metal',color=IRON)
    # west end
    ops=[rect(a,1.5,.95,2.45,n=4) for a in (3.2,7.6,12.0,16.4)]
    def ex2(f,L):
        for x in (.15,L-.15):f.tube((x,-.1,-.1),(x,-.1,E-.3),.055,n=6,slot='metal',color=WHITE,caps=False)
    plain(m,(-24.8,WALL),(-24.8,S0),ops,lod,extra=ex2)
    for u,v in ((-24.75,-12.5),(20.95,-12.5)):
        m.box(u-.34,u+.34,v-.2,v+.2 if v>0 else v+.34,FOOT,SOF,'brick',BRICK,'d')

def draw(m,b,lod,pieces):
    roofs(m,lod);railing(m,lod);units(m,lod);cupola(m,lod);front(m,lod);bank(m,lod);east_back_west(m,lod)
draw.angle=A
build=turned(draw)
