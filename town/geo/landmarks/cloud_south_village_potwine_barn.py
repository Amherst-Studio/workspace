"""The long white-roofed barn in the working yard south of Potwine Lane, South Amherst (toa-616): two gabled
parts in one north-south line, a narrower and lower one in the north and a taller, wider one in the south
whose east roof slope runs on over an open lean-to. The record calls its use "Recreation".

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-616.npz), in a frame turned 3.4 deg:
          south part roof u -8.57..9.55, v -24.35..0.95, ridge 7.58 m, slopes .337 and .330 per metre,
          eaves 4.96 west and 4.17 at the lean-to edge (4.96 where the record's east wall stands);
          north part roof u -5.88..7.34, v 0.85..26.38, ridge 5.98 m, slopes .418 and .412, eaves 3.2 and 3.3.
FOUND     Standing, white metal roofs, dark roof-light strips on the north part (four west of the ridge, two
          east), trucks, material and small sheds round it, a light landing on the west side of the north
          part: MassGIS aerials of 2025, 2023 and 2019 and Esri World Imagery (looked at from above only),
          https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
          https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
          https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
          No name of a club, farm or business and no picture of any wall was found.
INFERRED  A farm barn now used with a working yard. The lean-to is open: the roof reaches 2.4 m past the
          record's east wall. The south gable, facing the parked vehicles, is the working front.
          A pale, faintly yellow east edge on the 2025 aerial suggests cream walls (weak evidence).
MADE UP   Every wall: cream ribbed siding, all doors and windows, footing, posts and braces, stacked timber,
          gutters, downpipes, meter, lamps, concrete apron, stovepipe size. LOOKS UNPROVEN.

The two red-roofed boxes beside the north part (2025 aerial only) look movable and are left out.
"""
import math
from mesh import Mesh

NAME='cloud_south_village_potwine_barn'; IDS=['toa-616']

A=math.atan2(2.97,50.26)
WALL='#cecbbd'; TRIM='#dcd8ca'; DOOR='#7a6a55'; GLASS='#35434b'; CONC='#938f85'; ROOF='#e8eae4'; SOFFIT='#a9a798'
FASCIA='#c2c4bd'; IRON='#3b3e3f'; ALU='#9a9e9f'; TIMBER='#8a7358'; LUMBER='#a98f68'; SKY='#515b5a'

# ---- south part: walls SU0..SU1, SV0..SV1; north part: NU0..NU1, SV1..NV1
SU0,SU1,SV0,SV1,LEAN=-8.35,7.13,-23.95,.85,9.3
NU0,NU1,NV1=-5.66,7.12,26.15
def zS(u): return min(7.845+.3374*u, 7.321-.3304*u)
def zN(u): return min(5.651+.4176*u, 6.308-.4124*u)
SR,NR=-.784,.791

def bx(f,x0,x1,out0,out1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-out1,-out0,z0,z1,slot,color,skip)
def q(f,x0,x1,z0,z1,out,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-out,z0),(x1,-out,z0),(x1,-out,z1),(x0,-out,z1)],slot,color)

def facade(m,a,b,top,breaks,openings,lod,base=-.5):
    """Wall from a to b (u,v), outside on the right. top(x) is the wall head; openings are (kind,x0,x1,z0,z1)."""
    L=math.dist(a,b); f=Mesh()
    xs=sorted({0.,L,*[x for x in breaks if 0<x<L],*[x for o in openings for x in o[1:3]]})
    for x0,x1 in zip(xs,xs[1:]):
        z=.16
        cuts=sorted((o[3],o[4]) for o in openings if o[1]<=x0+1e-6 and o[2]>=x1-1e-6)
        for z0,z1 in ([] if lod else cuts):
            if z0>z+.002: q(f,x0,x1,z,z0,0,WALL,'board_batten')
            z=max(z,z1)
        f.poly([(x0,0,z),(x1,0,z),(x1,0,top(x1)),(x0,0,top(x0))],'board_batten',WALL)
    for x0,x1 in zip(xs,xs[1:]):
        if not lod and any(o[1]<=x0+1e-6 and o[2]>=x1-1e-6 and o[3]<.17 for o in openings): continue
        q(f,x0,x1,base,.16,.035,CONC,'concrete')
        if not lod: f.poly([(x0,-.035,.16),(x1,-.035,.16),(x1,0,.16),(x0,0,.16)],'concrete',CONC)
    if not lod:
        for x in (0,L-.12): bx(f,x,x+.12,0,.03,.16,top(x+.06)-.03,TRIM)
    for o in openings: OPEN[o[0]](f,*o[1:],lod)
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def reveal(f,x0,x1,z0,z1,dp):
    for p in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(p,'paint',TRIM)
