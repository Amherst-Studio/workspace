"""Whately • offset farmhouse. Surveyed roofs, inferred openings. See research/na312-291.md."""
NAME = "offset_farmhouse"
# Vertical placement against the sampled game terrain.
SEAT = {"na312-291": -0.62}
IDS = ["na312-291"]
roof, wall = "#67635d", "#e0d8c9"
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

    # The eastern ridge runs across both western roofs.
    east = Mesh()
    shell, box = east, east.box
    gable(-8,3.93,-15.54,-5.28,-10.93,7.91,5.05,4.59)
    for y in [-6.36,-3.92,.43,2.51]:
        opening(y,-15.54,0,.96,.89,1.55)
        opening(y,-15.54,0,.72,3.21,1.06)
    opening(-1.8,-15.54,0,1.13,-.13,2.18,True)
    for x in [7.46,10.85,13.62]:
        opening(-8,-x,-90,1.09)
        opening(3.93,-x,90,.94)
    opening(-8,-10.85,-90,1,4.71)
    shell = Mesh()
    shell.add(east,yaw=math.pi/2)
    box = shell.box
    gable(-20.62,-11.72,1.6,8.32,5.16,7.15,4.84,5.12,'#928a79')
    gable(-11.72,-2.65,-3.41,2.43,1.64,6.56,2.98,5.82,'#968d80')
    gable(-2.65,5.32,-3.41,2.43,.06,7.39,4.69,5.73)
    # Shallow rear lean-to stops at the return beside the chimney
    plane([(-11.61,2.41,5.91),(-2.72,2.41,5.91),(-2.72,6,3.14),(-11.61,6,3.14)])
    for x in [-11.45,-7.2,-2.92]:
        box(x-.07,x+.07,5.71,5.87,-1.6,3.11,'wood',wall)
    box(1.85,2.53,.17,1,6,8.08,'brick','#82584b')
    opening(-16.22,1.6,0,3.52,.91,3.45,True)
    opening(-20.62,5.2,-90,1.1,4.7,1.09)
    for x in [-18.9,-13.48]:
        opening(x,8.32,180,sill=2.05)
    for x in [-9.8,-7.97,-4.07,-.64,3.42]:
        opening(x,-3.41,0,.96,.84,1.3)
    opening(-6.12,-3.41,0,1.08,.19,2.1,True)
    for x in [-9.2,-4.5,.5,3.23]:
        opening(x,2.43,180,sill=1.23)
    m.add(shell, yaw=math.radians(8.9))
