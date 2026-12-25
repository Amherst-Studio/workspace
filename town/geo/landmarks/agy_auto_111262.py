"""Auto Express on Russell Street (Route 9), Hadley (ma-111262_899991), built 2012.

MEASURED  Footprint ring (12 corners, ~900 m2, year 2012, Service Shop / Auto Repair Facilities) from
          records/buildings.json; spring 2024 USGS laser scan (scan/ma-111262_899991.npz) in building
          coordinates (u along 31.88 deg toward NE, v toward NW):
          - The 2024 scan is offset ~1.28 m SW and ~1.39 m NW relative to the MassGIS outline; the model
            follows the scan so walls and symmetric roofs align with the true building.
          - L-shaped 1-story cross-gable massing with 10:12 (39.8 deg) pitched roofs meeting at (-11.40, -3.63),
            ridge z = 9.93 m, eaves ~4.55-4.72 m:
            * Main SE-NE service wing: u = -19.50 to +26.55, v = -10.00 to +2.74.
            * Projecting SE lobby gable: u = -17.65 to -5.15, v = -12.15 to -10.00.
            * Rear NW wing: u = -17.86 to -4.94, v = +2.74 to +23.80.
          - Seven roof dormers (ridge z ~ 7.20-7.25 m): 2 on main SE slope (u = -1.44, +18.10), 3 on main
            NW slope (u = -1.42, +8.21, +18.02), 2 on NW-wing SW slope (v = +9.60, +19.40); plus 2 roof
            exhaust/vent stacks at (11.46, -1.94) and (-8.50, 7.15).
          - Ground around the building sits at +0.18 to +0.25 m on the front/west/parking sides, sloping gently
            down to -0.13 m at the NE and NW ends.
FOUND     OSM way 706267586 (https://api.openstreetmap.org/api/0.6/way/706267586/full), business site
          (https://autoexpressoil.com/locations/hadley), street-level exterior photo
          (https://irp.cdn-website.com/d585f7ed/dms3rep/multi/opt/Screenshot+2025-09-22+at+10.44.21-AM-1920w.png),
          lobby photo (https://irp.cdn-website.com/d585f7ed/dms3rep/multi/opt/Hadley+Lobby-1920w.jpg), and
          ESRI World Imagery (https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-72.5778,42.3448,-72.5761,42.3459&bboxSR=4326&size=800,800&f=image):
          - Business: Auto Express; red 3D stacked letters "Auto" / "Express" centered on the front gable.
          - Front gable (SE): warm tan split-face concrete block wall and two flanking corner piers; cream-tan
            fascia/rakes with small hipped eave returns; deep recessed 6-bay dark-framed glass storefront
            with left entrance door, transom bar, light-grey ribbed awning, and 6 yellow bollards; 3-bay
            dark-framed glass wrap-around return on the SW side behind the front-left pier.
          - Main service front (SE): red-brown brick over a ~0.9 m tan split-face block knee-wall base;
            left flush grey steel service door with bollards and upper louver; 5 dark-framed multi-lite
            glass overhead bay doors with white bay labels ("Mechanical", "Mufflers", "Brakes", "Tune-Ups",
            "Alignment") above, flanked by yellow bollards; inspection sign panel and service door on the
            right end; 3 white downspouts; 2 cream-trimmed gable dormers with 2x2 square windows.
          - Roof: dark charcoal asphalt shingles across all main roofs and dormers.
INFERRED  Exact bay widths and recessed lobby depth (~1.6 m) scaled from exterior and interior photos;
          dormer window sizing and cheek siding matched to front photos and aerial roof locations.
MADE UP   Unseen rear (NW), NE end, and NW-wing wall openings (service doors, shop windows, rear overhead
          loading/service bay, utility meters, ground AC condensers, compressor enclosure).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign

NAME = 'agy_auto_111262'
ID = 'ma-111262_899991'
IDS = [ID]
A = 31.8766

# Observed palette
BLOCK = '#bfa989'     # warm tan split-face concrete block
BLOCK2 = '#b09a7a'
BRICK = '#854b3e'     # warm muted red-brown brick
BRICK2 = '#764136'
TRIM = '#dec4ab'      # warm cream/tan fascia, rakes, soffits, dormer cheeks
TRIM2 = '#cfb398'
ASH = '#43474c'       # dark charcoal asphalt shingles
ASH2 = '#4b4f54'
FRAME = '#1f2124'     # dark anodized storefront & bay-door frames
GLASS = '#222d33'     # dark tinted glass
DOOR_G = '#a6a298'    # muted grey-tan flush steel service doors
SIGN_RED = '#b82628'  # red 3D channel letters
BAY_TXT = '#ebe8df'   # white bay header lettering
AWN_1 = '#dad6cd'     # light-grey/off-white awning ribs
AWN_2 = '#bab4a8'
BOLLARD = '#c8a532'   # safety yellow bollards
CONC = '#98968e'      # concrete aprons & stoops
GUTTER = '#e3dfd5'    # white/cream gutters & downspouts
UNIT_C = '#7d827e'    # HVAC/utility metal
FOOT = -1.20

# Scan-aligned geometry constants in (u, v)
UR = -11.40
VR = -3.63
ZR = 9.93
SLOPE = 0.83333       # 10:12 pitch (39.81 deg)

U_SW = -19.50
U_NE = 26.55
V_SE = -10.00
V_NW = 2.74

U_FG0 = -17.65
U_FG1 = -5.15
V_FG = -12.15
V_SF = -10.55         # recessed storefront glass line

U_NW0 = -17.86
U_NW1 = -4.94
V_NW_END = 23.80


def z_main(u, v): return ZR - SLOPE * abs(v - VR)
def z_nw(u, v): return ZR - SLOPE * abs(u - UR)


def cut_band(f, L, z0, z1, slot, color, cuts):
    """Flat wall quads between z0 and z1 with rectangular holes cut for cuts."""
    xs = sorted({0.0, L, *[max(0.0, min(L, c['x0'])) for c in cuts], *[max(0.0, min(L, c['x1'])) for c in cuts]})
    runs = []
    for a, b in zip(xs, xs[1:]):
        if b - a < 0.003:
            continue
        z = z0
        segs = []
        for c in sorted((c for c in cuts if c['x0'] < a + 0.002 and c['x1'] > b - 0.002), key=lambda c: c['z0']):
            if c['z0'] > z + 0.003:
                segs.append((z, min(z1, c['z0'])))
            z = max(z, min(z1, c['z1']))
        if z1 > z + 0.003:
            segs.append((z, z1))
        if runs and runs[-1][2] == segs:
            runs[-1][1] = b
        else:
            runs.append([a, b, segs])
    for a, b, segs in runs:
        for s0, s1 in segs:
            q(f, a, b, s0, s1, 0, color, slot)


def brick_block_wall(m, p0, p1, z_top, lod, cuts=(), base_top=1.05, block_only=False, extra=None):
    """Wall from FOOT to z_top: split-face block lower course + brick upper (or all block)."""
    def fn(f, L):
        z_b = z_top if block_only else min(z_top, base_top)
        if lod:
            if not block_only and z_top > z_b:
                q(f, 0, L, FOOT, z_b, 0, BLOCK, 'block')
                q(f, 0, L, z_b, z_top, 0, BRICK, 'brick')
            else:
                q(f, 0, L, FOOT, z_top, 0, BLOCK, 'block')
            for c in cuts:
                q(f, c['x0'], c['x1'], c['z0'], c['z1'], 0.03, c.get('lod_col', GLASS), c.get('lod_slot', 'glass'))
        else:
            if block_only or z_top <= base_top:
                cut_band(f, L, FOOT, z_top, 'block', BLOCK, cuts)
            else:
                cut_band(f, L, FOOT, base_top, 'block', BLOCK, cuts)
                cut_band(f, L, base_top, z_top, 'brick', BRICK, cuts)
            for c in cuts:
                if 'draw' in c:
                    c['draw'](f, c)
        if extra:
            extra(f, L)
    face(m, p0, p1, fn)


def win_cut(x, w, z0, z1, bars=(1, 1), frame=FRAME, depth=0.18, sill=True):
    def draw(f, c):
        x0, x1, za, zb = c['x0'], c['x1'], c['z0'], c['z1']
        f.poly([(x0, depth, zb), (x1, depth, zb), (x1, 0, zb), (x0, 0, zb)], 'paint', TRIM2)
        f.poly([(x0, 0, za), (x1, 0, za), (x1, depth, za), (x0, depth, za)], 'concrete', CONC)
        f.poly([(x0, depth, za), (x0, depth, zb), (x0, 0, zb), (x0, 0, za)], 'paint', TRIM2)
        f.poly([(x1, 0, za), (x1, 0, zb), (x1, depth, zb), (x1, depth, za)], 'paint', TRIM2)
        f.poly([(x0, depth, za), (x1, depth, za), (x1, depth, zb), (x0, depth, zb)], 'glass', GLASS)
        d = depth - 0.03
        t = 0.055
        bx(f, x0, x0 + t, d - 0.035, d + 0.01, za, zb, frame, 'metal', 'b')
        bx(f, x1 - t, x1, d - 0.035, d + 0.01, za, zb, frame, 'metal', 'b')
        bx(f, x0 + t, x1 - t, d - 0.025, d + 0.01, za, za + t, frame, 'metal', 'b')
        bx(f, x0 + t, x1 - t, d - 0.025, d + 0.01, zb - t, zb, frame, 'metal', 'b')
        nv, nh = bars
        for i in range(1, nv + 1):
            mx = x0 + (x1 - x0) * i / (nv + 1)
            bx(f, mx - 0.024, mx + 0.024, d - 0.035, d + 0.01, za + t, zb - t, frame, 'metal', 'b')
        for j in range(1, nh + 1):
            mz = za + (zb - za) * j / (nh + 1)
            bx(f, x0 + t, x1 - t, d - 0.025, d + 0.01, mz - 0.024, mz + 0.024, frame, 'metal', 'b')
        if sill:
            bx(f, x0 - 0.06, x1 + 0.06, 0, 0.06, za - 0.10, za - 0.008, BLOCK2, 'concrete', 'b')
    return dict(x0=x - w / 2, x1=x + w / 2, z0=z0, z1=z1, draw=draw, lod_col=GLASS, lod_slot='glass')


def service_door_cut(x, z0=0.20, w=0.98, h=2.10, leaf=DOOR_G, light=True, depth=0.14):
    def draw(f, c):
        x0, x1, za, zb = c['x0'], c['x1'], c['z0'], c['z1']
        f.poly([(x0, depth, zb), (x1, depth, zb), (x1, 0, zb), (x0, 0, zb)], 'metal', FRAME)
        f.poly([(x0, 0, za), (x1, 0, za), (x1, depth, za), (x0, depth, za)], 'concrete', CONC)
        f.poly([(x0, depth, za), (x0, depth, zb), (x0, 0, zb), (x0, 0, za)], 'metal', FRAME)
        f.poly([(x1, 0, za), (x1, 0, zb), (x1, depth, zb), (x1, depth, za)], 'metal', FRAME)
        q(f, x0 + 0.03, x1 - 0.03, za + 0.02, zb - 0.02, -depth + 0.02, leaf, 'metal_panel')
        bx(f, x0 - 0.04, x1 + 0.04, 0.005, 0.045, za, zb + 0.05, FRAME, 'metal', 'bd')
        bx(f, x0 - 0.25, x1 + 0.25, 0.005, 1.05, -0.45, za - 0.008, CONC, 'concrete', 'bd')
        hx = x1 - 0.16
        bx(f, hx - 0.02, hx + 0.02, depth - 0.08, depth - 0.02, za + 0.92, za + 1.08, '#4e5250', 'metal', 'b')
        if light:
            bx(f, (x0 + x1) / 2 - 0.12, (x0 + x1) / 2 + 0.12, 0, 0.12, zb + 0.18, zb + 0.36, FRAME, 'metal', 'b')
            bx(f, (x0 + x1) / 2 - 0.09, (x0 + x1) / 2 + 0.09, 0.02, 0.10, zb + 0.16, zb + 0.20, '#f2e4b0', 'lit_glass', 'u')
    return dict(x0=x - w / 2, x1=x + w / 2, z0=z0, z1=z0 + h, draw=draw, lod_col=leaf, lod_slot='metal_panel')


def bay_door_cut(x, z0=0.20, w=3.15, h=3.15, open_frac=0.85):
    """Recessed sectional glass/aluminum overhead garage bay door."""
    def draw(f, c):
        x0, x1, za, zb = c['x0'], c['x1'], c['z0'], c['z1']
        dp = 0.34
        # Jambs, lintel, concrete apron
        f.poly([(x0, dp, zb), (x1, dp, zb), (x1, 0, zb), (x0, 0, zb)], 'paint', TRIM2)
        f.poly([(x0, 0, za), (x1, 0, za), (x1, dp, za), (x0, dp, za)], 'concrete', CONC)
        f.poly([(x0, dp, za), (x0, dp, zb), (x0, 0, zb), (x0, 0, za)], 'paint', TRIM2)
        f.poly([(x1, 0, za), (x1, 0, zb), (x1, dp, zb), (x1, dp, za)], 'paint', TRIM2)
        bx(f, x0 - 0.12, x1 + 0.12, 0.005, 0.80, -0.45, za - 0.008, CONC, 'concrete', 'bd')
        # Dark garage interior plane behind open portion
        q(f, x0, x1, za, zb, -dp, '#181a1c', 'metal_panel')
        # Subtle steel header beam above bay opening
        bx(f, x0 - 0.04, x1 + 0.04, 0.005, 0.045, zb + 0.01, zb + 0.14, BRICK2, 'brick', 'bd')
        # Lowered/visible sectional door leaf from z_leaf to zb
        z_leaf = za + open_frac * h
        if zb - z_leaf > 0.32:
            q(f, x0 + 0.04, x1 - 0.04, z_leaf, zb, -dp + 0.06, GLASS, 'glass')
            d = dp - 0.06
            bx(f, x0, x0 + 0.06, d - 0.045, d + 0.015, z_leaf, zb, FRAME, 'metal', 'b')
            bx(f, x1 - 0.06, x1, d - 0.045, d + 0.015, z_leaf, zb, FRAME, 'metal', 'b')
            # Horizontal sectional rails + vertical stiles (offset in depth to avoid coplanar overlap)
            n_sec = max(1, round((zb - z_leaf) / 0.52))
            for k in range(n_sec + 1):
                zr = z_leaf + (zb - z_leaf) * k / n_sec
                bx(f, x0 + 0.06, x1 - 0.06, d - 0.032, d + 0.008, zr - 0.035, zr + 0.035, '#c7c5bd' if k == 0 else FRAME, 'metal', 'b')
            for k in (1, 2, 3):
                xm = x0 + (x1 - x0) * k / 4
                bx(f, xm - 0.025, xm + 0.025, d - 0.045, d + 0.015, z_leaf, zb, FRAME, 'metal', 'b')
    return dict(x0=x - w / 2, x1=x + w / 2, z0=z0, z1=z0 + h, draw=draw, lod_col='#1e2124', lod_slot='metal_panel')


def bollard(f, x, dist=0.26, z0=0.0, h=0.86):
    f.tube((x, -dist, z0 - 0.25), (x, -dist, z0 + h), 0.08, 0.08, 8, 'metal', BOLLARD)
    f.tube((x, -dist, z0 + h), (x, -dist, z0 + h + 0.04), 0.08, 0.035, 8, 'metal', BOLLARD)


def downspout(f, x, z_top, z_bot=0.10):
    bx(f, x - 0.04, x + 0.04, 0, 0.075, z_bot, z_top, GUTTER, 'metal', 'b')


def meters(f, x, z0=0.20):
    for dx in (-0.36, 0.14):
        bx(f, x + dx - 0.18, x + dx + 0.18, 0, 0.16, z0 + 0.90, z0 + 1.48, '#c8cac6', 'metal', 'b')
        f.tube((x + dx, -0.06, z0 + 1.48), (x + dx, -0.06, z0 + 2.35), 0.025, n=6, slot='metal', color='#7a7e7b', caps=False)


def louvre(f, x, w, z0, z1):
    bx(f, x - w / 2 - 0.04, x + w / 2 + 0.04, 0, 0.05, z0 - 0.04, z1 + 0.04, TRIM, 'paint', 'b')
    bx(f, x - w / 2, x + w / 2, 0.05, 0.08, z0, z1, '#585c5e', 'metal', 'b')


def ac_unit(m, u, v, z0=0.10):
    m.box(u - 0.45, u + 0.45, v - 0.45, v + 0.45, z0 - 0.25, z0 + 0.06, 'concrete', CONC, 'd')
    m.box(u - 0.36, u + 0.36, v - 0.36, v + 0.36, z0 + 0.06, z0 + 0.88, 'metal_panel', UNIT_C, 'd')
    m.tube((u, v, z0 + 0.88), (u, v, z0 + 0.93), 0.28, n=10, slot='metal', color='#444745')


def roof_slab(m, pts, zfn, slot, col, thick, lod, fascia_edges=()):
    """Thick pitched roof polygon with cream fascia along specified edges."""
    top = [(u, v, zfn(u, v)) for u, v in pts]
    m.poly(top, slot, col)
    if lod:
        return
    bot = [(u, v, zfn(u, v) - thick) for u, v in pts]
    m.poly(bot[::-1], 'paint', TRIM2)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        ec = TRIM if i in fascia_edges else ASH
        es = 'paint' if i in fascia_edges else slot
        m.poly([bot[i], bot[j], top[j], top[i]], es, ec)


def gable_wall(m, u0, v0, u1, v1, z_eave, z_peak, block_only, lod, cuts=(), extra=None):
    """Full vertical gable wall from FOOT up to pitched ridge peak."""
    # Wall rectangle up to z_eave
    brick_block_wall(m, (u0, v0), (u1, v1), z_eave, lod, cuts=cuts, block_only=block_only, extra=extra)
    # Gable triangle above z_eave
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    slot = 'block' if block_only else 'brick'
    col = BLOCK if block_only else BRICK
    m.poly([(u0, v0, z_eave), (u1, v1, z_eave), (um, vm, z_peak)], slot, col)


def storefront_wall(f, L, bays_n, z0, z1, has_door=False, depth=0.14):
    """Dark-framed full-height storefront glass wall with transom bar."""
    q(f, 0, L, z0, z1, -depth, GLASS, 'glass')
    q(f, 0, L, FOOT, z0, 0, BLOCK, 'block')
    d = depth
    bw = L / bays_n
    bx(f, 0.045, L - 0.045, 0.008, d + 0.016, z0, z0 + 0.08, FRAME, 'metal', 'bdlr')
    bx(f, 0.045, L - 0.045, 0.008, d + 0.016, z1 - 0.08, z1, FRAME, 'metal', 'bulr')
    bx(f, 0.045, L - 0.045, 0.008, d + 0.016, 2.34, 2.42, FRAME, 'metal', 'blr')
    if not has_door:
        bx(f, 0.045, L - 0.045, 0.008, d + 0.016, 0.80, 0.86, FRAME, 'metal', 'blr')
    for i in range(bays_n + 1):
        x = min(L - 0.045, max(0.045, i * bw))
        bx(f, x - 0.04, x + 0.04, 0.008, d + 0.028, z0, z1, FRAME, 'metal', 'bdu')
    if has_door:
        # Leftmost bay has 1.00 m glazed entrance door + sidelight
        bx(f, 1.02, 1.09, 0.008, d + 0.028, z0, 2.34, FRAME, 'metal', 'bd')
        bx(f, 0.84, 0.94, d - 0.06, d + 0.01, z0 + 0.98, z0 + 1.06, '#c8c6be', 'metal', 'b')
        # Illuminated "OPEN" sign in bay 1
        bx(f, bw + 0.35, bw + 0.95, d - 0.06, d - 0.02, 1.92, 2.22, '#cf3030', 'lit_glass', 'b')


def dormer(m, u, v_front, axis, sign_dir, lod):
    """Cream-trimmed gable dormer with 2x2 window sitting on the main or NW roof slope.
    axis='v' projects along v (front/back of main wing); axis='u' projects along u (SW of NW wing).
    """
    f = Mesh()
    w = 2.20
    hw = w / 2
    z_peak = 7.22
    z_eave = z_peak - SLOPE * hw  # 6.30 m
    z_base = 5.05
    d_back = 2.55                 # depth back into main slope
    if not lod:
        # Cheek walls + front gable face (in local x along width, y inward, z up)
        f.poly([(-hw, 0, z_base), (hw, 0, z_base), (hw, 0, z_eave), (0, 0, z_peak), (-hw, 0, z_eave)], 'paint', TRIM)
        f.poly([(-hw, d_back, z_eave), (-hw, 0, z_base), (-hw, 0, z_eave)], 'paint', TRIM2)
        f.poly([(hw, 0, z_base), (hw, d_back, z_eave), (hw, 0, z_eave)], 'paint', TRIM2)
        # 2x2 window in front face
        wx, wz0, wz1 = 0.42, 5.36, 6.20
        f.poly([(-wx, -0.02, wz0), (wx, -0.02, wz0), (wx, -0.02, wz1), (-wx, -0.02, wz1)], 'glass', GLASS)
        f.box(-wx - 0.05, -wx, -0.065, -0.005, wz0 - 0.05, wz1 + 0.05, 'paint', TRIM2, 'b')
        f.box(wx, wx + 0.05, -0.065, -0.005, wz0 - 0.05, wz1 + 0.05, 'paint', TRIM2, 'b')
        f.box(-wx, wx, -0.055, -0.005, wz0 - 0.05, wz0, 'paint', TRIM2, 'b')
        f.box(-wx, wx, -0.055, -0.005, wz1, wz1 + 0.05, 'paint', TRIM2, 'b')
        f.box(-0.02, 0.02, -0.048, -0.01, wz0, wz1, 'paint', TRIM2, 'bdu')
        f.box(-wx, wx, -0.042, -0.01, (wz0 + wz1) / 2 - 0.02, (wz0 + wz1) / 2 + 0.02, 'paint', TRIM2, 'blr')
    # Dormer pitched roof (drawn in both lod 0 and lod 1)
    ov = 0.22
    ze_ov = z_eave - SLOPE * ov
    f.poly([(-hw - ov, -ov, ze_ov), (0, -ov, z_peak), (0, d_back, z_peak), (-hw - ov, d_back, ze_ov)], 'roof_asphalt', ASH)
    f.poly([(0, -ov, z_peak), (hw + ov, -ov, ze_ov), (hw + ov, d_back, ze_ov), (0, d_back, z_peak)], 'roof_asphalt', ASH)
    if not lod:
        f.poly([(-hw - ov, -ov, ze_ov - 0.12), (0, -ov, z_peak - 0.12), (0, -ov, z_peak), (-hw - ov, -ov, ze_ov)], 'paint', TRIM2)
        f.poly([(0, -ov, z_peak - 0.12), (hw + ov, -ov, ze_ov - 0.12), (hw + ov, -ov, ze_ov), (0, -ov, z_peak)], 'paint', TRIM2)
    yaw = 0.0 if (axis == 'v' and sign_dir < 0) else math.pi if (axis == 'v' and sign_dir > 0) else -math.pi / 2
    m.add(f, at=(u, v_front, 0), yaw=yaw)


def build_front_and_sw(m, lod):
    # 1. Front projecting gable wall (edge 4: u = -17.65 .. -5.15 at v = -12.15)
    # Two tan split-face block corner piers + upper block gable above z = 4.05 m
    for u0, u1 in ((U_FG0, U_FG0 + 1.00), (U_FG1 - 1.00, U_FG1)):
        m.box(u0, u1, V_FG, V_SF, FOOT, 4.04, 'block', BLOCK, 'u')
    # Upper gable face (z = 4.05 to peak 9.93 at UR = -11.40)
    z_fg_eave = z_nw(U_FG0, V_FG)  # 4.72 m
    m.poly([(U_FG0, V_FG, 4.05), (U_FG1, V_FG, 4.05), (U_FG1, V_FG, z_fg_eave),
            (UR, V_FG, ZR), (U_FG0, V_FG, z_fg_eave)], 'block', BLOCK)
    # Rear of front gable lintel & porch ceiling soffit
    m.poly([(U_FG1, V_FG + 0.35, 4.06), (U_FG0, V_FG + 0.35, 4.06), (U_FG0, V_FG + 0.35, z_fg_eave),
            (U_FG1, V_FG + 0.35, z_fg_eave)], 'block', BLOCK2)
    m.poly([(U_FG0, V_FG, 4.05), (U_FG1, V_FG, 4.05), (U_FG1, V_SF, 4.05), (U_FG0, V_SF, 4.05)], 'paint', TRIM2)

    # Small hipped eave returns on left and right of front gable (tucked just below main roof soffit)
    if not lod:
        for s_side, u_e in ((-1, U_FG0), (1, U_FG1)):
            u_in = u_e - s_side * 1.15
            u_out = u_e + s_side * 0.53
            ua, ub = sorted((u_in, u_out))
            v_f = V_FG - 0.63
            v_b = V_FG + 0.01
            z_lo, z_hi = 4.07, 4.70
            m.poly([(ua, v_f, z_lo), (ub, v_f, z_lo), (ub, v_b, z_lo), (ua, v_b, z_lo)][::-1], 'paint', TRIM2)
            m.poly([(ua, v_f, z_lo), (ub, v_f, z_lo), (ub, v_f, z_lo + 0.14), (ua, v_f, z_lo + 0.14)], 'paint', TRIM)
            if s_side < 0:
                m.poly([(ua, v_f, z_lo + 0.14), (ub, v_f, z_hi), (ub, v_b, z_hi), (ua, v_b, z_lo + 0.14)], 'roof_asphalt', ASH)
                m.poly([(ua, v_f, z_lo), (ua, v_b, z_lo), (ua, v_b, z_lo + 0.14), (ua, v_f, z_lo + 0.14)], 'paint', TRIM)
                m.poly([(ua, v_f, z_lo + 0.14), (ub, v_f, z_lo + 0.14), (ub, v_f, z_hi)], 'paint', TRIM)
            else:
                m.poly([(ua, v_b, z_hi), (ub, v_b, z_lo + 0.14), (ub, v_f, z_lo + 0.14), (ua, v_f, z_hi)], 'roof_asphalt', ASH)
                m.poly([(ub, v_b, z_lo), (ub, v_f, z_lo), (ub, v_f, z_lo + 0.14), (ub, v_b, z_lo + 0.14)], 'paint', TRIM)
                m.poly([(ua, v_f, z_lo + 0.14), (ub, v_f, z_lo + 0.14), (ua, v_f, z_hi)], 'paint', TRIM)

    # Stacked red channel letters "Auto" / "Express" ("Auto" left-aligned above "Express")
    sign(m, 'Auto', UR - 0.65, V_FG - 0.02, 7.68, 0.72, 0.0, 0.10, 'paint', SIGN_RED, lod=lod)
    sign(m, 'Express', UR, V_FG - 0.02, 6.72, 0.72, 0.0, 0.10, 'paint', SIGN_RED, lod=lod)

    # Recessed 6-bay storefront along V_SF (u = -16.65 .. -6.15)
    face(m, (U_FG0 + 1.01, V_SF), (U_FG1 - 1.01, V_SF), lambda f, L: storefront_wall(f, L, 6, 0.22, 3.35, has_door=True))
    # Concrete patio apron under porch
    m.box(U_FG0 + 0.01, U_FG1 - 0.01, V_FG - 0.40, V_SF - 0.01, FOOT, 0.20, 'concrete', CONC, 'd')

    # Sloped light-grey ribbed awning above the 6-bay storefront (v = -10.55 out to -11.80)
    aw_u0, aw_u1 = U_FG0 + 1.02, U_FG1 - 1.02
    n_ribs = 4 if lod else 24
    du_r = (aw_u1 - aw_u0) / n_ribs
    for k in range(n_ribs):
        ru0, ru1 = aw_u0 + k * du_r, aw_u0 + (k + 1) * du_r
        col = AWN_1 if k % 2 == 0 else AWN_2
        m.poly([(ru0, -11.80, 3.24), (ru1, -11.80, 3.24), (ru1, V_SF, 3.96), (ru0, V_SF, 3.96)], 'paint', col)
    m.poly([(aw_u0, -11.80, 3.20), (aw_u1, -11.80, 3.20), (aw_u1, -11.80, 3.25), (aw_u0, -11.80, 3.25)], 'paint', TRIM2)
    m.poly([(aw_u0, -11.80, 3.20), (aw_u0, V_SF, 3.92), (aw_u0, V_SF, 3.96), (aw_u0, -11.80, 3.24)], 'paint', TRIM2)
    m.poly([(aw_u1, V_SF, 3.92), (aw_u1, -11.80, 3.20), (aw_u1, -11.80, 3.24), (aw_u1, V_SF, 3.96)], 'paint', TRIM2)

    if not lod:
        # 6 yellow bollards along front curb + red drop-box on left pier
        for k in range(6):
            bu = U_FG0 + 1.15 + (U_FG1 - U_FG0 - 2.30) * k / 5
            m.tube((bu, V_FG - 0.35, 0.0), (bu, V_FG - 0.35, 0.86), 0.075, 0.075, 8, 'metal', BOLLARD)
        m.box(U_FG0 + 0.18, U_FG0 + 0.62, V_FG - 0.30, V_FG, 0.22, 1.12, 'metal_panel', '#b82a2a', 'bd')

    # East return of front gable (edge 5: u = -5.15, v = -10.55 .. -10.00)
    brick_block_wall(m, (U_FG1, V_SF), (U_FG1, V_SE), z_fg_eave, lod, block_only=True)

    # 2. SW Wrap-around glass lobby return (u = -17.65, v = -10.54 .. -4.80) + SW gable wall (u = -19.50)
    # 3-bay glass wall returning along u = -17.65 behind front-left pier, plus solid block transom wall above z = 3.35
    face(m, (U_FG0, -4.80), (U_FG0, V_SF + 0.01), lambda f, L: storefront_wall(f, L, 3, 0.22, 3.35, has_door=False))
    m.poly([(U_FG0, -4.80, 3.35), (U_FG0, V_SF + 0.01, 3.35), (U_FG0, V_SF + 0.01, 4.58), (U_FG0, -4.80, 4.58)], 'block', BLOCK)
    # Concrete walkway along SW lobby glass
    m.box(U_SW - 0.20, U_FG0 - 0.01, -10.50, -4.81, FOOT, 0.20, 'concrete', CONC, 'd')
    # Soffit ceiling over SW recessed glass alcove (u = -19.50..-17.65, v = -10.00..-4.80)
    m.poly([(U_SW, V_SE, 4.58), (U_FG0, V_SE, 4.58), (U_FG0, -4.80, 4.58), (U_SW, -4.80, 4.58)], 'paint', TRIM2)
    # Corner fascia beam supporting SW roof eave above recessed glass
    m.box(U_SW + 0.01, U_SW + 0.45, V_SE + 0.46, -4.81, 3.85, 4.57, 'block', BLOCK, 'u')
    m.box(U_SW + 0.01, U_FG0 - 0.01, V_SE + 0.01, V_SE + 0.45, 3.85, 4.57, 'block', BLOCK, 'u')

    # SW gable wall (edge 1: u = -19.50, v = +2.74 .. -4.80 + gable triangle up to z = 9.93)
    def sw_extra(f, L):
        if not lod:
            downspout(f, 0.22, 4.50)
            louvre(f, 6.37, 0.68, 7.60, 8.35)
    sw_cuts = [win_cut(2.20, 1.55, 1.25, 2.55, bars=(1, 1))]
    brick_block_wall(m, (U_SW, V_NW), (U_SW, -4.80), 4.62, lod, cuts=sw_cuts, extra=sw_extra)
    # Full SW gable triangle above z = 4.62 (spans v = +2.74 to -10.00, peaking at VR = -3.63, z = 9.93)
    m.poly([(U_SW, V_NW, 4.62), (U_SW, V_SE, 4.62), (U_SW, VR, ZR)], 'brick', BRICK)
    # Close inner step at v = -4.80 (from u = -19.50 to -17.65)
    brick_block_wall(m, (U_SW, -4.80), (U_FG0, -4.80), 4.62, lod, block_only=True)


def build_main_service_front(m, lod):
    """Main SE 5-bay service facade (edge 6: u = -5.15 .. 26.55 at v = -10.00, L = 31.70 m)."""
    L = U_NE - U_FG1  # 31.70 m
    x_of = lambda u: u - U_FG1
    bay_centers = [2.825, 7.475, 12.125, 16.775, 21.425]
    bay_names = ['Mechanical', 'Mufflers', 'Brakes', 'Tune-Ups', 'Alignment']
    open_fracs = [0.85, 0.85, 0.85, 0.85, 0.52]

    cuts = [service_door_cut(x_of(-2.20), 0.20, 0.98, 2.10, leaf=DOOR_G, light=True)]
    for uc, fr in zip(bay_centers, open_fracs):
        cuts.append(bay_door_cut(x_of(uc), 0.20, 3.15, 3.15, open_frac=fr))
    cuts.append(service_door_cut(x_of(25.75), 0.20, 0.92, 2.10, leaf=DOOR_G, light=True))

    def se_extra(f, L):
        if lod:
            return
        # White downspouts (inner corner, pier between bays 2 & 3, pier right of bay 5)
        for u_ds in (-4.98, 9.80, 23.85):
            downspout(f, x_of(u_ds), 4.55)
        # White wall notice signs + red placard + louver left of bays
        bx(f, x_of(-4.25), x_of(-3.45), 0, 0.03, 1.68, 2.32, '#e4e2da', 'paint', 'b')
        bx(f, x_of(-3.18), x_of(-2.92), 0, 0.03, 1.25, 1.50, '#b52828', 'paint', 'b')
        louvre(f, x_of(-2.20), 0.65, 3.18, 3.82)
        # Bollards flanking left service door and all 5 bays
        for bx_u in (-2.90, -1.50):
            bollard(f, x_of(bx_u), 0.26)
        for uc in bay_centers:
            bollard(f, x_of(uc - 1.82), 0.26)
            bollard(f, x_of(uc + 1.82), 0.26)
        # Blue inspection sign & dark sign panel right of Bay 5
        bx(f, x_of(24.25), x_of(24.75), 0, 0.035, 1.75, 2.48, '#234c8a', 'paint', 'b')
        bx(f, x_of(24.30), x_of(24.70), 0.035, 0.045, 2.05, 2.40, '#e6e4dc', 'paint', 'b')
        bx(f, x_of(24.88), x_of(25.18), 0, 0.035, 1.85, 2.38, '#282c30', 'paint', 'b')

    brick_block_wall(m, (U_FG1, V_SE), (U_NE, V_SE), 4.62, lod, cuts=cuts, extra=se_extra)

    # White bay header labels ("Mechanical", "Mufflers", "Brakes", "Tune-Ups", "Alignment")
    for uc, label in zip(bay_centers, bay_names):
        sign(m, label, uc, V_SE - 0.015, 3.74, 0.26, 0.0, 0.025, 'paint', BAY_TXT, lod=lod)


def build_sides_and_back(m, lod):
    # 3. NE End Gable Wall (edge 7: u = 26.55, v = -10.00 .. +2.74)
    def ne_extra(f, L):
        if not lod:
            downspout(f, 0.25, 4.55)
            downspout(f, L - 0.25, 4.55)
            meters(f, 3.20, 0.0)
            louvre(f, L / 2, 0.72, 7.65, 8.40)
    ne_cuts = [
        service_door_cut(5.60, 0.05, 0.98, 2.10, leaf=DOOR_G, light=True),
        win_cut(9.20, 1.50, 1.25, 2.45, bars=(1, 1)),
    ]
    gable_wall(m, U_NE, V_SE, U_NE, V_NW, 4.62, ZR, False, lod, cuts=ne_cuts, extra=ne_extra)

    # 4. Main Wing Back Wall (edge 8: v = +2.74, u = 26.55 .. -4.94, L = 31.49 m)
    def nw_back_extra(f, L):
        if not lod:
            for x in (0.30, 11.5, 22.8, L - 0.30):
                downspout(f, x, 4.55)
            meters(f, 20.5, 0.20)
            louvre(f, 9.5, 0.80, 3.15, 3.85)
    nw_back_cuts = [
        win_cut(3.8, 1.65, 1.55, 2.55, bars=(1, 1)),
        service_door_cut(6.6, 0.15, 0.98, 2.10, leaf=DOOR_G, light=True),
        bay_door_cut(13.8, 0.15, 2.80, 2.85, open_frac=0.08),
        win_cut(18.2, 1.65, 1.55, 2.55, bars=(1, 1)),
        service_door_cut(24.5, 0.20, 0.98, 2.10, leaf=DOOR_G, light=True),
        win_cut(28.0, 1.65, 1.55, 2.55, bars=(1, 1)),
    ]
    brick_block_wall(m, (U_NE, V_NW), (U_NW1, V_NW), 4.62, lod, cuts=nw_back_cuts, extra=nw_back_extra)
    if not lod:
        # Rear ground condensers + compressor cage behind main wing
        ac_unit(m, 4.8, V_NW + 0.65, 0.16)
        ac_unit(m, 3.5, V_NW + 0.65, 0.16)
        m.box(15.6, 17.6, V_NW, V_NW + 1.15, 0.15, 1.55, 'metal', '#545856', 'd')

    # 5. NW Wing NE Wall (edge 9: u = -4.94, v = +2.74 .. +23.80, L = 21.06 m)
    def nwe_extra(f, L):
        if not lod:
            downspout(f, 0.25, 4.50)
            downspout(f, L - 0.25, 4.50)
            meters(f, 15.8, 0.15)
    nwe_cuts = [
        service_door_cut(3.6, 0.20, 0.98, 2.10, leaf=DOOR_G, light=True),
        win_cut(7.4, 1.65, 1.30, 2.50, bars=(1, 1)),
        win_cut(11.4, 1.65, 1.30, 2.50, bars=(1, 1)),
        service_door_cut(14.6, 0.15, 0.98, 2.10, leaf=DOOR_G, light=True),
        win_cut(18.2, 1.65, 1.30, 2.50, bars=(1, 1)),
    ]
    brick_block_wall(m, (U_NW1, V_NW), (U_NW1, V_NW_END), 4.55, lod, cuts=nwe_cuts, extra=nwe_extra)

    # 6. NW Wing End Gable Wall (edge 10: v = 23.80, u = -4.94 .. -17.86, L = 12.92 m)
    def nwn_extra(f, L):
        if not lod:
            downspout(f, 0.25, 4.50)
            downspout(f, L - 0.25, 4.50)
            louvre(f, L / 2, 0.72, 7.60, 8.35)
    nwn_cuts = [
        win_cut(3.2, 1.50, 1.25, 2.45, bars=(1, 1)),
        service_door_cut(6.46, 0.0, 1.80, 2.10, leaf=DOOR_G, light=True),
        win_cut(9.7, 1.50, 1.25, 2.45, bars=(1, 1)),
    ]
    gable_wall(m, U_NW1, V_NW_END, U_NW0, V_NW_END, 4.55, ZR, False, lod, cuts=nwn_cuts, extra=nwn_extra)

    # 7. NW Wing SW Wall (edge 11: u = -17.86, v = +23.80 .. +2.74, L = 21.06 m)
    def nws_extra(f, L):
        if not lod:
            downspout(f, 0.25, 4.50)
            downspout(f, L - 0.25, 4.50)
            louvre(f, 16.2, 0.65, 3.10, 3.70)
    nws_cuts = [
        win_cut(3.6, 1.65, 1.30, 2.50, bars=(1, 1)),
        win_cut(7.6, 1.65, 1.30, 2.50, bars=(1, 1)),
        service_door_cut(11.4, 0.12, 0.98, 2.10, leaf=DOOR_G, light=True),
        win_cut(14.8, 1.65, 1.30, 2.50, bars=(1, 1)),
        win_cut(18.2, 1.65, 1.30, 2.50, bars=(1, 1)),
    ]
    brick_block_wall(m, (U_NW0, V_NW_END), (U_NW0, V_NW), 4.55, lod, cuts=nws_cuts, extra=nws_extra)
    # Close tiny step from U_NW0 = -17.86 to U_SW = -19.50 at v = +2.74 (edge 0)
    brick_block_wall(m, (U_NW0, V_NW), (U_SW, V_NW), 4.60, lod, block_only=False)


def build_roofs_and_dormers(m, lod):
    ov = 0.42
    u_sw_ov = U_SW - 0.35
    u_ne_ov = U_NE + 0.35
    v_se_ov = V_SE - ov        # -10.42
    v_nw_ov = V_NW + ov        # +3.16
    u_fg_ov0 = UR - (VR - v_se_ov)   # -18.19
    u_fg_ov1 = UR + (VR - v_se_ov)   # -4.61
    v_fg_ov = V_FG - 0.65            # -12.80
    v_nwe_ov = V_NW_END + 0.32       # 24.12

    # 8 non-overlapping planar roof slopes meeting cleanly at (-11.40, -3.63, 9.93)
    roof_slab(m, [(u_sw_ov, v_se_ov), (u_fg_ov0, v_se_ov), (UR, VR), (u_sw_ov, VR)],
              z_main, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 3))
    roof_slab(m, [(u_fg_ov1, v_se_ov), (u_ne_ov, v_se_ov), (u_ne_ov, VR), (UR, VR)],
              z_main, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 1))
    roof_slab(m, [(u_sw_ov, VR), (UR, VR), (u_fg_ov0, v_nw_ov), (u_sw_ov, v_nw_ov)],
              z_main, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(2, 3))
    roof_slab(m, [(UR, VR), (u_ne_ov, VR), (u_ne_ov, v_nw_ov), (u_fg_ov1, v_nw_ov)],
              z_main, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(1, 2))

    # Front cross-gable + NW wing slopes (aligned to UR = -11.40)
    roof_slab(m, [(u_fg_ov0, v_fg_ov), (UR, v_fg_ov), (UR, VR), (u_fg_ov0, v_se_ov)],
              z_nw, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 3))
    roof_slab(m, [(UR, v_fg_ov), (u_fg_ov1, v_fg_ov), (u_fg_ov1, v_se_ov), (UR, VR)],
              z_nw, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 1))
    roof_slab(m, [(u_fg_ov0, v_nw_ov), (UR, VR), (UR, v_nwe_ov), (u_fg_ov0, v_nwe_ov)],
              z_nw, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(2, 3))
    roof_slab(m, [(UR, VR), (u_fg_ov1, v_nw_ov), (u_fg_ov1, v_nwe_ov), (UR, v_nwe_ov)],
              z_nw, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(1, 2))

    # Ridge caps & cream gutters along main and NW-wing eaves
    if not lod:
        m.box(u_sw_ov, u_ne_ov, VR - 0.08, VR + 0.08, ZR - 0.02, ZR + 0.07, 'roof_asphalt', '#35383c', 'd')
        m.box(UR - 0.08, UR + 0.08, v_fg_ov, v_nwe_ov, ZR - 0.02, ZR + 0.07, 'roof_asphalt', '#35383c', 'd')
        m.box(u_fg_ov1, u_ne_ov, v_se_ov - 0.08, v_se_ov + 0.02, 4.10, 4.24, 'metal', GUTTER, 'd')
        m.box(u_fg_ov1, u_ne_ov, v_nw_ov - 0.02, v_nw_ov + 0.08, 4.10, 4.24, 'metal', GUTTER, 'd')
        m.box(u_fg_ov0 - 0.08, u_fg_ov0 + 0.02, v_nw_ov, v_nwe_ov, 4.02, 4.16, 'metal', GUTTER, 'd')
        m.box(u_fg_ov1 - 0.02, u_fg_ov1 + 0.08, v_nw_ov, v_nwe_ov, 4.02, 4.16, 'metal', GUTTER, 'd')

    # 7 dormers (2 front SE, 3 back NW, 2 NW-wing SW)
    for du in (-1.44, 18.10):
        dormer(m, du, -9.45, 'v', -1, lod)
    for du in (-1.42, 8.21, 18.02):
        dormer(m, du, 2.19, 'v', 1, lod)
    for dv in (9.60, 19.40):
        dormer(m, -17.22, dv, 'u', -1, lod)

    # 2 rooftop vent stacks observed in scan & aerial imagery
    if not lod:
        for u, v, z_top in ((11.46, -1.94, 9.95), (-8.50, 7.15, 8.95)):
            zb = max(z_main(u, v), z_nw(u, v)) - 0.20  # the higher slope is the one you see
            m.tube((u, v, zb), (u, v, z_top), 0.14, 0.12, 10, 'metal', '#d4d6d2')
            m.tube((u, v, z_top), (u, v, z_top + 0.16), 0.22, 0.18, 10, 'metal', '#b6bab7')


def draw(m, b, lod, pieces):
    build_front_and_sw(m, lod)
    build_main_service_front(m, lod)
    build_sides_and_back(m, lod)
    build_roofs_and_dormers(m, lod)


draw.angle = A
build = turned(draw)
