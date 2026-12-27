"""High bank Cape with cedar street face and long downhill service wing.

Masses measured from USGS 3DEP. See the matching research note for
the photographed bays, assessor materials and invented returns.
"""
NAME = "south_amherst_516"
IDS = ["toa-516"]
wall = "clapboard"
facade = "#dfdece"
roofing = "roof_asphalt"
roof = "#897c70"
accent = "#6f4028"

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

    gable(-12.48,-2.14,-7.35,5.58,4.92,8.37,-7.34,True)
    # Cedar street face over the tall fieldstone base.
    box(-12.51,-12.47,-7.27,5.5,.24,1.92,'stone','#766959')
    box(-12.52,-12.46,-7.23,5.46,1.92,4.91,'wall_shingle','#b46a4e')
    stack(-7.39,-.46,9.01)
    for y in (-5.22,-3.42,1.55,3.37):
        bay('W',-12.52,y,2.66,.88,1.48,panes=3)
    bay('W',-12.52,-.95,1.99,1.03,2.12,True)
    box(-12.59,-12.52,-1.72,-.18,4.23,4.42,'wood',trim)
    box(-13.23,-12.52,-1.77,-.13,-.45,1.98,'stone',stone)
    for j in range(3):
        box(-13.54-j*.31,-13.23-j*.31,-1.73,-.17,-.34,1.82-j*.16,'stone',stone)
    for y in (-5.22,-3.42,1.55,3.37):
        bay('W',-12.51,y,.6,.68,.44)
    for x in (-10.2,-4.27):
        bay('N',5.58,x,2.51)
    for x in (-8.62,-6.09):
        bay('N',5.58,x,5.11,.84,1.25)
        bay('S',-7.35,x,5.24,.84,1.25)
    bay('S',-7.35,-4.21,2.4)
    box(-10.6,-7.55,-8.67,-7.35,-1.2,4.58,wall,facade)
    house.extrude([(-8.86,4.57),(-7.32,5.27),(-7.32,5.4),(-8.86,4.7)],-10.76,-7.4,roofing,roof)
    bay('S',-8.67,-9.12,2.62,1.46,1.26)

    # Ell at right angles to the Cape. Narrow break at the garage.
    gable(-4.8,9.12,-1.7,5.55,4.88,6.99,1.96)
    gable(9.12,16.24,-2.39,5.57,4.11,6.78,1.94,rear=4.64)
    box(-2.14,.58,-7.29,-1.65,-1.2,4.49,wall,facade)
    house.extrude([(-7.42,4.52),(-1.59,4.74),(-1.59,4.87),(-7.42,4.65)],-2.48,.64,roofing,roof)
    for y in (-5.9,-3.85):
        bay('E',.58,y,1.63)
    bay('S',-7.29,-.81,.77,.99,2.09,True)
    stair(-.81,-7.29,.64,1.56,4)
    for x in (-.43,1.86,4.29,7.62,10.4,14.26):
        bay('N',5.55 if x<9 else 5.57,x,1.45,1.08,1.65)
    for x in (2.42,4.31,7.25):
        bay('S',-1.7,x,1.26)
    # Open link porch and the paneled double garage beyond it.
    box(.62,5.16,-3.6,-1.71,.35,.55,'wood','#97765a')
    for x in (.81,2.94,5):
        box(x-.08,x+.08,-3.51,-3.35,-1.2,4.38,'wood',trim)
    house.extrude([(-3.76,4.31),(-1.55,4.8),(-1.55,4.92),(-3.76,4.43)],.6,5.25,roofing,roof)
    rail(.83,3,-3.41,.55)
    for x in (10.87,14.36):
        box(x-1.44,x+1.44,-2.47,-2.37,.07,2.66,'wood',trim)
        for j in range(4):
            k=x-1.31+.66*j
            box(k,k+.59,-2.5,-2.47,1.89,2.32,'glass',glass)
            for z in (.19,.75,1.31):
                box(k,k+.59,-2.51,-2.47,z,z+.47,'wood','#bcb5a6')
    bay('E',16.24,1.35,.49,.97,2.11,True)
    bay('E',16.24,3.78,1.24)
    bay('E',16.24,1.93,4.14,.89,1.22)
    box(16.24,17.36,.31,2.4,-1.16,.48,'concrete',stone)

    m.add(house, yaw=radians(14.26))
