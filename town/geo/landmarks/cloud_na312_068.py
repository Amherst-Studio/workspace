"""Propane yard office and service bay in Sunderland.
MEASURED USGS MA_Western_1_B24 roof step across the tile seam.
FOUND https://www.superiorpluspropane.com/location/sunderland-ma/
and 2025 MassGIS aerial. INFERRED office on landscaped side.
MADE UP storefront rhythm, apron doors, paint and utility fittings.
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


NAME = 'sunderland_propane_yard'
IDS = ['na312-068']


def build(b, lod, m, pieces):
    angle = -.7063
    u,v = np.cos(angle),np.sin(angle)
    ring = np.array(b['ring']) @ np.array([[u,-v],[v,u]])
    yard = Mesh()
    shape = Polygon(ring)
    for l,r,z,roof,wall,slot in [(-11,2.72,3.06,'#495052','#b8b4a6','block'),
                                  (2.72,11,4.06,'#737578','#aaa99f','metal_panel')]:
        p = shape.intersection(box(l,-9,r,9))
        section(yard,p,lambda x,y:z,'roof_membrane',roof,slot,wall)
        pts = list(p.exterior.coords)
        for a,c in zip(pts,pts[1:]):
            if z<4 and a[0]==c[0]==2.72:
                continue
            yard.tube((*a,z),(*c,z),.081,n=6,slot='metal',color='#545756',caps=False)
    trim = '#e1ddd0'
    blue = '#3c596b'
    bays = {
        0:[('shutter',7.36,3.62,.13,3.42)],
        1:[('door',8.12,1.1,.12,2.22),('window',10.11,1.95,.89,2.26),
           ('window',13.2,1.94,.89,2.26),('window',16.25,1.94,.89,2.26)],
        2:[('window',2.65,1.85,1,2.32),('window',5.6,1.85,1,2.32),
           ('door',11.5,1.08,.2,2.3)],
        3:[('window',3.35,1.62,1.15,2.34),('door',9.44,1.12,.2,2.3),
           ('shutter',15.3,3.28,.24,3.51)]}
    for j,items in bays.items():
        facade(yard,ring,j,lod,items,trim,blue)
    if not lod:
        yard.box(-2.24,2.42,7.47,8.24,2.52,2.68,'metal',blue)
        for x in (-2.05,2.23):
            yard.tube((x,7.53,2.26),(x,8.12,2.52),.035,slot='metal',color=trim)
        for x in (3.68,8.07):
            yard.tube((x,-7.94,-.22),(x,-7.94,1.03),.087,slot='metal',color='#c79c43')
        yard.box(-3.7,-3.06,-7.75,-7.54,.86,1.55,'metal','#818281')
        for x in (-3.63,-3.14):
            yard.tube((x,-7.66,-.24),(x,-7.66,.87),.031,slot='metal',color='#636362')
    m.add(yard,yaw=angle)
