"""Loading hall with three ridges in Whately.
MEASURED  USGS MA_Western_1_B24, MassGIS aligned to the roof returns.
FOUND  Pale north spine, three stepped dock faces and twin south cross roofs.
See out/research/na312-277.md for sources and remaining uncertainty.
INFERRED  Wall finishes and access from yard layout.
MADE UP  Openings, trim, hardware and services where hidden from above.
"""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_na312_277'
IDS = ['na312-277']
MATERIAL = 'metal_panel'
SIDING = '#d0c9b8'
TRIM = '#596457'
SHUTTER = '#bab7a7'
SIZES = {'entry': (1.06,.07,2.1), 'light': (1.8,1.17,1.21),
         'bay': (4.05,.04,4.3), 'dock': (2.98,1.02,2.74),
         'roll': (3.2,.05,2.94)}
GRADE = {1: 0.38, 2: 0.3, 5: -0.7, 7: -0.78, 9: -0.72, 12: -0.71, 13: -0.55, 14: -0.45, 16: -0.19, 17: -0.25, 18: 0.22, 22: 0.25, 25: 0.45}
OPENINGS = {1: [(5, 'entry')],
 2: [(4, 'roll'), (9, 'entry')],
 5: [(4, 'dock'), (9, 'dock'), (14, 'dock')],
 7: [(3, 'entry'), (8, 'dock'), (14, 'dock'), (19, 'dock')],
 9: [(4, 'dock'), (9, 'dock')],
 12: [(4, 'dock'), (9, 'dock'), (14, 'dock'), (20, 'dock')],
 13: [(6, 'roll')],
 14: [(7, 'entry'), (16, 'light')],
 16: [(6, 'light'), (10, 'light'), (16, 'entry'), (21, 'roll')],
 17: [(5, 'roll'), (12, 'entry')],
 18: [(4, 'light'), (9, 'entry')],
 22: [(2, 'entry')],
 25: [(7, 'light'), (11, 'light'), (15, 'entry'), (29, 'light'), (40, 'entry')]}
# Sill elevations in the survey frame by wall and station. Keep each dock bank level.
SEAT = {"na312-277": -0.31}
SILLS = {
    1: {5: 0.64},
    2: {4: 0.49, 9: 0.53},
    5: {4: 0.37, 9: 0.37, 14: 0.37},
    7: {3: -0.51, 8: 0.37, 14: 0.37, 19: 0.37},
    9: {4: 0.37, 9: 0.37},
    12: {4: 0.37, 9: 0.37, 14: 0.37, 20: 0.37},
    13: {6: -0.21},
    14: {7: 0.28},
    16: {16: 0.56, 21: 0.43},
    17: {5: -0.03, 12: 0.07},
    18: {9: 0.28},
    22: {2: 0.39},
    25: {15: 0.67, 40: 0.58},
}
PIPES = {1: [12], 5: [1], 7: [1, 21], 9: [1], 14: [2, 23], 16: [2, 24], 18: [13], 25: [2, 24, 47]}
VENTS = {13: [3, 10], 17: [8], 25: [22, 36]}



def build(b, lod, m, pieces):
    r = np.array(b['ring'])

    def section(indices, angle, ridge, peak, slope, colour, edges, finish='roof_seam'):
        a = math.radians(angle)
        axis = np.array([math.cos(a), math.sin(a)])
        vertices = [r[i] if isinstance(i, int) else i for i in indices]

        def height(p):
            return peak - slope * abs(p @ axis - ridge)

        # Cut the roof and rake at the measured ridge.
        halves = [[], []]
        for i, p in enumerate(vertices):
            q = vertices[(i + 1) % len(vertices)]
            u, v = p @ axis - ridge, q @ axis - ridge
            halves[int(u > 0)].append(p)
            path = [p]
            if u * v < 0:
                cut = p + (q - p) * u / (u - v)
                path.append(cut)
                for side in halves:
                    side.append(cut)
            path.append(q)
            edge = indices[i]
            if isinstance(edge,int) and (not isinstance(indices[(i+1)%len(indices)],int) or indices[(i+1)%len(indices)] != (edge+1)%len(r)):
                edge = -1
            if not isinstance(edge, int) or (edge != -1 and edge not in edges):
                continue
            length = np.linalg.norm(q - p)
            wall = Mesh()
            base = min(map(height, path)) - .18
            for start, end in zip(path, path[1:]):
                x, y = [np.linalg.norm(t - p) for t in (start, end)]
                h, k = height(start), height(end)
                wall.poly([(x,0,base),(y,0,base),(y,0,k),(x,0,h)], MATERIAL, SIDING)
                if not lod:
                    wall.poly([(x,-.065,h-.16),(y,-.065,k-.16),(y,-.065,k),(x,-.065,h)], 'metal', TRIM)
                    wall.poly([(x,0,h-.16),(y,0,k-.16),(y,-.065,k-.16),(x,-.065,h-.16)], 'metal', TRIM)
                    wall.poly([(x,-.065,h),(y,-.065,k),(y,0,k),(x,0,h)], 'metal', TRIM)
            facade(wall, edge, length, base, lod)
            m.add(wall, (*p,0), math.atan2(*(q-p)[::-1]))
        for side in halves:
            if len(side) >= 3:
                m.poly([(*p,height(p)) for p in side], finish, colour)

    # Long dock slope extends down over the west loading edge.
    section([0,1,2,3,4,5,6,7,8,9,10,19,20,21,22,23,24,25],
            16.5, 6.25, 4.65, .084, '#e6e1d6', range(26))
    section([10,11,12,15,16,17,18,19], 98, -33.12, 8.03, .333, '#ede8dc', range(26))
    section([12,13,14,15], 98, -33.6, 7.32, .332, '#ccc9bb', range(26))
    plant = Mesh()
    for y in (1.2,3.8,6.1):
        plant.box(7.4,8.4,y-.38,y+.38,4.39,4.79,'metal','#827f76')
        plant.box(7.34,8.46,y-.44,y+.44,4.79,4.88,'metal','#d4d0bf')
    m.add(plant,yaw=math.radians(16.5))


