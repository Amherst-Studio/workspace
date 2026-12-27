"""Brick offices. Card 3949 galleries and B24 stepped ridge. Designed tenant bays and entries."""
NAME = 'south_amherst_15256'
IDS = ['toa-15256']

import math
from mesh import Mesh


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    quarter = math.pi / 2

    def elevation(x, y, turn, length, height, openings, material, color, sill=-1.2):
        """Cut the wall around the scheduled lights, in metres along the face."""
        face = Mesh()
        f = face.box
        if lod:
            f(0, length, 0, .1, sill, height, material, color, skip='blr')
            for a, c, z, h, kind in openings:
                face.poly([(a,-.02,z),(c,-.02,z),(c,-.02,h),(a,-.02,h)], 'glass', glass)
            house.add(face, (x, y, 0), turn * quarter)
            return
        edges = sorted({0, length, *[u for left, right, *_ in openings for u in (left, right)]})
        for a, c in zip(edges, edges[1:]):
            z = sill
            for left, right, bottom, head, *_ in sorted(openings, key=lambda r: r[2]):
                if left <= a and c <= right:
                    if bottom > z:
                        f(a, c, 0, .16, z, bottom, material, color, skip='blr')
                    z = head
            if height > z:
                f(a, c, 0, .16, z, height, material, color, skip='blr')
        for a, c, z, h, kind in openings:
            center = (a + c) / 2
            door = kind == 'door'
            f(a, c, .13, .17, z, h, 'glass', glass)
            for u in (a, c):
                f(u-.045, u+.045, -.055, .135, z, h, 'paint', trim)
            f(a-.08, c+.08, -.095, .14, z-.06, z+.025, 'concrete' if door else 'paint', trim)
            f(a-.07, c+.07, -.075, .14, h-.04, h+.09, 'paint', trim)
            if door:
                f(a+.045, c-.045, .03, .12, z+.03, z+.35, 'paint', leaf)
                f(a+.04, c-.04, .02, .12, z+.95, z+1.05, 'paint', leaf)
                f(c-.17, c-.14, -.08, .03, z+.92, z+1.24, 'metal', '#c5ad76')
                f(c-.36, c-.06, .01, .125, h-.15, h-.055, 'metal', '#787571')
                f(a-.06, c+.06, -.39, .01, -1.15, z-.05, 'concrete', '#a19c90')
                f(a-.32, a-.14, -.19, 0, h-.33, h-.04, 'lit_glass', '#f4ddb0')
                f(a-.36, a-.10, -.22, .01, h-.04, h+.025, 'metal', '#45413b')
            else:
                f(center-.036, center+.036, .015, .13, z, h, 'paint', trim)
                f(a, c, .025, .13, h-.43, h-.38, 'paint', trim)
                f(a-.1, c+.1, -.085, 0, h+.09, h+.24, 'brick', '#774435')
        house.add(face, (x, y, 0), turn * quarter)

    glass, trim, leaf = '#304653', '#dfdac9', '#31534e'
    brick = ('brick', '#9f624e')
    # Courtyard and road galleries break forward at the taller middle range.
    for south, north, west, east, ridge, bays in [
            (-32, -14, -5.92, 6.42, 9.41, 6),
            (-14, 14, -6.61, 7.04, 9.79, 10),
            (14, 32.17, -6.01, 6.42, 9.41, 6)]:
        length = north - south
        for sign in (-1, 1):
            x = east if sign == 1 else west
            lights = []
            for j in range(bays):
                u = (j+.5)*length/bays
                lights.append((u-.76,u+.76,3.77,5.39,'pair'))
                if j in ((1,4) if bays==6 else (1,4,8) if sign>0 else (2,5,7)):
                    lights.append((u-.54,u+.54,.17,2.38,'door'))
                else:
                    lights.append((u-.81,u+.81,.79,2.38,'pair'))
            elevation(x, south if sign>0 else north, sign, length, 6.01, lights, *brick)
            # Lean-to roofs above covered walks.
            walk = Mesh()
            walk.extrude([(0,3.16),(1.89,2.67),(1.89,2.85),(0,3.34)],
                         .01,length-.01,'roof_seam','#686f69')
            walk.box(.02,length-.02,1.75,1.91,2.56,2.82,'paint',trim)
            walk.box(0,length,0,1.9,-.6,.095,'concrete','#ada797')
            for j in range(bays+1):
                u = .23 + (length-.46)*j/bays
                walk.box(u-.1,u+.1,1.46,1.66,.61 if not lod else .095,2.83,'paint',trim)
                if not lod:
                    walk.box(u-.18,u+.18,1.38,1.74,.095,.54,*brick)
                    walk.box(u-.21,u+.21,1.35,1.77,.54,.62,'concrete','#b3b2a3')
                    walk.box(u-.19,u+.19,1.39,1.73,2.42,2.61,'paint',trim)
            if not lod:
                for u in (.18,length-.18):
                    walk.box(u-.065,u+.065,1.67,1.8,.1,2.64,'metal','#7d827c')
            house.add(walk,(x,north if sign>0 else south,0),-sign*quarter)
        roof = Mesh()
        roof.extrude([(west,5.99),(east,5.99),(.28,ridge-.13)],south,north,*brick)
        roof.extrude([(west-.49,5.89),(.28,ridge-.17),(east+.49,5.89),
                      (east+.49,6.08),(.28,ridge),(west-.49,6.08)],
                     south-.24,north+.24,'roof_asphalt','#787976')
        house.add(roof,yaw=-quarter)
    for y, x, turn in [(-32,-5.92,0),(32.17,6.42,2)]:
        lights = [(u-.8,u+.8,z,z+1.49,'pair') for u in (1.7,4.63,7.78,10.68)
                  for z in (.87,3.78)]
        elevation(x,y,turn,12.34 if not turn else 12.43,6.01,lights,*brick)
        for j in range(8 if not lod else 1):
            z = 6.64 + j*.105
            box(-.5,1.04,y-.09,y+.09,z,z+(.06 if not lod else .8),'metal','#565853')
        box(-6.1,1.91,min(y,y+(-1.6 if y<0 else 1.25)),max(y,y+(-1.6 if y<0 else 1.25)),
            2.72,2.94,'roof_seam','#686f69')
        for u in (-5.62,-2.2,1.55):
            v = y+(-1.36 if y<0 else 1.05)
            box(u-.12,u+.12,v-.12,v+.12,-.43,2.72,'paint',trim)
    for y in (-14,14):
        for x in (-6.61,6.42):
            box(x-.026,x+.715,y-.09,y+.09,-.68,6.01,*brick)
    box(-.23,.79,-1.45,1.45,9.32,10.02,'metal_panel','#87877e')
    for y in (-27,-24,-17,18,25,29):
        house.tube((-3,y,7.42),(-3,y,8.37),.13,n=6,slot='metal',color='#575c5e')
    m.add(house,yaw=math.radians(-6.98))
