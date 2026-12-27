"""Bent plan with a short northwest spur at the inside of the angle.
MEASURED  Three pairs of pitches in USGS 18TYM706699, MassGIS 119132_909389.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
Grey roof, stack on west pitch, drive at southeast elbow.
INFERRED  Door on eastern long wall facing the approach.
MADE UP  Timber colours, window widths, service openings and fittings.
"""
import numpy as np
from mesh import Mesh
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

SILL = '#948d80'
GLASS = '#405561'

NAME = 'na312_010'
IDS = ['na312-010']

ROOF, CAP = 'roof_asphalt', '#747674'
SIDING, WALL = 'wall_shingle', ['#84715d','#88745f','#917e6a']
DOOR, PANEL, TRIM = '#405f63','#355158','#e4ddca'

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
                            m.poly(first if z>l else first[::-1],SIDING,WALL[0])
                            m.poly(last if h>k else last[::-1],SIDING,WALL[0])
                        else:
                            wall = [(*a,l),(*b,k),(*b,h),(*a,z)]
                            m.poly(wall if z+h>k+l else wall[::-1], SIDING, WALL[0])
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
    for x, z, width, height, kind in openings:
        l, r, h = x-width/2, x+width/2, z+height
        opening = [(l,z),(r,z),(r,h),(l,h)]
        assert skin.contains(Polygon(opening)), (edge,x,z)
        skin = skin.difference(Polygon(opening))
        tint = GLASS if kind == 'sash' else DOOR
        face(opening, 'glass' if kind == 'sash' else 'wood', tint, .12)
        for p,q in zip(opening,opening[1:]+opening[:1]):
            wall.poly([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],.12,q[1]),(p[0],.12,p[1])], 'wood', TRIM)
        if lod:
            continue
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


def build(b,lod,m,pieces):
    angle = np.deg2rad(15)
    c,s = np.cos(angle),np.sin(angle)
    p = np.array(b['ring']) @ [[c,-s],[s,c]]
    body = Mesh()
    def end(a,b,u,v,k):
        slope = np.array([u,v])
        return a+(b-a)*((k-a@slope)/((b-a)@slope))
    south = end(p[10],p[11],.554,-.327,-1.012)
    east = end(p[0],p[1],.292,-.578,-1.588)
    corner = np.linalg.solve([[.554,-.327],[.292,-.578]],[-1.012,-1.588])
    spur = end(p[7],p[8],.509,.277,-.112)
    joint = end(p[6],p[9],.509,.277,-.112)
    patches = [
        ([p[9],p[10],south,corner,joint],lambda x,y: 5.826+.274*x-.163*y),
        ([south,p[11],p[12],corner],lambda x,y: 4.814-.28*x+.164*y),
        ([corner,p[12],p[0],east],lambda x,y: 4.525-.147*x+.293*y),
        ([corner,east,*p[1:7],joint],lambda x,y: 6.113+.145*x-.285*y),
        ([joint,p[6],p[7],spur],lambda x,y: 4.66-.235*x-.137*y),
        ([joint,spur,p[8],p[9]],lambda x,y: 4.772+.274*x+.14*y)]
    bays = {
        0:[(x,.98,1.37,1.48,'sash') for x in (1.9,4.1,8.2,9.95)],
        1:[(2.5,.94,1.84,1.29,'sash')],
        3:[(1.8,.44,.97,2.1,'entry')],
        5:[(1.7,1.36,1.02,.91,'sash')],
        6:[(2.48,1.13,1.32,1.22,'sash')],
        7:[(1.46,1,1,1.24,'sash'),(3.84,1,1,1.24,'sash')],
        8:[(2.4,1.28,1.45,.98,'sash')],
        9:[(x,1.14,1.12,1.36,'sash') for x in (2.3,5.3,7.05,11,14.7)],
        10:[(x,1.06,1.49,1.37,'sash') for x in (1.8,4.85,7.9)],
        11:[(x,1.31,1.14,1.49,'sash') for x in (1.7,3.4,7.7,10.8,15.6)],
        12:[(x,1.29,1.39,1.44,'sash') for x in (1.9,5.1,7.05,9.9)]}
    bays[11].append((13.15,.79,1.09,2.1,'entry'))
    surfaces(body,p,patches,bays,lod)
    body.box(-9.25,-8.48,-8.2,-7.53,4.36,6.14,'brick','#825746')
    body.box(-9.34,-8.39,-8.29,-7.44,6.14,6.29,'stone',SILL)
    m.add(body,yaw=angle)
