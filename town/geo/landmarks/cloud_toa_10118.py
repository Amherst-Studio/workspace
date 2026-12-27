"""Triangle Street brick offices. Metres along edge 10 and inward.

Measured paired ridges, gallery slope break and stair footprint. Clinic
photographs establish shutters, divided windows and entry treatment.
Obscured bays, gallery spacing, stair run and covered grades are inferred.
Unseen southeast windows and gutters are invented. No placement change.
"""
import math
import numpy as np
from letters import sign
from mesh import Mesh

IDS = ["toa-10118"]
NAME = "Triangle Street brick offices"
BRICK = "#9d5941"
WHITE = "#ebe9e2"
SLATE = "#94928c"
BLACK = "#292529"
GLASS = "#435461"


def rail(m, a, b, z, lod):
    m.box(a,b,-.043,.043,z+.95,z+1.04,"wood",WHITE)
    m.box(a,b,-.032,.032,z+.09,z+.16,"wood",WHITE)
    for x in np.linspace(a+.06,b-.06,2 if lod else max(3,int((b-a)/.136))):
        m.box(x-.021,x+.021,-.025,.025,z+.14,z+.97,"wood",WHITE)


def opening(m, x, z, w, h, lod, door=False, panel=False, shutters=True):
    a,c = x-w/2,x+w/2
    lower = z+(.52 if panel else .13 if door else 0)
    if lod:
        def pane(i,j,y,low,high,slot,color):
            m.poly([(i,y,low),(j,y,low),(j,y,high),(i,y,high)],slot,color)
        pane(a,c,-.09,z,z+h,"wood",WHITE)
        pane(a+.06,c-.06,-.114,lower+.06,z+h-.07,"glass",GLASS)
        if shutters:
            for i,j in [(a-.31,a-.018),(c+.018,c+.31)]:
                pane(i,j,-.08,z,z+h,"wood",BLACK)
        return
    m.box(a,c,-.092,.008,z,z+h,"wood",WHITE)
    m.box(a+.056,c-.056,-.113,-.09,lower+.06,z+h-.064,"glass",GLASS)
    if shutters:
        for i,j in [(a-.31,a-.018),(c+.018,c+.31)]:
            m.box(i,j,-.089,.014,z-.01,z+h+.01,"wood",BLACK)
            if not lod:
                for k in (z+.045,z+h*.5,z+h-.065):
                    m.box(i,j,-.107,-.084,k,k+.034,"wood","#443937")
    m.box(a-.055,c+.055,-.18,.025,z-.06,z+.014,"stone",WHITE)
    m.box(a-.04,c+.04,-.135,.01,z+h-.01,z+h+.07,"wood",WHITE)
    if door:
        m.box(a+.08,a+.12,-.195,-.105,z+.85,z+1.13,"metal","#bdb9a9")
        m.box(a+.09,a+.39,-.16,-.10,z+h-.15,z+h-.07,"metal",BLACK)
        m.box(a+.05,c-.05,-.13,-.10,z+.91,z+.98,"metal",WHITE)
        return
    m.box(a,c,-.145,-.103,(lower+z+h)/2-.027,(lower+z+h)/2+.027,"wood",WHITE)
    if panel:
        for i in (a+w*.25,x,c-w*.25):
            thick = .036 if i==x else .012
            m.box(i-thick,i+thick,-.139,-.11,lower+.02,z+h-.03,"wood",WHITE)
        for k in (lower+.38,lower+1.16):
            m.box(a+.04,c-.04,-.131,-.115,k,k+.017,"wood",WHITE)
        for i in (a+.1,x+.1):
            m.box(i,i+w*.5-.2,-.119,-.088,z+.07,z+.428,"wood","#cecbc4")


