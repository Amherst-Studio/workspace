"""Shells + kit -> the two files the game reads.

    ./run.sh py $G/engine/pack.py [--sample ids.txt] [--out <Assets dir>]

Reads records/buildings.json, out/shells/<id>.npz (unprotected records only), out/kit/*.npz, lib/schemes.json,
tex/scale.json and tex/<slot>_detail.png.  Writes, under the Unity Assets folder (default labs/fabric/proj/Assets):
    StreamingAssets/Amherst/fabric.bin      palette, slots, building directory, one near and one far mesh per 144 m cell
    StreamingAssets/Amherst/fabrickit.bin   every kit piece, lod0 and lod1
    Resources/Fabric/<slot>_detail.png      HDRP detail maps (copied when changed)
--sample: pack only the ids listed in the file (one per line).
A building whose outer ring comes onto a mapped road (StreamingAssets/Amherst/routes.bin: within 1.5 m of any
centreline, or 0.8 of the half width of a public street) is left out, so the old world stays there.
The former footprint on the western South Amherst roundabout also stays out of the generated shells.

Axes.  geo (x east, y north, z up) -> Unity (x, z, y); game map is (x east, south) with south = -Unity z.
Triangle winding is reversed (a,b,c -> a,c,b).  All numbers little endian.  "raw deflate" = zlib wbits -15.
Cell = floor(map / 144) on the record origin; cell centre = 144*cell + 72.

============================ fabric.bin ============================
u32 'FAB1'(0x31424146), u32 version=1
u32 ncolour; ncolour x (u8 r, g, b)            sRGB palette.  Palette texture: 256 wide, colour i at (i%256, i/256).
u8 nslot; nslot x (u8 length, ascii name, f32 period)   period = metres per detail repeat, 0 = no detail map
12 x 4 x u16                                   schemes: palette index of 'trim','accent','door','sash'
u32 nbuilding, u32 ncell
u32 dirPacked, u32 dirRaw, raw deflate of:
    nbuilding x { f32 ox, f32 osouth            record origin, map metres
                  u16 nring, nring x (f32 dx, f32 dsouth)          outer wall ring, map offsets from the origin
                  u8 nanchor, nanchor x (f32 x, f32 south) }       game buildings it replaces
    ncell x { i16 cx, i16 csouth, u32 first building, u16 count,
              u32 nearOffset, u32 nearPacked, u32 nearRaw, u32 farOffset, u32 farPacked, u32 farRaw }
    optional COL1 section after the last cell, only for models with separate ground outlines:
        ASCII 'COL1', u32 building count
        each u32 directory index, u8 part count, then each u8 low, u16 n, n x (f32 east, f32 south)
        Coordinates are absolute map metres. The original ring still controls terrain and replacement.
(buildings are stored in cell order; offsets count from the start of the file)
then the blobs.

---- blob (near or far), raw deflate ----
f32 step                 metres per position unit (0.005 unless the cell reaches further than +-163 m)
u8 nsub
nsub x { u8 slot, u16 nrun, u32 nv, u32 ni }
nsub x { nrun x { u16 building (index inside the cell), u16 nv, u32 ni }
         i16 pos[nv*3]   Unity axes relative to the cell centre; y is relative to the BUILDING'S ground datum
         i8  nrm[nv*3]   Unity axes, *127
         u16 colour[nv]  palette index
         i16 uv[nv*2]    metres on the face *100 (u along, v up)
         u16 index[ni]   relative to the first vertex of the run, already reversed for Unity }
u32 npiece               (kit placements; 0 in far blobs); then as columns, npiece entries each:
    u16 building, u16 kit, u8 scheme, u8 lit, i16 x, i16 y, i16 z (as pos), u16 yaw (/65536 of a Unity turn,
    positive = Unity's +Y rotation), u16 sx, u16 sz (/1000; sy is 1)
The far blob uses three slots only: paint (every solid face), glass, lit_glass.

============================ fabrickit.bin ============================
u32 'FKT1'(0x31544b46), u32 rawBytes, raw deflate of:
u16 nkit; nkit x { u8 length, ascii name, f32 width, f32 height, u8 flags (1 = wall piece, 2 = drawn further),
    2 x (lod0, lod1) { u8 nsub; nsub x { u8 slot, u16 nv, u32 ni,
        f32 pos[nv*3]  Unity axes (x, z, y) of the piece
        i8  nrm[nv*3]
        u16 colour[nv] palette index, or 65532 + role (trim accent door sash) resolved through the scheme
        f32 uv[nv*2]   metres
        u16 index[ni] } } }
"""
import os, sys, json, math, struct, zlib, shutil, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seat import seat, default_seat, roads

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, G + '/lib')
from mesh import SLOTS, ROLES, load
from sills import shallow

