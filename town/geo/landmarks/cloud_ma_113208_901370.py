"""Hadley service shop. Local +X follows the photographed five-bay elevation.
Surveyed roof, brochure entrance and south-east wall. Unseen service details inferred.
"""
import math
from mesh import Mesh
from letters import sign

NAME = 'cloud_ma_113208_901370'
IDS = ['ma-113208_901370']
BRICK = '#d89f47'
IVORY = '#efe5cf'
IRON = '#464744'
GLASS = '#394d54'
ROOF = '#ad8865'


def frontage(m, lod):
    box = m.box
    sign(m, 'FIRESTONE', 4.62, 0, 5.56, .68, depth=.09, color=IVORY, lod=lod)
    sign(m, 'COMPLETE AUTO CARE', 4.62, 0, 5.19, .26, depth=.055, color=IVORY, lod=lod)
    # The showroom glazing sits behind the brick opening and a projecting steel brow.
    box(1.61, 7.55, .14, .22, -.28, 3.39, 'glass', '#34535a')
    for x in (1.62, 2.94, 4.15, 5.28, 6.41, 7.54):
        box(x-.045, x+.045, .04, .135, -.26, 3.392, 'metal', IRON)
    box(1.61, 7.55, .025, .136, 2.13, 2.22, 'metal', IRON)
    box(1.60, 7.56, -.025, .23, -.42, -.186, 'concrete', '#998e7f')
    for x in (2.94, 4.15):
        box(x-.04, x+.04, -.031, .032, -.185, 2.12, 'metal', IVORY)
    box(2.89, 4.2, -.035, .038, 2.12, 2.22, 'metal', IVORY)
    m.extrude([(0,3.38),(-1,3.38),(-1,3.54),(0,4.35)],1.28,7.9,'roof_seam','#97896f')
    if not lod:
        for j in range(23):
            x = 1.32+j*.295
            m.tube((x,-1,3.55),(x,0,4.36),.018,n=5,slot='metal',color=IRON)
        for x in (1.72, 2.9, 4.18, 5.33, 6.45, 7.44):
            box(x-.025,x+.025,.006,.056,.66,.72,'metal',IVORY)
        box(3.96,4.01,-.13,.145,.68,1.18,'metal',IVORY)
        for x in (1.32, 4.92, 6.6, 7.93, 9.1):
            m.tube((x,-.79,-.43),(x,-.79,.94),.083,n=10,color='#d4ae50')
        for x, h in ((10.4,1.98),(11.46,1.43)):
            box(x,x+.72,1.12,1.29,h-.58,h,'metal','#c1b8a6')
            box(x+.14,x+.19,1.15,1.26,-.26,h-.58,'metal',IRON)
        for j in range(6):
            box(10.67,11.49,1.18,1.29,3.31+j*.13,3.38+j*.13,'metal','#725044')
        for x in (2.76,5.8):
            m.tube((x,0,4.55),(x,-.68,4.82),.036,n=6,color=IRON)
            box(x-.17,x+.17,-.77,-.53,4.79,4.9,'metal',IRON)
    # Edge 2 centre grades in metres. A shallow lip falls to the apron.
    for x, grade in zip((14.8,18.55,22.3,26.05,29.8), (-.141,-.140,-.150,-.150,-.161)):
        sill = grade + .012
        m.extrude([(.99,-.31),(1.56,-.31),(1.56,sill),(1.39,sill),(.99,grade-.005)],
                  x,x+3.14,'concrete','#aaa299')
        box(x,x+3.14,1.42,1.53,sill,3.35,'metal_panel',IVORY)
        box(x+.08,x+3.06,1.39,1.415,1.22,3.17,'glass',GLASS)
        if lod:
            continue
        for k in range(5):
            a=x+.06+.755*k
            box(a,a+.05,1.346,1.388,1.19,3.21,'metal',IVORY)
        for h in (1.21,1.86,2.51,3.16):
            box(x+.045,x+3.095,1.322,1.345,h-.025,h+.025,'metal',IVORY)
        box(x,x+3.14,1.404,1.419,.5,.53,'metal','#aba395')
        box(x-.09,x+3.23,1.21,1.28,3.35,3.46,'metal',IRON)
        for a in (x-.06,x+3.2):
            m.tube((a,1.08,-.35),(a,1.08,.91),.06,n=8,color='#cb9951')
    if not lod:
        for x in (1,8.42,12,21.9,34):
            y=0 if x<9 else 1.28
            box(x-.19,x+.19,y-.22,y+.01,3.5,3.76,'metal',IRON)
            box(x-.14,x+.14,y-.18,y-.03,3.46,3.5,'lit_glass',IVORY)
        for x in (13.48,33.92):
            box(x-.49,x+.49,1.19,1.29,-.22,2.06,'metal','#bca98e')
            box(x+.29,x+.39,1.12,1.21,.8,.9,'metal',IRON)


