"""Christian Lane. Large transverse gable, narrow link and smaller west gable."""
NAME = 'cloud_na312_201'
IDS = ['na312-201']
YAW = -21
ROOF, CAP = 'roof_asphalt', '#797771'
SIDING, WALL, TRIM = 'clapboard', '#b6aa91', '#ded8c8'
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
            sill = {9: -.02}.get(i, .13)
            opening(face,lod,x,w,sill,h,kind,TRIM)
        if not lod and gutter:
            face.box(-.04,length+.04,-.19,.015,gutter-.12,gutter,'metal',TRIM)
            for x in [.19,length-.19]:
                face.box(x-.065,x+.065,-.105,.01,.11,gutter-.05,'paint',TRIM)
            face.tube((.25,-.145,.18),(.25,-.145,gutter-.07),.055,n=8,slot='metal',color=TRIM)
            face.tube((.25,-.145,.18),(.25,-.42,.12),.055,n=8,slot='metal',color=TRIM)
        house.add(face,(*a,0),np.arctan2(dy,dx))

    # Three distinct ridges. The link is offset north from the west ridge.
    deck(box(-25,-15,-7.1,0),lambda x,y: 5.87+.66*y)
    deck(box(-25,0,-7.1,15),lambda x,y: 5.87-.66*y)
    deck(box(-7.1,-15,3.8,1.1),lambda x,y: 4.87+.60*(y-1.1))
    deck(box(-7.1,1.1,3.8,15),lambda x,y: 4.87-.58*(y-1.1))
    deck(box(3.8,-15,9.35,15),lambda x,y: 7.52+.64*(x-9.35))
    deck(box(9.35,-15,23,15),lambda x,y: 7.52-.64*(x-9.35))
    facade(1,[2.3,5.9],gutter=3.29)
    facade(2,doors=[(3.9,3.5,2.45,'roll')])
    facade(3,[1.7,4.3,8.6],gutter=2.94)
    facade(5,[2.45])
    facade(7,[4.65],[(1.5,1.05,2.1,'entry')],gutter=3.22)
    facade(9,[1.6,4,9.8],[(7,1.16,2.1,'entry')],[(4.2,3.65),(7.3,3.65)])
    facade(10,[2,5.2,8.4,11],gutter=3.38)
    facade(11,[2.6,6,9],upper=[(5.5,3.68)])
    facade(13,[3.5,7,11],gutter=2.22)
    if not lod:
        house.box(9.42,11.86,-5.23,-4.22,2.52,2.69,'roof_seam','#575951')
        for x in [9.52,11.75]:
            house.box(x-.06,x+.06,-5.17,-5.05,-.33,2.56,'wood',TRIM)
        house.box(-3.4,-2.96,4.91,5.47,1.15,1.72,'metal','#827e72')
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