DEF_OUT = os.path.join(os.path.dirname(G), 'labs', 'fabric', 'proj', 'Assets')
CELL = 144
ROLE0 = 65532
GLASS, LIT, PAINT = SLOTS.index('glass'), SLOTS.index('lit_glass'), SLOTS.index('paint')
# slots that get a detail map; the others are flat paint, metal or glass
DETAIL = ('clapboard', 'wall_shingle', 'board_batten', 'brick', 'stone', 'stucco', 'concrete', 'block', 'metal_panel',
          'roof_asphalt', 'roof_slate', 'roof_seam', 'roof_membrane', 'wood', 'glass')
FAR_KITS = ('chimney', 'rtu_', 'penthouse', 'cooling_tower', 'clerestory', 'cupola', 'entry_portico', 'entry_canopy',
            'dormer_')

palette, pindex = [], {}


# HAND-MADE BUILDINGS ARE NEVER REPLACED. A protected record keeps its original model, whatever stands in shells/ or
# landmarks/. The one way past that is this list: a building goes on it only after tools/bespoke_lidar.py shows that the
# new model matches the 2015 laser scan better than the original, someone has looked at both, and the reason is written.
BETTER = {
    'toa-9413': 'Grace Church: original is a flat box; the new one has the real pitched roofs and tower (scan .40 against .20)',
    'toa-9313': 'Inn on Boltwood: original is a flat box; the new one has the real roofs and wings (scan .27 against .16)',
    # Downtown, approved by the owner on Dec 27, 2026 (issue 59): better models without a way back to the old ones.
    'toa-9058': 'Converse Hall: real hip roof, portico and wings (scan .91)',
    'toa-9729': 'Bangs Community Center: real roof pitch and core (scan .93)',
    'toa-9795': 'Real roofs and stepped entrances (scan .98 against .71)',
    'toa-9487': 'Real gables; the original is a flat box (scan .96 against .19)',
    'toa-9808': 'Saint Brigid church: real roof and tower (scan .93)',
    'toa-9152': 'Mayo-Smith: real ridges, bay and stacks (scan .90)',
    'toa-9695': 'Amity condominiums: real roofs (scan .92 against .28)',
    'toa-9080': 'College Hall: right height at last (scan .93 against .28, the original 5 m too low)',
}
SHELLS = os.environ.get('SHELLS', f'{G}/out/shells7')   # another folder of compiled shells can be packed for a trial
LANDMARKS = os.environ.get('LANDMARKS', f'{G}/out/landmarks')
MODELS = {f[:-4] for f in os.listdir(LANDMARKS) if f.endswith('.npz')} if os.path.isdir(LANDMARKS) else set()
MODELS -= set(os.environ.get('KEEP_OLD', '').split())   # models not ready yet: what stood there before stays
REPLACE = set(BETTER)



def office_solids(meta):
    """Ground level of the brick offices in the edge 10 frame of cloud_toa_10118."""
    ring = np.asarray(meta['ring'])
    if (ring.shape != (12, 2) or np.linalg.norm(ring[10] - [15.67, -7.39]) > .02
            or np.linalg.norm(ring[11] - [-6.89, 14.05]) > .02):
        raise ValueError('Triangle Street office changed, check gallery solids')
    front = ring[11] - ring[10]
    x, y = front / np.linalg.norm(front)
    axes = np.array([[x, y], [-y, x]])
    # The roof wraps around a walk. Keep the L-shaped brick wall, not the roof edge.
    parts = [[(0, 0), (31.12, 0), (31.12, 7.23), (28.75, 7.23),
              (28.75, 14.70), (21.50, 14.70), (21.50, 7.23), (0, 7.23)]]

    def rect(a, b, c, d):
        parts.append([(a, c), (b, c), (b, d), (a, d)])

    for u in (-1.19, .84, 3.07, 6.94, 9.3, 11.5, 14.85, 17.46, 20.19):
        rect(u-.112, u+.112, 8.45, 8.69)
    for v in (4.19, 6.25):
        rect(-1.26, -1.10, v-.07, v+.07)
    for v in (9.11, 11.68):
        # The stepped bases are wider than the shafts at the return entrance.
        rect(20.09, 20.38, v-.145, v+.145)
    # Solid stair and rails. No upper-storey walk surface in this pack.
    rect(20.27, 21.50, 11.80, 16.24)
    return [(False, (ring[10] + np.asarray(poly) @ axes) * [1, -1] + meta['origin'])
            for poly in parts]


