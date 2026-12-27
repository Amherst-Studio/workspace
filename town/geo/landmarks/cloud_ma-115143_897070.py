"""Atkins utility hall. Measured plan and longitudinal roof from town geometry.
Amherst card 4069 (https://gis.amherstma.gov/images/cards/4069.pdf)
shows the 2011 utility wing and unfinished loft. Truck court inferred from
orthophotos. Designed loading leaves, shingle bays, vents and staff doors.
"""
from math import atan2, pi
from mesh import Mesh

NAME = 'atkins_utility_hall'
IDS = ['ma-115143_897070']
CEDAR, FASCIA, IRON = '#945746', '#e0caa5', '#413d37'
GLASS, OLIVE = '#354b50', '#48594d'


def build(b, lod, m, pieces):
    hall = Mesh()
    length, width = 14.85, 9.56
    peak, crest = .06, 7.91
    for sign, height in ((-1, 4.69), (1, 4.74)):
        edge = sign * (width + .28)
        lip = height - .095
        hall.extrude([(peak, crest), (edge, lip), (edge, lip-.17),
                      (peak, crest-.17)], -15.12, 15.12, 'roof_asphalt', '#a39075')
        hall.box(-15.14, 15.14, edge-.055, edge+.055, lip-.2, lip, 'metal', FASCIA)
        if not lod:
            for x in (-14.62, 14.62):
                hall.tube((x, sign*9.68, .18), (x, sign*9.68, lip-.12),
                          .069, n=8, slot='metal', color=IRON)
                hall.tube((x, sign*9.68, .18), (x, sign*10.02, .09),
                          .069, n=8, slot='metal', color=IRON)
    hall.box(-15.14, 15.14, peak-.115, peak+.115, crest-.05, crest+.045,
             'roof_asphalt', '#87745f')

    def elevation(at, yaw, half, left, right, ridge, openings):
        wall = Mesh()
        box = wall.box
        def panel(x, w, a, z, depth, col, mat='paint', back=0):
            box(x-w/2, x+w/2, -depth, -back, a, z, mat, col, skip='b')

        def field(a, z, low, high):
            if z > a and high > low:
                wall.poly([(a,0,low), (z,0,low), (z,0,high), (a,0,high)],
                          'wall_shingle', CEDAR)
        h = min(left, right)-.2
        panel(0, 2*half, -1.2, .18, .018, '#82786b', 'concrete', -.12)
        cursor = -half
        for x, w, sill, head, kind in openings:
            a, z = x-w/2, x+w/2
            field(cursor, a, .18, h)
            field(a, z, .18, sill)
            field(a, z, head, h)
            cursor = z
            col = dict(dock='#ad9f83', sash=GLASS, staff=OLIVE, grille=IRON)[kind]
            panel(x, w+.02, sill, head, -.11, col,
                  'glass' if kind=='sash' else 'metal_panel', -.17)
            for j in (a, z):
                panel(j, .114, sill, head, .07, FASCIA, back=-.14)
            panel(x, w+.24, head-.04, head+.11, .09, FASCIA, back=-.14)
            panel(x, w+.16, sill-.06, sill+.04, .12, IRON, 'metal', -.145)
            if lod:
                continue
            if kind=='dock':
                for k in range(1,8):
                    t = sill + k*(head-sill)/8
                    panel(x, w-.13, t-.015, t+.015, -.085, '#756956','metal',-.112)
                for dx in (-1.1, 0, 1.1):
                    panel(x+dx, .8, 1.61, 2, -.07, IRON, 'metal', -.11)
                    panel(x+dx, .71, 1.66, 1.95, -.055, GLASS,'glass',-.075)
                panel(x,w-.18,.205,.302,-.05,IRON,'metal',-.11)
                for dx in (-.62,.62):
                    panel(x+dx,.236,.56,.632,-.036,IRON,'metal',-.11)
                    panel(x+dx,.15,.58,.612,-.017,'#b3a890','metal',-.046)
                for j in (a-.27,z+.27):
                    wall.tube((j,-.46,-.5),(j,-.46,1.05),.092,n=10,slot='metal',color='#e1a538')
                    wall.tube((j,-.46,.72),(j,-.46,.85),.098,n=10,slot='metal',color=IRON)
            elif kind=='staff':
                panel(x,.67,1.09,2.04,-.075,FASCIA,back=-.11)
                panel(x,.58,1.15,1.98,-.06,GLASS,'glass',-.08)
                panel(x,.87,.235,.425,-.09,'#a39d8d','metal',-.11)
                panel(x-.22,.32,2.057,2.133,-.04,IRON,'metal',-.11)
                panel(x-.22,.24,2.087,2.115,.003,'#b0a79a','metal',-.056)
                panel(x+.32,.08,.87,1.07,-.035,IRON,'metal',-.11)
                panel(x+.26,.18,.94,.98,.03,FASCIA,'metal',-.045)
                panel(x,1.51,-.55,sill-.035,.92,'#a39d8d','concrete')
                panel(x-.79,.18,1.86,2.18,.16,IRON,'metal')
                panel(x-.79,.26,2.17,2.215,.238,IRON,'metal')
                panel(x-.79,.14,1.9,2.11,.2,'#ffe0a0','lit_glass',.15)
                panel(x-.79,.19,1.967,1.988,.218,IRON,'metal',.17)
                panel(x,1.63,2.52,2.63,.63,OLIVE,'metal')
                for j in (x-.64,x+.64):
                    wall.tube((j,0,2.23),(j,-.51,2.52),.03,n=6,color=IRON)
            elif kind=='sash':
                for dx in (-w/6,w/6):
                    panel(x+dx,.046,sill,head,-.04,FASCIA,back=-.112)
                panel(x,w-.12,head-.31,head-.27,-.03,FASCIA,back=-.09)
            else:
                for k in range(6):
                    t=sill+.08+k*.14
                    panel(x,w-.13,t,t+.063,.035,OLIVE,'metal',-.11)
        field(cursor, half, .18, h)
        if ridge is not None:
            wall.poly([(-half,0,h),(half,0,h),(half,0,right-.11),
                       (ridge,0,crest-.11),(-half,0,left-.11)],'wall_shingle',CEDAR)
            panel(ridge,2.3,5.46,6.78,.055,FASCIA)
            panel(ridge,2.1,5.56,6.68,.075,IRON,'metal')
            if not lod:
                for k in range(9):
                    t=5.6+.12*k
                    panel(ridge,2.06,t,t+.066,.14,OLIVE,'metal',.07)
        else:
            field(-half,half,h,left-.09)
        for j in (-half+.075,half-.075):
            panel(j,.15,.18,h,.045,FASCIA)
        hall.add(wall,at,yaw)

    elevation((0,-width,0),0,length,4.69,4.69,None,
              [(-12,2.1,2.65,3.58,'sash'),(-8,3.6,.16,3.94,'dock'),
               (-2.9,3.6,.16,3.94,'dock'),(1.6,1.08,.16,2.31,'staff'),
               (5.8,2.7,2.53,3.46,'sash'),(11,3.9,.16,3.94,'dock')])
    elevation((length,0,0),pi/2,width,4.69,4.74,peak,
              [(-6.6,2.3,1.23,2.56,'sash'),(-3,1.7,1.23,2.56,'sash'),
               (.35,2.3,1.23,2.56,'sash'),(5.75,2,2.73,3.63,'grille')])
    elevation((0,width,0),pi,length,4.74,4.74,None,
              [(x,2.36,2.82,3.75,'sash') for x in (-11.7,-7.2,-2.7,5.8,10.3)])
    elevation((-length,0,0),-pi/2,width,4.74,4.69,-peak,
              [(-6,2.5,2.51,3.41,'grille'),(.55,1.05,.16,2.31,'staff'),
               (4.4,3.3,.16,3.78,'dock')])
    if not lod:
        for x,y in ((-10,-4.6),(4,-4.6),(11,-4.6),(-5,6.2)):
            z=crest-abs(y-peak)*.336
            hall.tube((x,y,z-.27),(x,y,z+.39),.105,n=8,slot='metal',color=IRON)
            hall.tube((x,y,z+.38),(x,y,z+.48),.18,.09,n=8,slot='metal',color=FASCIA)
    m.add(hall,yaw=atan2(.8086,.5884))
