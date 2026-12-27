"""Shingle Cape with a glassed west sunroom and southern shed dormer.

Masses measured from USGS 3DEP. See the matching research note for
the photographed bays, assessor materials and invented returns.
"""
NAME = "south_amherst_564"
IDS = ["toa-564"]
wall = "wall_shingle"
facade = "#884718"
roofing = "roof_asphalt"
roof = "#77736a"
accent = "#4b4836"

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
        base = .28 if cross else .26
        part.box(x, X, y, Y, -1.2, base, 'stone', stone, skip='du')
        part.extrude([(y,base),(Y,base),(Y,rear or eave),(peak,ridge),(y,eave)],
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
                    part.box(a,a+.14,t-.04,t+.04,.27,height-.05,'wood',trim)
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

    def stack(x,y,top):
        box(x-.35,x+.35,y-.31,y+.31,top-2.6,top,'brick','#955f48')
        box(x-.4,x+.4,y-.36,y+.36,top,top+.12,'brick','#805141')
        box(x-.19,x+.19,y-.17,y+.17,top+.12,top+.3,'stone','#9e7860')

    def stair(x,y,z,width,count,turn=0):
        steps = Mesh()
        for n in range(count):
            h = z*(count-n)/count
            steps.box(-width/2,width/2,-.31*(n+1),-.31*n,-.24,h,'concrete',stone,skip='db')
            steps.box(-width/2-.02,width/2+.02,-.31*(n+1)-.025,-.31*n,h,h+.04,'stone','#b7afa3')
        house.add(steps,(x,y,0),radians(turn))

    def rail(x,X,y,z):
        box(x,X,y-.06,y+.06,z+.8,z+.88,'wood',trim)
        box(x,X,y-.035,y+.035,z+.11,z+.17,'wood',trim)
        if not lod:
            for j in range(1,int((X-x)/.13)):
                k = x+.13*j
                box(k-.019,k+.019,y-.02,y+.02,z+.17,z+.8,'wood',trim)

    gable(-4.8,6.88,-4.05,4.38,4.48,7.15,.27,rear=5.9)
    stack(2.45,.45,8.02)

    # Broad enclosed porch. Dark skirt continues round the white sash band.
    box(-7.68,-4.8,-3,3.37,-1.2,.64,'stone',stone)
    box(-7.68,-4.8,-3,3.37,.64,1.46,wall,facade)
    box(-7.68,-4.8,-3,3.37,1.46,3.54,'clapboard','#e2ddc8')
    box(-7.88,-4.7,-3.2,3.57,3.54,3.76,'wood',trim)
    house.extrude([(-3.22,3.76),(.16,3.97),(3.6,3.76)],-7.91,-4.74,'roof_membrane','#73736a')
    for y in (-1.91,.16,2.24):
        bay('W',-7.68,y,1.67,1.07,1.48,panes=1)
    for side,y in [('S',-3),('N',3.37)]:
        bay(side,y,-6.36,1.68,1.05,1.44,panes=1)
    for y in (-.46,.66):
        bay('W',-4.8,y,4.05,.77,1.39,panes=1)
    # South cheek and paired casements on the dormer.
    house.extrude([(-3.72,4.48),(-3.72,5.91),(-.58,6.52)],-1.96,1.44,wall,facade)
    house.extrude([(-3.91,5.88),(-.49,6.52),(-.49,6.65),(-3.91,6.01)],-2.1,1.59,roofing,roof)
    for x in (-.85,.32):
        bay('S',-3.72,x,4.87,.81,.9)
    for x in (-2.89,-1.56):
        bay('S',-4.05,x,1.36,.94,1.69)
    box(.62,5.26,-5.12,-4,-1.2,3.42,wall,'#a46a41')
    house.extrude([(-5.34,3.38),(-3.8,3.94),(-3.8,4.1),(-5.34,3.54)],.41,5.47,roofing,roof)
    bay('S',-5.12,1.79,1.44,.91,1.39)
    bay('S',-5.12,3.62,.86,.96,2.12,True)
    box(2.63,4.66,-6.02,-5.12,-.15,.85,'wood','#a37c54')
    stair(3.62,-6.02,.64,1.52,4)
    for x in (2.91,4.33):
        box(x-.044,x+.044,-7.25,-7.16,-.19,1.02,"wood",trim)
        box(x-.05,x+.05,-6,-5.9,.85,1.8,'wood',trim)
        house.tube((x,-5.96,1.79),(x,-7.27,.98),.048,color=trim)
    for x in (-3.32,-.63,2.48,5.36):
        bay('N',4.38,x,1.17)
        bay('N',4.38,x,4.01,.88,1.23)
    for y in (-2.43,2.8):
        bay('E',6.88,y,1.12)
    bay('E',6.88,.64,.72,.97,2.09,True)
    bay('E',6.88,.07,4.15,1.4,1.41)
    box(6.88,9.62,-.71,4.34,.47,.71,'wood','#ac835e')
    for y in (-.55,4.16):
        rail(7.04,9.46,y,.71)
        for x in (7.16,9.33):
            box(x-.07,x+.07,y-.07,y+.07,-1.2,1.67,'wood',trim)

    m.add(house, yaw=radians(14.45))