def shed_solids(meta):
    """Two occupied volumes inside the single mapped outline of parallel_boat_sheds."""
    ring = np.asarray(meta['ring'])
    if (ring.shape != (22, 2) or not np.allclose(ring[[6, 7, 20, 21]],
            [[-10.30, -2.68], [-8.12, -6.21], [7.73, 3.63], [5.72, 6.88]], rtol=0, atol=.02)):
        raise ValueError('Boat sheds changed, review the passage')
    # Use the two wall runs and annexes in cloud_ma-108133_899096, before its yaw.
    north = [(-12.70, 3.19), (9.88, 3.19), (9.88, 12.31),
             (-14.04, 12.31), (-14.04, 9.50), (-12.70, 9.50)]
    south = [(-12.92, -11.23), (9.10, -11.23), (9.10, -10.61), (10.8, -10.61),
             (10.8, -11.59), (13.40, -11.59), (13.40, -7.98), (15.92, -7.98),
             (15.92, .23), (10.8, .23), (10.8, -1.02), (-12.92, -1.02)]
    theta = math.radians(32)
    c, s = math.cos(theta), math.sin(theta)
    axes = np.array([[c, -s], [-s, -c]])
    shapes = [(False, north), (False, south)]
    # Three short protective posts beside the bay doors.
    for x, y in [(-13.30, 3.58), (-13.52, -6.14), (-13.52, -10.94)]:
        shapes.append((True, [(x-.095, y-.095), (x+.095, y-.095),
                              (x+.095, y+.095), (x-.095, y+.095)]))
    return [(low, np.asarray(points) @ axes + meta['origin']) for low, points in shapes]


def field_store_solids(meta):
    """Keep the surveyed footprint for seating. Keep walkers clear of the protruding trim."""
    ring = np.asarray(meta['ring'], dtype=float)
    expected = [[-9.77, 4.30], [-9.65, -4.55], [9.76, -4.30], [9.65, 4.55]]
    if (meta.get('kind') != 'landmark' or ring.shape != (4, 2)
            or not np.allclose(ring, expected, atol=.001, rtol=0)
            or not np.allclose(meta['origin'], [-5758.34, 5585.85], atol=.001, rtol=0)):
        raise ValueError('Field store changed, review its door clearance')
    # In model coordinates the handles reach 4.61 m, the gable vents
    # project to 9.83 m on either side and rear glazing reaches -4.53 m.
    # Keep the low concrete thresholds below the walking step height.
    c, s = math.cos(.013), math.sin(.013)
    wall = np.array([[-9.85, 4.63], [-9.85, -4.56], [9.85, -4.56], [9.85, 4.63]])
    # Preserve the original frontage endpoints along the extended north
    # edge. Moving the segment joins changes how sprinting players slide.
    front = ring[[3, 0]] * [1, -1]
    north = np.array([-s, -c])
    front += (4.63 - front @ north)[:, None] * north
    outline = np.vstack((wall @ [[c, -s], [-s, -c]], front))
    return [(False, outline + meta['origin'])]


