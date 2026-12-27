"""Sunderland materials yard, linked workshop and office.
MEASURED three draining planes and plant clusters in MA_Western_1_B24.
FOUND light west extension, darker shop and rooftop fans on MassGIS 2025.
INFERRED high east offices by parking, workshop opposite trucks.
MADE UP door spacing, windows, lamps, ground finishes and plant detailing.
See out/research/na312-071.md for sources including https://asmg.com/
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


NAME = 'sunderland_materials_works'
IDS = ['na312-071']


def build(b, lod, m, pieces):
    angle = .5162
    u,v = np.cos(angle),np.sin(angle)
    ring = np.array(b['ring']) @ np.array([[u,-v],[v,u]])
    works = Mesh()
    plan = Polygon(ring)
    extension = box(-55,-12,-25.72,5)
    office = box(18.56,-30,40,-2.16)
    main = plan.difference(extension).difference(office)
    section(works,plan.intersection(extension),lambda x,y:7.44+.081*x,
            'roof_membrane','#cecac1','block','#a6a398')
    # The change in membrane tone divides the shop above the vehicle bays.
    for l,r,shade in [(-26,0,'#6c7071'),(0,38,'#555c60')]:
        section(works,main.intersection(box(l,-10,r,20)),lambda x,y:6.44-.021*y,
                'roof_membrane',shade,'metal_panel','#aaa99e')
    section(works,plan.intersection(office),lambda x,y:8.84-.009*y,
            'roof_membrane','#65696b','brick','#876356')
    trim = '#d1ccbe'
    blue = '#435359'
    # South apron rises to the east. Keep high vehicle doors at the west end.
    bays = {
        0:[('window',x,2.2,1.74,3.16) for x in (3,7.25,11.5,15.75)],
        1:[('window',x,2,1.54,3.09) for x in (4,8,12,16,20,24,28)]
          +[('door',33,1.1,.45,2.55),('shutter',43,4.36,-.86,3.91),
            ('shutter',51.6,4.36,-.92,3.91)],
        2:[('shutter',6.8,4.32,-.96,4.15)],
        3:[('window',x,1.54,1.06,2.43) for x in (3.3,11,18)],
        5:[('shutter',15.4,3.6,-1.01,2.91),('door',20.46,1.07,-.99,1.11)]
          +[('shutter',x,4.28,-.97,3.63) for x in (25.9,32.4,38.9,45.4)]
          +[('door',49.73,1.12,-.74,1.36),
            ('shutter',56.3,4.23,.35,4.87),('shutter',63,4.23,.4,4.87)],
        6:[('window',x,1.76,1.42,3.03) for x in (3.1,7.3,11.5,15.7)]
          +[('window',x,1.76,5.27,6.88) for x in (3.1,7.3,11.5,15.7)],
        7:[('window',x,2.09,y,y+1.65) for x in (2.33,6.51,10.69,14.87) for y in (1.61,5.39)],
        8:[('window',x,1.92,5.34,6.95) for x in (2.1,6,9.9,13.8,17.7,21.6)]
          +[('window',x,1.92,1.59,3.2) for x in (2.1,6,13.8,17.7,21.6)]
          +[('door',9.31,1.05,.48,2.58),('door',10.55,1.05,.48,2.58)]}
    for j,items in bays.items():
        facade(works,ring,j,lod,items,trim,'#bcbdb8' if j==5 else blue)
    # Long coping over the office, following the skewed outside footprint.
    for j in (6,7,8):
        a,c = ring[j],ring[j+1]
        works.tube((*a,8.97-.009*a[1]),(*c,8.97-.009*c[1]),.19,n=6,
                   slot='metal',color='#888983',caps=False)
    works.box(36.09,36.74,-18.29,-15.76,-1.2,.264,"concrete","#87857d")
    works.box(35.99,37.58,-19.29,-14.86,3.03,3.22,'metal',blue)
    works.box(24.78,26.49,9.05,11.71,6.09,8.07,'metal_panel','#bbb9ae')
    for x in (26.15,28):
        for y in (-11.3,-12.96,-14.62):
            works.box(x-.57,x+.57,y-.62,y+.62,8.86,9.93,'metal','#999b93')
            if not lod:
                works.tube((x,y,9.93),(x,y,10.12),.47,n=12,slot='metal',color='#4e5351')
                for d in (-.25,0,.25):
                    works.box(x-.37,x+.37,y+d-.026,y+d+.026,10.12,10.16,'metal',trim)
    if not lod:
        for x,y in [(-4.7,-2.6),(9.5,5.3),(-17,10)]:
            z = 6.44-.021*y
            works.tube((x,y,z-.1),(x,y,z+.46),.36,slot='metal',color='#adafa9')
            works.tube((x,y,z+.46),(x,y,z+.59),.5,slot='metal',color='#d2cfbd')
        for x in (36.51,37.3):
            works.tube((x,-19,.1),(x,-19,3.03),.065,slot='metal',color=blue)
        for x in (-45.2,-41.4):
            works.box(x-.27,x+.27,-7.83,-7.3,.26,1.24,'metal','#777e7d')
        for x in (-47.8,-38.4,-26.52):
            works.tube((x,-7.62,-1.18),(x,-7.62,7.41+.081*x),.10,slot='metal',color=trim)
        for y in (-5.9,1.6):
            works.box(-49.32,-49.03,y-.51,y+.51,1.72,2.46,'metal',blue)
            for h in np.arange(1.75,2.48,.113):
                works.box(-49.41,-49.31,y-.53,y+.53,h,h+.045,'metal',trim)
    m.add(works,yaw=angle)
