"""Two staggered red metal roofs with a low enclosed entry and collector bank.

Masses measured from USGS 3DEP. See the matching research note for
the photographed bays, assessor materials and invented returns.
"""
NAME = "south_amherst_538"
IDS = ["toa-538"]
wall = "clapboard"
facade = "#d0c7a7"
roofing = "roof_seam"
roof = "#9a4536"
accent = "#984437"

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

    def stair(x,y,z,width,count,turn=0):
        steps = Mesh()
        for n in range(count):
            h = z*(count-n)/count
            steps.box(-width/2,width/2,-.31*(n+1),-.31*n,-.24,h,'concrete',stone,skip='db')
            steps.box(-width/2-.02,width/2+.02,-.31*(n+1)-.025,-.31*n,h,h+.04,'stone','#b7afa3')
        house.add(steps,(x,y,0),radians(turn))

    gable(-9.59,-.12,-1.93,5.65,3.12,6.85,1.87)
    gable(-.18,10.76,-4.31,2.79,3.11,6.62,-.79)
    # Low, slightly pitched enclosed return under the uphill eave.
    box(-5.87,-.16,-5.56,-1.91,-1.2,2.46,wall,'#d5ceb4')
    house.extrude([(-5.77,2.48),(-1.82,3.01),(-1.82,3.13),(-5.77,2.6)],-6,-.08,roofing,roof)
    for x in (-4.66,-3.31):
        bay('S',-5.56,x,1.12,1,1.13,panes=1)
    bay('S',-5.56,-1.51,.42,.95,1.98,True)
    stair(-1.51,-5.56,.29,1.62,2)
    bay('W',-5.87,-3.82,1.23,1.34,1.01)
    bay('S',-1.93,-7.81,1.48,1.69,1.14)
    # Three glazed collectors on the left roof, parallel to the pitch.
    for x in (-8.82,-7.49,-6.16):
        house.extrude([(-1.17,4.07),(.62,5.83),(.62,5.96),(-1.17,4.2)],x,x+1.3,'metal','#343b3f')
        house.poly([(x+.06,-1.13,4.26),(x+1.24,-1.13,4.26),
                    (x+1.24,.57,5.93),(x+.06,.57,5.93)],'glass','#637886')
    for x in (1.07,3.31,7.66,9.67):
        bay('S',-4.31,x,.92,.98,1.65,panes=1)
    bay('S',-4.31,5.55,.32,.99,2.08,True)
    stair(5.55,-4.31,.19,1.67,2)
    box(4.73,6.36,-4.54,-4.32,2.54,2.72,'wood',trim)
    for y in (-.32,3.91):
        bay('W',-9.59,y,1.45,.86,1.41)
    bay('W',-9.59,1.88,3.92,1.13,1.28)
    for y in (-2.47,1.17):
        bay('E',10.76,y,.95,1.01,1.34,panes=3)
    for y in (-1.48,-.11):
        bay('E',10.76,y,3.72,.88,1.24)
    for x in (-8.26,-5.87,-2.66):
        bay('N',5.65,x,1.39,1.01,1.17)
    for x in (1.49,3.19,8.93):
        bay('N',2.79,x,1.12,1.03,1.14)
    bay('N',2.79,6.2,.37,.93,2.11,True)
    stair(6.2,2.79,.24,1.35,2,180)
    for x,y in [(-9.21,5.73),(10.5,2.87)]:
        box(x,x+.09,y-.06,y+.06,.07,3.07,'metal','#b6b09c')
    box(4.43,4.89,2.79,2.95,1.16,1.71,'metal','#99968b')

    m.add(house, yaw=radians(12.35))
