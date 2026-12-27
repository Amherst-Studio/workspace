"""Short northeast row at Sunderland Self Storage.
MEASURED 3DEP roof slopes and pronounced offset toward the court.
FOUND shorter run abutting the perimeter lane in MassGIS 2025 imagery.
INFERRED paired door banks. MADE UP shutter divisions and hardware.
Evidence links in out/research/na312-079.md.
"""
import numpy as np
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from mesh import Mesh


def section(m, plan, height, finish, color, siding, wall):
    """Cap a planar roof section and carry the perimeter down to grade."""
    if plan.is_empty:
        return
    if plan.geom_type == 'MultiPolygon':
        for part in plan.geoms:
            section(m, part, height, finish, color, siding, wall)
        return
    points = list(orient(plan).exterior.coords)[:-1]
    top = [(x,y,height(x,y)) for x,y in points]
    m.poly(top,finish,color)
    for a,c in zip(top,top[1:]+top[:1]):
        m.poly([(*a[:2],-1.2),(*c[:2],-1.2),c,a],siding,wall)


def shutters(m, ring, j, lod, bays, trim, leaf):
    a = ring[j]
    v = ring[(j+1)%len(ring)]-a
    q = Mesh()
    for x, width, sill, head in bays:
        l, r = x-width/2, x+width/2
        q.box(l,r,-.032,-.008,sill,head,'metal_panel',leaf)
        if lod:
            continue
        for u in (l-.08,r):
            q.box(u,u+.08,-.16,-.005,sill,head,'paint',trim)
        q.box(l-.11,r+.11,-.19,-.004,head,head+.095,'metal',trim)
        q.box(l-.09,r+.09,-.2,-.006,sill-.085,sill,'concrete','#99988c')
        for y in np.arange(sill+.23,head-.08,.27):
            q.box(l,r,-.057,-.031,y,y+.023,'metal',leaf)
        q.box(x-.16,x+.16,-.1,-.04,sill+.14,sill+.21,'metal','#373b39')
        q.box(r-.24,r-.06,-.085,-.03,sill+.78,sill+.855,'metal','#a39f94')
    m.add(q,(*a,0),np.arctan2(v[1],v[0]))


NAME = 'sunderland_perimeter_row'
IDS = ['na312-079']


def build(b, lod, m, pieces):
    angle = -.7426
    peak, slope, crest = 5.529, .4075, -.724
    roof, siding = '#8f877b', '#c7bdac'
    trim, leaf = '#dfd7c4', '#5b6960'
    floor = .16
    lanes = {1:[1]*10, 3:[1]*9+[.5,.5]}
    u,v = np.cos(angle),np.sin(angle)
    ring = np.array(b['ring']) @ np.array([[u,-v],[v,u]])
    row = Mesh()
    plan = Polygon(ring)
    def height(x,y):
        return peak - slope*abs(y-crest)
    for low,high in [(-8,crest),(crest,8)]:
        section(row,plan.intersection(box(-22,low,22,high)),height,
                'roof_asphalt',roof,'metal_panel',siding)
    if not lod:
        line = plan.intersection(box(-22,crest,22,crest+.001)).bounds
        row.tube((line[0]-.025,crest,peak),(line[2]+.025,crest,peak),.057,
                 n=6,slot='metal',color=trim)
    ends = (0,2)
    # Southern end shows a row of narrow dark openings in the July 2024 view.
    end_pitch = np.linalg.norm(ring[1]-ring[0])/5
    shutters(row,ring,0,lod,[((i+.5)*end_pitch,1.43,floor,floor+2.01)
                              for i in range(5)],trim,leaf)
    # Each long face follows its own surveyed edge, including the slight taper.
    for j, widths in lanes.items():
        a,c = ring[j],ring[(j+1)%4]
        v = c-a
        length = np.linalg.norm(v)
        pitch = (length-.56)/sum(widths)
        openings = []
        cursor = .28
        for unit in widths:
            span = unit*pitch
            openings.append((cursor+span/2,min(span-.44,2.74),floor,floor+2.14))
            cursor += span
        shutters(row,ring,j,lod,openings,trim,leaf)
        if not lod:
            rain = Mesh()
            h = min(height(*a),height(*c))-.13
            rain.box(.02,length-.02,-.175,-.01,h,h+.105,'metal',trim)
            for t in (.15,length-.15):
                rain.box(t-.046,t+.046,-.12,-.012,floor-.08,h,'metal',trim)
                rain.box(t-.052,t+.052,-.24,-.02,floor-.1,floor+.03,'metal','#696861')
            row.add(rain,(*a,0),np.arctan2(v[1],v[0]))
    if not lod:
        for j in ends:
            a,c = ring[j],ring[(j+1)%4]
            t = np.linalg.norm(c-a)/2
            end = Mesh()
            end.box(t-.39,t+.39,-.04,-.01,2.31,2.71,'metal','#454644')
            for y in np.arange(2.32,2.71,.08):
                end.box(t-.42,t+.42,-.11,-.038,y,y+.033,'metal',trim)
            row.add(end,(*a,0),np.arctan2(*(c-a)[::-1]))
    m.add(row,yaw=angle)
