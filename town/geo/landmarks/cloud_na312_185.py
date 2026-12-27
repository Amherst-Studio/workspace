"""woodlot barn, Whately.
MEASURED spring 2024 USGS ridge, slopes and aligned MassGIS roofprint.
FOUND roof divisions and track layout in MassGIS 2025 (links in research).
INFERRED curing barn. MADE UP siding, hardware, doors, lamps and vent spacing.
"""
import math
from mesh import Mesh

NAME = "woodlot_barn"
IDS = ["na312-185"]
span, depth, angle = 16.42, 5.03, .10113
ridge, pitch = 8.31, .618
boards, tin, TRIM = '#827568', '#c1bcae', '#b8ad98'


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
    barn = Mesh()
    eave = ridge - pitch * depth
    barn.box(-span, span, -depth, depth, -1.2, .19, 'concrete', '#838077', skip='u')
    barn.box(-span, span, -depth, depth, .19, eave, 'board_batten', boards, skip='du')
    barn.extrude([(-depth,eave),(0,ridge),(depth,eave)],-span,span,'board_batten',boards)
    for a,c in [(-depth-.22,0),(0,depth+.22)]:
        za,zc = ridge-pitch*abs(a),ridge-pitch*abs(c)
        barn.extrude([(a,za-.08),(c,zc-.08),(c,zc+.015),(a,za+.015)],
                     -span-.17,span+.17,'roof_seam',tin)
    barn.box(-span-.19,span+.19,-.09,.09,ridge-.05,ridge+.06,'metal',TRIM)
    south, north, west, east = Mesh(), Mesh(), Mesh(), Mesh()

    # Lighter replacement sheets at the east end of both pitches.
    for sign in (-1,1):
        a,c = sorted([sign*.1,sign*(depth+.19)])
        def h(y):
            return ridge-pitch*abs(y)+.03
        barn.poly([(7.52,a,h(a)),(span+.16,a,h(a)),(span+.16,c,h(c)),(7.52,c,h(c))],
                  'roof_seam','#e2ded2')
    slider(west,0,4.48,.015,4.435,'#645849',lod)
    slider(south,-10.7,3.2,.12,3.71,'#716052',lod)
    vent(west,0,5.6,1.48,1.06,lod)
    vent(east,0,5.56,.95,1.31,lod)
    for w, xs in [(south,[-14.6,-6,-2,2,6,10,14]),(north,[-14,-10,-6,-2,2,6,10,14])]:
        for x in xs:
            w.box(x-.35,x+.35,-.06,-.01,.62,4.74,'wood','#5e5449')
            if not lod:
                w.box(x-.34,x+.24,-.126,-.06,.64,4.73,'board_batten','#92816b')
                for z in (1,3.97):
                    w.box(x-.31,x+.19,-.155,-.12,z,z+.085,'metal','#45403b')
    for x in [-3.4,3.4]:
        vent(east,x,1.5,.88,1.15,lod)
    if not lod:
        west.box(-.22,.22,-.36,-.02,4.86,5,'metal','#504b41')
        west.box(-.13,.13,-.31,-.08,4.72,4.86,'lit_glass','#e0d3ad')

    for face,at,yaw in [(south,(0,-depth,0),0),(north,(0,depth,0),math.pi),
                        (west,(-span,0,0),-math.pi/2),(east,(span,0,0),math.pi/2)]:
        barn.add(face,at,yaw)
    m.add(barn,yaw=angle)
