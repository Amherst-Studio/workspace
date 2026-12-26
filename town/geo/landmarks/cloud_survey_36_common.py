"""Roof assembly for the two late-century hip-roof residences in Survey 36."""
from math import hypot
from pathlib import Path
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'engine'))
from roofs import TH, _Wing, _convex_parts, _emit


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