def arcade_solids(meta):
    """Fitted collision volumes for individual landmarks whose roof rings differ from their walls."""
    if meta.get('id') == 'ma-110598_899371' and meta.get('style') == 'maple_field_store':
        return field_store_solids(meta)
    if meta.get('id') == 'ma-108133_899096' and meta.get('style') == 'parallel_boat_sheds':
        return shed_solids(meta)
    if meta.get('id') == 'toa-10118' and meta.get('style') == 'Triangle Street brick offices':
        return office_solids(meta)
    if meta.get('id') != 'toa-10185' or meta.get('style') != 'Triangle Street shops':
        return []
    ring = np.asarray(meta['ring'])
    front = ring[4] - ring[3]
    length = np.linalg.norm(front)
    if len(ring) != 13 or abs(length - 27.126) > .02 or np.linalg.norm(ring[3] - [-18.74, .95]) > .02:
        raise ValueError('Triangle Street frontage changed, check arcade solids')
    x, y = front / length
    axes = np.array([[x, y], [-y, x]])
    # Keep the brick ends, piers between the three recessed fronts and the clipped rear corner.
    occupied = [[(-4.70, 1.57), (0, 1.57), (0, 2.89)]]
    for left, right in [(1.10, 9.05), (9.46, 17.72), (18.28, 21.80), (22.42, 26)]:
        occupied[0].extend([(left, 2.89), (left, 3.22), (right, 3.22), (right, 2.89)])
    occupied[0].extend([(27.12, 2.89), (27.12, 1.57), (31.79, 1.57), (31.82, 24.31),
                        (.59, 24.31), (-4.70, 20.77)])
    # The drive cover has two outer supports. Keep the strip between them and the wall open.
    for y0 in (9.99, 13.46):
        occupied.append([(36.12, y0-.19), (36.55, y0-.19), (36.55, y0+.19), (36.12, y0+.19)])
    walls = len(occupied)
    for a, b, shift in [(-1.4, .5, .12), (4.1, 7.3, 0), (12.4, 15.2, -.18), (19, 22.2, .06)]:
        occupied.append([(a-.04, shift-1.52), (b+.04, shift-1.52),
                         (b+.04, shift-.44), (a-.04, shift-.44)])
    return [(i >= walls, (ring[3] + np.asarray(poly) @ axes) * [1, -1] + meta['origin'])
            for i, poly in enumerate(occupied)]


def collision_directory(solids):
    # Optional after the last cell entry. Earlier readers stop at that entry.
    if not solids:
        return b''
    data = bytearray(struct.pack('<4sI', b'COL1', len(solids)))
    for index, polygons in solids:
        data += struct.pack('<IB', index, len(polygons))
        for low, poly in polygons:
            data += struct.pack('<BH', int(low), len(poly))  # low, vertex count
            data += np.asarray(poly, dtype='<f4').tobytes()
    return bytes(data)


def shell_path(i):
    return f'{LANDMARKS}/{i}.npz' if i in MODELS else f'{SHELLS}/{i}.npz'


def colour(hexs):
    hexs = hexs.lower()
    i = pindex.get(hexs)
    if i is None:
        i = pindex[hexs] = len(palette)
        palette.append(bytes.fromhex(hexs[1:]))
        assert i < ROLE0
    return i


def deflate(b):
    c = zlib.compressobj(6, zlib.DEFLATED, -15)
    return c.compress(b) + c.flush()


def unit_hash(*v):
    return (zlib.crc32(struct.pack('<%di' % len(v), *v)) & 0xffffff) / float(1 << 24)


def lit_room(seed, x, y, z, chance):
    """Which windows glow at night: the same answer for the painted glass and the kit window in front of it."""
    return unit_hash(seed, math.floor(x / 2.2), math.floor(y / 2.2), math.floor((z - .2) / 2.8)) < chance


# ------------------------------------------------------------------ kit
def pack_kit():
    names, info, body = [], {}, []
    files = sorted(f for f in os.listdir(G + '/out/kit') if f.endswith('.npz'))
    for f in files:
        meta, lods = load(G + '/out/kit/' + f)
        name = f[:-4]
        lods = shallow(name, lods)
        w, h = meta.get('size', (0, 0))
        if not h:
            h = float(max(0, lods[0]['pos'][:, 2].max())) if len(lods[0]['pos']) else 0
        y = lods[0]['pos'][:, 1]
        wall = name.startswith(('win_', 'door_', 'garage_', 'barn_', 'dock_', 'service_', 'storefront', 'punched_',
                                'ribbon_', 'curtain_', 'dorm_window', 'lab_window', 'shutter_'))
        flags = (1 if wall else 0) | (2 if name.startswith(FAR_KITS) else 0)
        rec = bytearray(struct.pack('<B', len(name)) + name.encode() + struct.pack('<ffB', w, h, flags))
        for l in (lods + lods)[:2] if len(lods) == 1 else lods[:2]:
            codes = np.array([ROLE0 + ROLES.index(c) if c in ROLES else colour(c) for c in l['colors'].tolist()], np.uint16)
            # brick, stone and glass keep their own material, everything else is paint or metal
            keep = np.array([SLOTS.index(s) for s in ('brick', 'stone', 'metal', 'glass', 'lit_glass', 'concrete', 'wood')])
            tri_slot = l['slot'][::3].copy()
            tri_slot[~np.isin(tri_slot, keep)] = PAINT
            subs = []
            for s in np.unique(tri_slot):
                v = np.repeat(tri_slot == s, 3)
                P, N = l['pos'][v][:, [0, 2, 1]].astype(np.float32), np.clip(np.round(l['nrm'][v][:, [0, 2, 1]] * 127), -127, 127).astype(np.int8)
                C, U = codes[l['color'][v]], l['uv'][v].astype(np.float32)
                key = np.concatenate([np.round(P * 2000).astype(np.int32), N.astype(np.int32), C[:, None].astype(np.int32),
                                      np.round(U * 200).astype(np.int32)], 1)
                _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
                idx = inv.reshape(-1, 3)[:, [0, 2, 1]].astype(np.uint16).ravel()
                subs.append(struct.pack('<BHI', int(s), len(first), len(idx)) + P[first].tobytes() + N[first].tobytes() +
                            C[first].tobytes() + U[first].tobytes() + idx.tobytes())
            rec += struct.pack('<B', len(subs)) + b''.join(subs)
        names.append(name)
        info[name] = (h,)
        body.append(bytes(rec))
    raw = struct.pack('<H', len(names)) + b''.join(body)
    return names, info, struct.pack('<II', 0x31544b46, len(raw)) + deflate(raw)


