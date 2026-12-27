"""Solar-roofed house and transverse rear range in Sunderland.
MEASURED  MassGIS 111143_913093, USGS Western B24. West ridge 8.74 m, centre 7.44 m and transverse ridge 6.85 m.
FOUND  https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Dark shingles and west entrance below the solar array.
MADE UP  Wall colours, window and door layouts, joinery and hardware.
"""
NAME = 'na312_189'
IDS = ['na312-189']

from mesh import Mesh
import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

# Low-level roof and joinery routines also used by the other seven surveys.
def frame(b, angle):
    c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    return np.array(b['ring']) @ [[c, s], [-s, c]]


def surfaces(body, ring, cuts, level, bays, lod, palette):
    """Partition at ridges and returns. Each region has its own plane."""
    parts = [Polygon(ring)]
    for a, b, c in cuts:
        centre = np.array([a, b])*c/(a*a+b*b)
        run = np.array([-b, a])*100
        line = LineString([centre-run, centre+run])
        parts = [q for p in parts for q in split(p, line).geoms if q.area > 1e-8]
    sides = [[] for _ in ring]
    seams = {}
    roof, cap, siding, walls = palette[:4]
    for part in parts:
        z = level(*part.representative_point().coords[0])
        pts = list(orient(part).exterior.coords)
        for tri in constrained_delaunay_triangles(part).geoms:
            body.poly([(*p,z(*p)) for p in list(orient(tri).exterior.coords)[:-1]],roof,cap)
        for a,b in zip(pts,pts[1:]):
            p,q = np.array(a),np.array(b)
            low,high = z(*a),z(*b)
            for i,o in enumerate(ring):
                v = ring[(i+1)%len(ring)] - o
                u = v/np.linalg.norm(v)
                normal = np.array([-u[1],u[0]])
                if (max(abs((p-o)@normal),abs((q-o)@normal)) < .00001
                        and (q-p)@u > 0 and (p-o)@u > -.001 and (q-o)@u < np.linalg.norm(v)+.001):
                    sides[i].append((((p-o)@u,low),((q-o)@u,high)))
                    break
            else:
                if (b,a) not in seams:
                    seams[a,b] = low, high
                    continue
                h,k = seams.pop((b,a))
                # Face the lower slope on either side of a crossing.
                l,r = low-k,high-h
                if max(abs(l),abs(r)) < .001:
                    continue
                if l*r < 0:
                    t = l/(l-r)
                    mid = (*(p+t*(q-p)), low+t*(high-low))
                    faces = [([(*a,k),mid,(*a,low)],l),([mid,(*b,h),(*b,high)],r)]
                else:
                    faces = [([(*a,k),(*b,h),(*b,high),(*a,low)],l+r)]
                for face,diff in faces:
                    body.poly(face if diff>0 else face[::-1],siding,walls[0])
    assert not seams
    for i,parts in enumerate(sides):
        profile = []
        for left,right in sorted(parts):
            if not profile or abs(profile[-1][1]-left[1])>.001:
                profile.append(left)
            profile.append(right)
        facade(body,ring,i,profile,bays.get(i,[]),lod,walls[i%len(walls)],palette)


# Reuse the recessed sash, jamb and panel joinery of cloud_na312_007.
def facade(m, ring, edge, profile, openings, lod, color, palette):
    """Build in metres along a surveyed edge. Negative depth faces outside."""
    _, _, SIDING, _, TRIM, DOOR, PANEL = palette
    GLASS, SILL = "#354d59", "#948d80"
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



def build(b, lod, m, pieces):
    p = frame(b, 13.2)
    body = Mesh()
    cuts = [(1,0,x) for x in (-4.35,8.7,10.2,13.8)] + [(0,1,y) for y in (-.24,1.21,.9)]
    def level(x,y):
        if x < -4.35:
            return lambda u,v: 8.74-.58*abs(v+.24)
        if x < 8.7:
            return lambda u,v: 7.44-.535*abs(v-1.21)
        if x < 10.2:
            return lambda u,v: 3.89-.37*abs(v-.9)
        return lambda u,v: 6.85-(1 if u<13.8 else .84)*abs(u-13.8)

    palette = ('roof_asphalt','#514f51','clapboard',['#c2c4ba','#b8bcb4','#c7c7bb'],
               '#e4dfcd','#34463e','#4a5b51')
    bays = {0:[(21,.32,1,2.1,'entry')],1:[(4.3,.13,1.04,2.1,'entry')],
            2:[(4.7,.17,1,2.1,'entry')],4:[(9,.13,1,2.1,'entry')],
            8:[(3.9,.11,2.85,2.38,'bay')]}
    for edge,row in {0:[1.6,4,8.5,11.6,14.5,18,23,26,29],1:[1.8,6.9],
                     2:[1.6,3,6.4,8],4:[2,3.5,6.2,10.7],7:[2],8:[1.2],9:[2,5,7]}.items():
        bays.setdefault(edge,[]).extend((x,1.02,.93,1.31,'sash') for x in row)
    for edge,row in {0:[9,12,15,18,22,26,29],1:[1.8,4.3,6.9],
                     2:[1.8,4.7,7.6],4:[2,4.9,8.8]}.items():
        bays[edge].extend((x,3.85,.87,1.26,'sash') for x in row)
    surfaces(body,p,cuts,level,bays,lod,palette)
    # Panel rails track the measured slopes.
    for x,y,count,rows,slope in [(-14.7,-3.85,8,3,.58),(-3.8,-1.76,5,2,.535)]:
        for i in range(count):
            for j in range(rows):
                a,b0 = x+i*1.06,y+j*1.06
                z = level(a,b0)(a,b0)+.12
                body.poly([(a,b0,z),(a+1.02,b0,z),(a+1.02,b0+1,z+slope),(a,b0+1,z+slope)],
                          'metal','#263444')
    m.add(body, yaw=np.radians(-13.2))
