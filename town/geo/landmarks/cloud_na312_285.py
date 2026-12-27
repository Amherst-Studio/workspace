"""Roadside drying barn, Whately.
MEASURED 36.84 m long with a single steep 8.69 m crest (USGS 2024).
FOUND Silver covering and north work yard in MassGIS 2025, see research.
INFERRED Board siding and sliding end doors.
MADE UP Vent layout, fittings and all paint below the roof.
"""
from math import hypot, atan2
from mesh import Mesh
from shapely import Polygon, LineString
from shapely.ops import split
from shapely.geometry.polygon import orient

NAME = "roadside_drying_barn"
# Align the survey datum with the game terrain around this footprint.
SEAT = {"na312-285": -0.11}
IDS = ["na312-285"]


def panels(m, perimeter, cuts, level, color, edge, material="roof_seam"):
    """Divide the surveyed perimeter along pitch changes, returning eave segments."""
    plan = Polygon(perimeter)
    parts = [plan]
    for cut in cuts:
        parts = [q for p in parts for q in split(p, LineString(cut)).geoms]
    edges = []
    for part in parts:
        path = list(orient(part).exterior.coords)
        m.poly([(x,y,level(x,y)) for x,y in path[:-1]], material,
               color(*part.centroid.coords[0]) if callable(color) else color)
        for a,b in zip(path,path[1:]):
            if plan.boundary.distance(LineString([a,b]).centroid) > .001:
                continue
            z,t = level(*a),level(*b)
            m.poly([(*a,z-.13),(*b,t-.13),(*b,t),(*a,z)],"metal",edge)
            edges.append((a,b,z-.13,t-.13))
    return edges


def wall(m, lod, a, b, edges, head, paint, trim, openings, siding="board_batten"):
    """Wall from a to b, with openings measured along it from a."""
    dx,dy = b[0]-a[0],b[1]-a[1]
    length = hypot(dx,dy)
    w = Mesh()
    box = w.box
    def face(l,r,z,t,slot,c,depth=0):
        if t>z and r>l:
            w.poly([(l,depth,z),(r,depth,z),(r,depth,t),(l,depth,t)],slot,c)
    for p,q,z,t in edges:
        if LineString([a,b]).distance(LineString([p,q]).centroid)<.001:
            l,r = hypot(p[0]-a[0],p[1]-a[1]),hypot(q[0]-a[0],q[1]-a[1])
            assert min(z,t)>head
            w.poly([(l,0,head),(r,0,head),(r,0,t),(l,0,z)],siding,paint)
    base = -1.35
    last = 0
    for center,width,sill,height,kind in openings:
        l,r = center-width/2,center+width/2
        top = sill+height
        assert last<=l<r<=length and top<=head,(l,r,length,top,head)
        face(last,l,base,head,siding,paint)
        face(l,r,base,sill,siding,paint)
        face(l,r,top,head,siding,paint)
        last = r
        glass = kind=="light"
        face(l,r,sill,top,"glass" if glass else "wood","#344653" if glass else "#493e34",.15)
        for x in (l,r):
            box(x-.055,x+.055,-.06,.17,sill,top,"wood",trim)
        for z in (sill,top):
            box(l-.06,r+.06,-.09,.17,z-.045,z+.045,"wood",trim)
        if lod:
            continue
        if glass:
            box(center-.022,center+.022,.045,.12,sill,top,"wood",trim)
            box(l,r,.04,.115,sill+height*.49,sill+height*.54,"wood",trim)
        elif kind=="vent":
            for j in range(7):
                z = sill+height*(j+.5)/7
                box(l,r,-.03,.1,z,z+.046,"wood",trim)
        else:
            if kind=="slide":
                box(l-.24,r+.24,-.14,0,top+.07,top+.14,"metal","#4b4941")
                box(center-.04,center+.04,.02,.14,sill,top,"wood",trim)
                for j in (-1,1):
                    w.tube((center+j*.12,.06,sill+.17),(center+j*(width/2-.12),.06,top-.17),.06,n=4,slot="wood",color=trim)
            else:
                box(l-.12,r+.12,-.36,.1,sill-.35,sill-.05,"concrete","#939084")
                box(center-.14,center+.14,-.18,-.02,top+.16,top+.29,"lit_glass","#d8c398")
            box(r-.22,r-.17,-.03,.15,sill+.84,sill+1.1,"metal","#a19779")
    face(last,length,base,head,siding,paint)
    if not lod:
        for x in (.08,length-.08):
            box(x-.055,x+.055,-.045,.02,0,head,"wood",trim)
    m.add(w,(*a,0),atan2(dy,dx))


def build(b,lod,m,pieces):
    from math import sin, cos
    angle = .13614
    c,s = cos(angle),sin(angle)
    ring = [(x*c+y*s,y*c-x*s) for x,y in b["ring"]]
    barn = Mesh()
    trim = "#b4a996"
    eaves = panels(barn,ring,[[(-20,0),(20,0)]],lambda x,y:8.69-.69*abs(y),
                   "#acb2b1",trim)
    west,south,east,north = ring
    wall(barn,lod,west,south,eaves,4.92,"#795044",trim,
         [(4.8,3.75,.17,3.86,"slide")])
    wall(barn,lod,south,east,eaves,4.9,"#875849",trim,
         [(u,.76,2.56,1.28,"vent") for u in (3,7,11,15,21,25,29,33)])
    wall(barn,lod,east,north,eaves,4.92,"#805342",trim,
         [(4.8,3.3,.18,3.7,"slide"),(8,1,.29,2.1,"door")])
    wall(barn,lod,north,west,eaves,4.9,"#734939",trim,
         [(3,1,.22,2.1,"door"),(9,3.8,.12,3.55,"slide"),
          (18,1.2,2,1.4,"light"),(25,1.2,2,1.4,"light"),(32,3.4,.15,3.55,"slide")])
    if not lod:
        for x in (-17.9,17.9):
            barn.tube((x,4.89,.11),(x,4.89,5.29),.072,slot="metal",color=trim)
        barn.box(-18.4,18.4,-.09,.09,8.61,8.74,"metal",trim)
    m.add(barn,yaw=angle)
