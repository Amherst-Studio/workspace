"""Restaurant with intersecting ridges, exhaust stacks and low northeast return.
Measured MassGIS perimeter and spring 2024 USGS roof sections.
Observed aerial context and limits in out/research/na312-140.md.
Inferred wall finishes and invented openings. Facade and seam tools adapted from cloud_na312_007.
"""
import numpy as np
from mesh import Mesh
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import polygonize, unary_union

NAME = 'na312_140'
IDS = ['na312-140']
ROOF, CAP = 'roof_asphalt', '#545151'
SIDING, WALL = 'wood', ['#76574a', '#715245']
DOOR, PANEL, TRIM = '#943f32', '#524f47', '#443433'
SILL, GLASS = '#918b80', '#405563'


def lights(xs, z=.87, w=1.22, h=1.16):
    return [(x,z,w,h,'sash') for x in xs]


def door(x):
    return (x,.04,1.03,2.1,'entry')


def build(b,lod,m,pieces):
    angle = np.deg2rad(-9.6)
    c,s = np.cos(angle),np.sin(angle)
    p = np.array(b['ring']) @ [[c,-s],[s,c]]
    body = Mesh()
    outline = Polygon(p)
    cuts = []

    def across(y):
        cuts.append([(-60,y),(60,y)])

    def along(x):
        cuts.append([(x,-60),(x,60)])


    across(1.92)
    across(-7.45)
    across(6.94)
    along(.81)
    along(5.55)
    cuts.extend([[(-4,-7.45),(.81,1.92),(-3.5,6.94)],[(5.55,-5),(.81,1.92),(5.55,6.94)],
                 [(15,-5),(9.06,1.92),(15,8)],[(5.55,-4.83),(14,-4.83)],
                 [(-3.5,6.94),(-3.5,14)],[(4.73,6.94),(4.73,14)]])
    def plane(u,v):
        if v< -7.45:
            return lambda x,y: 3.08 if u>5.55 else 3.66
        if v>6.94:
            if u>4.73 or u< -3.5:
                return lambda x,y: 3.02
            return lambda x,y: 5.15-.54*abs(x-.81)
        if u>9.06+.87*abs(v-1.92):
            return lambda x,y: 6.15-.654*(x-9.06)
        if u>5.55 and v< -4.83:
            return lambda x,y: 3.1-.067*(y+8)
        if abs(u-.81)<abs(v-1.92)*(.51 if v<1.92 and u<.81 else .73):
            return lambda x,y: 6.14-.53*abs(x-.81)
        return lambda x,y: 6.16-abs(y-1.92)*(.52 if v>1.92 else .25 if u<.81 else .44)

    openings = {
        0: [door(2.91)]+lights([1.14,4.69],.64,1.23,1.55),
        2: [door(2.17)]+lights([4.66,7.14,9.65],1,1.83,1.19),
        3: lights([2.5,5.36,8.3,11.22],1.2,1.92,.97)+[door(14)],
        4: lights([2.11,4.43,6.76,9.08],1.02,1.86,1.26),
        6: lights([1.84,4.02,8.22,10.54,12.9,15.13],.78,1.76,1.45)+[door(6.03)],
        7: lights([2,4.5,7,9.5,12],1.1,1.95,1.07)+[door(15.6)],
        9: [door(2.05)],10: lights([2.4,4.9,7.4],1.58,1.32,.6)+[door(10)]}
    if not lod:
        for x,y,h in [(-13,-3.48,5.85),(-13,-5.9,5.24),(-10,4,6.22),(-7,4,6.13),
                      (-4,-2,6.16),(-3,-2,6.21),(4,3,6.48),(6,3,6.44)]:
            body.box(x-.35,x+.35,y-.35,y+.35,h-1.52,h,'metal','#918e83')
            body.box(x-.45,x+.45,y-.45,y+.45,h-.17,h+.05,'metal','#b7b6aa')

    network = unary_union([outline.boundary]+[LineString(line) for line in cuts])
    patches = []
    for face in polygonize(network):
        center = face.representative_point()
        if outline.contains(center):
            patches.append((list(face.exterior.coords)[:-1],plane(center.x,center.y)))
    surfaces(body,p,patches,openings,lod)
    m.add(body,(0,0,0),angle)