# ------------------------------------------------------------------ shells
def split_subs(lod, far, seed, chance, codes):
    """One building lod -> {slot: (pos, nrm, col, uv, idx)} with vertices shared inside each slot."""
    P = lod['pos']
    tri_slot = lod['slot'][::3].copy()
    glass = np.flatnonzero(tri_slot == GLASS)
    k = 0
    while k < len(glass):                       # painted windows are quads: two consecutive triangles
        a = glass[k]
        pair = [a]
        if k + 1 < len(glass) and glass[k + 1] == a + 1:
            pair.append(a + 1)
        c = P[np.concatenate([np.arange(t * 3, t * 3 + 3) for t in pair])].mean(0)
        if lit_room(seed, float(c[0]), float(c[1]), float(c[2]), chance):
            tri_slot[pair] = LIT
        k += len(pair)
    if far:
        tri_slot[(tri_slot != GLASS) & (tri_slot != LIT)] = PAINT
    out = {}
    for s in np.unique(tri_slot):
        v = np.repeat(tri_slot == s, 3)
        p, n = P[v], np.clip(np.round(lod['nrm'][v] * 127), -127, 127).astype(np.int8)
        c = codes[lod['color'][v]]
        u = np.zeros((len(p), 2), np.int16) if far or SLOTS[s] not in DETAIL else \
            np.clip(np.round(lod['uv'][v] * 100), -32767, 32767).astype(np.int16)
        q = np.round(p * 200).astype(np.int32)
        key = np.concatenate([q, n.astype(np.int32), c[:, None].astype(np.int32), u.astype(np.int32)], 1)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        order = np.argsort(first)               # keep file order: better cache use and compression
        rank = np.empty_like(order)
        rank[order] = np.arange(len(order))
        first = first[order]
        idx = rank[inv.ravel()].reshape(-1, 3)[:, [0, 2, 1]].ravel()
        out[int(s)] = (p[first], n[first], c[first], u[first], idx)
    return out


def blob(buildings, pieces, step):
    """buildings: list of (dx, dnorth, {slot:(...)})"""
    slots = sorted({s for b in buildings for s in b[2]})
    head, body = [struct.pack('<fB', step, len(slots))], []
    for s in slots:
        runs, P, N, C, U, I = [], [], [], [], [], []
        for bi, (dx, dn, subs) in enumerate(buildings):
            if s not in subs:
                continue
            p, n, c, u, idx = subs[s]
            if len(p) > 65535:                  # break a huge building into runs
                chunks = []
                tri = idx.reshape(-1, 3)
                for a in range(0, len(tri), 20000):
                    used, inv = np.unique(tri[a:a + 20000], return_inverse=True)
                    chunks.append((p[used], n[used], c[used], u[used], inv.ravel()))
            else:
                chunks = [(p, n, c, u, idx)]
            for p, n, c, u, idx in chunks:
                q = np.empty((len(p), 3), np.float64)
                q[:, 0] = (dx + p[:, 0]) / step
                q[:, 1] = p[:, 2] / step
                q[:, 2] = (dn + p[:, 1]) / step
                runs.append(struct.pack('<HHI', bi, len(p), len(idx)))
                P.append(np.clip(np.round(q), -32767, 32767).astype(np.int16))
                N.append(n[:, [0, 2, 1]])
                C.append(c)
                U.append(u)
                I.append(idx.astype(np.uint16))
        nv, ni = sum(map(len, P)), sum(map(len, I))
        head.append(struct.pack('<BHII', s, len(runs), nv, ni))
        body.append(b''.join(runs) + b''.join(np.concatenate(a).tobytes() for a in (P, N, C, U, I)))
    tail = [struct.pack('<I', len(pieces))]
    if pieces:
        cols = list(zip(*pieces))
        for col, t in zip(cols, ('<u2', '<u2', 'u1', 'u1', '<i2', '<i2', '<i2', '<u2', '<u2', '<u2')):
            tail.append(np.array(col, np.dtype(t)).tobytes())
    return b''.join(head + body + tail)


