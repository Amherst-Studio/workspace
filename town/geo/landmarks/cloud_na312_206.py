"""Return barn with a recessed low west lean-to and higher through ridge."""
NAME = 'cloud_na312_206'
IDS = ['na312-206']
YAW = -2.4
ROOF, CAP = 'roof_asphalt', '#726960'
SIDING, WALL, TRIM = 'board_batten', '#806253', '#baa98c'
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
            sill = {4: .08, 5: -.30, 6: -.24, 7: -.04}.get(i, .13)
            opening(face,lod,x,w,sill,h,kind,TRIM)
        if not lod and gutter:
            face.box(-.04,length+.04,-.19,.015,gutter-.12,gutter,'metal',TRIM)
            for x in [.19,length-.19]:
                face.box(x-.065,x+.065,-.105,.01,.11,gutter-.05,'paint',TRIM)
            face.tube((.25,-.145,.18),(.25,-.145,gutter-.07),.055,n=8,slot='metal',color=TRIM)
            face.tube((.25,-.145,.18),(.25,-.42,.12),.055,n=8,slot='metal',color=TRIM)
        house.add(face,(*a,0),np.arctan2(dy,dx))

    # The north gable dies into the main roof along two sloping valleys.
    deck(box(-25,-15,25,-4.86),lambda x,y: 8.24+.644*(y+4.86))
    peak = (-12.47,-3.62)
    west = (-16.45,.48)
    east = (-8.6,.48)
    deck(Polygon([(-25,-4.86),(25,-4.86),(25,.48),east,peak,west,(-25,.48)]),
         lambda x,y: 8.24-.61*(y+4.86))
    deck(Polygon([west,peak,(-12.47,15),(-16.45,15)]),lambda x,y: 7.48+.63*(x+12.47))
    deck(Polygon([peak,east,(-7, .48),(-7,15),(-12.47,15)]),lambda x,y: 7.48-.65*(x+12.47))
    deck(box(-25,.48,-16.45,15),lambda x,y: 3.44+.26*(x+16.45))
    facade(0,[2.6,5.3,8.1],gutter=4.21)
    facade(1,doors=[(4.35,3.6,3.38,'slide')])
    facade(2,[2.5],gutter=4.78)
    facade(4,[2.3],[(6.12,1.08,2.1,'entry'),(10.05,4,4.08,'slide')],[(10,5.34)])
    facade(5,[2.8,6.7,10.3,14.5,24,28.6,33.5],[(18.1,1.12,2.1,'entry')],gutter=4.85)
    facade(6,doors=[(4.9,4.12,4.14,'slide')],upper=[(4.9,5.44)])
    facade(7,[2.6,8,16.6,21.5],[(12,3.28,3.31,'roll')],gutter=5.02)
    if not lod:
        for x in np.arange(-18.22,19,3.74):
            house.box(x-.07,x+.07,-10.02,-9.8,.23,4.72,'wood','#916f5a')
        house.box(-1.7,.48,-10.92,-9.82,2.5,2.66,'metal','#685e55')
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
