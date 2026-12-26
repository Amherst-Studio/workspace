"""Three flat-roof wings of a hillside ranch, Amherst.

MEASURED: Three roof elevations in the assigned scan, with heights relative
to the model datum. The 2025 MassGIS aerial shows white roofs at the same
footprint, a west drive and a roof fixture on the southern wing.
INFERRED: The west-facing drive serves the entrance. Siding, door and
window arrangements and the rear service wall are unproven.
"""
import os
import sys

from shapely import Polygon, constrained_delaunay_triangles, orient_polygons

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, lamp, wall

NAME = 'cloud_survey_08_toa_16005'
IDS = ['toa-16005']
GRADES = (-1.25,-1.33,-1.66,-2.29,-1.02,-1.10,-.86,-.49,.20,
          -.46,-1.15,-1.17,-1.21,-1.22,-1.32,-1.46,-1.32)
HEIGHT = (3.07,2.24,2.24,2.24,2.24,3.07,4.13,4.13,4.13,
          4.13,3.07,3.07,3.07,3.07,3.07,3.07,3.07)
MEMBRANE = '#edf0ed'
CAP = '#dde1de'
SIDING = '#a9a99e'
FOUNDATION = '#92918a'
WINDOWS = {
    0: ((.34,1.42,.30,1.12),), 2: ((.25,1.30,-.24,1.08),(.72,1.64,-.22,1.06)),
    3: ((.29,1.52,-.1,1.14),(.70,1.52,-.1,1.14)),
    4: ((.62,1.43,.20,1.09),), 7: ((.30,1.32,1.19,1.04),(.74,1.09,1.19,1.04)),
    8: ((.69,1.68,1.02,1.27),), 9: ((.46,2.96,.86,1.38),),
    13: ((.30,1.47,.01,1.35),(.74,1.93,.03,1.27)),
    14: ((.51,2.14,.05,1.33),), 15: ((.21,1.10,-.15,1.10),(.68,1.57,-.1,1.12)),
}
DOORS = {2: (.46,-1.55), 8: (.26,.19), 10: (.46,-1.02)}


def build(b, lod, m, pieces):
    ring = b['ring']
    count = len(ring)
    for ids, z in (
        ((1,2,3,4,5), 2.24), ((6,7,8,9,10), 4.13),
        ((0,1,5,6,10,11,12,13,14,15,16), 3.07),
    ):
        roof = Polygon([ring[i] for i in ids])
        for tri in constrained_delaunay_triangles(roof).geoms:
            corners = orient_polygons(tri).exterior.coords[:-1]
            m.poly([(*p,z) for p in corners], 'roof_membrane', MEMBRANE)
    for i,j,z0,z1 in ((1,5,2.24,3.07),(10,6,3.07,4.13)):
        a,c = ring[i],ring[j]
        m.poly([(*a,z0),(*c,z0),(*c,z1),(*a,z1)],'metal_panel',SIDING)
    for i,a in enumerate(ring):
        j = (i+1)%count
        c = ring[j]
        z = HEIGHT[i]
        g0,g1 = GRADES[i],GRADES[j]
        base = max(g0,g1)+.08

        def facade(f, length):
            details = [W(x*length,width,sill,sill+tall,depth=.14,head=None,
                         frame=CAP,glass='#535d59',bars=(1,0))
                       for x,width,sill,tall in WINDOWS.get(i,())]
            if i in DOORS:
                frac,sill = DOORS[i]
                x = frac*length
                details.append(W(x,1.04,sill,sill+2.1,door=True,depth=.13,
                                 frame=CAP,leaf='#777f77',head=None))
                if not lod:
                    local = g0+(g1-g0)*frac
                    if sill > local+.06:
                        bx(f,x-.63,x+.63,0,.4,local-.10,sill,FOUNDATION,'concrete','b')
                    lamp(f,x+.76,min(z-.27,sill+2.28))
            wall(f,length,base,z,SIDING,details,lod,'clapboard')
            f.poly([(0,0,g0-.22),(length,0,g1-.22),
                    (length,0,base),(0,0,base)],'concrete',FOUNDATION)
            if not lod:
                bx(f,0,length,0,.045,z-.12,z,CAP,'metal','b')

        face(m,a,c,facade)
    # Rectangular roof fixture visible on the southern wing.
    m.box(-1.13,.13,-12.50,-11.25,3.07,3.53,'metal_panel','#7a7e76','d')