def on_road(recs, routes):
    """Generated buildings on mapped roads, including surveyed traffic islands."""
    from shapely.geometry import Polygon, LineString
    from shapely.strtree import STRtree
    half = [2.85, 4.3, 5, 5.9, 7]
    tree = STRtree([Polygon([(r['origin'][0] + x, r['origin'][1] - y) for x, y in r['ring']]) for r in recs])
    # #415. The western roundabout replaced this survey footprint. The
    # circulating lanes curve around it, 5.56 m from the nearest edge.
    # Spring 2025 MassGIS imagery, tile 19/193998/156518, pixel (17, 35).
    # Restrict the exception to the old unanchored ring. Keep the survey.
    out = {r['id'] for r in recs if r['id'] == 'toa-309'
           and not r.get('game') and not r.get('protected')
           and r['origin'] == [-1035.33, 7900.19]
           and r['ring'] == [[-1.49, 11.92], [-8.09, -8.89], [1.49, -11.93], [8.09, 8.88]]}
    with open(routes) as source:
        streets = json.load(source)['roads']
    for road in streets:
        kind, a = road[1], road[2]
        if len(a) >= 4:
            line = LineString(list(zip(a[::2], a[1::2])))
            for j in tree.query(line, predicate='dwithin', distance=1.5 if kind == 0 else half[kind] * .8):
                out.add(recs[int(j)]['id'])
    return out


def without_record(known):
    """Survey gaps. Only cloud_extra buildings replace an existing map anchor."""
    town = json.load(open(os.path.join(G, '..', '..', 'src', 'map.json'), encoding='utf8'))['buildings']
    out = []
    # The dam is beyond the town survey. It has neither an old shell nor
    # a map anchor. Keep this opt-in specific to the verified shoreline lot.
    if 'atkins-gatehouse' in MODELS - known:
        gate, _ = load(shell_path('atkins-gatehouse'))
        out.append(dict(id='atkins-gatehouse', origin=gate['origin'], ring=gate['ring'],
                        kind='large', protected=None, game=[]))
    for i in sorted(m for m in MODELS - known if m.startswith('cloud_extra_')):
        meta, _ = load(shell_path(i))
        x, y = meta['origin']
        old = min(town, key=lambda b: math.hypot(b[0] - x, b[1] - y))
        if math.hypot(old[0] - x, old[1] - y) > 4:
            print('left out, no map building under it:', i)
            continue
        out.append(dict(id=i, origin=meta['origin'], ring=meta['ring'], kind='large', protected=None, game=[[old[0], old[1]]]))
    return out


# Reviewed shallow wall bases below the model floor (metres). These meshes
# have no deep skirt. Only extend the bottom course, never steps or trim.
SHALLOW_BASES = {
    'ma-111595_900197': (-.64, 'clapboard'),
    'toa-15398': (-.45, 'concrete'),
    'toa-4553': (-.76, 'clapboard'),
}


