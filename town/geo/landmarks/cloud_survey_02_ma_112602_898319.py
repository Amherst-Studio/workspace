"""Bay Road farm outbuilding with a raised roof ridge and east addition.

Measured from the scan and orthophoto. The outbuilding stands off the farm
yard behind the connected complex. The central ridge is steeper than the
outer roof and tapers toward the south yard. Facade finishes, bay openings
and the use of the east wing are inferred from the agricultural setting.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesh import Mesh
from old_campus_common import W, bx, face, lamp, wall

NAME = 'cloud_survey_02_ma_112602_898319'
IDS = ['ma-112602_898319']

ANGLE = math.atan2(.99942, .03398)
C, S = math.cos(ANGLE), math.sin(ANGLE)
WALL, TRIM = '#a9a39a', '#676664'
MAIN_ROOF, WING_ROOF = '#535355', '#696865'

# z = a*u + b*v + c, in metres. Three broad pitches and a raised central ridge.
LOWER = ((.0, .228, 5.39), (.0, -.187, 6.65), (-.38, .0, 8.486))
RIDGE = ((.0, 1.12, 3.14), (.0, -.74, 10.78), (.0, .0, 7.93),
         (-1.45, .0, 17.935))
EAST_WING = (.0, .0, 2.92)
CONNECTOR = (-.062, .03, 3.73)


def height(plane, u, v):
    a, b, c = plane
    return a*u + b*v + c


def selected(planes, u, v):
    return min(planes, key=lambda p: height(p, u, v))


def main_plane(u, v):
    broad = selected(LOWER, u, v)
    ridge = selected(RIDGE, u, v)
    return max((broad, ridge), key=lambda p: height(p, u, v))


def partition(area):
    cells = [area]
    planes = LOWER + RIDGE
    for i, (a, b, c) in enumerate(planes):
        for d, e, f in planes[:i]:
            x, y, h = a-d, b-e, f-c
            if max(abs(x), abs(y)) < .001:
                continue
            if abs(x) > abs(y):
                line = LineString([((h-y*v)/x, v) for v in (-40, 40)])
            else:
                line = LineString([(u, (h-x*u)/y) for u in (-40, 40)])
            cells = [part for cell in cells for part in split(cell, line).geoms
                     if part.area > .0005]
    return cells


def draw_roof(m, area, plane, color):
    ring = list(dict.fromkeys((round(u,5),round(v,5)) for u,v in
                              list(orient(area.simplify(.001), sign=1).exterior.coords)[:-1]))
    m.poly([(u,v,height(plane,u,v)) for u,v in ring], 'roof_seam', color)


def exterior(m, outline, cells, height_at, lod):
    ring = list(orient(outline, sign=1).exterior.coords)
    for p, q in zip(ring, ring[1:]):
        if math.dist(p,q) < .03:
            continue
        edge = LineString([p,q])
        distances = {0., round(edge.length, 6)}
        for cell in cells:
            for point in cell.exterior.coords:
                node = Point(point)
                if edge.distance(node) < .001:
                    distances.add(round(edge.project(node), 6))
        spans = []
        cuts = sorted(distances)
        for a,b in zip(cuts, cuts[1:]):
            if b-a < .002:
                continue
            midpoint = edge.interpolate((a+b)/2)
            plane = height_at(midpoint.x, midpoint.y)
            spans.append((a,b,height(plane,*edge.interpolate(a).coords[0]),
                          height(plane,*edge.interpolate(b).coords[0])))
        z = min(min(a,b) for _,_,a,b in spans)
        lower = min(z, 2.85)
        on_yard = p[0]>12.4 and q[0]>12.4

        def draw(f, size):
            openings = []
            if on_yard and size > 8:
                for c,w in ((size*.38,3.25),(size*.74,2.9)):
                    openings.append(W(c,w,.02,2.71,frame=TRIM,glass='#57534d',
                                      depth=.20,bars=(0,0),head=None,sill=False))
                openings.append(W(size*.10,.96,.04,2.14,door=True,frame=TRIM,
                                  glass='#575c60',depth=.18,bars=(0,0)))
            elif size > 7 and lower > 2.1:
                openings.append(W(size*.4,1.22,1.25,2.15,frame=TRIM,
                                  glass='#454e50',bars=(1,0),depth=.13))
            wall(f,size,-.39,.00,'#8c867c',slot='concrete')
            wall(f,size,.00,lower,WALL,openings,lod,slot='metal_panel')
            for a,b,za,zb in spans:
                crown = [(x,0,h) for x,h in ((b,zb),(a,za)) if h-lower>.002]
                if crown:
                    f.poly([(a,0,lower),(b,0,lower),*crown],'metal_panel',WALL)
                f.poly([(a,-.01,za-.13),(b,-.01,zb-.13),(b,-.01,zb),(a,-.01,za)],
                       'metal',TRIM)
            if not lod and on_yard and size > 8:
                for c,w in ((size*.38,3.25),(size*.74,2.9)):
                    for j in range(6):
                        bottom = .055+j*.435
                        bx(f,c-w/2+.075,c+w/2-.075,-.188,-.160,
                           bottom,bottom+.419,'#746f68','metal_panel')
                lamp(f,size*.19,2.56)
                for c in (size*.28,size*.49,size*.64,size*.83):
                    bx(f,c-.04,c+.04,.14,.24,0,.83,'#8d784c','metal')

        face(m,p,q,draw)


def build(record, lod, mesh, pieces):
    m = Mesh()
    site = Polygon([(C*x+S*y,-S*x+C*y) for x,y in record['ring']])
    main = site.intersection(box(-40,-7.64,40,40))
    connector = site.intersection(box(-40,-13.0,40,-7.64))
    wing = site.intersection(box(-40,-40,40,-13.0))
    main_cells = partition(main)
    groups = {}
    for cell in main_cells:
        p = cell.representative_point()
        groups.setdefault(main_plane(p.x,p.y), []).append(cell)
    for plane, cells in groups.items():
        merged = unary_union(cells)
        for region in merged.geoms if merged.geom_type == 'MultiPolygon' else (merged,):
            draw_roof(m,region,plane,MAIN_ROOF)
    draw_roof(m,connector,CONNECTOR,'#74746e')
    draw_roof(m,wing,EAST_WING,WING_ROOF)

    def choose(u,v):
        if v >= -7.64:
            return main_plane(u,v)
        return CONNECTOR if v >= -13.0 else EAST_WING

    exterior(m,site,[*main_cells,connector,wing],choose,lod)
    for boundary, high, low in ((-7.64,main_plane,lambda u,v: CONNECTOR),
                                (-13.0,lambda u,v: CONNECTOR,lambda u,v: EAST_WING)):
        cut = site.intersection(LineString([(-40,boundary),(40,boundary)]))
        for segment in cut.geoms if cut.geom_type == 'MultiLineString' else (cut,):
            if segment.length < .01:
                continue
            a,b = sorted((segment.coords[0][0],segment.coords[-1][0]))
            # The main eave above the east wing faces into the farm yard.
            lo1,lo2 = (height(low(x,boundary),x,boundary) for x in (a,b))
            hi1,hi2 = (height(high(x,boundary),x,boundary) for x in (a,b))
            m.poly([(a,boundary,lo1),(b,boundary,lo2),(b,boundary,hi2),(a,boundary,hi1)],
                   'metal_panel',WALL)

    h = height(main_plane(-1.8,3.91),-1.8,3.91)
    m.box(-2.02,-1.58,3.73,4.09,h-.28,h+.38,'metal','#888985')
    mesh.add(m,yaw=ANGLE)
