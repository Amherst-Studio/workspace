"""North-facing shingle Cape. See ma-111934_900576.md for provenance.
The return behind the drive and the shallow rear pitch come from 3DEP.
Shutter pairs, return sash and the red leaf follow the driveway photo.
The rear door, east bays and roof vent details are inferred.
"""
from math import pi
from mesh import Mesh

NAME = 'Arrowhead north Cape'
IDS = ['ma-111934_900576']


def build(b,lod,m,pieces):
    q = Mesh()
    box = q.box
    white,soot = '#f5f2e7','#211f20'
    shake,shingle,stone = '#c5af97','#e3cebe','#998c7e'
    glass = '#33414a'

    # Main saltbox. The steep street pitch breaks into a long shallow back.
    def span(l,r,f,k,t,e,h,u):
        q.extrude([(f,e),(k,h),(t,u),(t,u-.15),(k,h-.15),(f,e-.15)],
                  l,r,'roof_asphalt',shingle,caps=False)
        for a in (l-.018,r-.024):
            q.extrude([(f-.01,e-.02),(k,h-.02),(t+.01,u-.02),
                       (t+.01,u-.18),(k,h-.18),(f-.01,e-.18)],a,a+.042,'paint',white)
        for a,z in ((f,e),(t,u)):
            box(l,r,a-.041,a+.041,z-.185,z-.01,'metal_panel',white)
    span(-8.7,3.55,-6.39,-1.07,3.36,2.89,7.42,6.01)
    q.extrude([(-6.16,2.68),(-6.16,3.01),(-1.12,7.31),(2.68,5.99),(2.68,2.68)],
              -8.47,2.92,'wall_shingle','#dedad3')
    box(-8.49,2.95,-6.17,2.7,-.73,.25,'concrete',stone)
    box(-8.47,2.92,-5.92,2.68,.25,2.73,'wall_shingle','#dedad3')
    # Front wall built around the openings. Upper sash over six rectangular panes.
    def sash(x,y,z,angle=0,shutters=True,w=.92,h=1.67):
        g=Mesh()
        a=w/2
        g.box(-a,a,0,.047,0,h,'glass',glass)
        for s in (-1,1):
            u=s*a
            g.box(u-.054,u+.054,-.101,.075,-.04,h+.04,'paint',white)
            if shutters:
                u=s*(a+.27)
                g.box(u-.19,u+.19,-.077,.064,-.025,h+.025,'wood',soot)
                if not lod:
                    for j in range(23):
                        t=.059+(h-.12)*j/22
                        g.box(u-.155,u+.155,-.096,-.075,t,t+.022,'wood','#383332')
        for k in (0,h*.51,h):
            g.box(-a-.01,a+.01,-.085,.018,k-.032,k+.032,'paint',white)
        if not lod:
            for k in (.17,.34,.67,.84):
                g.box(-a,a,-.047,.008,h*k-.011,h*k+.011,'wood',white)
            for u in (-w/6,w/6):
                g.box(u-.011,u+.011,-.04,.01,.012,h-.012,'wood',white)
            g.box(-a-.097,a+.097,-.152,.056,-.092,-.033,'wood',white)
        q.add(g,(x,y,z),yaw=angle)

    a=-8.47
    for x in (-7.32,-5.11,-2.78,-.43,1.78):
        door=x==-2.78
        w=.51 if door else .46
        box(a,x-w,-6.15,-5.92,.25,2.78,'clapboard',shake)
        if not door:
            box(x-w,x+w,-6.15,-5.92,.25,.86,'clapboard',shake,skip='u')
            sash(x,-6.095,.86)
        box(x-w,x+w,-6.15,-5.92,2.6 if door else 2.53,2.78,'clapboard',shake,skip='d')
        a=x+w
    box(a,2.92,-6.15,-5.92,.25,2.78,'clapboard',shake)
    box(-3.29,-2.27,-6.07,-5.97,.5,2.6,'wood','#772825')
    box(-3.29,-2.27,-6.03,-5.95,.25,.5,'concrete',stone)
    for x in (-3.29,-2.27):
        box(x-.097,x+.097,-6.24,-6.04,.48,2.65,'paint',white)
    box(-3.43,-2.13,-6.266,-5.99,2.61,2.735,'wood',white)
    if not lod:
        for x in (-3.19,-2.74):
            for z,h in ((.63,.57),(1.33,.81),(2.23,.25)):
                box(x,x+.36,-6.101,-6.06,z,z+h,'wood','#8c3931')
        box(-3.21,-3.11,-6.19,-6.07,1.39,1.55,'metal','#b3935c')
        box(-2,-1.87,-6.31,-6.13,2,2.27,'glass','#f6e4b5')
        q.tube((-1.94,-6.22,2.27),(-1.94,-6.22,2.38),.13,.041,8,'metal',soot)
    for j in range(4):
        y=-7.11-.3*j
        box(-3.58,-1.98,y,-6.12 if not j else y+.3,-.46,.49-.163*j,'brick','#935c48')
    if not lod:
        box(-3.257,-2.303,-6.149,-6.09,.54,.82,'paint',white)
        box(-3.234,-2.328,-6.137,-6.111,.82,2.53,'glass','#602324')
        for x in (-3.23,-2.33):
            box(x-.024,x+.024,-6.18,-6.06,.531,2.54,'wood',white)
        box(-3.205,-3.09,-6.234,-6.17,1.4,1.46,'metal','#a88951')
        q.tube((-5.62,-3.91,4.78),(-5.62,-3.91,5.16),.09,n=8,slot='metal',color=soot)
    box(-3.33,-2.23,-6.33,-6.03,.49,.516,'wood',white)

    # Garage recessed behind the west gable and the clipped door frame.
    span(3.14,9.41,-1.68,2.78,6.03,2.91,5.91,3.78)
    q.extrude([(-1.46,.06),(-1.46,2.95),(2.71,5.75),(5.8,3.56),(5.8,.06)],
              2.91,9.18,'clapboard',shake)
    box(2.92,9.2,-1.49,5.81,-.69,.06,'concrete',stone)
    level=.125
    box(3.89,8.67,-1.54,-1.45,level,2.21,'metal_panel','#c8c1c1',skip='d')
    for x,s in ((3.89,1),(8.67,-1)):
        box(x-.074,x+.074,-1.61,-1.42,level,2.22,'paint',white,skip='d')
        # White spandrel between each diagonal and the garage header.
        corner=[(x,1.89),(x+s*.31,2.2),(x,2.2)][::s]
        q.poly([(u,-1.563,z) for u,z in corner],'paint',white)
        q.tube((x,-1.585,1.89),(x+s*.31,-1.585,2.2),.073,n=6,slot='paint',color=white)
    box(3.83,8.73,-1.62,-1.45,2.2,2.32,'wood',white)
    if not lod:
        for j in range(1,5):
            z=level+j*(2.21-level)/5
            box(3.95,8.6,-1.558,-1.536,z,z+.018,'metal_panel','#716562')
        box(6.19,6.37,-1.64,-1.45,2.49,2.62,'metal',soot)
    # Edge 4. The apron follows the fall at the right jamb, with a 15 mm lip.
    grade=(.060,.070,.080,.086,.092,.092,.042,-.005,-.051)
    xs=[3.83+4.9*j/8 for j in range(9)]
    toe=[(x,-3.18,z+.015) for x,z in zip(xs,grade)]
    sill=[(x,-1.62,level) for x in xs]
    # A level bearing under the entire door and both jambs.
    box(3.81,8.75,-1.62,-1.46,-.46,level,'concrete',stone,skip='f')
    for j in range(8):
        # Each strip is nonplanar, so specify the diagonal explicitly.
        q.poly([toe[j],toe[j+1],sill[j+1]],'concrete',stone)
        q.poly([toe[j],sill[j+1],sill[j]],'concrete',stone)
    border=[sill[0],*toe,sill[-1]]
    for u,v in zip(border,border[1:]):
        q.poly([(*u[:2],-.58),(*v[:2],-.58),v,u],'concrete',stone)

    # Shallow cross ridge behind the main volume.
    rear=Mesh()
    rear.extrude([(-3.12,3.39),(-.06,4.1),(3.11,3.52),(3.11,3.36),
                  (-.06,3.94),(-3.12,3.23)],2.63,6.03,'roof_asphalt',shingle)
    rear.extrude([(-2.89,.23),(-2.89,3.32),(-.06,4.05),(2.89,3.41),(2.89,.23)],
                 2.61,5.82,'clapboard',shake)
    q.add(rear,yaw=pi/2)
    box(-2.9,2.91,2.66,5.84,-.61,.23,'concrete',stone)
    for x in (-1.62,1.99):
        sash(x,5.855,1.12,pi,False,.86,1.27)
    box(-.34,.64,5.8,5.88,.29,2.39,'paint',white)
    box(-.26,.56,5.869,5.91,1.26,2.3,'glass',glass)
    box(-.65,.95,5.79,6.86,-.42,.295,'wood','#826450')
    box(-.65,.95,6.86,7.17,-.45,.135,'wood','#856957')
    box(-.65,.95,7.17,7.48,-.48,-.025,'wood','#886c5a')
    for x in (-6.97,-4.46,-1.31,1.24):
        sash(x,2.721,4.28,pi,False,1,1.26)
    for x in (-6.59,-4.63):
        sash(x,2.715,1.02,pi,False,1.15,1.42)
    sash(6.25,5.84,1.25,pi,False,1.14,1.02)
    sash(2.96,-4.22,.86,pi/2)
    sash(2.96,-1.86,3.71,pi/2,True,1.36,1.26)
    box(2.968,3.079,-1.904,-1.816,3.73,4.95,'wood',white)
    sash(-8.51,.58,.9,-pi/2,False)
    sash(-8.51,-4.62,1,-pi/2,False)
    box(-8.86,-7.82,-3.36,-1.9,-.63,7.89,'brick','#99634c')
    box(-8.92,-7.76,-3.42,-1.84,7.89,8.01,'stone',stone)
    if not lod:
        for x in (-8.36,2.82):
            box(x-.05,x+.05,-6.31,-6.14,-.49,2.85,'paint',white)
        box(9.16,9.33,2.12,2.45,.96,1.41,'metal',stone)
        for y in (1.04,4.72):
            sash(9.22,y,1.08,pi/2,False,.81,1.25)
        for j in range(4):
            y=-7.11-.3*j
            box(-3.6,-1.96,y-.024,y+.086,.461-.163*j,.504-.163*j,'brick','#ad7255')
        for x in (-2.76,2.7):
            box(x-.055,x+.055,5.8,5.93,-.6,3.26,'paint',white)
        for x in (-7.76,2.12):
            q.tube((x,1.48,6.4),(x,1.48,6.99),.061,n=8,slot='metal',color=stone)
    m.add(q,yaw=-2.959927)
