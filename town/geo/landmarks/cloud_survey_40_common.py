"""Scan-measured roof and exterior parts for the four Olympia Oaks blocks."""
import math

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import polygonize, unary_union

from mesh import Mesh
from old_campus_common import W, bx, face, lamp, steps, uv, wall

SIDING = '#e1e1de'
TRIM = '#eeeee8'
ROOF = '#565b59'
GLASS = '#424b4d'
BASE = '#9a9992'
SHED = '#50565a'


def roof(mesh, eaves, ridge, color, lod):
    """Two asphalt planes, with fascia and an underside at the rake."""
    a, b, c, d = eaves
    e, f = ridge
    for outline in ((a, b, f, e), (f, c, d, e)):
        mesh.poly(outline, 'roof_asphalt', color)
        if not lod:
            mesh.poly([(x, y, z-.16) for x, y, z in reversed(outline)], 'wood', TRIM)
    if not lod:
        for a, b in ((a, b), (b, f), (f, c), (c, d), (d, e), (e, a)):
            mesh.poly([(a[0], a[1], a[2]-.16), (b[0], b[1], b[2]-.16), b, a],
                      'wood', TRIM)


def window(x, z, width=1.2, height=1.23):
    return W(x, width, z, z+height, depth=.15, frame=TRIM, glass=GLASS,
             bars=(int(width > 1.2), 1), head=None, sill=False)


def door(x, threshold):
    return W(x, .96, threshold, threshold+2.1, door=True, depth=.19,
             frame=TRIM, leaf='#575c5b', glass=GLASS)


def portal(f, length, center, floor, lod):
    left, right = center-.82, center+.82
    bx(f, left, right, 0, 1.14, floor-.18, floor, BASE, 'concrete')
    if not lod:
        steps(f, left+.018, right-.018, floor, 1.16, .29)
    bx(f, left-.18, right+.18, 0, 1.26, floor+2.39, floor+2.51, TRIM, 'wood')
    f.poly([(left-.18, -1.26, floor+2.51), (right+.18, -1.26, floor+2.51),
            (right+.18, 0, floor+2.75), (left-.18, 0, floor+2.75)], 'roof_asphalt', ROOF)
    if not lod:
        for x in (left, right):
            bx(f, x-.045, x+.045, 1.03, 1.12, floor, floor+2.43, TRIM, 'wood')
        if center+.8 < length:
            lamp(f, center+.7, floor+1.92)


def siding_face(mesh, a, b, edge, layout, lod):
    def draw(f, length):
        openings = []
        for fraction, kind in layout:
            x = fraction*length
            if kind == 'entry':
                openings.append(door(x, .37))
                portal(f, length, x, .37, lod)
            elif kind == 'pair':
                openings.append(window(x, 3.72, 1.48))
                openings.append(window(x, 1.12, 1.48))
            elif kind == 'small':
                openings.append(window(x, 3.95, .61, .65))
            elif kind == 'low':
                openings.append(window(x, 1.1, 1.18))
        bx(f, 0, length, -.02, .014, -.72, .34, BASE, 'concrete', 'b')
        wall(f, length, .34, edge, SIDING, openings, lod, 'clapboard')
    face(mesh, a, b, draw)


def cross_planes(half, station, skew, peak):
    span = (peak-5.52)/.99
    for sign in (-1, 1):
        y0, y1 = sorted((0, sign*span))
        ring = [(-half,station-skew*half+y0), (half,station+skew*half+y0),
                (half,station+skew*half+y1), (-half,station-skew*half+y1)]
        yield Polygon(ring), (sign*.99*skew, -sign*.99, peak+sign*.99*station)


def long_planes(half, start, end, peak, ridge):
    for sign in (-1, 1):
        left, right = sorted((ridge,sign*half))
        yield box(left,start,right,end), (-sign*.417,0,peak+sign*.417*ridge)


def height(plane, x, y):
    a,b,c = plane
    return a*x+b*y+c


