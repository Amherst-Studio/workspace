"""Whately • paired hips. Surveyed roofs, inferred openings. See research/na312-279.md."""
NAME = "paired_hips"
# Vertical placement against the sampled game terrain.
SEAT = {"na312-279": -0.35}
IDS = ["na312-279"]
roof, wall = "#78746e", "#d6cec0"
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


    # Main house, hipped rear bay and lower carriage wing
    box(-6.46,5.72,-11.92,3.78,-2.55,5.96,siding,wall)
    A,B,C,D = (-6.54,-11.99,6.1),(5.8,-11.99,6.1),(5.8,3.84,6.1),(-6.54,3.84,6.1)
    L,H = (-.32,-6.7,10),(-.32,-2.54,10)
    for face in [[A,B,L],[B,C,H,L],[C,D,H],[D,A,L,H]]:
        plane(face)
    box(-4.18,3,-15.14,-11.92,-2.55,5.27,siding,wall)
    a,b,c,d = (-4.28,-15.23,5.41),(3.1,-15.23,5.41),(3.1,-10.36,5.41),(-4.28,-10.36,5.41)
    r,t = (-.47,-13.26,7.28),(-.47,-10.36,7.19)
    for face in [[a,b,r],[b,c,t,r],[d,a,r,t]]:
        plane(face)
    box(-4.7,6.5,6.43,14.91,-2.55,3.21,siding,wall)
    a,b,c,d = (-4.8,6.34,3.35),(6.6,6.34,3.35),(6.6,15,3.35),(-4.8,15,3.35)
    r,t = (-1.3,10,6.13),(2.26,10,6.13)
    for face in [[a,b,t,r],[b,c,t],[c,d,r,t],[d,a,r]]:
        plane(face)
    # Cross ridge over the link
    box(-3.43,3,3.78,6.43,-2.55,3.23,siding,wall)
    plane([(-3.54,3.4,3.36),(-.94,3.4,5.54),(-.94,9,5.54),(-3.54,9,3.36)])
    plane([(-.94,3.4,5.54),(3.06,3.4,3.36),(3.06,9,3.36),(-.94,9,5.54)])
    box(2.36,3.04,-12.45,-11.55,5,9.17,'brick','#895846')
    for x in [-1.9,2.68]:
        opening(x,14.91,180,3.56,.16,2.64,True)
    opening(-3.43,5.13,-90,1,.35,2.11,True)
    for y in [8,10.8,13.5]:
        opening(6.5,y,90,.86,1.3,1.12)
    opening(-4.7,11,-90,1.2)
    for z in [1,3.93]:
        for y in [-10,-7,-3.6,.05,2.18]:
            opening(-6.46,y,-90,.96,z)
            opening(5.72,y,90,1.02,z)
        for x in [-2.88,1.72]:
            opening(x,-15.14,0,1.16,z)
        opening(4.48,3.78,180,1,z)
        opening(-5,3.78,180,1,z)
    opening(-.59,-15.14,0,1.42,.19,2.28,True)
    opening(-.59,-15.14,0,1.3,3.93)
    if not lod:
        for x in [-6.34,5.6]:
            for y in [-12.02,3.87]:
                shell.tube((x,y,.15),(x,y,6),.068,color=trim)
    m.add(shell, yaw=math.radians(19.8))
