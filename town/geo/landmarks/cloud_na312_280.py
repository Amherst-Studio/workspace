"""Solar industrial hall in Whately.
MEASURED  USGS MA_Western_1_B24, MassGIS aligned to the roof returns.
FOUND  Photovoltaic field with a T-shaped aisle and weathered west block.
See out/research/na312-280.md for sources and remaining uncertainty.
INFERRED  Wall finishes and access from yard layout.
MADE UP  Openings, trim, hardware and services where hidden from above.
"""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_na312_280'
IDS = ['na312-280']
MATERIAL = 'block'
SIDING = '#b2aaa0'
TRIM = '#30535b'
SHUTTER = '#dad6cc'
SIZES = {'entry': (1.06,.07,2.1), 'light': (1.8,1.17,1.21),
         'bay': (4.05,.04,4.3), 'dock': (2.98,1.02,2.74),
         'roll': (3.2,.05,2.94)}
GRADE = {0: 0.13, 1: 0.18, 4: 0.18, 5: 0.22, 7: 0.16, 8: -0.82, 9: -0.48, 13: 0.18}
OPENINGS = {0: [(5, 'light'), (9, 'light'), (14, 'entry')],
 1: [(6, 'entry'), (18, 'light'), (23, 'light'), (41, 'entry')],
 4: [(6, 'entry')],
 5: [(4, 'light'), (10, 'light'), (16, 'light')],
 7: [(14, 'entry'), (32, 'roll')],
 8: [(6, 'entry'), (13, 'dock'), (18, 'dock'), (24, 'dock'), (29, 'dock'), (34, 'dock')],
 9: [(8, 'light'), (11, 'light'), (16, 'entry'), (22, 'light'), (25, 'light'), (44, 'bay')],
 10: [(6, 'roll'), (25, 'entry')],
 13: [(8, 'entry'), (20, 'light')]}
PIPES = {0: [2], 1: [2, 31, 55], 7: [4, 46], 9: [1, 33, 53]}
VENTS = {0: [12], 1: [30], 7: [22, 39], 10: [12]}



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

    section([0,1,2,3,4,5,6,13], 16, -21, 3.72, .017, '#645f5a', range(14), 'roof_membrane')
    section([6,7,12,13], 16, -20, 3.66, .018, '#9e9d97', [6,12])
    section([7,8,9,10,11,12], 16, -7, 7.6, .042, '#b8b7ae', range(7,13))
    solar = Mesh()
    # Leave the walking aisle between the two banks and east to the eave.
    for left,right,bottom,upper in [(-4.9,10,-36.4,14.3),(10,28.9,-36.4,-22),
                                    (11.4,28.9,-22,1.7),(11.4,28.9,3,14.3)]:
        count = 1 if lod else round((right-left)/1.9)
        def on(x,y):
            return (x,y,7.64-.042*(x+7))
        for j in range(count):
            x = left + j*(right-left)/count
            y = x + (right-left)/count - .055
            solar.poly([on(x,bottom),on(y,bottom),on(y,upper),on(x,upper)],
                       'glass',['#39404b','#414955'][j%2])
    m.add(solar,yaw=math.radians(16))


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
        z = sill + GRADE.get(edge, 0)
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
        w.box(x-.06,y+.06,-.14,.185,z-.06,z+.045,'concrete','#bcb6a8')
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
                    w.tube((j,-.42,z-.24),(j,-.42,z+.93),.078,n=8,slot='metal',color='#c99438')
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
