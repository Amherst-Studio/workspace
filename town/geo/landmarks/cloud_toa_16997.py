"""South Pleasant cape. Town image 1911 gives east and south elevations.
USGS 2024 shows both stacks south of the ridge, a paired-light dormer and
the descending west ell. Unseen bays invented. See out/research/toa-16997.md.
"""
import math
from mesh import Mesh

NAME = 'cloud_toa_16997'
IDS = ['toa-16997']


def build(b, lod, m, pieces):
    h = Mesh()
    B = h.box
    ivory, milk, slate = '#e9e7de', '#f5f2e9', '#99927e'
    dark, stone, honey = '#353f40', '#908576', '#c7a36f'
    # Cape and moulded eaves
    B(1.62,13.06,-6.02,2.89,-.45,.47,'stone',stone)
    h.extrude([(-6.02,.47),(2.89,.47),(2.89,4.49),(-1.67,7.92),
               (-6.02,4.51)],1.62,13.06,'clapboard',ivory)
    for y,z in [(-6.32,4.31),(3.18,4.3)]:
        h.extrude([(y,z-.12),(-1.67,7.84),(-1.67,8),(y,z+.04)],
                  1.37,13.31,'roof_asphalt',slate)
        B(1.35,13.34,y-.052,y+.052,z-.2,z-.043,'wood',milk)
        for x in [1.32,13.24]:
            h.extrude([(y,z-.25),(-1.67,7.69),(-1.67,7.87),(y,z-.065)],
                      x,x+.102,'wood',milk)
    for x in [2.31,12.14]:
        B(x-.41,x+.41,-3.77,-2.65,5.96,9.16,'brick','#d7aa8b')
        B(x-.47,x+.47,-3.84,-2.58,9.16,9.28,'brick','#804937')
        B(x-.43,x+.43,-3.8,-2.61,9.28,9.36,'stone','#89786b')
    # South dormer intersects the front pitch.
    d = Mesh()
    d.extrude([(-8.14,4.36),(-5.14,4.36),(-5.14,6.12),(-6.64,7.07),
               (-8.14,6.12)],-5.69,-2.72,'clapboard',ivory)
    for u in [-8.33,-4.95]:
        d.extrude([(u,5.94),(-6.64,6.99),(-6.64,7.14),(u,6.09)],
                  -5.87,-2.58,'roof_asphalt',slate)
    h.add(d,yaw=math.pi/2)
    B(5,8.3,-5.87,-5.66,5.89,6.01,'wood',milk)

    # The west stem drops away towards the parking court.
    B(-7.77,1.63,-3.46,1.6,-1.78,.16,'stone','#746858')
    h.extrude([(-3.46,.16),(1.6,.16),(1.6,3.12),(-1.09,4.39),
               (-3.46,3.46)],-7.77,1.63,'clapboard','#dfdcd1')
    for y,z in [(1.92,3.04),(-5.64,2.72)]:
        h.extrude([(y,z-.15),(-1.09,4.32),(-1.09,4.46),(y,z)],
                  -8.07,1.64,'roof_asphalt','#716d64')
    B(-10.48,-7.77,-3.44,2.77,-2.43,2.81,'clapboard','#d5d1c7')
    h.extrude([(-3.67,2.79),(2.88,2.78),(2.88,3.62),(-3.67,3.07)],
              -10.67,-7.69,'roof_asphalt',slate)
    B(-13.78,-7.77,2.76,9.13,-2.47,-.79,'stone',stone)
    B(-12.76,-7.77,9.13,11.06,-1.1,-.78,'stone',stone)
    h.extrude([(2.76,-.79),(9.13,-.79),(9.13,3.43),(4.85,4.45),
               (2.76,3.79)],-13.78,-7.77,'clapboard',ivory)
    # Carry both return cheeks into the underside of the lower pitch.
    h.extrude([(9.13,-.78),(11.06,-.78),(11.06,2.91),(9.13,3.37)],
              -12.76,-7.77,'clapboard','#e6e2d9')
    for y,z in [(2.53,3.76),(9.3,3.37)]:
        h.extrude([(y,z-.1),(4.85,4.42),(4.85,4.55),(y,z+.03)],
                  -13.99,-7.59,'roof_asphalt','#65635c')
    h.extrude([(9.14,3.30),(11.25,2.78),(11.25,2.97),(9.14,3.43)],
              -12.96,-7.56,'roof_asphalt','#696760')

    def sash(x,y,z,yaw,w=.88,t=1.76,hood=False):
        f = Mesh()
        a = w/2
        f.box(-a,a,-.064,.01,0,t,'glass',dark)
        for u in [-a,a]:
            f.box(u-.056,u+.056,-.158,.027,-.044,t+.055,'wood',milk)
        if yaw == 90 and z > 4:
            f.box(-a-.1,a+.1,-.18,.02,t+.055,t+.14,'wood',milk)
        if hood:
            f.poly([(-a-.14,-.24,t+.055),(a+.14,-.24,t+.055),
                    (0,-.24,t+.54)],'wood','#dbd8ce')
            f.box(-a-.14,a+.14,-.26,.01,t+.052,t+.122,'wood',milk)
            if not lod:
                for s in [-1,1]:
                    edge = s*(a+.14)
                    f.poly([(edge,-.24,t+.055),(0,-.24,t+.54),
                            (0,0,t+.54),(edge,0,t+.055)][::-s],'wood',ivory)
        if not lod:
            f.box(-a-.09,a+.09,-.2,0,-.123,-.044,'wood','#ded9c9')
            f.box(-a+.04,a-.04,-.122,-.064,t*.49,t*.49+.044,'wood',milk)
            f.box(-.015,.015,-.09,-.045,.02,t-.02,'wood',ivory)
            for q in [.24,.75]:
                f.box(-a+.05,a-.05,-.11,-.052,t*q,t*q+.026,'wood',ivory)
        h.add(f,(x,y,z),math.radians(yaw))

    for y in [-4.43,-1.56,1.41]:
        sash(13.06,y,1.32,90,.83,1.69,True)
    for y in [-2.77,-.42]:
        sash(13.06,y,4.7,90,.73,1.46)
    for x in [3.38,11.2]:
        sash(x,-6.02,1.27,0,.92,1.78,True)
    for x in [5.99,7.25]:
        sash(x,-5.69,4.72,0,.9,1.08)
    for x in [3.02,5.97,8.84,11.63]:
        sash(x,2.89,1.37,180)
    for x in [-6.81,-4.73,-2.6,-.55]:
        sash(x,1.6,.81,180,.77,1.35)
    for x in [-6.68,-4.89,-.83]:
        sash(x,-3.46,.72,0,.83,1.5)
    for y in [4.28,6.05,7.88]:
        sash(-13.78,y,-.27,-90,.77,1.46)
    for y in [4.38,6.47]:
        sash(-7.77,y,.64,90,.72,1.37)
    for x in [-11.51,-8.97]:
        sash(x,11.06,.73,180,.82,1.33)
    # South entrance with open east end and shallow porch roof.
    B(4.73,10.09,-8.05,-6.02,.39,.58,'wood',honey)
    h.extrude([(-8.23,3.58),(-5.99,3.83),(-5.99,4.02),(-8.23,3.77)],
              4.52,10.31,'roof_membrane','#49443c')
    B(4.57,10.25,-8.19,-8,3.42,3.62,'wood','#e5c996')
    for x in [4.9,7.32,9.93]:
        B(x-.073,x+.073,-8.008,-7.86,-.37,3.58,'wood',honey)
    for z in [.66,1.52]:
        B(4.88,9.96,-8.04,-7.83,z,z+.08,'wood','#bf905d')
    if not lod:
        for j in range(31):
            x = 5.05+j*.157
            if abs(x-7.32)>.13:
                B(x-.024,x+.024,-7.98,-7.91,.74,1.52,'wood','#dbc18f')
                B(x-.043,x+.043,-8,-7.9,1.01,1.24,'wood','#cab17e')
            B(x-.038,x+.038,-7.96,-7.88,-.32,.39,'wood','#c0a375')
    for j in range(1,4):
        B(10.09+.3*(j-1),10.09+.3*j,-7.67,-6.62,-.4,.58-j*.162,'wood','#9f835d')
    for x,y,z in [(7.38,-6.02,.58),(-2.88,-3.46,.19)]:
        B(x-.51,x+.51,y-.06,y+.02,z,z+2.13,'wood','#804f32')
        for u in [x-.54,x+.54]:
            B(u-.064,u+.064,y-.17,y+.04,z,z+2.22,'wood',milk)
        B(x-.67,x+.67,y-.19,y+.03,z+2.22,z+2.35,'wood',ivory)
        if not lod:
            for v in [.21,.92,1.55]:
                B(x-.39,x+.39,y-.092,y-.049,z+v,z+v+.43,'wood','#69432e')
            h.tube((x+.414,y-.06,z+1.04),(x+.414,y-.2,z+1.04),.046,slot='metal',color=honey)
    B(-7.66,.06,-5.4,-3.46,.035,.19,'wood','#95836a')
    for x in [-7.45,-4.27,-.08]:
        B(x-.068,x+.068,-5.34,-5.2,-1.64,2.79,'wood',honey)
    for j in range(1,4):
        B(-3.44,-2.32,-5.4-.31*j,-5.4-.31*(j-1),-.94,.19-.164*j,'wood','#8c7762')
    # A short sloped stone apron joins the level stair to the crossfall.
    lip = [(-3.44,-6.33,-.466),(-2.32,-6.33,-.466)]
    toe = [(-3.44,-7.55,-.642),(-2.32,-7.55,-.531)]
    h.poly([toe[0],toe[1],lip[1]],'stone',stone)
    h.poly([toe[0],lip[1],lip[0]],'stone',stone)
    for j,sign in [(0,-1),(1,1)]:
        h.poly([lip[j],toe[j],(*toe[j][:2],-.75),(*lip[j][:2],-.75)][::sign],
               'stone',stone)
    for x in [-6.9,-.83]:
        B(x-.067,x+.067,-3.78,-3.63,-1.67,.035,'wood',stone)
    for x in [4.94,9.94]:
        B(x-.087,x+.087,-6.28,-6.12,-.35,.39,'wood',honey)
    if not lod:
        for y in [-5.86,2.76]:
            B(13.05,13.16,y-.065,y+.065,.48,4.37,'wood',milk)

        B(-10.68,-10.26,11.04,11.19,.34,.93,'metal','#696860')
        for j in range(5):
            B(-10.64,-10.30,11.19,11.24,.4+.091*j,.44+.091*j,'metal',dark)
        B(5.94,6.13,-6.25,-6,1.89,2.19,'metal','#393931')
        B(5.98,6.09,-6.27,-6.25,1.94,2.14,'lit_glass','#ebd392')
        for x in [1.7,12.97]:
            B(x-.055,x+.055,-6.14,-6.01,.47,4.35,'wood',milk)
        for x in [4.9,7.32,9.93]:
            for z in [.58,3.26]:
                B(x-.101,x+.101,-8.028,-7.84,z,z+.143,'wood','#ddc290')
        for x in [1.89,12.76]:
            h.tube((x,-6.18,-.19),(x,-6.18,4.31),.053,n=8,slot='metal',color='#beb9a8')
    m.add(h,yaw=math.radians(-4.45))
