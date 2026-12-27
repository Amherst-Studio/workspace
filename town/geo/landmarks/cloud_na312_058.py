"""MEASURED staggered ridges, lower side slopes and steep grade in 3DEP.
FOUND brown roof in MassGIS 2025 (see research). INFERRED hillside dwelling.
MADE UP cedar, walkout doors, lights and window divisions.
"""
import math
import os
import shapely as sh
from kit import module
from mesh import Mesh

joinery = module(os.path.join(os.path.dirname(__file__), "cloud_na312_066.py"))
gable, valley, half = joinery.gable, joinery.valley, joinery.half

NAME = "leverett_wooded_slope"
IDS = ["na312-058"]


def build(b,lod,m,pieces):
    shift = (-.322,-.72)
    p,mat = joinery.frame(b,-43.55,shift)
    main = p.intersection(sh.box(-3.93,-9.5,4.5,10))
    east = p.intersection(half(1,0,-4.5))
    west = p.intersection(half(-1,0,-3.93))
    # Rear shed meets the steeper face part way down the pitch.
    center = gable(main,(.046,.574,9.32),(-.085,-.977,8.04))
    faces = valley(center,gable(main.intersection(half(0,1,.15)),(-.031,-.344,7.02)))
    end = gable(east,(.06,.58,7.94),(-.08,-.99,8.02))
    faces += valley(end,gable(east.intersection(half(0,1,0)),(-.025,-.15,5.24)))
    wing = west.intersection(half(0,1,-.13))
    faces += gable(wing,(.093,.949,3.97),(-.086,-.935,9.29))
    faces += gable(west.difference(wing),(.25,-.02,5.42))
    garage = gable(p.intersection(sh.box(-8,-15,1.8,-4.3)),(.05,.57,11.51),(-.09,-.95,-.24))
    faces = valley(faces,garage)
    joinery.roof(m,faces,mat,shift,'roof_asphalt','#7d6358','wall_shingle','#8b7966',3.01)
    def light(*xs):
        return [(x,1.19,.56,1.34,'light') for x in xs]
    bays = {0:light(1.45,4.2),1:light(1.24,3.08),2:light(3,6.4,9.7),
            3:[(2.2,2.89,0,2.2,'slide'),(5.78,2.89,0,2.2,'slide')],
            4:light(2.46),5:light(1.45),6:[(1.6,1,0,2.08,'door')],
            7:[(1.6,1.4,1.1,1.17,'pair'),(4.6,1.55,.2,1.58,'pair')],
            8:[(x,2.25,.48,1.85,'pair') for x in (2,5.6,9.3)],
            9:light(1.4,4.23),10:light(1.16),11:light(1.67,4.95,8.13),
            12:light(1.56),13:light(1.45,4.35)}
    for i in range(14):
        joinery.elevation(m,b,i,lod,'wall_shingle','#8b7966','#d8c7a6','#5d483b',
                          bays[i],3.01,.90 if i in (0,1,2,4,5,6,10,11,12,13) else (-1.0 if i in (3,8) else .52))
    if lod:
        return
    # High lights over the downhill bays.
    for index,xs in ((3,(2.2,5.78)),(8,(2,5.6,9.3))):
        a,c = b['ring'][index:index+2]
        sash = Mesh()
        for x in xs:
            sash.box(x-.61,x+.61,-.058,0,1.84,2.91,'glass','#394c53')
            for u in (x-.63,x,x+.63):
                sash.box(u-.035,u+.035,-.13,-.06,1.82,2.93,'wood','#cebd9e')
            for z in (1.8,2.38,2.95):
                sash.box(x-.69,x+.69,-.16,-.065,z-.03,z+.03,'wood','#d8c7a6')
        m.add(sash,(*a,0),math.atan2(c[1]-a[1],c[0]-a[0]))