def build(b, lod, m, pieces):
    r = np.array(b["ring"])
    u = r[11]-r[10]
    yaw = math.atan2(u[1],u[0])
    house = Mesh()
    box = house.box
    # Two interlocking gables. Lower eaves continue at half pitch over the deck.
    box(0,31.12,0,7.23,-1.2,5.46,"brick",BRICK)
    box(21.5,28.75,7.19,14.7,-1.18,5.42,"brick",BRICK)
    def gable(start,end,span,peak):
        g = Mesh()
        g.extrude([(0,5.32),(span,5.32),(peak,7.47)],start,end,"clapboard",WHITE)
        g.extrude([(-.23,5.18),(peak,7.43),(span+.23,5.18),
                   (span+.23,5.35),(peak,7.59),(-.23,5.35)],
                  start-.21,end+.21,"roof_asphalt",SLATE)
        for a,c in [(start-.24,start-.19),(end+.19,end+.24)]:
            g.extrude([(-.25,5.14),(peak,7.39),(span+.25,5.14),
                       (span+.25,5.34),(peak,7.57),(-.25,5.34)],a,c,"wood",WHITE)
        g.box(start-.22,end+.22,-.285,-.21,5.11,5.34,"metal",WHITE)
        return g
    house.add(gable(0,31.12,7.23,3.6))
    house.add(gable(3.64,14.7,7.25,3.61),(28.75,0,0),math.pi/2)
    house.extrude([(5.68,6.08),(9.02,5.1),(9.02,5.29),(5.68,6.27)],
                  -1.46,23.04,"roof_asphalt",SLATE)
    wing = Mesh()
    wing.extrude([(5.64,6.11),(8.9,5.14),(8.9,5.32),(5.64,6.29)],
                 6.7,11.95,"roof_asphalt",SLATE)
    house.add(wing,(28.75,0,0),math.pi/2)
    box(-1.44,20.04,8.95,9.06,5.06,5.25,"wood",WHITE)
    # Street elevation, wide lower panes and single upper sashes.
    for x in (1.92,5.49,9.53,13.42,17.58,21.62,25.66,29.46):
        opening(house,x,3.74,.91,1.34,lod)
    for x in (2.48,9.72,12.96,18.16,21.46,28.45):
        opening(house,x,.25,2.07,1.99,lod,panel=True)
    opening(house,15.52,.006,1.1,2.18,lod,True,shutters=False)
    hood = Mesh()
    hood.extrude([(-.98,2.28),(0,2.76),(.98,2.28),(.98,2.4),
                  (0,2.91),(-.98,2.4)],0,1.22,"roof_asphalt",SLATE)
    hood.extrude([(-.89,2.26),(.89,2.26),(0,2.73)],.04,.14,"wood",WHITE)
    house.add(hood,(15.52,.04,0),-math.pi/2)
    # The clinic sign is set between paired windows on the northwest end.
    end = Mesh()
    for x in (1.88,5.23):
        for z in (.78,3.66):
            opening(end,x,z,.95,1.42,lod)
    end.box(1.13,6,-.16,.015,2.46,3.34,"metal","#235553")
    end.box(1.19,5.94,-.19,-.15,2.52,3.28,"paint",WHITE)
    sign(end,"FAMILY",3.56,-.2,2.97,.232,color="#385c55",depth=.025,lod=lod)
    sign(end,"CHIROPRACTIC",3.56,-.2,2.58,.31,color="#314549",depth=.025,lod=lod)
    end.tube((3.61,-.04,6.38),(3.61,-.13,6.38),.21,n=12,slot="metal",color=BLACK)
    house.add(end,(31.12,0,0),math.pi/2)
    other = Mesh()
    for x in (-5.25,-1.9):
        for z in (.66,3.58):
            opening(other,x,z,1.02,1.48,lod)
    house.add(other,(0,0,0),-math.pi/2)
    # Covered parking gallery around the inside corner.
    deck = 2.64
    box(-1.29,21.54,7.21,8.74,deck-.22,deck,"wood",WHITE)
    box(20.11,21.52,8.73,11.84,deck-.21,deck,"wood",WHITE)
    box(-1.31,.03,4.09,7.24,deck-.20,deck,"wood",WHITE)
    box(-1.3,21.52,7.22,8.74,-1.14,.005,"concrete","#b0aca1")
    box(20.1,21.51,8.71,11.84,-1.12,.006,"concrete","#b0aca1")
    box(-1.31,.04,4.09,7.24,-1.1,.008,"concrete","#b0aca1")
    back = Mesh()
    for x,side in [(2,1),(8.3,-1),(12.4,1),(18.52,-1)]:
        for z in (.012,deck+.014):
            opening(back,-x,z,1.04,2.17,lod,True,shutters=False)
            opening(back,-x-side*1.86,z+.11,1.78,1.94,lod,panel=True,shutters=False)
    house.add(back,(0,7.23,0),math.pi)
    posts = [-1.19, .84, 3.07, 6.94, 9.3, 11.5, 14.85, 17.46, 20.19]
    for x in posts:
        box(x-.082,x+.082,8.48,8.66,-.55,5.34,"wood",WHITE)
        if not lod:
            for z in (.012,deck+.007):
                box(x-.112,x+.112,8.45,8.69,z,z+.12,"wood",WHITE)
    for a,c in zip(posts,posts[1:]):
        strip = Mesh()
        rail(strip,a+.065,c-.065,deck,lod)
        house.add(strip,(0,8.57,0))
    for y in (9.11,11.68):
        box(20.16,20.31,y-.08,y+.08,-.61,5.33,"wood",WHITE)
    strip = Mesh()
    rail(strip,8.63,11.72,deck,lod)
    house.add(strip,(20.23,0,0),math.pi/2)
    ret = Mesh()
    for z in (.018,deck+.018):
        opening(ret,-10.29,z+.1,1.81,1.93,lod,panel=True)
    house.add(ret,(21.5,0,0),-math.pi/2)
    tail = Mesh()
    for x in (-27.14,-23.83):
        for z in (.63,3.41):
            opening(tail,x,z,.95,1.42,lod)
    house.add(tail,(0,14.7,0),math.pi)
    # The stair footprint ends beyond the wing. At 1.5 m off edge 2
    # the corner ground is -0.17, giving 17 equal rises to the gallery.
    step = (deck+.17)/17
    run = (16.2-11.84)/16
    for i in range(16):
        y = 16.2-i*run
        z = -.17+(i+1)*step
        box(20.34,21.46,y-run,y,z-.088,z,"wood","#755039")
    for x in (20.38,21.42):
        for h in (-.17,.92):
            house.tube((x,16.16,-.01+h),(x,11.8,deck+h),.052 if h>0 else .105,
                       n=6,slot="metal",color=BLACK)
        for i in range(0,17,4 if lod else 1):
            y = 16.16-i*run
            z = -.17+(i+1)*step
            box(x-.023,x+.023,y-.022,y+.022,z-.125,z+.94,"metal",BLACK)
    # Pavement toes use the exterior profiles at 0.75 m, not scan elevations.
    def approach(a,c,y,dy,ground,top):
        points = [(a,y,top),(c,y,top),(c,y+dy,ground[1]),(a,y+dy,ground[0])]
        if dy<0:
            points.reverse()
        for tri in ([0,1,2],[0,2,3]):
            house.poly([points[i] for i in tri],"concrete","#ada99e")
    approach(14.73,16.31,.03,-.78,(-.115,-.118),.012)
    for x,low,high in [(2,-.10,-.108),(8.3,-.132,-.134),(12.4,-.137,-.135),(18.52,-.155,-.152)]:
        approach(x-.79,x+.79,8.7,.79,(low,high),.015)
    m.add(house,(*r[10],0),yaw)
