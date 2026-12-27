"""Linked warehouse halls in Whately.
MEASURED  USGS MA_Western_1_B24, MassGIS aligned to the roof returns.
FOUND  Light eastern gable and darker L-plan west hall, docks on the south.
See out/research/na312-290.md for sources and remaining uncertainty.
INFERRED  Wall finishes and access from yard layout.
MADE UP  Openings, trim, hardware and services where hidden from above.
"""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_na312_290'
IDS = ['na312-290']
MATERIAL = 'metal_panel'
SIDING = '#a79f90'
TRIM = '#424945'
SHUTTER = '#c9c8bf'
SIZES = {'entry': (1.06,.07,2.1), 'light': (1.8,1.17,1.21),
         'bay': (4.05,.04,4.3), 'dock': (2.98,1.02,2.74),
         'roll': (3.2,.05,2.94)}
GRADE = {0: 0.48, 1: 0.12, 5: 0.6, 6: 0.4, 7: -1.25, 8: -1.14, 10: -1.17, 11: -0.12, 12: 0.3}
OPENINGS = {0: [(7, 'entry'), (48, 'entry')],
 1: [(23, 'entry')],
 4: [(6, 'entry'), (56, 'roll')],
 5: [(18, 'entry'), (61, 'entry')],
 6: [(27, 'entry'), (67, 'roll')],
 7: [(5, 'dock'), (10, 'dock'), (15, 'dock'), (24, 'entry'), (30, 'bay')],
 8: [(6, 'entry')],
 10: [(17, 'dock'), (22, 'dock'), (27, 'entry'), (33, 'dock'), (38, 'dock'), (48, 'dock'),
      (53, 'dock'), (58, 'dock'), (63, 'dock'), (72, 'entry'), (80, 'bay')],
 11: [(8, 'light'), (11, 'light'), (14, 'entry'), (39, 'roll'), (60, 'entry')],
 12: [(7, 'entry')]}
# Sill elevations in the survey frame by wall and station. Keep each dock bank level.
SEAT = {"na312-290": 0.08}
SILLS = {
    0: {7: 0.62, 48: 0.81},
    1: {23: 0.19},
    4: {6: -0.06, 56: 0.78},
    5: {18: 0.69, 61: 0.82},
    6: {27: 0.65, 67: 0.41},
    7: {5: -0.15, 10: -0.15, 15: -0.15, 24: -1.18, 30: -1.29},
    8: {6: -1.15},
    10: {17: -0.21, 22: -0.21, 27: -1.14, 33: -0.21, 38: -0.21, 48: -0.21, 53: -0.21, 58: -0.21, 63: -0.21, 72: -1.24, 80: -1.34},
    11: {8: -0.0, 11: 0.13, 14: -0.76, 39: 0.44, 60: 0.68},
    12: {7: 0.62},
}
PIPES = {0: [2, 32, 66], 4: [1, 38, 70], 6: [3, 43, 89], 10: [10, 43, 67, 94], 12: [1]}
VENTS = {0: [14, 42, 68], 4: [15, 38], 5: [36], 6: [12, 45, 79], 11: [24, 54]}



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

    # South edge of the link continues along the eastern dock wall.
    join = r[10] + .079*(r[11]-r[10])
    section([3,4,5,6,7,8,9,10], 99, -24.9, 8.38, .041, '#514f4b', range(3,11), 'roof_membrane')
    section([2,3,10,join], 9, -40, 4.96, 0, '#b7b5aa', [2])
    section([0,1,2,join,11,12,13], 99, 26.3, 8.83, .042, '#bebbb2', [0,1,2,11,12,13])
    wall = Mesh()

    def eave(p):
        a = math.radians(99)
        return 8.83 - .042*abs(p @ [math.cos(a),math.sin(a)] - 26.3)
    m.poly([(*join,7.06),(*r[11],7.06),(*r[11],eave(r[11])),(*join,eave(join))],MATERIAL,TRIM)
    facade(wall, 10, np.linalg.norm(r[11]-join), 7.06, lod)
    m.add(wall,(*join,0),math.atan2(*(r[11]-join)[::-1]))
    plant = Mesh()
    for x in (24,47,70):
        h = 7.54
        plant.box(x-1,x+1,-5.6,-4.3,h-.18,h+.32,'metal','#575752')
        plant.box(x-1.08,x+1.08,-5.7,-4.2,h+.32,h+.46,'metal','#e6e3d9')
    m.add(plant,yaw=math.radians(9))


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
        panel(last,x,-2.25,top)
        panel(x,y,-2.25,z)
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
    panel(last,length,-2.25,top)
    if far:
        return
    for j in PIPES.get(edge, []):
        w.tube((j,-.09,-.17),(j,-.09,top-.1),.07,n=8,slot='metal',color=TRIM)
        w.box(j-.12,j+.12,-.19,.014,top-.2,top,'metal',TRIM)
    for j in VENTS.get(edge, []):
        w.box(j-.46,j+.46,-.09,.01,top-1.03,top-.32,'metal','#444645')
        for k in range(7):
            w.box(j-.43,j+.43,-.14,-.095,top-.97+k*.09,top-.932+k*.09,'metal',TRIM)