def raise_to_street(rec, meta, lods, tree):
    """Lift a one-off building so its street front stands on the street, and let its foundation follow the slope down."""
    g = seat(rec, tree)
    up = meta['seat'] if meta.get('seat') is not None else default_seat(g)
    foot = min(-1.2, g['low'] - up - .3)          # below the model's own floor
    base = SHALLOW_BASES.get(rec['id']) if not rec.get('protected') else None
    for l in lods:
        p = np.array(l['pos'], dtype=float)
        low = p[:, 2] <= min(-1.0, p[:, 2].min() + .3)
        if base and abs(p[:, 2].min() - base[0]) < .001:
            bottom = np.abs(p[:, 2] - base[0]) < .001
            # Include the underside of a closed slab so it stays watertight.
            if np.all(l['slot'][bottom] == SLOTS.index(base[1])) and np.all(l['nrm'][bottom, 2] <= .001):
                low = bottom
        drop = np.where(low, np.minimum(0, foot - p[:, 2]), 0)
        p[:, 2] += drop + up
        uv = np.array(l['uv'], dtype=float)
        side = np.abs(np.asarray(l['nrm'])[:, 2]) < .5
        uv[:, 1] += np.where(side, drop, 0)
        l['pos'], l['uv'] = p.astype(np.float32), uv.astype(np.float32)
    meta['pieces'] = [[a[0], a[1], a[2], a[3] + up, *a[4:]] for a in meta['pieces']]


