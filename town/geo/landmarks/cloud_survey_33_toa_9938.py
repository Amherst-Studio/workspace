"""1758 Georgian house in the East Village Historic District (toa-9938).

MEASURED: principal gable, rear roof sections, and both chimney locations
from the scan and MassGIS 2025 aerial.
FOUND: the National Register nomination, photo 2, shows five bays, 12-over-12
windows, shutters, white clapboards and a glazed pedimented entry porch.
INFERRED: current trim and shutter tones, and the unseen rear wing openings.
"""
from dataclasses import dataclass
from math import dist
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, wall

NAME = 'East Village Georgian house'
IDS = ['toa-9938']
ANGLE = -5.45
WHITE = '#e5e1d4'
SIDING = '#d5d2c7'
WING = '#bdb9a8'
SHUTTER = '#34423d'
SASH = '#e6e1d4'
GLASS = '#3e4a4e'
FASCIA = .18
OVERHANG = .36

# Survey footprint squared to the measured house axes. Parts meet inside
# this outline. The same .36 m overhang follows its exposed edges.
PLAN = Polygon([(-1.18,5.21),(-1.18,8.88),(-6.29,8.88),(-6.29,7.55),
                (-9.52,7.55),(-9.52,6.80),(-16.33,6.80),(-16.33,-.24),
                (-9.24,-.24),(-9.24,-3.40),(-5.84,-3.40),(-5.84,-5.89),
                (-2.64,-5.89),(-2.64,-8.49),(13.15,-8.49),(13.15,5.21)])


@dataclass(frozen=True)
class Roof:
    bounds: tuple
    axis: int
    crest: float
    height: float
    slopes: tuple
    slot: str
    color: str

    def z(self, p):
        d = p[self.axis] - self.crest
        return self.height - abs(d) * self.slopes[d >= 0]


ROOFS = (
    Roof((1.24,-25,25,25), 0, 7.55, 10.82, (.797,.796), 'roof_seam', '#596a72'),
    Roof((-25,-25,-13.72,25), 0, -13.72, 2.30, (.265,0), 'roof_asphalt', '#686b64'),
    Roof((-13.72,-.55,-9.24,25), 1, 3.33, 5.11, (.824,.923), 'roof_asphalt', '#757268'),
    Roof((-9.24,6.67,1.24,25), 1, 6.67, 4.08, (0,.323), 'roof_asphalt', '#77756b'),
    Roof((-25,-25,1.24,-3.43), 1, -3.43, 3.84, (.119,0), 'roof_asphalt', '#77766a'),
    Roof((-25,-25,25,25), 1, 2.10, 5.72, (.369,.398), 'roof_asphalt', '#7e7a70'),
)


def polys(geom):
    if geom.geom_type == 'Polygon' and geom.area > .00001:
        yield orient(geom, 1)
    elif hasattr(geom, 'geoms'):
        for part in geom.geoms:
            yield from polys(part)


def roof_faces(plan):
    remaining = plan
    for roof in ROOFS:
        region = remaining.intersection(box(*roof.bounds))
        remaining = remaining.difference(region)
        for side in (False, True):
            limits = [-30, -30, 30, 30]
            limits[roof.axis + (0 if side else 2)] = roof.crest
            for part in polys(region.intersection(box(*limits))):
                yield part, roof


def roof_cap(m, a, b, left, right):
    """Seal the exposed difference between two adjoining roof planes."""
    la, lb = left.z(a), left.z(b)
    ra, rb = right.z(a), right.z(b)
    d0, d1 = la-ra, lb-rb
    if d0*d1 < -1e-7:
        mid = tuple(v+(w-v)*d0/(d0-d1) for v,w in zip(a,b))
        roof_cap(m, a, mid, left, right)
        roof_cap(m, mid, b, left, right)
    elif abs(d0)+abs(d1) > .004:
        points = ([(*a,ra),(*b,rb),(*b,lb),(*a,la)] if d0+d1 > 0 else
                  [(*b,lb),(*a,la),(*a,ra),(*b,rb)])
        vertices = [p for p,v in zip(points,points[1:]+points[:1]) if dist(p,v) > .002]
        if len(vertices) >= 3:
            m.poly(vertices, 'clapboard', WING)


