"""Whately • whately inn. Surveyed roofs, inferred openings. See research/na312-302.md."""
NAME = "whately_inn"
# Vertical placement against the sampled game terrain.
SEAT = {"na312-302": 0.52}
IDS = ["na312-302"]
roof, wall = "#888680", "#e5e3de"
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
    trim = "#edece9"

    # Front is east. Long ridge with the shuttered dining room and upper rooms.
    gable(-9.14,11.04,-9.4,1.6,-4.48,10.19,7.59,7.36)
    for y in [-7.77,-5.81,-3.79,-1.57,1.24,3.23,5.25,7.26,9.32]:
        opening(y,-9.4,0,.94,4.63,1.85)
        if not lod:
            for dx in [-.78,.78]:
                box(y+dx-.2,y+dx+.2,-9.51,-9.43,4.58,6.53,'wood','#242727')
        if y not in [-3.79,-1.57,7.26]:
            opening(y,-9.4,0,1.15,1.46,1.83)
    opening(-2.57,-9.4,0,1.66,.78,2.51,True)
    opening(7.26,-9.4,0,1.38,.6,2.34,True)
    for u in [-7,-4.29,-1.47]:
        opening(-9.14,u,-90,.95,1.52,1.72)
        opening(11.04,u,90,1.12,1.1)
        opening(11.04,u,90,.95,4.56,1.62)
    for y in [2.8,5.52,8.46]:
        opening(y,1.6,180,1.01,5.46,1.45)
    front = shell
    shell = Mesh()
    shell.add(front,yaw=math.pi/2)
    box = shell.box
    # Cross roof at the rear spans the south end of the service court
    gable(-13.76,3.19,-7.73,1.1,-3.38,9.52,7.51,7.42)
    for z in [1.32,4.56]:
        for x in [-12.21,-10.06,-7.84,-5.69,-3.54]:
            opening(x,-7.73,0,1.07,z,1.61)
        for y in [-6.22,-3.57,-.82]:
            opening(-13.76,y,-90,1.11,z,1.62)
    for x in [-12,-9.77]:
        opening(x,1.1,180,.92)
    # Stepped footprint under the low north service roof
    for x,X,y,Y,h in [(-8.6,-1.6,1.1,9.21,5.06),(-6.71,-1.6,9.21,11.22,4.88),(-5.42,-1.6,11.22,12.88,4.69)]:
        box(x,X,y,Y,-2.55,h-.19,siding,wall)
        box(x-.045,X+.045,y-.05,Y+.05,h-.19,h,'roof_membrane','#777471')
    opening(-8.6,5,-90,1.33,-.94,2.25,True)
    opening(-3.4,12.88,180,1.08,-1.22,2.11,True)
    box(-4.66,-3.12,5.3,7.04,5,5.26,'metal','#979690')
    # Veranda wraps the southeast corner. The second storey on the south is enclosed.
    box(-2.07,9.32,-11.04,-9.14,3.98,6.87,siding,wall)
    box(-2.07,-1.6,-9.14,-7.73,-2.55,6.89,siding,wall)
    plane([(-2.11,-11.16,7.02),(9.39,-11.16,7.02),(9.39,-9.04,7.49),(-2.11,-9.04,7.49)])
    plane([(9.4,-9.15,7.5),(10.75,-9.15,7.12),(10.75,-4.78,7.12),(9.4,-4.78,7.5)])
    plane([(9.36,-4.78,7.63),(12.51,-4.78,7.12),(12.51,-.28,7.12),(9.36,-.28,7.63)])
    arc = [(9.31+1.44*math.cos(t*math.pi/16),-9.14-2.02*math.sin(t*math.pi/16)) for t in range(8,-1,-1)]
    for a,b in zip(arc,arc[1:]):
        plane([(*a,7.06),(*b,7.06),(9.31,-9.14,7.51)])
    for z in [.77,4.03]:
        box(-2.08,9.31,-11.07,-9.14,z-.24,z,'wood',trim)
        box(9.4,10.72,-9.14,-4.77,z-.24,z,'wood',trim)
        box(9.4,12.45,-4.77,-.29,z-.24,z,'wood',trim)
        shell.poly([(9.31,-9.14,z)]+[(*p,z) for p in arc],'wood',trim)
        for a,b in zip(arc,arc[1:]):
            shell.poly([(*a,z-.24),(*b,z-.24),(*b,z),(*a,z)],'paint',trim)
    for x,y in [(u,-10.93) for u in [-1.89,.51,2.76,5.07,7.29,9.19]]+[(10.48,-9.85),(10.57,-8.25),(10.57,-6.47),(10.57,-4.91),(12.28,-4.6),(12.28,-.48)]:
        box(x-.096,x+.096,y-.096,y+.096,-2.55,6.96,'wood',trim)
        if not lod:
            for z in [.77,3.55,4.03,6.64]:
                box(x-.15,x+.15,y-.15,y+.15,z,z+.18,'paint','#f0ebde')
    # Second entrance canopy
    box(9.38,11.64,5.29,8.76,4.31,4.56,'roof_asphalt',roof)
    for y in [5.46,8.59]:
        box(11.29,11.48,y-.09,y+.09,-2.55,4.31,'wood',trim)
    if not lod:
        for j in range(3):
            box(12.42+.37*j,12.79+.37*j,-4.27,-.82,-.14,.66-.145*j,'concrete','#99948c')
        for y in [-4.21,-.88]:
            shell.tube((12.42,y,1.62),(13.53,y,1.27),.055,color=trim)
            shell.tube((13.53,y,.28),(13.53,y,1.27),.054,color=trim)
        for x in [-1.85,.48,2.76,5.07,7.29,9.16]:
            box(x-.061,x+.061,-11.13,-11.04,4.09,6.79,'paint',trim)
        for a,b in zip(arc+[(10.67,-6.41),(10.67,-4.77)],arc[1:]+[(10.67,-6.41),(10.67,-4.77)]):
            n = max(2,round(math.dist(a,b)/.148))
            for j in range(n):
                x,y = [u+(v-u)*j/n for u,v in zip(a,b)]
                shell.tube((x,y,4.04),(x,y,4.95),.027,n=6,color=trim)
            for h in [4.12,4.97]:
                shell.tube((*a,h),(*b,h),.058,n=8,color=trim)
        # Sloping southern approach and edge rails
        plane([(-1.97,-12.63,.26),(7.83,-12.63,.77),(7.83,-11.06,.77),(-1.97,-11.06,.26)],'#98938b')
        for j in range(7):
            x = -1.96+1.63*j
            shell.tube((x,-12.54,-.1),(x,-12.54,1.22+.085*j),.063,color=trim)
        for h in [.63,1.23]:
            shell.tube((-1.98,-12.54,h),(7.84,-12.54,h+.51),.067,color=trim)
        # Return rails across balcony and short ground rail to the stairs
        for x,start,end,z in [(12.37,-4.63,-.43,4.03),(10.63,-9.06,-4.83,.77)]:
            count = round((end-start)/.158)
            for i in range(1,count):
                y = start+(end-start)*i/count
                box(x-.024,x+.024,y-.024,y+.024,z+.07,z+.91,'wood',trim)
            for h in [z+.09,z+.95]:
                box(x-.052,x+.052,start,end,h-.04,h+.04,'paint',trim)
        for y in [-8.25,-6.47,-4.91]:
            for z in [3.72,6.8]:
                for dy in [-.32,.32]:
                    shell.tube((10.57,y,z-.46),(10.57,y+dy,z),.054,n=6,color=trim)
        box(9.4,10,6.23,8.3,-.13,.55,'concrete','#938e86')
        for j in range(2):
            box(9.97+j*.36,10.33+j*.36,6.23,8.3,-.13,.52-j*.115,'concrete','#938e86')
        for y in [1.8,4.2,6.1]:
            box(9.51,9.72,y-.52,y+.52,4.32,4.71,'metal','#8f908d')
    m.add(shell, yaw=math.radians(4.5))
