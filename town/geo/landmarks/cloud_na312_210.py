"""Green cross-gabled agricultural range beside the field track."""
NAME = 'cloud_na312_210'
IDS = ['na312-210']
YAW = 8
ROOF, CAP = 'roof_seam', '#748c7e'
SIDING, WALL, TRIM = 'board_batten', '#978775', '#cdc5ac'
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
                house.poly([(*a,-.54),(*d,-.54),(*d,hd),(*a,ha)], SIDING, WALL)

    def facade(i, windows=(), doors=(), upper=(), gutter=None):
        a = ring[i]
        dx,dy = ring[(i+1)%len(ring)]-a
        length = np.hypot(dx,dy)
        face = Mesh()
        face.box(.07,length-.07,-.048,.018,-.55,.12,'concrete','#817f76')
        for x in windows:
            opening(face,lod,x,1.15,.94,1.24,'window',TRIM)
        for x,z in upper:
            opening(face,lod,x,.94,z,1.04,'window',TRIM)
        for x,w,h,kind in doors:
            opening(face,lod,x,w,.13,h,kind,TRIM)
        if not lod and gutter:
            face.box(-.04,length+.04,-.19,.015,gutter-.12,gutter,'metal',TRIM)
            for x in [.19,length-.19]:
                face.box(x-.065,x+.065,-.105,.01,.11,gutter-.05,'paint',TRIM)
            face.tube((.25,-.145,.18),(.25,-.145,gutter-.07),.055,n=8,slot='metal',color=TRIM)
            face.tube((.25,-.145,.18),(.25,-.42,.12),.055,n=8,slot='metal',color=TRIM)
        house.add(face,(*a,0),np.arctan2(dy,dx))

    # Breaks at -17.24 and 15.62 isolate the low end roofs.
    deck(box(-22,-14,-17.24,4),lambda x,y: 3.58+.58*(x+17.24))
    deck(box(15.62,-14,22,4),lambda x,y: 3.68-.39*(x-15.62))
    deck(box(5,4,22,12),lambda x,y: 3.73-.318*(y-4))
    deck(box(-17.24,-2.19,15.62,4),lambda x,y: 7.58-.69*(y+2.19))
    # Valley intersections follow the equal-height lines of the two pitches.
    apex = (-.83,-2.19)
    left = (-6.46,-8.4)
    right = (4.80,-8.4)
    deck(Polygon([(-17.24,-8.4),left,apex,(-17.24,-2.19)]),lambda x,y: 7.58+.68*(y+2.19))
    deck(Polygon([apex,right,(15.62,-8.4),(15.62,-2.19)]),lambda x,y: 7.58+.68*(y+2.19))
    deck(Polygon([left,(-.83,-8.4),apex]),lambda x,y: 7.58+.75*(x+.83))
    deck(Polygon([apex,(-.83,-8.4),right]),lambda x,y: 7.58-.75*(x+.83))
    facade(0,[2.88,10.3,13,22.41,29.94,32.21],
            [(6.1,3.84,2.86,'roll'),(17.46,4.5,3.84,'slide'),(26.22,1.04,2.1,'entry')],
            [(17.46,5.04)])
    facade(1,[2.47,5.42,9.1],gutter=2.55)
    facade(2,[8.41],[(3.38,3.3,1.96,'roll')],gutter=2.42)
    facade(3,[2.23])
    facade(4,[3.33,8.36,17.25,21.41],[(12.66,1.08,2.1,'entry')],gutter=3.72)
    facade(5,[2.86,7.45],gutter=2.84)
    if not lod:
        for u in [-16.9,-9.4,-4.86,3.23,9.17,15.31]:
            house.box(u-.09,u+.09,-8.04,-7.75,.16,3.54,'wood',TRIM)
        for u in [-16.6,-14.71,12.53]:
            house.box(u-.37,u+.37,3.04,3.56,.74,1.46,'metal','#6d7269')
        house.box(-17.26,15.65,-2.28,-2.1,7.52,7.64,'metal','#678174')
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
        m.box(left-.16,right+.16,-.72,0,-.24,bottom+.01,'concrete','#928f85')
        m.box(left-.3,left-.14,-.22,0,top-.28,top-.03,'lit_glass','#d6c59d')
    else:
        m.box(left-.11,right+.11,-.21,.01,bottom-.07,bottom,'paint',frame)
        m.box(x-.026,x+.026,-.1,-.03,bottom+.01,top-.01,'paint',frame)
        m.box(left+.01,right-.01,-.11,-.025,bottom+height*.5-.03,bottom+height*.5+.03,'paint',frame)
