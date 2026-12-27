"""Whately • enclosed south yard. Surveyed roofs, inferred openings. See research/na312-304.md."""
NAME = "enclosed_south_yard"
# Vertical placement against the sampled game terrain.
SEAT = {"na312-304": 0.12}
IDS = ["na312-304"]
roof, wall = "#716960", "#d8cdb7"
siding, surface = "clapboard", "roof_asphalt"
import math
from mesh import Mesh


def build(b, lod, m, pieces):
    shell = Mesh()
    trim = '#e0daca'
    dark = '#383b39'
    box = shell.box

    def plane(points, color=roof):
        # Upward winding, fascia and closed soffit
        low = [(x, y, z-.14) for x, y, z in points]
        shell.poly(points, surface, color)
        shell.poly(low[::-1], 'paint', trim)
        for i in range(len(points)):
            shell.poly([low[i-1], low[i], points[i], points[i-1]], 'paint', trim)

    def opening(x, y, angle, w=1, sill=.95, h=1.44, door=False):
        if lod:
            return
        frame = Mesh()
        def part(a, b, c, d, front, color=trim, material='paint'):
            frame.box(a, b, -front, .015, c, d, material, color, skip='b')
        l, r = -w/2, w/2
        part(l+.025, r-.025, .02, h-.02, .04, dark if door else '#354857', 'wood' if door else 'glass')
        for u in (l, r):
            part(u-.052, u+.052, 0, h, .145)
        part(l-.09, r+.09, h, h+.11, .16)
        part(l-.1, r+.1, -.08, 0, .2, '#aaa699')
        if door:
            if w > 3:
                part(l-.1, r+.1, -.41, -.08, .22, '#928c82', 'concrete')
                for u in (l/2, r/2):
                    part(u-w*.23,u+w*.23,.08,h-.08,.065,wall,"board_batten")
                    for z in [.23,h-.31]:
                        part(u-w*.21,u+w*.21,z,z+.11,.095,dark,"metal")
                shell.add(frame,(x,y,sill),math.radians(angle))
                return
            part(l+.12, r-.12, .86, h-.13, .06, '#435465', 'glass')
            part(r-.16, r-.1, .79, .96, .135, '#b69a63', 'metal')
            part(l-.18, r+.18, -.45, -.08, .54, '#928c82', 'concrete')
            part(r+.21, r+.36, 1.63, 1.91, .19, dark, 'metal')
        else:
            part(-.018, .018, .03, h-.03, .078)
            part(l, r, h/2-.035, h/2+.035, .092)
        shell.add(frame, (x, y, sill), math.radians(angle))

    def gable(x, X, y, Y, ridge, peak, south, north, color=roof):
        # Section running west to east, asymmetric pitches allowed
        box(x, X, y, Y, -2.55, min(south, north)-.14, siding, wall)
        for a, z, v, Z in [(y, south, ridge, peak), (ridge, peak, Y, north)]:
            plane([(x-.16,a,z), (X+.16,a,z), (X+.16,v,Z), (x-.16,v,Z)], color)
            base = min(south, north)-.14
            for u in (x, X):
                face = [(u,a,base), (u,v,base), (u,v,Z-.14), (u,a,z-.14)]
                face = list(dict.fromkeys(face))
                shell.poly(face if u == X else face[::-1], siding, wall)
        if south != north:
            a = y if south > north else Y
            face = [(x,a,min(south,north)-.14),(X,a,min(south,north)-.14),(X,a,max(south,north)-.14),(x,a,max(south,north)-.14)]
            shell.poly(face if a==y else face[::-1], siding, wall)
        if not lod:
            shell.tube((x,ridge,peak), (X,ridge,peak), .085, slot='metal', color=color)
            for a in [y, Y]:
                box(x+.02, X-.02, a-.08, a+.08, (south if a==y else north)-.22, (south if a==y else north)-.09, 'metal', trim)

    # North/south ell, gable above the opening into the yard
    gable(-6.87,2.37,-.04,7.11,3.78,7.19,4.49,4.91)
    for y in [-5.37,-3.14,-1.17]:
        opening(y,7.11,180,.81)
        opening(y,-.04,0,.96,1.24)
    opening(-6.87,3.69,-90,1.03,4.62,1.27)
    ell = shell
    shell = Mesh()
    shell.add(ell,yaw=math.pi/2)
    box = shell.box
    # Long main pitch and shallow offset eaves
    gable(-2.6,12.59,3.18,10.49,6.04,8.93,6.75,5.93)
    box(-4.93,3.27,2.37,3.18,-2.55,6.12,siding,wall)
    box(-4.93,-2.6,3.18,5.31,-2.55,6.06,siding,wall)
    box(.04,3.27,.89,2.37,-2.55,6.08,siding,wall)
    plane([(-4.98,2.35,6.31),(3.35,2.35,6.31),(3.35,3.28,6.62),(-4.98,3.28,6.62)])
    plane([(-4.99,3.28,6.62),(-2.56,3.28,6.62),(-2.56,5.36,6.28),(-4.99,5.36,6.28)])
    plane([(-.03,.81,6.18),(3.35,.81,6.18),(3.35,2.35,6.31),(-.03,2.35,6.31)])
    gable(12.59,15.45,4.39,9.52,6.71,7.22,4.38,4.37)
    for x in [1.4,7.91]:
        box(x,x+.64,5.37,6.22,8.1,9.42,'brick','#77594f')
    for z in [1,3.98]:
        for x in [-.9,1.53,4.08,6.64,9.09,11.44]:
            opening(x,10.49,180,.91,z)
        for x in [4.67,6.61,8.52,10.83]:
            opening(x,3.18,0,1.09,1.61 if z==1 else z)
    opening(15.45,6.87,90,1.36,1.02,2.27,True)
    opening(13.87,4.39,0,.87,1.66)
    opening(13.87,9.52,180,.87,1.54)
    opening(1.81,.89,0,1.1,.67,2.13,True)
    opening(-2.6,7.81,-90,1.21)
    # Open southern rectangle. Only the narrow canopy at the north is roofed.
    plane([(-7.13,-8.86,3.03),(.04,-8.86,3.03),(.04,-6.82,3.61),(-7.13,-6.82,3.61)])
    for x in [-6.96,-.13]:
        box(x-.075,x+.075,-8.72,-8.57,-.31,3,'wood',trim)
    opening(-3.74,-6.87,0,1.81,.69,2.29,True)
    # Raised deck reads 0.60 m consistently, well below the perimeter returns.
    box(-13.4,.09,-12.77,-8.07,-2.2,.6,'concrete','#b5afa2')
    box(-7.11,.04,-8.07,-6.87,-2.2,.6,'concrete','#b5afa2')
    box(-13.4,-13.17,-12.77,-8.07,.6,2.33,'wood','#aaa093')
    box(-13.17,.09,-12.77,-12.51,.6,2.34,'wood','#aaa093')
    box(-.15,.09,-12.51,-8.87,.6,2.21,'wood','#aaa093')
    box(-13.17,-7.12,-8.35,-8.07,.6,2.37,'wood','#aaa093')
    if not lod:
        for x in [-13.3,-11,-8.9,-6.7,-4.5,-2.3,-.05]:
            box(x-.08,x+.08,-12.84,-12.78,.48,2.42,'wood',trim)
        for z in [.83,2.35]:
            box(-13.42,.11,-12.89,-12.83,z,z+.074,'wood',trim)
    m.add(shell, yaw=math.radians(5.25))
