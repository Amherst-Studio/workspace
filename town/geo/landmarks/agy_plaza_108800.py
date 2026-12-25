"""Hadley Village Barn Shops / Hadley Farms Meeting House on Russell Street (Route 9), Hadley (ma-108800_899292).

MEASURED  Footprint ring (34 corners, 1,899.8 m2, year 2013, stories 1.0, Banquet Facility / Shopping Centers/Malls)
          from records/buildings.json; spring 2024 USGS laser scan (scan/ma-108800_899292.npz) in building
          coordinates (u along +4.28 deg, v toward NNW):
          - Main North Wing (u = -17.44..30.00, v = 0.00..14.98): raised central 2-story barn monitor (u = -9.40..22.80,
            ridge v = 5.91, z = 8.56 m, 6:12 pitch) flanked by 1-story gable wings (u = -17.44..-9.40 and 22.80..30.00,
            ridge v = 5.96, z = 6.26 m); continuous 1-story north skirt (v = 10.65..14.98, z = 3.73 down to 2.37 m);
            4 shed dormers on the north slope (centered u = -6.75, +2.00, +10.75, +19.50, width 3.5 m, front at
            v = 11.85, roof z = 6.8 down to 5.65 m).
          - Main South Wing & Cross-Gable: E-W gable wing (u = -17.28..29.70, v = -17.84..-9.80, ridge v = -13.83,
            z = 5.53 m, 6:12 pitch); projecting N-S cross-gable (u = 3.77..10.91, v = -20.25..0.00, ridge u = 6.80,
            z = 5.45 m at south pediment tapering to 5.25 m across the valley).
          - Central Valley (v = -9.80..0.00): west flat roof (u = -17.28..3.77, z = 2.88 m) with parapet curb and large
            RTU (u = -3.2..-1.5, v = -9.2..-6.0, z = 4.47 m); east flat roof (u = 10.91..30.00, z = 2.95 m) with two
            gabled skylight monitors (u = 11.0..17.5, z = 4.18 m; u = 22.8..29.8, z = 3.98 m) separated by a raised
            dark-shingled monitor block (u = 17.5..22.8, z = 4.68 m); two projecting east wall bays (v = -14.31..-11.29
            and -5.87..-1.66).
          - West Barn Wings & Connector: 1-story connector (u = -22.26..-17.27, v = 2.21..12.94, z ~ 3.2..3.6 m);
            middle-west barn (u = -33.00..-22.25, v = 1.43..13.11, ridge v = 7.77, z = 7.92 m) with square cupola
            (u = -27.43..-25.95, v = 6.82..8.30, z = 9.61 m), south cross-gable (u = -26.15..-23.22, v = -1.05..7.77,
            ridge u = -24.58, z = 7.39 m), and north 1-story bump (v = 13.11..15.28, z = 2.9 m); far-west barn wing
            (u = -44.39..-33.00, v = 0.41..12.08, ridge v = 7.75, z = 6.24 m, north low overhang v = 11.4..12.1).
          - Flat site around all walls (ground z = -0.05..+0.15 m).
FOUND     OSM complex & east companion building (https://www.openstreetmap.org/way/213391082 and
          https://www.openstreetmap.org/way/721027309), BusinessWest 2013 opening article
          (https://businesswest.com/2013/10/hadley-farms-meeting-house-fills-void-in-regional-marketplace/),
          Vantage Point Retail leasing listings (https://vantagepointretail.com/exclusive-property-listings/),
          ServiceNet Whole Children history (https://www.servicenet.org/whole-children-moves-to-northampton/),
          Manny's TV & Appliances move (https://www.youtube.com/watch?v=kmZnCoUwxAc), ESRI World Imagery
          (https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-72.6076,42.3382,-72.6056,42.3394&bboxSR=4326&size=900,600&f=image),
          and event photography (https://gregmossphotography.com/hadley-farms-meeting-house-wedding-photography-ashley-and-joe/
          and https://www.fourwingsphotography.com/blog/amy-and-matts-hadley-farms-meeting-house-wedding):
          - Identity: Hadley Village Barn Shops / Hampton Inn Village Shops, renovated in 2013 to house the
            Hadley Farms Meeting House banquet facility (south/east side, with pre-function floor-to-ceiling windows
            and outdoor patio access) and retail/office suites (north/west bays).
          - Aerial imagery & photos confirm medium-dark brown asphalt-shingled roofs on the main 2013 complex,
            weathered darker brown-charcoal shingles on the west barn wings, white trim/dormer faces/cupola, dark
            EPDM central flat deck, bright white east skylight/clerestory monitors, continuous south eave walkway,
            white French double doors and black triple-globe patio lamps on the Meeting House side.
INFERRED  Warm muted taupe-grey horizontal clapboard siding (#9e9789 on main 2013 wings, #847e73 on older west
          barn wings), stone/split-face masonry water-table base, white corner boards and pedimented south banquet
          entrance with plain-letter sign "HADLEY FARMS / MEETING HOUSE", and varied north retail storefronts.
MADE UP   Exact placement of north retail bay partitions/blank sign panels, west/east service doors, utility meters,
          exhaust vents, and back-wall condenser units.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign

NAME = 'agy_plaza_108800'
ID = 'ma-108800_899292'
IDS = [ID]
A = 4.28

# Palette grounded in aerial imagery & New England barn-shop architecture
CLAP = '#9e9789'       # warm taupe-grey clapboard siding (main 2013 complex)
CLAP2 = '#8f887a'      # slightly deeper siding tone for dormers / secondary walls
CLAP_W = '#827c71'     # weathered grey-brown clapboard on older west barn wings
CLAP_W2 = '#746e63'
TRIM = '#ebe7de'       # crisp off-white fascia, rakes, corner boards, cupola, posts
TRIM2 = '#d7d2c7'
SHING = '#58483c'      # medium-dark brown asphalt shingles (main complex)
SHING2 = '#4d3f34'
SHING_W = '#47413c'    # weathered dark charcoal-brown shingles (west barn wings)
SHING_W2 = '#3e3834'
MEMB = '#3c3e40'       # dark charcoal EPDM flat roof membrane
SKYL = '#e4e3dc'       # bright white skylight/clerestory monitor roofs
SKYL_G = '#455966'     # clerestory / skylight glazed strip
STONE_B = '#898276'    # fieldstone / split-face block water-table base
STONE_C = '#c2bdb1'    # stone cap sill
GLASS_C = '#28363a'    # dark tinted glazing
DK_MTL = '#2b2d2f'     # dark bronze/black storefront frames, railings, lamps
DOOR_WHT = '#e6e3da'   # white French / service doors
DOOR_STL = '#8e928f'   # steel service doors
AWN_GRN = '#2d4739'    # deep forest-green retail canvas awning
SIGN_BG = '#2a332e'    # deep green-charcoal sign panel
UNIT_C = '#969a94'
FOOT = -1.20


def poly_uv(m, pts_uv, slot, color, smooth=False):
    m.poly([(u, v, z) for u, v, z in pts_uv], slot, color, smooth)


def win_w(x, w, z0, z1, nv=2, nh=1, frame=TRIM, depth=0.18, sill=True):
    return W(x, w, z0, z1, bars=(nv - 1, nh), head=None, sill=sill, frame=frame, glass=GLASS_C, depth=depth)


def comm_doors(f, x, z0=0.05, w=1.88, h=2.10, frame=DK_MTL, depth=0.34, white_french=False):
    """Recessed glazed double doors (2.10 m leaf height) in dark bronze or white French frame."""
    zt = z0 + h
    x0, x1 = x - w / 2, x + w / 2
    rev = TRIM2 if white_french else '#5e584f'
    f.poly([(x0, depth, zt), (x1, depth, zt), (x1, 0, zt), (x0, 0, zt)], 'paint', rev)
    f.poly([(x0, 0, z0), (x1, 0, z0), (x1, depth, z0), (x0, depth, z0)], 'concrete', STONE_C)
    f.poly([(x0, depth, z0), (x0, depth, zt), (x0, 0, zt), (x0, 0, z0)], 'paint', rev)
    f.poly([(x1, 0, z0), (x1, 0, zt), (x1, depth, zt), (x1, depth, z0)], 'paint', rev)
    f.poly([(x0, depth, z0), (x1, depth, z0), (x1, depth, zt), (x0, depth, zt)], 'glass', GLASS_C)
    d = depth - 0.04
    fc = DOOR_WHT if white_french else frame
    ix0, ix1, iz0, iz1 = x0 + 0.01, x1 - 0.01, z0 + 0.01, zt - 0.01
    bx(f, ix0, ix0 + 0.06, d - 0.04, d + 0.02, iz0, iz1, fc, 'wood' if white_french else 'metal', 'b')
    bx(f, ix1 - 0.06, ix1, d - 0.04, d + 0.02, iz0, iz1, fc, 'wood' if white_french else 'metal', 'b')
    bx(f, ix0 + 0.06, ix1 - 0.06, d - 0.04, d + 0.02, iz1 - 0.06, iz1, fc, 'wood' if white_french else 'metal', 'b')
    bx(f, x - 0.035, x + 0.035, d - 0.04, d + 0.02, iz0, iz1 - 0.06, fc, 'wood' if white_french else 'metal', 'b')
    lw = (w - 0.21) / 2
    for s in (-1, 1):
        cx = x + s * (0.035 + lw / 2)
        la, lb = cx - lw / 2, cx + lw / 2
        bx(f, la, la + 0.06, d - 0.06, d - 0.04, iz0, iz1 - 0.06, fc, 'wood' if white_french else 'metal', 'b')
        bx(f, lb - 0.06, lb, d - 0.06, d - 0.04, iz0, iz1 - 0.06, fc, 'wood' if white_french else 'metal', 'b')
        bx(f, la + 0.06, lb - 0.06, d - 0.06, d - 0.04, iz0, z0 + (0.45 if white_french else 0.22), fc, 'wood' if white_french else 'metal', 'b')
        if white_french:
            for gz in (z0 + 0.95, z0 + 1.48):
                bx(f, la + 0.06, lb - 0.06, d - 0.06, d - 0.04, gz - 0.02, gz + 0.02, fc, 'wood', 'b')
        bx(f, la + 0.08, lb - 0.08, d - 0.09, d - 0.06, z0 + 0.98, z0 + 1.03, '#c8c4b8' if not white_french else '#3d3a34', 'metal', 'b')


def single_door(f, x, z0=0.05, w=1.02, h=2.10, leaf_col=DOOR_WHT, glazed=False, lamp=True):
    """Single retail/service door (2.10 m high) with casing, handle, threshold, and optional wall sconce."""
    bx(f, x - w / 2 - 0.07, x + w / 2 + 0.07, 0, 0.05, z0, z0 + h + 0.07, TRIM, 'wood', 'bd')
    q(f, x - w / 2 + 0.02, x + w / 2 - 0.02, z0 + 0.02, z0 + h, 0.06, leaf_col,
      'paint' if leaf_col == DOOR_WHT else 'metal_panel')
    if glazed:
        q(f, x - w * 0.28, x + w * 0.28, z0 + 0.95, z0 + h - 0.14, 0.07, GLASS_C, 'glass')
        bx(f, x - 0.02, x + 0.02, 0.065, 0.09, z0 + 0.95, z0 + h - 0.14, TRIM, 'wood', 'b')
        bx(f, x - w * 0.28, x + w * 0.28, 0.065, 0.09, z0 + 1.45, z0 + 1.49, TRIM, 'wood', 'b')
    hx = x + w * 0.34
    bx(f, hx - 0.02, hx + 0.02, 0.06, 0.12, z0 + 0.92, z0 + 1.06, '#55585a', 'metal', 'b')
    if lamp:
        bx(f, x - 0.10, x + 0.10, 0, 0.12, z0 + h + 0.16, z0 + h + 0.34, DK_MTL, 'metal', 'b')
        bx(f, x - 0.07, x + 0.07, 0.03, 0.10, z0 + h + 0.13, z0 + h + 0.17, '#f0e2b2', 'lit_glass', 'u')


def wall_sconce(f, x, z=1.95):
    bx(f, x - 0.08, x + 0.08, 0, 0.10, z, z + 0.22, DK_MTL, 'metal', 'b')
    bx(f, x - 0.055, x + 0.055, 0.025, 0.085, z - 0.04, z + 0.02, '#f0e2b2', 'lit_glass', 'u')


def corner_trim(f, L, z0, z1, left=True, right=True):
    z0 = max(z0, 0.64)
    if z1 <= z0 + 0.02:
        return
    if left:
        bx(f, 0.015, 0.15, 0, 0.035, z0, z1, TRIM, 'wood', 'bd')
    if right:
        bx(f, L - 0.15, L - 0.015, 0, 0.035, z0, z1, TRIM, 'wood', 'bd')


def downspout(f, x, z0, z1):
    bx(f, x - 0.045, x + 0.045, 0, 0.08, z0, z1, TRIM2, 'metal', 'bd')


def stone_base(f, L, cuts=(), z_top=0.55, pad_l=0.008, pad_r=0.008):
    """Split-face stone water-table base with cap sill, skipping door thresholds."""
    segs = []
    t = pad_l
    for a, b in sorted(cuts):
        if a > t + 0.05:
            segs.append((t, a))
        t = max(t, b)
    if t < L - pad_r - 0.05:
        segs.append((t, L - pad_r))
    for a, b in segs:
        bx(f, a, b, 0, 0.045, FOOT, z_top, STONE_B, 'stone', 'bd')
        bx(f, a, b, 0, 0.075, z_top, z_top + 0.08, STONE_C, 'stone', 'bd')


def cut_wall_band(f, L, z0, z1, color, cuts, slot='clapboard'):
    """Flat wall quads from z0 to z1 with rectangular holes cut out for every item in cuts."""
    all_cuts = sorted({0.0, L, *[c['x0'] for c in cuts], *[c['x1'] for c in cuts]})
    runs = []
    for a, b in zip(all_cuts, all_cuts[1:]):
        if b - a < 0.004:
            continue
        z = z0
        segs = []
        for c in sorted((c for c in cuts if c['x0'] < a + 0.002 and c['x1'] > b - 0.002), key=lambda c: c['z0']):
            if c['z0'] > z + 0.004:
                segs.append((z, c['z0']))
            z = max(z, c['z1'])
        if z1 > z + 0.004:
            segs.append((z, z1))
        if runs and runs[-1][2] == segs:
            runs[-1][1] = b
        else:
            runs.append([a, b, segs])
    for a, b, segs in runs:
        for s0, s1 in segs:
            q(f, a, b, s0, s1, 0, color, slot)


def draw_wall(m, p0, p1, z0, z1, color, ops=(), doors=(), lod=0, slot='clapboard',
              base=True, corner_l=True, corner_r=True, pipes=()):
    """Draw a wall edge with real recessed windows, recessed doors, stone water-table, and trim."""
    def fn(f, L):
        all_ops = [o for o in ops if o['x0'] > -0.02 and o['x1'] < L + 0.02]
        all_doors = [d for d in doors if d['x0'] > -0.02 and d['x1'] < L + 0.02]
        if lod:
            q(f, 0, L, z0, z1, 0, color, slot)
            for o in all_ops:
                q(f, o['x0'], o['x1'], o['z0'], o['z1'], 0.03, o.get('glass', GLASS_C), 'glass')
            for d in all_doors:
                q(f, d['x0'], d['x1'], d['z0'], d['z1'], 0.03, GLASS_C if d.get('kind') == 'comm' else d.get('leaf', DOOR_WHT), 'glass')
            return
        cuts = [{'x0': o['x0'], 'x1': o['x1'], 'z0': o['z0'], 'z1': o['z1']} for o in all_ops]
        cuts += [{'x0': d['x0'], 'x1': d['x1'], 'z0': d['z0'], 'z1': d['z1']} for d in all_doors if d.get('kind') == 'comm']
        cut_wall_band(f, L, z0, z1, color, cuts, slot)
        for o in all_ops:
            opening(f, o, color, slot)
        for d in all_doors:
            cx = (d['x0'] + d['x1']) / 2
            w = d['x1'] - d['x0']
            h = d['z1'] - d['z0']
            if d.get('kind') == 'comm':
                comm_doors(f, cx, d['z0'], w, h, white_french=d.get('french', False))
            else:
                single_door(f, cx, d['z0'], w, h, leaf_col=d.get('leaf', DOOR_WHT),
                            glazed=d.get('glazed', False), lamp=d.get('lamp', True))
        if base:
            door_spans = [(d['x0'] - 0.12, d['x1'] + 0.12) for d in all_doors]
            win_low_spans = [(o['x0'] - 0.10, o['x1'] + 0.10) for o in all_ops if o['z0'] < 0.60]
            stone_base(f, L, door_spans + win_low_spans,
                       pad_l=0.008 if corner_l else 0.085,
                       pad_r=0.008 if corner_r else 0.085)
        corner_trim(f, L, max(0.55 if base else z0, z0), z1, corner_l, corner_r)
        for px in pipes:
            downspout(f, px, 0.0, z1 - 0.05)
    face(m, p0, p1, fn)


def gable_roof_uv(m, u0, u1, v0, v1, vr, zr, slope_s, slope_n, over_u=0.38, over_v=0.45,
                  shing=SHING, slot='roof_asphalt', gable_col=None, wall_z=None, lod=0,
                  ends=(True, True), ridge_cap=True):
    """Pitched E-W gable roof with asymmetric or symmetric slopes, soffits, rakes, fascia, and optional gable triangles."""
    ua, ub = u0 - over_u, u1 + over_u
    va, vb = v0 - over_v, v1 + over_v
    zs_a = zr - slope_s * (vr - va)
    zn_b = zr - slope_n * (vb - vr)
    m.poly([(ua, va, zs_a), (ub, va, zs_a), (ub, vr, zr), (ua, vr, zr)], slot, shing)
    m.poly([(ub, vb, zn_b), (ua, vb, zn_b), (ua, vr, zr), (ub, vr, zr)], slot, shade(shing, 0.93))
    if gable_col and wall_z is not None:
        zs_w = zr - slope_s * (vr - v0)
        zn_w = zr - slope_n * (v1 - vr)
        if ends[0]:
            if wall_z < zs_w - 0.02 and wall_z < zn_w - 0.02:
                m.poly([(u0, v1, wall_z), (u0, v0, wall_z), (u0, v0, zs_w), (u0, vr, zr - 0.08), (u0, v1, zn_w)],
                       'clapboard', gable_col)
            else:
                m.poly([(u0, v1, zn_w), (u0, v0, zs_w), (u0, vr, zr - 0.04)], 'clapboard', gable_col)
        if ends[1]:
            if wall_z < zs_w - 0.02 and wall_z < zn_w - 0.02:
                m.poly([(u1, v0, wall_z), (u1, v1, wall_z), (u1, v1, zn_w), (u1, vr, zr - 0.08), (u1, v0, zs_w)],
                       'clapboard', gable_col)
            else:
                m.poly([(u1, v0, zs_w), (u1, v1, zn_w), (u1, vr, zr - 0.04)], 'clapboard', gable_col)
    if lod:
        return
    # Soffits & fascia
    m.poly([(ua, vr, zr - 0.14), (ub, vr, zr - 0.14), (ub, va, zs_a - 0.14), (ua, va, zs_a - 0.14)], 'wood', TRIM)
    m.poly([(ub, vr, zr - 0.14), (ua, vr, zr - 0.14), (ua, vb, zn_b - 0.14), (ub, vb, zn_b - 0.14)], 'wood', TRIM)
    m.poly([(ua, va, zs_a - 0.22), (ub, va, zs_a - 0.22), (ub, va, zs_a), (ua, va, zs_a)], 'wood', TRIM)
    m.poly([(ub, vb, zn_b - 0.22), (ua, vb, zn_b - 0.22), (ua, vb, zn_b), (ub, vb, zn_b)], 'wood', TRIM)
    # Rakes on ends
    for u_end, flip, show in ((ua, False, ends[0]), (ub, True, ends[1])):
        if not show:
            continue
        for y, zy in ((va, zs_a), (vb, zn_b)):
            p = [(u_end, y, zy - 0.20), (u_end, vr, zr - 0.20), (u_end, vr, zr), (u_end, y, zy)]
            if flip != (y == vb):
                p.reverse()
            m.poly(p, 'wood', TRIM)
    if ridge_cap:
        m.box(ua, ub, vr - 0.09, vr + 0.09, zr - 0.02, zr + 0.06, slot, shade(shing, 0.85), 'd')


def rtu_box(m, u, v, z, w, d, h, lod=0):
    m.box(u - w / 2, u + w / 2, v - d / 2, v + d / 2, z, z + h, 'metal_panel', UNIT_C, 'd')
    if lod:
        return
    m.box(u - w / 2 + 0.08, u + w / 2 - 0.08, v - d / 2 - 0.25, v - d / 2, z + 0.25, z + h - 0.15, 'metal', '#7e827c', 'b')
    m.tube((u, v + 0.2, z + h), (u, v + 0.2, z + h + 0.12), min(w, d) * 0.28, n=8, slot='metal', color='#555856')
    m.box(u + w / 2, u + w / 2 + 0.03, v - d * 0.35, v + d * 0.35, z + 0.2, z + h - 0.2, 'metal', '#727674', 'l')


def awning_shed(f, x0, x1, z_wall, z_front, proj, color=AWN_GRN, lod=0):
    """Canvas retail shed awning with front valance."""
    f.poly([(x0, -proj, z_front), (x1, -proj, z_front), (x1, 0, z_wall), (x0, 0, z_wall)], 'paint', color)
    if lod:
        return
    f.poly([(x0, -proj, z_front - 0.18), (x1, -proj, z_front - 0.18), (x1, -proj, z_front), (x0, -proj, z_front)], 'paint', shade(color, 0.85))
    f.poly([(x0, 0, z_front), (x0, -proj, z_front), (x0, 0, z_wall)], 'paint', shade(color, 0.8))
    f.poly([(x1, -proj, z_front), (x1, 0, z_front), (x1, 0, z_wall)], 'paint', shade(color, 0.8))


def main_north_wing(m, lod):
    """Main North Wing: raised 2-story central barn monitor (u=-9.4..22.8) + 1-story end gables + north skirt + 4 shed dormers."""
    # 1. Raised Central Barn Monitor (u = -9.40..22.80, v = 0.00..10.65)
    # Ridge v = 5.91, z = 8.56 m; slope S = 0.515, slope N = 0.505
    u0, u1 = -9.40, 22.80
    vr_hi, zr_hi = 5.91, 8.56
    sl_s, sl_n = 0.515, 0.505
    zs_eave = zr_hi - sl_s * (vr_hi - 0.0)   # 5.52 m at v=0
    zn_eave = zr_hi - sl_n * (10.65 - vr_hi) # 6.17 m at v=10.65

    # Clerestory vertical walls above low wings & above north skirt
    # West gable wall (u = -9.40, v = 0..10.65) rising from z = 3.25 up to roof
    draw_wall(m, (-9.40, 10.65), (-9.40, 0.00), 3.25, 5.50, CLAP, lod=lod, base=False, corner_l=False, corner_r=False)
    # East gable wall (u = 22.80, v = 0..10.65)
    draw_wall(m, (22.80, 0.00), (22.80, 10.65), 3.25, 5.50, CLAP, lod=lod, base=False, corner_l=False, corner_r=False)
    # South wall of central monitor facing over central valley (split around cross-gable u=3.77..10.91)
    # Note: edge runs (3.77, 0) -> (-9.40, 0) so x = 3.77 - u; and (22.80, 0) -> (10.91, 0) so x = 22.80 - u
    s_ops_w = [win_w(3.77 - ux, 1.50, 3.55, 4.95, 2, 1, frame=TRIM, depth=0.14, sill=True)
               for ux in (-6.5, -2.5, 1.3)] if not lod else []
    s_ops_e = [win_w(22.80 - ux, 1.50, 3.55, 4.95, 2, 1, frame=TRIM, depth=0.14, sill=True)
               for ux in (13.3, 16.9, 20.5)] if not lod else []
    draw_wall(m, (3.77, 0.00), (-9.40, 0.00), 2.80, zs_eave, CLAP, ops=s_ops_w, lod=lod, base=False, corner_l=False, corner_r=False)
    draw_wall(m, (22.80, 0.00), (10.91, 0.00), 2.80, zs_eave, CLAP, ops=s_ops_e, lod=lod, base=False, corner_l=False, corner_r=False)
    if not lod:
        # Exterior white window trim surrounds on the south monitor windows so they read crisply from afar
        for ux in (-6.5, -2.5, 1.3, 13.3, 16.9, 20.5):
            m.box(ux - 0.83, ux + 0.83, -0.05, 0.0, 4.958, 5.05, 'wood', TRIM, 'bd')
            m.box(ux - 0.83, ux - 0.755, -0.04, 0.0, 3.55, 4.95, 'wood', TRIM, 'bu')
            m.box(ux + 0.755, ux + 0.83, -0.04, 0.0, 3.55, 4.95, 'wood', TRIM, 'bu')

    # North clerestory wall (v = 10.65) from skirt top (z=3.65) to zn_eave (6.17), split between 4 shed dormers
    dormer_centers = (-6.75, 2.00, 10.75, 19.50)
    dw = 3.50
    spans = []
    cur = u0
    for dc in dormer_centers:
        da = dc - dw / 2
        if da > cur + 0.05:
            spans.append((cur, da))
        cur = dc + dw / 2
    if u1 > cur + 0.05:
        spans.append((cur, u1))
    for sa, sb in spans:
        draw_wall(m, (sa, 10.65), (sb, 10.65), 3.65, zn_eave, CLAP, lod=lod, base=False, corner_l=False, corner_r=False)
        if not lod:
            m.box(sa + 0.01, sb - 0.01, 10.65, 10.73, zn_eave - 0.18, zn_eave, 'wood', TRIM, 'f')

    # Roof of raised central monitor (continuous pitched planes, overhang south to v=-0.35, north eave v=10.85)
    gable_roof_uv(m, u0, u1, 0.00, 10.65, vr_hi, zr_hi, sl_s, sl_n, over_u=0.30, over_v=0.25,
                  shing=SHING, gable_col=CLAP, wall_z=5.50, lod=lod, ends=(True, True))
    if not lod:
        # Round/louvered attic vents in the two upper gable triangles
        for u_g, s_dir in ((u0 - 0.02, -1), (u1 + 0.02, 1)):
            m.box(u_g - 0.03, u_g + 0.03, vr_hi - 0.45, vr_hi + 0.45, 7.20, 7.90, 'wood', TRIM, '')
            m.box(u_g - 0.04, u_g + 0.04, vr_hi - 0.34, vr_hi + 0.34, 7.30, 7.80, 'metal', '#5f5b52', '')

    # 4 Shed Dormers on north slope (projecting from v=9.20 out to v=11.85)
    for dc in dormer_centers:
        da, db = dc - dw / 2, dc + dw / 2
        v_back, v_front = 9.20, 11.85
        z_back = zr_hi - sl_n * (v_back - vr_hi) + 0.05  # ~6.95
        z_front = 5.65
        # Dormer front wall at v = 11.85 from z = 3.45 (skirt) to z_front
        d_ops = [win_w(dw * 0.30, 0.92, 4.05, 5.20, 2, 1, frame=TRIM, depth=0.14),
                 win_w(dw * 0.70, 0.92, 4.05, 5.20, 2, 1, frame=TRIM, depth=0.14)]
        draw_wall(m, (da, v_front), (db, v_front), 3.45, z_front, TRIM, ops=d_ops, lod=lod, slot='paint', base=False)
        # Dormer cheeks
        for u_chk, fl in ((da, False), (db, True)):
            pts = [(u_chk, v_back, 3.45), (u_chk, v_front, 3.45), (u_chk, v_front, z_front), (u_chk, v_back, z_back)]
            if fl:
                pts.reverse()
            m.poly(pts, 'paint', CLAP2)
        # Dormer shed roof with slight overhang
        vo_f = v_front + 0.18
        zf_o = z_front - (z_back - z_front) / (v_front - v_back) * 0.18
        m.poly([(db + 0.15, vo_f, zf_o), (da - 0.15, vo_f, zf_o), (da - 0.15, v_back, z_back), (db + 0.15, v_back, z_back)],
               'roof_asphalt', SHING2)
        if not lod:
            m.poly([(da - 0.15, vo_f, zf_o - 0.14), (db + 0.15, vo_f, zf_o - 0.14),
                    (db + 0.15, vo_f, zf_o), (da - 0.15, vo_f, zf_o)], 'wood', TRIM)

    # 2. West & East 1-Story End Gables (u = -17.44..-9.40 and 22.80..30.00, v = 0.00..10.65)
    vr_lo, zr_lo = 5.96, 6.26
    sl_lo = 0.50
    for ua, ub, is_west in ((-17.44, -9.40, True), (22.80, 30.00, False)):
        gable_roof_uv(m, ua, ub, 0.00, 10.65, vr_lo, zr_lo, sl_lo, sl_lo, over_u=0.35 if is_west else 0.35, over_v=0.25,
                      shing=SHING, gable_col=CLAP, wall_z=3.25, lod=lod, ends=(is_west, not is_west))
        # South wall segment facing central valley (above flat roof z=2.85 to eave z=3.28)
        if is_west:
            draw_wall(m, (-9.40, 0.00), (-17.44, 0.00), 2.75, 3.28, CLAP, lod=lod, base=False, corner_l=False, corner_r=True)
        else:
            draw_wall(m, (30.00, 0.00), (22.80, 0.00), 2.85, 3.28, CLAP, lod=lod, base=False, corner_l=True, corner_r=False)

    # West end wall of Main North Wing (u = -17.44, v = 14.98 -> 12.94, notch 0->1)
    draw_wall(m, (-17.44, 14.98), (-17.44, 12.94), FOOT, 2.55, CLAP, lod=lod, corner_l=True, corner_r=False)
    # West wall above connector (v = 12.94 -> 4.07) and full height south of connector (v = 4.07 -> 0.00)
    w_ops = [win_w(1.6, 1.35, 1.15, 2.45, 2, 1, frame=TRIM)] if not lod else []
    draw_wall(m, (-17.44, 12.94), (-17.44, 4.07), 3.15, 3.25, CLAP, lod=lod, base=False, corner_l=False, corner_r=False)
    draw_wall(m, (-17.44, 4.07), (-17.44, 0.00), FOOT, 3.25, CLAP, ops=w_ops, lod=lod, corner_l=False, corner_r=True)

    # East end wall of Main North Wing (u = 30.00, v = 0.00 -> 14.98, ring edge 32)
    e_ops = [win_w(3.0, 1.60, 0.90, 2.35, 2, 1, frame=TRIM),
             win_w(6.2, 1.60, 0.90, 2.35, 2, 1, frame=TRIM),
             win_w(11.8, 1.60, 0.85, 2.15, 2, 1, frame=TRIM)]
    e_doors = [dict(x0=8.6, x1=9.65, z0=0.05, z1=2.15, kind='single', leaf=DOOR_WHT, glazed=True, lamp=True)]
    draw_wall(m, (30.00, -1.65), (30.00, 14.98), FOOT, 3.25, CLAP, ops=e_ops, doors=e_doors, lod=lod,
              pipes=(1.2, 15.8))

    # 3. Continuous 1-Story North Skirt Roof & 47.44 m Storefront (v = 10.65..14.98, u = -17.44..30.00)
    # Skirt plane: z(v) = 7.06 - 0.313 * v -> at v=10.65: 3.73 m; at v=14.98: 2.37 m; eave at v=15.32: 2.26 m
    v_sk0, v_sk1, v_ske = 10.65, 14.98, 15.32
    z_sk0 = 7.06 - 0.313 * v_sk0
    z_ske = 7.06 - 0.313 * v_ske
    m.poly([(30.35, v_ske, z_ske), (-17.78, v_ske, z_ske), (-17.78, v_sk0, z_sk0), (30.35, v_sk0, z_sk0)],
           'roof_asphalt', SHING2)
    if not lod:
        m.poly([(-17.78, v_ske, z_ske - 0.14), (30.35, v_ske, z_ske - 0.14),
                (30.35, v_sk0, z_sk0 - 0.14), (-17.78, v_sk0, z_sk0 - 0.14)], 'wood', TRIM)
        m.poly([(30.35, v_ske, z_ske - 0.18), (-17.78, v_ske, z_ske - 0.18),
                (-17.78, v_ske, z_ske), (30.35, v_ske, z_ske)], 'wood', TRIM)
        for u_e, fl in ((-17.78, False), (30.35, True)):
            pts = [(u_e, v_sk0, z_sk0 - 0.14), (u_e, v_ske, z_ske - 0.14), (u_e, v_ske, z_ske), (u_e, v_sk0, z_sk0)]
            if fl:
                pts.reverse()
            m.poly(pts, 'wood', TRIM)

    # North Parking-Lot Storefront (edge 33: (30.00, 14.98) -> (-17.44, 14.98), L = 47.44 m)
    # Note x along edge 33 runs from 0 (at u=30.00, East) to 47.44 (at u=-17.44, West)!
    L_n = 47.44
    n_ops = []
    n_doors = []
    # East retail/office suite (x = 1.5..14.0): 3 double windows + single glazed door
    for cx in (3.2, 6.2, 12.2):
        n_ops.append(win_w(cx, 2.10, 0.72, 2.12, 2, 1, frame=TRIM, depth=0.18))
    n_doors.append(dict(x0=8.6, x1=9.65, z0=0.05, z1=2.15, kind='single', leaf=DOOR_WHT, glazed=True, lamp=True))

    # Center retail/main north entry suite (x = 15.5..31.5): dark bronze storefront windows + double doors
    for cx in (17.2, 20.2, 26.8, 29.8):
        n_ops.append(win_w(cx, 2.35, 0.45, 2.15, 2, 0, frame=DK_MTL, depth=0.22, sill=False))
    n_doors.append(dict(x0=22.55, x1=24.45, z0=0.05, z1=2.15, kind='comm', french=False))

    # West retail/office suite (x = 33.0..46.0): paired 2x2 windows + double white French doors
    for cx in (34.8, 37.6, 43.8):
        n_ops.append(win_w(cx, 1.95, 0.65, 2.12, 2, 1, frame=TRIM, depth=0.18))
    n_doors.append(dict(x0=39.85, x1=41.65, z0=0.05, z1=2.15, kind='comm', french=True))

    def draw_north_storefront(f, L):
        all_ops = n_ops
        all_doors = n_doors
        if lod:
            q(f, 0, L, FOOT, 2.40, 0, CLAP, 'clapboard')
            for o in all_ops:
                q(f, o['x0'], o['x1'], o['z0'], o['z1'], 0.03, GLASS_C, 'glass')
            for d in all_doors:
                q(f, d['x0'], d['x1'], d['z0'], d['z1'], 0.03, GLASS_C, 'glass')
            return
        cuts = [{'x0': o['x0'], 'x1': o['x1'], 'z0': o['z0'], 'z1': o['z1']} for o in all_ops]
        cuts += [{'x0': d['x0'], 'x1': d['x1'], 'z0': d['z0'], 'z1': d['z1']} for d in all_doors if d.get('kind') == 'comm']
        cut_wall_band(f, L, FOOT, 2.40, CLAP, cuts, 'clapboard')
        for o in all_ops:
            opening(f, o, CLAP, 'clapboard')
        for d in all_doors:
            cx = (d['x0'] + d['x1']) / 2
            w = d['x1'] - d['x0']
            if d.get('kind') == 'comm':
                comm_doors(f, cx, 0.05, w, 2.10, white_french=d.get('french', False))
            else:
                single_door(f, cx, 0.05, w, 2.10, leaf_col=DOOR_WHT, glazed=True, lamp=True)
        # Pilasters dividing the 3 storefronts + corners (inset 8mm from corners)
        for px in (0.008, 14.7, 32.1, L - 0.248):
            bx(f, px, px + 0.24, 0, 0.06, 0.55, 2.38, TRIM, 'wood', 'bd')
        door_spans = [(d['x0'] - 0.12, d['x1'] + 0.12) for d in all_doors]
        win_low = [(o['x0'] - 0.10, o['x1'] + 0.10) for o in all_ops if o['z0'] < 0.55]
        stone_base(f, L, door_spans + win_low, z_top=0.45)
        # Canvas shed awning over center storefront & mounted signboards on skirt roof
        awning_shed(f, 15.8, 31.2, 2.36, 2.08, 0.95, color=AWN_GRN, lod=lod)
        # Blank framed signboards mounted with rear brackets onto the skirt roof slope
        for bx0, bx1 in ((6.6, 11.6), (38.2, 43.3)):
            bx(f, bx0, bx1, 0.08, 0.18, 2.40, 3.10, TRIM, 'wood', '')
            bx(f, bx0 + 0.14, bx1 - 0.14, 0.17, 0.21, 2.48, 3.02, SIGN_BG, 'paint', 'b')
            for sx in (bx0 + 0.5, bx1 - 0.5):
                bx(f, sx - 0.05, sx + 0.05, -1.20, 0.08, 2.65, 2.75, TRIM2, 'metal', '')
        for sx in (15.3, 21.5, 25.5, 31.6, 39.4, 42.1):
            wall_sconce(f, sx, 1.85)
        for px in (14.4, 32.5):
            downspout(f, px, 0.0, 2.35)
    face(m, (30.00, 14.98), (-17.44, 14.98), draw_north_storefront)


def main_south_and_valley(m, lod):
    """Main South Wing, Cross-Gable Entrance, Central Valley Flat & White Skylight Monitors, and East Bays."""
    # 1. Main South E-W Gable Wing (u = -17.28..29.70, v = -17.83..-9.80)
    # Ridge v = -13.83, z = 5.53 m; slope S = 0.498, slope N = 0.491
    u0, u1 = -17.28, 29.70
    vr_s, zr_s = -13.83, 5.53
    sl_ss, sl_sn = 0.498, 0.491
    # South eave overhangs to v = -18.55 (z = 3.18 m), north eave at v = -9.50 (z = 3.40 m)
    gable_roof_uv(m, u0, u1, -17.83, -9.80, vr_s, zr_s, sl_ss, sl_sn, over_u=0.35, over_v=0.72,
                  shing=SHING, gable_col=CLAP, wall_z=3.40, lod=lod, ends=(True, False))

    # South East Wing Wall (edge 23: (10.91, -17.83) -> (29.70, -17.83), L = 18.79 m)
    # Hadley Farms Meeting House pre-function floor-to-ceiling windows + French double doors
    se_ops = [win_w(cx, 2.30, 0.25, 2.85, 2, 2, frame=TRIM, depth=0.22, sill=False)
              for cx in (2.2, 5.0, 7.8, 10.6, 16.5)]
    se_doors = [dict(x0=12.6, x1=14.6, z0=0.05, z1=2.15, kind='comm', french=True)]
    draw_wall(m, (10.91, -17.83), (29.70, -17.83), FOOT, 3.55, CLAP, ops=se_ops, doors=se_doors, lod=lod,
              corner_l=False, corner_r=True, pipes=(18.4,))

    # South West Wing Wall (edge 19: (-17.28, -17.55) -> (3.77, -17.55), L = 21.05 m)
    sw_ops = [win_w(cx, 1.85, 0.65, 2.55, 2, 1, frame=TRIM, depth=0.20)
              for cx in (2.5, 5.5, 13.5, 16.3, 19.0)]
    sw_doors = [dict(x0=8.6, x1=10.5, z0=0.05, z1=2.15, kind='comm', french=False)]
    draw_wall(m, (-17.28, -17.55), (3.77, -17.55), FOOT, 3.70, CLAP, ops=sw_ops, doors=sw_doors, lod=lod,
              corner_l=True, corner_r=False, pipes=(0.5,))

    # Square white colonnade posts supporting the overhanging south walkway eave (v = -18.35)
    if not lod:
        # Continuous concrete sidewalks along south colonnade (avoiding overlapping slabs)
        m.box(-17.55, 3.77, -19.20, -17.55, -0.15, 0.04, 'concrete', '#9e9c94', 'd')
        m.box(10.91, 30.10, -19.20, -17.83, -0.15, 0.04, 'concrete', '#9e9c94', 'd')
        for pu in (-16.8, -12.6, -8.4, -4.2, 0.2, 12.6, 17.0, 21.4, 25.8, 29.3):
            z_top = zr_s - sl_ss * (vr_s - (-18.35)) - 0.12
            m.box(pu - 0.11, pu + 0.11, -18.46, -18.24, 0.04, 0.24, 'stone', STONE_C, 'd')
            m.box(pu - 0.085, pu + 0.085, -18.435, -18.265, 0.24, z_top, 'wood', TRIM, 'du')
        # Triple-globe patio lamp post near Meeting House SE patio entrance (as seen in event photos)
        for lu, lv in ((29.9, -18.3), (31.35, -14.2)):
            m.tube((lu, lv, 0.0), (lu, lv, 2.55), 0.045, 0.032, 8, 'metal', DK_MTL, False)
            for gx, gy, gz in ((0, 0, 2.75), (-0.18, 0, 2.55), (0.18, 0, 2.55)):
                m.tube((lu, lv, 2.48), (lu + gx, lv + gy, gz - 0.05), 0.018, n=6, slot='metal', color=DK_MTL, caps=False)
                m.box(lu + gx - 0.08, lu + gx + 0.08, lv + gy - 0.08, lv + gy + 0.08, gz - 0.05, gz + 0.11, 'lit_glass', '#f4e8c1', '')

    # 2. Central South Cross-Gable Entrance (u = 3.77..10.91, v = -20.25..0.00, ridge u = 6.80)
    # Ridge z = 5.45 at south end (v=-20.25) gently grading to 5.25 at north end (v=0)
    uc_r = 6.80
    u_cw, u_ce = 3.77, 10.91
    v_cs, v_cn = -20.25, 0.00
    over_cu, over_cv = 0.42, 0.45
    # Slope ~ 0.48
    sl_c = 0.48
    z_cr_s, z_cr_n = 5.45, 5.25
    zw_s = z_cr_s - sl_c * (uc_r - (u_cw - over_cu))
    ze_s = z_cr_s - sl_c * ((u_ce + over_cu) - uc_r)
    zw_n = z_cr_n - sl_c * (uc_r - (u_cw - over_cu))
    ze_n = z_cr_n - sl_c * ((u_ce + over_cu) - uc_r)
    m.poly([(u_cw - over_cu, v_cs - over_cv, zw_s), (uc_r, v_cs - over_cv, z_cr_s),
            (uc_r, v_cn, z_cr_n), (u_cw - over_cu, v_cn, zw_n)], 'roof_asphalt', SHING)
    m.poly([(uc_r, v_cs - over_cv, z_cr_s), (u_ce + over_cu, v_cs - over_cv, ze_s),
            (u_ce + over_cu, v_cn, ze_n), (uc_r, v_cn, z_cr_n)], 'roof_asphalt', shade(SHING, 0.93))
    # Pediment gable triangle at v = -20.25
    z_ped = 3.60
    m.poly([(u_cw, v_cs, z_ped), (u_ce, v_cs, z_ped), (uc_r, v_cs, z_cr_s - 0.10)], 'clapboard', CLAP)
    if not lod:
        # Soffits & rakes at south pediment
        m.poly([(u_cw - over_cu, v_cs - over_cv, zw_s - 0.14), (uc_r, v_cs - over_cv, z_cr_s - 0.14),
                (uc_r, v_cs - over_cv, z_cr_s), (u_cw - over_cu, v_cs - over_cv, zw_s)], 'wood', TRIM)
        m.poly([(uc_r, v_cs - over_cv, z_cr_s - 0.14), (u_ce + over_cu, v_cs - over_cv, ze_s - 0.14),
                (u_ce + over_cu, v_cs - over_cv, ze_s), (uc_r, v_cs - over_cv, z_cr_s)], 'wood', TRIM)
        m.box(u_cw - over_cu, u_ce + over_cu, v_cs - over_cv, v_cs - 0.01, z_ped - 0.18, z_ped - 0.02, 'wood', TRIM, 'b')
        m.box(uc_r - 0.09, uc_r + 0.09, v_cs - over_cv + 0.02, v_cn - 0.02, z_cr_n - 0.02, z_cr_s + 0.06, 'roof_asphalt', SHING2, 'd')

    # Cross-gable front wall (edge 21: (3.77, -20.25) -> (10.91, -20.25), L = 7.14 m)
    c_ops = [win_w(1.35, 1.05, 0.40, 2.55, 1, 1, frame=TRIM, depth=0.22, sill=False),
             win_w(5.79, 1.05, 0.40, 2.55, 1, 1, frame=TRIM, depth=0.22, sill=False)]
    c_doors = [dict(x0=2.55, x1=4.59, z0=0.05, z1=2.15, kind='comm', french=True)]
    draw_wall(m, (u_cw, v_cs), (u_ce, v_cs), FOOT, z_ped, CLAP, ops=c_ops, doors=c_doors, lod=lod,
              corner_l=True, corner_r=True)
    # Side walls of projecting cross-gable (edges 20 & 22) and across valley (v = -9.8..0.0)
    draw_wall(m, (u_cw, -17.55), (u_cw, v_cs), FOOT, 3.60, CLAP, lod=lod, corner_l=False, corner_r=True)
    draw_wall(m, (u_ce, v_cs), (u_ce, -17.83), FOOT, 3.60, CLAP, lod=lod, corner_l=True, corner_r=False)
    # Side walls of cross-gable rising above central valley flat deck (z = 2.85 up to eave ~ 3.85)
    draw_wall(m, (u_cw, 0.00), (u_cw, -9.80), 2.80, 3.90, CLAP, lod=lod, base=False, corner_l=False, corner_r=False)
    draw_wall(m, (u_ce, -9.80), (u_ce, 0.00), 2.80, 3.70, CLAP, lod=lod, base=False, corner_l=False, corner_r=False)

    # Plain-letter venue name on the south cross-gable pediment/frieze
    if not lod:
        m.box(u_cw + 0.50, u_ce - 0.50, v_cs - 0.08, v_cs, 2.75, 3.48, 'paint', SIGN_BG, 'b')
        m.box(u_cw + 0.45, u_ce - 0.45, v_cs - 0.06, v_cs, 2.69, 2.745, 'wood', TRIM, 'b')
        m.box(u_cw + 0.45, u_ce - 0.45, v_cs - 0.06, v_cs, 3.485, 3.54, 'wood', TRIM, 'b')
        # Entrance concrete landing
        m.box(u_cw - 0.3, u_ce + 0.3, v_cs - 1.4, v_cs, -0.15, 0.04, 'concrete', '#a3a098', 'db')
        for sx in (u_cw + 2.2, u_ce - 2.2):
            m.box(sx - 0.08, sx + 0.08, v_cs - 0.12, v_cs, 1.85, 2.15, 'metal', DK_MTL, 'b')
            m.box(sx - 0.055, sx + 0.055, v_cs - 0.10, v_cs - 0.03, 1.80, 1.845, 'lit_glass', '#f0e2b2', 'u')
    sign(m, 'HADLEY FARMS', (u_cw + u_ce) / 2, v_cs - 0.09, 3.13, 0.28, 0, 0.04, 'paint', TRIM, lod=lod)
    sign(m, 'MEETING HOUSE', (u_cw + u_ce) / 2, v_cs - 0.09, 2.83, 0.22, 0, 0.04, 'paint', TRIM, lod=lod)

    # 3. Central Valley West Flat Roof (u = -17.28..3.77, v = -9.80..0.00, z = 2.88 m)
    m.poly([(-17.28, -9.80, 2.88), (3.77, -9.80, 2.88), (3.77, 0.00, 2.88), (-17.28, 0.00, 2.88)],
           'roof_membrane', MEMB)
    # West wall of Central Valley & South Wing (edge 18: (-17.28, 0.00) -> (-17.28, -17.55))
    # Split into valley parapet segment (v = 0..-9.80, top 3.25) and south wing gable end (v = -9.80..-17.55, top 3.45)
    w18_ops_v = [win_w(cx, 1.35, 1.45, 2.35, 2, 0, frame=TRIM, depth=0.16) for cx in (2.5, 5.2, 8.2)]
    w18_ops_s = [win_w(6.5, 1.35, 1.45, 2.35, 2, 0, frame=TRIM, depth=0.16)]
    w18_doors = [dict(x0=1.0, x1=2.02, z0=0.05, z1=2.15, kind='single', leaf=DOOR_STL, glazed=False, lamp=True)]
    draw_wall(m, (-17.28, 0.00), (-17.28, -9.80), FOOT, 3.25, CLAP, ops=w18_ops_v, lod=lod,
              corner_l=False, corner_r=False)
    draw_wall(m, (-17.28, -9.80), (-17.28, -17.55), FOOT, 3.45, CLAP, ops=w18_ops_s, doors=w18_doors, lod=lod,
              corner_l=False, corner_r=True, pipes=(4.7,))
    if not lod:
        # Parapet coping on west wall above flat roof
        m.box(-17.30, -17.05, -9.80, -0.02, 2.88, 3.26, 'metal', TRIM2, 'db')
        # Electrical meter boxes & ground AC condensers along west service wall
        for dx in (-1.6, -1.1, -0.6):
            m.box(-17.46, -17.28, dx - 0.20, dx + 0.20, 0.90, 1.55, 'metal', '#cfd2cc', 'r')
        for cv in (-4.8, -6.2, -7.6):
            m.box(-18.2, -17.35, cv - 0.45, cv + 0.45, -0.1, 0.06, 'concrete', '#9a9890', 'd')
            m.box(-18.1, -17.45, cv - 0.36, cv + 0.36, 0.06, 0.92, 'metal_panel', '#747873', 'd')
            m.tube((-17.77, cv, 0.92), (-17.77, cv, 0.96), 0.28, n=8, slot='metal', color='#444745')
    # Large RTU on west flat roof (scan: u = -3.2..-1.5, v = -9.2..-6.0, z = 4.47 m)
    rtu_box(m, -2.35, -7.60, 2.88, 1.75, 3.20, 1.58, lod=lod)
    if not lod:
        for pu, pv in ((-13.5, -5.0), (-8.0, -5.5), (-11.5, -2.2)):
            m.tube((pu, pv, 2.88), (pu, pv, 3.45), 0.16, n=8, slot='metal', color='#878b87')

    # 4. Central Valley East Flat Roof & Skylight Monitors (u = 10.91..30.00, v = -9.80..0.00)
    m.poly([(10.91, -9.80, 2.95), (30.00, -9.80, 2.95), (30.00, 0.00, 2.95), (10.91, 0.00, 2.95)],
           'roof_membrane', MEMB)
    # West White Skylight Monitor (u = 11.02..17.46, v = -6.5..-3.0, ridge v = -4.75, z = 4.18)
    m.box(11.02, 17.46, -6.5, -3.0, 2.95, 3.23, 'wood', TRIM, 'du')
    gable_roof_uv(m, 11.02, 17.46, -6.5, -3.0, -4.75, 4.18, 0.53, 0.53, over_u=0.05, over_v=0.05,
                  shing=SKYL, slot='roof_seam', gable_col=TRIM, wall_z=3.23, lod=lod, ridge_cap=False)
    # Central Raised Dark Monitor (u = 17.52..22.76, v = -6.8..-2.7, ridge v = -4.70, z = 4.68)
    m.box(17.52, 22.76, -6.8, -2.7, 2.95, 3.53, 'clapboard', CLAP2, 'du')
    gable_roof_uv(m, 17.52, 22.76, -6.8, -2.7, -4.70, 4.68, 0.55, 0.55, over_u=0.10, over_v=0.10,
                  shing=SHING, slot='roof_asphalt', gable_col=CLAP2, wall_z=3.53, lod=lod)
    # East White Skylight Monitor (u = 22.82..29.78, v = -6.5..-3.0, ridge v = -4.65, z = 3.98)
    m.box(22.82, 29.78, -6.5, -3.0, 2.95, 3.18, 'wood', TRIM, 'du')
    gable_roof_uv(m, 22.82, 29.78, -6.5, -3.0, -4.65, 3.98, 0.45, 0.45, over_u=0.05, over_v=0.05,
                  shing=SKYL, slot='roof_seam', gable_col=TRIM, wall_z=3.18, lod=lod, ridge_cap=False)

    # 5. East Wall & Two Projecting Bays (edges 24..32)
    # South-east wall segment 24: (29.70, -17.84) -> (29.70, -14.31)
    draw_wall(m, (29.70, -17.84), (29.70, -14.31), FOOT, 3.40, CLAP,
              ops=[win_w(1.75, 1.80, 0.45, 2.75, 2, 1, frame=TRIM, sill=False)], lod=lod, corner_l=False, corner_r=True)
    # South East Bump (edges 25, 26, 27: u = 29.70..30.94, v = -14.31..-11.29) under gable extension
    draw_wall(m, (29.70, -14.31), (30.94, -14.31), FOOT, 5.15, CLAP, lod=lod, corner_l=False, corner_r=True)
    draw_wall(m, (30.94, -14.31), (30.94, -11.29), FOOT, 4.10, CLAP,
              doors=[dict(x0=0.65, x1=2.37, z0=0.05, z1=2.15, kind='comm', french=True)], lod=lod, corner_l=True, corner_r=True)
    draw_wall(m, (30.94, -11.29), (29.88, -11.29), FOOT, 4.10, CLAP, lod=lod, corner_l=True, corner_r=False)
    gable_roof_uv(m, 29.72, 30.94, -14.31, -11.29, -13.83, 5.53, 0.498, 0.491, over_u=0.20, over_v=0.10,
                  shing=SHING, gable_col=CLAP, wall_z=4.10, lod=lod, ends=(False, True))

    # East valley wall segment 28: (29.88, -11.29) -> (29.88, -5.87)
    draw_wall(m, (29.88, -11.29), (29.88, -5.87), FOOT, 3.15, CLAP,
              ops=[win_w(1.6, 1.50, 0.65, 2.35, 2, 1, frame=TRIM),
                   win_w(3.8, 1.50, 0.65, 2.35, 2, 1, frame=TRIM)], lod=lod, corner_l=False, corner_r=False)

    # North East Bump (edges 29, 30, 31: u = 29.88..31.12, v = -5.87..-1.66)
    draw_wall(m, (29.88, -5.87), (31.12, -5.87), FOOT, 3.18, CLAP, lod=lod, corner_l=False, corner_r=True)
    draw_wall(m, (31.12, -5.87), (31.12, -1.66), FOOT, 3.18, CLAP,
              doors=[dict(x0=1.6, x1=2.62, z0=0.05, z1=2.15, kind='single', leaf=DOOR_WHT, glazed=True, lamp=True)],
              lod=lod, corner_l=True, corner_r=True)
    draw_wall(m, (31.12, -1.66), (30.00, -1.66), FOOT, 3.18, CLAP, lod=lod, corner_l=True, corner_r=False)
    gable_roof_uv(m, 29.90, 31.12, -6.2, -2.5, -4.65, 3.98, 0.45, 0.45, over_u=0.12, over_v=0.12,
                  shing=SKYL, slot='roof_seam', gable_col=TRIM, wall_z=3.18, lod=lod, ends=(False, True), ridge_cap=False)
    m.poly([(29.90, -2.5, 3.18), (31.12, -2.5, 3.18), (31.12, -1.66, 3.18), (29.90, -1.66, 3.18)], 'roof_membrane', MEMB)


def west_wings(m, lod):
    """Older West Barn Wings (u = -44.39..-22.25) and 1-Story Connector (u = -22.26..-17.27)."""
    # 1. Connector (u = -22.26..-17.27, v = 2.21..12.94, z ~ 3.2..3.6 m)
    # North wall (edge 1: (-18.36? wait uv: (-17.44, 12.94) -> (-22.26, 12.94)))
    draw_wall(m, (-17.44, 12.94), (-22.26, 12.94), FOOT, 3.20, CLAP_W,
              ops=[win_w(1.3, 1.15, 0.70, 2.05, 2, 1, frame=TRIM)],
              doors=[dict(x0=2.8, x1=3.82, z0=0.05, z1=2.15, kind='single', leaf=DOOR_WHT, glazed=True)], lod=lod,
              corner_l=False, corner_r=False)
    # South jogged walls of connector (edges 15, 16, 17)
    draw_wall(m, (-23.22, 2.21), (-21.40, 2.21), FOOT, 3.15, CLAP_W, lod=lod, corner_l=False, corner_r=True)
    draw_wall(m, (-21.40, 2.21), (-21.40, 4.07), FOOT, 3.15, CLAP_W, lod=lod, corner_l=True, corner_r=False)
    draw_wall(m, (-21.40, 4.07), (-17.27, 4.07), FOOT, 3.15, CLAP_W,
              ops=[win_w(1.4, 1.10, 0.70, 2.05, 2, 1, frame=TRIM)],
              doors=[dict(x0=2.45, x1=3.45, z0=0.05, z1=2.15, kind='single', leaf=DOOR_STL, glazed=False)], lod=lod,
              corner_l=False, corner_r=False)
    # Connector low pitched/flat roof
    gable_roof_uv(m, -22.26, -17.35, 2.21, 12.94, 7.60, 3.65, 0.09, 0.09, over_u=0.05, over_v=0.20,
                  shing=MEMB, slot='roof_membrane', lod=lod, ends=(False, False), ridge_cap=False)

    # 2. Middle-West Barn Wing (u = -33.00..-22.25, v = 1.43..13.11)
    # Ridge v = 7.77, z = 7.92 m, slope N = 0.592, slope S = 0.573
    um0, um1 = -33.00, -22.25
    vrm, zrm = 7.77, 7.92
    sl_mn, sl_ms = 0.592, 0.573
    gable_roof_uv(m, um0, um1, 1.43, 13.11, vrm, zrm, sl_ms, sl_mn, over_u=0.35, over_v=0.30,
                  shing=SHING_W, gable_col=CLAP_W, wall_z=4.20, lod=lod, ends=(True, True))
    # Square Rooftop Cupola (u = -27.43..-25.95, v = 6.82..8.30, z up to 9.61 m)
    uc0, uc1, vc0, vc1 = -27.43, -25.95, 6.82, 8.30
    uc_c, vc_c = (uc0 + uc1) / 2, (vc0 + vc1) / 2
    m.box(uc0, uc1, vc0, vc1, 7.20, 8.78, 'paint', TRIM, 'du')
    if not lod:
        # Louvered faces on cupola
        for s in (-1, 1):
            m.box(uc0 + 0.25, uc1 - 0.25, vc_c + s * 0.74 - 0.02, vc_c + s * 0.74 + 0.02, 7.85, 8.55, 'metal', '#5d5952', '')
            m.box(uc_c + s * 0.74 - 0.02, uc_c + s * 0.74 + 0.02, vc0 + 0.25, vc1 - 0.25, 7.85, 8.55, 'metal', '#5d5952', '')
        m.box(uc0 - 0.14, uc1 + 0.14, vc0 - 0.14, vc1 + 0.14, 8.70, 8.84, 'wood', TRIM, '')
    # Cupola pyramid roof
    apex = (uc_c, vc_c, 9.61)
    co0, co1, vo0, vo1 = uc0 - 0.14, uc1 + 0.14, vc0 - 0.14, vc1 + 0.14
    for p, q_ in (((co0, vo0), (co1, vo0)), ((co1, vo0), (co1, vo1)), ((co1, vo1), (co0, vo1)), ((co0, vo1), (co0, vo0))):
        m.poly([(*p, 8.84), (*q_, 8.84), apex], 'roof_seam', '#3b3936')

    # East gable wall of Middle-West Barn above connector (z=3.35 up to roof)
    draw_wall(m, (-22.25, 2.21), (-22.25, 12.94), 3.35, 4.20, CLAP_W,
              ops=(), lod=lod, base=False,
              corner_l=False, corner_r=False)
    draw_wall(m, (-33.00, 13.11), (-33.00, 1.43), 2.90, 4.20, CLAP_W, lod=lod, base=False, corner_l=False, corner_r=False)

    # South Cross-Gable on Middle-West Barn (u = -26.15..-23.22, v = -1.05..7.77, ridge u = -24.58, z = 7.39)
    ucg = -24.58
    zcg = 7.39
    sl_cg = 0.56
    z_cg_w = zcg - sl_cg * (ucg - (-26.45))
    z_cg_e = zcg - sl_cg * ((-22.92) - ucg)
    z_cg_wall = 6.45
    m.poly([(-26.45, -1.25, z_cg_w), (ucg, -1.25, zcg), (ucg, 7.77, zcg), (-26.45, 7.77, z_cg_w)], 'roof_asphalt', SHING_W)
    m.poly([(ucg, -1.25, zcg), (-22.92, -1.25, z_cg_e), (-22.92, 7.77, z_cg_e), (ucg, 7.77, zcg)], 'roof_asphalt', shade(SHING_W, 0.93))
    m.poly([(-26.15, -1.05, z_cg_wall), (-23.22, -1.05, z_cg_wall), (ucg, -1.05, zcg - 0.08)], 'clapboard', CLAP_W)
    if not lod:
        # Rake & soffit trim on South Cross-Gable
        m.poly([(-26.45, -1.25, z_cg_w - 0.16), (ucg, -1.25, zcg - 0.16), (ucg, -1.25, zcg), (-26.45, -1.25, z_cg_w)], 'wood', TRIM)
        m.poly([(ucg, -1.25, zcg - 0.16), (-22.92, -1.25, z_cg_e - 0.16), (-22.92, -1.25, z_cg_e), (ucg, -1.25, zcg)], 'wood', TRIM)
    draw_wall(m, (-26.15, 1.43), (-26.15, -1.05), FOOT, z_cg_wall, CLAP_W, lod=lod, corner_l=False, corner_r=True)
    draw_wall(m, (-26.15, -1.05), (-23.22, -1.05), FOOT, z_cg_wall, CLAP_W,
              ops=[win_w(1.46, 1.15, 3.10, 4.45, 2, 1, frame=TRIM)],
              doors=[dict(x0=0.95, x1=1.98, z0=0.05, z1=2.15, kind='single', leaf=DOOR_WHT, glazed=True)], lod=lod)
    draw_wall(m, (-23.22, -1.05), (-23.22, 2.21), FOOT, z_cg_wall, CLAP_W, lod=lod, corner_l=True, corner_r=False)
    # South wall of Middle-West Barn west of cross-gable (edge 11: (-37.14, 1.43) -> (-26.16, 1.43))
    draw_wall(m, (-33.00, 1.43), (-26.16, 1.43), FOOT, 4.20, CLAP_W,
              ops=[win_w(2.2, 1.40, 0.85, 2.25, 2, 1, frame=TRIM),
                   win_w(4.8, 1.40, 0.85, 2.25, 2, 1, frame=TRIM)], lod=lod, corner_l=False, corner_r=False)

    # North 1-Story Bump on Middle-West Barn (u = -33.00..-22.25, v = 13.11..15.28, z = 2.95..2.75)
    m.poly([(-22.25, 15.40, 2.75), (-33.00, 15.40, 2.75), (-33.00, 13.11, 3.25), (-22.25, 13.11, 3.25)], 'roof_asphalt', SHING_W2)
    if not lod:
        m.poly([(-33.00, 15.40, 2.61), (-22.25, 15.40, 2.61), (-22.25, 15.40, 2.75), (-33.00, 15.40, 2.75)], 'wood', TRIM)
    # Upper north wall of Middle-West Barn above the 1-story bump (v = 13.11, z = 3.20..4.76)
    draw_wall(m, (-22.25, 13.11), (-33.00, 13.11), 3.20, 4.76, CLAP_W,
              ops=[win_w(2.6, 1.25, 3.45, 4.45, 2, 1, frame=TRIM),
                   win_w(8.1, 1.25, 3.45, 4.45, 2, 1, frame=TRIM)] if not lod else (), lod=lod, base=False,
              corner_l=False, corner_r=False)
    draw_wall(m, (-22.25, 12.94), (-22.25, 15.28), FOOT, 2.75, CLAP_W, lod=lod, corner_l=False, corner_r=True)
    draw_wall(m, (-22.25, 15.28), (-33.00, 15.28), FOOT, 2.75, CLAP_W,
              ops=[win_w(2.2, 1.50, 0.70, 2.05, 2, 1, frame=TRIM),
                   win_w(8.4, 1.50, 0.70, 2.05, 2, 1, frame=TRIM)],
              doors=[dict(x0=4.8, x1=5.85, z0=0.05, z1=2.15, kind='single', leaf=DOOR_WHT, glazed=True)], lod=lod)
    draw_wall(m, (-33.00, 15.28), (-33.00, 13.11), FOOT, 2.75, CLAP_W, lod=lod, corner_l=True, corner_r=False)

    # 3. Far-West Wing (u = -44.39..-33.00, v = 0.41..12.08)
    # Ridge v = 7.60, z = 6.22 m; slope N = 0.583, slope S = 0.445
    uw0, uw1 = -44.39, -33.00
    vrw, zrw = 7.60, 6.22
    sl_wn, sl_ws = 0.583, 0.445
    # Main pitched roof stops at v = 11.40 on north (z = 4.00) + low north shed overhang v = 11.40..12.20 at z = 2.75
    gable_roof_uv(m, uw0, uw1, 0.41, 11.40, vrw, zrw, sl_ws, sl_wn, over_u=0.35, over_v=0.25,
                  shing=SHING_W, gable_col=CLAP_W, wall_z=2.95, lod=lod, ends=(True, False))
    # Low north shed strip (u = -44.39..-33.00, v = 11.20..12.20)
    m.poly([(-33.00, 12.20, 2.65), (-44.39, 12.20, 2.65), (-44.39, 11.20, 3.05), (-33.00, 11.20, 3.05)], 'roof_asphalt', SHING_W2)
    if not lod:
        m.poly([(-44.39, 12.20, 2.52), (-33.00, 12.20, 2.52), (-33.00, 12.20, 2.65), (-44.39, 12.20, 2.65)], 'wood', TRIM)
    # North stepped walls (edges 4, 5, 6, 7)
    draw_wall(m, (-33.00, 13.11), (-34.09, 13.11), FOOT, 2.70, CLAP_W, lod=lod, corner_l=False, corner_r=True)
    draw_wall(m, (-34.09, 13.11), (-34.09, 12.08), FOOT, 2.70, CLAP_W, lod=lod, corner_l=True, corner_r=True)
    draw_wall(m, (-34.09, 12.08), (-44.39, 12.08), FOOT, 2.70, CLAP_W,
              ops=[win_w(2.2, 1.40, 0.70, 2.05, 2, 1, frame=TRIM),
                   win_w(7.8, 1.40, 0.70, 2.05, 2, 1, frame=TRIM)],
              doors=[dict(x0=4.5, x1=5.52, z0=0.05, z1=2.15, kind='single', leaf=DOOR_WHT, glazed=True)], lod=lod,
              corner_l=False, corner_r=True)
    # Far-west end wall (edge 8: (-44.39, 12.08) -> (-44.39, 0.41), L = 11.66 m)
    fw_ops = [win_w(2.5, 1.40, 0.85, 2.25, 2, 1, frame=TRIM),
              win_w(9.2, 1.40, 0.85, 2.25, 2, 1, frame=TRIM)]
    fw_doors = [dict(x0=5.2, x1=6.22, z0=0.05, z1=2.15, kind='single', leaf=DOOR_STL, glazed=False, lamp=True)]
    draw_wall(m, (-44.39, 12.08), (-44.39, 0.41), FOOT, 3.00, CLAP_W, ops=fw_ops, doors=fw_doors, lod=lod, pipes=(0.4, 11.2))
    # South stepped walls (edges 9, 10, 11 west part)
    draw_wall(m, (-44.39, 0.41), (-37.13, 0.41), FOOT, 3.45, CLAP_W,
              ops=[win_w(2.2, 1.50, 0.85, 2.25, 2, 1, frame=TRIM),
                   win_w(5.0, 1.50, 0.85, 2.25, 2, 1, frame=TRIM)], lod=lod, corner_l=True, corner_r=True)
    draw_wall(m, (-37.13, 0.41), (-37.14, 1.43), FOOT, 3.45, CLAP_W, lod=lod, corner_l=True, corner_r=False)
    draw_wall(m, (-37.14, 1.43), (-33.00, 1.43), FOOT, 3.45, CLAP_W,
              ops=[win_w(2.0, 1.40, 0.85, 2.25, 2, 1, frame=TRIM)], lod=lod, corner_l=False, corner_r=False)


def draw(m, b, lod, pieces):
    main_north_wing(m, lod)
    main_south_and_valley(m, lod)
    west_wings(m, lod)


draw.angle = A
build = turned(draw)
