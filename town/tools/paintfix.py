#!/usr/bin/env python3
"""Lists the hatch strokes painted inside a narrow double yellow line, so the game can leave them out.

  python3 paintfix.py <Assets folder>

Reads StreamingAssets/Amherst/paint.bin (13-byte records: kind, three u16 x/z corners; kind 1 is yellow)
through the cell index in Resources/RoadRules.json and writes StreamingAssets/Amherst/paintfix.bin:
"PFX1", u64 size of paint.bin, u32 count, then count sorted u32 file offsets of records to drop.
A stroke is dropped when it is short, both ends rest on a longer yellow line that it crosses at an angle,
and the lines are less than NARROW apart (real hatched medians here are 2 m and more). Takes about 20 s.
"""
import collections, json, math, struct, sys
NARROW = 1.0
A = sys.argv[1].rstrip('/') + '/'
idx = json.load(open(A + 'Resources/RoadRules.json'))['index']
paint = open(A + 'StreamingAssets/Amherst/paint.bin', 'rb').read()
tris, offs = [], []
for cx, cz, o, n in idx:
    for at in range(o, o + n, 13):
        if paint[at] == 1:
            v = struct.unpack_from('<6H', paint, at + 1)
            tris.append([(cx*144 + v[i]*.0025 - 4, cz*144 + v[i+1]*.0025 - 4) for i in (0, 2, 4)])
            offs.append(at)
# connected pieces: triangles that share an edge
par = list(range(len(tris)))
def find(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
edge = {}
for i, t in enumerate(tris):
    k = [(round(x*400), round(z*400)) for x, z in t]
    for a in range(3):
        e = tuple(sorted((k[a], k[(a+1) % 3])))
        if e in edge: par[find(i)] = find(edge[e])
        else: edge[e] = i
own = [find(i) for i in range(len(tris))]
pieces = collections.defaultdict(list)
for i, p in enumerate(own): pieces[p].append(i)
def axis(members):
    pts = [v for i in members for v in tris[i]]
    cx = sum(p[0] for p in pts)/len(pts); cz = sum(p[1] for p in pts)/len(pts)
    xx = sum((x-cx)**2 for x, z in pts); zz = sum((z-cz)**2 for x, z in pts)
    xz = sum((x-cx)*(z-cz) for x, z in pts)
    th = .5*math.atan2(2*xz, xx-zz); d = (math.cos(th), math.sin(th))
    u = [(x-cx)*d[0] + (z-cz)*d[1] for x, z in pts]
    w = [(z-cz)*d[0] - (x-cx)*d[1] for x, z in pts]
    m = (max(u)+min(u))/2
    return (cx+d[0]*m, cz+d[1]*m), d, max(u)-min(u), max(w)-min(w)
info = {p: axis(m) for p, m in pieces.items()}
grid = collections.defaultdict(list)
for i, t in enumerate(tris):
    for x in range(int(min(v[0] for v in t)//1), int(max(v[0] for v in t)//1) + 1):
        for z in range(int(min(v[1] for v in t)//1), int(max(v[1] for v in t)//1) + 1):
            grid[x, z].append(i)
def near(p, a, b):
    dx, dz = b[0]-a[0], b[1]-a[1]; n = dx*dx + dz*dz
    s = 0 if n == 0 else max(0, min(1, ((p[0]-a[0])*dx + (p[1]-a[1])*dz)/n))
    return math.hypot(p[0]-a[0]-s*dx, p[1]-a[1]-s*dz)
def line_at(p, me, reach=.2):
    """direction of the longest edge of a longer piece within reach of p"""
    seen = set()
    for x in (-reach, 0, reach):
        for z in (-reach, 0, reach):
            seen.update(grid.get((int((p[0]+x)//1), int((p[1]+z)//1)), ()))
    best = None
    for i in seen:
        if own[i] == me or info[own[i]][2] <= info[me][2]*1.2: continue
        t = tris[i]
        s = [(t[(j+1)%3][0]-t[j][0])*(p[1]-t[j][1]) - (t[(j+1)%3][1]-t[j][1])*(p[0]-t[j][0]) for j in range(3)]
        if not (min(s) >= 0 or max(s) <= 0) and min(near(p, t[j], t[(j+1)%3]) for j in range(3)) > reach: continue
        n, a, b = max((math.dist(t[j], t[(j+1)%3]), t[j], t[(j+1)%3]) for j in range(3))
        if best is None or n > best[0]: best = (n, (b[0]-a[0])/n, (b[1]-a[1])/n)
    return best
drop, strokes = [], 0
for p, (c, d, length, width) in info.items():
    if not (.2 <= length <= 6 and width <= .4): continue
    ends = [line_at((c[0]+s*d[0]*length/2, c[1]+s*d[1]*length/2), p) for s in (-1, 1)]
    if not all(ends): continue
    ang = [math.asin(min(1, abs(d[0]*e[2] - d[1]*e[1]))) for e in ends]
    if min(ang) < math.radians(9): continue
    span = length*math.sin(sum(ang)/2)
    if span >= NARROW: continue
    strokes += 1
    drop += [offs[i] for i in pieces[p]]
    print('drop stroke at map %.1f,%.1f span %.2f m' % (c[0], c[1], span))
drop.sort()
open(A + 'StreamingAssets/Amherst/paintfix.bin', 'wb').write(
    b'PFX1' + struct.pack('<QI%dI' % len(drop), len(paint), len(drop), *drop))
print('%d strokes, %d triangles' % (strokes, len(drop)))
