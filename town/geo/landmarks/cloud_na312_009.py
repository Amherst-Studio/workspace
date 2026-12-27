"""Long Shutesbury hillside house with a ridge shift and a deeper west end.
MEASURED  USGS 18TYM706698, MassGIS 119645_907561.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
Curving south walk, two brown gables, a stack and dark roof lights.
INFERRED  South entrance west of the setback, secondary door by parking.
MADE UP  Siding and openings, frames, stair and lamp details.
"""
import numpy as np
from mesh import Mesh
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

SILL = '#948d80'
GLASS = '#405561'

NAME = 'na312_009'
IDS = ['na312-009']

ROOF, CAP = 'roof_asphalt', '#8e7866'
SIDING, WALL = 'clapboard', ['#9aafa9','#97a9a2','#8da19d']
DOOR, PANEL, TRIM = '#793a32','#904738','#ede3cf'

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
    angle = np.deg2rad(-27.2)
    c,s = np.cos(angle),np.sin(angle)
    p = np.array(b['ring']) @ [[c,-s],[s,c]]
    body = Mesh()
    step = crossing(p[5],p[0],0,p[3,0])
    west = crossing(p[0],p[1],1,-1.46)
    high = crossing(p[3],step,1,-1.46)
    low = crossing(p[3],step,1,.24)
    east = crossing(p[4],p[5],1,.24)
    patches = [
        ([west,p[1],p[2],p[3],high],lambda x,y: 5.51+.632*(y+1.46)),
        ([west,high,low,step,p[0]],lambda x,y: 5.51-.58*(y+1.46)),
        ([p[3],p[4],east,low,high],lambda x,y: 4.30+.554*(y-.24)),
        ([low,east,p[5],step],lambda x,y: 4.30-.569*(y-.24))]
    bays = {
        0:[(x,.32,1.08,1.5,'sash') for x in (2.2,4.6,7.2)],
        1:[(1.7,.48,1.2,1.44,'sash'),(4.9,-.43,1.03,2.1,'entry'),
           (7.7,.53,1.26,1.41,'sash'),(9.25,.53,1.26,1.41,'sash')],
        3:[(x,.78,1.03,1.14,'sash') for x in (1.6,3.05,14.32,10.3,11.75,18.6,21.6)],
        4:[(1.7,.9,1.06,1.18,'sash'),(5.8,.9,1.06,1.18,'sash')],
        5:[(x,.86,1.15,1.08,'sash') for x in (2.1,5.6,9,14.2,17,21.4,26,29,32.2)]}
    bays[3].append((6,-.04,.96,2.1,'entry'))
    bays[0].append((5.1,3,.78,1.03,'sash'))
    surfaces(body,p,patches,bays,lod)
    body.box(-11.7,-11.04,-2.1,-1.56,5,6.29,'brick','#784a38')
    body.box(-11.78,-10.96,-2.18,-1.48,6.29,6.42,'stone',SILL)
    for x in (.4,4.4):
        def light(w,dy,z,slot,tint):
            body.poly([(x+u,y,4.30+.554*(y-.24)+z)
                       for u,y in [(-w,-dy),(w,-dy),(w,dy-.95),(-w,dy-.95)]],slot,tint)
        light(.41,1.02,.028,'metal','#383836')
        light(.34,.95,.043,'glass','#3a464f')
    m.add(body,yaw=angle)
