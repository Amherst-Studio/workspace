"""Hadley Farms Meeting House, Russell Street Unit C, Hadley (ma-108868_899304).

MEASURED  Footprint ring (4 corners, 39.41 m x 22.29 m, 878.4 m2, height 10.15 m, Shopping Centers/Malls)
          from records/buildings.json; spring 2024 USGS laser scan (scan/ma-108868_899304.npz) in building
          coordinates (u along +3.477 deg, v toward NNW, footprint u = -19.75..19.66, v = -11.14..11.15):
          - 1-Story Perimeter Hipped Skirt Roof: shallow (~2:12) on South (z = 0.1685*v + 6.188), West
            (z = 0.1689*u + 7.862), and East (z = -0.171*u + 7.60), steeper on narrower North side
            (z = -0.3862*v + 8.708); eaves ~0.55 m outside walls at z ~ 4.2-4.4 m, rising to z ~ 5.25-5.35 m
            at upper monitor walls.
          - Upper 2-Story Monitor Gable (u = -15.20..11.10, v = -5.30..8.65): ridge at v = 1.66, z = 10.26 m,
            ~5.5:12 pitch (+/-0.463); 3 pairs of matching gable dormers on North and South slopes centered at
            u = -12.3, -2.3, +7.7 (ridges z ~ 8.7 m); centered square cupola (u = -3.3..-1.3, v = 0.66..2.66,
            pyramid peak z = 13.06 m).
          - West Gable Projection (u = -20.47..-15.20, v = -2.15..5.45): ridge at v = 1.65, z = 6.88 m,
            projecting out to the west wall and eave.
          - East Shed-Roofed Wing (u = 11.10..18.55, v = -2.55..6.45): gently sloping east at -0.171 from
            z = 8.02 m down to z = 6.74 m, inset ~1.1 m behind the east perimeter wall above the east skirt.
          - Raised South Terrace & North Ramp: brick/paver terrace along South wall (u = -19.75..10.80,
            v = -11.14..-15.20, z = 0.96 m) with SW steps and SW/SE ramp/steps to ground z ~ 0.0 m; concrete
            sidewalk ramp along North wall (u = -19.75..-5.6) rising to z ~ 0.90 m landing.
FOUND     OSM way 721027309 (https://www.openstreetmap.org/way/721027309: Russell Street Unit C,
          amenity=conference_centre, name="Hadley Farms Meeting House"), Town of Hadley Planning Board
          records (https://www.hadleyma.org/planning-board/pages/minutes-agendas), BusinessWest 2013
          opening article (https://businesswest.com/2013/10/hadley-farms-meeting-house-fills-void-in-regional-marketplace/),
          Vantage Point Retail (https://vantagepointretail.com/exclusive-property-listings/), ESRI World Imagery
          (https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-72.6068,42.3383,-72.6050,42.3395&bboxSR=4326&size=900,600&f=image),
          and patio event photography (https://gregmossphotography.com/hadley-farms-meeting-house-wedding-photography-ashley-and-joe/
          and https://www.fourwingsphotography.com/blog/amy-and-matts-hadley-farms-meeting-house-wedding):
          - Standing-seam light cool sage-grey metal skirt roof wrapping all four sides; medium-dark
            charcoal-grey asphalt shingles on the upper monitor, dormers, west projection, and east wing.
          - Tan/brick-paver raised south terrace with black ornamental wrought-iron railing (top ring frieze),
            black triple-globe patio lamp posts, and white-framed multi-pane windows / glazed patio doors.
INFERRED  Horizontal warm taupe-grey clapboard siding (#9e9789), crisp off-white trim/corner boards/cupola
          (#ebe7de), split-face stone water-table base (#898276/#c2bdb1), and dark bronze/white French door
          palette shared with the 2013 companion complex immediately west (ma-108800_899292); plain-letter
          entry sign "HADLEY FARMS / MEETING HOUSE" on the west parking-lot entrance gable.
MADE UP   Exact window bay spacing on all four elevations, west lobby doors under the gable projection,
          north ramp landing entrance, and east service yard doors, meters, condensers, and kitchen exhausts.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign

NAME = 'agy_plaza_108868'
ID = 'ma-108868_899304'
IDS = [ID]
A = 3.476583977282712

# Palette: walls & trim shared with neighbour ma-108800_899292; roof colours from aerial imagery
CLAP = '#9e9789'       # warm taupe-grey clapboard siding (matches agy_plaza_108800)
CLAP2 = '#8f887a'      # slightly deeper siding tone for dormers / upper walls
TRIM = '#ebe7de'       # crisp off-white fascia, rakes, corner boards, cupola, window trim
TRIM2 = '#d7d2c7'
SKIRT_MTL = '#8c9691'  # light cool sage-grey standing-seam metal skirt roof (from aerial)
SKIRT_MTL2 = '#7b8580' # standing-seam rib / fascia accent
SHING = '#4c5052'      # medium-dark charcoal-grey asphalt shingles on upper roofs (from aerial)
SHING2 = '#414547'
STONE_B = '#898276'    # split-face stone water-table base (matches agy_plaza_108800)
STONE_C = '#c2bdb1'    # stone cap sill
PATIO_PAV = '#b6977d'  # tan/brick paver raised south terrace (from aerial & event photos)
PATIO_CURB = '#8c887e' # terrace retaining wall / coping
CONC = '#9e9c94'       # concrete sidewalks, ramps, steps
GLASS_C = '#28363a'    # dark tinted glazing
DK_MTL = '#2b2d2f'     # dark bronze/black storefront frames, railings, lamps
DOOR_WHT = '#e6e3da'   # white French / glazed doors
DOOR_STL = '#8e928f'   # steel service doors
SIGN_BG = '#2a332e'    # deep green-charcoal sign panel (matches agy_plaza_108800)
FOOT = -1.20

# Exact footprint UV limits from uv(ring, A):
U0, U1 = -19.75, 19.66
V0, V1 = -11.14, 11.15

# Skirt outer eaves & inner monitor base
UE0, UE1 = -20.32, 20.24
VE0, VE1 = -11.68, 11.72
UM0, UM1 = -15.25, 11.10
VM0, VM1 = -5.30, 8.65
U_E_SKIRT = 13.70      # east skirt inner hip line at z = 5.28


def win_w(x, w, z0, z1, nv=2, nh=1, frame=TRIM, depth=0.18, sill=True):
    return W(x, w, z0, z1, bars=(nv - 1, nh), head=None, sill=sill, frame=frame, glass=GLASS_C, depth=depth)


def comm_doors(f, x, z0=0.05, w=1.96, h=2.10, frame=DK_MTL, depth=0.34, white_french=False, transom_h=0.0):
    """Recessed glazed double doors (2.10 m leaf height) with optional transom in bronze or white French frame."""
    zt = z0 + h + transom_h
    zd = z0 + h
    x0, x1 = x - w / 2, x + w / 2
    rev = TRIM2 if white_french else '#5e584f'
    f.poly([(x0, depth, zt), (x1, depth, zt), (x1, 0, zt), (x0, 0, zt)], 'paint', rev)
    f.poly([(x0, 0, z0), (x1, 0, z0), (x1, depth, z0), (x0, depth, z0)], 'concrete', STONE_C)
    f.poly([(x0, depth, z0), (x0, depth, zt), (x0, 0, zt), (x0, 0, z0)], 'paint', rev)
    f.poly([(x1, 0, z0), (x1, 0, zt), (x1, depth, zt), (x1, depth, z0)], 'paint', rev)
    f.poly([(x0, depth, z0), (x1, depth, z0), (x1, depth, zt), (x0, depth, zt)], 'glass', GLASS_C)
    # In bx(), negative d puts geometry INSIDE the +Y reveal (in front of glass at y = +depth)
    d = -(depth - 0.04)
    fc = DOOR_WHT if white_french else frame
    slot_f = 'wood' if white_french else 'metal'
    ix0, ix1, iz0, iz1 = x0 + 0.01, x1 - 0.01, z0 + 0.01, zd - 0.01
    bx(f, ix0, ix0 + 0.06, d - 0.03, d + 0.02, iz0, zt - 0.01, fc, slot_f, 'bd')
    bx(f, ix1 - 0.06, ix1, d - 0.03, d + 0.02, iz0, zt - 0.01, fc, slot_f, 'bd')
    bx(f, ix0 + 0.06, ix1 - 0.06, d - 0.03, d + 0.02, iz1 - 0.06, iz1, fc, slot_f, 'b')
    if transom_h > 0.15:
        bx(f, ix0 + 0.06, ix1 - 0.06, d - 0.03, d + 0.02, zt - 0.06, zt - 0.01, fc, slot_f, 'b')
        bx(f, x - 0.025, x + 0.025, d - 0.03, d + 0.02, iz1, zt - 0.06, fc, slot_f, 'b')
    bx(f, x - 0.035, x + 0.035, d - 0.03, d + 0.02, iz0, iz1 - 0.06, fc, slot_f, 'bd')
    lw = (w - 0.21) / 2
    for s in (-1, 1):
        cx = x + s * (0.035 + lw / 2)
        la, lb = cx - lw / 2, cx + lw / 2
        bx(f, la, la + 0.06, d - 0.02, d + 0.01, iz0, iz1 - 0.06, fc, slot_f, 'bd')
        bx(f, lb - 0.06, lb, d - 0.02, d + 0.01, iz0, iz1 - 0.06, fc, slot_f, 'bd')
        bx(f, la + 0.06, lb - 0.06, d - 0.02, d + 0.01, iz0, z0 + (0.45 if white_french else 0.22), fc, slot_f, 'bd')
        if white_french:
            for gz in (z0 + 0.95, z0 + 1.48):
                bx(f, la + 0.06, lb - 0.06, d - 0.02, d + 0.01, gz - 0.02, gz + 0.02, fc, 'wood', 'b')
        bx(f, la + 0.08, lb - 0.08, d + 0.01, d + 0.04, z0 + 0.98, z0 + 1.03,
           '#c8c4b8' if not white_french else '#3d3a34', 'metal', 'b')


def single_door(f, x, z0=0.05, w=1.02, h=2.10, leaf_col=DOOR_WHT, glazed=False, lamp=True):
    """Single retail/service door (2.10 m high) with casing, handle, and optional wall sconce."""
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


def wall_sconce(f, x, z=2.30):
    bx(f, x - 0.08, x + 0.08, 0, 0.10, z, z + 0.22, DK_MTL, 'metal', 'b')
    bx(f, x - 0.055, x + 0.055, 0.025, 0.085, z - 0.04, z + 0.02, '#f0e2b2', 'lit_glass', 'u')


def stone_base(f, L, cuts=(), z_top=0.98, pad_l=0.008, pad_r=0.008):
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
        bx(f, a, b, 0, 0.045, FOOT, z_top, STONE_B, 'stone', 'bdu')
        bx(f, a, b, 0, 0.075, z_top, z_top + 0.08, STONE_C, 'stone', 'bd')


def cut_wall_band(f, L, z0, z1, color, cuts, slot='clapboard'):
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
              base_z=0.98, corner_l=True, corner_r=True, pipes=(), sconces=(), casing=False, extra=None):
    def fn(f, L):
        all_ops = [o for o in ops if o['x0'] > -0.02 and o['x1'] < L + 0.02]
        all_doors = [d for d in doors if d['x0'] > -0.02 and d['x1'] < L + 0.02]
        if lod:
            q(f, 0, L, z0, z1, 0, color, slot)
            for o in all_ops:
                q(f, o['x0'], o['x1'], o['z0'], o['z1'], 0.03, o.get('glass', GLASS_C), 'glass')
            for d in all_doors:
                q(f, d['x0'], d['x1'], d['z0'], d['z1'], 0.03,
                  GLASS_C if d.get('kind') == 'comm' else d.get('leaf', DOOR_WHT), 'glass')
            return
        cuts = [{'x0': o['x0'], 'x1': o['x1'], 'z0': o['z0'], 'z1': o['z1']} for o in all_ops]
        cuts += [{'x0': d['x0'], 'x1': d['x1'], 'z0': d['z0'], 'z1': d['z1']} for d in all_doors if d.get('kind') == 'comm']
        cut_wall_band(f, L, z0, z1, color, cuts, slot)
        for o in all_ops:
            opening(f, o, color, slot)
            if casing:
                bx(f, o['x0'] - 0.08, o['x1'] + 0.08, 0, 0.04, o['z1'], o['z1'] + 0.09, TRIM, 'wood', 'bd')
                bx(f, o['x0'] - 0.08, o['x0'] - 0.005, 0, 0.035, o['z0'], o['z1'], TRIM, 'wood', 'bu')
                bx(f, o['x1'] + 0.005, o['x1'] + 0.08, 0, 0.035, o['z0'], o['z1'], TRIM, 'wood', 'bu')
        for d in all_doors:
            cx = (d['x0'] + d['x1']) / 2
            w = d['x1'] - d['x0']
            th = d.get('transom', 0.0)
            h = d['z1'] - d['z0'] - th
            if d.get('kind') == 'comm':
                comm_doors(f, cx, d['z0'], w, h, white_french=d.get('french', False), transom_h=th)
            else:
                single_door(f, cx, d['z0'], w, h, leaf_col=d.get('leaf', DOOR_WHT),
                            glazed=d.get('glazed', False), lamp=d.get('lamp', True))
        if base_z is not None:
            door_spans = [(d['x0'] - 0.12, d['x1'] + 0.12) for d in all_doors]
            win_low = [(o['x0'] - 0.10, o['x1'] + 0.10) for o in all_ops if o['z0'] < base_z + 0.12]
            stone_base(f, L, door_spans + win_low, z_top=base_z,
                       pad_l=0.008 if corner_l else 0.085,
                       pad_r=0.008 if corner_r else 0.085)
        cz0 = max(base_z + 0.08 if base_z is not None else z0, z0)
        if z1 > cz0 + 0.02:
            if corner_l:
                bx(f, 0.015, 0.16, 0, 0.035, cz0, z1, TRIM, 'wood', 'bd')
            if corner_r:
                bx(f, L - 0.16, L - 0.015, 0, 0.035, cz0, z1, TRIM, 'wood', 'bd')
        for px in pipes:
            bx(f, px - 0.045, px + 0.045, 0, 0.08, 0.0, z1 - 0.05, TRIM2, 'metal', 'bd')
        for sx, sz in sconces:
            wall_sconce(f, sx, sz)
        if extra:
            extra(f, L)
    face(m, p0, p1, fn)


def gable_roof_uv(m, u0, u1, v0, v1, vr, zr, slope_s, slope_n, over_u=0.25, over_v=0.25,
                  shing=SHING, slot='roof_asphalt', gable_col=None, wall_z=None, lod=0,
                  ends=(True, True), ridge_cap=True):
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
                m.poly([(u0, v1, wall_z), (u0, v0, wall_z), (u0, v0, zs_w), (u0, vr, zr - 0.06), (u0, v1, zn_w)],
                       'clapboard', gable_col)
            else:
                m.poly([(u0, v1, zn_w), (u0, v0, zs_w), (u0, vr, zr - 0.04)], 'clapboard', gable_col)
        if ends[1]:
            if wall_z < zs_w - 0.02 and wall_z < zn_w - 0.02:
                m.poly([(u1, v0, wall_z), (u1, v1, wall_z), (u1, v1, zn_w), (u1, vr, zr - 0.06), (u1, v0, zs_w)],
                       'clapboard', gable_col)
            else:
                m.poly([(u1, v0, zs_w), (u1, v1, zn_w), (u1, vr, zr - 0.04)], 'clapboard', gable_col)
    if lod:
        return
    m.poly([(ua, vr, zr - 0.14), (ub, vr, zr - 0.14), (ub, va, zs_a - 0.14), (ua, va, zs_a - 0.14)], 'wood', TRIM)
    m.poly([(ub, vr, zr - 0.14), (ua, vr, zr - 0.14), (ua, vb, zn_b - 0.14), (ub, vb, zn_b - 0.14)], 'wood', TRIM)
    m.poly([(ua, va, zs_a - 0.20), (ub, va, zs_a - 0.20), (ub, va, zs_a), (ua, va, zs_a)], 'wood', TRIM)
    m.poly([(ub, vb, zn_b - 0.20), (ua, vb, zn_b - 0.20), (ua, vb, zn_b), (ub, vb, zn_b)], 'wood', TRIM)
    for u_end, flip, show in ((ua, False, ends[0]), (ub, True, ends[1])):
        if not show:
            continue
        for y, zy in ((va, zs_a), (vb, zn_b)):
            p = [(u_end, y, zy - 0.18), (u_end, vr, zr - 0.18), (u_end, vr, zr), (u_end, y, zy)]
            if flip != (y == vb):
                p.reverse()
            m.poly(p, 'wood', TRIM)
    if ridge_cap:
        m.box(ua, ub, vr - 0.09, vr + 0.09, zr - 0.02, zr + 0.06, slot, shade(shing, 0.85), 'd')


def skirt_roof(m, lod):
    """1-story standing-seam metal hipped skirt roof wrapping all four sides."""
    ze = 4.30       # unified outer eave height around perimeter (scan: 4.18..4.42)
    zi = 5.28       # inner top height along monitor/east-skirt collar (scan: 5.26..5.33)
    # 4 planar trapezoidal roof slopes meeting along exact corner hip lines:
    m.poly([(UE0, VE0, ze), (UE1, VE0, ze), (U_E_SKIRT, VM0, zi), (UM0, VM0, zi)], 'roof_seam', SKIRT_MTL)
    m.poly([(UE1, VE1, ze), (UE0, VE1, ze), (UM0, VM1, zi), (U_E_SKIRT, VM1, zi)], 'roof_seam', shade(SKIRT_MTL, 0.94))
    m.poly([(UE0, VE1, ze), (UE0, VE0, ze), (UM0, VM0, zi), (UM0, VM1, zi)], 'roof_seam', shade(SKIRT_MTL, 0.97))
    m.poly([(UE1, VE0, ze), (UE1, VE1, ze), (U_E_SKIRT, VM1, zi), (U_E_SKIRT, VM0, zi)], 'roof_seam', shade(SKIRT_MTL, 0.97))
    # Flat-topped metal crickets behind East skirt line flanking the east wing (no non-planar twist)
    m.poly([(UM1, VM0, zi), (U_E_SKIRT, VM0, zi), (U_E_SKIRT, -2.55, zi), (UM1, -2.55, zi)], 'roof_seam', shade(SKIRT_MTL, 0.96))
    m.poly([(UM1, 6.45, zi), (U_E_SKIRT, 6.45, zi), (U_E_SKIRT, VM1, zi), (UM1, VM1, zi)], 'roof_seam', shade(SKIRT_MTL, 0.96))

    if lod:
        return
    # Perimeter white fascia and non-overlapping mitred trapezoidal soffits
    skirt_quads = [
        ((UE0, VE0), (UE1, VE0)),
        ((UE1, VE0), (UE1, VE1)),
        ((UE1, VE1), (UE0, VE1)),
        ((UE0, VE1), (UE0, VE0)),
    ]
    for ea, eb in skirt_quads:
        m.poly([(*ea, ze - 0.18), (*eb, ze - 0.18), (*eb, ze), (*ea, ze)], 'wood', TRIM)
    wall_quads = [
        ((UE0, VE0), (UE1, VE0), (U1 + 0.05, V0 - 0.05), (U0 - 0.05, V0 - 0.05)),
        ((UE1, VE0), (UE1, VE1), (U1 + 0.05, V1 + 0.05), (U1 + 0.05, V0 - 0.05)),
        ((UE1, VE1), (UE0, VE1), (U0 - 0.05, V1 + 0.05), (U1 + 0.05, V1 + 0.05)),
        ((UE0, VE1), (UE0, VE0), (U0 - 0.05, V0 - 0.05), (U0 - 0.05, V1 + 0.05)),
    ]
    for ea, eb, ib, ia in wall_quads:
        m.poly([(*eb, ze - 0.10), (*ea, ze - 0.10), (*ia, ze - 0.10), (*ib, ze - 0.10)], 'wood', TRIM)

    # Clean standing-seam metal ribs strictly inside each planar trapezoid
    for u in [UM0 + 0.3 + 0.65 * i for i in range(int((U_E_SKIRT - UM0 - 0.6) / 0.65) + 1)]:
        # South pure rectangle u in [UM0, U_E_SKIRT], v in [VE0..VM0]
        m.poly([(u - 0.018, VE0 + 0.06, ze + 0.018), (u + 0.018, VE0 + 0.06, ze + 0.018),
                (u + 0.018, VM0 - 0.06, zi + 0.018), (u - 0.018, VM0 - 0.06, zi + 0.018)], 'metal', SKIRT_MTL2)
        # North pure rectangle u in [UM0, U_E_SKIRT], v in [VM1..VE1]
        m.poly([(u + 0.018, VE1 - 0.06, ze + 0.018), (u - 0.018, VE1 - 0.06, ze + 0.018),
                (u - 0.018, VM1 + 0.06, zi + 0.018), (u + 0.018, VM1 + 0.06, zi + 0.018)], 'metal', SKIRT_MTL2)
    for v in [VM0 + 0.3 + 0.65 * i for i in range(int((VM1 - VM0 - 0.6) / 0.65) + 1)]:
        # West pure rectangle v in [VM0, VM1] outside West Projection (-2.2..5.5)
        if not (-2.25 < v < 5.55):
            m.poly([(UE0 + 0.06, v + 0.018, ze + 0.018), (UE0 + 0.06, v - 0.018, ze + 0.018),
                    (UM0 - 0.06, v - 0.018, zi + 0.018), (UM0 - 0.06, v + 0.018, zi + 0.018)], 'metal', SKIRT_MTL2)
        # East visible strip (skip under east wing v=-2.55..6.45 up to u=18.8)
        u_in = 18.80 if (-2.70 < v < 6.60) else U_E_SKIRT + 0.06
        z_in = ze + (zi - ze) * (UE1 - u_in) / (UE1 - U_E_SKIRT) + 0.018
        m.poly([(UE1 - 0.06, v - 0.018, ze + 0.018), (UE1 - 0.06, v + 0.018, ze + 0.018),
                (u_in, v + 0.018, z_in), (u_in, v - 0.018, z_in)], 'metal', SKIRT_MTL2)
    # Four hip ridge caps
    for (ua, va), (ub, vb) in (((UE0, VE0), (UM0, VM0)), ((UE1, VE0), (U_E_SKIRT, VM0)),
                                ((UE1, VE1), (U_E_SKIRT, VM1)), ((UE0, VE1), (UM0, VM1))):
        m.tube((ua, va, ze + 0.02), (ub, vb, zi + 0.02), 0.05, n=6, slot='metal', color=SKIRT_MTL2)


def upper_monitor_and_wings(m, lod):
    """Upper 2-story monitor gable, 3 pairs of dormers, centered cupola, west gable projection, and east shed wing."""
    vr, zr = 1.66, 10.26
    sl_s, sl_n = 0.4622, 0.4631
    zs_eave = zr - sl_s * (vr - VM0)  # 7.04 m
    zn_eave = zr - sl_n * (VM1 - vr)  # 7.02 m

    # Upper monitor walls rising from skirt (z = 5.20) to monitor eaves (proper CCW outward winding!)
    # South clerestory wall: (UM0, VM0) -> (UM1, VM0), outward normal = -v (South)
    ms_ops = [win_w(ux - UM0, 1.45, 5.58, 6.58, 2, 1, frame=TRIM, depth=0.14, sill=True)
              for ux in (-12.3, -7.3, -2.3, 2.7, 7.7)] if not lod else []
    draw_wall(m, (UM0, VM0), (UM1, VM0), 5.15, zs_eave, CLAP, ops=ms_ops, lod=lod, base_z=None,
              corner_l=True, corner_r=True, casing=True)
    # North clerestory wall: (UM1, VM1) -> (UM0, VM1), outward normal = +v (North)
    mn_ops = [win_w(UM1 - ux, 1.45, 5.58, 6.58, 2, 1, frame=TRIM, depth=0.14, sill=True)
              for ux in (-12.3, -7.3, -2.3, 2.7, 7.7)] if not lod else []
    draw_wall(m, (UM1, VM1), (UM0, VM1), 5.15, zn_eave, CLAP, ops=mn_ops, lod=lod, base_z=None,
              corner_l=True, corner_r=True, casing=True)
    # West & East upper monitor walls
    draw_wall(m, (UM0, VM1), (UM0, VM0), 5.15, zs_eave, CLAP, lod=lod, base_z=None, corner_l=False, corner_r=False)
    draw_wall(m, (UM1, VM0), (UM1, VM1), 5.15, zs_eave, CLAP, lod=lod, base_z=None, corner_l=False, corner_r=False)

    # Monitor main gable roof
    gable_roof_uv(m, UM0, UM1, VM0, VM1, vr, zr, sl_s, sl_n, over_u=0.26, over_v=0.22,
                  shing=SHING, gable_col=CLAP, wall_z=zs_eave, lod=lod, ends=(True, True))
    if not lod:
        for ug in (UM0 - 0.02, UM1 + 0.02):
            m.box(ug - 0.03, ug + 0.03, vr - 0.48, vr + 0.48, 8.35, 9.25, 'wood', TRIM, '')
            m.box(ug - 0.04, ug + 0.04, vr - 0.36, vr + 0.36, 8.47, 9.13, 'metal', '#5d5952', '')

    # 3 pairs of matching gable dormers on North and South monitor slopes (u = -12.3, -2.3, +7.7)
    for dc in (-12.3, -2.3, 7.7):
        dw = 1.85
        da, db = dc - dw / 2, dc + dw / 2
        zd_e, zd_r = 8.18, 8.65

        # South dormer: front wall at v = -3.95 (main roof z = 7.66), eave meets slope at v = -2.84, ridge at v = -1.82
        vs_f, vs_e, vs_b = -3.95, -2.84, -1.82
        zs_bot = zr - sl_s * (vr - vs_f)  # 7.66
        d_ops_s = [win_w(dw / 2, 0.85, zs_bot + 0.05, zd_e - 0.10, 2, 1, frame=TRIM, depth=0.12, sill=False)] if not lod else []
        draw_wall(m, (da, vs_f), (db, vs_f), zs_bot - 0.10, zd_e, TRIM, ops=d_ops_s, lod=lod, slot='paint',
                  base_z=None, corner_l=False, corner_r=False)
        m.poly([(da, vs_f, zd_e), (db, vs_f, zd_e), (dc, vs_f, zd_r - 0.03)], 'paint', TRIM)
        for u_chk, fl in ((da, True), (db, False)):
            pts = [(u_chk, vs_f, zs_bot), (u_chk, vs_e, zd_e), (u_chk, vs_f, zd_e)]
            if fl:
                pts.reverse()
            m.poly(pts, 'paint', CLAP2)
        m.poly([(da - 0.12, vs_f - 0.14, zd_e), (dc, vs_f - 0.14, zd_r), (dc, vs_b, zd_r), (da - 0.12, vs_e, zd_e)],
               'roof_asphalt', SHING2)
        m.poly([(dc, vs_f - 0.14, zd_r), (db + 0.12, vs_f - 0.14, zd_e), (db + 0.12, vs_e, zd_e), (dc, vs_b, zd_r)],
               'roof_asphalt', shade(SHING2, 0.93))

        # North dormer: front wall at v = +7.25 (main roof z = 7.67), eave meets slope at v = +6.15, ridge at v = +5.14
        vn_f, vn_e, vn_b = 7.25, 6.15, 5.14
        zn_bot = zr - sl_n * (vn_f - vr)  # 7.67
        d_ops_n = [win_w(dw / 2, 0.85, zn_bot + 0.05, zd_e - 0.10, 2, 1, frame=TRIM, depth=0.12, sill=False)] if not lod else []
        draw_wall(m, (db, vn_f), (da, vn_f), zn_bot - 0.10, zd_e, TRIM, ops=d_ops_n, lod=lod, slot='paint',
                  base_z=None, corner_l=False, corner_r=False)
        m.poly([(db, vn_f, zd_e), (da, vn_f, zd_e), (dc, vn_f, zd_r - 0.03)], 'paint', TRIM)
        for u_chk, fl in ((da, False), (db, True)):
            pts = [(u_chk, vn_f, zn_bot), (u_chk, vn_e, zd_e), (u_chk, vn_f, zd_e)]
            if fl:
                pts.reverse()
            m.poly(pts, 'paint', CLAP2)
        m.poly([(db + 0.12, vn_f + 0.14, zd_e), (dc, vn_f + 0.14, zd_r), (dc, vn_b, zd_r), (db + 0.12, vn_e, zd_e)],
               'roof_asphalt', SHING2)
        m.poly([(dc, vn_f + 0.14, zd_r), (da - 0.12, vn_f + 0.14, zd_e), (da - 0.12, vn_e, zd_e), (dc, vn_b, zd_r)],
               'roof_asphalt', shade(SHING2, 0.93))

    # Centered Square Cupola (u = -3.30..-1.30, v = 0.66..2.66, peak z = 13.06 m)
    uc0, uc1, vc0, vc1 = -3.30, -1.30, 0.66, 2.66
    uc_c, vc_c = -2.30, 1.66
    m.box(uc0, uc1, vc0, vc1, 9.40, 10.95, 'paint', TRIM, 'du')
    m.box(uc0 + 0.12, uc1 - 0.12, vc0 + 0.12, vc1 - 0.12, 10.95, 12.15, 'paint', TRIM, 'du')
    if not lod:
        m.box(uc0 - 0.06, uc1 + 0.06, vc0 - 0.06, vc1 + 0.06, 10.88, 10.98, 'wood', TRIM2, '')
        m.box(uc0 - 0.04, uc1 + 0.04, vc0 - 0.04, vc1 + 0.04, 12.08, 12.22, 'wood', TRIM, '')
        for s in (-1, 1):
            m.box(uc0 + 0.34, uc1 - 0.34, vc_c + s * 0.88 - 0.02, vc_c + s * 0.88 + 0.02, 11.12, 11.90, 'metal', '#5d5952', '')
            m.box(uc_c + s * 0.88 - 0.02, uc_c + s * 0.88 + 0.02, vc0 + 0.34, vc1 - 0.34, 11.12, 11.90, 'metal', '#5d5952', '')
    co0, co1, vo0, vo1 = uc0 - 0.08, uc1 + 0.08, vc0 - 0.08, vc1 + 0.08
    apex = (uc_c, vc_c, 13.06)
    for p, q_ in (((co0, vo0), (co1, vo0)), ((co1, vo0), (co1, vo1)), ((co1, vo1), (co0, vo1)), ((co0, vo1), (co0, vo0))):
        m.poly([(*p, 12.22), (*q_, 12.22), apex], 'roof_seam', '#3b3e40')
    if not lod:
        m.tube(apex, (uc_c, vc_c, 13.48), 0.025, 0.008, 6, 'metal', DK_MTL)

    # West Gable Projection (u = -19.75..-15.20, eave overhang to -20.47; v = -2.15..5.45, ridge v = 1.65, z = 6.88)
    vw0, vw1, vwr, zwr = -2.15, 5.45, 1.65, 6.88
    sl_wp = 0.452
    z_wp_e = zwr - sl_wp * (vwr - vw0)  # 5.16 m
    # Outward normals: South = (U0, vw0) -> (UM0, vw0); North = (UM0, vw1) -> (U0, vw1)
    draw_wall(m, (U0, vw0), (UM0, vw0), 4.35, z_wp_e, CLAP, lod=lod, base_z=None, corner_l=True, corner_r=False)
    draw_wall(m, (UM0, vw1), (U0, vw1), 4.35, z_wp_e, CLAP, lod=lod, base_z=None, corner_l=False, corner_r=True)
    gable_roof_uv(m, U0, UM0, vw0, vw1, vwr, zwr, sl_wp, sl_wp, over_u=0.72, over_v=0.28,
                  shing=SHING, gable_col=CLAP, wall_z=z_wp_e, lod=lod, ends=(True, False))
    if not lod:
        # Paired upper window in the west projection gable (strictly separated u planes)
        m.box(U0 - 0.05, U0 - 0.005, vwr - 0.72, vwr + 0.72, 5.30, 6.22, 'wood', TRIM, 'b')
        m.box(U0 - 0.06, U0 - 0.05, vwr - 0.62, vwr - 0.05, 5.38, 6.14, 'glass', GLASS_C, 'b')
        m.box(U0 - 0.06, U0 - 0.05, vwr + 0.05, vwr + 0.62, 5.38, 6.14, 'glass', GLASS_C, 'b')

    # East Shed-Roofed Wing (u = 11.10..18.55, v = -2.55..6.45, z = -0.1711*u + 9.9154)
    ue_w0, ue_w1, ve_w0, ve_w1 = UM1, 18.55, -2.55, 6.45
    ze_w0 = -0.1711 * ue_w0 + 9.9154  # 8.016 m
    ze_w1 = -0.1711 * ue_w1 + 9.9154  # 6.742 m
    ew_e_ops = [win_w(1.5, 1.40, 5.20, 6.25, 2, 1, frame=TRIM, depth=0.14),
                win_w(4.5, 1.40, 5.20, 6.25, 2, 1, frame=TRIM, depth=0.14),
                win_w(7.5, 1.40, 5.20, 6.25, 2, 1, frame=TRIM, depth=0.14)] if not lod else []
    draw_wall(m, (ue_w1, ve_w0), (ue_w1, ve_w1), 4.35, ze_w1, CLAP, ops=ew_e_ops, lod=lod, base_z=None, casing=True)
    for v_s, fl in ((ve_w0, False), (ve_w1, True)):
        pts = [(ue_w0, v_s, 5.10), (ue_w1, v_s, 4.35), (ue_w1, v_s, ze_w1), (ue_w0, v_s, ze_w0)]
        if fl:
            pts.reverse()
        m.poly(pts, 'clapboard', CLAP)
    ov = 0.25
    ze_r0 = -0.1711 * ue_w0 + 9.9154
    ze_r1 = -0.1711 * (ue_w1 + ov) + 9.9154
    m.poly([(ue_w0, ve_w0 - ov, ze_r0), (ue_w1 + ov, ve_w0 - ov, ze_r1),
            (ue_w1 + ov, ve_w1 + ov, ze_r1), (ue_w0, ve_w1 + ov, ze_r0)], 'roof_asphalt', SHING)
    if not lod:
        m.poly([(ue_w1 + ov, ve_w0 - ov, ze_r1 - 0.18), (ue_w1 + ov, ve_w1 + ov, ze_r1 - 0.18),
                (ue_w1 + ov, ve_w1 + ov, ze_r1), (ue_w1 + ov, ve_w0 - ov, ze_r1)], 'wood', TRIM)
        m.poly([(ue_w0, ve_w0 - ov, ze_r0 - 0.16), (ue_w1 + ov, ve_w0 - ov, ze_r1 - 0.16),
                (ue_w1 + ov, ve_w0 - ov, ze_r1), (ue_w0, ve_w0 - ov, ze_r0)], 'wood', TRIM)
        m.poly([(ue_w1 + ov, ve_w1 + ov, ze_r1 - 0.16), (ue_w0, ve_w1 + ov, ze_r0 - 0.16),
                (ue_w0, ve_w1 + ov, ze_r0), (ue_w1 + ov, ve_w1 + ov, ze_r1)], 'wood', TRIM)


def triple_lamp(m, u, v, z0):
    """Black triple-globe Victorian patio lamp post (observed in patio event photos)."""
    m.tube((u, v, z0), (u, v, z0 + 2.35), 0.045, 0.032, 8, 'metal', DK_MTL, False)
    for gx, gy, gz in ((0, 0, 2.55), (-0.18, 0, 2.35), (0.18, 0, 2.35)):
        m.tube((u, v, z0 + 2.28), (u + gx, v + gy, z0 + gz - 0.05), 0.018, n=6, slot='metal', color=DK_MTL, caps=False)
        m.box(u + gx - 0.08, u + gx + 0.08, v + gy - 0.08, v + gy + 0.08,
              z0 + gz - 0.05, z0 + gz + 0.11, 'lit_glass', '#f4e8c1', '')


def iron_railing(m, p0, p1, z0, lod=0, z1=None):
    """Black ornamental wrought-iron patio railing with top ring frieze (level or sloped)."""
    if lod:
        return
    L = math.dist(p0, p1)
    if L < 0.25:
        return
    z1 = z0 if z1 is None else z1
    f = Mesh()
    h = 0.98
    if abs(z1 - z0) < 0.01:
        bx(f, 0, L, -0.025, 0.025, z0 + h - 0.04, z0 + h, DK_MTL, 'metal', '')
        bx(f, 0, L, -0.02, 0.02, z0 + h - 0.20, z0 + h - 0.17, DK_MTL, 'metal', '')
        bx(f, 0, L, -0.02, 0.02, z0 + 0.06, z0 + 0.09, DK_MTL, 'metal', '')
        n_posts = max(2, round(L / 2.2) + 1)
        posts = [L * i / (n_posts - 1) for i in range(n_posts)]
        for x in posts:
            bx(f, x - 0.025, x + 0.025, -0.025, 0.025, z0, z0 + h - 0.04, DK_MTL, 'metal', 'du')
        n_bal = max(2, int(L / 0.22))
        for i in range(1, n_bal):
            x = L * i / n_bal
            if any(abs(x - px) < 0.06 for px in posts):
                continue
            bx(f, x - 0.008, x + 0.008, -0.008, 0.008, z0 + 0.09, z0 + h - 0.20, DK_MTL, 'metal', 'du')
            bx(f, x - 0.032, x + 0.032, -0.010, 0.010, z0 + h - 0.15, z0 + h - 0.06, DK_MTL, 'metal', '')
    else:
        # Sloped ramp handrail
        f.tube((0, 0, z0 + h - 0.02), (L, 0, z1 + h - 0.02), 0.025, n=6, slot='metal', color=DK_MTL)
        f.tube((0, 0, z0 + 0.12), (L, 0, z1 + 0.12), 0.018, n=6, slot='metal', color=DK_MTL)
        n_posts = max(2, round(L / 1.8) + 1)
        for i in range(n_posts):
            t = i / (n_posts - 1)
            x, zz = L * t, z0 + (z1 - z0) * t
            bx(f, x - 0.022, x + 0.022, -0.022, 0.022, zz, zz + h - 0.02, DK_MTL, 'metal', 'du')
    m.add(f, at=(p0[0], p0[1], 0), yaw=math.atan2(p1[1] - p0[1], p1[0] - p0[0]))


def ground_walls_and_site(m, lod):
    """Four ground-floor perimeter walls, raised south paver terrace, ramps, steps, and service yard."""
    z_top = 4.24

    # 1. SOUTH WALL (Edge 0: (U0, V0) -> (U1, V0), L = 39.41 m, x = u - U0)
    s_ops = [win_w(cx, 2.25, 1.08, 3.62, 2, 2, frame=TRIM, depth=0.22, sill=False)
             for cx in (2.4, 5.4, 13.0, 16.0, 21.8, 24.8, 33.2, 36.2)]
    s_doors = [
        dict(x0=8.2, x1=10.3, z0=0.98, z1=3.62, kind='comm', french=True, transom=0.54),
        dict(x0=27.6, x1=29.7, z0=0.98, z1=3.62, kind='comm', french=True, transom=0.54),
    ]
    draw_wall(m, (U0, V0), (U1, V0), FOOT, z_top, CLAP, ops=s_ops, doors=s_doors, lod=lod,
              base_z=0.98, corner_l=True, corner_r=True, pipes=(0.6, 31.2, 38.8),
              sconces=((7.7, 2.65), (10.8, 2.65), (27.1, 2.65), (30.2, 2.65)))

    # 2. EAST WALL (Edge 1: (U1, V0) -> (U1, V1), L = 22.29 m, x = v - V0)
    e_ops = [
        win_w(2.5, 1.50, 1.35, 3.05, 2, 1, frame=TRIM, depth=0.18),
        win_w(5.3, 1.50, 1.35, 3.05, 2, 1, frame=TRIM, depth=0.18),
        win_w(19.5, 1.50, 1.35, 3.05, 2, 1, frame=TRIM, depth=0.18),
    ]
    e_doors = [
        dict(x0=8.6, x1=10.4, z0=0.00, z1=2.15, kind='comm', french=False),
        dict(x0=15.6, x1=16.62, z0=0.00, z1=2.10, kind='single', leaf=DOOR_STL, glazed=False, lamp=True),
    ]
    def east_service_life(f, L):
        # Electric meter bank & disconnect boxes (positive d -> OUTSIDE wall)
        for mx in (12.0, 12.55, 13.1):
            bx(f, mx - 0.18, mx + 0.18, 0, 0.16, 1.05, 1.65, '#cfd2cc', 'metal', 'b')
        # Kitchen exhaust louver & wall hood
        bx(f, 13.7, 14.9, 0, 0.14, 2.55, 3.35, '#868a86', 'metal', 'b')
        # Concrete loading apron + two round ground AC condensers OUTSIDE (y = -d)
        bx(f, 7.8, 11.4, 0.03, 1.65, -0.15, 0.03, CONC, 'concrete', 'd')
        for cx in (17.5, 18.7):
            bx(f, cx - 0.45, cx + 0.45, 0.08, 1.00, -0.15, 0.04, CONC, 'concrete', 'd')
            bx(f, cx - 0.36, cx + 0.36, 0.16, 0.88, 0.041, 0.90, '#747873', 'metal_panel', 'd')
            f.tube((cx, -0.52, 0.90), (cx, -0.52, 0.94), 0.26, n=8, slot='metal', color='#444745')
    draw_wall(m, (U1, V0), (U1, V1), FOOT, z_top, CLAP, ops=e_ops, doors=e_doors, lod=lod,
              base_z=1.15, corner_l=True, corner_r=True, pipes=(0.6, 21.6), extra=east_service_life)

    # 3. NORTH WALL (Edge 2: (U1, V1) -> (U0, V1), L = 39.41 m, x = U1 - u)
    n_ops = [
        win_w(2.8, 1.85, 1.35, 3.25, 2, 1, frame=TRIM, depth=0.18),
        win_w(10.5, 1.85, 1.35, 3.25, 2, 1, frame=TRIM, depth=0.18),
        win_w(14.5, 1.85, 1.35, 3.25, 2, 1, frame=TRIM, depth=0.18),
        win_w(18.5, 1.85, 1.35, 3.25, 2, 1, frame=TRIM, depth=0.18),
        win_w(22.5, 1.85, 1.35, 3.25, 2, 1, frame=TRIM, depth=0.18),
        win_w(32.5, 1.85, 1.35, 3.25, 2, 1, frame=TRIM, depth=0.18),
        win_w(36.0, 1.85, 1.35, 3.25, 2, 1, frame=TRIM, depth=0.18),
    ]
    n_doors = [
        dict(x0=5.8, x1=6.82, z0=0.00, z1=2.10, kind='single', leaf=DOOR_STL, glazed=False, lamp=True),
        dict(x0=26.6, x1=28.5, z0=0.92, z1=3.25, kind='comm', french=False, transom=0.23),
    ]
    draw_wall(m, (U1, V1), (U0, V1), FOOT, z_top, CLAP, ops=n_ops, doors=n_doors, lod=lod,
              base_z=0.92, corner_l=True, corner_r=True, pipes=(0.6, 20.5, 38.8),
              sconces=((26.0, 2.40), (29.1, 2.40)))

    # 4. WEST WALL (Edge 3: (U0, V1) -> (U0, V0), L = 22.29 m, x = V1 - v)
    w_ops = [
        win_w(2.6, 1.85, 1.05, 3.25, 2, 2, frame=TRIM, depth=0.20),
        win_w(5.4, 1.85, 1.05, 3.25, 2, 2, frame=TRIM, depth=0.20),
        win_w(13.6, 1.85, 1.05, 3.25, 2, 2, frame=TRIM, depth=0.20),
        win_w(16.4, 1.85, 1.05, 3.25, 2, 2, frame=TRIM, depth=0.20),
        win_w(19.3, 1.85, 1.05, 3.25, 2, 2, frame=TRIM, depth=0.20),
    ]
    w_doors = [
        dict(x0=8.35, x1=10.65, z0=0.10, z1=3.45, kind='comm', french=False, transom=1.25),
    ]
    def west_entry_trim(f, L):
        for px in (7.65, 11.15):
            bx(f, px, px + 0.22, 0, 0.08, 0.10, 4.16, TRIM, 'wood', 'bd')
        bx(f, 7.60, 11.20, 0, 0.12, 3.55, 4.14, SIGN_BG, 'paint', 'bu')
        bx(f, 7.56, 11.24, 0, 0.14, 3.49, 3.55, TRIM, 'wood', 'b')
        bx(f, 7.56, 11.24, 0, 0.14, 4.14, 4.19, TRIM, 'wood', 'bd')
    draw_wall(m, (U0, V1), (U0, V0), FOOT, 4.35, CLAP, ops=w_ops, doors=w_doors, lod=lod,
              base_z=0.92, corner_l=True, corner_r=True, pipes=(0.6, 21.6),
              sconces=((7.2, 2.35), (11.8, 2.35)), extra=west_entry_trim)
    sign(m, 'HADLEY FARMS', U0 - 0.13, 1.65, 3.90, 0.22, -math.pi / 2, 0.04, 'paint', TRIM, lod=lod)
    sign(m, 'MEETING HOUSE', U0 - 0.13, 1.65, 3.63, 0.18, -math.pi / 2, 0.04, 'paint', TRIM, lod=lod)

    # 5. RAISED SOUTH PAVER TERRACE (u = -19.75..10.80, v = -15.20..-11.22, z = 0.96 m)
    pu0, pu1, pv0, pv1, pz = U0, 10.80, -15.20, V0 - 0.08, 0.96
    m.box(pu0, pu1, pv0, pv1, FOOT, pz, 'stone', PATIO_CURB, 'u')
    m.poly([(pu0, pv0, pz), (pu1, pv0, pz), (pu1, pv1, pz), (pu0, pv1, pz)], 'stone', PATIO_PAV)
    if not lod:
        m.box(pu0 - 0.05, pu1 + 0.05, pv0 - 0.05, pv0, pz - 0.08, pz + 0.02, 'stone', STONE_C, 'db')
        m.box(pu1, pu1 + 0.05, pv0, pv1, pz - 0.08, pz + 0.02, 'stone', STONE_C, 'dl')
        # Wrought-iron railings aligned cleanly with SW ramp landing (-4.2..-2.2)
        iron_railing(m, (pu0 + 0.14, pv0 + 0.08), (-4.2, pv0 + 0.08), pz, lod)
        iron_railing(m, (-2.2, pv0 + 0.08), (pu1 - 0.14, pv0 + 0.08), pz, lod)
        iron_railing(m, (pu1 - 0.08, pv0 + 0.18), (pu1 - 0.08, pv1 - 2.2), pz, lod)
        iron_railing(m, (pu0 + 0.08, pv0 + 0.18), (pu0 + 0.08, pv1 - 2.2), pz, lod)
        # Triple-globe black lamp posts along patio (as seen in gm_17 & gm_18)
        for lu, lv in ((-16.0, pv0 + 0.25), (-8.5, pv0 + 0.25), (3.0, pv0 + 0.25), (pu1 - 0.25, pv0 + 0.25)):
            triple_lamp(m, lu, lv, pz)
        # SW stairs down from patio to west sidewalk
        for i in range(5):
            sz = pz - (i + 1) * 0.18
            sx0 = pu0 - (i + 1) * 0.26
            m.box(sx0, pu0 - i * 0.26 - 0.005, -13.6, -11.4, FOOT, sz, 'concrete', CONC, 'd')
        # SW ramp & landing along south edge (landing u=-4.2..-2.2, sloped ramp u=-2.2..+1.4)
        m.box(-4.2, -2.2, -16.65, pv0 - 0.055, FOOT, pz, 'concrete', CONC, 'd')
        m.poly([(-2.2, -16.65, pz), (1.4, -16.65, 0.06), (1.4, pv0 - 0.055, 0.06), (-2.2, pv0 - 0.055, pz)], 'concrete', CONC)
        m.poly([(-2.2, -16.65, FOOT), (1.4, -16.65, FOOT), (1.4, -16.65, 0.06), (-2.2, -16.65, pz)], 'concrete', PATIO_CURB)
        iron_railing(m, (-4.2, pv0 + 0.02), (-4.2, -16.55), pz, lod)
        iron_railing(m, (-4.12, -16.55), (-2.2, -16.55), pz, lod)
        iron_railing(m, (-2.2, -16.55), (1.4, -16.55), pz, lod, z1=0.06)
        iron_railing(m, (-2.2, pv0 - 0.12), (1.4, pv0 - 0.12), pz, lod, z1=0.06)
        # SE stairs from patio down to lawn
        for i in range(5):
            sz = pz - (i + 1) * 0.18
            sx1 = pu1 + (i + 1) * 0.26
            m.box(pu1 + i * 0.26 + 0.055, sx1, -13.4, -11.4, FOOT, sz, 'concrete', CONC, 'd')

        # 6. WEST SIDEWALK & NORTH SLOPED ENTRANCE RAMP (observed in aerial & scan)
        m.box(U0 - 1.85, U0 - 0.08, V0 - 4.0, V1 + 1.4, -0.15, 0.05, 'concrete', CONC, 'd')
        m.poly([(U0, V1 + 0.08, 0.06), (-9.5, V1 + 0.08, 0.90), (-9.5, V1 + 1.45, 0.90), (U0, V1 + 1.45, 0.06)], 'concrete', CONC)
        m.poly([(-9.5, V1 + 1.45, FOOT), (U0, V1 + 1.45, FOOT), (U0, V1 + 1.45, 0.06), (-9.5, V1 + 1.45, 0.90)], 'concrete', PATIO_CURB)
        m.box(-9.5, -5.6, V1 + 0.08, V1 + 1.45, FOOT, 0.90, 'concrete', CONC, 'd')
        iron_railing(m, (-9.5, V1 + 1.38), (-5.6, V1 + 1.38), 0.90, lod)
        m.box(-5.6, U1 + 0.5, V1 + 0.08, V1 + 1.25, -0.25, 0.02, 'concrete', CONC, 'd')


def draw(m, b, lod, pieces):
    skirt_roof(m, lod)
    upper_monitor_and_wings(m, lod)
    ground_walls_and_site(m, lod)


build = turned(draw)
draw.angle = A
