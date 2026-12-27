"""Whately • curved pavilion. Surveyed roofs, inferred openings. See research/na312-275.md."""
NAME = "curved_pavilion"
# Vertical placement against the sampled game terrain.
SEAT = {"na312-275": -0.14}
IDS = ["na312-275"]
roof, wall = "#967a67", "#b9b0a1"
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

    def gable(x, X, y, Y, ridge, peak, south, north, color=roof, footing=-.55):
        # Section running west to east, asymmetric pitches allowed
        box(x, X, y, Y, footing, min(south, north)-.14, siding, wall)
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

    # Curved western pavilion. Keep every survey chord at both eave and foundation.
    arc = b['ring'][:28]+[b["ring"][-1]]
    apex = (-10.84,12.32,4.86)
    for i,(x,y) in enumerate(arc):
        u,v = arc[i-1]
        shell.poly([(u,v,-1.5),(x,y,-1.5),(x,y,2.79),(u,v,2.79)],siding,wall)
        plane([(u,v,2.93),(x,y,2.93),apex],'#55565a')
        if i in [20,22,23,24,25,26]:
            opening((x+u)/2,(y+v)/2,math.degrees(math.atan2(y-v,x-u)),1.17,.74,1.53)
    box(-14.71,-13.79,15.97,16.97,3,5.39,'stone','#978f81')
    # Diagonal hall with brown twin pitches, masonry vent near the southern end
    hall = Mesh()
    outer = shell
    shell, box = hall, hall.box
    gable(-10.31,10.28,-6.2,6.16,-.2,4.92,2.81,2.79,'#977b68', footing=-1.5)
    for x in [-8,-5.7,-2.3,.1,2.6,5.5,8.21]:
        opening(x,6.16,180,1.23,.71,1.58)
    for x in [-8.3,-6,-1.31,1.22]:
        opening(x,-6.2,0,1.06,.81,1.35)
    opening(-3.66,-6.2,0,1.19,.30,2.16,True)
    opening(10.28,1.82,90)
    box(3.55,4.3,-1,.04,4,5.55,'stone','#8c837a')
    shell,box = outer,outer.box
    shell.add(hall,(3.12,.84,0),math.radians(-34.9))
    # Link and higher south range
    gable(2.69,9.19,-10.47,-5.42,-7.1,4.27,3.46,3.76)
    gable(1.59,10.49,-23.81,-14.48,-18.51,8.96,7.18,7.22)
    gable(2.73,10.53,-14.48,-10.45,-13.78,7.22,6.93,6.04)
    for y in [-21.87,-18.43,-15.98,-12.45]:
        opening(10.49 if y<-14.48 else 10.53,y,90)
        opening(10.49 if y<-14.48 else 10.53,y,90,sill=4.08)
    for x in [3.06,5.94,8.93]:
        opening(x,-23.81,0,1.17,4.26)
        opening(x,-23.81,0,1.08,.98)
    for y in [-21.68,-18.53,-15.81]:
        opening(1.59,y,-90,1.02,4.15,1.53)
    opening(1.59,-18.5,-90,3.74,.14,2.64,True)
    opening(2.73,-12.42,-90,1,.29,2.1,True)
    opening(2.69,-8.1,-90,1.62,.86)
    m.add(shell, yaw=math.radians(0))