def main():
    t0 = time.time()
    seat_roads = roads()
    args = sys.argv[1:]
    out = args[args.index('--out') + 1] if '--out' in args else DEF_OUT
    only = set(open(args[args.index('--sample') + 1]).read().split()) if '--sample' in args else None
    recs = json.load(open(G + '/records/buildings.json'))
    recs += without_record({r['id'] for r in recs})
    MODELS.difference_update(r['id'] for r in recs if r['protected'] and r['id'] not in REPLACE)
    schemes = json.load(open(G + '/lib/schemes.json'))
    scales = json.load(open(G + '/tex/scale.json'))
    scheme_codes = [[colour(s[r]) for r in ROLES] for s in schemes]
    kit_names, kit_info, kit_bytes = pack_kit()
    kit_id = {n: i for i, n in enumerate(kit_names)}

    # Only records the game has no building for: where an old plain model stands beside the road anyway, ours replaces it.
    blocked = on_road([r for r in recs if not r.get('game') and (not r['protected'] or r['id'] in REPLACE)],
                      os.path.join(out, 'StreamingAssets', 'Amherst', 'routes.bin'))
    cells, missing = {}, []
    for r in recs:
        if (r['protected'] and r['id'] not in REPLACE) or (r['id'] in blocked and r['id'] not in MODELS) or (only is not None and r['id'] not in only):
            continue
        f = shell_path(r['id'])
        if not os.path.exists(f):
            missing.append(r['id'])
            continue
        ox, os_ = r['origin']
        cells.setdefault((math.floor(ox / CELL), math.floor(os_ / CELL)), []).append(r)

    solids = []
    directory, table, blobs, skipped_pieces = [], [], [], {}
    tall = set()   # cells with a building over 30 m: the game keeps those in sight for kilometres
    nb, tris, verts = 0, [0, 0], [0, 0]
    for key in sorted(cells):
        cx, cz = key[0] * CELL + CELL / 2, key[1] * CELL + CELL / 2
        near, far, pieces, reach = [], [], [], [0.0, 0.0]
        rows = cells[key]
        for bi, r in enumerate(rows):
            meta, lods = load(shell_path(r['id']))
            if float(lods[1]['pos'][:, 2].max(initial=0)) > 30:
                tall.add(key)
            if r['id'] in MODELS:
                raise_to_street(r, meta, lods, seat_roads)
                polygons = arcade_solids(meta)
                if polygons:
                    solids.append((nb + bi, polygons))
            ox, os_ = meta['origin']
            dx, dn = ox - cx, -(os_ - cz)
            seed = zlib.crc32(r['id'].encode()) & 0x7fffffff
            chance = .22 if r['kind'] == 'house' else .09 if r['kind'] == 'large' else .03
            scheme = int(meta.get('scheme', 0)) % len(schemes)
            for i, (lst, l) in enumerate(((near, lods[0]), (far, lods[1]))):
                codes = np.array([scheme_codes[scheme][ROLES.index(c)] if c in ROLES else colour(c)
                                  for c in l['colors'].tolist()], np.uint16)
                subs = split_subs(l, i == 1, seed, chance, codes)
                lst.append((dx, dn, subs))
                for p, *_, idx in subs.values():
                    tris[i] += len(idx) // 3
                    verts[i] += len(p)
                    if len(p):
                        reach[i] = max(reach[i], float(np.abs(p[:, 0] + dx).max()), float(np.abs(p[:, 1] + dn).max()),
                                       float(np.abs(p[:, 2]).max()))
            for name, x, y, z, yaw, sx, sz in meta['pieces']:
                k = kit_id.get(name)
                if k is None:
                    skipped_pieces[name] = skipped_pieces.get(name, 0) + 1
                    continue
                lit = lit_room(seed, x, y, z + kit_info[name][0] * sz / 2, chance)
                pieces.append([bi, k, scheme, int(lit), dx + x, z, dn + y,
                               int(round(-yaw / (2 * math.pi) * 65536)) % 65536,
                               min(65535, int(round(sx * 1000))), min(65535, int(round(sz * 1000)))])
                reach[0] = max(reach[0], abs(dx + x), abs(dn + y), abs(z))
            directory.append(struct.pack('<ffH', ox, os_, len(r['ring'])) +
                             b''.join(struct.pack('<ff', x, -y) for x, y in r['ring']) +
                             struct.pack('<B', min(255, len(r['game']))) +
                             b''.join(struct.pack('<ff', *a) for a in r['game'][:255]))
        step = [max(.005, v / 32700) for v in reach]
        for p in pieces:
            for j in (4, 5, 6):
                p[j] = max(-32767, min(32767, int(round(p[j] / step[0]))))
        n_raw, f_raw = blob(near, pieces, step[0]), blob(far, [], step[1])
        table.append((key, nb, len(rows)))
        blobs.append((deflate(n_raw), len(n_raw), deflate(f_raw), len(f_raw)))
        nb += len(rows)

    head = bytearray(struct.pack('<III', 0x31424146, 1, len(palette)) + b''.join(palette))
    head += struct.pack('<B', len(SLOTS))
    for s in SLOTS:
        head += struct.pack('<B', len(s)) + s.encode() + struct.pack('<f', scales.get(s, 0) if s in DETAIL else 0)
    head += np.array(scheme_codes, '<u2').tobytes() + bytes((12 - len(schemes)) * 8)
    head += struct.pack('<II', nb, len(table))
    dir_fixed = b''.join(directory)
    collision = collision_directory(solids)
    entry = struct.Struct('<hhIHIIIIII')

    def cell_table(base):
        t, at = [], base
        for (key, first, count), (n, nr, f, fr) in zip(table, blobs):
            t.append(entry.pack(key[0], key[1], first, count, at, len(n), nr, at + len(n), len(f), fr))
            at += len(n) + len(f)
        return b''.join(t)

    # the offsets live inside the packed directory: reserve a little room, then pad (deflate ignores the tail)
    base = len(head) + 8 + len(deflate(dir_fixed + cell_table(0) + collision)) + len(table) * 8 + 64
    d = dir_fixed + cell_table(base) + collision
    z = deflate(d)
    assert len(head) + 8 + len(z) <= base
    z += bytes(base - len(head) - 8 - len(z))
    sa = os.path.join(out, 'StreamingAssets', 'Amherst')
    os.makedirs(sa, exist_ok=True)
    with open(sa + '/fabric.bin.tmp', 'wb') as fh:
        fh.write(head + struct.pack('<II', len(z), len(d)) + z)
        for n, _, f, _ in blobs:
            fh.write(n + f)
    os.replace(sa + '/fabric.bin.tmp', sa + '/fabric.bin')
    open(sa + '/fabrickit.bin', 'wb').write(kit_bytes)
    open(sa + '/fabrictall.txt', 'w').write(''.join(f'{x} {z}\n' for x, z in sorted(tall)))
    tex = os.path.join(out, 'Resources', 'Fabric')
    os.makedirs(tex, exist_ok=True)
    for s in DETAIL:
        src, dst = f'{G}/tex/{s}_detail.png', f'{tex}/{s}_detail.png'
        if os.path.exists(src) and (not os.path.exists(dst) or open(src, 'rb').read() != open(dst, 'rb').read()):
            shutil.copyfile(src, dst)
    size = os.path.getsize(sa + '/fabric.bin')
    print(f'{nb} buildings in {len(table)} cells; near {tris[0]:,} tris {verts[0]:,} verts, far {tris[1]:,} tris '
          f'{verts[1]:,} verts; {len(palette)} colours; {len(kit_names)} kit pieces')
    print(f'fabric.bin {size / 1e6:.1f} MB (near {sum(len(b[0]) for b in blobs) / 1e6:.1f}, far '
          f'{sum(len(b[2]) for b in blobs) / 1e6:.1f}), fabrickit.bin {len(kit_bytes) / 1e3:.0f} kB; '
          f'{len(missing)} unprotected records without a shell; {len(blocked)} left out for standing on a road; unknown pieces {skipped_pieces}; {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