def boundaries(faces):
    edges = unary_union([poly.boundary for poly,_ in faces])
    for line in getattr(edges, 'geoms', (edges,)):
        points = list(line.coords)
        for a,b in zip(points,points[1:]):
            length = dist(a,b)
            if length < .005:
                continue
            u,v = ((a[0]+b[0])/2,(a[1]+b[1])/2)
            dx,dy = (b[0]-a[0])/length,(b[1]-a[1])/length
            probes = (Point(u-dy*.002,v+dx*.002),Point(u+dy*.002,v-dx*.002))
            left,right = (next((r for p,r in faces if p.covers(probe)),None)
                          for probe in probes)
            if not left:
                a,b,left,right = b,a,right,left
            if left:
                yield a,b,left,right


def roof_shell(m):
    faces = list(roof_faces(PLAN.buffer(OVERHANG, join_style='mitre')))
    for poly, roof in faces:
        for tri in constrained_delaunay_triangles(poly).geoms:
            pts = list(orient(tri,1).exterior.coords)[:3]
            m.poly([(*p,roof.z(p)) for p in pts],roof.slot,roof.color)
        for soffit in polys(poly.difference(PLAN)):
            for tri in constrained_delaunay_triangles(soffit).geoms:
                pts = list(orient(tri,-1).exterior.coords)[:3]
                m.poly([(*p,roof.z(p)-FASCIA) for p in pts], 'paint', WHITE)
    for a,b,left,right in boundaries(faces):
        if right:
            midpoint = Point((a[0]+b[0])/2,(a[1]+b[1])/2)
            if PLAN.boundary.distance(midpoint) > .001:
                roof_cap(m,a,b,left,right)
        else:
            za,zb = left.z(a),left.z(b)
            m.poly([(*a,za-FASCIA),(*b,zb-FASCIA),(*b,zb),(*a,za)],'paint',WHITE)


def sash(x, z, width=1.05, height=1.48):
    return W(x,width,z,z+height,head=None,sill=False,bars=(3,5),
             frame=SASH,glass=GLASS,depth=.14)


def shutters(f, win):
    a,b,z,h = (win[k] for k in ('x0','x1','z0','z1'))
    for x0,x1 in ((a-.40,a-.095),(b+.095,b+.40)):
        bx(f,x0,x1,.014,.047,z,h,SHUTTER,'wood')
        for k in range(1,5):
            y = z+(h-z)*k/5
            bx(f,x0+.018,x1-.018,.048,.054,y,y+.023,'#45534d','wood')
    bx(f,a-.085,b+.085,.014,.070,z-.044,z,SASH,'paint')
    bx(f,a-.085,b+.085,.014,.057,h,h+.072,SASH,'paint')


def porch(f, x, grade, lod):
    # The archival porch is a glazed rectangle under a small pediment.
    half, depth = 1.03, 1.17
    a,b = x-half,x+half
    floor,eave,ridge = grade+.23,grade+2.63,grade+3.08
    bx(f,a-.11,b+.11,0,depth+.17,grade-.10,floor,'#8b857c','stone')
    bx(f,a+.16,b-.16,depth+.17,depth+.47,grade-.13,grade+.06,'#959087','stone')
    for t in (a,b):
        bx(f,t-.055,t+.055,.015,depth-.09,floor,floor+.19,WHITE,'paint')
        bx(f,t-.055,t+.055,depth-.09,depth+.022,floor,eave-.15,WHITE,'paint','bu')
        bx(f,t-.075,t+.075,depth-.13,depth+.037,eave-.17,eave-.10,WHITE,'paint')
        side = t + (.027 if t==a else -.027)
        order = -1 if t==a else 1
        for low,high,material,color in ((floor,floor+.19,'paint',WHITE),
                                        (floor+.19,eave-.15,'glass',GLASS)):
            f.poly([(side,-depth,low),(side,0,low),
                    (side,0,high),(side,-depth,high)][::order],material,color)
        if not lod:
            for y in (.28,.55,.83):
                bx(f,t-.018,t+.018,y-.016,y+.016,floor+.16,eave-.13,WHITE,'paint')
    for l,r in ((a,x-.46),(x+.46,b)):
        q(f,l,r,floor,eave-.15,depth-.044,GLASS,'glass')
        q(f,l,r,floor,floor+.18,depth-.022,WHITE,'paint')
        if not lod:
            for y in (l+.12,r-.12):
                bx(f,y-.016,y+.016,depth-.045,depth+.01,floor+.16,eave-.12,WHITE,'paint')
    bx(f,x-.43,x+.43,depth-.10,depth-.042,floor,eave-.18,WHITE,'paint')
    q(f,x-.32,x+.32,floor+.66,eave-.32,depth-.031,GLASS,'glass')
    if not lod:
        bx(f,x+.29,x+.36,depth-.025,depth+.026,floor+.92,floor+1.05,SHUTTER,'metal')
        for z in (floor+.68, floor+1.29, floor+1.84):
            bx(f,a,b,depth-.037,depth+.016,z,z+.039,WHITE,'paint')
    bx(f,a-.08,b+.08,0,depth+.10,eave-.15,eave,WHITE,'paint')
    f.poly([(a-.12,-depth-.16,eave),(b+.12,-depth-.16,eave),
            (x,-depth-.16,ridge)],'paint',WHITE)
    for p0,p1 in (((a-.12,eave),(x,ridge)),((x,ridge),(b+.12,eave))):
        (u0,z0),(u1,z1)=p0,p1
        f.poly([(u0,-depth-.16,z0),(u1,-depth-.16,z1),
                (u1,.12,z1),(u0,.12,z0)],'roof_seam','#545d62')


