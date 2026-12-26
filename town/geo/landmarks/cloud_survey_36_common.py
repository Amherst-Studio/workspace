"""Roof assembly for the two late-century hip-roof residences in Survey 36."""
from math import hypot
from pathlib import Path
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'engine'))
from roofs import TH, _Wing, _convex_parts, _emit, _envelope


def hipped_roofs(mesh, ring, measured, wall_top, lod, roof_color, wall_color, trim, wall_slot, angled_bays=()):
    """Assemble fitted hip wings. Bounds give the wall line, before 34 cm eaves."""
    outline = Polygon(ring).buffer(.34,join_style=2)
    wings = []
    for (u0,v0,u1,v1), (eave,west,east,south,north) in measured:
        area = outline.intersection(box(u0-.34,v0-.34,u1+.34,v1+.34))
        if area.is_empty:
            continue
        parts = [area] if area.geom_type == 'Polygon' else area.geoms
        z0 = eave-TH
        planes = [(west,0,z0-west*u0),(-east,0,z0+east*u1),
                  (0,south,z0-south*v0),(0,-north,z0+north*v1)]
        for part in parts:
            if part.geom_type == 'Polygon' and part.area > .024:
                wings.extend(_Wing(c,planes) for c in
                             _convex_parts(list(orient(part).exterior.coords)[:-1]))
    for corners,eave,pitch in angled_bays:
        base = orient(Polygon(corners))
        face = outline.intersection(base.buffer(.34,join_style=2))
        points = list(base.exterior.coords)
        planes = []
        for (x0,y0),(x1,y1) in zip(points,points[1:]):
            dx,dy = x1-x0,y1-y0
            run = hypot(dx,dy)
            a,b = -dy*pitch/run,dx*pitch/run
            planes.append((a,b,eave-TH-a*x0-b*y0))
        for part in ([face] if face.geom_type == 'Polygon' else face.geoms):
            if part.geom_type == 'Polygon' and part.area > .024:
                wings.extend(_Wing(c,planes) for c in
                             _convex_parts(list(orient(part).exterior.coords)[:-1]))
    _emit(mesh,wings,ring,{'z':wall_top},
          dict(to=lambda u,v,z:(u,v,z),slot='roof_asphalt',color=roof_color,
               wslot=wall_slot,wcol=wall_color,trim=trim,lod=lod))
    return lambda u,v: _envelope(wings,u,v)


def residential_wall(frame, length, bottom, top, siding, trim, foundation, openings,
                     lod, *, excluded=(), shutters=(), corner_heights=None):
    """Finish a house wall without changing the eave profile of its roof."""
    from old_campus_common import bx, q, wall

    wall(frame, length, bottom, top, siding, openings, lod, 'clapboard')
    base_top = .29
    gaps = list(excluded)
    gaps.extend((o['x0']-.12, o['x1']+.12) for o in openings if o['z0'] < base_top)
    cursor = 0
    for left, right in sorted([*gaps, (length, length)]):
        q(frame, cursor, min(left, length), bottom, base_top, .023, foundation, 'stone')
        cursor = max(cursor, right)

    if lod:
        return

    if length > 1.6:
        for side,x in enumerate((.03, length-.15)):
            if all(x+.12 < o['x0'] or x > o['x1'] for o in openings):
                cap = top if corner_heights is None else corner_heights[side]
                bx(frame, x, x+.12, .006, .052, base_top, cap, trim, 'wood', 'b')
    for o in openings:
        left, right, low, high = (o[k] for k in ('x0','x1','z0','z1'))
        door = o.get('door')
        margin = .088 if door else .078
        if left <= margin or right >= length-margin:
            continue
        for a,b in ((left-margin,left),(right,right+margin)):
            bx(frame,a,b,.007,.059,low,high,trim,'wood','b')
        bx(frame,left-margin,right+margin,.007,.066,high,high+.087,trim,'wood','b')
        if not door:
            bx(frame,left-margin,right+margin,.01,.083,low-.056,low,trim,'wood','b')
        if lod == 0 and not door and any(abs((left+right)/2-x)<.02 for x,_ in shutters):
            color = next(c for x,c in shutters if abs((left+right)/2-x)<.02)
            for a,b in ((left-.32,left-.09),(right+.09,right+.32)):
                if a < .13 or b > length-.13:
                    continue
                bx(frame,a,b,.005,.047,low+.022,high-.02,color,'wood','b')
                for z in (low+.14, high-.19):
                    q(frame,a+.02,b-.02,z,z+.038,.052,trim,'wood')



def corner_caps(roof_z, a, b, length, wall_top):
    """Stop each corner board just beneath its own eave or rake."""
    heights = []
    for lo,hi in ((.03,.15),(length-.15,length-.03)):
        samples = [roof_z(a[0]+(b[0]-a[0])*x/length,a[1]+(b[1]-a[1])*x/length)
                   for x in (lo,hi)]
        heights.append(max(wall_top,min(z if z is not None else wall_top for z in samples)-.04))
    return heights


def entry_canopy(frame, x, low, *, width, depth, trim, roof, foundation,
                 style='shed', posts=False, lod=0):
    """A raised landing and a pitched canopy attached to the door wall."""
    from old_campus_common import bx

    a,b = x-width/2,x+width/2
    deck = low-.021
    bx(frame,a+.05,b-.05,0,depth+.028,min(-.30,deck-.15),deck,foundation,'stone','b')
    if low > .14:
        bx(frame,a+.13,b-.13,depth+.028,depth+.34,-.23,deck-.115,foundation,'stone','bd')
    # The canopy keeps its silhouette at distance.
    front = low+2.18
    ridge = front+(.37 if style=='gable' else .17)
    if posts and not lod:
        for post in (a+.13,b-.13):
            bx(frame,post-.064,post+.064,depth-.19,depth-.06,deck,front-.045,trim,'wood')
    if style == 'gable':
        bx(frame,a,b,0,depth,front-.10,front,trim,'wood','b')
        frame.poly([(a,-depth,front),(b,-depth,front),(x,-depth,ridge)],'wood',trim)
        frame.poly([(a,-depth,front),(x,-depth,ridge),(x,0,ridge),(a,0,front)],'roof_asphalt',roof)
        frame.poly([(x,-depth,ridge),(b,-depth,front),(b,0,front),(x,0,ridge)],'roof_asphalt',roof)
    else:
        frame.extrude([(-depth,front-.11),(0,ridge-.11),(0,ridge),(-depth,front)],
                      a,b,'wood',trim)
        frame.poly([(a,-depth,front+.005),(b,-depth,front+.005),
                    (b,0,ridge+.005),(a,0,ridge+.005)],'roof_asphalt',roof)
    if not lod:
        bx(frame,x+.70,x+.81,.016,.156,low+1.56,low+1.81,'#55463c','metal','b')
