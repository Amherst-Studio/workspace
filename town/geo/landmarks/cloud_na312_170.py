"""east field solar barn, Whately.
MEASURED spring 2024 USGS ridge, slopes and aligned MassGIS roofprint.
FOUND roof divisions and track layout in MassGIS 2025 (links in research).
INFERRED curing barn. MADE UP siding, hardware, doors, lamps and vent spacing.
"""
import math
from mesh import Mesh

NAME = "east_field_solar_barn"
IDS = ["na312-170"]
span, depth, angle = 27.97, 4.973, .09983
ridge, pitch = 8.55, .675
boards, tin, TRIM = '#76604c', '#9b9d98', '#c2bba4'
banks = [(-27.48,-20.6),(-20.02,-5.5),(-4.9,9.55),(10.25,26.7)]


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
        wall.box(left-.07,right+.07,-.48,.04,z-.12,z,'concrete','#96938a')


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

    # Separate banks on the sunny rake. Leave the bright service strips open.
    for left,right in banks:
        for lo,hi in [(-depth+.14,-2.61),(-2.55,-.24)]:
            def edge(y):
                return ridge + pitch*y + .085
            barn.poly([(left,lo,edge(lo)),(right,lo,edge(lo)),
                       (right,hi,edge(hi)),(left,hi,edge(hi))],'glass','#263441')
            if not lod:
                count = round((right-left)/1.05)
                for i in range(count+1):
                    x=left+(right-left)*i/count
                    barn.poly([(x-.012,lo,edge(lo)+.01),(x+.012,lo,edge(lo)+.01),
                               (x+.012,hi,edge(hi)+.01),(x-.012,hi,edge(hi)+.01)],
                              'metal','#93999b')

    slider(west,0,4.1,.12,4.3,'#644938',lod)
    slider(east,.35,3.7,-.14,4.15,'#654d3b',lod)
    slider(south,-7.6,3.45,.1,3.58,'#694d39',lod)
    vent(west,0,5.63,1.08,1.37,lod)
    vent(east,0,5.66,1.06,1.34,lod)
    for wall, centres in [(south,[-25,-19,-13,-2,4,10,16,22,26]),
                          (north,[-25,-20,-15,-10,-5,0,5,10,15,20,25])]:
        for x in centres:
            wall.box(x-.23,x+.23,-.066,-.01,.52,4.62,'wood','#594938')
            if not lod:
                wall.box(x-.18,x+.21,-.113,-.06,.55,4.59,'wood','#806950')
                for z in [.92,3.97]:
                    wall.box(x-.22,x+.08,-.14,-.108,z,z+.072,'metal','#393836')
        wall.box(-span,span,-.14,-.01,eave-.19,eave-.12,'wood',TRIM)
    if not lod:
        south.box(-5.55,-5.29,-.16,-.01,1.45,1.86,'metal','#92958d')
        south.box(-5.51,-5.33,-.2,-.15,1.53,1.72,'glass','#414f50')
        for w in (west,south):
            w.box(-.14,.14,-.26,-.02,4.63,4.76,'metal','#494844')
            w.box(-.1,.1,-.23,-.08,4.51,4.63,'lit_glass','#f0dfab')

    for face,at,yaw in [(south,(0,-depth,0),0),(north,(0,depth,0),math.pi),
                        (west,(-span,0,0),-math.pi/2),(east,(span,0,0),math.pi/2)]:
        barn.add(face,at,yaw)
    m.add(barn,yaw=angle)