def outer_shell(mesh, planes, street, lod):
    """Cut each roof at its valleys and emit each exterior wall only once."""
    lines = [shape.boundary for shape, _ in planes]
    for i, (shape, first) in enumerate(planes):
        for other, second in planes[i+1:]:
            overlap = shape.intersection(other)
            if overlap.area < .0001:
                continue
            a,b,c = (x-y for x,y in zip(first,second))
            if abs(a)+abs(b) < .00001:
                continue
            if abs(a) > abs(b):
                equal = LineString([(-(b*y+c)/a,y) for y in (-30,30)])
            else:
                equal = LineString([(x,-(a*x+c)/b) for x in (-30,30)])
            # Keep the full cut through both boundaries for stable line noding.
            lines.append(equal)
    network = unary_union(lines)
    patches = []
    for cell in polygonize(network):
        sample = cell.representative_point()
        options = [p for shape,p in planes if shape.covers(sample)]
        if not options or cell.area < .00001:
            continue
        top = max(options,key=lambda p:height(p,sample.x,sample.y))
        ring = list(orient(cell.simplify(.00004)).exterior.coords)[:-1]
        mesh.poly([(x,y,height(top,x,y)) for x,y in ring], 'roof_asphalt', ROOF)
        patches.append((cell,top))
    footprint = unary_union([s for s,_ in planes])
    for cell, top in patches:
        ring = list(orient(cell).exterior.coords)
        for (x0,y0),(x1,y1) in zip(ring,ring[1:]):
            length = math.hypot(x1-x0,y1-y0)
            if length < .002:
                continue
            midpoint = ((x0+x1)/2,(y0+y1)/2)
            outside = Point(midpoint[0]+(y1-y0)*.001/length,
                            midpoint[1]-(x1-x0)*.001/length)
            z0,z1 = height(top,x0,y0),height(top,x1,y1)
            if footprint.covers(outside):
                lower = next((p for s,p in patches if s.covers(outside)),None)
                if lower is None:
                    continue
                w0,w1 = height(lower,x0,y0),height(lower,x1,y1)
                if min(z0-w0,z1-w1) < -.005 or max(z0-w0,z1-w1) < .05:
                    continue
                pts = [(x0,y0,w0),(x1,y1,w1)]
                if abs(z1-w1)>.002:
                    pts.append((x1,y1,z1))
                if abs(z0-w0)>.002:
                    pts.append((x0,y0,z0))
                mesh.poly(pts,'clapboard',SIDING)
                continue
            edge = min(z0,z1)
            options = ()
            if length > 2.85:
                if edge > 5:
                    options = ((.5,'pair'),)
                elif abs(x1-x0)<.15 and (y1-y0)*street > 0:
                    options = ((.5,'entry'),)
                else:
                    options = ((.5,'low'),)
            if length > 5.6:
                options = ((.28,'low'),(.7,'entry' if abs(x1-x0)<.15 and (y1-y0)*street>0 else 'low'))
                if edge > 5:
                    options = ((.24,'pair'),(.52,'entry'),(.78,'pair')) if (y1-y0)*street>0 else ((.25,'pair'),(.74,'pair'))
            if abs(x1-x0) < .02 and abs(z1-z0) > length*.75:
                options = ()
            siding_face(mesh,(x0,y0),(x1,y1),edge,options,lod)
            if abs(z1-z0)>.01:
                pts = [(x0,y0,edge),(x1,y1,edge),(x1,y1,z1),(x0,y0,z0)]
                if z1 == edge:
                    pts.pop(2)
                else:
                    pts.pop()
                mesh.poly(pts,'clapboard',SIDING)


