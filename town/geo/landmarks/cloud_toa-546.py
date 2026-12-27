"""Bank barn, photovoltaic array, detached southern shed and exposed foundation.

Masses measured from USGS 3DEP. See the matching research note for
the photographed bays, assessor materials and invented returns.
"""
NAME = "south_amherst_546"
IDS = ["toa-546"]
wall = "board_batten"
facade = "#e5e4d6"
roofing = "roof_seam"
roof = "#b7c4bc"
accent = "#3d514e"

from math import radians
from mesh import Mesh


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    trim = '#f1edda'
    glass = '#32424a'
    stone = '#92897b'

    def gable(x, X, y, Y, eave, ridge, peak, cross=False, siding=wall, rear=None):
        # Work along the ridge. Cross roofs run north from the south gable.
        part = Mesh()
        if cross:
            x, X, y, Y, peak = y, Y, -X, -x, -peak
        part.box(x, X, y, Y, -1.2, .26, 'stone', stone, skip='du')
        part.extrude([(y,.26),(Y,.26),(Y,rear or eave),(peak,ridge),(y,eave)],
                     x, X, siding, facade)
        for edge, sign in [(y,-1),(Y,1)]:
            tip = edge + sign*.22
            height = rear if rear and sign == 1 else eave
            end = height - .22*(ridge-height)/abs(edge-peak)
            part.extrude([(tip,end),(peak,ridge),(peak,ridge+.13),(tip,end+.13)],
                         x-.2, X+.2, roofing, roof)
            part.box(x-.21,X+.21,tip-.025,tip+.025,end-.13,end+.05,'wood',trim)
            if not lod:
                for a in [x-.24,X+.2]:
                    part.extrude([(tip,end-.1),(peak,ridge-.1),(peak,ridge+.09),(tip,end+.09)],
                                 a,a+.04,'wood',trim)
                for a in [x,X-.14]:
                    t = edge+sign*.035
                    part.box(a,a+.14,t-.04,t+.04,.27,eave-.05,'wood',trim)
        house.add(part, yaw=radians(90 if cross else 0))

    def bay(side, line, station, z, w=.93, h=1.41, door=False, panes=2):
        # Stations increase east on long faces and north on returns.
        part = Mesh()
        a = w/2
        def board(x, X, base, top, depth, color=trim, slot='wood'):
            if lod or slot == 'glass' or depth == .041:
                part.poly([(x,-depth,base),(X,-depth,base),(X,-depth,top),(x,-depth,top)],slot,color)
            else:
                part.box(x,X,-depth,.015,base,top,slot,color,skip='b')
        board(-a,a,0,h,.041,accent if door else glass,'wood' if door else 'glass')
        for k in [-a-.095,a]:
            board(k,k+.095,0,h,.115)
        board(-a-.115,a+.115,h,h+.117,.143)
        board(-a-.13,a+.13,-.081,0,.175,stone if door else trim)
        if not lod:
            if door:
                board(-a+.12,a-.12,1.08,h-.15,.055,glass,'glass')
                for x in [-a+.12,.055]:
                    board(x,x+a-.175,.17,.91,.068,accent)
                for x in [-a+.09,a-.12,0]:
                    board(x,x+.03,1.06,h-.13,.079)
                for t in [1.05,1.49,h-.15]:
                    board(-a+.118,a-.118,t,t+.03,.084)
                board(a-.105,a-.035,.91,1.13,.09,'#ae8444','metal')
                board(a-.16,a-.05,.98,1.02,.16,'#e0bd76','metal')
                board(a+.24,a+.39,1.59,1.86,.17,'#f2d39a','lit_glass')
                for t in [1.55,1.86]:
                    board(a+.21,a+.42,t,t+.045,.2,'#353431','metal')
            else:
                board(-a+.012,a-.012,h*.5-.03,h*.5+.03,.086)
                for j in range(1,panes):
                    x = -a+w*j/panes
                    board(x-.014,x+.014,.01,h-.01,.073)
        horizontal = side in 'SN'
        house.add(part,(station,line,z) if horizontal else (line,station,z),
                  radians(dict(S=0,W=-90,E=90,N=180)[side]))

    def stair(x,y,z,width,count,turn=0):
        steps = Mesh()
        for n in range(count):
            h = z*(count-n)/count
            steps.box(-width/2,width/2,-.31*(n+1),-.31*n,-.24,h,'concrete',stone,skip='db')
            steps.box(-width/2-.02,width/2+.02,-.31*(n+1)-.025,-.31*n,h,h+.04,'stone','#b7afa3')
        house.add(steps,(x,y,0),radians(turn))

    # The long southern stem of the old T has lost its roof.
    gable(-9.16,9.95,.95,14.81,6.79,11.33,7.73)
    gable(-10.05,-4.82,-17.01,-12.03,2.36,3.56,-14.58)
    for x in (-5.58,6.16):
        box(x-.12,x+.12,-16.98,.95,-1.14,.42,'concrete','#8a887d')
    box(-4.82,6.04,-17,-16.74,-1.15,.39,'stone',stone)
    box(-5.45,6.03,-16.74,.91,-.73,-.48,'concrete','#999281')
    box(-1.17,-.85,-16.33,.62,-.52,.09,'stone',stone)
    bay('W',-10.05,-14.63,.28,.96,1.95,True)
    bay('S',-17.01,-7.61,1.02,1.23,.74)
    bay('N',-12.03,-7.08,1.12,1.25,.7)
    bay('E',-4.82,-14.52,.93,1.03,.8)
    # Array on the southeast half of the surviving roof.
    for j in range(8):
        x = 1.85+j*.99
        for k in range(5):
            y = 1.17+k*1.27
            z = 7.04+(y-.95)*.67
            house.poly([(x,y,z),(x+.95,y,z),(x+.95,y+1.22,z+.817),
                        (x,y+1.22,z+.817)],'glass','#364858')

    # Sliding carriage doors with a central seam, diagonal bracing and track.
    for side,x,d in [('W',-9.16,-1),('E',9.95,1)]:
        start = 1.74 if d<0 else .12
        mid = 7.62
        edge = x+d*.13
        for j in (-1,1):
            y = mid+j*1.11
            box(x,edge,y-1.1,y+1.1,start,start+4.24,wall,accent)
            box(edge,edge+d*.05,y-.99,y+.99,start+.19,start+.29,'wood',trim)
            box(edge,edge+d*.05,y-.99,y+.99,start+3.9,start+4,'wood',trim)
            if not lod:
                for k in (-1,1):
                    house.tube((edge+d*.06,y-k,start+.3),(edge+d*.06,y+k,start+3.89),
                               .066,n=5,color=trim)
                box(edge,edge+d*.11,mid+j*.09,mid+j*.19,start+1.11,start+1.53,'metal','#232b2f')
        box(x,x+d*.21,3.05,12.19,start+4.25,start+4.36,'metal','#424342')
        for y in (2.61,12.98):
            bay(side,x,y,start+1.22,1.35,1.6,panes=3)
        bay(side,x,mid,7.33,1.84,2.04)
        for k in range(6):
            box(x,x+d*.14,7.18,8.1,9.62+.12*k,9.69+.12*k,'wood','#53554b')
    box(-9.15,-8.89,5.35,9.86,-1.2,1.74,'stone',stone)
    box(-10.52,-9.15,5.37,9.87,-1.19,1.73,'concrete',stone)
    for side,line in [('N',14.81),('S',.95)]:
        for x in (-7.48,-4.5,-1.55,2.36,5.37,8.28):
            bay(side,line,x,3.65,1.43,1.32,panes=3)
            if x>0:
                bay(side,line,x,.74,1.17,.74)
        for x in (-8.77,9.53):
            box(x,x+.12,line-.13,line+.13,.18,6.68,'metal','#969f96')
        box(-9.12,9.89,line-.1,line+.1,3.01,3.16,'wood','#bcbeb0')
    bay('N',14.81,-2.97,.29,1.08,2.25,True)
    stair(-2.97,14.81,.14,1.34,1,180)

    m.add(house, yaw=radians(12.8))
