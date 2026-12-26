"""Long two-family exterior with four gabled blocks, Amherst.

MEASURED: Distinct east-west ridge profiles in the scan. MassGIS imagery
shows dark gray shingles, two solar arrays and a rust red entrance canopy
facing the south drive.
INFERRED: Exact wall finishes, doors and window openings.
"""
import os
import sys

from shapely import LineString, Polygon, box, constrained_delaunay_triangles, orient_polygons

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, lamp, wall

NAME = 'cloud_survey_08_toa_15948'
IDS = ['toa-15948']
CUTS = (-17.0,-9.75,-2.48,5.35,16.0)
RIDGES = (
    (4.822,1.022,.409,.407),
    (3.861,1.026,.316,.371),
    (5.630,.408,.407,.519),
    (5.953,-2.447,.462,.498),
)
ROOF = ('#575b59','#64655e','#565c59','#555952')
WALL = ('#b7b8ab','#b5b3a3','#b5b7a8','#abafa2')
TRIM = '#d4d4c7'
BASE = '#979488'


def elevation(i, y):
    z, ridge, south, north = RIDGES[i]
    return z-(ridge-y)*south if y < ridge else z-(y-ridge)*north


def polygons(geom):
    if geom.geom_type == 'Polygon':
        return [geom] if not geom.is_empty else []
    return [part for part in geom.geoms if part.geom_type == 'Polygon']


def build(b, lod, m, pieces):
    ring = b['ring']
    footprint = Polygon(ring)
    for i in range(4):
        ridge = RIDGES[i][1]
        for lo, hi in ((-8,ridge),(ridge,7)):
            area = footprint.intersection(box(CUTS[i],lo,CUTS[i+1],hi))
            for poly in polygons(area):
                for tri in constrained_delaunay_triangles(poly).geoms:
                    coords = orient_polygons(tri).exterior.coords[:-1]
                    m.poly([(x,y,elevation(i,y)) for x,y in coords],'roof_asphalt',ROOF[i])

    for i,x in enumerate(CUTS[1:-1]):
        cross = footprint.intersection(LineString(((x,-8),(x,7))))
        segments = [cross] if cross.geom_type == 'LineString' else list(cross.geoms)
        for segment in segments:
            if segment.geom_type != 'LineString':
                continue
            lo,hi = segment.bounds[1::2]
            points = sorted({lo,hi,*[p[1] for p in RIDGES[i:i+2] if lo < p[1] < hi]})
            for a,c in zip(points,points[1:]):
                a0,c0 = elevation(i,a), elevation(i,c)
                a1,c1 = elevation(i+1,a), elevation(i+1,c)
                if (a0-a1)*(c0-c1) < 0:
                    t = (a0-a1)/(a0-a1-c0+c1)
                    mid = a+(c-a)*t
                    z = elevation(i,mid)
                    triangles = [[(x,a,a0),(x,mid,z),(x,a,a1)],
                                 [(x,mid,z),(x,c,c0),(x,c,c1)]]
                    for tri in triangles:
                        m.poly(tri[::-1],'clapboard',WALL[i])
                elif max(abs(a0-a1),abs(c0-c1))>.001:
                    p = [(x,a,a0),(x,c,c0),(x,c,c1),(x,a,a1)]
                    m.poly(p[::-1],'clapboard',WALL[i])

    for k,(a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        dx,dy = c[0]-a[0],c[1]-a[1]
        cuts = {0.,1.}
        if abs(dx)>.01:
            cuts.update(t for x in CUTS[1:-1] if .003<(t:=(x-a[0])/dx)<.997)
        if abs(dy)>.01:
            cuts.update(t for _,y,_,_ in RIDGES if .003<(t:=(y-a[1])/dy)<.997)
        for t0,t1 in zip(sorted(cuts),sorted(cuts)[1:]):
            p = (a[0]+dx*t0,a[1]+dy*t0)
            q = (a[0]+dx*t1,a[1]+dy*t1)
            x = (p[0]+q[0])/2
            i = next(j for j in range(4) if CUTS[j]<=x<=CUTS[j+1])
            za,zb = elevation(i,p[1]), elevation(i,q[1])
            top = min(za,zb)

            def exterior(f, length):
                if length < .02:
                    return
                ops = []
                is_door = k==0 and length>4 or k==5 and i==3 and length>6
                if is_door:
                    center = length*.34
                    ops.append(W(center,1.06,.06,2.16,door=True,depth=.15,
                                 frame=TRIM,leaf='#646d63',head=None))
                    if not lod:
                        bx(f,center-.65,center+.65,0,.4,-.26,.06,BASE,'concrete','b')
                        lamp(f,center+.75,2.15)
                if length>2.5 and top>2.50:
                    xs = [length*.73] if is_door else ([length*.29,length*.70] if length>6 else [length/2])
                    for pos in xs:
                        ops.append(W(pos,min(1.44,length*.39),.93,2.10,depth=.13,
                                     head=None,frame=TRIM,glass='#4d5550',bars=(1,0)))
                wall(f,length,.02,top,WALL[i],ops,lod,'clapboard')
                f.poly([(0,0,-.40),(length,0,-.40),(length,0,.02),(0,0,.02)],
                       'concrete',BASE)
                if za>top+.002:
                    f.poly([(0,0,top),(length,0,top),(0,0,za)],'clapboard',WALL[i])
                if zb>top+.002:
                    f.poly([(0,0,top),(length,0,top),(length,0,zb)],'clapboard',WALL[i])

            face(m,p,q,exterior)

    # Lower metal canopy seen over the south approach to the center connector.
    m.poly([(-9.55,-5.95,2.45),(-2.55,-5.95,2.45),(-2.55,-2.47,2.78),
            (-9.55,-2.47,2.78)],'roof_seam','#ae6555')
    m.poly([(-9.55,-2.47,2.76),(-2.55,-2.47,2.76),(-2.55,-5.95,2.43),
            (-9.55,-5.95,2.43)],'wood',TRIM)
    for x in (-9.35,-6.05,-2.75):
        m.box(x-.055,x+.055,-5.79,-5.68,-.21,2.46,'wood',TRIM,'d')

    for i,x0,x1,y0,y1,nx,ny in (
        (0,-16.48,-10.26,-3.52,-.23,6,4),
        (2,-2.09,4.94,-5.84,-1.27,7,5),
    ):
        for k in range(nx):
            a = x0+(x1-x0)*k/nx
            c = x0+(x1-x0)*(k+1)/nx-.038
            for j in range(ny):
                d = y0+(y1-y0)*j/ny
                e = y0+(y1-y0)*(j+1)/ny-.046
                m.poly([(x,y,elevation(i,y)+.068) for x,y in ((a,d),(c,d),(c,e),(a,e))],
                       'metal_panel','#343f42')