def gable_details(mesh, half, station, skew, peak, lod):
    """Sash pairs and light rake boards on the transverse gable ends."""
    for side in (-1, 1):
        xx = side*half
        yy = station+skew*xx
        lo = yy-(peak-5.52)/.99
        hi = yy+(peak-5.52)/.99
        a,b = ((xx,lo),(xx,hi)) if side>0 else ((xx,hi),(xx,lo))

        def detail(f, length):
            for center in (length*.33,length*.67):
                z = 3.84
                bx(f,center-.59,center+.59,.009,.095,z-.065,z+1.32,TRIM,'wood')
                bx(f,center-.51,center+.51,.095,.103,z+.015,z+1.25,GLASS,'glass')
                if not lod:
                    bx(f,center-.022,center+.022,.104,.13,z,z+1.28,TRIM,'wood')
                    bx(f,center-.51,center+.51,.104,.13,z+.52,z+.56,TRIM,'wood')
                    bx(f,center-.63,center+.63,.10,.154,z-.07,z+.005,TRIM,'wood')
            if lod:
                return
            for x0,z0,x1,z1 in ((0,5.52,length/2,peak),(length/2,peak,length,5.52)):
                f.poly([(x0,-.08,z0-.16),(x1,-.08,z1-.16),
                        (x1,-.08,z1),(x0,-.08,z0)],'wood',TRIM)
        face(mesh,a,b,detail)



def store(mesh, x, y, lod):
    """Small dark gabled stores on the parking side, visible in the leasing photo."""
    a, b, c, d = x-.69, x+.69, y-.8, y+.8
    mesh.box(a,b,c,d,-.24,2.06,'board_batten',SHED,'d')
    ridge = [(x,c-.11,2.6),(x,d+.11,2.6)]
    eaves = [(b+.1,c-.11,2.02),(b+.1,d+.11,2.02),(a-.1,d+.11,2.02),(a-.1,c-.11,2.02)]
    roof(mesh,eaves,ridge,ROOF,lod)
    for yy, reverse in ((c,False),(d,True)):
        pts=[(a,yy,2.06),(b,yy,2.06),(x,yy,2.6)]
        mesh.poly(pts[::-1] if reverse else pts,'board_batten',SHED)
    if not lod:
        for xx in (a+.045,b-.045,x):
            mesh.box(xx-.026,xx+.026,c-.03,c+.01,.02,2.05,'wood',TRIM,'b')


def measured_block(crosses, center_limit, low_end, street, stores, panel_roof=None, link_ridges=(-.18,-1.68)):
    def build(record, lod, mesh, pieces):
        a,b = record['ring'][:2]
        angle = math.atan2(b[1]-a[1], b[0]-a[0])
        ring = uv(record['ring'], math.degrees(angle))
        half = (max(x for x,_ in ring)-min(x for x,_ in ring))/2
        lo, hi = min(y for _,y in ring), max(y for _,y in ring)
        f = Mesh()
        planes = [plane for station,skew,peak in crosses
                  for plane in cross_planes(half,station,skew,peak)]
        interior = crosses[1 if low_end > 0 else 0][0]
        outer = crosses[0 if low_end > 0 else 1][0]
        planes.extend(long_planes(half,*sorted((center_limit,interior)),7.88,-.36))
        planes.extend(long_planes(half,*sorted((center_limit,outer)),5.24,link_ridges[0]))
        planes.extend(long_planes(half,*sorted((interior,hi if low_end>0 else lo)),5.28,link_ridges[1]))
        outer_shell(f,planes,street,lod)
        for station, skew, peak in crosses:
            gable_details(f,half,station,skew,peak,lod)
        for station in stores:
            store(f,street*(half+1.75),station,lod)
        if panel_roof is not None:
            station, skew, peak = crosses[panel_roof]
            for i in range(10):
                x = (i-4.5)*.89
                for j in range(2):
                    y = station+skew*x-1.01-j*.99
                    pts=[(xx,yy,peak-.99*abs(yy-station-skew*xx)+.084)
                         for xx,yy in ((x-.425,y-.46),(x+.425,y-.46),(x+.425,y+.46),(x-.425,y+.46))]
                    f.poly(pts,'metal_panel','#344359')
        mesh.add(f,yaw=angle)
    return build
