#!/usr/bin/env python3
"""Lists the kerb-strip triangles that run across a side road or drive mouth, so the game can leave them out.

  python3 edgefix.py <Assets folder>

Reads StreamingAssets/Amherst/paint.bin (kinds 2 and 3 are the pale kerb strips), routes.bin and ground.bin and writes
edgefix.bin: "PFX1", u64 size of paint.bin, u32 count, then count sorted u32 file offsets of records to drop.
A strip triangle is at a mouth when asphalt runs on well past the street edge there: 1.2 and 2.4 m further out
is still asphalt in the ground page, or lies on another road. Takes about a minute.
"""
import json, math, struct, sys, zlib, collections
A = sys.argv[1].rstrip('/') + '/'
S = A + 'StreamingAssets/Amherst/'
idx = json.load(open(A + 'Resources/RoadRules.json'))['index']
paint = open(S + 'paint.bin', 'rb').read()
roads = [(r[2], r[1]) for r in json.load(open(S + 'routes.bin'))['roads']]
profile = json.load(open(A + 'Resources/RoadRules.json'))['profile']
HALF = [2.85, 4.3, 5, 5.9, 7]
grid = collections.defaultdict(list)          # 16 m bins -> road segments (ax, az, bx, bz, h0, h1, road)
for rid, (p, kind) in enumerate(roads):
    widths = profile[rid][3] if rid < len(profile) and len(profile[rid]) > 3 else None
    for s in range(1, len(p) // 2):
        ax, az, bx, bz = p[2*s-2], p[2*s-1], p[2*s], p[2*s+1]
        h0 = .5*widths[s-1] if widths else HALF[kind]
        h1 = .5*widths[s] if widths else HALF[kind]
        for i in range(int((min(ax, bx) - 10) // 16), int((max(ax, bx) + 10) // 16) + 1):
            for j in range(int((min(az, bz) - 10) // 16), int((max(az, bz) + 10) // 16) + 1):
                grid[i, j].append((ax, az, bx, bz, h0, h1, rid))

def near(x, z):
    """Segments around a point as (depth inside the carriageway, road, foot x, foot z, heading x, heading z)."""
    for ax, az, bx, bz, h0, h1, rid in grid.get((int(x // 16), int(z // 16)), ()):
        dx, dz = bx - ax, bz - az
        t = max(0, min(1, ((x - ax)*dx + (z - az)*dz) / max(1e-6, dx*dx + dz*dz)))
        fx, fz = ax + dx*t, az + dz*t
        length = math.hypot(dx, dz) or 1
        yield h0 + (h1 - h0)*t - math.hypot(x - fx, z - fz), rid, fx, fz, dx/length, dz/length

raw = open(S + 'ground.bin', 'rb').read()
pages = {}
for i in range(struct.unpack_from('<i', raw, 4)[0]):
    x, z, p, n = struct.unpack_from('<hhii', raw, 8 + 12*i)
    pages[x, z] = (p, n)
cache = {}

def asphalt(x, z):
    cell = (math.floor(x / 144), math.floor(z / 144))
    if cell not in cache:
        at = pages.get(cell)
        cache[cell] = zlib.decompress(raw[at[0]:at[0] + at[1]], -15) if at else None
    b = cache[cell]
    if not b:
        return False
    k = 4*((int((z - cell[1]*144)*2) + 1)*290 + int((x - cell[0]*144)*2) + 1)
    return b[k] >= 134 and b[k + 3] >= 128

drop = []
maybe = []                                  # asphalt just beyond, but not far: the corners of a mouth
seeds = collections.defaultdict(list)       # 3 m bins of the pieces already dropped
for cx, cz, o, n in idx:
    for at in range(o, o + n, 13):
        if paint[at] not in (2, 3):              # the dim strip and the raised pale one beside it
            continue
        v = struct.unpack_from('<6H', paint, at + 1)
        x = cx*144 - 4 + (v[0] + v[2] + v[4])*.0025/3
        z = cz*144 - 4 + (v[1] + v[3] + v[5])*.0025/3
        # The strip's own road is the one it runs along, not the side road it may be crossing.
        ex, ez = max(((v[i] - v[j], v[i+1] - v[j+1]) for i, j in ((0, 2), (2, 4), (4, 0))), key=lambda e: e[0]*e[0] + e[1]*e[1])
        long = math.hypot(ex, ez) or 1
        own = max((s for s in near(x, z) if abs(ex*s[4] + ez*s[5]) > .9*long), default=None)
        if own is None or own[0] > 1:           # only the street edge: medians stay
            continue
        ox, oz = x - own[2], z - own[3]
        d = math.hypot(ox, oz)
        if d < .5:
            continue
        ox, oz = ox/d, oz/d
        def paved(reach):
            px, pz = x + ox*reach, z + oz*reach
            return asphalt(px, pz) or any(depth > 0 and r != own[1] for depth, r, *_ in near(px, pz))
        if paved(1.2) and paved(2.4):
            drop.append(at)
            seeds[int(x // 3), int(z // 3)].append((x, z))
        elif paved(.9):
            maybe.append((at, x, z))
# Finish the ends: no stub of strip left standing in the throat of the side road.
for at, x, z in maybe:
    if any(math.hypot(x - a, z - b) < 1.8
           for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in seeds.get((int(x // 3) + i, int(z // 3) + j), ())):
        drop.append(at)
drop.sort()
open(S + 'edgefix.bin', 'wb').write(struct.pack('<IQI', 0x31584650, len(paint), len(drop)) + struct.pack('<%dI' % len(drop), *drop))
total = sum(1 for cx, cz, o, n in idx for at in range(o, o + n, 13) if paint[at] in (2, 3))
print(len(drop), 'of', total, 'kerb strip triangles are at mouths')
