"""Projected roof edges for the adjoining gable and shed planes on West Street."""
from math import hypot

from cloud_north_amherst_homes_common import roof


def trimmed_plane(mesh, points, height, slot, color, fascia, lod, trim):
    """Offset exposed edges by 32 cm; keep valleys and ridges on their planes."""
    edges = []
    for index, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = hypot(dx, dy)
        nx, ny = dy/length, -dx/length
        edges.append((nx, ny, .32 if index in fascia else 0.0))

    expanded = []
    for index, (x, y) in enumerate(points):
        ax, ay, da = edges[index - 1]
        bx, by, db = edges[index]
        determinant = ax*by-bx*ay
        if abs(determinant) > 1e-6:
            x += (da*by-db*ay)/determinant
            y += (ax*db-bx*da)/determinant
        else:
            x += bx*max(da,db)
            y += by*max(da,db)
        expanded.append((x,y,height(x,y)))
    roof(mesh, expanded, color, fascia, lod, t=.15, trim=trim, slot=slot)


def ranch(record, lod, mesh, *, eave, pitch, siding, trim, shingles, elevations):
    """Build the two similar modern hip-roof ranches from their measured settings.

    Elevations are indexed by the record ring and specify physical openings as
    fractions of each edge. The roof compiler creates intersecting hip planes and
    its own soffits and fascia.
    """
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'engine'))
    from roofs import roof as compile_roof

    from cloud_north_amherst_homes_common import O, wall
    from old_campus_common import bx, face, lamp, steps

    ring = record['ring']
    compile_roof(mesh, ring, 'hip', eave, pitch, .34, color=shingles,
                 wall_color=siding, trim=trim, lod=lod)
    for index, start in enumerate(ring):
        end = ring[(index + 1) % len(ring)]
        length = hypot(end[0]-start[0], end[1]-start[1])
        openings = []
        entries = []
        for kind, fraction, width in elevations.get(index, ()):
            at = fraction*length
            if kind == 'garage':
                openings.append(O(at,width,.015,2.25,'garage',trim=trim,leaf='#c9c7b9'))
            elif kind == 'door':
                openings.append(O(at,width,.27,2.43,'door',trim=trim,leaf='#404c48',transom=.22))
                entries.append(at)
            elif kind == 'patio':
                openings.append(O(at,width,.16,2.24,'french',trim=trim,leaf=trim,lights=2))
            else:
                sill = 1.32 if kind == 'short' else 1.01
                head = 2.23 if kind == 'short' else 2.30
                openings.append(O(at,width,sill,head,cols=2,rows=2,
                                  lights=2 if width > 1.6 else 1,trim=trim))
        wall(mesh,start,end,-.60,eave,siding,openings,lod,
             corners=(True,True),trim=trim)
        if not lod and entries:
            def entrance(frame, span):
                for at in entries:
                    steps(frame,at-.71,at+.71,.27)
                    lamp(frame,at+.78,2.05)
                    bx(frame,at-.75,at+.75,0,.36,2.48,2.59,trim,'wood')

            face(mesh,start,end,entrance)
