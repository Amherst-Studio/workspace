"""Hadley garden center.
MEASURED Street roof break, cross loft, west lean-to and angled growing house.
FOUND Green seams, louver, white siding and loft lights in the yard photograph
https://www.gardeners.com/pages/our-garden-centers-hadley-ma
INFERRED Forecourt entry and service openings. MADE UP Hardware and bay spacing.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_ma_112419_900639'
IDS = ['ma-112419_900639']
white = '#e5e6df'
pine = '#356e5d'
edge = '#244b41'
tin = '#a2ada7'
pane = '#344448'


def build(b, lod, m, pieces):
    # Street bar runs ENE. Garden house behind it is on a different survey axis.
    a = Mesh()
    loft = Mesh()
    box = a.box
    for j, p in enumerate(b['ring']):
        q = b['ring'][(j+1) % 14]
        for z, top, slot, col in [(-.5,.16,'concrete','#99978d'),
                                  (.16,1.99,'clapboard' if j not in (8,9,10,11) else 'glass',
                                   white if j not in (8,9,10,11) else '#879594')]:
            if j == 9 and z < 0:
                # Leave the service threshold clear down to the lower apron.
                top = -.14
            if j == 9 and z > 0:
                z = -.14
            m.poly([(*p,z),(*q,z),(*q,top),(*p,top)],slot,col)

    def run(mesh, lo, hi, line, fill, skin=pine, material='roof_seam'):
        base = 1.93 if mesh is loft else 1.96
        mesh.extrude([(line[0][0],base),(line[-1][0],base)]+
                     [(x,z-.14) for x,z in reversed(line)],lo,hi,'clapboard',fill)
        for (y,z),(Y,Z) in zip(line,line[1:]):
            mesh.extrude([(y,z-.16),(Y,Z-.16),(Y,Z),(y,z)],lo-.16,hi+.16,material,skin)
            if not lod:
                n = round((hi-lo)/(.62 if skin==pine else 1.25))
                for i in range(n+1):
                    x = lo+(hi-lo)*i/n
                    mesh.extrude([(y+.025,z-.02),(Y-.025,Z-.02),(Y-.025,Z+.034),(y+.025,z+.034)],x-.018,x+.018,
                                 'paint',edge if skin==pine else tin)

    # Compound roof breaks at the high transverse loft.
    run(a,-10.08,11.39,[(10,4.04),(14.1,5.78),(19.94,3.02)],white)
    run(a,2.88,11.39,[(2.56,3.01),(10,4.04)],white,"#689181")
    run(a,-10.08,-9.1,[(3.87,3.33),(10,4.04)],white)
    run(loft,3.86,14.42,[(-2.96,5.47),(3.13,7.62),(9.15,5.63)],white)
    run(loft,3.89,18.1,[(10.07,3.05),(15.28,2.37)],white)
    a.add(loft,yaw=pi/2)
    box(2.96,7.52,-1.17,2.61,1.95,2.91,'clapboard',white)
    box(2.84,7.63,-1.3,2.66,2.91,3.06,'roof_seam',pine)

    # Frames project beyond the glazing. Doors face the forecourt and growing yard.
    def opening(x,y,z,w,h,yaw,door=False):
        f = Mesh()
        def bar(l,r,d,D,t,T,c):
            f.box(l,r,d,D,t,T,'paint',c)
        u = w/2
        f.box(-u,u,-.11,-.085,.1,h-.012,'glass',pane)
        for i in [-u,0,u]:
            bar(i-.04,i+.04,-.21,-.08,.09,h-.01,edge)
        for t in [0,h]:
            bar(-u-.09,u+.09,-.24,-.07,t,t+(.018 if door and not t else .085),white)
        if not lod:
            bar(-u,u,-.15,-.1,h*.56,h*.56+.04,tin)
            for i in [-u,u]:
                bar(i-.07,i+.07,-.185,-.06,.085,h,white)
            if door:
                bar(-u,u,-.19,-.11,.018,.23,edge)
                for i in [-.14,.14]:
                    f.tube((i,-.26,.82),(i,-.26,1.28),.024,color=tin)
                    for t in [.84,1.26]:
                        bar(i-.023,i+.023,-.26,-.12,t,t+.04,tin)
                bar(-u-.15,u+.15,-.32,-.05,h+.1,h+.18,edge)
        a.add(f,(x,y,z),yaw)

    box(-3.8,-2.44,14.42,14.53,6,6.83,"paint",edge)
    if not lod:
        for i in range(6):
            box(-3.78,-2.46,14.52,14.61,6.04+i*.13,6.1+i*.13,"metal",pine)
    opening(-3.15,19.94,.025,2.26,2.28,pi,True)
    for x in [-8.14,-5.98,.09,3.85,7.02,9.49]:
        opening(x,19.94,.79,1.61,1.42,pi)
    a.extrude([(19.91,-.19),(21.23,-.19),(21.23,-.029),(20.32,.025),(19.91,.025)],
              -4.58,-1.72,'concrete','#b3b0a5')
    box(-10.14,11.42,19.91,20.08,2.74,2.89,'paint',edge)
    for y in [6.5,10.7,14.9]:
        opening(-15.32,y,.76,1.85,1.24,-pi/2)
    # A shallow standing seam eyebrow marks the public doors.
    a.extrude([(19.88,2.58),(21.09,2.38),(21.09,2.5),(19.88,2.7)],
              -4.8,-1.5,'roof_seam',edge)
    for x in [-4.64,-1.66]:
        box(x-.065,x+.065,20.84,20.97,-.25,2.46,'wood',white)
    opening(-5.9,3.88,.04,2.16,2.3,0,True)
    for x in [-7.65,-4.94,-2.26,.6]:
        opening(x,3.86,4.04,1.02,1.31,0)
    for y in [5.46]:
        opening(2.96,y,4.28,1.55,1.14,pi/2)
    opening(11.39,13.98,.012,2,2.17,pi/2,True)
    opening(11.39,7.4,.9,1.4,1.22,pi/2)
    box(11.4,11.55,13.57,14.48,4.12,4.96,'paint','#32674d')
    if not lod:
        for i in range(8):
            box(11.54,11.62,13.6,14.45,4.16+i*.095,4.2+i*.095,'paint','#265f42')
        for x in [-9.88,-4.82,-1.47,11.21]:
            box(x-.065,x+.065,20,20.15,.14,2.54,'paint',white)
        for x in [-4.63,-1.66]:
            box(x-.13,x+.13,20,20.24,2.17,2.41,'metal',edge)
            box(x-.096,x+.096,20.23,20.27,2.19,2.36,'lit_glass','#eee2bf')
        for y in [4.45,8.1,11.75,15.4,17.7]:
            box(-15.4,-15.26,y,y+.12,.13,2.24,'paint',edge)
        # Deep eave returns, gutter drops and belt at the siding joint.
        box(11.36,11.52,2.6,19.92,1.92,2.03,'paint',white)
        box(-10.13,11.41,19.89,20.01,1.92,2.02,'paint',white)
        for y in [2.74,19.75]:
            box(11.4,11.56,y-.08,y+.08,.09,2.94,'paint',white)
        for x in [-8.95,2.76]:
            box(x-.08,x+.08,3.73,3.9,.09,5.34,'paint',white)
        for x in [-6.84,-4.91]:
            box(x-.13,x+.13,3.63,3.81,2.59,2.74,'metal',edge)
        for x in [-8.96,-7.1,-5.27,-3.5,-1.63,.19,2.03]:
            box(x,x+.06,3.8,3.88,.18,1.94,'paint','#d4d8ce')
    box(-7.16,-4.64,3.26,3.9,-.21,.04,'concrete','#aaa99e')
    box(11.33,12.1,12.83,15.12,-.22,.012,'concrete','#aaa99e')
    m.add(a,yaw=.54)

    house = Mesh()
    run(house,-30.91,.12,[(-10.91,2.27),(-8.2,3.05),(-6.08,3.63),
                          (-3.7,3.16),(-1.2,2.29)],'#9baaaa','#a9bab9','glass')
    for side in [1.18,10.94]:
        for i in range(0,26,5 if lod else 1):
            y = -30.9+1.24*i
            house.box(y-.04,y+.04,-side-.06,-side+.06,.12,2.24,'metal',tin)
        house.box(-30.93,.16,-side-.07,-side+.07,2,2.14,'metal',tin)
    apron = Mesh()
    apron.extrude([(-32.12,-.48),(-30.87,-.48),(-30.87,-.13),(-32.12,-.235)],
                  4.64,7.52,'concrete','#99978d')
    house.add(apron,yaw=-pi/2)
    house.box(-31.02,-30.9,-7.31,-4.86,-.13,2.42,'metal_panel','#647775')
    for y in [-7.32,-6.08,-4.85]:
        house.box(-31.09,-31,y-.04,y+.04,-.14,2.44,'paint',tin)
    m.add(house,yaw=pi/2+.276)