def casing(f,x0,x1,z0,z1,sill=True):
    bx(f,x0-.1,x0,0,.05,z0,z1,TRIM); bx(f,x1,x1+.1,0,.05,z0,z1,TRIM)
    bx(f,x0-.13,x1+.13,0,.075,z1,z1+.11,TRIM,skip='')
    if sill: bx(f,x0-.14,x1+.14,0,.11,z0-.08,z0,TRIM,skip='')

def window(f,x0,x1,z0,z1,lod):
    if lod: q(f,x0,x1,z0,z1,.02,GLASS,'glass'); return
    reveal(f,x0,x1,z0,z1,.11); q(f,x0,x1,z0,z1,-.11,GLASS,'glass'); casing(f,x0,x1,z0,z1)
    for a,b,c,d in ((x0,x0+.05,z0,z1),(x1-.05,x1,z0,z1),(x0+.05,x1-.05,z0,z0+.05),(x0+.05,x1-.05,z1-.05,z1)):
        bx(f,a,b,-.11,-.07,c,d,TRIM)
    x=(x0+x1)/2; bx(f,x-.02,x+.02,-.11,-.085,z0+.05,z1-.05,TRIM,skip='bdu')
    z=(z0+z1)/2; bx(f,x0+.05,x1-.05,-.11,-.09,z-.015,z+.015,TRIM)

def door(f,x0,x1,z0,z1,lod):
    if lod: q(f,x0,x1,z0,z1,.02,DOOR); return
    reveal(f,x0,x1,z0,z1,.13); q(f,x0,x1,z0,z1,-.13,DOOR); casing(f,x0,x1,z0,z1,False)
    for a,b,c,d in ((x0+.12,x1-.12,z0+.15,z0+.85),(x0+.12,x0+.17,z0+1.2,z1-.2),(x1-.17,x1-.12,z0+1.2,z1-.2)):
        bx(f,a,b,-.13,-.115,c,d,DOOR)
    q(f,x0+.2,x1-.2,z0+1.25,z1-.25,-.12,GLASS,'glass')
    bx(f,x1-.14,x1-.08,-.13,-.06,z0+.98,z0+1.04,ALU,'metal')
    bx(f,x0-.03,x1+.03,-.13,.03,z0-.03,z0+.02,ALU,'metal',skip='')

def slider(f,x0,x1,z0,z1,lod):
    """Two sliding leaves hung outside the wall on a track, a little open in the middle."""
    m=(x0+x1)/2
    if lod: q(f,x0,x1,z0,z1,.03,DOOR); return
    reveal(f,x0,x1,z0,z1,.12); q(f,x0,x1,z0,z1,-.12,'#2c2a26')
    for a,b in ((x0-.08,m-.05),(m+.05,x1+.08)):
        bx(f,a,b,.04,.1,z0+.04,z1+.08,DOOR,'board_batten',skip='')
        for z in (z0+.16,(z0+z1)/2,z1-.06): bx(f,a,b,.1,.125,z-.07,z+.07,TRIM)
        for x in (a+.065,b-.065): bx(f,x-.06,x+.06,.1,.118,z0+.04,z1+.08,TRIM)
        for lo,hi in ((z0+.23,(z0+z1)/2-.07),((z0+z1)/2+.07,z1-.13)):
            f.tube((a+.12,-.105,lo),(b-.12,-.105,hi),.045,n=4,slot='paint',color=TRIM,caps=False)
        for x in (a+.35,b-.35): bx(f,x-.035,x+.035,.11,.14,z1-.02,z1+.24,IRON,'metal')
    bx(f,x0-1.3,x1+1.3,.07,.14,z1+.2,z1+.28,IRON,'metal',skip='')
    bx(f,x0-1.35,x1+1.35,0,.22,z1+.31,z1+.37,TRIM,skip='')
    for s in (-.2,.14): bx(f,m+s,m+s+.06,.125,.17,z0+1.0,z0+1.35,IRON,'metal')

