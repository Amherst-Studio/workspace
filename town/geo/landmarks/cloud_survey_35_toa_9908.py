"""Cross-wing building near North Maple Street.

MEASURED: long east-west ridge and higher perpendicular crossing from lidar.
FOUND: https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
shows the standing cross, dark roof, bright roof fixtures and paved south access.
INFERRED: south entry and pale walls. MADE UP: glazing, doors and fittings.
"""
from math import cos, sin, dist, atan2
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_west_condos_rows_common import bar, done, door, lamp, wall

NAME = 'cloud_survey_35_toa_9908'
IDS = ['toa-9908']
ANGLE = -.086
C, S = cos(ANGLE), sin(ANGLE)
COLORS = dict(wall='#b5ae9d', trim='#bdbaae', sash='#aaa89b', door='#5e686a')
EAVE = 3.40
US = (-5.0,1.45,7.9)
VS = (-6.25,-.06,6.13)


def local(x, y):
    return C*x+S*y, -S*x+C*y


def world(u, v, z):
    return C*u-S*v, S*u+C*v, z


def roof(u, v):
    if u < -26.7:
        return 3.41 + max(0, 1.41-.49*abs(v-3.84))
    return EAVE + max(0,4.27-.69*abs(v+.06)) + max(0,4.54-.70*abs(u-1.45))


def height(u, v, west):
    # Separate west link avoids projecting the ridge past the end gable.
    return roof(min(u,-26.71) if west else max(u,-26.69),v)


def build(record, lod, model, pieces):
    ring = list(orient(Polygon([local(*p) for p in record['ring']])).exterior.coords)[:-1]
    footprint = Polygon(ring)
    xcuts = [-40,-26.7,*US,34]
    ycuts = [-19,VS[0],VS[1],2.2,3.84,5.2,VS[2],17]
    for a,b in zip(xcuts,xcuts[1:]):
        west = b <= -26.7
        for c,d in zip(ycuts,ycuts[1:]):
            face = footprint.intersection(box(a,c,b,d))
            for part in getattr(face,'geoms',(face,)):
                if part.geom_type == 'Polygon' and part.area > .001:
                    for tri in constrained_delaunay_triangles(part).geoms:
                        if tri.area > .00005:
                            model.poly([world(u,v,height(u,v,west)) for u,v in
                                        list(orient(tri).exterior.coords)[:-1]],'roof_asphalt',
                                       '#66635e' if c < -.06 else '#615f59')
    # Meeting between the small west link and the main gabled building.
    for a,b in ((2.2,3.84),(3.84,5.2)):
        delta = lambda v: height(-26.7,v,False)-height(-26.7,v,True)
        split = [a,b]
        if delta(a)*delta(b) < 0:
            split.insert(1,a+(b-a)*delta(a)/(delta(a)-delta(b)))
        for c,d in zip(split,split[1:]):
            west = delta((c+d)/2) > 0
            coords = [(v,height(-26.7,v,side)) for v,side in
                      ((d,True),(c,True),(c,False),(d,False))]
            points = list(dict.fromkeys((round(v,8),round(z,8)) for v,z in coords))
            if len(points) >= 3:
                model.poly([world(-26.7,v,z) for v,z in points][::1 if west else -1],
                           'clapboard',COLORS['wall'])

    for index,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def at(t):
            return tuple(x+(y-x)*t for x,y in zip(a,b))

        cuts = [0.,1.]
        for axis,lines in enumerate((xcuts,ycuts)):
            if abs(b[axis]-a[axis]) > .001:
                cuts.extend(t for k in lines if .0001 < (t:=(k-a[axis])/(b[axis]-a[axis])) < .9999)
        start,end = world(*a,0)[:2],world(*b,0)[:2]
        length = dist(start,end)
        west = at(.5)[0] < -26.7
        top = [(t*length,height(*at(t),west)) for t in sorted(set(cuts))]
        u,v = at(.5)
        entry = (v < -13 and length > 5) or (v > 12.5 and length > 6)
        access = length > 9 and (u > 27 or (u < -24 and v < 0))
        door_width = 1.75 if entry else 1.1
        portal = [(length*.5-door_width/2,length*.5+door_width/2,-.12,1.98)] if entry or access else []
        count = int(length/2.6)
        centers = [length*(i+1)/(count+1) for i in range(count)]
        windows = [(x-.54,x+.54,.84,2.36) for x in centers
                   if not portal or abs(x-length*.5)>1.65]
        face = wall(model,start,end,-.54,top,COLORS,lod,wins=windows,holes=portal,k=index)
        if portal:
            door(face,length*.5,-.12,COLORS,lod,w=door_width,storm=not entry)
            if not lod:
                lamp(face,length*.5+door_width*.65,2.14)
                bar(face,length*.5-door_width*.75,length*.5+door_width*.75,-.48,-.15,
                    .0,.54,'#969186','concrete','bd')
        if not lod and length > 6:
            bar(face,length-.22,length-.15,-.15,3.30,0,.10,COLORS['trim'],'metal')
        done(model,face)
    if not lod:
        for u,v in ((-.4,2.4),(3.85,1.8),(1.28,-3.1),(2.8,-4.5)):
            # Roof fixtures visible as light rectangles at the crossing.
            fixture = Mesh()
            fixture.box(-.37,.37,-.53,.53,-.34,.22,'metal_panel','#a2a49e','d')
            model.add(fixture,world(u,v,roof(u,v)),ANGLE)
