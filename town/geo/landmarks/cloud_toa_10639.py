"""Surveyed cross gables and low returns. Finished bays and glazing designed for a 1997 contemporary."""
from math import pi, atan
from mesh import Mesh

IDS = ['toa-10639']
NAME = 'School contemporary with twin drive bays'
WALL, TRIM, ROOF = '#a3aea4', '#f2ead8', '#555556'
GLASS, CEDAR = '#364854', '#8c4932'


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    def slope(mesh, a, h, c, k, left, right):
        mesh.extrude([(a,h), (c,k), (c,k-.16), (a,h-.16)],
                     left, right, 'roof_asphalt', ROOF)
        if not lod:
            a += .01
            c -= .01
            for x in (left, right-.09):
                mesh.extrude([(a,h-.03), (c,k-.03), (c,k-.22), (a,h-.22)],
                             x-.008, x+.098, 'paint', TRIM)

    for y in (-5.78, 5.78):
        slope(house, 0, 10.36, y, 6.03, -9.48, 9.44)
        box(-9.49,9.45,y-.06,y+.06,5.83,6.01,'paint',TRIM)
    house.extrude([(-5.13,6.26),(0,10.24),(5.16,6.26)],-9.13,9.06,'clapboard',WALL)
    cross = Mesh()
    cross.extrude([(-3.32,6.27),(-3.32,7.54),(0,10.04),(3.32,7.54),(3.32,6.27)],
                  -5.13,5.16,'clapboard',WALL)
    for x in (-3.62,3.62):
        slope(cross,0,10.17,x,7.45,-5.51,5.53)
    house.add(cross,yaw=pi/2)

    # Each wall runs left to right as seen outdoors. Leave openings through the siding.
    def wall(x,y,angle,length,top,holes):
        face = Mesh()
        def block(*args):
            if lod and len(args) == 8:
                face.box(*args, skip='budlr')
            else:
                face.box(*args)
        block(0,length,0,.16,-1.2,.32,'concrete','#918d84','lr')
        levels = sorted({.32, top} | {t for _,z,_,h,_ in holes for t in (z,z+h)})
        for low, high in zip(levels,levels[1:]):
            last = 0
            for u,z,w,h,n in sorted(holes):
                if z <= low and high <= z+h:
                    block(last,u-w/2,0,.16,low,high,'clapboard',WALL,'bdulr')
                    last = u+w/2
            block(last,length,0,.16,low,high,'clapboard',WALL,'bdulr')
        for u,z,w,h,n in holes:
            a,c = u-w/2,u+w/2
            if n >= 0:
                block(a,c,.065,.11,z+.012,z+h-.012,'glass' if n else 'wood',GLASS if n else CEDAR)
            else:
                block(a,c,.07,.13,z,z+h,'metal_panel','#ded7c6')
            for i in (a,c):
                block(i-.065,i+.065,-.072,.073,z+.006,z+h-.006,'paint',TRIM)
            block(a-.08,c+.08,-.09,.06,z+h,z+h+.11,'paint',TRIM)
            if n > 0:
                block(a-.08,c+.08,-.13,.08,z-.07,z,'wood',TRIM)
                for j in range(1,n):
                    v = a+j*w/n
                    block(v-.04,v+.04,-.04,.07,z+.006,z+h-.006,'paint',TRIM)
                if not lod:
                    block(a,c,-.01,.055,z+.59*h,z+.59*h+.04,'paint',TRIM)
            elif n < 0 and not lod:
                for j in range(4):
                    for k in range(4):
                        v,t = a+j*w/4+.12,z+.1+k*h/4
                        block(v,v+w/4-.24,.02,.08,t,t+h/4-.2,
                              'glass' if k==3 else 'paint', GLASS if k==3 else TRIM)
            elif not lod:
                block(a+.16,c-.16,.01,.07,z+.87,z+h-.17,'glass',GLASS)
                block(a+.1,a+.16,-.09,.05,z+.81,z+1.14,'metal','#b79659')

        house.add(face,(x,y,0),angle)

    front = []
    for u in (3,15.2):
        front.extend([(u,.32,3.54,2.45,-1),(u,4.19,2.54,1.58,3)])
    front += [(9.1,.65,1.15,2.34,0),(9.1,4.11,2.8,1.93,3)]
    for u in (7.85,10.35):
        front.append((u,.98,.76,1.94,1))
    wall(9.06,5.16,pi,18.19,6.28,front)
    for x,y,angle,positions in [(-9.13,5.16,-pi/2,(1.8,5.1,8.6)),
                                 (9.06,-5.13,pi/2,(1.97,4.97,8.2))]:
        holes = [(u,z,1.62 if j!=1 else .92,1.46,2 if j!=1 else 1)
                 for j,u in enumerate(positions) for z in (1.28,4.26)]
        wall(x,y,angle,10.29,6.29,holes)
    rear = [(u,4.24,2.16,1.49,2) for u in (3.1,7.5,10.87,15.75)]
    rear += [(8.6,.6,2.73,2.31,3),(11.9,1.41,1.3,1.38,2)]
    wall(-9.13,-5.13,0,18.19,6.3,rear)
    for a,c,y in [(-8.36,-3.51,-6.59),(4.41,9.06,-6.22)]:
        wall(a,y,0,c-a,3.43,[((c-a)/2,1.06,3.12,1.78,3)])
        for x in (a,c-.14):
            box(x,x+.14,y+.16,-5.13,-1.2,3.45,'clapboard',WALL)
    slope(house,-7,3.4,-5,3.98,-8.68,9.34)
    slope(house,5,4.31,7.12,3.59,-3.52,3.46)
    box(-3.33,3.27,5.16,6.86,-.4,.64,'stone','#928579')
    for x in (-3.06,-1.94,1.88,3):
        box(x-.11,x+.11,6.49,6.71,.64,3.68,'wood',TRIM)
    # Three treads between the 0.64 m porch and the sloping walk. Keep the
    # landing level and distribute the crossfall over the lower steps.
    for j in range(1, 4):
        y = 6.86 + (j-1)*.33
        left, right = .64-j*.177, .64-j*.167
        step = Mesh()
        step.extrude([(-1.57,-.23),(1.51,-.23),(1.51,right),(-1.57,left)],
                     -y-.33,-y,'stone','#aea698')
        house.add(step,yaw=-pi/2)
    box(-5.26,-4.23,-2.38,-1.19,7,11.18,'brick','#915c48')
    box(-5.35,-4.14,-2.47,-1.1,11.18,11.31,'stone','#b4aba1')
    # Toe heights from the game survey and grading, left to right in
    # house coordinates at y=8.86. Extend the slab below the yard.
    for x, heights in ((6.06, (.006,.021,.013,-.010,-.042)),
                       (-6.14, (-.042,-.044,-.055,-.063,-.070))):
        def slab(*points):
            house.poly(list(points),'concrete','#99958b')
        for j in range(4):
            l = x-1.88+j*.94
            r = l+.94
            a,b = (l,5.14,.321),(r,5.14,.321)
            c,d = (r,8.86,heights[j+1]),(l,8.86,heights[j])
            slab(a,b,c)
            slab(a,c,d)
            sides = [(c,d)]
            if j == 0:
                sides.append((d,a))
            if j == 3:
                sides.append((b,c))
            for u,v in sides:
                slab((*u[:2],-.30),(*v[:2],-.30),v,u)
    # Back landing and four treads down to the lower yard.
    for j in range(5):
        box(-2.29,1.25,-6.49-j*.31,-5.09 if j==0 else -6.18-j*.31,
            -.25,.59-.142*j,'wood','#947660')
    box(-3.26,3.2,6.43,6.78,3.31,3.64,'wood',TRIM)
    for y,d in ((5.16,1),(-5.13,-1)):
        box(-.61,.61,y,y+d*.08,7.21,8.55,'wood',TRIM)
        box(-.51,.51,y+d*.07,y+d*.1,7.31,8.45,'glass',GLASS)
        if not lod:
            box(-.029,.029,y+d*.09,y+d*.14,7.29,8.47,'paint',TRIM)
            box(-.53,.53,y+d*.086,y+d*.13,7.91,7.96,'paint',TRIM)
    if not lod:
        for x in (-3.06,-1.94,1.88,3):
            for z,h in ((.63,.29),(3.15,.16)):
                box(x-.16,x+.16,6.44,6.76,z,z+h,'wood',TRIM)
        for x in (-.81,.73,-3.86,3.78):
            box(x-.06,x+.06,5.15,5.38,2.22,2.54,'metal','#3f4038')
            box(x-.087,x+.087,5.28,5.46,2.26,2.48,'lit_glass','#ffe6ac')
            box(x-.12,x+.12,5.24,5.49,2.48,2.55,'metal','#403c36')
        for x in (-8.95,8.88):
            for y in (-5.13,5.16):
                box(x-.075,x+.075,y-.085,y+.085,.34,5.98,'metal',TRIM)
        for x in (-.28,.2):
            box(x-.18,x+.18,5.08,5.14,.82,1.37,'wood','#733f30')
    m.add(house,yaw=-atan(.299))
