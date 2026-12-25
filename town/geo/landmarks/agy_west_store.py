"""1979 roadside commercial store in Hadley (ma-111501_900033).

MEASURED  Footprint ring (17 corners, ~1,059 m2, year 1979, stories 1.5, Commercial) and front/street metadata
          from records/buildings.json; spring 2024 USGS laser scan (scan/ma-111501_900033.npz) in building
          coordinates (u along the street front at -43.71 deg, v toward the back):
          - Front cross-gable across the street face (v = -13.75 to -5.7), ridge at v = -9.68, z = 9.05 m,
            26.6 deg (0.50) slopes, eaves ~6.7-7.0 m; brick chimney rising on the ridge at (u=-5.9, v=-9.7) to 10.1 m.
          - Front covered porch shed roof along the west front (u = -16.0 to +3.6, v = -16.65 to -13.75),
            sloping from z = 4.53 m at the storefront wall down to z = 3.20 m at the porch fascia.
          - Projecting entrance cross-gable on the east-center front (u = 1.9 to 11.5, v = -15.10 to -11.54),
            ridge at u = 4.375, z = 8.12 m with an asymmetric east catslide slope down to z = 3.13 m at u = 11.5,
            plus a low shed canopy (z = 3.15 to 3.45 m) over u = 11.5 to 14.9.
          - West rear hall gable (u = -17.67 to +4.355, v = -5.7 to +16.95), ridge at u = -5.48, z = 6.51 m,
            18.4 deg (0.33) slopes down to z = 2.56 m on the west eave and z = 3.25 m on the alley side;
            rear skirt roof (v = -5.7 to -3.8, z = 4.45 down to 3.65 m) behind the front gable;
            north projection over the alley junction (u = 3.8 to 5.4, v = -5.7 to -4.4, z = 7.05 to 6.40 m);
            two rooftop vent hoods on the east slope near (1.8, 8.5) and (2.8, 10.5).
          - Central flat-roofed breezeway/link (u = 4.355 to 6.583, v = -4.4 to +11.90) at z = 3.25 m.
          - East wing (u = 6.583 to 23.66, clipped by the angled NE wall): connector gable (v = -5.7 to -2.2,
            ridge at u = 11.73, z = 6.09 m) and wider rear gable (v = -2.2 to NE wall, ridge at u = 14.65, z = 7.06 m),
            both with 18.4 deg (0.33) slopes; ground at z ~ 0 in front, sloping down to ~ -0.6 m at the back/east.
INFERRED  Storefront wall set back at v = -13.75 behind the west front porch (edge 4 at v = -16.38 is the porch
          deck edge) and flush at v = -14.07 along edge 6; porch posts along v = -16.15; main entrance under the
          entrance gable at edge 6; enclosed utility wall at the north end of the flat 3.25 m breezeway link;
          east-connector roof stepping up cleanly to the taller east rear gable at v = -2.2.
MADE UP   No shop name or logo (unknown). Wall materials and colours (warm cream clapboard, muted board-and-batten
          rear wings, weathered brick base with cast-stone water-table sill, off-white corner/rake trim, charcoal-brown
          asphalt shingles, dark standing-seam porch/canopy metal, dark bronze commercial frames); exact window
          and storefront bay counts, 2.1 m commercial and service doors, porch lights, benches, meters, louvers,
          downpipes, and rooftop HVAC units, ductwork and roof hatch on the flat breezeway roof.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME = 'agy_west_store'
ID = 'ma-111501_900033'
IDS = [ID]
A = -43.71109433811737

# Materials & colours
CLAP = '#d7cfbc'
CLAP2 = '#cbc2ae'
BATT = '#c2b9a5'
BRICK = '#894b3c'
BRICK_DK = '#753f32'
STONE_SILL = '#cdc5b3'
TRIM = '#ece8dc'
TRIM2 = '#ddd8ca'
ASH = '#4e4944'
ASH2 = '#58524c'
SEAM = '#434a4c'
MEMB = '#484a4c'
FRAME_DK = '#323538'
GLASS_C = '#2a3836'
DOOR_STL = '#8c908b'
UNIT_C = '#a5a8a3'
COPP = '#626866'
CONC = '#9b9890'
FOOT = -1.60

# Exact roof plane functions in building (u, v) coordinates
def z_west_w(u, v): return 0.3243 * u + 8.2875
def z_west_e(u, v): return -0.3321 * u + 4.6898
U_WEST_R = -5.481

def z_east_w(u, v): return 0.3330 * u + 2.1844
def z_east_e(u, v): return -0.3318 * u + 11.9238
def z_ce_e(u, v): return -0.3342 * u + 10.0094
U_EAST_R = 14.645
U_CE_R = 11.727

def z_fg_s(u, v): return 0.5000 * v + 13.8900
def z_fg_n(u, v): return -0.5000 * v + 4.2100
V_FG_R = -9.680

def z_porch(u, v): return 0.4564 * v + 10.8119

U_FE_R = 4.375
def z_fe_w(u, v): return 8.1200 - 0.5800 * (U_FE_R - u)
def z_fe_e(u, v): return 8.1200 - 0.7000 * (u - U_FE_R)

def z_skirt(u, v): return 4.45 - 0.42 * (v + 5.7)
def v_e12(u): return 11.904 - 0.5078 * (u - 10.672)


def shop_win(x, w, z0, z1, nv=2, nh=1, depth=0.22):
    return W(x, w, z0, z1, bars=(nv - 1, nh), head=None, sill=False, frame=FRAME_DK, glass=GLASS_C, depth=depth)


def comm_door(f, x, w=1.85, z0=0.08, h=2.10, trans=0.45, depth=0.52):
    """Recessed glazed commercial double door (2.10 m leaf height) with transom and aluminum frame."""
    zt = z0 + h
    z1 = zt + trans
    x0, x1 = x - w / 2, x + w / 2
    f.poly([(x0, depth, z1), (x1, depth, z1), (x1, 0, z1), (x0, 0, z1)], 'paint', TRIM2)
    f.poly([(x0, 0, z0), (x1, 0, z0), (x1, depth, z0), (x0, depth, z0)], 'concrete', CONC)
    f.poly([(x0, depth, z0), (x0, depth, z1), (x0, 0, z1), (x0, 0, z0)], 'paint', TRIM2)
    f.poly([(x1, 0, z0), (x1, 0, z1), (x1, depth, z1), (x1, depth, z0)], 'paint', TRIM2)
    f.poly([(x0, depth, z0), (x1, depth, z0), (x1, depth, z1), (x0, depth, z1)], 'glass', GLASS_C)
    d = depth - 0.04
    ix0, ix1, iz0, iz1 = x0 + 0.01, x1 - 0.01, z0 + 0.01, z1 - 0.01
    bx(f, ix0, ix0 + 0.06, d - 0.04, d + 0.02, iz0, iz1, FRAME_DK, 'metal', 'b')
    bx(f, ix1 - 0.06, ix1, d - 0.04, d + 0.02, iz0, iz1, FRAME_DK, 'metal', 'b')
    bx(f, ix0 + 0.06, ix1 - 0.06, d - 0.04, d + 0.02, iz1 - 0.06, iz1, FRAME_DK, 'metal', 'b')
    bx(f, ix0 + 0.06, ix1 - 0.06, d - 0.04, d + 0.02, zt - 0.04, zt + 0.04, FRAME_DK, 'metal', 'b')
    bx(f, x - 0.035, x + 0.035, d - 0.04, d + 0.02, iz0, zt - 0.04, FRAME_DK, 'metal', 'b')
    lw = (w - 0.21) / 2
    for s in (-1, 1):
        cx = x + s * (0.035 + lw / 2)
        la, lb = cx - lw / 2, cx + lw / 2
        bx(f, la, la + 0.065, d - 0.065, d - 0.04, iz0, zt - 0.04, FRAME_DK, 'metal', 'b')
        bx(f, lb - 0.065, lb, d - 0.065, d - 0.04, iz0, zt - 0.04, FRAME_DK, 'metal', 'b')
        bx(f, la + 0.065, lb - 0.065, d - 0.065, d - 0.04, iz0, z0 + 0.24, FRAME_DK, 'metal', 'b')
        bx(f, la + 0.08, lb - 0.08, d - 0.095, d - 0.065, z0 + 0.98, z0 + 1.03, '#c4c7c4', 'metal', 'b')


def service_door(f, x, z0, w=1.05, h=2.10, double=False):
    """Steel back/side service door (2.10 m high) with frame, handle, kickplate and overhead lamp."""
    tw = w * 1.85 if double else w
    bx(f, x - tw / 2 - 0.06, x + tw / 2 + 0.06, 0, 0.06, z0, z0 + h + 0.06, FRAME_DK, 'metal', 'bd')
    n = 2 if double else 1
    lw = tw / n
    for i in range(n):
        cx = x - tw / 2 + lw * (i + 0.5)
        q(f, cx - lw / 2 + 0.03, cx + lw / 2 - 0.03, z0 + 0.02, z0 + h, 0.07, DOOR_STL, 'metal_panel')
        bx(f, cx - lw / 2 + 0.06, cx + lw / 2 - 0.06, 0.06, 0.08, z0 + 0.02, z0 + 0.24, '#6b6f6c', 'metal', 'bd')
        hx = cx + (lw * 0.35 if i == 0 and n == 1 else (0.12 - lw / 2 if i == 1 else lw / 2 - 0.16))
        bx(f, hx - 0.02, hx + 0.02, 0.07, 0.13, z0 + 0.92, z0 + 1.08, '#c5c7c2', 'metal', 'b')
    lamp(f, x, z0 + h + 0.32)


def meters(f, x, z0):
    """Electrical meter bank, disconnect box and vertical conduit pipes on service wall."""
    bx(f, x - 0.55, x + 0.55, 0, 0.14, z0 + 0.95, z0 + 1.65, '#9ea3a0', 'metal', 'b')
    for dx in (-0.28, 0.28):
        f.tube((x + dx, -0.15, z0 + 1.32), (x + dx, -0.22, z0 + 1.32), 0.13, n=10, slot='metal', color='#cfd2cd')
    bx(f, x + 0.72, x + 1.08, 0, 0.16, z0 + 1.05, z0 + 1.60, '#787d7a', 'metal', 'b')
    for dx in (-0.28, 0.28, 0.90):
        f.tube((x + dx, -0.05, z0 - 0.2), (x + dx, -0.05, z0 + 2.85), 0.025, n=6, slot='metal', color='#666a68', caps=False)


def stoop(f, x, w, z_top=0.04, z_bot=-0.75):
    """Concrete service landing and steps reaching down to sloped ground."""
    d = 1.00
    bx(f, x - w / 2 - 0.25, x + w / 2 + 0.25, 0, d, z_bot, z_top, CONC, 'concrete', 'bd')
    steps_h = z_top - z_bot
    n = max(2, round(steps_h / 0.18))
    h = steps_h / n
    for i in range(n):
        bx(f, x - w / 2 - 0.2, x + w / 2 + 0.2, d + i * 0.30, d + (i + 1) * 0.30, z_bot, z_top - (i + 1) * h, CONC, 'concrete', 'bd')


def corner_boards(f, L, z0, z1, left=True, right=True):
    if left:
        bx(f, 0.0, 0.14, 0, 0.032, z0, z1, TRIM, 'wood', 'bd')
    if right:
        bx(f, L - 0.14, L, 0, 0.032, z0, z1, TRIM, 'wood', 'bd')


def cut_wall_band(f, L, z0, z1, color, cuts, slot):
    """Flat wall quads from z0 to z1 with rectangular holes cut out for every item in cuts."""
    all_cuts = sorted({0.0, L, *[c['x0'] for c in cuts], *[c['x1'] for c in cuts]})
    runs = []
    for a, b in zip(all_cuts, all_cuts[1:]):
        if b - a < 0.002:
            continue
        z = z0
        segs = []
        for o in sorted((c for c in cuts if c['x0'] < a + 0.001 and c['x1'] > b - 0.001), key=lambda o: o['z0']):
            if o['z0'] > z + 0.002:
                segs.append((z, min(z1, o['z0'])))
            z = max(z, o['z1'])
        if z1 > z + 0.002:
            segs.append((z, z1))
        if runs and runs[-1][2] == segs:
            runs[-1][1] = b
        else:
            runs.append([a, b, segs])
    for a, b, segs in runs:
        for s0, s1 in segs:
            q(f, a, b, s0, s1, 0, color, slot)


def sloped_wall(m, p0, p1, z_bot, z_pts, color, slot, lod, ops=(), brick_top=0.68, sill=True, doors=(), extra=None):
    """Wall along p0->p1 from z_bot up to piecewise-linear top z_pts=[(s,z)...], with brick base and openings."""
    def fn(f, L):
        z_min_top = min(z for _, z in z_pts)
        O = [o for o in ops if o['z1'] < z_min_top - 0.05]
        door_cuts = []
        for d in doors:
            tw = d['w'] * 1.85 if d.get('double') else d['w']
            door_cuts.append(dict(x0=d['x'] - tw / 2, x1=d['x'] + tw / 2, z0=d['z0'], z1=d['z0'] + d['h'] + d.get('trans', 0)))
        cuts_ops = list(O) + door_cuts
        if lod:
            pts = [(0, 0, z_bot), (L, 0, z_bot)] + [(s, 0, z) for s, z in reversed(z_pts)]
            f.poly(pts, slot, color)
            if brick_top > z_bot:
                q(f, 0, L, z_bot, min(brick_top, z_min_top), 0.008, BRICK, 'brick')
            for o in cuts_ops:
                q(f, o['x0'], o['x1'], o['z0'], o['z1'], 0.025, GLASS_C if o in O or any(d.get('comm') for d in doors) else DOOR_STL, 'glass' if o in O else 'metal')
            return
        hole_cuts = list(O) + [dc for d, dc in zip(doors, door_cuts) if d.get('comm')]
        cut_wall_band(f, L, z_bot, z_min_top, color, hole_cuts, slot)
        for o in O:
            opening(f, o, color, slot)
        if brick_top > z_bot:
            t = 0.0
            gaps = sorted((o['x0'], o['x1']) for o in cuts_ops if o['z0'] < brick_top + 0.05)
            for a, b in [*gaps, (L, L)]:
                if a - t > 0.04:
                    bx(f, t, a, 0, 0.038, z_bot, brick_top - 0.08 if sill else brick_top, BRICK, 'brick', 'bdu' if sill else 'bd')
                    if sill:
                        bx(f, t, a, 0, 0.065, brick_top - 0.08, brick_top, STONE_SILL, 'stone', 'bd')
                t = max(t, b)
        for o in O:
            if o['z0'] > brick_top + 0.02:
                bx(f, o['x0'] - 0.08, o['x1'] + 0.08, 0, 0.08, o['z0'] - 0.10, o['z0'], STONE_SILL, 'stone', 'b')
            bx(f, o['x0'] - 0.06, o['x1'] + 0.06, 0, 0.04, o['z1'], o['z1'] + 0.10, TRIM, 'wood', 'b')
        for d in doors:
            if d.get('comm'):
                comm_door(f, d['x'], d['w'], d['z0'], d['h'], d.get('trans', 0.45), d.get('depth', 0.52))
            else:
                service_door(f, d['x'], d['z0'], d['w'], d['h'], d.get('double', False))
        if max(z for _, z in z_pts) > z_min_top + 0.02:
            poly_pts = [(0, 0, z_min_top), (L, 0, z_min_top)] + [(s, 0, z) for s, z in reversed(z_pts)]
            f.poly(poly_pts, slot, color)
        if extra:
            extra(f, L)
    face(m, p0, p1, fn)


def roof_slab(m, poly_uv, zfn, slot, color, thick=0.18, lod=0, fascia_edges=None, fascia_col=TRIM):
    """Sloped roof polygon with soffit and perimeter fascia/rake boards."""
    top = [(u, v, zfn(u, v)) for u, v in poly_uv]
    m.poly(top, slot, color)
    if lod:
        return
    bot = [(u, v, zfn(u, v) - thick) for u, v in reversed(poly_uv)]
    m.poly(bot, 'wood', fascia_col)
    n = len(poly_uv)
    for i in range(n):
        if fascia_edges is not None and i not in fascia_edges:
            continue
        a, b = poly_uv[i], poly_uv[(i + 1) % n]
        za, zb = zfn(*a), zfn(*b)
        m.poly([(a[0], a[1], za - thick), (b[0], b[1], zb - thick), (b[0], b[1], zb), (a[0], a[1], za)], 'wood', fascia_col)


def build_walls(m, lod):
    # --- 1. West Front Storefront (set back at v=-13.75 under covered porch, u = -15.99 .. +3.59) ---
    p_w = (-15.99, -13.75)
    p_e = (3.59, -13.75)
    porch_ops = [
        shop_win(2.1, 2.8, 0.78, 2.58, nv=3, nh=1),
        shop_win(5.5, 2.8, 0.78, 2.58, nv=3, nh=1),
        shop_win(12.2, 2.8, 0.78, 2.58, nv=3, nh=1),
        shop_win(15.6, 2.8, 0.78, 2.58, nv=3, nh=1),
        shop_win(18.2, 1.5, 0.78, 2.58, nv=2, nh=1),
    ]
    porch_doors = [dict(x=8.85, w=1.80, z0=0.08, h=2.10, trans=0.40, depth=0.45, comm=True)]
    def porch_wall_extra(f, L):
        # Blank framed fascia sign panel centered over the porch (NO text/logo)
        bx(f, 3.2, L - 3.2, 0, 0.06, 4.95, 6.35, TRIM, 'wood', 'b')
        bx(f, 3.4, L - 3.4, 0.06, 0.09, 5.08, 6.22, CLAP2, 'paint', 'b')
        corner_boards(f, L, 0.68, 6.95, left=True, right=False)
        for lx in (7.5, 10.2, 16.9):
            lamp(f, lx, 2.40)
    sloped_wall(m, p_w, p_e, FOOT, [(0, 7.02), (19.58, 7.02)], CLAP, 'clapboard', lod,
                ops=porch_ops, brick_top=0.68, doors=porch_doors, extra=porch_wall_extra)

    # Porch concrete deck (v = -16.38 .. -13.75, u = -15.98 .. +3.58)
    m.box(-15.98, 3.58, -16.38, -13.75, FOOT, 0.08, 'concrete', CONC, 'b')
    if not lod:
        m.box(-15.98, 3.58, -16.41, -16.38, FOOT, 0.04, 'brick', BRICK_DK, 'bd')
        for pu in (-15.3, -10.8, -6.3, -1.8, 2.7):
            zv = z_porch(pu, -16.15) - 0.16
            m.box(pu - 0.17, pu + 0.17, -16.32, -15.98, 0.081, 0.72, 'brick', BRICK, 'd')
            m.box(pu - 0.20, pu + 0.20, -16.35, -16.0, 0.72, 0.80, 'stone', STONE_SILL, 'd')
            m.box(pu - 0.10, pu + 0.10, -16.25, -16.05, 0.80, zv, 'wood', TRIM, 'du')
        for lu in (-13.0, -8.5, -4.0, 0.5):
            m.box(lu - 0.16, lu + 0.16, -15.2, -14.88, 3.28, 3.32, 'lit_glass', '#efe2b0', 'u')
        def bench_cb(f, L):
            bench(f, 3.8, 0.35, 0.08)
            bench(f, 13.8, 0.35, 0.08)
        face(m, p_w, p_e, bench_cb)

    # --- 2. East-Center Front Entrance Wall (Edge 6: u = +3.59 .. +14.90, v = -14.07) ---
    def z_edge6(u):
        if u <= 6.24:
            return max(z_fg_s(u, -14.07), z_fe_w(u, -14.07) if u < U_FE_R else z_fe_e(u, -14.07))
        return z_fg_s(u, -14.07)
    e6_zpts = [
        (0.0, z_edge6(3.59)),
        (U_FE_R - 3.59, z_edge6(U_FE_R)),
        (6.24 - 3.59, z_edge6(6.24)),
        (11.31, z_edge6(14.90)),
    ]
    e6_ops = [
        shop_win(5.85, 2.35, 0.78, 2.58, nv=2, nh=1),
        shop_win(9.15, 2.55, 0.78, 2.58, nv=3, nh=1),
    ]
    e6_doors = [dict(x=2.40, w=2.05, z0=0.04, h=2.10, trans=0.45, depth=0.58, comm=True)]
    def e6_extra(f, L):
        for sx in (1.05, 3.75):
            bx(f, sx - 0.35, sx + 0.35, 0, 0.05, 0.04, 2.59, FRAME_DK, 'metal', 'b')
            q(f, sx - 0.28, sx + 0.28, 0.74, 2.52, 0.06, GLASS_C, 'glass')
        for lx in (0.55, 4.25):
            lamp(f, lx, 2.35)
        bx(f, 0.3, 4.6, 0, 1.15, FOOT, 0.04, CONC, 'concrete', 'bd')
        corner_boards(f, L, 0.68, 6.75, left=True, right=True)
    sloped_wall(m, (3.59, -14.07), (14.90, -14.07), FOOT, e6_zpts, CLAP, 'clapboard', lod,
                ops=e6_ops, brick_top=0.68, doors=e6_doors, extra=e6_extra)

    # Edge 5 return wall between v=-14.07 and v=-13.75 (skip 'f' face so it doesn't overlap Edge 6 at v=-14.07)
    m.box(3.59, 3.63, -14.07, -13.75, FOOT, 7.02, 'clapboard', CLAP, 'fl')

    # Edge 7 & Edge 8 (east return of front gable)
    sloped_wall(m, (14.90, -14.07), (14.91, -11.78), FOOT, [(0, 6.86), (2.29, 8.00)], CLAP, 'clapboard', lod,
                extra=lambda f, L: (corner_boards(f, L, 0.68, 6.86), downpipe(f, 0.18, 6.70)))
    sloped_wall(m, (14.91, -11.78), (18.10, -11.77), FOOT, [(0, 8.00), (3.19, 8.00)], CLAP, 'clapboard', lod,
                ops=[shop_win(1.6, 1.55, 0.78, 2.58, nv=2, nh=1)],
                extra=lambda f, L: corner_boards(f, L, 0.68, 7.90))

    # --- 3. Front Gable End Walls (West Edge 3 & East Edge 9) ---
    sloped_wall(m, (-15.99, -2.11), (-15.99, -13.75), FOOT,
                [(0.0, 3.10), (3.59, 3.70), (3.60, 7.05), (7.57, 9.05), (11.64, 7.02)],
                CLAP, 'clapboard', lod,
                ops=[shop_win(5.8, 1.35, 0.78, 2.25, nv=2, nh=1), shop_win(9.4, 1.35, 0.78, 2.25, nv=2, nh=1)],
                extra=lambda f, L: (bx(f, 7.1, 8.05, 0, 0.05, 6.9, 8.0, TRIM, 'wood', 'b'),
                                    q(f, 7.18, 7.97, 6.98, 7.92, 0.06, GLASS_C, 'glass'),
                                    corner_boards(f, L, 0.68, 6.95, left=False, right=True),
                                    downpipe(f, 0.15, 3.10)))

    sloped_wall(m, (18.10, -11.77), (18.10, -1.85), FOOT,
                [(0.0, 8.00), (2.09, 9.05), (6.07, 7.05), (6.08, 3.96), (9.92, 3.96)],
                CLAP, 'clapboard', lod,
                ops=[shop_win(2.1, 1.35, 0.78, 2.25, nv=2, nh=1), shop_win(7.9, 1.35, 0.78, 2.25, nv=2, nh=1)],
                extra=lambda f, L: (bx(f, 1.6, 2.55, 0, 0.05, 6.9, 8.0, TRIM, 'wood', 'b'),
                                    q(f, 1.68, 2.47, 6.98, 7.92, 0.06, GLASS_C, 'glass'),
                                    corner_boards(f, L, 0.68, 7.90, left=True, right=False),
                                    downpipe(f, 9.75, 3.96)))

    # --- 4. West Rear Hall Walls (Edges 0, 1, 2) ---
    sloped_wall(m, (-17.67, -2.11), (-15.99, -2.11), FOOT, [(0, 2.56), (1.68, 3.10)], BATT, 'board_batten', lod)
    sloped_wall(m, (-17.67, 16.95), (-17.67, -2.11), FOOT, [(0, 2.56), (19.06, 2.56)], BATT, 'board_batten', lod,
                ops=[shop_win(x, 1.25, 0.78, 2.10, nv=2, nh=1) for x in (6.8, 10.6, 14.4)],
                doors=[dict(x=3.2, w=1.0, z0=0.04, h=2.10)],
                extra=lambda f, L: (stoop(f, 3.2, 1.0, 0.04, -0.45), corner_boards(f, L, 0.68, 2.50),
                                    downpipe(f, 0.22, 2.56), downpipe(f, L - 0.22, 2.56)))
    sloped_wall(m, (4.355, 16.95), (-17.67, 16.95), FOOT, [(0, 3.24), (9.836, 6.51), (22.025, 2.56)],
                BATT, 'board_batten', lod,
                doors=[dict(x=4.5, w=1.05, z0=0.04, h=2.10, double=True), dict(x=13.5, w=1.0, z0=0.04, h=2.10)],
                extra=lambda f, L: (
                    stoop(f, 4.5, 1.95, 0.04, -0.75), stoop(f, 13.5, 1.0, 0.04, -0.75),
                    louvre(f, 8.5, 1.1, 1.6, 2.45), louvre(f, 9.84, 1.2, 4.3, 5.15),
                    meters(f, 16.5, 0.04), corner_boards(f, L, 0.68, 2.50),
                    downpipe(f, 0.22, 3.24), downpipe(f, L - 0.22, 2.56)
                ))

    # --- 5. Central Breezeway North Wall (u = 4.355 .. 6.583, v = 11.90) ---
    sloped_wall(m, (6.583, 11.90), (4.355, 11.90), FOOT, [(0, 3.25), (2.23, 3.25)], BATT, 'board_batten', lod,
                doors=[dict(x=1.11, w=1.05, z0=0.04, h=2.10)],
                extra=lambda f, L: (stoop(f, 1.11, 1.05, 0.04, -0.75), louvre(f, 1.11, 0.9, 2.30, 2.78)))


def build_rear_steps_and_east(m, lod):
    # Clean rear vertical wall of Front Cross-Gable at v = -5.70 (facing +v)
    m.poly([(18.10, -5.70, 3.96), (11.73, -5.70, 6.09), (6.583, -5.70, 4.38), (6.583, -5.70, 7.06), (18.10, -5.70, 7.06)], 'board_batten', BATT)
    m.poly([(6.583, -5.70, 3.25), (4.355, -5.70, 3.25), (4.355, -5.70, 7.06), (6.583, -5.70, 7.06)], 'board_batten', BATT)
    m.poly([(4.355, -5.70, 3.25), (0.72, -5.70, 4.45), (-5.48, -5.70, 6.51), (-11.83, -5.70, 4.45), (-15.99, -5.70, 3.70),
            (-15.99, -5.70, 7.06), (4.355, -5.70, 7.06)], 'board_batten', BATT)

    # Alley rear dormer hood on Front Gable north slope (u = 3.8..5.4, v = -5.7..-4.4)
    sloped_wall(m, (5.40, -4.40), (3.80, -4.40), 3.25, [(0, 6.25), (1.60, 6.25)], BATT, 'board_batten', lod,
                brick_top=0, sill=False,
                extra=lambda f, L: (louvre(f, 0.80, 0.90, 5.15, 5.85), corner_boards(f, L, 3.25, 6.20)))
    m.poly([(3.8, -5.7, 3.43), (3.8, -4.4, 3.43), (3.8, -4.4, 6.25), (3.8, -5.7, 6.88)], 'board_batten', BATT)
    m.poly([(5.4, -4.4, 3.25), (5.4, -5.7, 3.25), (5.4, -5.7, 6.88), (5.4, -4.4, 6.25)], 'board_batten', BATT)

    # East Wing Walls:
    sloped_wall(m, (6.583, 11.90), (6.583, -2.62), 3.25, [(0, 4.38), (14.51, 4.38)], BATT, 'board_batten', lod, brick_top=0, sill=False)
    sloped_wall(m, (10.672, 11.904), (6.583, 11.897), FOOT, [(0, z_east_w(10.672, 11.90)), (4.09, z_east_w(6.583, 11.90))],
                BATT, 'board_batten', lod, extra=lambda f, L: downpipe(f, 3.90, 4.38))
    L12 = math.dist((23.658, 5.310), (10.672, 11.904))
    sr12 = L12 * (23.658 - U_EAST_R) / (23.658 - 10.672)
    sloped_wall(m, (23.658, 5.310), (10.672, 11.904), FOOT,
                [(0, z_east_e(23.658, 5.31)), (sr12, z_east_e(U_EAST_R, 0)), (L12, z_east_w(10.672, 11.90))],
                BATT, 'board_batten', lod,
                ops=[shop_win(2.8, 1.25, 0.78, 2.10, nv=2, nh=1), shop_win(11.8, 1.25, 0.78, 2.10, nv=2, nh=1)],
                doors=[dict(x=6.8, w=1.05, z0=0.04, h=2.10)],
                extra=lambda f, L: (stoop(f, 6.8, 1.05, 0.04, -0.75), louvre(f, 9.2, 1.0, 1.7, 2.5),
                                    corner_boards(f, L, 0.68, 4.00), downpipe(f, 0.25, 4.07)))
    sloped_wall(m, (23.659, -1.855), (23.658, 5.310), FOOT, [(0, 4.07), (7.165, 4.07)], BATT, 'board_batten', lod,
                ops=[shop_win(2.2, 1.25, 0.78, 2.10, nv=2, nh=1), shop_win(5.0, 1.25, 0.78, 2.10, nv=2, nh=1)],
                extra=lambda f, L: (corner_boards(f, L, 0.68, 4.00), downpipe(f, 0.22, 4.07)))
    sloped_wall(m, (18.107, -1.850), (23.659, -1.855), FOOT, [(0, 5.88), (5.552, 4.07)], BATT, 'board_batten', lod,
                ops=[shop_win(2.8, 1.25, 0.78, 2.10, nv=2, nh=1)])
    # Step-up gable cheek at v = -2.20 facing -v (south, CCW seen from -v!)
    m.poly([(11.727, -2.20, 6.091), (14.645, -2.20, 7.060), (14.645, -2.20, 5.115)], 'board_batten', BATT)
    m.poly([(14.645, -2.20, 5.115), (14.645, -2.20, 7.060), (18.105, -2.20, 5.913), (18.105, -2.20, 3.959)], 'board_batten', BATT)


def build_roofs(m, lod):
    # 1. West Rear Hall Gable (u = -18.02 .. +4.355, v = -5.70 .. +17.30)
    roof_slab(m, [(-18.02, -5.70), (U_WEST_R, -5.70), (U_WEST_R, 17.30), (-18.02, 17.30)],
              z_west_w, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(2, 3))
    roof_slab(m, [(U_WEST_R, -5.70), (4.355, -5.70), (4.355, 17.30), (U_WEST_R, 17.30)],
              z_west_e, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(2,))
    roof_slab(m, [(-16.15, -5.70), (-11.83, -5.70), (-14.30, -3.80), (-16.15, -3.80)],
              z_skirt, 'roof_asphalt', ASH, 0.14, lod, fascia_edges=(2, 3))
    roof_slab(m, [(0.72, -5.70), (3.80, -5.70), (3.80, -3.80), (3.13, -3.80)],
              z_skirt, 'roof_asphalt', ASH, 0.14, lod, fascia_edges=(2,))

    # 2. Central Flat Breezeway Roof (u = 4.355 .. 6.583, v = -4.40 .. +11.90)
    m.poly([(4.355, -4.40, 3.25), (6.583, -4.40, 3.25), (6.583, 11.90, 3.25), (4.355, 11.90, 3.25)], 'roof_membrane', MEMB)
    if not lod:
        m.box(4.355, 6.583, 11.75, 11.95, 3.20, 3.35, 'metal', TRIM, 'd')

    # 3. East Wing Gables
    def ve12_ov(u): return v_e12(u) + 0.32
    roof_slab(m, [(6.583, -2.20), (10.672, -2.20), (10.672, 12.22), (6.583, 12.22)],
              z_east_w, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(2,))
    roof_slab(m, [(10.672, -2.20), (U_EAST_R, -2.20), (U_EAST_R, ve12_ov(U_EAST_R)), (10.672, 12.22)],
              z_east_w, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(2,))
    roof_slab(m, [(U_EAST_R, -2.20), (23.98, -2.20), (23.98, 5.45), (U_EAST_R, ve12_ov(U_EAST_R))],
              z_east_e, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(1, 2))
    roof_slab(m, [(6.583, -5.70), (U_CE_R, -5.70), (U_CE_R, -2.20), (6.583, -2.20)],
              z_east_w, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=())
    roof_slab(m, [(U_CE_R, -5.70), (18.42, -5.70), (18.42, -2.20), (U_CE_R, -2.20)],
              z_ce_e, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(1,))

    # 4. Front Cross-Gable (u = -16.30 .. +18.42, v = -14.42 .. -5.70 with 0.35m eave overhang past Edge 6)
    V_EAVE = -14.42
    roof_slab(m, [(-16.30, V_FG_R), (18.42, V_FG_R), (18.42, -5.70), (-16.30, -5.70)],
              z_fg_n, 'roof_asphalt', ASH, 0.18, lod, fascia_edges=(1, 3))
    roof_slab(m, [(3.80, -5.70), (5.40, -5.70), (5.40, -4.40), (3.80, -4.40)],
              z_fg_n, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(2,))
    # Valley intersections at V_EAVE = -14.42 (z_fg_s = 6.68 m)
    U_VL = 1.893   # z_fe_w(1.893) = 6.68
    U_VR = 6.432   # z_fe_e(6.432) = 6.68
    V_APEX = -11.540
    roof_slab(m, [(-16.30, V_EAVE), (U_VL, V_EAVE), (U_FE_R, V_APEX), (U_FE_R, V_FG_R), (-16.30, V_FG_R)],
              z_fg_s, 'roof_asphalt', ASH, 0.18, lod, fascia_edges=(0, 4))
    roof_slab(m, [(U_VR, V_EAVE), (18.42, V_EAVE), (18.42, V_FG_R), (U_FE_R, V_FG_R), (U_FE_R, V_APEX)],
              z_fg_s, 'roof_asphalt', ASH, 0.18, lod, fascia_edges=(0, 1))

    # 5. Front Entrance Cross-Gable Canopy (u = 1.50 .. 11.50, projecting forward to v = -15.10)
    roof_slab(m, [(1.50, -15.10), (U_FE_R, -15.10), (U_FE_R, V_APEX), (U_VL, V_EAVE)],
              z_fe_w, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 3))
    roof_slab(m, [(U_FE_R, -15.10), (11.50, -15.10), (11.50, -14.07), (U_VR, V_EAVE), (U_FE_R, V_APEX)],
              z_fe_e, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 1))
    # Enclosed upper pediment triangle at v = -15.02 (z >= 6.68) with clean soffit box back to wall v=-14.07
    m.poly([(U_VL, -15.02, 6.68), (U_VR, -15.02, 6.68), (U_FE_R, -15.02, 8.12)], 'clapboard', CLAP)
    if not lod:
        # Horizontal soffit closing the underside of the projecting pediment back to v=-14.07
        m.poly([(U_VL, -14.07, 6.68), (U_VR, -14.07, 6.68), (U_VR, -15.02, 6.68), (U_VL, -15.02, 6.68)], 'wood', TRIM)
        # Angled painted timber support brackets under the projecting entrance gable & catslide canopy along Edge 6
        for bu in (3.85, 6.20, 8.60, 11.10):
            zt = (z_fe_w(bu, 0) if bu < U_FE_R else z_fe_e(bu, 0)) - 0.18
            m.box(bu - 0.08, bu + 0.08, -14.95, -14.07, zt - 0.55, zt, 'wood', TRIM, 'b')

    # 6. Front Porch Shed Roof (u = -16.15 .. +3.59, v = -16.65 .. -13.75)
    roof_slab(m, [(-16.15, -16.65), (3.59, -16.65), (3.59, -13.75), (-16.15, -13.75)],
              z_porch, 'roof_seam', SEAM, 0.16, lod, fascia_edges=(0, 1, 3))

    # 7. Low Entrance Canopy over East Half of Edge 6 (u = 11.50 .. 14.90, v = -15.10 .. -14.07)
    roof_slab(m, [(11.50, -15.10), (14.90, -15.10), (14.90, -14.07), (11.50, -14.07)],
              lambda u, v: 3.13 + 0.30 * (v + 15.10), 'roof_seam', SEAM, 0.14, lod, fascia_edges=(0, 1, 3))
    if not lod:
        for ru in (12.0, 14.4):
            m.tube((ru, -15.00, 3.16), (ru, -14.07, 4.10), 0.025, n=6, slot='metal', color=FRAME_DK)
        m.box(13.0, 13.4, -14.65, -14.40, 3.06, 3.10, 'lit_glass', '#efe2b0', 'u')
        for u in [x * 0.65 for x in range(-24, 6)]:
            if -16.0 < u < 3.45:
                m.poly([(u - 0.02, -16.62, z_porch(u, -16.62) + 0.02), (u + 0.02, -16.62, z_porch(u, -16.62) + 0.02),
                        (u + 0.02, -13.78, z_porch(u, -13.78) + 0.02), (u - 0.02, -13.78, z_porch(u, -13.78) + 0.02)],
                       'metal', shade(SEAM, 1.15))


def build_roofscape(m, lod):
    # Brick chimney on Front Cross-Gable ridge at (u = -5.90, v = -9.68), rising to z = 10.10 m
    m.box(-6.35, -5.45, -10.10, -9.26, 8.75, 10.10, 'brick', BRICK, 'd')
    if not lod:
        m.box(-6.43, -5.37, -10.18, -9.18, 9.78, 9.96, 'stone', STONE_SILL, '')
        for dx in (-0.20, 0.20):
            m.tube((-5.90 + dx, -9.68, 10.10), (-5.90 + dx, -9.68, 10.35), 0.11, 0.09, 8, 'brick', '#9a5a46')

    # Two rooftop exhaust hoods observed on the West Gable east slope
    for u, v, w, d, h in ((1.8, 8.5, 0.85, 0.95, 1.10), (2.8, 10.5, 0.85, 0.95, 1.15)):
        z0 = z_west_e(u, v) - 0.20
        m.box(u - w / 2, u + w / 2, v - d / 2, v + d / 2, z0, z0 + h, 'metal_panel', UNIT_C, 'd')
        if not lod:
            m.box(u - w / 2 - 0.06, u + w / 2 + 0.06, v - d / 2 - 0.06, v + d / 2 + 0.06, z0 + h - 0.12, z0 + h + 0.04, 'metal', '#7e8380', '')
            m.box(u + w / 2, u + w / 2 + 0.03, v - d * 0.35, v + d * 0.35, z0 + 0.35, z0 + h - 0.20, 'metal', '#5d6260', 'l')

    # Rooftop HVAC condenser units, duct run & roof hatch on the flat 3.25m breezeway roof
    for u, v, du, dv, h in ((5.47, 1.8, 1.15, 1.55, 0.95), (5.47, 7.6, 1.15, 1.55, 0.95)):
        z0 = 3.25
        m.box(u - du / 2, u + du / 2, v - dv / 2, v + dv / 2, z0, z0 + h, 'metal_panel', UNIT_C, 'd')
        if not lod:
            m.box(u - du / 2 - 0.05, u + du / 2 + 0.05, v - dv / 2 - 0.05, v + dv / 2 + 0.05, z0, z0 + 0.12, 'metal', FRAME_DK, 'd')
            m.tube((u, v + 0.25, z0 + h), (u, v + 0.25, z0 + h + 0.10), 0.34, n=10, slot='metal', color='#4f5452')
            m.box(u - du * 0.35, u + du * 0.35, v - dv / 2 - 0.025, v - dv / 2, z0 + 0.22, z0 + h - 0.15, 'metal', '#6e7370', 'b')
    if not lod:
        # Sheet-metal duct connecting the HVAC units along the flat roof + roof access hatch
        m.box(5.28, 5.66, 2.55, 6.85, 3.35, 3.68, 'metal', '#b4b8b4', '')
        m.box(5.05, 5.90, 9.55, 10.45, 3.25, 3.60, 'metal', '#7e8380', 'd')
        m.box(4.98, 5.97, 9.48, 10.52, 3.60, 3.68, 'metal', '#9ea29e', 'd')
        for u, v, z0 in ((5.47, 11.2, 3.25), (-8.5, 4.0, z_west_w(-8.5, 4.0)), (12.5, 3.0, z_east_w(12.5, 3.0))):
            m.tube((u, v, z0 - 0.05), (u, v, z0 + 0.55), 0.08, n=8, slot='metal', color=COPP)
            m.tube((u, v, z0 + 0.55), (u, v, z0 + 0.65), 0.14, n=8, slot='metal', color='#7e8380')


def draw(m, b, lod, pieces):
    build_walls(m, lod)
    build_rear_steps_and_east(m, lod)
    build_roofs(m, lod)
    build_roofscape(m, lod)


draw.angle = A
build = turned(draw)
