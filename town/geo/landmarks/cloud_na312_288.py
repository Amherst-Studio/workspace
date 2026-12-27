"""Whately • field tobacco barn. Surveyed roofs, inferred openings. See research/na312-288.md."""
NAME = "field_tobacco_barn"
# Vertical placement against the sampled game terrain.
SEAT = {"na312-288": -0.29}
IDS = ["na312-288"]
roof, wall = "#976e5c", "#825042"
siding, surface = "board_batten", "roof_seam"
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

    # Low sun on the south pitch of the long field barn
    gable(-16.4,16.4,-4.85,4.85,-.82,8.43,5.73,4.85)
    for end, angle in [(16.4,90),(-16.4,-90)]:
        opening(end,-.4,angle,4.14,-.32 if end>0 else .59,4.45 if end>0 else 3.54,True)
        if not lod:
            for j in range(9):
                x = end*1.004
                box(x-.04,x+.04,-1.12,0,5.39+j*.12,5.46+j*.12,'wood',dark)
    opening(12.8,-4.85,0,1.17,-.17,2.15,True)
    if not lod:
        for y in [-4.88,4.88]:
            for i in range(16):
                x = -15.5+2*i
                if x>12 and x<14 and y<0:
                    continue
                box(x-.32,x+.32,y-.045,y+.045,.28,4.34,'wood','#683e34')
                for h in [.6,3.92]:
                    box(x-.29,x+.29,y-.063,y+.063,h,h+.085,'metal',dark)
        for x in [-16.49,16.49]:
            box(x-.06,x+.06,-4,3.2,4.29,4.44,'metal',dark)
            box(x-.08,x+.08,-.44,-.36,-.31 if x>0 else .60,4.04,'wood',trim)
        for i in range(-15,16):
            for y,z in [(-4.85,5.73),(4.85,4.85)]:
                shell.tube((i,y,z),(i,-.82,8.43),.024,n=5,slot='metal',color='#754f44')
    m.add(shell, yaw=math.radians(2.24))