def facades(m,lod):
    for a,b,roof,right in boundaries(list(roof_faces(PLAN))):
        if right:
            continue
        x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        za,zb=roof.z(a)-FASCIA,roof.z(b)-FASCIA
        ztop=min(za,zb)
        front = x > 13.1
        grade = .25 if front else -.12 if x > 1.85 else -.47 if x > -9.2 else -.97

        def draw(f,L):
            openings = []
            trim_windows = []
            if front:
                for i in range(5):
                    u=L*(.10+.20*i)
                    trim_windows.append(sash(u,3.59,.98,1.46))
                    if i!=2:
                        trim_windows.append(sash(u,1.02,1.04,1.53))
                openings = trim_windows + [W(L/2,1.02,grade+.18,grade+2.33,
                                               door=True,head=None,frame=WHITE,depth=.17)]
            elif roof is ROOFS[0] and L>3.8 and ztop>5.0:
                for frac in ((.24,.70) if L>8 else (.50,)):
                    trim_windows += [sash(frac*L,.87,.93,1.43),
                                     sash(frac*L,3.61,.90,1.42)]
                openings = trim_windows
            elif L>2.55 and ztop>grade+2.42:
                if y>8 or (x<-9.5 and L>4.9):
                    openings = [W(L*.40,.90,grade+.12,grade+2.23,
                                  door=True,head=None,frame=WHITE,depth=.13)]
                    if lod==0:
                        bx(f,L*.40-.60,L*.40+.60,0,.40,grade-.10,grade+.12,'#8a857c','stone')
                else:
                    openings = [W(L*.48,1.0,grade+.91,grade+2.24,
                                  frame=WHITE,glass=GLASS,head=None,bars=(2,3),
                                  depth=.13,sill=False)]
            base = min([grade+.30]+[o['z0'] for o in openings if o.get('door')])
            face_color = SIDING if roof is ROOFS[0] else WING
            wall(f,L,-1.45,base,'#908778',(),lod,'stone')
            wall(f,L,base,ztop,face_color,openings,lod,'clapboard')
            top = [(0,0,ztop),(L,0,ztop)]
            if zb>ztop+.002:
                top.append((L,0,zb))
            if za>ztop+.002:
                top.append((0,0,za))
            if len(top)>2:
                f.poly(top,'clapboard',face_color)
            if L>1:
                corners = tuple(PLAN.exterior.coords)
                for endpoint,st,en,h in ((a,.023,.17,za),(b,L-.17,L-.023,zb)):
                    if any(dist(endpoint,c)<.003 for c in corners):
                        bx(f,st,en,.006,.029,base,min(h,ztop)-.01,WHITE,'paint')
            if not lod:
                for win in trim_windows:
                    shutters(f,win)
            if front:
                porch(f,L/2,grade,lod)
                if lod==0:
                    for i in range(13):
                        u=L*(i+.5)/13
                        bx(f,u-.037,u+.037,.034,.19,ztop-.22,ztop,WHITE,'wood')
                    for u in (.27,L-.27):
                        bx(f,u-.10,u+.10,.032,.15,ztop-.34,ztop-.11,'#565751','metal')
                        bx(f,u-.028,u+.028,.047,.117,.51,ztop-.34,'#565751','metal')

        face(m,a,b,draw)


def draw(m,b,lod,pieces):
    roof_shell(m)
    facades(m,lod)
    for v,height in ((2.77,11.98),(-6.03,11.95)):
        m.box(7.21,8.10,v-.37,v+.37,10.1,height,'brick','#6d5447','d')
        m.box(7.16,8.15,v-.42,v+.42,height,height+.13,'stone','#b7b2a3','d')


draw.angle=ANGLE
build=turned(draw)
