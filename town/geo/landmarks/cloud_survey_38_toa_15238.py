"""Long ranch, survey 38. Exterior evidence in out/research/toa-15238.md.

MEASURED: footprint and the stepped roof heights from the laser survey.
FOUND: the 2025 MassGIS aerial shows the north loop drive, dark solar bank
    at the west end, a lighter central rear roof and a patio on the south.
INFERRED: north is the driveway elevation; the tall east tip in the
    scan is largely canopy rather than an added floor.
MADE UP: solid wall finish, exact entrances and openings, service details.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_38_toa_15238'
IDS = ['toa-15238']
ANGLE = -24.25
TRIM, BODY, BASE = '#d6d1c1', '#ada997', '#918a7c'
ASH, WEST, PATIO, SOLAR = '#68685d', '#616155', '#847b6a', '#2f3634'
# West end, stepped middle, narrow link and east cross-gable.
BANDS = [(-25, -10.96, -.60, 5.49, .55, .57),
         (-10.96, -.86, -.45, 5.95, .57, .57),
         (-.86, 4.49, -.54, 5.55, .53, .55),
         (4.49, 13.5, .24, 4.44, .42, .35),
         (13.5, 25, 0, 4.69, .49, .49)]


def band_at(x):
    return next(b for b in BANDS if b[0] <= x < b[1])


def height(band, x, y):
    left, _, ridge, rise, south, north = band
    if left == 13.5:
        return rise - .51 * abs(x - 18.87) + .018*y
    if left == -10.96 and -6.61 < x < -.48 and y < -5.51:
        return max(2.47, 4.70 - .48*abs(x+3.86) + .018*y)
    return rise - (south*(ridge-y) if y < ridge else north*(y-ridge))


def covers(m, ring, lod):
    plan = Polygon(ring).buffer(.19, join_style='mitre')
    for band in BANDS:
        left, right, ridge, _, _, _ = band
        xs = [left, right]
        ys = [-20, ridge, 20]
        if left == -10.96:
            xs = [left, -6.61, -3.86, -.86]
            ys = [-20, -5.51, ridge, 20]
        elif left == -.86:
            xs = [left, -.48, right]
            ys = [-20, -5.51, ridge, 20]
        elif left == 13.5:
            xs = [left, 18.87, right]
            ys = [-20, 20]
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                region = plan.intersection(box(x0, y0, x1, y1))
                children = [region] if region.geom_type == 'Polygon' else region.geoms
                for piece in children:
                    if piece.geom_type != 'Polygon' or piece.area < .0001:
                        continue
                    xy = list(orient(piece.simplify(.0001)).exterior.coords)[:-1]
                    rear = -6.62 <= x0 < -.48 and y1 <= -5.51

                    def surface(x, y):
                        if rear:
                            return 4.70 - .48*abs(x+3.86) + .018*y
                        if left == -10.96:
                            return band[3] - (.57*abs(y-ridge))
                        return height(band, x, y)

                    top = [(x, y, surface(x, y)) for x, y in xy]
                    m.poly(top, 'roof_asphalt', PATIO if rear else WEST if left < -20 else ASH)
                    m.poly([(x, y, z-.12) for x, y, z in reversed(top)], 'paint', TRIM)
                    for a, b in zip(top, top[1:]+top[:1]):
                        middle = Point((a[0]+b[0])*.5,(a[1]+b[1])*.5)
                        if plan.boundary.distance(middle) < .002:
                            m.poly([(a[0],a[1],a[2]-.12),(b[0],b[1],b[2]-.12),b,a], 'paint', TRIM)
    # Visible vertical junctions between the stepped roof sections.
    for first, second in zip(BANDS, BANDS[1:]):
        x = second[0]
        lo = -4.90 if x < -9 else -5.29 if x < 0 else -1.54
        hi = 3.86 if x < -9 else 4.06
        knots = sorted({lo, hi, *(v for v in (first[2], second[2]) if lo < v < hi)})
        for ya, yb in zip(knots, knots[1:]):
            za, zb = height(first, x, ya), height(first, x, yb)
            qa, qb = height(second, x, ya), height(second, x, yb)
            gap0, gap1 = za-qa, zb-qb
            if gap0*gap1 < 0:
                t = gap0/(gap0-gap1)
                y = ya+t*(yb-ya)
                h = za+t*(zb-za)
                spans = [(ya, y, za, h, qa, h), (y, yb, h, zb, h, qb)]
            else:
                spans = [(ya, yb, za, zb, qa, qb)]
            for a, b, p, q, r, s in spans:
                poly = [(x,a,r-.12),(x,b,s-.12),(x,b,q-.12),(x,a,p-.12)]
                if (p+q) < (r+s):
                    poly = [(x,a,p-.12),(x,b,q-.12),(x,b,s-.12),(x,a,r-.12)][::-1]
                if abs(p-r)<1e-7:
                    poly.pop()
                elif abs(q-s)<1e-7:
                    poly.pop(2)
                m.poly(poly, 'clapboard', BODY)
    west = BANDS[0]
    for x0, x1, ya, yb in [(-19.2,-15.4,-2.4,-.83),(-14.98,-11.43,-2.43,-.82),
                            (-19.17,-11.43,-4.05,-2.45)]:
        n = max(1, math.ceil((x1-x0)/1.2)) if not lod else 1
        for i in range(n):
            a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n-.03
            m.poly([(x, y, height(west,x,y)+.06)
                    for x,y in [(a,ya),(b,ya),(b,yb),(a,yb)]], 'paint', SOLAR)
    z = height(BANDS[1], -7.42, -2.05)
    m.box(-7.78,-7.08,-2.39,-1.71,z-.27,z+.67,'brick','#766d62','d')


def draw(m, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    covers(m, ring, lod)

    def window(x, w, sill=1.15):
        return W(x,w,sill,sill+1.21,bars=(int(w>1.6),1),head=None,depth=.13,frame=TRIM)

    for i, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        def fac(f, length):
            def top(t):
                x,y = (a[k]+(b[k]-a[k])*t for k in (0,1))
                if i in (9, 10, 11):
                    return 4.70-.48*abs(x+3.86)+.018*y-.115
                inside_x = x - (b[1]-a[1])*.025/length
                return height(band_at(inside_x),x,y)-.115

            count = max(1, math.ceil(length/(.95 if lod else .45)))
            levels = [(j/count, top(j/count)) for j in range(count+1)]
            cap = min(z for _, z in levels)-.009
            foot = -1.2 if i in (16,17,18) else -.57
            openings = {
                0: [window(2.9,1.27,.96),W(6.2,1.09,.10,2.20,door=True,depth=.16,frame=TRIM),
                    window(8.5,2.45,.94),window(12.16,1.19)],
                2: [window(2.1,1.8),window(5.3,1.28),window(8.2,1.18)],
                4: [window(2.2,1.34),window(5.8,1.23)],
                5: [window(4.1,1.18)],
                6: [window(2.5,1.83),window(6.75,1.6)],
                8: [window(2.2,1.45)],
                10: [window(1.1,.96,.85),W(3.84,1.79,.09,2.19,door=True,frame=TRIM,depth=.15)],
                12: [window(2.25,1.56), window(4.1,.85)],
                13: [window(1.85,1.12,.81)],
                15: [window(3.0,1.62,.81), window(7.9,1.30,.82)],
                16: [window(4.24,1.85,.63)],
                14: [window(2.6,1.63,.90),window(6.8,1.22,.86)],
                17: [window(4.1,.86,.18)],
                18: [window(2.85,1.9,.35),window(6.2,.93,.55)],
            }.get(i, [])
            openings = [o for o in openings if o['z1'] < cap]
            wall(f,length,foot,cap,BODY,openings,lod,'clapboard')
            for (s0,h0),(s1,h1) in zip(levels,levels[1:]):
                f.poly([(s0*length,0,cap),(s1*length,0,cap),
                        (s1*length,0,h1),(s0*length,0,h0)],'clapboard',BODY)
            bx(f,0,length,0,.019,foot,min(-.04,cap),BASE,'concrete','bd')
            if i in (0,10):
                x = 6.2 if i == 0 else 3.84
                bx(f,x-1.05,x+1.05,0,.78,foot,.08,BASE,'concrete','bd')
                if not lod:
                    bx(f,x+.66,x+.85,0,.19,1.82,2.07,'#55544c','metal_panel')
            if not lod and i in (0,2,6,10,14,18):
                x = length-.21
                bx(f,x-.04,x+.04,0,.08,-.15,top(x/length)-.12,TRIM,'paint')
        face(m,a,b,fac)


draw.angle = ANGLE
build = turned(draw)
