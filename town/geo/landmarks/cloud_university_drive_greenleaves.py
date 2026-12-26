"""Greenleaves condominium block west of the four others, Amherst, ma-114798_901593: a three-storey bar of 73 m with a
dark hip roof, four cross gables on each long side and stacked white balconies, over a lower level open to the lower
west side. Light grey siding, white trim, black shutters. The entrance canopy is on the east side.
Built with the block builder of the apartments batch (cloud_apartments.py), with this block's own plan, colours and extras.

MEASURED  Outline from records/buildings.json (frame turned -109.9 degrees: +u to the south-south-west, +v to the east).
          2015 laser scan, fitted with the family's roof (median miss 4 cm): main ridge 12.6 m, slopes 0.41; lower hipped
          end blocks, ridge 11.5 to 11.7; eight gables, peaks 11.5 to 11.8, slope 0.65; balcony floors near 6 m and the
          places of the thirteen balcony stacks; entrance canopy on the east, about 3.9 m high, at u 0; ground near 0 on the
          east and near -2.1 on the west. Heights of the walls' ground from scan/ground-university-drive.txt.
          Seat 0.79, not the default 0.59: with the default the ground file reads about 0.2 m higher than the scan's own
          ground on the east walls (file +0.2, scan 0.0) and on the west walls (file -1.9, scan -2.1).
FOUND     Opened page: Greenleaves Condominiums, a residential condominium in Amherst, with one photo of one Greenleaves
          building, not known to be this one (light grey siding, white trim, black shutters, double-hung windows, white
          balconies with picket rails, dark roof, white downspouts, black lamp posts on the walks):
          hpmgnoho.com, the manager's page about Greenleaves
          Search result text only, less sure: balconies, clapboard and vinyl siding.
INFERRED  Floors at 0.3, 3.1 and 5.95 m and a lower level at -1.95; a glass door behind every balcony; the main entrance
          under the east canopy; the colours of the photo hold for this block; parking under the block, from the ground
          falling 2 m to the west.
MADE UP   All window places and sizes on this block, gable louvres, the lower level's windows, doors and garage door,
          end and side doors, meters, lamps, condensers, bike rack, benches, and what people put on balconies.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cloud_apartments as A
from cloud_apartments import *
from shapely.geometry import LineString

NAME='cloud_university_drive_greenleaves';IDS=['ma-114798_901593'];SEAT={'ma-114798_901593':.79}
ANG=-109.9;SHUT='#24272a';BLACK='#1c1d1e'
G={0:[-0.57,-0.74],1:[-0.74,-1.19],2:[-1.19,-1.24],3:[-1.24,-1.32],4:[-1.32,-1.26],5:[-1.26,-1.16,-1.23],6:[-1.23,-1.33],7:[-1.33,-1.19,-1.17,-1.3],8:[-1.3,-1.09],9:[-1.09,-1.23,-1.24],10:[-1.24,-1.32],11:[-1.32,-1.12],12:[-1.12,-0.94],13:[-0.94,-0.19],14:[-0.19,-0.05],15:[-0.05,0.41],16:[0.41,0.51,0.65],17:[0.65,0.73],18:[0.73,0.74],19:[0.74,0.85],20:[0.85,0.84],21:[0.84,0.62],22:[0.62,0.59],23:[0.59,0.79,1.1],24:[1.1,1.08],25:[1.08,0.82],26:[0.82,0.92],27:[0.92,0.91],28:[0.91,0.79],29:[0.79,0.83],30:[0.83,0.86],31:[0.86,0.86],32:[0.86,0.78],33:[0.78,0.64,0.68],34:[0.68,0.79],35:[0.79,0.82],36:[0.82,0.82],37:[0.82,0.81],38:[0.81,0.81],39:[0.81,0.83],40:[0.83,0.5,0.09],41:[0.09,-0.57]}
# balcony decks as (u0, v0, u1, v1): +v the east side, -v the west
DECKS=[(-32.2,9.2,-28.2,11.0),(-21.8,9.2,-17.4,11.0),(-13.2,9.6,-9.2,11.1),(5.0,9.6,9.8,12.4),(16.8,9.4,20.9,11.2),(28.1,9.4,32.0,11.3),
       (-32.2,-11.9,-28.0,-9.6),(-20.6,-11.8,-16.4,-9.5),(-13.4,-11.8,-9.0,-9.6),(-3.1,-12.9,1.7,-9.9),(5.0,-12.8,9.6,-9.9),(16.9,-11.6,20.8,-9.4),(28.0,-11.5,32.4,-9.4)]
P=dict(inset=.15,over=.35,win=(.62,1.98),half=36.5,angle=ANG,seat=.79,G=G,decks=DECKS,seed=29.3,
    roof=dict(n=(0.414,12.54),s=(0.413,12.73),e=(0.413,23.64),w=(0.413,23.64),
        N=[(-24.27,11.79,.65),(-5.73,11.75,.65),(5.63,11.76,.65),(24.2,11.79,.65)],
        S=[(-24.16,11.78,.65),(-5.98,11.51,.65),(5.73,11.81,.65),(24.33,11.79,.65)]),
    ends=(22.14,22.14,11.52,11.72),deep=(11.5,11.0),floors=(.3,3.1,5.95),lower=-1.95,foot=-2.6,
    trim='#eeece6',wall='#cdced0',low='#cdced0',gable='#cdced0',gableslot='clapboard',shingle='#4a4d50',spout='#e9e8e2',
    rail='#ecebe5',deck='#a49f95',pier='#8f8b84',piers='stone',stonec='#98948c',cement=None,
    doors=[dict(side='N',u=0,w=1.9,z=.32,n=2,color='#e8e6df',gl=(.12,.93),h=2.2),
           dict(side='S',u=13.9,w=4.9,z=-1.95,h=2.15,color='#d9dad5',garage=1),
           dict(side='S',u=-24.4,w=.95,z=-1.95,color='#e8e6df',hood=1),
           dict(side='S',u=23.8,w=.95,z=-1.95,color='#e8e6df',hood=1),
           dict(side='E',u=-1.0,w=1.0,z=.32,color='#e8e6df',hood=1),dict(side='W',u=1.0,w=1.0,z=-.9,color='#e8e6df',hood=1,land=1.1)],
    porches=[dict(side='N',u=0,top=3.9,half=2.25,v=13.5,rise=.34,floor=.32)],
    vents=[(-3.6,-.3,1.2),(15.2,2.4,.45),(-15.4,-2.8,.45),(11.3,-1.7,.45),(-11.7,1.4,.4),(26.2,2.6,.4),(-27.0,-2.6,.4)],
    units=[(14.6,10.3,0),(13.4,10.3,1),(-14.8,9.9,2),(-7.6,11.2,0),(23.4,11.0,1)],
    rack=(-6.6,13.2,4),benches=[(3.9,14.0,3.14)],furn=.6,spouts=-1,ac=.02,boxes=.15,dishes=.04,patch=.0)

def plan(L,s,mid):
    """Single double-hung windows with room for their shutters, and pairs on the gabled bays."""
    if s in 'EW':
        if L>10:return [(1.6,1.0,'win',1),(4.3,1.0,'win',1),(L/2,.9,'hall',1),(L-4.3,1.0,'win',1),(L-1.6,1.0,'win',1)]
        return [(L/2,1.0,'win',1)] if L>2.2 else []
    if 7.5<L<11.5 and abs(mid[0])>18.5:return [(1.75,1.0,'win',1),(L/2-1.0,.8,'win',1),(L/2+1.0,.8,'win',1),(L-1.75,1.0,'win',1)]
    if L<2.9:return [(L/2,min(1.0,L-.9),'win',1)] if L>1.7 else []
    if L<6:return [(L/2,1.6,'win',2)]
    k=max(2,round(L/2.7));return [(x,1.0,'win',1) for x in bays(L,k,.3)]

_boards=A.boards
def boards_with_shutters(f,L,z0,T,layers,ops,lod,P,upper=None):
    _boards(f,L,z0,T,layers,ops,lod,P,upper)
    if lod:return
    for o in ops:
        if o['kind']!='win':continue
        w=.3 if o['x1']-o['x0']<1.3 else .34
        for a,b in ((o['x0']-.11-w,o['x0']-.11),(o['x1']+.11,o['x1']+.11+w)):
            if a<.16 or b>L-.16 or any(p is not o and a<p['x1']+.1 and b>p['x0']-.1 and o['z0']<p['z1'] and o['z1']>p['z0'] for p in ops):continue
            q(f,a,b,o['z0'],o['z1'],.03,SHUT,'paint')
            for z in (o['z0']+.07,(o['z0']+o['z1'])/2-.03,o['z1']-.13):q(f,a+.04,b-.04,z,z+.06,.038,'#34383c','paint')

def lamp_post(m,u,v,z):
    m.tube((u,v,z-.3),(u,v,z+.25),.11,.08,n=8,slot='paint',color=BLACK)
    m.tube((u,v,z+.25),(u,v,z+2.6),.05,n=8,slot='paint',color=BLACK,caps=False)
    m.tube((u,v,z+2.6),(u,v,z+3.0),.11,.17,n=8,slot='lit_glass',color='#eadfb4')
    m.tube((u,v,z+3.0),(u,v,z+3.18),.23,0,n=8,slot='paint',color=BLACK)

def entrance(m):
    """What stands by the door under the east canopy: a step, lamps, an intercom, a mail box and two planters."""
    W0=Polygon(square(uv(R['ring'],ANG)))
    w=W0.intersection(LineString([(1.35,0),(1.35,20)])).bounds[3]-P['inset']          # wall face beside the door
    m.box(-1.0,1.0,13.45,13.96,-.2,.17,'concrete',CONC,'d')
    for u in (-1.18,1.18):                                      # a lamp with a cap on each side of the doors
        if u>0:m.box(u-.07,u+.07,w,w+.13,1.97,2.24,'lit_glass','#e8dcae','f')
        m.box(u-.11,u+.11,w,w+.18,2.24,2.3,'metal',BLACK,'')
    m.box(-1.75,-1.55,w,w+.05,1.25,1.6,'metal','#b9bcbb','f')                        # intercom
    m.box(-1.71,-1.59,w+.05,w+.058,1.45,1.55,'metal',BLACK,'f')
    for u in (-1.6,1.6):
        m.tube((u,12.3,.3),(u,12.3,.75),.24,.3,n=8,slot='stone',color='#8f8b84')
        m.tube((u,12.3,.75),(u,12.3,1.15),.34,.14,n=7,slot='wood',color='#4c6236')
    for k,x in enumerate((-9.0,-7.6,7.4,8.8)):                                           # low shrubs along the walk
        z=.0;c=('#46592f','#556b39')[k%2]
        m.lathe([(.25,z-.1),(.55,z+.25),(.42,z+.6),(0,z+.78)],7,(x,14.9),'wood',c,False)

def spouts(m,g):
    """White downspouts from the gutters, beside the gabled bays."""
    W0=Polygon(square(uv(R['ring'],ANG)))
    for u,s,z in ((-29.2,1,None),(-10.6,1,None),(10.6,1,None),(33.6,1,None),(-33.4,-1,None),(-10.4,-1,None),(11.0,-1,None),(33.4,-1,None)):
        b=W0.intersection(LineString([(u,-20),(u,20)])).bounds
        v=(b[3]-P['inset'] if s>0 else b[1]+P['inset'])+s*.075
        z0=g(u,v)+.08;z1=12.54-.41*abs(v)-.28
        m.tube((u,v,z0),(u,v,z1),.045,n=5,slot='metal',color=P['spout'],caps=False)
        m.tube((u,v,z0+.05),(u,v+s*.35,z0),.045,n=5,slot='metal',color=P['spout'],caps=False)

def extras(m,lod):
    if lod:return
    g=slope(square(uv(R['ring'],ANG)),P['G'],P['seat'])
    entrance(m);spouts(m,g)
    for u,v in ((-3.4,14.3),(12.6,13.6),(-19.0,13.2)):lamp_post(m,u,v,g(u,v))
    # front walk from the canopy along the east side
    z=g(0,13)+.04
    m.box(-1.2,1.2,13.4,16.2,z-.3,z,'concrete',CONC,'d')
    m.box(-9.0,9.0,16.2,17.6,z-.3,z-.003,'concrete','#8f8c86','d')
    # meter bank and conduit on the north end wall (-u)
    u=-35.6+.15
    z=g(u-.5,-3.5)
    for k in range(5):
        v=-4.6+k*.42
        m.box(u-.13,u,v,v+.3,z+.35,z+.8,'metal','#8e9294','r')
        m.tube((u-.14,v+.15,z+.61),(u-.2,v+.15,z+.61),.09,n=8,slot='glass',color='#8fa0a8')
        m.tube((u-.06,v+.15,z-.2),(u-.06,v+.15,z+.35),.025,n=5,slot='metal',color='#77797a',caps=False)

R={}
def build(b,lod,m,pieces):
    R.update(b)
    def draw(f,b_,lod_,pieces_):
        A.boards=boards_with_shutters
        try:A.block(f,b_,lod_,P,plan)
        finally:A.boards=_boards
        extras(f,lod_)
    draw.angle=ANG
    turned(draw)(b,lod,m,pieces)
