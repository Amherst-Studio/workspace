"""Standing large residence, LOOKS UNPROVEN at ground level.

MEASURED: Survey plan and laser roof planes. FOUND: MassGIS 2025 shows
charcoal roofs, west circular approach and a large east terrace.
INFERRED: West entrance; asphalt shingle and wood siding below the eaves.
MADE UP: Window layout, door hardware and porch posts.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, wall

NAME = "cloud_survey_04_toa_4553"
IDS = ["toa-4553"]
ANGLE = math.atan(.079)
C, S = math.cos(ANGLE), math.sin(ANGLE)
SIDING, TRIM, ROOF = "#969e92", "#dad6c9", "#474947"
FOUNDATION = "#8b867d"
CUT_NORTH, CUT_SIDE = 4.775, 4.11


def uv(x, y):
    return C*x-S*y, S*x+C*y


def xy(u, v):
    return C*u+S*v, -S*u+C*v


def z(p, uv_point):
    u,v = uv_point
    return p[0]*u+p[1]*v+p[2]


def parts(geom, kind):
    if geom.geom_type == kind and not geom.is_empty:
        yield geom
    for part in getattr(geom, "geoms", ()):
        yield from parts(part,kind)


def positive(shape, plane):
    """Clip to the side where the affine height difference is nonnegative."""
    a,b,c = plane
    norm = math.hypot(a,b)
    if norm < 1e-9:
        return shape if c >= 0 else Polygon()
    nu,nv = a/norm,b/norm
    u,v = -c*nu/norm,-c*nv/norm
    return shape.intersection(Polygon([
        (u+100*nv,v-100*nu),(u-100*nv,v+100*nu),
        (u-100*nv+200*nu,v+100*nu+200*nv),
        (u+100*nv+200*nu,v-100*nu+200*nv),
    ]))


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b))


def envelope(shape, planes, low=True):
    patches = []
    for p in planes:
        cell = shape
        for q in planes:
            if q != p:
                cell = positive(cell,minus(q,p) if low else minus(p,q))
        for poly in parts(cell.simplify(.002, preserve_topology=False),"Polygon"):
            if poly.area > .0005:
                patches.append((orient(poly),p))
    return patches


def union_of_roofs(components):
    """Take the higher plane where two gables or hips intersect."""
    patches = []
    for poly,p in components[0]:
        for other,q in components[1]:
            cell = poly.intersection(other)
            patches.extend(envelope(cell,[p,q],low=False))
    return patches


def roof_patches(shape):
    north = shape.intersection(box(-60,CUT_NORTH,60,60))
    rest = shape.difference(north)
    hip = rest.intersection(box(-60,-18.73,CUT_SIDE,60))
    porch = rest.difference(hip)
    # A north-south gable intersects the lower east gable.
    cross_north = envelope(north,[(.57,0,8.53),(-.55,0,6.06)])
    east = envelope(north,[(0,.61,1.35),(0,-.57,12.26),(0,0,6.99),(-.39,0,10.10)])
    # The long main roof is hip-ended, with unequal eave grades.
    main = envelope(hip,[(.578,0,13.43),(-.471,0,9.43),(0,-.268,9.0),(0,.572,17.93)])
    side_gable = envelope(porch,[(0,.97,18.37),(0,-1.293,-1.62),(-.35,0,10.5)])
    flat_shed = envelope(porch,[(-.035,0,4.345)])
    return union_of_roofs((cross_north,east)) + main + union_of_roofs((side_gable,flat_shed))


def wall_section(mesh, a, b, za, zb, lod, entry, terrace):
    top = min(za,zb)
    length = math.dist(a,b)
    if top < .45 or length < .015:
        return

    def draw(f, span):
        ops = []
        x = span*.47
        if entry or terrace:
            ops.append(W(x,1.10 if entry else 1.46,.26,2.36,door=True,
                         depth=.20,leaf="#534941",frame=TRIM))
        if span > 2.9:
            for t in (.22,.76) if span > 5 else (.53,):
                for sill in (1.03,3.49,5.76):
                    wx = span*t
                    if sill+1.35 < top-.10 and not (
                            (entry or terrace) and sill < 2 and abs(x-wx)<1.36):
                        ops.append(W(wx,.96,sill,sill+1.35,bars=(0,1),
                                     head=None,frame=TRIM,depth=.16))
        wall(f,span,-.76,top,SIDING,ops,lod,"clapboard")
        if abs(za-zb) > .002:
            corners = [(0,0,top),(span,0,top)]
            if zb>top:
                corners.append((span,0,zb))
            if za>top:
                corners.append((0,0,za))
            f.poly(corners,"clapboard",SIDING)
        if entry:
            bx(f,x-.89,x+.89,.00,.69,.08,.25,FOUNDATION,"concrete")
            bx(f,x-.89,x+.89,.46,.88,-.08,.08,FOUNDATION,"concrete")
            bx(f,x-.92,x+.92,.04,.86,2.53,2.69,TRIM,"wood")
            if not lod:
                for post in (x-.78,x+.68):
                    bx(f,post,post+.10,.71,.81,.24,2.55,TRIM,"wood")
        if terrace:
            bx(f,x-.88,x+.88,0,.59,.04,.25,FOUNDATION,"concrete")

    face(mesh,a,b,draw)


def wall_joins(mesh, patches, footprint):
    """Close the level changes at the three boundaries between roof masses."""
    for axis,cut in ((1,CUT_NORTH),(0,CUT_SIDE),(1,-18.73)):
        def point(t, delta=0):
            return (cut+delta,t) if axis==0 else (t,cut+delta)

        line = LineString([point(-60),point(60)])
        for segment in parts(footprint.intersection(line),"LineString"):
            lo,hi = sorted((segment.coords[0][1-axis],segment.coords[-1][1-axis]))
            breaks = {lo,hi}
            for poly,_ in patches:
                for coord in poly.exterior.coords:
                    if abs(coord[axis]-cut)<.0002 and lo<coord[1-axis]<hi:
                        breaks.add(coord[1-axis])
            breaks = sorted(breaks)
            for a,b in zip(breaks,breaks[1:]):
                if b-a<.003:
                    continue
                midpoint = (a+b)/2
                left,right = (Point(point(midpoint,d)) for d in (-.001,.001))
                if not footprint.covers(left) or not footprint.covers(right):
                    continue
                low,high = [min(patches,key=lambda patch:patch[0].distance(q))[1]
                            for q in (left,right)]
                da = z(high,point(a))-z(low,point(a))
                db = z(high,point(b))-z(low,point(b))
                limits = [a,b]
                if da*db < -1e-10:
                    limits.insert(1,a+(b-a)*da/(da-db))
                for first,last in zip(limits,limits[1:]):
                    middle = point((first+last)/2)
                    diff = z(high,middle)-z(low,middle)
                    if abs(diff)<.005:
                        continue
                    if (diff>0) == (axis==0):
                        first,last = last,first
                    p,q = point(first),point(last)
                    bottom,top = sorted((low,high),key=lambda k:z(k,middle))
                    vertices = [(*xy(*p),z(bottom,p)+.09),(*xy(*q),z(bottom,q)+.09)]
                    for end in (q,p):
                        if z(top,end)>z(bottom,end)+.0001:
                            vertices.append((*xy(*end),z(top,end)+.09))
                    if len(vertices) >= 3:
                        mesh.poly(vertices,"clapboard",SIDING)



def ring_vertices(poly):
    points = list(poly.exterior.coords[:-1])
    clean = []
    for i, b in enumerate(points):
        a, c = points[i-1], points[(i+1)%len(points)]
        cross = (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
        if abs(cross) > .000015:
            clean.append(b)
    return clean


def perimeter(shape, patches):
    """Partition each real wall edge once, ignoring zero-width clipping spurs."""
    ring = list(orient(shape).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        du,dv = b[0]-a[0],b[1]-a[1]
        length = math.hypot(du,dv)
        if length < .002:
            continue
        cuts = [0.,1.]
        for poly,_ in patches:
            for u,v in poly.exterior.coords:
                dx,dy = u-a[0],v-a[1]
                t = (dx*du+dy*dv)/length**2
                if .00003<t<.99997 and abs(dx*dv-dy*du)/length < .0003:
                    cuts.append(t)
        breaks = sorted({round(t,5) for t in cuts})
        for lo,hi in zip(breaks,breaks[1:]):
            if (hi-lo)*length < .005:
                continue
            mid = (lo+hi)/2
            probe = Point(a[0]+mid*du-.001*dv/length, a[1]+mid*dv+.001*du/length)
            p = min(patches,key=lambda patch:patch[0].distance(probe))[1]
            yield (a[0]+lo*du,a[1]+lo*dv),(a[0]+hi*du,a[1]+hi*dv),p


def build(record, lod, mesh, pieces):
    original = orient(Polygon([uv(*p) for p in record["ring"]]))
    exterior = original.buffer(.36,join_style=2,mitre_limit=2)
    wall_patches = roof_patches(original)
    roof = roof_patches(exterior)
    for patch,p in roof:
        coords = ring_vertices(patch)
        if len(coords)>=3:
            mesh.poly([(*xy(*e),z(p,e)+.09) for e in coords],"roof_asphalt",ROOF)
        for soffit in parts(patch.difference(original).simplify(.002, preserve_topology=False),"Polygon"):
            if not soffit.interiors and soffit.area>.001:
                coords = ring_vertices(orient(soffit))
                if len(coords)>=3:
                    mesh.poly([(*xy(*e),z(p,e)-.05) for e in coords[::-1]],"wood",TRIM)
    for a,b,p in perimeter(exterior,roof):
        mesh.poly([(*xy(*a),z(p,a)-.05),(*xy(*b),z(p,b)-.05),
                   (*xy(*b),z(p,b)+.09),(*xy(*a),z(p,a)+.09)],"wood",TRIM)

    for a,b,p in perimeter(original,wall_patches):
        mid = tuple((x+y)/2 for x,y in zip(a,b))
        span = math.dist(a,b)
        entry = mid[0]<-9.5 and -17<mid[1]<-7 and b[1]<a[1] and span>3.5
        terrace = mid[0]>5.8 and -13<mid[1]<1 and b[1]>a[1] and span>3.0
        wall_section(mesh,xy(*a),xy(*b),z(p,a)+.04,z(p,b)+.04,lod,entry,terrace)
    wall_joins(mesh,roof,exterior)
