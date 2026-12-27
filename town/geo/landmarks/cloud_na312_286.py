"""High gabled storage barn in Whately.
MEASURED  USGS MA_Western_1_B24, MassGIS aligned to the roof returns.
FOUND  Long dark ridge between trailer rows, clear south gable.
See out/research/na312-286.md for sources and remaining uncertainty.
INFERRED  Wall finishes and access from yard layout.
MADE UP  Openings, trim, hardware and services where hidden from above.
"""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_na312_286'
IDS = ['na312-286']
MATERIAL = 'board_batten'
SIDING = '#796252'
TRIM = '#433a31'
SHUTTER = '#96816b'
SIZES = {'entry': (1.06,.07,2.1), 'light': (1.8,1.17,1.21),
         'bay': (4.05,.04,4.3), 'dock': (2.98,1.02,2.74),
         'roll': (3.2,.05,2.94)}
GRADE = {0: 0.08}
OPENINGS = {0: [(7, 'roll'), (16, 'entry'), (31, 'roll')],
 1: [(5.35, 'bay')],
 2: [(9, 'entry'), (28, 'roll')],
 3: [(1.55, 'entry'), (5.5, 'bay')]}
# Sill elevations in the survey frame by wall and station. Keep each dock bank level.
SEAT = {"na312-286": -0.15}
SILLS = {
    0: {7: 0.19, 16: 0.29, 31: 0.16},
    1: {5.35: 0.25},
    2: {9: 0.31, 28: 0.16},
    3: {1.55: 0.1, 5.5: 0.05},
}
PIPES = {0: [0.65, 41.8], 2: [0.65, 41.8]}
VENTS = {1: [1.3, 9.4], 3: [9]}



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
            if not isinstance(edge, int) or edge not in edges:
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

    section([0,1,2,3], 10.7, -.03, 9.0, .639, '#4e4a44', range(4), 'roof_asphalt')
    barn = Mesh()
    barn.box(-.14,.14,-21.32,21.32,8.93,9.06,'metal','#635d51')
    for end in (-1,1):
        y = end*21.34
        barn.box(-.84,.84,y-.08,y+.08,6.05,7.26,'wood','#3c362f')
        if not lod:
            for k in range(8):
                yy = y + end*.12
                barn.box(-.8,.8,yy-.03,yy+.03,6.1+k*.14,6.17+k*.14,'wood','#96816b')
            for x in (-4.8,-2.2,2.2,4.8):
                barn.box(x-.07,x+.07,y-.09,y+.09,-.2,5.22,'wood',TRIM)
    if not lod:
        for x in (-5.41,5.41):
            for k in range(10):
                y = -18.8+4.18*k
                barn.box(x-.06,x+.06,y-.07,y+.07,-.42,5.33,'wood','#635142')
    m.add(barn,yaw=math.radians(10.7))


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
