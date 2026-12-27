"""Connected farmstead, Sunderland.
MEASURED four changes of ridge at the field and road wings (3DEP 2024).
FOUND pale front dormers and rusted barn pitch in MassGIS 2025 imagery.
INFERRED residential east, farm use west. MADE UP fenestration and finishes.
See out/research/na312-042.md for links and uncertainty.
"""
import numpy as np
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from mesh import Mesh


def section(m, plan, height, finish, color, siding, wall):
    """Cap a planar roof section and carry the perimeter down to grade."""
    if plan.is_empty:
        return
    if plan.geom_type == 'MultiPolygon':
        for part in plan.geoms:
            section(m, part, height, finish, color, siding, wall)
        return
    points = list(orient(plan).exterior.coords)[:-1]
    top = [(x,y,height(x,y)) for x,y in points]
    m.poly(top,finish,color)
    for a,c in zip(top,top[1:]+top[:1]):
        m.poly([(*a[:2],-1.2),(*c[:2],-1.2),c,a],siding,wall)


def facade(m, ring, j, lod, bays, trim, leaf):
    """Opening positions measured along one counterclockwise edge."""
    a = ring[j]
    v = ring[(j+1)%len(ring)]-a
    q = Mesh()
    for kind, x, width, sill, head in bays:
        l, r = x-width/2, x+width/2
        glazing = kind == 'window'
        q.box(l,r,-.032,-.008,sill,head,'glass' if glazing else 'metal_panel',
              '#405460' if glazing else leaf)
        if lod:
            continue
        for u in (l-.08,r):
            q.box(u,u+.08,-.16,-.005,sill,head,'paint',trim)
        q.box(l-.11,r+.11,-.19,-.004,head,head+.095,'metal',trim)
        q.box(l-.09,r+.09,-.2,-.006,sill-.085,sill,'concrete','#99988c')
        if glazing:
            q.box(x-.026,x+.026,-.096,-.025,sill,head,'metal',trim)
            y = sill+(head-sill)*.56
            q.box(l,r,-.086,-.034,y,y+.04,'metal',trim)
        elif kind == 'door':
            q.box(l+.13,r-.13,-.052,-.03,sill+1.13,head-.14,'glass','#354551')
            q.box(r-.17,r-.11,-.12,-.03,sill+.83,sill+1.11,'metal','#c2bfae')
            q.box(l-.12,r+.12,-.5,-.01,sill-.21,sill-.09,'concrete','#87857d')
            q.box(l-.04,l+.24,-.23,-.02,head+.21,head+.35,'metal','#514f49')
            q.box(l,l+.21,-.2,-.08,head+.165,head+.21,'lit_glass','#eee4ba')
        else:
            for y in np.arange(sill+.23,head-.08,.27):
                q.box(l,r,-.057,-.031,y,y+.023,'metal',leaf)
            q.box(x-.16,x+.16,-.1,-.04,sill+.14,sill+.21,'metal','#373b39')
    m.add(q,(*a,0),np.arctan2(v[1],v[0]))


NAME = 'sunderland_connected_farm'
IDS = ['na312-042']


def build(b, lod, m, pieces):
    angle = .4204
    u,v = np.cos(angle),np.sin(angle)
    ring = np.array(b['ring']) @ np.array([[u,-v],[v,u]])
    farm = Mesh()
    plan = Polygon(ring)
    white = '#d6d2bf'
    for l,r,ridge,h,slope in [(-20,-4.48,.79,7.66,.618),(-4.48,5.53,5.85,6.84,.657),
                               (5.53,11.8,3.65,6.04,.58),(11.8,24,2.15,7.73,.536)]:
        barn = l < -10
        for side in (-1,1):
            low,high = sorted([ridge, ridge+side*18])
            # The outer bays break to a shallower pitch on both sides.
            if barn:
                br = ridge + side*5.45
                outer = plan.intersection(box(l,low if side<0 else br,r,br if side<0 else high))
                section(farm,outer,lambda x,y:4.2919-.36*abs(y-br),
                        'roof_seam' if side<0 else 'roof_asphalt',
                        '#a27158' if side<0 else '#787971','board_batten','#89796a')
                low,high = sorted([br,ridge])
            p = plan.intersection(box(l,low,r,high))
            color = '#c1b3a1' if barn and side<0 else '#787971' if barn else '#848480'
            section(farm,p,lambda x,y:h-slope*abs(y-ridge),
                    'roof_seam' if barn and side<0 else 'roof_asphalt',color,
                    'board_batten' if barn else 'clapboard','#89796a' if barn else '#ccc7b7')
    # Road wing has two little cross gables on its southern pitch.
    for x in (14.3,20.05):
        dormer = Mesh()
        dormer.extrude([(-1.23,5.21),(1.23,5.21),(1.23,6.37),(0,7.16),(-1.23,6.37)],
                       -1.56,1.14,'clapboard',white)
        for side in (-1,1):
            dormer.extrude([(0,7.16),(side*1.36,6.29),(side*1.36,6.38),(0,7.25)],
                           -1.73,1.21,'roof_asphalt','#858580')
        farm.add(dormer,(x,0,0),np.pi/2)
        facade(farm,np.array([[x-1,-1.56],[x+1,-1.56]]),0,lod,
               [('window',1,.94,5.58,6.48)],white,'#454939')
    bays = {
        0:[('window',x,1.06,2,3.46) for x in (1.9,6.9)]+[('window',4.4,1.12,4.55,5.97)],
        1:[('window',x,1,1.72,3.05) for x in (2,5.6,9,14.1)],
        3:[('window',x,.92,0.82,1.82) for x in (2.25,6.5,13.4,19.8)],
        4:[('window',x,1,1.3,2.43) for x in (4,10.5,16)],
        5:[('shutter',6.3,4.1,-.43,2.31)],
        6:[('door',7.8,1.06,.15,2.25)],
        7:[('window',1.8,1,1.16,2.51),('door',4.6,1.08,.35,2.45),('window',8,1.35,1.26,2.57)],
        9:[('window',2,1.48,1.35,2.68)],
        11:[('window',1.58,1,1.72,3.21),('door',5.16,1.1,.92,3.02),
            ('window',8.19,1.13,1.86,3.32),('window',11,1.13,1.86,3.32)]}
    for j,items in bays.items():
        facade(farm,ring,j,lod,items,white,'#4d6059' if j!=5 else '#614e40')
    if not lod:
        # Raised roadside landing follows the class 2 grade at this door.
        farm.box(14.63,16.15,-2.23,-1.62,-1.18,.70,'stone','#837e70')
        for x,y,h in [(18.3,2.5,8.37),(8,4.13,6.69)]:
            farm.box(x-.31,x+.31,y-.25,y+.25,h-1.55,h,'brick','#875746')
            farm.box(x-.38,x+.38,y-.31,y+.31,h,h+.11,'stone','#a5a39c')
        for x in np.arange(-18,-4.8,.68):
            farm.tube((x,-9.21,2.68),(x,-4.66,4.32),.025,n=5,slot='metal',color='#9d7760')
    m.add(farm,yaw=angle)
