"""Shutesbury red roof with a west return and a long eastern range.
MEASURED  USGS 2024 tile 18TYM706698, MassGIS 119377_907244.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
Red covering, north projection, south parking. See research for 2025 comparison.
INFERRED  Metal roofing, side vehicle bays, entry on road side.
MADE UP  Siding, trim, lights, all fenestration and door details.
"""
import numpy as np
from mesh import Mesh
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

SILL = '#948d80'
GLASS = '#405561'

NAME = 'na312_007'
IDS = ['na312-007']

ROOF, CAP = 'roof_seam', '#b35948'
SIDING, WALL = 'clapboard', ['#d1c6af','#c9bda4','#cfc3ae']
DOOR, PANEL, TRIM = '#3e534b','#4e6356','#e2dccb'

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
    angle = np.deg2rad(7)
    c,s = np.cos(angle),np.sin(angle)
    p = np.array(b['ring']) @ [[c,-s],[s,c]]
    body = Mesh()
    west = crossing(p[3],p[4],1,3.8)
    east = crossing(p[11],p[12],1,3.8)
    elbow = crossing(p[3],p[4],1,p[6,1])
    toe = crossing(p[4],p[5],0,-10.52)
    valley = crossing(elbow,p[6],0,-10.52)
    left = crossing(p[7],p[8],1,-3.13)
    right = crossing(p[9],p[10],1,-3.13)
    patches = [
        ([p[0],p[1],p[2],p[13]],lambda x,y: 3.47-.21*(y-9.55)),
        ([west,east,p[12],p[13],p[2],p[3]],lambda x,y: 7.07-.646*(y-3.8)),
        ([west,elbow,valley,p[6],p[7],p[11],east],lambda x,y: 7.07+.668*(y-3.8)),
        ([elbow,p[4],toe,valley],lambda x,y: 5.11+.57*(x+10.52)),
        ([valley,toe,p[5],p[6]],lambda x,y: 5.11-.45*(x+10.52)),
        ([p[7],left,right,p[10],p[11]],lambda x,y: 5.83-.64*(y+3.13)),
        ([left,p[8],p[9],right],lambda x,y: 5.83+.65*(y+3.13))]
    windows = {2:[1.4,3],3:[2.3,5.6,8.6,13,16.7],4:[2,4.8],
               5:[2.7,6.3],6:[1.3,3.8],9:[2,4.8],10:[2.5,8,12],11:[3,6],12:[2]}
    bays = {i:[(x,1.04,1,1.34,'sash') for x in row] for i,row in windows.items()}
    bays[0] = [(1,1.09,.7,1.2,'sash'),(2.32,.17,1.04,2.1,'entry'),(3.65,1.09,.7,1.2,'sash')]
    bays[8] = [(2,.59,1,2.1,'entry'),(6,.49,3,2.48,'bay'),(10,.42,3,2.48,'bay'),(14,.08,3,2.48,'bay')]
    bays[3].append((5.7,3.92,1,1.21,'sash'))
    surfaces(body,p,patches,bays,lod)
    body.box(-9,-8.4,4.1,4.68,6.39,7.81,'brick','#814f40')
    body.box(-9.08,-8.32,4.02,4.76,7.81,7.96,'stone',SILL)
    m.add(body,yaw=angle)
