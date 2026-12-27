"""Split-grade house with two cross ridges and an uphill south extension.
MEASURED  USGS 18TYM706699, MassGIS 119335_909262. Preserve survey
bounds in the record, recess the southwest wall where returns reach grade.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
Brown covering, north drive and open notch between the north wings.
INFERRED  Low entrance by parking, raised east door.
MADE UP  All siding, pane patterns, fittings, door positions and colour.
"""
import numpy as np
from mesh import Mesh
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

SILL = '#948d80'
GLASS = '#405561'

NAME = 'na312_011'
IDS = ['na312-011']

ROOF, CAP = 'roof_asphalt', '#6e594e'
SIDING, WALL = 'clapboard', ['#b49b7e','#ab9276','#b59e85']
DOOR, PANEL, TRIM = '#404f5a','#354451','#e4dbc7'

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
    angle = np.deg2rad(2.4)
    c,s = np.cos(angle),np.sin(angle)
    p = np.array(b['ring']) @ [[c,-s],[s,c]]
    body = Mesh()
    # The south roof stops short of the old survey's southwest corner.
    recess = crossing(p[3],p[4],1,-5.87)
    toe = crossing(p[4],p[5],0,-.5)
    turn = np.array([-.5,-5.87])
    outline = np.array([*p[:4],recess,turn,toe,*p[5:]])
    nw = crossing(p[1],p[2],1,7.6)
    ne = crossing(p[9],p[0],1,7.6)
    head = crossing(nw,ne,0,-3.21)
    tail = crossing(p[3],p[9],0,-4.19)
    # Western ridge meets the main volume near the north recess.
    heel = crossing(p[2],p[3],0,-8.42)
    breakline = crossing(nw,head,0,-8.42)
    hip = crossing(p[0],p[1],0,-6.8)
    tie = crossing(p[3],recess,1,-2.14)
    hub = np.array([-.5,-2.2])
    fold = np.array([-.5,-2.28])
    upper = crossing(p[5],p[6],1,3.38)
    inner = crossing(p[7],p[8],1,3.38)
    crown = crossing(inner,upper,0,8.65)
    east = crossing(p[5],p[6],1,-3.67)
    tip = crossing(p[5],p[6],1,-6.3)
    seam = np.array([5.14,-2.56])
    peak = crossing(seam,east,0,7.84)
    patches = [
        ([nw,p[2],heel,breakline],lambda x,y: 5.47+.13*(x+8.42)-.08*y),
        ([nw,breakline,hip,p[1]],lambda x,y: 5.01+.22*(x+10.76)-.12*(y-7.6)),
        ([breakline,head,ne,p[0],hip],lambda x,y: 11.23-.085*x-.629*y),
        ([breakline,heel,p[3],tail,head],lambda x,y: 10.95+.651*x-.08*y),
        ([head,tail,p[9],ne],lambda x,y: 5.584-.645*x+.078*y),
        ([p[3],tie,hub,seam,p[8],p[9],tail],lambda x,y: 7.64-.053*x-.58*y),
        ([tie,recess,turn,fold,hub],lambda x,y: 8.747+.078*x+.641*y),
        ([turn,toe,p[5],tip],lambda x,y: 8.031+.056*x+.346*y),
        ([turn,tip,east,peak,seam,hub,fold],lambda x,y: 10.31+.093*x+.706*y),
        ([seam,peak,crown,inner,p[8]],lambda x,y: 4.785+.554*x-.081*y),
        ([peak,east,upper,crown],lambda x,y: 14.489-.572*x+.079*y),
        ([inner,crown,upper,p[6],p[7]],lambda x,y: 7.48-.09*x-.52*y)]
    bays = {
        0:[(2,-.15,1.08,1.46,'sash'),(5.1,-.91,1.1,2.1,'entry'),
           (8,-.14,1.25,1.41,'sash'),(10.55,-.14,1.25,1.41,'sash')],
        1:[(x,.18,1.15,1.36,'sash') for x in (1.9,4.35,7.2,10.15)],
        2:[(2.4,.36,1.29,1.41,'sash')],
        3:[(2.3,.53,1.31,1.36,'sash')],
        4:[(2.6,1.94,1.17,1.42,'sash')],
        5:[(2.7,2.53,1.31,1.24,'sash')],
        6:[(x,2.93,1.3,1.08,'sash') for x in (1.9,4.8,6.7,9.4)],
        7:[(x,3.19,1.1,1.32,'sash') for x in (2,5,9,12.7)],
        8:[(1.5,2.83,.96,1.22,'sash'),(3.88,2.89,1.05,1.27,'sash')],
        9:[(1.5,2.99,1.1,1.2,'sash')],
        10:[(1.6,3,1.3,1.22,'sash')],
        11:[(x,3,1.12,1.25,'sash') for x in (2,4.7,7.5)]}
    bays[7].append((6.98,2.39,1.03,2.1,"entry"))
    bays[0] += [(x,2.62,1.08,1.37,'sash') for x in (2,5.1,8,10.55)]
    bays[1] += [(x,1.94,1.15,.98,'sash') for x in (1.9,4.35,7.2,10.15)]
    bays[7] += [(x,5.81,1.1,1.24,'sash') for x in (9,12.7)]
    surfaces(body,outline,patches,bays,lod)
    body.box(-5.55,-4.98,-.9,-.24,7.0,9.14,'brick','#8a604e')
    body.box(-5.64,-4.89,-.99,-.15,9.14,9.27,'stone',SILL)
    # Two isolated returns stand above the roof slopes.
    for x,y,base,top in [(4.25,-5.14,6.55,9.68),(-3.06,6.2,7.55,10.14)]:
        body.box(x-.38,x+.38,y-.34,y+.34,base,top,"brick","#835746")
        body.box(x-.46,x+.46,y-.42,y+.42,top,top+.1,"stone",SILL)
    m.add(body,yaw=angle)
