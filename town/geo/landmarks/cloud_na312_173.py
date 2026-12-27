"""Whately road bend farm complex.
MEASURED USGS 2024 three roof bodies with a fourth shallow north pitch.
FOUND MassGIS 2025 rusty east gable between two bright additions and road.
INFERRED agricultural use. MADE UP openings, cladding and fittings.
See the research note for sources.
"""
from mesh import Mesh
from math import pi

NAME = 'road_bend_barn'
IDS = ['na312-173']
TRIM = '#d3c9ac'
red, cream = '#874b3c', '#b2aca0'
rust, zinc = '#835649', '#dad8cc'

def slider(wall, x, width, z, height, paint, lod):
    """Top hung plank doors and a galvanized track."""
    left, right = x-width/2, x+width/2
    wall.box(left, right, -.09, -.01, z, z+height, 'wood', '#322f29')
    for a,b in [(left,x-.018),(x+.018,right)]:
        wall.box(a,b,-.15,-.085,z+.035,z+height,'board_batten',paint)
        if not lod:
            for t in [a,b-.085]:
                wall.box(t,t+.085,-.19,-.148,z+.04,z+height,'wood',TRIM)
            for h in [z+.045,z+height-.11]:
                wall.box(a+.085,b-.085,-.19,-.148,h,h+.085,'wood',TRIM)
    wall.box(left-.3,right+.3,-.23,-.01,z+height,z+height+.11,'metal',TRIM)
    if not lod:
        for t in [x-.14,x+.14]:
            wall.box(t-.02,t+.02,-.24,-.14,z+.94,z+1.19,'metal','#303435')
        wall.box(left-.07,right+.07,-.48,.04,-.88,z,'concrete','#96938a')


def vent(w, x, z, width, height, lod):
    w.box(x-width/2,x+width/2,-.045,-.01,z,z+height,'metal','#343938')
    if not lod:
        for j in range(int(height/.095)):
            h=z+j*.095
            w.box(x-width/2,x+width/2,-.098,-.04,h,h+.04,'metal',TRIM)


def build(b, lod, m, pieces):
    hall = Mesh()

    def run(x0, x1, section, paint, roof, ends):
        # Profile walks north. Keep internal divisions open at the junctions.
        for (y,z),(v,h) in zip(section,section[1:]):
            hall.poly([(x0,y,z),(x1,y,z),(x1,v,h),(x0,v,h)],'roof_seam',roof)
        for sign, (y,z) in [(-1,section[0]),(1,section[-1])]:
            if x0 == -18.24 or (sign < 0 and x0 in (-7.619, 2.782)):
                continue
            pts=[(x0,y,-1.2),(x1,y,-1.2),(x1,y,z),(x0,y,z)]
            hall.poly(pts if sign<0 else pts[::-1],'board_batten',paint)
        for x,side in [(x0,'w'),(x1,'e')]:
            if side in ends:
                path=[(x,section[0][0],-1.2),(x,section[-1][0],-1.2)]
                path.extend((x,y,z) for y,z in reversed(section))
                hall.poly(path if side=='e' else path[::-1],'board_batten',paint)

    # Bright rear shed and higher cross wing wrap the older gable.
    run(-30.67,-18.24,[(-3.145,6.37),(11.956,5.89)],cream,zinc,'w')
    run(-18.24,-7.619,[(-3.145,6.37),(11.956,5.89)],cream,zinc,'e')
    hall.poly([(-18.24,11.956,-1.2),(-18.24,11.956,5.89),
               (-7.619,11.956,5.89),(-7.619,11.956,-1.2)],'board_batten',cream)
    run(-18.24,11.98,[(-15.285,7.41),(-3.145,8.01)],cream,zinc,'we')
    hall.poly([(-18.24,-15.285,-1.2),(11.98,-15.285,-1.2),
               (11.98,-15.285,7.41),(-18.24,-15.285,7.41)],'board_batten',cream)
    # Raised seam between white roofs and shallow continuation into the gable.
    hall.poly([(-7.619,-3.145,6.37),(-18.24,-3.145,6.37),
               (-18.24,-3.145,8.01),(-7.619,-3.145,8.01)],'metal_panel',cream)
    run(-7.619,2.782,[(-3.145,8.01),(2.04,8.26),(3.22,8.98),
                       (10.8,4.13),(12.91,3.31)],red,rust,'w')
    run(2.782,11.98,[(-3.145,8.01),(2.04,8.26),(3.22,8.98),
                      (9.96,4.61),(13.934,3.79)],red,rust,'')
    run(11.98,28.744,[(-3.312,4.79),(3.22,8.98),(9.96,4.61),
                       (13.934,3.79)],red,rust,'e')
    hall.poly([(11.98,-3.145,4.89),(11.98,2.04,8.26),
               (11.98,-3.145,8.01)],'metal_panel',cream)
    hall.poly([(2.782,13.934,-1.2),(2.782,12.91,-1.2),(2.782,12.91,4),
               (2.782,13.934,3.79)],'board_batten',red)
    hall.poly([(2.782,12.91,3.31),(2.782,10.8,4.13),(2.782,9.96,4.61),
               (2.782,12.91,4)],'board_batten',red)
    hall.box(-7.67,28.8,3.13,3.31,8.93,9.04,'metal','#774c43')
    south, road, west, yard = Mesh(), Mesh(), Mesh(), Mesh()
    slider(road,3.25,4.9,-.18,4.51,'#733b33',lod)
    vent(road,3.25,6.33,1.34,1.05,lod)
    slider(west,0,4.8,.18,4.46,'#8e877a',lod)
    slider(yard,17,3.7,.08,3.81,'#783c32',lod)
    slider(south,6.35,4.58,-.13,4.86,'#938e80',lod)
    for x in [-15,-9,-3,2]:
        vent(south,x,5.62,2,.8,lod)
    for y in [-1.6,8,11.3]:
        vent(road,y,1.52,1.16,1.18,lod)
    if not lod:
        for x in [-17.9,-12,-6,0,3.54,9.12,11.7]:
            south.box(x-.064,x+.064,-.12,-.01,.03,7.36,'metal',TRIM)
        for w,x,z in [(south,3.7,3),(road,.44,2.4),(yard,19.35,2.55)]:
            w.box(x-.19,x+.19,-.28,-.01,z,z+.13,'metal','#454443')
            w.box(x-.14,x+.14,-.21,-.04,z-.09,z,'lit_glass','#ead9ae')
        for x in (3.08,9,15,21,28.35):
            hall.box(x-.11,x+.11,13.92,14.09,-.12,3.79,'wood','#744132')
        hall.box(3,28.76,13.91,14.1,3.68,3.83,'metal','#664339')
        for x in (-28,-21,-15,-10):
            hall.box(x-.63,x+.63,11.94,12.08,2.6,3.45,'metal','#625c53')
    hall.add(south,(0,-15.285,0))
    hall.add(road,(28.744,0,0),pi/2)
    hall.add(west,(-30.67,4,0),-pi/2)
    hall.add(yard,(0,-3.312,0))
    m.add(hall,yaw=-.17627)
