"""Sunderland, staggered brown gables.
MEASURED USGS spring 2024, four ridge profiles and a stack at the central joint.
FOUND https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
Brown coverings, drive on NE side. INFERRED residential and garage uses.
MADE UP siding, trim, doors, sash and rainwater fittings. LOOKS UNPROVEN.
"""
import math
import numpy as np
from mesh import Mesh


def fold(m, outline, axis, profile, surface, colour, siding, wall, base):
    """Close each planar strip between measured breaks with its own rake and fascia."""
    from shapely.geometry import Polygon, box
    from shapely.geometry.polygon import orient
    p = Polygon(outline)
    for (u, h), (v, k) in zip(profile, profile[1:]):
        strip = box(u,-80,v,80) if axis == 0 else box(-80,u,80,v)
        face = p.intersection(strip)
        if face.area < .001:
            continue
        pts = list(orient(face).exterior.coords)[:-1]
        top = [(x,y,h+(k-h)*(q[axis]-u)/(v-u)) for q in pts for x,y in [q]]
        m.poly(top, surface, colour)
        for a,b in zip(top,top[1:]+top[:1]):
            if abs(a[axis]-b[axis]) < .0001 and min(abs(a[axis]-u),abs(a[axis]-v)) < .0001:
                if not p.boundary.buffer(.001).covers(PolygonLine(a,b)):
                    continue
            c,d = [(*q[:2],q[2]-.14) for q in (a,b)]
            m.poly([c,d,b,a],'metal',colour)
            m.poly([(*a[:2],base),(*b[:2],base),d,c],siding,wall)


def PolygonLine(a,b):
    from shapely.geometry import LineString
    return LineString([a[:2],b[:2]])


def elevation(m, r, edge, lod, top, siding, wall, trim, openings=(), pipe=False):
    """Edge-local masonry plinth and cut reveals. Openings are centre, width, sill, head, type."""
    a,b = r[edge],r[(edge+1)%len(r)]
    dx,dy = b-a
    length = math.hypot(dx,dy)
    f = Mesh()
    def panel(x,X,z,Z,slot,c,y=0):
        if X>x and Z>z:
            f.poly([(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],slot,c)
    panel(0,length,-1.15,0,'concrete','#79766e')
    left = 0
    for mid,w,s,h,kind in openings:
        l,u = mid-w/2,mid+w/2
        assert left<=l and u<=length and h<=top, (edge,l,u,length)
        panel(left,l,0,top,siding,wall)
        panel(l,u,0,s,siding,wall)
        panel(l,u,h,top,siding,wall)
        left = u
        glass = kind=='light'
        panel(l,u,s,h,'glass' if glass else 'wood','#374852' if glass else '#51483a',.12 if not lod else 0)
        if lod:
            continue
        for x in [l,u]:
            f.box(x-.05,x+.05,-.065,.13,s-.035,h+.035,'wood',trim)
        f.box(l-.075,u+.075,-.095,.14,h,h+.085,'wood',trim)
        f.box(l-.06,u+.06,-.15,.145,s-.055,s+.015,'concrete' if not glass else 'wood',trim)
        if glass:
            f.box(l,u,.035,.11,(s+h)/2-.025,(s+h)/2+.025,'wood',trim)
            f.box(mid-.022,mid+.022,.06,.115,s,h,'wood',trim)
        elif kind=='entry':
            panel(l+.15,u-.15,h-.91,h-.18,'glass','#3c5057',.10)
            for z in (s+.17,s+.84,h-.95,h-.14):
                f.box(l+.07,u-.07,.036,.09,z,z+.045,'wood',trim)
            f.box(u-.18,u-.13,-.04,.12,s+.86,s+1.12,'metal','#b2a17a')
            f.box(l-.25,u+.25,-.88,.02,s-.22,s-.06,'concrete','#908c80')
            f.box(l-.36,l-.19,-.16,.01,s+1.63,s+1.93,'metal','#383738')
            f.box(l-.34,l-.21,-.19,-.15,s+1.68,s+1.88,'lit_glass','#e4d6b3')
        else:
            for x in np.linspace(l+.12,u-.12,max(3,int(w/.28))):
                f.box(x-.019,x+.019,.075,.115,s+.04,h-.04,'wood','#726556')
            for z in (s+.25,h-.25):
                f.box(l+.05,u-.05,.025,.07,z,z+.11,'wood',trim)
            f.box(mid-.04,mid+.04,-.02,.11,s,h,'wood',trim)
            for x in (mid-.14,mid+.14):
                f.box(x-.024,x+.024,-.075,.10,s+.89,s+1.16,'metal','#25262a')
    panel(left,length,0,top,siding,wall)
    if not lod and length>.6:
        f.box(.01,.12,-.052,.01,.025,top,'wood',trim)
        if pipe:
            f.box(length-.22,length-.125,-.135,.01,.17,top,'metal','#626565')
            for z in (.38,top-.25):
                f.box(length-.24,length-.105,-.15,0,z,z+.04,'metal','#474441')
    m.add(f,(*a,0),math.atan2(dy,dx))


NAME = 'cloud_na312_018'
IDS = ['na312-018']


def build(b,lod,m,pieces):
    angle = math.radians(17.3)
    c,s = math.cos(angle),math.sin(angle)
    r = np.array(b['ring']) @ [[c,-s],[s,c]]
    f = Mesh()
    wall,trim = '#b4ad96','#ded9c9'
    def roof(points, profile, colour):
        fold(f, points, 1, profile, 'roof_asphalt',colour,'clapboard',wall,2.35)
    west = (-8.32,-5.114)
    joint = (1.59,2.68)
    roof([r[4],r[5],r[6],west],[(-6,2.65),(-.78,5.84),(5,2.48)],'#715950')
    roof([r[2],r[3],r[4],west,r[7],r[8],joint],[(-6,2.54),(-.1,6.23),(6,2.7)],'#735c50')
    roof([r[0],r[1],r[2],joint,r[8],r[9],r[13]],[(-1,2.55),(2.72,5.11),(8,2.32)],'#69554a')
    roof([r[9],r[10],r[11],r[12],r[13]],[(-3,2.26),(1.14,4.81),(5.5,2.37)],'#665349')
    f.box(.5,1.14,2.12,3.05,4.1,7.12,'brick','#925f4d')
    f.box(.43,1.21,2.05,3.12,7.12,7.27,'stone','#928980')
    windows = lambda *xs: [(x,1.09,.83,2.11,'light') for x in xs]
    bays = {0:windows(1.6,3.4)+[(6.5,1,.18,2.28,'entry')],
            2:windows(1.75,4.4,7.9),4:windows(2,5.9),5:windows(2.6,6.5),
            6:windows(2.3,5.7,11,13.1,15.4),7:[(2,1,.11,2.21,'entry')],
            8:windows(1.5,5.65),10:windows(3.8),
            11:[(2.02,3,.08,2.29,'bay'),(5.46,3,.08,2.29,'bay')],12:windows(4.3)}
    for i in range(len(r)):
        elevation(f,r,i,lod,2.35,'clapboard',wall if i%3 else '#aaa590',trim,bays.get(i,()),i in (0,4,6,10))
    m.add(f,yaw=angle)