def facade(w, edge, length, top, far):
    def face(a, b, low, high, mat, col, y=0):
        if b-a > .001 and high-low > .001:
            w.poly([(a,y,low),(b,y,low),(b,y,high),(a,y,high)],mat,col)

    def panel(a, b, low, high):
        face(a,b,low,min(high,plinth),'concrete','#898378')
        face(a,b,max(low,plinth),high,MATERIAL,SIDING)

    plinth = GRADE.get(edge, 0) + .33
    last = 0
    for center, kind in sorted(OPENINGS.get(edge, [])):
        width, sill, height = SIZES[kind]
        x, y = center - width/2, center + width/2
        z = SILLS.get(edge, {}).get(center, sill + GRADE.get(edge, 0))
        h = z + height
        assert last <= x < y <= length and h < top, (edge,center,h,top,length)
        panel(last,x,-1.35,top)
        panel(x,y,-1.35,z)
        panel(x,y,h,top)
        last = y
        window = kind == 'light'
        door = kind == 'entry'
        mat = 'glass' if window else 'metal_panel'
        col = '#394d55' if window else TRIM if door else SHUTTER
        if far:
            face(x,y,z,h,mat,col)
            continue
        face(x,y,z,h,mat,col,.16)
        for j in (x,y):
            w.box(j-.055,j+.055,-.06,.17,z+.045,h-.055,'metal',TRIM,skip='ud')
        w.box(x-.06,y+.06,-.095,.19,h-.055,h+.065,'metal',TRIM)
        foot = z - (.39 if door else .48 if kind in ('roll', 'bay') else .06)
        w.box(x-.06,y+.06,-.14,.185,foot,z+.045,'concrete','#bcb6a8')
        if window:
            w.box(center-.035,center+.035,.09,.15,z+.05,h-.06,'metal',TRIM)
            w.box(x+.06,y-.06,.08,.14,h-.39,h-.34,'metal',TRIM)
        elif door:
            face(x+.17,y-.17,z+1.03,h-.23,'glass','#354950',.128)
            w.box(y-.14,y-.1,.035,.14,z+.86,z+1.15,'metal','#cdcac0')
            w.box(x+.1,x+.38,.08,.15,h-.16,h-.08,'metal','#4c5256')
            w.box(x-.2,y+.2,-.72,.01,h+.31,h+.42,'metal',TRIM)
            w.box(center-.16,center+.16,-.27,-.02,h+.14,h+.25,'paint','#ede0bf')
        else:
            for k in np.arange(z+.48,h-.15,.48):
                w.box(x+.06,y-.06,.115,.155,k,k+.025,'metal','#696962')
            for j in (x+.32,y-.32):
                face(j-.18,j+.18,z+1.64,z+1.91,'glass','#36424a',.12)
            if kind == 'dock':
                for j in (x,y):
                    w.box(j-.14,j+.14,-.24,-.01,z-.37,z-.06,'metal','#302f2d')
                    w.box(j-.095,j+.095,-.2,-.07,z+.06,h-.07,'paint','#474440')
            elif kind == 'bay':
                for j in (x-.25,y+.25):
                    w.tube((j,-.42,z-.65),(j,-.42,z+.93),.078,n=8,slot='metal',color='#c99438')
    panel(last,length,-1.35,top)
    if far:
        return
    for j in PIPES.get(edge, []):
        w.tube((j,-.09,-.17),(j,-.09,top-.1),.07,n=8,slot='metal',color=TRIM)
        w.box(j-.12,j+.12,-.19,.014,top-.2,top,'metal',TRIM)
    for j in VENTS.get(edge, []):
        w.box(j-.46,j+.46,-.09,.01,top-1.03,top-.32,'metal','#444645')
        for k in range(7):
            w.box(j-.43,j+.43,-.14,-.095,top-.97+k*.09,top-.932+k*.09,'metal',TRIM)