def hip(m, a, b, c, d, e, h):
    corners = [(a,c,e),(b,c,e),(b,d,e),(a,d,e)]
    r = min(b-a,d-c)*.5
    ridge = [(a+r,c+r,h),(b-r,c+r,h),(b-r,d-r,h),(a+r,d-r,h)]
    for i in range(4):
        j = (i+1)%4
        m.poly(list(dict.fromkeys((corners[i],corners[j],ridge[j],ridge[i]))),'roof_asphalt',ROOF)


def dormer(m, x, y, rear, lod):
    g = Mesh()
    g.box(-.94,.94,0,6.3,5.46,7.01,'clapboard','#ac9278')
    g.poly([(-.94,0,7.01),(.94,0,7.01),(0,0,7.48)],'paint',IVORY)
    for s in (-1,1):
        a,b=sorted([0,s*1.06])
        g.poly([(u,v,7.51-.5*abs(u)) for u,v in [(a,-.13),(b,-.13),(b,6.8),(a,6.8)]],'roof_asphalt',ROOF)
    g.box(-.75,.75,-.05,0,5.58,6.97,'paint',IVORY)
    g.box(-.61,.61,-.09,-.05,5.65,6.86,'glass',GLASS)
    if not lod:
        g.box(-.04,.04,-.14,-.09,5.65,6.86,'metal',IVORY)
        g.box(-.61,.61,-.15,-.14,6.23,6.3,'metal',IVORY)
    m.add(g,(x,y,0),math.pi if rear else 0)


def build(b, lod, m, pieces):
    g = Mesh()
    box = g.box
    # Masonry returns behind each recessed sectional door.
    for a,d in [(0,1.62),(7.54,9.35)]:
        box(a,d,0,.29,-.41,6.54,'brick',BRICK)
    box(1.62,7.54,0,.29,3.4,6.54,'brick',BRICK)
    box(0,9.35,.29,9.4,-.41,6.54,'brick',BRICK)
    box(9.35,34.79,1.58,19.48,-.44,5.04,'brick',BRICK)
    box(0,9.35,9.4,19.48,-.41,5.04,'brick',BRICK)
    box(0,13.2,19.48,36.64,-.41,5.04,'brick','#cd9a44')
    start=9.35
    for x in (14.8,18.55,22.3,26.05,29.8):
        box(start,x,1.28,1.58,-.41,5.04,'brick',BRICK)
        box(x,x+3.14,1.28,1.58,3.35,5.04,'brick',BRICK)
        start=x+3.14
    box(start,34.79,1.28,1.58,-.41,5.04,'brick',BRICK)
    for a,d,c,e,h in [(-.25,13.47,9.41,36.91,5.1),(6.1,35.08,1,19.76,5.11),(-.39,9.74,-.4,9.79,6.64)]:
        box(a,d,c,e,h-.24,h,'paint','#dcc4a0')
    hip(g,-.25,13.47,4.3,36.91,5.1,7.03)
    hip(g,1.55,35.08,1,19.76,5.11,7.83)
    hip(g,-.39,9.74,-.4,9.79,6.64,7.98)
    for x in (15.92,23.78):
        dormer(g,x,2.58,False,lod)
        dormer(g,x,18.17,True,lod)
    frontage(g,lod)
    # Walk slopes down from the door to the existing apron.
    g.extrude([(-1.15,-.365),(-.01,-.365),(-.01,-.183),(-1.15,-.216)],1.1,8.28,"concrete","#b4a996")
    if not lod:
        for x in (15.2,23.1,32.2):
            box(x,x+.34,19.46,19.68,3.41,3.67,"metal",IRON)
            box(x+.03,x+.31,19.5,19.65,3.38,3.41,"lit_glass",IVORY)
        for y in (10.2,26.1):
            box(-.13,.02,y,y+.13,-.34,4.91,"metal",IVORY)
        box(34.75,34.95,4.2,4.55,3.34,3.65,"metal",IRON)
    if not lod:
        for x in (1.8,4.7,9.9):
            g.tube((x,29,5.36),(x,29,6.25+min(x,13-x)*.23),.11,n=8,slot='metal',color=IRON)
        for x,y in ((.22,36.7),(13,36.7),(34.4,19.54),(13.6,19.54)):
            box(x,x+.12,y-.09,y+.06,-.33,4.98,'metal',IVORY)
        box(4.2,5.3,36.63,36.73,-.12,2.16,'metal',IRON)
        box(4.28,5.22,36.72,36.78,.07,2.09,'metal','#998e81')
        box(6,7.3,36.63,36.85,.58,1.93,'metal','#797971')
        for j in range(9):
            box(6.08,7.22,36.84,36.89,.69+j*.13,.74+j*.13,'metal',IRON)
    m.add(g,(*b['ring'][0],0),math.atan2(6.45,6.77))
