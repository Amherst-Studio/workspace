"""Porter-Phelps-Huntington Museum, Hadley.

MEASURED: Four roof sections, grade changes and the stepped footprint.
FOUND: MassGIS 2025 shows the pale main roof and dark, long rear ell.
The Wikimedia exterior shows white clapboards, many-light sash and a
brick chimney. The museum's architecture page corroborates the wings.
INFERRED: Exact bay spacing, unpictured siding and window positions.
MADE UP: Hardware and rear utility doors.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_10_ma_110495_902766'
IDS = ['ma-110495_902766']
CLAP = '#ece8df'
TRIM = '#eee6d4'
SHUTTER = '#655f53'
BASE = '#998b77'
DARK_ROOF = '#75665b'
PALE_ROOF = '#dfdcd1'


def uv(x, y):
    return x+.025*y, y-.025*x


def xy(u, v):
    return (u-.025*v)/1.000625, (v+.025*u)/1.000625


def section(u, v):
    if u > 6.58:
        return 'house'
    if v > 9.31:
        return 'cross'
    return 'south' if v < -23.55 else 'ell'


def roof(kind, u, v):
    if kind == 'house':
        d = u - 10.534
        return 10.498 - (.434 if d > 0 else .259)*abs(d)
    if kind == 'cross':
        d = v - 11.789
        return 6.38 - (.427 if d > 0 else .571)*abs(d)
    if kind == 'south':
        return 7.73 - .578*abs(u+4.53)
    return 6.365 - .6465*abs(u+3.16)


def patches(shape):
    lines = [LineString([xy(u, v) for v in (-50, 50)])
             for u in (-4.53, -3.16, 6.58, 10.534)]
    lines += [LineString([xy(u, v) for u in (-50, 50)])
              for v in (-23.55, 9.31, 11.789)]
    parts = [shape]
    for line in lines:
        parts = [s for part in parts for s in split(part, line).geoms]
    return parts


def facade(f, span, z0, z1, grade, kind, side, lod):
    top = min(z0,z1)
    footing = grade-.44
    q(f,0,span,footing,grade+.29,0,BASE,'stone')
    ops = []
    casing = []
    if kind == 'house':
        road = side == 'east'
        bays = ((.13, .31, .50, .69, .87) if road and span > 10
                else (.25, .73) if span > 3.4 else (.50,) if span > 1.65 and not road else ())
        doorway = road and span > 10
        for t in bays:
            if not (doorway and t == .50):
                ops.append(W(t*span,.95,grade+.96,grade+2.49,
                             bars=(2,2),depth=.18,frame=TRIM,head=None))
                casing.append((t*span, grade+.96, grade+2.49))
            if top > grade+5.31:
                ops.append(W(t*span,.95,grade+3.77,grade+5.20,
                             bars=(2,2),depth=.16,frame=TRIM,head=None))
                casing.append((t*span, grade+3.77, grade+5.20))
        if doorway:
            c = span/2
            ops.append(W(c,1.18,grade+.29,grade+2.39,door=True,
                         depth=.22,frame=TRIM,head=None))
            if not lod:
                bx(f,c-.82,c+.82,0,.47,grade-.12,grade+.15,BASE,'stone')
                bx(f,c-.73,c+.73,0,.29,grade+.15,grade+.29,BASE,'stone')
                bx(f,c-.76,c+.76,.03,.27,grade+2.46,grade+2.59,TRIM,'wood')
    elif span > 2.6:
        count = max(1,min(8,int(span/3.1)))
        for n in range(count):
            t = (n+.5)/count
            if n == 0 and side in ('east','south') and kind in ('ell','south'):
                ops.append(W(span*t,.87,grade+.29,grade+2.39,door=True,
                             depth=.17,frame=TRIM,head=None))
                if not lod:
                    bx(f,span*t-.55,span*t+.55,0,.28,grade+.05,grade+.29,BASE,'stone')
            elif top > grade+2.65:
                ops.append(W(span*t,.77,grade+1.04,grade+2.24,
                             bars=(1,2),depth=.12,frame=TRIM,head=None))
    wall(f,span,grade+.29,top,CLAP,ops,lod,slot='wood')
    if not lod:
        for centre, za, zb in casing:
            for d in (-.69,.50):
                bx(f,centre+d,centre+d+.19,.02,.065,za,zb,SHUTTER,'wood')
    cap = [(0,0,top),(span,0,top)]
    if z1 > top+.002:
        cap.append((span,0,z1))
    if z0 > top+.002:
        cap.append((0,0,z0))
    if len(cap)>2:
        f.poly(cap,'wood',CLAP)


def build(record, lod, mesh, pieces):
    shape = Polygon(record['ring'])
    for patch in patches(shape):
        mid = patch.representative_point()
        kind = section(*uv(mid.x,mid.y))
        points = list(orient(patch).exterior.coords[:-1])
        shade = PALE_ROOF if kind == 'house' else DARK_ROOF
        slot = 'roof_seam' if kind == 'house' else 'roof_asphalt'
        mesh.poly([(x,y,roof(kind,*uv(x,y))) for x,y in points],slot,shade)
        for a,b in zip(points,points[1:]+points[:1]):
            span = math.dist(a,b)
            if span < .014:
                continue
            dx,dy = (b[0]-a[0])/span, (b[1]-a[1])/span
            x,y = (a[0]+b[0])/2,(a[1]+b[1])/2
            za,zb = (roof(kind,*uv(*p)) for p in (a,b))
            if shape.boundary.distance(Point(x,y)) > .00001:
                other = section(*uv(x+dy*.015,y-dx*.015))
                if other != kind:
                    la,lb = (roof(other,*uv(*p)) for p in (a,b))
                    da, db = za-la, zb-lb
                    if max(da,db) <= .002:
                        continue
                    start, end = a, b
                    if da*db < 0:
                        t = da/(da-db)
                        cut = (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]))
                        zc = za+t*(zb-za)
                        if da < 0:
                            start, za, la = cut, zc, zc
                        else:
                            end, zb, lb = cut, zc, zc
                    mesh.poly([(*start,la-.024),(*end,lb-.024),
                               (*end,zb),(*start,za)],'wood',CLAP)
                continue
            side = ('east' if dy>0 else 'west') if abs(dy)>.7 else ('south' if dx>0 else 'north')
            grade = .05 if kind=='house' else -.65 if side=='west' and y<0 else -.21
            ox,oy = .35*dy,-.35*dx
            aa,bb = (a[0]+ox,a[1]+oy),(b[0]+ox,b[1]+oy)
            mesh.poly([(*a,za),(*aa,za),(*bb,zb),(*b,zb)],slot,shade)
            mesh.poly([(*a,za-.11),(*b,zb-.11),(*bb,zb-.11),(*aa,za-.11)],'wood',TRIM)
            mesh.poly([(*aa,za-.11),(*bb,zb-.11),(*bb,zb),(*aa,za)],'wood',TRIM)
            face(mesh,a,b,lambda f,L: facade(f,L,za,zb,grade,kind,side,lod))

    for kind, x,y,w,d,peak in [('house',10.2,11.4,.88,.8,11.54),
                               ('cross',-1.1,12.3,.73,.88,8.65),
                               ('ell',-3.75,-21.8,.61,.65,7.01)]:
        z = roof(kind,*uv(x,y))
        mesh.box(x-w/2,x+w/2,y-d/2,y+d/2,z-.51,peak,'brick','#8b5445')
        if not lod:
            mesh.box(x-w/2-.07,x+w/2+.07,y-d/2-.07,y+d/2+.07,
                     peak-.19,peak-.05,'brick','#744b3e','b')
