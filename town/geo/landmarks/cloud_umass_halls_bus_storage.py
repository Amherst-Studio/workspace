"""PVTA Bus Storage Building, toa-4544, beside the bus garage of landmarks/codex_transit.py (toa-4549).

MEASURED (2015 laser scan): flat deck 6.0 m; parapet 6.45 m on the long sides, 6.6 m at the south; the north fifth has the same deck
 inside a higher parapet, 7.7 m; three big roof units 7.55 m high and their places; a row of small vents.
FOUND (public aerials of 2013-14, 2021 and 2025, MassGIS tile service https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services
 USGS_Orthos_2013_2014, orthos2021, Massachusetts_Aerial_Imagery_2025): white flat roof, the yard with the buses' apron on the east, a
 concrete strip along the east wall, small posts in it about 7.3 m apart (2025), a concrete pad at the south-east corner, a walk and
 parking along the north end, grass and planting at the south and west, a small equipment yard off the north-west corner.
INFERRED: the big doors are on the EAST side only, one between each pair of posts, six in all. No picture shows a wall: the posts, the
 strip and the apron are the evidence. Wall panels, door and trim colours are those of the garage next door (pictured there).
MADE UP: door size and hardware, the small doors, windows, canopy and its guard rails, louvres, downpipes, lamps, the look of the
 equipment yard.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned,face,wall,W,q,bx,lamp,louvre,shade,offset
from codex_transit import PANEL,CAP,NAVY,YELLOW,bay
from cloud_umass_center_common import rtu,vent
from cloud_umass_north import spout

NAME='cloud_umass_halls_bus_storage';IDS=['toa-4544'];A=17.0
DECK,FOOT=6.0,-.7
MAIN=[(-12.39,-29.47),(12.31,-29.48),(12.32,16.38),(-12.37,16.38)]
NORTH=[(-13.33,16.38),(13.23,16.38),(13.23,28.64),(-13.33,28.64)]
POSTS=(9.3,1.9,-5.3,-12.6,-19.9,-27.4)                 # v of the posts on the east strip, from the aerial
DOORS=(12.9,5.6,-1.7,-8.9,-16.2,-23.6);DW,DH=4.3,4.5

def side(m,p0,p1,top,lod,ops=(),gates=(),tone=1.0,extra=None,z0=FOOT):
    """One wall: ribbed pale panels with real openings; gates = centres (along the wall) of closed bus doors."""
    col=shade(PANEL,tone)
    def fn(f,L):
        last=0
        for x in sorted(gates):
            a,b=x-DW/2,x+DW/2
            q(f,last,a,z0,top,0,col,'metal_panel');q(f,a,b,DH,top,0,col,'metal_panel');q(f,a,b,z0,.12,0,'#a7a397','concrete')
            bay(f,x,DW,DH,lod,False);last=b
            if not lod:f.poly([(a,0,.12),(b,0,.12),(b,.24,.12),(a,.24,.12)],'concrete','#8f8c84')
        if gates:q(f,last,L,z0,top,0,col,'metal_panel')
        else:wall(f,L,z0,top,col,list(ops),lod,'metal_panel')
        if lod:return
        for i in range(1,int(L/.62)):
            x=i*.62
            lo=max([0.02]+[DH+.06 for c in gates if abs(c-x)<DW/2+.12]+[o['z1']+.3 for o in ops if o['x0']-.14<x<o['x1']+.14])
            if top-.1-lo>.3:q(f,x,x+.03,lo,top-.1,.012,'#adb3b1','metal_panel')
        for o in ops:                                   # navy frames, a sill or threshold
            a,b,c,d=o['x0'],o['x1'],o['z0'],o['z1']
            for x in (a-.06,b):bx(f,x,x+.06,0,.07,c,d+.08,NAVY,'metal','b')
            bx(f,a,b,0,.07,d,d+.08,NAVY,'metal','b')
            if o.get('door'):
                bx(f,a-.5,b+.5,0,1.2,c-.3,c+.02,'#a7a397','concrete','bd')
                q(f,a+.14,b-.14,c+.06,c+.3,-.07,'#8b9092','metal')                       # kick plate
                bx(f,b-.5,b-.14,-.09,-.03,d-.17,d-.1,'#8b9092','metal','b')                # closer
                f.tube((b-.32,.06,d-.13),(b-.1,.0,d+.02),.012,n=4,slot='metal',color='#8b9092')
            else:bx(f,a-.1,b+.1,0,.12,c-.1,c,CAP,'metal','b')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def parapet(m,ring,tops,deck,skip=()):
    """Inner face and coping of the parapet along the edges not in skip."""
    I=offset(ring,-.3)
    if 2 in skip:I[2]=(I[2][0],ring[2][1]);I[3]=(I[3][0],ring[3][1])
    n=len(ring)
    for i in range(n):
        if i in skip:continue
        j=(i+1)%n;t=tops[i]
        m.poly([(*ring[i],t),(*ring[j],t),(*I[j],t),(*I[i],t)],'metal_panel',CAP)
        m.poly([(*I[j],deck),(*I[i],deck),(*I[i],t),(*I[j],t)],'metal_panel',shade(PANEL,.9))

def draw(m,b,lod,pieces):
    # south and west: blank but for service things; east: the six bus doors
    def south(f,L):
        lamp(f,L-2.6,2.75);louvre(f,6,1.6,3.6,4.6);louvre(f,14,1.6,3.6,4.6);spout(f,.45,0,6.3);spout(f,L-.3,0,6.3)
    side(m,MAIN[0],MAIN[1],6.6,lod,[W(23.2,1.05,.05,2.2,door=True,leaf=NAVY,head=None,depth=.12)],extra=south,tone=.98)
    def east(f,L):
        for v in DOORS:
            x=v-MAIN[1][1];bx(f,x-.45,x+.45,0,.25,DH+.35,DH+.47,CAP,'metal','b');bx(f,x-.3,x+.3,.05,.2,DH+.3,DH+.35,'#f6ecc6','lit_glass','u')
    side(m,MAIN[1],MAIN[2],6.45,lod,gates=[v-MAIN[1][1] for v in DOORS],extra=east)
    def west(f,L):
        for x in (7,19,31,40):louvre(f,x,1.8,3.4,4.5)
        for x in (.4,13,25,L-.5):spout(f,x,0,6.3)
    side(m,MAIN[3],MAIN[0],6.45,lod,[W(10.5,1.05,.05,2.2,door=True,leaf=NAVY,head=None,depth=.12)],extra=west,tone=.965)
    # the north fifth
    def neast(f,L):
        lamp(f,4.55,2.45);spout(f,L-.3,0,7.5)
    side(m,NORTH[1],NORTH[2],7.7,lod,[W(5.47,1.1,.05,2.2,door=True,leaf=NAVY,head=None,depth=.12),W(9.3,1.5,1.3,2.4,bars=(1,0),frame=NAVY,head=None,sill=False,depth=.12)],extra=neast,tone=1.015)
    def north(f,L):
        louvre(f,9,2.0,3.5,4.7);louvre(f,18,2.0,3.5,4.7);lamp(f,3.9,2.6);spout(f,.4,0,7.5);spout(f,L-.4,0,7.5)
    side(m,NORTH[2],NORTH[3],7.7,lod,[W(2.8,1.1,.05,2.2,door=True,leaf=NAVY,head=None,depth=.12)]+[W(x,1.5,1.3,2.4,bars=(1,0),frame=NAVY,head=None,sill=False,depth=.12) for x in (13,16,19)],extra=north)
    side(m,NORTH[3],NORTH[0],7.7,lod,tone=.965,extra=lambda f,L:louvre(f,L/2,1.8,3.4,4.5))
    # its south face: the two short steps to the ground and the wall standing over the main roof
    side(m,NORTH[0],MAIN[3],7.7,lod);side(m,MAIN[2],NORTH[1],7.7,lod)
    side(m,MAIN[3],MAIN[2],7.7,lod,z0=DECK)
    # ---- roofs and parapets
    for r in (MAIN,NORTH):m.poly([(*p,DECK if not lod else DECK+.05) for p in r],'roof_membrane','#d6d6ce')
    if not lod:
        parapet(m,MAIN,(6.6,6.45,0,6.45),DECK,skip=(2,))
        parapet(m,NORTH,(7.7,)*4,DECK)
    for v in (8.95,-5.35,-20.15):
        if lod:m.box(1.7,5.4,v-.75,v+.75,DECK,7.55,'metal_panel','#a3a6a4','d')
        else:rtu(m,3.55,v,DECK,3.7,1.5,1.55)
    # canopy over the door by the north-east corner
    m.box(13.23,14.6,20.4,23.32,2.7,2.92,'metal_panel',CAP,'l')
    # equipment yard off the north-west corner
    m.box(-12.3,-10.5,30.1,31.6,-.3,1.35,'metal_panel','#8d948c','d')
    if lod:return
    for v in (20.55,23.17):m.tube((14.45,v,-.3),(14.45,v,2.7),.06,n=6,slot='metal',color=NAVY,caps=False)
    for v in (20.75,22.95):                              # guard rails beside the door under the canopy
        for u in (13.45,14.25):m.tube((u,v,0),(u,v,1.0),.03,n=6,slot='metal',color=YELLOW,caps=False)
        for z in (.55,1.0):m.tube((13.45,v,z),(14.25,v,z),.028,n=6,slot='metal',color=YELLOW)
    for x,y in ((-5.25,11.95),(-5.6,-2.75),(-7.2,-9.3),(-5.45,-17.45),(-5.4,18.3),(3.8,21.9),(-5.5,22.1)):vent(m,x,y,DECK,.3,.75)
    m.box(-13.2,-9.6,29.3,32.4,-.3,.08,'concrete','#a7a397','d')
    P=[(-13.4,29.2),(-13.4,32.6),(-9.4,32.6),(-9.4,29.2)]
    for a,c in zip(P,P[1:]):
        n=4
        for i in range(n+1):
            x,y=a[0]+(c[0]-a[0])*i/n,a[1]+(c[1]-a[1])*i/n
            if i<n:m.tube((x,y,-.3),(x,y,1.85),.035,n=5,slot='metal',color='#7f8484',caps=False)
        for z in (.35,1.1,1.8):m.tube((*a,z),(*c,z),.025,n=4,slot='metal',color='#7f8484',caps=False)
    m.box(-11.9,-11.0,30.4,31.3,1.35,1.55,'metal','#6d736c','d')
    # ---- the strip along the doors with its posts, the pad at the south-east corner, the walk at the north
    m.box(12.33,14.4,-29.5,16.3,-.4,.035,'concrete','#b3b0a6','dl')
    for v in POSTS:
        m.tube((13.35,v,0),(13.35,v,1.15),.13,n=10,slot='paint',color=YELLOW)
    m.box(10.2,14.6,-31.3,-29.5,-.4,.025,'concrete','#b3b0a6','d')
    m.box(-13.3,13.2,28.66,29.25,-.5,.03,'concrete','#b3b0a6','d')

draw.angle=A
build=turned(draw)
