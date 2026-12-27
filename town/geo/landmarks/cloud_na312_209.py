"""Oblique west gable, low link and long south shed."""
NAME = 'cloud_na312_209'
IDS = ['na312-209']
YAW = -50.8
ROOF, CAP = 'roof_asphalt', '#776f68'
SIDING, WALL, TRIM = 'clapboard', '#b4afa0', '#e0d9ca'
import numpy as np
from mesh import Mesh
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient


def build(b, lod, m, pieces):
    angle = np.radians(YAW)
    c, s = np.cos(angle), np.sin(angle)
    ring = np.array(b['ring']) @ [[c,-s],[s,c]]
    footprint = Polygon(ring)
    house = Mesh()

    def deck(region, height):
        """Clip a measured plane to the surveyed corners."""
        cut = footprint.intersection(region)
        for part in getattr(cut, 'geoms', [cut]):
            if part.area < .0001:
                continue
            outline = list(orient(part).exterior.coords)
            house.poly([(u,v,height(u,v)) for u,v in outline[:-1]], ROOF, CAP)
            for a,d in zip(outline,outline[1:]):
                ha,hd = height(*a),height(*d)
                house.poly([(*a,-1.36),(*d,-1.36),(*d,hd),(*a,ha)], SIDING, WALL)

    def facade(i, windows=(), doors=(), upper=(), gutter=None):
        a = ring[i]
        dx,dy = ring[(i+1)%len(ring)]-a
        length = np.hypot(dx,dy)
        face = Mesh()
        face.box(.07,length-.07,-.028,.018,-.85,.12,'concrete','#817f76')
        for x in windows:
            opening(face,lod,x,1.15,.94,1.24,'window',TRIM)
        for x,z in upper:
            opening(face,lod,x,.94,z,1.04,'window',TRIM)
        for x,w,h,kind in doors:
            # Sill datum relative to the smoothed game terrain.
            sill = {2: -.13}.get(i, .13)
            opening(face,lod,x,w,sill,h,kind,TRIM)
        if not lod and gutter:
            face.box(-.04,length+.04,-.19,.015,gutter-.12,gutter,'metal',TRIM)
            for x in [.19,length-.19]:
                face.box(x-.065,x+.065,-.105,.01,.11,gutter-.05,'paint',TRIM)
            face.tube((.25,-.145,.18),(.25,-.145,gutter-.07),.055,n=8,slot='metal',color=TRIM)
            face.tube((.25,-.145,.18),(.25,-.42,.12),.055,n=8,slot='metal',color=TRIM)
        house.add(face,(*a,0),np.arctan2(dy,dx))

    # The west roof is skewed relative to the main ridge.
    skew = Polygon([(-24,-16),(-17.8,-16),(-5.8,14),(-24,14)])
    west = box(-24,-16,-6.1,14)
    deck(west.intersection(skew),lambda x,y: 5.17+.42*(x+11.4-.4*y))
    deck(west.difference(skew),lambda x,y: 5.17-.42*(x+11.4-.4*y))
    deck(box(-6.1,-15,-2.3,0),lambda x,y: 4.41+.406*y)
    deck(box(-6.1,0,-2.3,15),lambda x,y: 4.41-.406*y)
    deck(box(-2.3,-15,2.46,-.35),lambda x,y: 4.95+.155*y)
    deck(box(2.46,-15,18,-.35),lambda x,y: 5.1+.39*(y+.35))
    deck(box(-2.3,-.35,18,15),lambda x,y: 5.1-.407*(y+.35))
    facade(1,[1.8,4.6,7.1])
    facade(2,doors=[(4.25,4.46,2.55,'roll')])
    facade(3,[2.4,5.8])
    facade(6,[1.71])
    facade(7,[2.18,5.58],gutter=3.09)
    facade(8,[1.15,3.55],gutter=3.01)
    facade(9,[2.3,4.51])
    facade(10,[2.1,4.2,9.75],[(6.82,1.08,2.1,'entry')],gutter=3.26)
    facade(11,[1.66,6.46],upper=[(4.17,3.01)])
    facade(12,[1.9,4.8,10.6,13.62],[(7.92,1.05,2.1,'entry')],gutter=3.27)
    if not lod:
        house.box(7.99,10.4,-5.74,-4.47,2.51,2.7,'roof_seam','#575c59')
        for x in [8.1,10.27]:
            house.box(x-.075,x+.075,-5.66,-5.51,-.33,2.54,'paint',TRIM)
        house.box(.21,.78,-11.53,-11.05,.5,1.32,'metal','#89857c')
    m.add(house,yaw=angle)

def opening(m, lod, x, width, bottom, height, kind, frame):
    """Joinery on a local south-facing wall, with a raised outer casing."""
    left, right = x-width/2, x+width/2
    top = bottom+height
    glass = '#38464a'
    panel = kind in ('slide', 'roll')
    colour = '#77746a' if panel else '#50554d' if kind=='entry' else glass
    m.box(left,right,-.04,.01,bottom,top,'metal_panel' if panel else 'wood' if kind=='entry' else 'glass',colour)
    if lod:
        return
    for u in [left,right]:
        m.box(u-.065,u+.065,-.16,.025,bottom-.023,top+.027,'paint',frame)
    m.box(left-.1,right+.1,-.18,.014,top,top+.13,'paint',frame)
    if panel:
        if kind=='roll':
            for h in np.arange(bottom+.44,top,.44):
                m.box(left+.02,right-.02,-.062,-.035,h-.018,h+.018,'metal','#494942')
        else:
            m.box(left-.4,right+.4,-.24,-.1,top+.1,top+.21,'metal','#474742')
            for u in [left+.13,x,right-.13]:
                m.box(u-.045,u+.045,-.12,-.032,bottom+.04,top-.04,'wood',frame)
            for u in [left+.12,x+.05]:
                m.tube((u,-.085,bottom+.15),(u+width/2-.23,-.085,top-.14),.056,n=6,slot='wood',color=frame)
        m.box(left+.02,right-.02,-.14,.02,bottom-.01,bottom+.09,'metal','#414039')
    elif kind=='entry':
        m.box(left+.17,right-.17,-.068,-.035,top-.94,top-.18,'glass',glass)
        m.box(right-.24,right-.1,-.15,-.04,bottom+.97,bottom+1.02,'metal','#b9ac8c')
        m.box(left-.16,right+.16,-.72,0,-.73,bottom+.01,'concrete','#928f85')
        m.box(left-.3,left-.14,-.22,0,top-.28,top-.03,'lit_glass','#d6c59d')
    else:
        m.box(left-.11,right+.11,-.21,.01,bottom-.07,bottom,'paint',frame)
        m.box(x-.026,x+.026,-.1,-.03,bottom+.01,top-.01,'paint',frame)
        m.box(left+.01,right-.01,-.11,-.025,bottom+height*.5-.03,bottom+height*.5+.03,'paint',frame)
