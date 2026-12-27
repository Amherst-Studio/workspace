"""Two parallel low ranges and the narrow east covered link."""
NAME = 'cloud_na312_186'
IDS = ['na312-186']
YAW = -10.3
ROOF, CAP = 'roof_asphalt', '#878582'
SIDING, WALL, TRIM = 'metal_panel', '#a69f91', '#dfd9c9'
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
            sill = {4: .06, 15: .06, 21: .11-.003*x, 22: .0, 26: -.08}.get(i, .13)
            opening(face,lod,x,w,sill,h,kind,TRIM)
        if not lod and gutter:
            face.box(-.04,length+.04,-.19,.015,gutter-.12,gutter,'metal',TRIM)
            for x in [.19,length-.19]:
                face.box(x-.065,x+.065,-.105,.01,.11,gutter-.05,'paint',TRIM)
            face.tube((.25,-.145,.18),(.25,-.145,gutter-.07),.055,n=8,slot='metal',color=TRIM)
            face.tube((.25,-.145,.18),(.25,-.42,.12),.055,n=8,slot='metal',color=TRIM)
        house.add(face,(*a,0),np.arctan2(dy,dx))

    # South range with a lower extension into the yard.
    deck(box(-40,-16,40,-6.88),lambda x,y: 5.13+.394*(y+6.88))
    deck(box(-40,-6.88,40,-1.7),lambda x,y: 5.13-.399*(y+6.88))
    deck(box(-40,-1.7,13,2),lambda x,y: 2.64-.14*y)
    deck(box(-15,6.4,40,11.38),lambda x,y: 5.14+.414*(y-11.38))
    deck(box(-15,11.38,40,20),lambda x,y: 5.14-.416*(y-11.38))
    deck(box(-15,2,10,6.4),lambda x,y: 2.54+.134*(y-4))
    deck(box(10,2,18.38,6.4),lambda x,y: 3.92+.24*(y-4))
    # Open-sided connector. Preserve the clear route between the courts.
    link = Mesh()
    link.extrude([(-1.02,2.8),(1.02,2.8),(1.02,2.92),(0,3.17),(-1.02,2.92)],-2.22,6.68,ROOF,CAP)
    for u in [-1.38,2.12,5.84]:
        for v in [-.82,.82]:
            link.box(u-.07,u+.07,v-.07,v+.07,-.35,2.86,'metal',TRIM)
    house.add(link,(19.38,0,0),np.pi/2)
    facade(3,[2,6.7,11,17,20],gutter=2.93)
    facade(4,[2.4,10.93],[(5,3.8,2.62,'roll')])
    facade(5,[3,5],[(7.35,1,2.1,'entry')])
    facade(7,[2,4,8],gutter=3.04)
    facade(11,[3.2,7])
    facade(13,[3.3,6.3])
    facade(15,[4.4,12.7,18,24],[(8,1.05,2.1,'entry')],gutter=2.97)
    facade(16,doors=[(4.9,4.35,2.8,'roll')])
    facade(17,[2.1,6.4,12.5],[(9.4,1.05,2.1,'entry')],gutter=3.11)
    facade(19,doors=[(2.3,1.34,2.09,'entry')])
    facade(21,[2.4,7.5,10,17,20.4,26],[(5,1.13,2.1,'entry'),(13.5,3.7,2.61,'roll'),
            (23.45,1.09,2.1,'entry'),(30.5,3.62,2.65,'roll'),(36.2,3.62,2.65,'roll')],gutter=3.06)
    facade(22,[1.7,8],[(5,1.2,2.1,'entry')])
    facade(23,[3.5,6.3],gutter=3.01)
    facade(25,[3,7],gutter=2.95)
    facade(26,doors=[(4.93,4.31,2.88,'roll')])
    facade(27,[3,6])
    if not lod:
        for u in [-25,-4,13,25]:
            house.box(u-.32,u+.32,-12.07,-11.53,2.81,2.99,'metal','#525656')
        for u in [-2,4,11,23]:
            house.box(u-.28,u+.28,16.18,16.67,.66,1.27,'metal','#817e72')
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