def surfaces(m, ring, patches, openings, lod):
    """Join surveyed planes along their shared edges, closing changes of level."""
    sides = [[] for _ in ring]
    seams = {}
    for footprint, level in patches:
        poly = orient(Polygon(footprint))
        pts = list(poly.exterior.coords)
        m.poly([(*p,level(*p)) for p in pts[:-1]], ROOF, CAP)
        for a,b in zip(pts,pts[1:]):
            p,q = np.array(a),np.array(b)
            z,h = level(*a),level(*b)
            for i,o in enumerate(ring):
                v = ring[(i+1)%len(ring)] - o
                u = v/np.linalg.norm(v)
                normal = np.array([-u[1],u[0]])
                if max(abs((p-o)@normal),abs((q-o)@normal)) < .001 and (q-p)@u > 0 and (p-o)@u > -.001 and (q-o)@u < np.linalg.norm(v)+.001:
                    sides[i].append(((float((p-o)@u),z),(float((q-o)@u),h)))
                    break
            else:
                if (b,a) in seams:
                    k,l = seams.pop((b,a))
                    if abs(z-l)+abs(h-k) > .001:
                        # Split at a valley crossing to avoid a twisted quad.
                        if (z-l)*(h-k) < 0:
                            t = (z-l)/(z-l-h+k)
                            mid = (*(p+t*(q-p)), z+t*(h-z))
                            first = [(*a,l),mid,(*a,z)]
                            last = [mid,(*b,k),(*b,h)]
                            m.poly(first,SIDING,WALL[0])
                            m.poly(last,SIDING,WALL[0])
                        else:
                            wall = [(*a,l),(*b,k),(*b,h),(*a,z)]
                            m.poly(wall, SIDING, WALL[0])
                else:
                    seams[a,b] = z,h
    assert not seams, seams
    for i,parts in enumerate(sides):
        profile = []
        for left,right in sorted(parts):
            if not profile or abs(profile[-1][1]-left[1])>.001:
                profile.append(left)
            profile.append(right)
        facade(m,ring,i,profile,openings.get(i,[]),lod,WALL[i%len(WALL)])


def crossing(a,b,coord,value):
    return a+(b-a)*((value-a[coord])/(b[coord]-a[coord]))

def facade(m, ring, edge, profile, openings, lod, color):
    """Build in metres along a surveyed edge. Negative depth faces outside."""
    a, b = ring[edge], ring[(edge+1) % len(ring)]
    length = np.linalg.norm(b-a)
    wall = Mesh()
    box = wall.box
    def face(points, slot, tint, depth=0):
        wall.poly([(x, depth, z) for x,z in points], slot, tint)

    # Cut through the siding at each reveal and return the jambs to the glass.
    skin = Polygon([(0,-1.2),(length,-1.2)] + profile[::-1])
    for x, z, width, height, kind in ([] if lod else openings):
        l, r, h = x-width/2, x+width/2, z+height
        opening = [(l,z),(r,z),(r,h),(l,h)]
        assert skin.contains(Polygon(opening)), (edge,x,z)
        skin = skin.difference(Polygon(opening))
        tint = GLASS if kind == 'sash' else DOOR
        face(opening, 'glass' if kind == 'sash' else 'wood', tint, .12)
        for p,q in zip(opening,opening[1:]+opening[:1]):
            wall.poly([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],.12,q[1]),(p[0],.12,p[1])], 'wood', TRIM)
        for j in (l-.075,r):
            box(j,j+.075,-.052,.01,z,h,'wood',TRIM)
        box(l-.09,r+.09,-.066,.01,h,h+.10,'wood',TRIM)
        box(l-.10,r+.10,-.135,0,z-.07,z,'stone',SILL)
        if kind == 'sash':
            box(l,r,.02,.105,z+height*.46,z+height*.46+.055,'wood',TRIM)
            box(x-.019,x+.019,.055,.11,z,h,'wood',TRIM)
        elif kind == 'entry':
            box(l+.13,r-.13,.076,.112,h-.88,h-.15,'glass',GLASS)
            for dx in [-.12,.12]:
                box(x+dx-.015,x+dx+.015,.047,.08,h-.88,h-.15,'wood',TRIM)
            box(l+.12,r-.12,.05,.084,h-.53,h-.5,'wood',TRIM)
            for dx in [-.18,.18]:
                box(x+dx-.13,x+dx+.13,.09,.115,z+.14,z+.85,'wood',PANEL)
            wall.tube((r-.09,.11,z+.97),(r-.09,-.025,z+.97),.044,slot='metal',color='#947548')
            box(r+.21,r+.38,-.15,0,z+1.68,z+1.96,'lit_glass','#edd6a6')
            box(r+.17,r+.42,-.19,.01,z+1.96,z+2.02,'metal','#393738')
            box(l-.24,r+.24,-.94,.03,max(-1.18,min(z-.53,-.08)),z-.075,'concrete',SILL)
        else:
            for dz in np.arange(.38,height,.4):
                box(l,r,.085,.112,z+dz,z+dz+.025,'metal',PANEL)
            for dx in np.linspace(l+.32,r-.32,4):
                box(dx-.19,dx+.19,.05,.096,h-.53,h-.28,'glass',GLASS)
    for tri in constrained_delaunay_triangles(skin).geoms:
        face(list(orient(tri).exterior.coords)[:-1], SIDING, color)
    if not lod:
        for (x,z),(u,h) in zip(profile,profile[1:]):
            if u-x > .02:
                face([(x,z-.18),(u,h-.18),(u,h),(x,z)],'wood',TRIM,-.035)
        box(.01,.12,-.045,.006,-1.17,profile[0][1]-.19,'wood',TRIM)
        box(.13,length-.02,-.03,.006,-1.19,min([-.06]+[z-.08 for x,z,*_ in openings]),'concrete',SILL)
    m.add(wall,(*a,0),np.arctan2(*(b-a)[::-1]))