def overhead(f,x0,x1,z0,z1,lod):
    if lod: q(f,x0,x1,z0,z1,.02,TRIM); return
    reveal(f,x0,x1,z0,z1,.18); q(f,x0,x1,z0,z1,-.18,'#c9c7bc','metal_panel'); casing(f,x0,x1,z0,z1,False)
    for i in range(1,5): z=z0+(z1-z0)*i/5; bx(f,x0,x1,-.18,-.165,z-.012,z+.012,ALU)
    for i in range(4):
        a=x0+.2+(x1-x0-.4)*i/4; q(f,a+.1,a+(x1-x0-.4)/4-.1,z0+(z1-z0)*.66,z0+(z1-z0)*.75,-.17,GLASS,'glass')
    bx(f,(x0+x1)/2-.12,(x0+x1)/2+.12,-.18,-.14,z0+.9,z0+.95,IRON,'metal')

def louvre(f,x0,x1,z0,z1,lod):
    if lod: q(f,x0,x1,z0,z1,.02,IRON); return
    reveal(f,x0,x1,z0,z1,.08); q(f,x0,x1,z0,z1,-.08,IRON); casing(f,x0,x1,z0,z1)
    for i in range(int((z1-z0)/.13)):
        z=z0+i*.13+.02; f.poly([(x0,.07,z+.1),(x0,.005,z),(x1,.005,z),(x1,.07,z+.1)],'metal',ALU)

OPEN=dict(win=window,door=door,slide=slider,over=overhead,vent=louvre)
def W(x,w,z0,h): return ('win',x-w/2,x+w/2,z0,z0+h)
def D(x,w=1.0,z0=.0): return ('door',x-w/2,x+w/2,z0,z0+2.1)

def slab(m,u0,u1,v0,v1,z,lod):
    """One roof slope with its thickness, barge boards and eave fascia; z(u) is the top."""
    T=[(u0,v0,z(u0)),(u1,v0,z(u1)),(u1,v1,z(u1)),(u0,v1,z(u0))]
    m.poly(T,'roof_seam',ROOF); B=[(x,y,h-.11) for x,y,h in T]; m.poly(B[::-1],'metal_panel',SOFFIT)
    for i in range(4):
        a,b=T[i],T[(i+1)%4]; c,d=B[(i+1)%4],B[i]; m.poly([d,c,b,a],'paint',FASCIA)

