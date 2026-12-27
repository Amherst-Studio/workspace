"""Woodland house with three lower wings around a tall central gable.
MEASURED  MassGIS 119422_908084, USGS 18TYM706698 spring 2024.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
Tan ridges at right angles, paving southwest, access from northeast.
INFERRED  Two levels in central range, one in flanking sections.
MADE UP  All vertical finishes, entries, window rows and lights.
"""
import numpy as np
from mesh import Mesh
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

SILL = '#948d80'
GLASS = '#405561'

NAME = 'na312_008'
IDS = ['na312-008']

ROOF, CAP = 'roof_asphalt', '#957762'
SIDING, WALL = 'board_batten', ['#8a8870','#85826d','#8f8a71']
DOOR, PANEL, TRIM = '#793e30','#69372d','#ddd2b9'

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
    angle = np.deg2rad(-39.5)
    c,s = np.cos(angle),np.sin(angle)
    p = np.array(b['ring']) @ [[c,-s],[s,c]]
    body = Mesh()
    foot = crossing(p[1],p[2],0,p[9,0])
    low = crossing(p[0],p[1],1,-.56)
    shoulder = crossing(foot,p[9],1,-.56)
    start = crossing(foot,p[9],1,0)
    end = crossing(p[4],p[5],1,0)
    south = crossing(p[4],p[5],1,p[2,1])
    north = crossing(p[4],p[5],1,p[7,1])
    sw = crossing(p[3],p[4],0,7.16)
    se = crossing(p[2],south,0,7.16)
    nw = crossing(p[6],p[5],0,6.8)
    ne = crossing(p[7],north,0,6.8)
    patches = [
        ([low,p[1],foot,shoulder],lambda x,y: 4.52+.324*(y+.56)),
        ([low,shoulder,start,p[9],p[0]],lambda x,y: 4.52-.322*(y+.56)),
        ([foot,p[2],se,south,end,start,shoulder],lambda x,y: 7.52+.359*y),
        ([start,end,north,ne,p[7],p[8],p[9]],lambda x,y: 7.52-.359*y),
        ([p[2],p[3],sw,se],lambda x,y: 4.33+.282*(x-7.16)),
        ([sw,p[4],south,se],lambda x,y: 4.33-.286*(x-7.16)),
        ([p[7],ne,nw,p[6]],lambda x,y: 4.19+.282*(x-6.8)),
        ([ne,north,p[5],nw],lambda x,y: 4.19-.286*(x-6.8))]
    bays = {
        0:[(2,.98,1.55,1.33,'sash'),(6.4,.98,1.55,1.33,'sash')],
        1:[(x,1.04,1.38,1.45,'sash') for x in (2.6,6.2,12.3,17.9)],
        2:[(2.3,.79,1,2.1,'entry')],
        3:[(1.5,.72,1.3,1.38,'sash'),(4.9,.72,1.3,1.38,'sash')],
        4:[(x,.95,1.15,1.39,'sash') for x in (2.4,7,12.6,18.7)],
        5:[(1.65,1.31,1.25,1.17,'sash'),(4.34,.47,1.08,2.1,'entry')],
        6:[(3,1.38,1.75,1.06,'sash')],
        7:[(1.4,1.3,1.1,1.18,'sash'),(4.4,.45,1,2.1,'entry'),(7.8,1.26,1.2,1.22,'sash')],
        9:[(x,.94,1.08,1.34,'sash') for x in (2,4,8.8)]}
    bays[1] += [(x,3.93,1.2,1.36,'sash') for x in (12.3,15,17.9)]
    bays[4] += [(x,3.93,1.15,1.4,'sash') for x in (7,10,12.6)]
    bays[7] += [(x,3.93,1.1,1.21,'sash') for x in (1.4,4.4,7.8)]
    surfaces(body,p,patches,bays,lod)
    body.box(-5.8,-5.08,.32,.9,7.05,8.1,'brick','#725142')
    body.box(-5.87,-5.01,.25,.97,8.1,8.23,'stone',SILL)
    m.add(body,yaw=angle)
