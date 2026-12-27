"""south lane solar barn, Whately.
MEASURED spring 2024 USGS ridge, slopes and aligned MassGIS roofprint.
FOUND roof divisions and track layout in MassGIS 2025 (links in research).
INFERRED curing barn. MADE UP siding, hardware, doors, lamps and vent spacing.
"""
import math
from mesh import Mesh

NAME = "south_lane_solar_barn"
IDS = ["na312-172"]
span, depth, angle = 30.31, 5.04, -.16844
ridge, pitch = 7.98, .637
boards, tin, TRIM = '#82564a', '#929893', '#c8c4b6'
banks = [(-28.45,-15.25),(-14.48,-.63),(.1,13.69),(14.4,27.84)]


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

    slider(west,-.3,4.65,.18,3.9,'#69453a',lod)
    slider(north,18.8,4.5,.22,3.75,'#734639',lod)
    slider(north,-15,3.9,.1,3.68,'#74483f',lod)
    for w in (west,east):
        vent(w,-.55,5.26,.78,1.04,lod)
        vent(w,.55,5.26,.78,1.04,lod)
    for w, xs in [(south,range(-27,30,6)),(north,[-27,-21,-9,-3,3,9,14,25])]:
        for x in xs:
            for dx in (-.39,.39):
                w.box(x+dx-.28,x+dx+.28,-.078,-.02,.7,4.07,'wood','#72493e')
                if not lod:
                    for z in [1.05,3.67]:
                        w.box(x+dx-.25,x+dx+.25,-.116,-.07,z,z+.095,'wood','#a4765d')
        w.box(-span,span,-.12,-.02,4.38,4.53,'wood','#9b7861')
    if not lod:
        for x in [-17.34,16.16]:
            north.box(x-.12,x+.12,-.22,-.02,2.36,2.55,'metal','#414341')
            north.box(x-.085,x+.085,-.2,-.05,2.26,2.36,'lit_glass','#eddda7')
        east.box(-1.2,-.32,-.2,-.02,1,2.06,'metal','#878c87')
        east.tube((-.65,-.115,-.18),(-.65,-.115,1),.045,slot='metal',color=TRIM)

    for face,at,yaw in [(south,(0,-depth,0),0),(north,(0,depth,0),math.pi),
                        (west,(-span,0,0),-math.pi/2),(east,(span,0,0),math.pi/2)]:
        barn.add(face,at,yaw)
    m.add(barn,yaw=angle)
