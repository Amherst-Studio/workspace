"""Surveyed Cape with a lower cross-gable, stepped shed dormer and ridge stack.
Window layout, garage bays, doorstep, flues and finishes are conjectural.
"""
import math
from collections import defaultdict
import numpy as np
import shapely as sh
from shapely.geometry.polygon import orient
import mesh

NAME="cloud_ma-110640_899090"
IDS=["ma-110640_899090"]
SEAT={IDS[0]:0}

# Plane equations in the house frame. Rows give slopes x, y and intercept.
v=np.array([
    [0.0007643461269251785, -0.5766854178536144, 6.036691212687274],
    [-0.0019702737460300583, 0.5751414189064455, 5.333187508772708],
    [0.8132270931590234, -0.0014476862627231133, 2.503760491152769],
    [-0.2369940734305758, 0.0006627002721367762, 8.191916628812226],
    [-0.814709807382174, 0.0018236019418939105, 11.320912122752183],
])
# Shared ridge, valley and dormer step intersections.
corners=[
    [1.76415842629539, 3.6499999999999604],
    [0.8281162420487441, 4.972061058560392],
    [-2.650446711317503, 4.924300176722193],
    [-2.6634397177766194, 6.322095291101677],
    [-10.971970650910036, 6.200795113174505],
    [-10.887459763990668, 0.5849235480335516],
    [3.909413033360684, 0.6200536744708269],
    [0.3251254210199009, -4.447509686708769],
    [-10.831623950913917, -3.125447581705368],
    [0.30289268405745506, -2.9694369873672133],
    [5.400917312452913, -7.580818422089741],
    [5.402385869178364, -6.850000000000002],
    [5.423485290253628, 3.6499999999999604],
    [5.4262687941515235, 5.035193973979523],
    [0.3733051350146778, -7.650584505524507],
    [9.42129184218321, -6.850000000000002],
    [9.275091375245282, 3.6499999999999604],
    [9.430689036702697, -7.524898955668144],
    [9.255072163713043, 5.087763678126565],
]
patches=[
    [0, [0, 1, 2, 3, 4, 5, 6]],
    [1, [7, 6, 5, 8, 9]],
    [2, [10, 11, 12, 13, 1, 0, 6, 7, 14]],
    [3, [11, 15, 16, 12]],
    [4, [10, 17, 15, 11]],
    [4, [16, 18, 13, 12]],
]
# Garage openings follow the sampled grade at their centers.
sills={2.27: -0.060926973769710915, 5.58: -0.006932951059369429}
trim_height=[
    [3.0073427406577165, 2.303891584502213],
    [2.298785591813691, 2.361024604941212],
    [2.3674299861271373, 3.4720393197084554],
    [3.466915206706876, 3.5336217071594227],
    [3.4374605415387114, 2.727240285829501],
    [2.736738132760519, 3.5423849775267744],
    [3.535172208268225, 3.698905884857349],
    [3.708331588573623, 3.1036033802348277],
]

angle = math.radians(-34.45)
R = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
faces = [(j, sh.Polygon([corners[i] for i in loop])) for j,loop in patches]

def envelope(m):
    """Close the footprint, splitting vertical cheeks at each shared slope break."""
    volume = sh.union_all([p for j, p in faces])

    def add(points, s='roof_asphalt', c='#72615a'):
        m.poly(np.array([[*np.array([x, y]) @ R.T, z] for x, y, z in points], np.float32), 'clapboard' if s == 'paint' else s, c)
    graph = defaultdict(list)
    heights = defaultdict(set)

    def h(pt, j):
        if j < 0:
            return -1.2
        return round(float(v[j] @ [*pt, 1]), 6)
    for j, face in faces:
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(face)):
            p = orient(tri, 1).exterior.coords
            add([(*a, h(a, j)) for a in p[:-1]])
        for a, b in zip(face.exterior.coords, face.exterior.coords[1:]):
            graph[tuple(sorted([a, b]))].append((a, b, j))
            heights[a].add(h(a, j))
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(volume)):
        add([(*a, -1.2) for a in orient(tri, -1).exterior.coords[:-1]], 'concrete', '#858078')
    for items in graph.values():
        assert 0 < len(items) <= 2
        items = sorted(items, key=lambda it: -sum((h(a, it[2]) for a in it[:2])))
        a, b, j = items[0]
        lower = items[1][2] if len(items) == 2 else -1
        assert h(a, j) >= h(a, lower) and h(b, j) >= h(b, lower)
        if h(a, j) == h(a, lower) and h(b, j) == h(b, lower):
            continue

        def col(u):
            return [(*u, z) for z in sorted(heights[u] | {h(u, lower)}) if h(u, lower) <= z <= h(u, j)]
        A = col(a)
        B = col(b)
        for i in range(len(A) - 1):
            add([A[i], B[0], A[i + 1]], 'paint', '#c9c6ba')
        for i in range(len(B) - 1):
            add([A[-1], B[i], B[i + 1]], 'paint', '#c9c6ba')


