"""Whately • green west range. Surveyed roofs, inferred openings. See research/na312-297.md."""
NAME = "green_west_range"
# Vertical placement against the sampled game terrain.
SEAT = {"na312-297": -0.36}
IDS = ["na312-297"]
roof, wall = "#98938d", "#d4cbb9"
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

    # Green west workshop, narrow link and taller eastern house
    gable(-18.55,-7.6,-8.54,1.58,-4.35,7.64,4.82,4.06,'#536f62')
    gable(-7.6,7.3,.27,6.39,2.64,6.92,5.05,4.74)
    gable(1.66,7.29,-4,.26,-2,4.37,3.79,5.02)
    gable(7.3,17.8,-2.61,6.39,1.72,8.87,6.23,6.27)
    plane([(7.31,-4,3.84),(17.8,-4,3.84),(17.8,-2.6,4.24),(7.3,-2.6,4.24)])
    for x in [7.46,10,12.55,15,17.65]:
        box(x-.08,x+.08,-3.95,-3.79,-1.6,3.78,'wood',trim)
    for x in [8.6,11.25,13.95,16.5]:
        opening(x,-2.61,0,sill=4.02)
        opening(x,6.39,180,sill=3.98)
        opening(x,6.39,180,sill=1.42)
    for x in [8.6,11.25,16.5]:
        opening(x,-2.61,0,sill=1.32)
    opening(13.95,-2.61,0,1.07,.61,2.15,True)
    for y in [-.8,1.8,4.55]:
        opening(17.8,y,90,sill=1.42)
        opening(17.8,y,90,sill=4)
    for x in [-6,-3,0,3.3,5.8]:
        opening(x,6.39,180,sill=1.42)
    opening(-1,.27,0,1,.33,2.1,True)
    opening(4,-4,0,1.6)
    for x in [-16,-13,-10]:
        opening(x,-8.54,0,1.2,1.24,1)
        opening(x,1.58,180,1.2,1.24,1)
    opening(-18.55,-4.4,-90,3.2,-.55,3.42,True)
    opening(-7.6,-4.3,90,3.3,-.13,3.08,True)
    if not lod:
        for x in [-18.45,-7.8,17.69]:
            y = 6.5 if x>0 else -8.65
            shell.tube((x,y,.14),(x,y,6.12 if x>0 else 4.71),.064,color=trim)
        box(-2,-1.28,1.25,2,5.6,7.65,'brick','#895e50')
    m.add(shell, yaw=math.radians(8.86))
