"""Slate duplex with two galleries flanking a pediment, uphill wrap and service ell.

Masses measured from USGS 3DEP. See the matching research note for
the photographed bays, assessor materials and invented returns.
"""
NAME = "south_amherst_550"
IDS = ["toa-550"]
wall = "clapboard"
facade = "#f2f0df"
roofing = "roof_slate"
roof = "#827e7c"
accent = "#43594e"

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

    gable(-10.48,-.68,-4.34,3.77,7.06,9.91,-.31)
    gable(-6.10,-.76,-5.87,5.06,6.97,8.94,-3.36,True)
    gable(-.72,5.72,-2.31,3.73,5.51,8.29,.54,rear=6.62)
    gable(5.72,12.99,-2.4,3.78,3.43,5.91,.71,rear=3.66)
    gable(12.99,15.16,-1.38,3.74,3.39,4.99,1.3)
    stack(-8.32,-.54,10.68)
    stack(.58,.53,9.54)
    # Paired lower sashes, solitary upper light and square attic sash.
    for x in (-4.59,-2.32):
        bay('N',5.06,x,1.94,.93,1.76,panes=1)
    bay('N',5.06,-3.47,4.93,.97,1.58,panes=1)
    bay('N',5.06,-3.47,7.39,.77,.79)
    box(-6.22,-.61,5.05,5.24,6.89,7.08,'wood',trim)
    for x in (-4.87,-1.94):
        for z in (1.71,4.74):
            bay('S',-5.87,x,z,1,1.66)
    for x in (-9.11,-7.3):
        for z in (2.22,4.91):
            bay('S',-4.34,x,z)
    for y in (-2.76,.03,2.62):
        bay('W',-10.48,y,2.12,1,1.61)
        bay('W',-10.48,y,4.95,.97,1.54)
    bay('W',-10.48,-.31,7.48,.83,1.03)
    for x,line,z in [(-8.93,3.77,1.99),(2.86,3.73,1.64)]:
        bay('N',line,x,z,1,1.65,panes=1)
        bay('N',line,x,4.62,.99,1.51,panes=1)
    bay('N',3.77,-7.21,1.12,.99,2.15,True)
    bay('N',3.73,.55,.96,1,2.13,True)
    # North porch decks step with the bank. Square posts have sawn braces.
    for left,right,y,z,gate in [(-10.57,-6.13,3.78,1.1,-7.21),(-.72,4.37,3.74,.94,.55)]:
        box(left,right,y,5.02,z-.26,z,'wood','#998674')
        house.extrude([(y-.08,4.07),(5.21,3.71),(5.21,3.86),(y-.08,4.22)],left,right,roofing,roof)
        for x in (left+.11,(left+right)/2,right-.11):
            box(x-.07,x+.07,4.79,4.95,-1.2,3.88,'wood',trim)
            box(x-.13,x+.13,4.74,5,z+.02,z+.32,'wood',trim)
            if not lod:
                for d in (-1,1):
                    if left<x+d*.51<right:
                        house.tube((x,4.87,3.27),(x+d*.51,4.87,3.84),.048,n=6,color=trim)
        stair(gate,5.02,z-.17,1.58,5,180)
        if gate<0:
            rail(left+.13,gate-.84,4.89,z)
        else:
            rail(gate+.84,right-.13,4.89,z)
    box(-12.67,-10.49,-.08,3.7,1.01,1.25,'wood','#9c8e80')
    box(-12.72,-10.45,-.16,3.83,3.88,4.05,roofing,roof)
    for y in (.12,1.82,3.55):
        box(-12.61,-12.43,y-.08,y+.08,-1.2,3.88,'wood',trim)
    for x in (1.21,4.26):
        bay('S',-2.31,x,.99,1.15,1.4)
    bay('S',-2.31,4.26,3.58,.92,1.35)
    for x in (7.22,9.47,11.87):
        bay('S',-2.4,x,.88,.94,1.44)
        bay('N',3.78,x,1.16,1.06,1.16)
    bay('E',15.16,1.77,.36,1.03,2.13,True)
    stair(15.16,1.77,.22,1.57,2,90)
    bay('E',15.16,.03,1.04,.84,1.28)
    bay('N',3.74,14.06,1.06,.9,1.33)
    bay('E',5.72,.63,6.22,.76,.84)
    # Low south entry hoods behind the principal gable.
    for x,X,y,Y in [(-10.46,-6.13,-5.87,-4.33),(-.65,3.25,-3.99,-2.29)]:
        house.extrude([(y,4.03),(Y,4.46),(Y,4.58),(y,4.15)],x,X,roofing,roof)
        for k in (x+.17,X-.17):
            box(k-.065,k+.065,y+.09,y+.22,-1.17,4.15,'wood',trim)
        box(x,X,y,Y-.04,.35,.55,'wood','#968272')

    m.add(house, yaw=radians(14.87))