cream = '#e4dfd4'
slate = '#39484b'
bronze = '#423d38'
glass = '#53656a'
sides = defaultdict(list)
for j, p in faces:
    for a, b in zip(p.exterior.coords, p.exterior.coords[1:]):
        sides[tuple(sorted([a, b]))].append((j, a, b))


def build(b, lod, m, pieces):
    ring = np.asarray(b['ring'])
    if b['id'] != IDS[0] or not np.array_equal(ring, [[0.6, 5.56], [1.38, 6.72], [-5.54, 11.32], [-10.7, 3.55], [-1.43, -2.62], [-4.02, -6.52], [3.52, -11.54], [10.51, -1.04]]):
        raise ValueError('This roof needs its original eight-sided record')

    def edge(j):
        a = ring[j]
        delta = ring[(j + 1) % 8] - a
        length = np.linalg.norm(delta)
        u = delta / length
        return (a, length, u, u[[1, 0]] * [1, -1])
    envelope(m)
    # Only exposed roof edges receive fascia. Extend the lower rake returns.
    for entries in sides.values():
        if len(entries) != 1:
            continue
        j, a, end = entries[0]
        A = np.r_[np.array(a) @ R.T, v[j] @ [*a, 1]]
        B = np.r_[np.array(end) @ R.T, v[j] @ [*end, 1]]
        L = np.linalg.norm((B - A)[:2])
        u = (B - A) / L
        n = np.array([u[1], -u[0], 0])
        edgeid = np.argmin([sh.LineString([ring[t], ring[(t + 1) % 8]]).distance(sh.Point((A + B)[:2] * 0.5)) for t in range(8)])
        ext = {3: 0.87, 5: 0.48, 6: 0.62}.get(edgeid, 0.105)
        if lod and ext < 0.15 and (not (edgeid == 7 and j == 4)):
            continue

        def pos(t, w, z):
            return A + t * u + w * n + [0, 0, z + w * (v[j, :2] @ (n[:2] @ R))]
        t1 = L
        if edgeid == 3:
            t1 -= 0.005
        if edgeid == 5 and j == 4:
            t1 += 0.62
        t0 = 0.88 if edgeid == 4 and j == 1 else 0
        if edgeid == 7 and j == 4:
            t0 = -0.62

        def profile(t):
            return [pos(t, x, z) for x, z in [(0, -0.145), (0, 0), (ext, 0), (ext, -0.145)]]
        aa, bb = (profile(t0), profile(t1))
        for i in range(4):
            m.poly([aa[i - 1], aa[i], bb[i], bb[i - 1]], 'roof_asphalt' if i == 2 else 'wood', '#72615a' if i == 2 else cream)
        m.poly(aa[::-1], 'wood', cream)
        m.poly(bb, 'wood', cream)
    for j in range(8):
        a, L, u, n = edge(j)
        obj = mesh.Mesh()

        def box(x, w, z, h, start, end, slot='wood', color=cream):
            assert x - w / 2 >= -0.01 and x + w / 2 <= L + 0.01 and (end > start) and (h > 0), (j, x, w, L)
            obj.box(x - w / 2, x + w / 2, -end, -start, z, z + h, slot, color, skip='b')

        def opening(x, w, z, h):
            box(x, w + 0.12, z - 0.07, h + 0.14, 0.002, 0.057)
            box(x, w, z, h, 0.055, 0.068, 'glass', glass)
            if lod:
                return
            box(x, w + 0.23, z - 0.085, 0.065, 0.045, 0.145)
            box(x, w + 0.19, z + h + 0.06, 0.045, 0.015, 0.121)
            for sign in [-1, 1]:
                box(x + sign * (w / 2 + 0.022), 0.066, z, h, 0.046, 0.112)
            box(x, w, 0.49 * h + z, 0.054, 0.067, 0.112)
            if w > 1.42:
                box(x, 0.088, z, h, 0.065, 0.113)
                for f in [-0.25, 0.25]:
                    box(x + f * w, 0.022, z, h, 0.065, 0.085)
            else:
                box(x, 0.024, z, h, 0.066, 0.09)

        def door(x):
            box(x, 1.16, 0.12, 2.23, 0.002, 0.105)
            box(x, 0.95, 0.16, 2.08, 0.097, 0.117, 'wood', slate)
            box(x, 1.34, -0.17, 0.33, 0, 0.62, 'concrete', '#afa9a1')
            if lod:
                return
            box(x, 1.43, 2.35, 0.085, 0.02, 0.22)
            box(x, 0.69, 1.27, 0.78, 0.116, 0.13, 'glass', glass)
            for sign in [-1, 1]:
                box(x + sign * 0.19, 0.31, 0.28, 0.84, 0.116, 0.136, 'wood', '#43535a')
                box(x + sign * 0.114, 0.024, 1.27, 0.78, 0.129, 0.162)
            box(x, 0.69, 1.65, 0.025, 0.129, 0.164)
            box(x + 0.4, 0.055, 0.97, 0.12, 0.11, 0.202, 'metal', bronze)
            box(x + 0.82, 0.14, 1.63, 0.235, 0.065, 0.22, 'glass', '#d9c99f')
            for z in [1.59, 1.866]:
                box(x + 0.82, 0.19, z, 0.042, 0.005, 0.25, 'metal', bronze)

        def bay(x):
            """The panels mark a closed garage. No walkable interior."""
            z = sills[x]
            box(x, 2.92, z, 2.37, 0.002, 0.094)
            box(x, 2.696, z, 2.246, 0.09, 0.108, 'wood', '#b4afa3')
            if lod:
                return
            for q in range(4):
                for t in range(4):
                    loc = x + (t - 1.5) * 0.664
                    if q == 3:
                        box(loc, 0.541, z + 1.81, 0.281, 0.108, 0.12, 'glass', glass)
                    else:
                        box(loc, 0.574, z + 0.065 + q * 0.554, 0.423, 0.107, 0.124, 'wood', '#c6c1b3')
            for sign in [-1, 1]:
                box(x + sign * 1.41, 0.112, z, 2.35, 0.09, 0.167)
            box(x, 3.03, z + 2.35, 0.098, 0.051, 0.18)
        if j == 3:
            bay(2.27)
            bay(5.58)
            door(9.14)
        elif j == 5:
            opening(1.95, 1.31, 0.77, 1.35)
            opening(6.94, 1.38, 0.77, 1.35)
            opening(5.03, 1.07, 3.46, 1.34)
        elif j == 6:
            for x in [2.04, 4.18, 8.48, 10.2]:
                opening(x, 1.07, 0.79, 1.27)
            for x in [3.03, 6.27, 9.32]:
                opening(x, 1.52, 3.45, 1.24)
        elif j == 7:
            opening(2.58, 1.77, 0.82, 1.29)
            opening(4.34, 1.03, 3.38, 1.25)
            opening(8.54, 1.69, 0.86, 1.21)
        elif j == 2:
            opening(4.91, 1.07, 3.12, 1.23)
        elif j == 1:
            opening(2.03, 1.28, 0.9, 1.03)
            opening(5.94, 1.28, 0.9, 1.03)
        if not lod:
            box(L * 0.5, L - 0.02, -0.75, 0.74, 0.001, 0.024, 'concrete', '#978d82')
            for x, h in zip([0.089, L - 0.089], trim_height[j]):
                box(x, 0.154, -0.013, h, 0.001, 0.051)
        m.add(obj, at=(*a, 0), yaw=math.atan2(u[1], u[0]))
    # Survey cluster at the cross ridge. The flues and cap are inferred.
    stack = mesh.Mesh()
    stack.box(-0.535, 0.535, -0.633, 0.633, 4.84, 6.974, 'brick', '#864c3d')
    stack.box(-0.606, 0.606, -0.718, 0.718, 6.97, 7.09, 'concrete', '#ada99f')
    if not lod:
        stack.box(-0.562, 0.562, -0.663, 0.663, 6.832, 6.933, 'brick', '#764033')
        for x in [-0.245, 0.245]:
            stack.box(x - 0.157, x + 0.157, -0.222, 0.222, 7.085, 7.16, 'brick', '#ae6647')
            stack.box(x - 0.119, x + 0.119, -0.176, 0.176, 7.155, 7.166, 'metal', '#322c29')
    m.add(stack, at=(*np.array([1.335, 0.51]) @ R.T, 0), yaw=math.radians(-34.45))
