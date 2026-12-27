"""Whately • four ridge house. Surveyed roofs, inferred openings. See research/na312-298.md."""
NAME = "four_ridge_house"
# Vertical placement against the sampled game terrain.
SEAT = {"na312-298": -0.25}
IDS = ["na312-298"]
roof, wall = "#5c5d5b", "#d6cfbf"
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

    # Transverse low southwest return
    gable(-9.72,-2.61,9.3,15.52,12.44,4.54,2.74,2.68)
    opening(-9.72,12.4,-90,3.54,-.35,2.24,True)
    opening(-6.24,9.3,0,.94)
    opening(-5.2,15.52,180,.82)
    wing = shell
    shell = Mesh()
    shell.add(wing,yaw=math.pi/2)
    box = shell.box
    # Steep drops at the two joints on either side of the low neck
    gable(-12.32,-3.88,-3.51,4.77,.02,7.45,4.24,3.19)
    gable(-3.88,.42,-2.23,4.77,.12,5.83,3.58,2.05)
    gable(.42,6.78,-2.23,4.77,.85,7.98,5.33,4.53)
    gable(6.78,16.06,-2.89,4.48,-.25,9.98,7.22,5.36)
    box(5.04,12.46,4.77,6.62,-2.55,3.73,siding,wall)
    box(6.79,12.46,4.48,4.77,-2.55,3.72,siding,wall)
    plane([(5,4.26,4.08),(12.51,4.26,4.08),(12.51,6.7,3.82),(5,6.7,3.82)])
    plane([(6.79,-4.16,3.67),(11.31,-4.16,3.67),(11.31,-2.81,3.94),(6.79,-2.81,3.94)])
    for x in [6.93,9.06,11.18]:
        box(x-.068,x+.068,-4.05,-3.91,-1.6,3.6,'wood',trim)
    box(11.5,12.16,-.55,.15,8.91,11.33,'brick','#8e5945')
    for y in [-1.65,.83,3.02]:
        opening(16.06,y,90,1.04,3.76,1.41)
        opening(16.06,y,90,1.04,.57 if y==.83 else .95,2.18 if y==.83 else 1.41,y==.83)
    for x in [8,10.3,12.76,14.91]:
        opening(x,-2.89,0,1,4.19)
        opening(x,4.48,180,.86,4.13,.93)
    opening(8,-2.89,0,1.07,.45,2.14,True)
    for x in [10.3,12.76,14.91]:
        opening(x,-2.89,0)
    for x in [1.58,3.59,5.6]:
        opening(x,-2.23,0)
        opening(x,-2.23,0,.8,3.46,1.05)
    opening(-1.66,-2.23,0,1.03,.27,2.13,True)
    for x in [-8.3,-6.71,-5.12]:
        opening(x,-3.51,0,.83)
    for x in [-10.6,-7.7,-5.4,1.72,3.65]:
        opening(x,4.77,180,.89,.84,1.13)
    opening(8.1,6.62,180,1.18,.54,2.08,True)
    opening(-12.32,.81,-90,1.2)
    m.add(shell, yaw=math.radians(9.9))