def build(b,lod,m,pieces):
    g=Mesh()
    # ---- south part
    ws=SU1-SU0; ls=SV1-SV0
    top=lambda x0,d: (lambda x: zS(x0+d*x)-.09)
    south=[('slide',SR-SU0-2.2,SR-SU0+2.2,.02,3.9), D(2.0), W(13.2,1.3,1.1,1.15), W(2.0,.9,3.1,.9), W(13.2,.9,3.1,.9),
           ('vent',SR-SU0-.55,SR-SU0+.55,5.5,6.4)]
    facade(g,(SU0,SV0),(SU1,SV0),top(SU0,1),[SR-SU0],south,lod)
    east=[D(3.4),W(6.2,1.2,1.1,1.1),('over',11.0,14.2,.02,3.0),W(17.0,1.2,1.1,1.1),D(19.6),W(22.4,1.2,1.1,1.1),
          *[W(x,1.0,3.35,.85) for x in (3.4,8.0,17.0,22.4)]]
    facade(g,(SU1,SV0),(SU1,SV1),lambda x: zS(SU1)-.09,[],east,lod)
    north=[('vent',SU1-SR-.45,SU1-SR+.45,6.2,6.9)]
    facade(g,(SU1,SV1),(SU0,SV1),top(SU1,-1),[SU1-SR],north,lod)
    west=[*[W(x,1.1,1.15,1.1) for x in (3.2,7.4,11.6,18.4)],D(15.2),*[W(x,1.0,3.35,.85) for x in (3.2,9.5,15.2,21.8)]]
    facade(g,(SU0,SV1),(SU0,SV0),lambda x: zS(SU0)-.09,[],west,lod)
    slab(g,SU0-.22,SR,SV0-.4,SV1+.1,lambda u:7.845+.3374*u,lod)
    slab(g,SR,9.55,SV0-.4,SV1+.1,lambda u:7.321-.3304*u,lod)
    g.box(SR-.14,SR+.14,SV0-.4,SV1+.1,7.55,7.62,'metal',FASCIA,skip='d')
    # ---- north part
    ln=NV1-SV1
    topn=lambda x0,d: (lambda x: zN(x0+d*x)-.09)
    facade(g,(NU0,NV1),(NU0,SV1),lambda x: zN(NU0)-.09,[],
           [W(3.0,1.1,1.1,1.05),W(6.2,1.1,1.1,1.05),D(NV1-16.4,1.0,.08),W(14.6,1.1,1.1,1.05),W(18.8,1.1,1.1,1.05),W(22.6,1.1,1.1,1.05)],lod)
    facade(g,(NU1,SV1),(NU1,NV1),lambda x: zN(NU1)-.09,[],
           [*[W(x,.95,1.25,.95) for x in (2.6,6.4,10.2,14.0,17.8)],D(21.4),W(23.6,.95,1.25,.95)],lod)
    facade(g,(NU1,NV1),(NU0,NV1),topn(NU1,-1),[NU1-NR],
           [D(1.6),('over',NU1-NR-1.6,NU1-NR+1.6,.02,2.95),W(11.2,1.0,1.15,1.0),W(NU1-NR,1.0,4.0,.8)],lod)
    slab(g,NU0-.22,NR,SV1,NV1+.23,lambda u:5.651+.4176*u,lod)
    slab(g,NR,NU1+.22,SV1,NV1+.23,lambda u:6.308-.4124*u,lod)
    g.box(NR-.14,NR+.14,SV1,NV1+.23,5.95,6.02,'metal',FASCIA,skip='d')
    # roof lights, on the plane of each slope
    for v,both in ((22.65,1),(19.85,1),(17.05,0),(14.35,0)):
        for u0,u1,z in ((NR-3.2,NR-.5,lambda u:5.651+.4176*u),)+(((NR+.45,NR+3.2,lambda u:6.308-.4124*u),) if both else ()):
            def pl(a,c,v0,v1,h): return [(a,v0,z(a)+h),(c,v0,z(c)+h),(c,v1,z(c)+h),(a,v1,z(a)+h)]
            g.poly(pl(u0,u1,v-.45,v+.45,.03),'glass',SKY)
            if not lod:
                for k in range(6):
                    a=u0+(u1-u0)*k/5; g.poly(pl(a-.025,a+.025,v-.47,v+.47,.045),'metal',ALU)
    # ---- the open lean-to: posts, head beam, braces
    pv=[SV0+.15+(SV1-SV0-.3)*i/6 for i in range(7)]; zl=7.321-.3304*LEAN-.11
    for v in pv:
        g.box(LEAN-.09,LEAN+.09,v-.09,v+.09,-.4,zl-.2,'paint',TIMBER,skip='du')
        if not lod:
            g.box(LEAN-.13,LEAN+.13,v-.13,v+.13,-.4,.02,'concrete',CONC,skip='d')
            g.tube((SU1,v,zS(SU1)-.2),(LEAN,v,zl-.1),.06,n=4,slot='paint',color=TIMBER,caps=False)
            for s in (-.7,.7):
                if SV0<v+s<SV1: g.tube((LEAN,v,zl-.85),(LEAN,v+s,zl-.2),.045,n=4,slot='paint',color=TIMBER,caps=False)
    g.box(LEAN-.08,LEAN+.08,SV0,SV1,zl-.2,zl+.01,'paint',TIMBER,skip='')
    if not lod:
        for v0,n in ((-19.0,4),(-4.6,3)):              # stacked boards on bearers
            for y in (v0+.3,v0+2.3): g.box(7.6,8.9,y,y+.12,-.3,.02,'paint',TIMBER)
            for i in range(n):
                z=.02+i*.19; g.box(7.62+.05*(i%2),8.86-.07*(i%3),v0+.08*(i%2),v0+2.9-.1*(i%3),z,z+.14,'paint',LUMBER,skip='')
        # gutters and downpipes
        for u,z,v0,v1,s,wall in ((SU0-.22,zS(SU0-.22),SV0-.4,SV1+.1,-1,SU0),(9.55,7.321-.3304*9.55,SV0-.4,SV1+.1,1,LEAN+.09),
                              (NU0-.22,zN(NU0-.22),SV1,NV1+.23,-1,NU0),(NU1+.22,zN(NU1+.22),SV1,NV1+.23,1,NU1)):
            g.box(u,u+s*.13,v0,v1,z-.16,z-.05,'metal',ALU,skip='')
            for v in (v0+.55,v1-.45):
                x=wall+s*.07
                g.tube((u+s*.06,v,z-.14),(x,v,z-.5),.04,n=6,slot='metal',color=ALU,caps=False)
                g.tube((x,v,z-.5),(x,v,.05),.04,n=6,slot='metal',color=ALU,caps=False)
        # meter and conduit on the west wall, lamps over the doors
        g.box(SU0-.14,SU0,-4.7,-4.3,1.1,1.65,'metal',ALU,skip='r'); g.tube((SU0-.06,-4.5,1.65),(SU0-.06,-4.5,4.4),.025,n=6,slot='metal',color=ALU)
        def lamp(x,y,z,dx,dy):
            g.tube((x,y,z),(x+dx*.22,y+dy*.22,z+.06),.02,n=6,slot='metal',color=IRON)
            g.lathe([(.14,z-.06),(.05,z+.08),(0,z+.1)],n=8,center=(x+dx*.25,y+dy*.25),slot='metal',color=IRON)
            g.lathe([(0,z-.11),(.05,z-.06),(.05,z-.03)],n=8,center=(x+dx*.25,y+dy*.25),slot='lit_glass',color='#e8dfb8')
        lamp(SU0+2.0,SV0,2.55,0,-1); lamp(SR,SV0,4.55,0,-1); lamp(NU0,16.4,2.45,-1,0); lamp(SU1,SV0+3.4,2.55,1,0); lamp(NR+2.4,NV1,2.5,0,1)
        g.tube((3.0,5.0,zN(3.0)-.05),(3.0,5.0,zN(3.0)+.75),.09,n=8,slot='metal',color=IRON)
        g.lathe([(.16,zN(3.0)+.78),(0,zN(3.0)+.9)],n=8,center=(3.0,5.0),slot='metal',color=IRON)
    # ---- ground work: apron at the big door, steps and pads at the others
    x0,x1,y0,y1=SR-2.5,SR+2.5,SV0-1.5,SV0
    a,b_,c,d=(x0,y0,-.31),(x1,y0,-.31),(x1,y1,.015),(x0,y1,.015)
    g.poly([a,b_,c,d],'concrete',CONC)
    g.poly([(x0,y0,-.6),(x1,y0,-.6),b_,a],'concrete',CONC); g.poly([(x1,y0,-.6),(x1,y1,-.6),c,b_],'concrete',CONC)
    g.poly([(x0,y1,-.6),(x0,y0,-.6),a,d],'concrete',CONC)
    if not lod:
        x=SU0+2.0
        g.box(x-.75,x+.75,SV0-.55,SV0,-.5,-.02,'concrete',CONC,skip='db')
        g.box(x-.75,x+.75,SV0-.9,SV0-.55,-.5,-.17,'concrete',CONC,skip='db')
        g.box(NU0-1.5,NU0,15.3,17.5,-.3,.08,'concrete',CONC,skip='dr')
        for u,v in ((SU1,SV0+3.4),(SU1,SV0+19.6),(NU1,SV1+21.4)): g.box(u,u+1.0,v-.7,v+.7,-.35,.04,'concrete',CONC,skip='dl')
        g.box(NU1-2.2,NU1-1.0,NV1,NV1+1.0,-.3,.04,'concrete',CONC,skip='df')
        v0,v1=SV0+10.8,SV0+14.4                       # low ramp at the wide east door
        g.poly([(SU1,v0,.025),(SU1+.9,v0,-.22),(SU1+.9,v1,-.22),(SU1,v1,.025)],'concrete',CONC)
        g.poly([(SU1,v0,-.3),(SU1+.9,v0,-.22),(SU1,v0,.025)],'concrete',CONC); g.poly([(SU1,v1,.025),(SU1+.9,v1,-.22),(SU1,v1,-.3)],'concrete',CONC)
    m.add(g,yaw=-A)
