"""Sam's Outdoor Outfitters on Russell Street (Route 9), Hadley (ma-111501_900033), built 1979.

MEASURED  Footprint ring (17 corners, ~1,059 m2, year 1979, stories 1.5, Commercial) from records/buildings.json;
          spring 2024 USGS laser scan (scan/ma-111501_900033.npz) in building coordinates (u along -43.71 deg,
          v toward NE):
          - Front cross-gable across the south-west/front block (v = -13.75 to -5.70), ridge at v = -9.68, z = 9.05 m,
            26.6 deg slopes; square false-front parapet on the WSW front (u = -15.99, scan ~7.7-8.2 m) with brick
            chimney on the ridge at (-5.90, -9.68) rising to 10.1 m.
          - Enclosed 1-story south shed wing along edge 4 (u = -15.99 to +3.59, v = -16.65 to -13.75), roof
            sloping from z = 4.53 m down to 3.20 m.
          - Projecting SE gable + catslide wing on edge 6 (u = 1.9 to 11.5, v = -15.10 to -11.54), ridge at u = 4.375,
            z = 8.12 m sloping down to 3.13 m at u = 11.5, plus low shed canopy (u = 11.5 to 14.9, z = 3.13 to 3.44 m).
          - West hall gable (u = -17.67 to +4.355, v = -5.70 to +16.95), ridge at u = -5.48, z = 6.51 m, 18.4 deg
            slopes down to z = 2.56 m along the west porch eave (edge 1) and z = 3.25 m on the central breezeway;
            skirt roof (v = -5.70 to -3.80); rear dormer hood (u = 3.8 to 5.4, v = -5.7 to -4.4) and two roof vents.
          - Central flat-roofed breezeway (u = 4.355 to 6.583, v = -4.40 to +11.90) at z = 3.25 m.
          - East wing (u = 6.583 to 23.66, angled NE wall): connector gable (ridge u = 11.73, z = 6.09 m) and rear
            gable (ridge u = 14.65, z = 7.06 m); ground ~+0.20 m on parking-lot sides, sloping to -0.43 m at NE.
FOUND     OSM way 213388925 (https://api.openstreetmap.org/api/0.6/way/213388925/full.json), Commons News
          (https://www.commonsnews.org/issue/876/876Sams_TheEnd), WWLP 22News still
          (https://img.youtube.com/vi/nhte7Rk6vQI/maxresdefault.jpg), and MLS #73505109 exterior photos
          (https://photos.brivity.com/images/60/photo/7/3/5/0/5/1/0/9/0.jpg .. 7.jpg, 24.jpg):
          - Business: Sam's Outdoor Outfitters (2011-June 2026); plain-letter sign "OUTDOOR / SAM'S / OUTFITTERS"
            (dark charcoal outer boards, maroon center panel, white letters) lit by 4 black gooseneck lamps.
          - Real front orientation: main storefront is edge 3 (WSW, u = -15.99), NOT edge 6 or edge 4. Edge 3 has
            the 2-story square false-front parapet (~7.9 m wide) with shallow central gable peak, 4 pairs of white
            corbel brackets, gable louver, paired 6-over-6 upper window under a red-and-white striped dome awning,
            full-width red-and-white striped bullnose storefront awning, dark-framed glazed double entrance doors,
            two multi-pane storefront windows over low fieldstone planter knee-walls, wooden bench, lamp posts, bikes.
          - Covered porch is on edge 1 (NW, 19.06 m): 5-bay porch under the west roof eave (dark charcoal asphalt
            shingles, NOT standing-seam metal), 6 slender white square posts on a raised deck, wall set back ~2.2 m
            with beverage vending machine, bench, two tall 2x2 windows, one shorter window, white arched-glass door,
            and second bench.
          - Wall materials & colours: light cool-grey horizontal vinyl/clapboard siding with white corner boards, rakes,
            fascia, and concrete foundation everywhere (NO red brick base); dark charcoal asphalt shingles on all
            sloped roofs; weathered grey-brown vertical board-and-batten wood siding ONLY on the north gable (edge 0).
          - Sides & back: edge 4 has an enclosed 1-story light-grey wall under the shed roof (fenced kayak rack outside
            SW corner) and 2 upper 1-over-1 windows; edge 5 has 3 electric meter/disconnect boxes and conduit;
            edge 6 has a white flush service door under the low catslide and 2 upper single-hung windows; edge 9 has
            a paired 2nd-floor window and gable vent; edge 0 has 2 single flush service doors, 2 round ground AC
            condensers with piping, gas meter, gable louver, and picnic table; breezeway north wall has 1 grey door,
            wall-pack lamp, and 2 upper vents above; edge 12 has 3 small square upper windows and gable louver.
          - Post-2024 change omitted: 2026 photos show a small white flat-roofed Sprinkler Riser Room garage added in
            the SE notch outside edge 9; spring 2024 lidar and ESRI aerial imagery
            (https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-72.5748,42.3452,-72.5733,42.3463&bboxSR=4326&size=800,800&f=image)
            confirm open asphalt there in 2024, so the model keeps the 2024 scan footprint and massing.
INFERRED  Porch wall setback at u = -15.45 (~2.2 m behind posts at u = -17.52); exact window/door coordinates scaled
          from the photographs; rooftop condenser/duct placement on the flat central breezeway roof (hidden from ground).
MADE UP   Exact HVAC units/duct run on the enclosed breezeway roof and unseen east-connector details (edge 10).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign

NAME = 'agy_west_store'
ID = 'ma-111501_900033'
IDS = [ID]
A = -43.71109433811737

# Materials & colours observed on the real building
CLAP = '#b3b7bb'       # light cool-grey horizontal vinyl/clapboard siding
CLAP2 = '#a4a8ad'
BATT = '#6f6860'       # weathered grey-brown vertical board-and-batten (edge 0)
TRIM = '#ecebe5'       # white corner boards, rakes, fascia, porch posts, window trim
TRIM2 = '#dad8d0'
ASH = '#47494d'        # dark charcoal asphalt shingles
ASH2 = '#505256'
MEMB = '#484a4c'       # flat breezeway membrane
CONC = '#96948d'       # concrete foundation, walks, pads, aprons
DECK_W = '#7b7368'     # porch deck boards
STONE_K = '#7c7469'    # fieldstone planter knee-wall under storefront windows
STONE_C = '#bab6ac'    # stone planter cap
FRAME_DK = '#27292c'   # dark bronze/charcoal storefront doors & gooseneck lamps
GLASS_C = '#283636'    # dark tinted glass
DOOR_WHT = '#e4e3dc'   # white flush/glazed service doors
DOOR_STL = '#8e928f'   # grey steel breezeway door
SIGN_BG = '#222426'    # dark charcoal sign backing
SIGN_RED = '#7d2428'   # maroon center panel
AWN_RED = '#8d292d'    # red awning stripe
AWN_WHT = '#eae7de'    # off-white awning stripe
BRICK = '#894b3c'      # rooftop brick chimney only
UNIT_C = '#8a8d87'
COPP = '#626866'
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


def win_trim(x, w, z0, z1, nv=2, nh=1, frame=TRIM, depth=0.18):
    return W(x, w, z0, z1, bars=(nv - 1, nh), head=None, sill=False, frame=frame, glass=GLASS_C, depth=depth)


def comm_door(f, x, w=1.88, z0=0.22, h=2.10, depth=0.35):
    """Recessed glazed commercial double door (2.10 m leaf height) in dark aluminum frame."""
    zt = z0 + h
    x0, x1 = x - w / 2, x + w / 2
    f.poly([(x0, depth, zt), (x1, depth, zt), (x1, 0, zt), (x0, 0, zt)], 'paint', TRIM2)
    f.poly([(x0, 0, z0), (x1, 0, z0), (x1, depth, z0), (x0, depth, z0)], 'concrete', CONC)
    f.poly([(x0, depth, z0), (x0, depth, zt), (x0, 0, zt), (x0, 0, z0)], 'paint', TRIM2)
    f.poly([(x1, 0, z0), (x1, 0, zt), (x1, depth, zt), (x1, depth, z0)], 'paint', TRIM2)
    f.poly([(x0, depth, z0), (x1, depth, z0), (x1, depth, zt), (x0, depth, zt)], 'glass', GLASS_C)
    d = depth - 0.04
    ix0, ix1, iz0, iz1 = x0 + 0.01, x1 - 0.01, z0 + 0.01, zt - 0.01
    bx(f, ix0, ix0 + 0.06, d - 0.04, d + 0.02, iz0, iz1, FRAME_DK, 'metal', 'b')
    bx(f, ix1 - 0.06, ix1, d - 0.04, d + 0.02, iz0, iz1, FRAME_DK, 'metal', 'b')
    bx(f, ix0 + 0.06, ix1 - 0.06, d - 0.04, d + 0.02, iz1 - 0.06, iz1, FRAME_DK, 'metal', 'b')
    bx(f, x - 0.035, x + 0.035, d - 0.04, d + 0.02, iz0, iz1 - 0.06, FRAME_DK, 'metal', 'b')
    lw = (w - 0.21) / 2
    for s in (-1, 1):
        cx = x + s * (0.035 + lw / 2)
        la, lb = cx - lw / 2, cx + lw / 2
        bx(f, la, la + 0.06, d - 0.06, d - 0.04, iz0, iz1 - 0.06, FRAME_DK, 'metal', 'b')
        bx(f, lb - 0.06, lb, d - 0.06, d - 0.04, iz0, iz1 - 0.06, FRAME_DK, 'metal', 'b')
        bx(f, la + 0.06, lb - 0.06, d - 0.06, d - 0.04, iz0, z0 + 0.22, FRAME_DK, 'metal', 'b')
        bx(f, la + 0.08, lb - 0.08, d - 0.09, d - 0.06, z0 + 0.98, z0 + 1.03, '#c4c7c4', 'metal', 'b')


def porch_door(f, x, z0=0.25, w=1.05, h=2.10):
    """White glazed retail entrance door with arched multi-pane upper light on the west porch."""
    bx(f, x - w / 2 - 0.08, x + w / 2 + 0.08, 0, 0.06, z0, z0 + h + 0.08, TRIM, 'wood', 'bd')
    q(f, x - w / 2 + 0.03, x + w / 2 - 0.03, z0 + 0.02, z0 + h, 0.07, DOOR_WHT, 'paint')
    q(f, x - w * 0.30, x + w * 0.30, z0 + 1.05, z0 + h - 0.14, 0.08, GLASS_C, 'glass')
    bx(f, x - 0.02, x + 0.02, 0.07, 0.10, z0 + 1.05, z0 + h - 0.14, TRIM, 'wood', 'b')
    bx(f, x - w * 0.30, x + w * 0.30, 0.07, 0.10, z0 + 1.48, z0 + 1.52, TRIM, 'wood', 'b')
    hx = x + w * 0.36
    bx(f, hx - 0.02, hx + 0.02, 0.07, 0.13, z0 + 0.92, z0 + 1.06, '#55585a', 'metal', 'b')


def service_door(f, x, z0, w=0.98, h=2.10, leaf_col=DOOR_WHT, lamp_light=True):
    """Single flush service door (2.10 m high) with frame, handle and optional wall-pack light."""
    bx(f, x - w / 2 - 0.05, x + w / 2 + 0.05, 0, 0.05, z0, z0 + h + 0.05, TRIM if leaf_col == DOOR_WHT else FRAME_DK, 'wood', 'bd')
    q(f, x - w / 2 + 0.02, x + w / 2 - 0.02, z0 + 0.02, z0 + h, 0.06, leaf_col, 'paint' if leaf_col == DOOR_WHT else 'metal_panel')
    hx = x + w * 0.35
    bx(f, hx - 0.02, hx + 0.02, 0.06, 0.12, z0 + 0.92, z0 + 1.06, '#6e7270', 'metal', 'b')
    if lamp_light:
        bx(f, x - 0.12, x + 0.12, 0, 0.12, z0 + h + 0.18, z0 + h + 0.36, FRAME_DK, 'metal', 'b')
        bx(f, x - 0.09, x + 0.09, 0.03, 0.11, z0 + h + 0.16, z0 + h + 0.20, '#efe2b0', 'lit_glass', 'u')


def meters(f, x, z0):
    """Three white/grey electrical meter and disconnect boxes with curved conduit (edge 5)."""
    for i, dx in enumerate((-0.52, -0.04, 0.56)):
        w = 0.44 if i < 2 else 0.38
        bx(f, x + dx - w / 2, x + dx + w / 2, 0, 0.16, z0 + 0.88, z0 + 1.48, '#d4d6d1', 'metal', 'b')
        f.tube((x + dx, -0.06, z0 + 1.48), (x + dx, -0.06, z0 + 2.45), 0.028, n=6, slot='metal', color='#7d817e', caps=False)
    f.tube((x - 0.55, -0.07, z0 + 2.45), (x + 0.58, -0.07, z0 + 2.45), 0.030, n=6, slot='metal', color='#7d817e', caps=False)


def ac_condenser_round(m, u, v, z0):
    """Round ground AC condenser unit on concrete pad (edge 0 back wall)."""
    m.box(u - 0.45, u + 0.45, v - 0.45, v + 0.45, z0 - 0.25, z0 + 0.05, 'concrete', CONC, 'd')
    m.tube((u, v, z0 + 0.05), (u, v, z0 + 0.88), 0.36, n=12, slot='metal_panel', color='#5c5e5a')
    m.tube((u, v, z0 + 0.88), (u, v, z0 + 0.91), 0.37, n=12, slot='metal', color='#3b3d3c')


def picnic_table(m, u, v, z0):
    """Weathered wooden picnic table near the north-west back corner."""
    m.box(u - 0.85, u + 0.85, v - 0.38, v + 0.38, z0 + 0.72, z0 + 0.78, 'wood', '#8d7a64', '')
    for s in (-1, 1):
        m.box(u - 0.85, u + 0.85, v + s * 0.55 - 0.14, v + s * 0.55 + 0.14, z0 + 0.43, z0 + 0.48, 'wood', '#8d7a64', '')
        m.box(u + s * 0.55 - 0.03, u + s * 0.55 + 0.03, v - 0.55, v + 0.55, z0, z0 + 0.72, 'metal', FRAME_DK, 'du')


def stoop(f, x, w, z_top=0.15, z_bot=-0.50):
    """Concrete apron/landing reaching down to ground."""
    bx(f, x - w / 2 - 0.25, x + w / 2 + 0.25, 0, 1.10, z_bot, z_top, CONC, 'concrete', 'bd')


def corner_boards(f, L, z0, z1, left=True, right=True):
    if left:
        bx(f, 0.0, 0.14, 0, 0.032, z0, z1, TRIM, 'wood', 'bd')
    if right:
        bx(f, L - 0.14, L, 0, 0.032, z0, z1, TRIM, 'wood', 'bd')


def lamp_post(m, u, v, z0=0.20, h=2.55):
    """Black decorative street/walk lantern post."""
    m.tube((u, v, z0), (u, v, z0 + h), 0.045, 0.035, 8, 'metal', FRAME_DK, False)
    m.box(u - 0.12, u + 0.12, v - 0.12, v + 0.12, z0 + h, z0 + h + 0.34, 'lit_glass', '#efe2b0', '')
    m.box(u - 0.15, u + 0.15, v - 0.15, v + 0.15, z0 + h + 0.34, z0 + h + 0.40, 'metal', FRAME_DK, '')


def gooseneck_lamp(m, u_wall, v, z):
    """Black gooseneck sign lamp projecting -u from edge 3."""
    m.tube((u_wall, v, z), (u_wall - 0.48, v, z + 0.16), 0.020, n=6, slot='metal', color=FRAME_DK, caps=False)
    m.tube((u_wall - 0.48, v, z + 0.16), (u_wall - 0.56, v, z - 0.06), 0.020, 0.14, 8, 'metal', FRAME_DK)


def bullnose_awning(m, u_wall, v0, v1, z0, z1, proj, lod=0, stripe_w=0.16):
    """Red-and-white vertical-striped bullnose awning projecting -u from u_wall."""
    prof = [(0.0, z1), (proj * 0.55, z1 - 0.03), (proj * 0.88, z1 - 0.18), (proj, z0 + 0.28), (proj, z0)]
    if lod:
        for i in range(len(prof) - 1):
            o0, za = prof[i]
            o1, zb = prof[i + 1]
            m.poly([(u_wall - o0, v1, za), (u_wall - o1, v1, zb), (u_wall - o1, v0, zb), (u_wall - o0, v0, za)], 'paint', AWN_RED)
        return
    n = max(4, round(abs(v1 - v0) / stripe_w))
    va, vb = min(v0, v1), max(v0, v1)
    dv = (vb - va) / n
    for k in range(n):
        s0, s1 = va + k * dv, va + (k + 1) * dv
        col = AWN_RED if k % 2 == 0 else AWN_WHT
        for i in range(len(prof) - 1):
            o0, za = prof[i]
            o1, zb = prof[i + 1]
            m.poly([(u_wall - o0, s1, za), (u_wall - o1, s1, zb), (u_wall - o1, s0, zb), (u_wall - o0, s0, za)], 'paint', col)
    for v_end, flip in ((va, True), (vb, False)):
        pts = [(u_wall, v_end, z0)] + [(u_wall - o, v_end, z) for o, z in reversed(prof)]
        if flip:
            pts.reverse()
        m.poly(pts, 'paint', AWN_RED)


def dome_awning(m, u_wall, vc, w, z0, z1, proj, lod=0):
    """Upper window striped dome awning centered at vc on edge 3."""
    bullnose_awning(m, u_wall, vc - w / 2, vc + w / 2, z0, z1, proj, lod=lod, stripe_w=0.16)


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


def sloped_wall(m, p0, p1, z_bot, z_pts, color, slot, lod, ops=(), base_top=0.28, doors=(), extra=None):
    """Wall along p0->p1 from z_bot up to piecewise-linear top z_pts=[(s,z)...], with concrete base & openings."""
    def fn(f, L):
        z_min_top = min(z for _, z in z_pts)
        O = [o for o in ops if o['z1'] < z_min_top - 0.05]
        door_cuts = []
        for d in doors:
            tw = d['w']
            door_cuts.append(dict(x0=d['x'] - tw / 2, x1=d['x'] + tw / 2, z0=d['z0'], z1=d['z0'] + d['h']))
        cuts_ops = list(O) + door_cuts
        if lod:
            pts = [(0, 0, z_bot), (L, 0, z_bot)] + [(s, 0, z) for s, z in reversed(z_pts)]
            f.poly(pts, slot, color)
            if base_top > z_bot:
                q(f, 0, L, z_bot, min(base_top, z_min_top), 0.008, CONC, 'concrete')
            for o in cuts_ops:
                q(f, o['x0'], o['x1'], o['z0'], o['z1'], 0.025,
                  GLASS_C if o in O else (FRAME_DK if any(d.get('comm') for d in doors) else DOOR_WHT),
                  'glass' if o in O else 'paint')
            return
        hole_cuts = list(O) + [dc for d, dc in zip(doors, door_cuts) if d.get('comm')]
        cut_wall_band(f, L, z_bot, z_min_top, color, hole_cuts, slot)
        for o in O:
            opening(f, o, color, slot)
            bx(f, o['x0'] - 0.07, o['x1'] + 0.07, 0, 0.04, o['z0'] - 0.08, o['z0'], TRIM, 'wood', 'b')
            bx(f, o['x0'] - 0.07, o['x1'] + 0.07, 0, 0.04, o['z1'], o['z1'] + 0.08, TRIM, 'wood', 'b')
        if base_top > z_bot:
            t = 0.0
            gaps = sorted((o['x0'], o['x1']) for o in cuts_ops if o['z0'] < base_top + 0.05)
            for a, b in [*gaps, (L, L)]:
                if a - t > 0.04:
                    bx(f, t, a, 0, 0.022, z_bot, min(base_top, z_min_top), CONC, 'concrete', 'bd')
                t = max(t, b)
        for d in doors:
            if d.get('comm'):
                comm_door(f, d['x'], d['w'], d['z0'], d['h'], d.get('depth', 0.35))
            elif d.get('porch_door'):
                porch_door(f, d['x'], d['z0'], d['w'], d['h'])
            else:
                service_door(f, d['x'], d['z0'], d['w'], d['h'],
                             leaf_col=d.get('leaf', DOOR_WHT), lamp_light=d.get('lamp', True))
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


def build_west_porch_and_front(m, lod):
    # --- 1. Edge 1: West Covered Porch (NW face, v = +16.95 down to -2.12, wall set back at u = -15.45) ---
    p_n = (-15.45, 16.95)
    p_s = (-15.45, -2.12)
    z_wall_top = z_west_w(-15.45, 0)  # 3.277 m
    porch_ops = [
        win_trim(5.6, 1.65, 0.72, 2.48, nv=2, nh=1),   # Bay 2 tall window
        win_trim(9.4, 1.65, 0.72, 2.48, nv=2, nh=1),   # Bay 3 tall window
        win_trim(13.2, 1.65, 1.15, 2.28, nv=2, nh=0),  # Bay 4 shorter window
    ]
    porch_doors = [dict(x=15.65, w=1.05, z0=0.24, h=2.10, porch_door=True)]
    def porch_extra(f, L):
        corner_boards(f, L, 0.28, z_wall_top, left=True, right=True)
        bench(f, 3.0, 0.35, 0.24)
        bench(f, 17.5, 0.35, 0.24)
        bx(f, 0.45, 1.40, 0.03, 0.88, 0.24, 2.08, '#232629', 'metal_panel', 'd')
        bx(f, 0.52, 1.33, 0.88, 0.90, 0.45, 1.98, '#8d292d', 'paint', 'b')
    sloped_wall(m, p_n, p_s, FOOT, [(0, z_wall_top), (19.07, z_wall_top)], CLAP, 'clapboard', lod,
                ops=porch_ops, base_top=0.24, doors=porch_doors, extra=porch_extra)

    # Return step from (-15.45, -2.12) to (-15.99, -2.12) facing +v
    m.box(-15.99, -15.45, -2.15, -2.12, FOOT, z_wall_top, 'clapboard', CLAP, 'bl')

    # Raised porch deck (u = -17.67 .. -15.48, v = -2.10 .. +16.93) & concrete sidewalk out front
    m.box(-17.67, -15.48, -2.10, 16.93, FOOT, 0.24, 'wood', DECK_W, 'r')
    m.box(-19.15, -17.67, -2.10, 17.20, FOOT, 0.16, 'concrete', CONC, 'r')
    if not lod:
        for pv in (-2.00, 1.75, 5.55, 9.35, 13.15, 16.75):
            m.box(-17.62, -17.42, pv - 0.10, pv + 0.10, 0.241, 0.40, 'wood', TRIM, 'd')
            m.box(-17.59, -17.45, pv - 0.07, pv + 0.07, 0.40, z_west_w(-17.52, 0) - 0.08, 'wood', TRIM, 'du')
        m.box(-18.12, -17.98, -2.12, 17.30, z_west_w(-18.02, 0) - 0.14, z_west_w(-18.02, 0), 'metal', TRIM, '')
        m.tube((-17.96, 6.2, 0.16), (-17.96, 6.2, z_west_w(-17.96, 0) - 0.14), 0.05, n=6, slot='metal', color=TRIM, caps=False)
        m.tube((-17.96, -2.05, 0.16), (-17.96, -2.05, z_west_w(-17.96, 0) - 0.14), 0.05, n=6, slot='metal', color=TRIM, caps=False)
        lamp_post(m, -18.15, 0.65, 0.16, 2.50)
        def porch_bikes(f, L):
            bikes(f, L - 1.5, 2, 1.2, 0.16)
        face(m, (-17.67, 16.95), (-17.67, -2.12), porch_bikes)

    # --- 2. Edge 3: Main Storefront ("Sam's Outdoor Outfitters", u = -15.99, v = -2.12 .. -16.38) ---
    e3_zpts = [
        (0.0, 3.10),
        (1.68, 3.65),
        (3.62, 4.45),
        (3.63, 8.40),
        (5.96, 8.40),
        (7.56, 9.20),
        (9.16, 8.40),
        (11.53, 8.40),
        (11.54, 4.53),
        (14.26, 3.33),
    ]
    e3_ops = [
        win_trim(3.40, 2.30, 0.62, 2.32, nv=3, nh=1, frame=TRIM),   # Left display window (v ~ -5.52)
        win_trim(12.20, 2.30, 0.62, 2.24, nv=3, nh=1, frame=TRIM),  # Right display window (v ~ -14.32)
    ]
    e3_doors = [dict(x=7.56, w=1.88, z0=0.22, h=2.10, depth=0.35, comm=True)]
    def e3_extra(f, L):
        bx(f, 0.04, L + 0.5, 0.03, 2.20, FOOT, 0.21, CONC, 'concrete', 'bd')
        for kx0, kx1 in ((2.15, 4.65), (10.95, 13.45)):
            bx(f, kx0, kx1, 0.025, 0.36, 0.21, 0.55, STONE_K, 'stone', 'bd')
            bx(f, kx0 - 0.04, kx1 + 0.04, 0.025, 0.40, 0.55, 0.60, STONE_C, 'stone', 'bd')
        # Paired upper 6-over-6 window (centered at s=7.56, z=4.95..6.42, proud of parapet wall)
        wx0, wx1, wz0, wz1 = 6.68, 8.44, 4.95, 6.42
        q(f, wx0, wx1, wz0, wz1, 0.03, GLASS_C, 'glass')
        bx(f, wx0 - 0.06, wx1 + 0.06, 0.01, 0.08, wz0 - 0.07, wz0, TRIM, 'wood', 'b')
        bx(f, wx0 - 0.06, wx1 + 0.06, 0.01, 0.08, wz1, wz1 + 0.07, TRIM, 'wood', 'b')
        bx(f, wx0 - 0.06, wx0, 0.01, 0.08, wz0, wz1, TRIM, 'wood', 'b')
        bx(f, wx1, wx1 + 0.06, 0.01, 0.08, wz0, wz1, TRIM, 'wood', 'b')
        bx(f, 7.53, 7.59, 0.01, 0.08, wz0, wz1, TRIM, 'wood', 'b')
        for dx in (-0.44, 0.44):
            bx(f, 7.56 + dx - 0.015, 7.56 + dx + 0.015, 0.032, 0.065, wz0, wz1, TRIM, 'wood', 'b')
        bx(f, wx0, wx1, 0.032, 0.065, 5.67, 5.71, TRIM, 'wood', 'b')
        for px in (3.68, 11.42):
            bx(f, px - 0.08, px + 0.08, 0.01, 0.08, 3.35, 8.27, TRIM, 'wood', 'b')
        for cx in (3.92, 5.84, 9.28, 11.20):
            bx(f, cx - 0.10, cx + 0.10, 0.01, 0.14, 7.82, 8.27, TRIM, 'wood', 'b')
        bx(f, 3.55, 6.02, 0.01, 0.24, 8.28, 8.46, TRIM, 'wood', 'b')
        bx(f, 9.10, 11.62, 0.01, 0.24, 8.28, 8.46, TRIM, 'wood', 'b')
        louvre(f, 7.56, 0.42, 8.52, 8.92)
        bench(f, 5.45, 0.32, 0.22)
    sloped_wall(m, (-15.99, -2.12), (-15.99, -16.38), FOOT, e3_zpts, CLAP, 'clapboard', lod,
                ops=e3_ops, base_top=0.22, doors=e3_doors, extra=e3_extra)

    if not lod:
        m.box(-15.99, -15.73, -13.77, -5.75, 4.50, 8.40, 'clapboard', CLAP, 'ld')
        m.poly([(-15.73, -11.28, 8.40), (-15.73, -8.08, 8.40), (-15.73, -9.68, 9.20)], 'clapboard', CLAP)
        m.poly([(-15.99, -11.28, 8.40), (-15.73, -11.28, 8.40), (-15.73, -9.68, 9.20), (-15.99, -9.68, 9.20)], 'wood', TRIM)
        m.poly([(-15.99, -9.68, 9.20), (-15.73, -9.68, 9.20), (-15.73, -8.08, 8.40), (-15.99, -8.08, 8.40)], 'wood', TRIM)
        m.poly([(-16.23, -11.35, 8.42), (-15.99, -11.35, 8.42), (-15.99, -9.68, 9.26), (-16.23, -9.68, 9.26)], 'wood', TRIM)
        m.poly([(-16.23, -9.68, 9.26), (-15.99, -9.68, 9.26), (-15.99, -8.01, 8.42), (-16.23, -8.01, 8.42)], 'wood', TRIM)
        lamp_post(m, -17.35, -3.55, 0.22, 2.50)
        lamp_post(m, -17.35, -12.75, 0.22, 2.50)
        for lv in (-11.75, -10.55, -8.80, -7.60):
            gooseneck_lamp(m, -15.99, lv, 4.58)

    # Storefront sign ("OUTDOOR  SAM'S  OUTFITTERS") + striped bullnose & dome awnings
    m.box(-16.05, -15.99, -13.02, -6.34, 3.66, 4.38, 'wood', TRIM, 'b')
    m.box(-16.07, -16.04, -12.96, -6.40, 3.71, 4.33, 'paint', SIGN_BG, 'b')
    m.box(-16.09, -16.06, -10.55, -8.81, 3.64, 4.40, 'paint', SIGN_RED, 'b')
    sign(m, 'OUTDOOR', -16.07, -7.60, 3.88, 0.25, yaw=-math.pi / 2, depth=0.03, slot='paint', color=AWN_WHT, style='serif', lod=lod)
    sign(m, "SAM'S", -16.09, -9.68, 3.83, 0.38, yaw=-math.pi / 2, depth=0.03, slot='paint', color=AWN_WHT, style='serif', lod=lod)
    sign(m, 'OUTFITTERS', -16.07, -11.76, 3.89, 0.22, yaw=-math.pi / 2, depth=0.03, slot='paint', color=AWN_WHT, style='serif', lod=lod)

    bullnose_awning(m, -15.99, -13.00, -3.55, 2.42, 3.30, 0.96, lod=lod)
    bullnose_awning(m, -15.99, -15.70, -13.00, 2.24, 3.12, 1.02, lod=lod)
    dome_awning(m, -15.99, -9.68, 2.25, 6.52, 7.26, 0.80, lod=lod)


def build_south_and_east(m, lod):
    # --- 3. Edge 4: South Enclosed 1-story Shed Wall (v = -16.38, u = -15.99 .. +3.59) ---
    sloped_wall(m, (-15.99, -16.38), (3.59, -16.38), FOOT, [(0, 3.33), (19.58, 3.33)], CLAP, 'clapboard', lod,
                base_top=0.22,
                extra=lambda f, L: corner_boards(f, L, 0.22, 3.30))

    if not lod:
        for ku in (-15.6, -13.0, -10.4, -7.8):
            m.tube((ku, -18.35, 0.0), (ku, -18.35, 2.08), 0.03, n=6, slot='metal', color=FRAME_DK, caps=False)
        for ku in (-15.6, -7.8):
            m.tube((ku, -16.48, 0.0), (ku, -16.48, 2.08), 0.03, n=6, slot='metal', color=FRAME_DK, caps=False)
        m.box(-15.62, -7.78, -18.38, -18.32, 2.08, 2.15, 'metal', FRAME_DK, '')
        m.box(-15.62, -7.78, -18.38, -18.32, 0.08, 0.14, 'metal', FRAME_DK, '')
        for ku in (-15.6, -7.8):
            m.box(ku - 0.03, ku + 0.03, -18.32, -16.45, 2.08, 2.15, 'metal', FRAME_DK, '')
        kayak_cols = ('#d44a2a', '#e09a26', '#2b7ea1', '#3b8c52', '#c73a32', '#d97324', '#2e689c', '#d8a62a')
        for idx, ku in enumerate((-15.0, -14.1, -13.2, -12.3, -11.4, -10.5, -9.6, -8.7)):
            m.tube((ku, -17.95, 0.10), (ku, -17.85, 2.55), 0.24, 0.10, 8, 'paint', kayak_cols[idx % len(kayak_cols)])

    sloped_wall(m, (-15.99, -13.75), (3.59, -13.75), 4.40, [(0, 7.02), (19.58, 7.02)], CLAP, 'clapboard', lod,
                ops=[win_trim(9.7, 0.90, 5.05, 6.45, nv=1, nh=1), win_trim(16.4, 0.90, 5.05, 6.45, nv=1, nh=1)],
                base_top=0,
                extra=lambda f, L: corner_boards(f, L, 4.40, 6.95, left=True, right=False))

    # --- 4. Edge 5: Step wall at u = +3.59 (v = -16.38 .. -14.07) with electric meters ---
    sloped_wall(m, (3.59, -16.38), (3.59, -14.07), FOOT, [(0, 3.33), (2.31, 4.39)], CLAP, 'clapboard', lod,
                base_top=0.22,
                extra=lambda f, L: (meters(f, 1.15, 0.20), corner_boards(f, L, 0.22, 3.33, left=True, right=False)))
    m.box(3.59, 3.63, -14.07, -13.75, 4.35, 7.02, 'clapboard', CLAP, 'fl')

    # --- 5. Edge 6: SE Catslide & Service Wall (v = -14.07, u = +3.59 .. +14.90) ---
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
        win_trim(6.05, 0.92, 5.05, 6.48, nv=1, nh=1),
        win_trim(9.55, 0.92, 5.05, 6.48, nv=1, nh=1),
    ]
    e6_doors = [dict(x=8.45, w=0.98, z0=0.18, h=2.10, leaf=DOOR_WHT, lamp=False)]
    sloped_wall(m, (3.59, -14.07), (14.90, -14.07), FOOT, e6_zpts, CLAP, 'clapboard', lod,
                ops=e6_ops, base_top=0.20, doors=e6_doors,
                extra=lambda f, L: (stoop(f, 8.45, 1.2, 0.18, -0.40),
                                    corner_boards(f, L, 0.20, 6.75, left=True, right=True),
                                    downpipe(f, L - 0.16, 3.40)))

    # --- 6. Edge 7 & Edge 8 (SE return of front gable) ---
    sloped_wall(m, (14.90, -14.07), (14.91, -11.78), FOOT, [(0, 6.86), (2.29, 8.00)], CLAP, 'clapboard', lod,
                base_top=0.20,
                extra=lambda f, L: (corner_boards(f, L, 0.20, 6.86), downpipe(f, 0.18, 6.70)))
    sloped_wall(m, (14.91, -11.78), (18.10, -11.77), FOOT, [(0, 8.00), (3.19, 8.00)], CLAP, 'clapboard', lod,
                base_top=0.20,
                extra=lambda f, L: corner_boards(f, L, 0.20, 7.90))

    # --- 7. Edge 9: East Gable End of Front Cross-Gable (u = 18.10, v = -11.77 .. -1.85) ---
    sloped_wall(m, (18.10, -11.77), (18.10, -1.85), FOOT,
                [(0.0, 8.00), (2.09, 9.05), (6.07, 7.05), (6.08, 3.96), (9.92, 3.96)],
                CLAP, 'clapboard', lod,
                ops=[win_trim(1.65, 0.80, 5.20, 6.45, nv=2, nh=1), win_trim(2.53, 0.80, 5.20, 6.45, nv=2, nh=1)],
                base_top=0.22,
                extra=lambda f, L: (louvre(f, 2.09, 0.45, 7.65, 8.25),
                                    corner_boards(f, L, 0.22, 7.90, left=True, right=False),
                                    downpipe(f, 9.75, 3.96)))


def build_back_and_east_wing(m, lod):
    # --- 8. Edge 0: North Weathered Board-and-Batten Gable (v = +16.95, u = +4.355 .. -15.45) ---
    sloped_wall(m, (4.355, 16.95), (-15.45, 16.95), FOOT, [(0, 3.24), (9.836, 6.51), (19.805, 3.28)],
                BATT, 'board_batten', lod,
                base_top=0.20,
                doors=[dict(x=4.65, w=0.98, z0=0.08, h=2.10, leaf=DOOR_WHT, lamp=False),
                       dict(x=15.80, w=0.98, z0=0.16, h=2.10, leaf=DOOR_WHT, lamp=True)],
                extra=lambda f, L: (
                    stoop(f, 4.65, 1.1, 0.08, -0.40), stoop(f, 15.80, 1.1, 0.16, -0.40),
                    louvre(f, 9.84, 0.55, 4.85, 5.65),
                    bx(f, 7.0, 16.0, 0.0, 0.06, 2.38, 2.44, '#5a5650', 'metal', 'b'),
                    bx(f, 13.8, 14.3, 0.0, 0.18, 0.65, 1.25, '#8b8e8b', 'metal', 'b'),
                    corner_boards(f, L, 0.20, 3.20),
                    downpipe(f, 0.20, 3.24)
                ))
    if not lod:
        ac_condenser_round(m, -3.2, 17.55, 0.05)
        ac_condenser_round(m, -7.8, 17.55, 0.10)
        picnic_table(m, -14.2, 18.2, 0.16)

    # --- 9. Central Breezeway North Wall (u = 4.355 .. 6.583, v = 11.90) ---
    sloped_wall(m, (6.583, 11.90), (4.355, 11.90), FOOT, [(0, 3.25), (2.23, 3.25)], CLAP, 'clapboard', lod,
                base_top=0.15,
                doors=[dict(x=1.11, w=0.98, z0=0.04, h=2.10, leaf=DOOR_STL, lamp=True)],
                extra=lambda f, L: stoop(f, 1.11, 1.05, 0.04, -0.50))

    # --- 10. Rear wall of Front Cross-Gable above west/east wings (v = -5.70, facing +v) ---
    m.poly([(18.10, -5.70, 3.96), (11.73, -5.70, 6.09), (6.583, -5.70, 4.38), (6.583, -5.70, 7.06), (18.10, -5.70, 7.06)], 'clapboard', CLAP)
    m.poly([(6.583, -5.70, 3.25), (4.355, -5.70, 3.25), (4.355, -5.70, 7.06), (6.583, -5.70, 7.06)], 'clapboard', CLAP)
    m.poly([(4.355, -5.70, 3.25), (0.72, -5.70, 4.45), (-5.48, -5.70, 6.51), (-11.83, -5.70, 4.45), (-15.99, -5.70, 3.70),
            (-15.99, -5.70, 7.06), (4.355, -5.70, 7.06)], 'clapboard', CLAP)
    if not lod:
        for lu in (4.95, 5.95):
            m.box(lu - 0.32, lu + 0.32, -5.70, -5.64, 5.10, 5.75, 'paint', TRIM, 'b')

    # Alley rear dormer hood on Front Gable north slope (u = 3.8..5.4, v = -5.7..-4.4)
    sloped_wall(m, (5.40, -4.40), (3.80, -4.40), 3.25, [(0, 6.25), (1.60, 6.25)], CLAP, 'clapboard', lod,
                base_top=0,
                extra=lambda f, L: (louvre(f, 0.80, 0.85, 5.15, 5.85), corner_boards(f, L, 3.25, 6.20)))
    m.poly([(3.8, -5.7, 3.43), (3.8, -4.4, 3.43), (3.8, -4.4, 6.25), (3.8, -5.7, 6.88)], 'clapboard', CLAP)
    m.poly([(5.4, -4.4, 3.25), (5.4, -5.7, 3.25), (5.4, -5.7, 6.88), (5.4, -4.4, 6.25)], 'clapboard', CLAP)

    # --- 11. East Wing Walls ---
    sloped_wall(m, (6.583, 11.90), (6.583, -2.62), 3.25, [(0, 4.38), (14.51, 4.38)], CLAP, 'clapboard', lod, base_top=0)
    sloped_wall(m, (10.672, 11.904), (6.583, 11.897), FOOT, [(0, z_east_w(10.672, 11.90)), (4.09, z_east_w(6.583, 11.90))],
                CLAP, 'clapboard', lod, base_top=0.10, extra=lambda f, L: downpipe(f, 3.90, 4.38))
    L12 = math.dist((23.658, 5.310), (10.672, 11.904))
    sr12 = L12 * (23.658 - U_EAST_R) / (23.658 - 10.672)
    sloped_wall(m, (23.658, 5.310), (10.672, 11.904), FOOT,
                [(0, z_east_e(23.658, 5.31)), (sr12, z_east_e(U_EAST_R, 0)), (L12, z_east_w(10.672, 11.90))],
                CLAP, 'clapboard', lod,
                ops=[win_trim(x, 0.85, 2.25, 3.05, nv=2, nh=1) for x in (3.3, 6.6, 9.9)],
                base_top=0.05,
                extra=lambda f, L: (louvre(f, sr12, 0.48, 5.80, 6.45),
                                    corner_boards(f, L, 0.05, 4.00), downpipe(f, 0.25, 4.07)))
    sloped_wall(m, (23.659, -1.855), (23.658, 5.310), FOOT, [(0, 4.07), (7.165, 4.07)], CLAP, 'clapboard', lod,
                base_top=0.05,
                extra=lambda f, L: (corner_boards(f, L, 0.05, 4.00), downpipe(f, 0.22, 4.07)))
    sloped_wall(m, (18.107, -1.850), (23.659, -1.855), FOOT, [(0, 5.88), (5.552, 4.07)], CLAP, 'clapboard', lod,
                base_top=0.10)
    m.poly([(11.727, -2.20, 6.091), (14.645, -2.20, 7.060), (14.645, -2.20, 5.115)], 'clapboard', CLAP)
    m.poly([(14.645, -2.20, 5.115), (14.645, -2.20, 7.060), (18.105, -2.20, 5.913), (18.105, -2.20, 3.959)], 'clapboard', CLAP)


def build_roofs(m, lod):
    # 1. West Rear Hall & Porch Gable (porch overhang u = -18.02 stops at v = -2.12; -16.15 for v = -5.70..-2.12)
    roof_slab(m, [(-18.02, -2.12), (U_WEST_R, -2.12), (U_WEST_R, 17.30), (-18.02, 17.30)],
              z_west_w, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(0, 2, 3))
    roof_slab(m, [(-16.15, -5.70), (U_WEST_R, -5.70), (U_WEST_R, -2.12), (-16.15, -2.12)],
              z_west_w, 'roof_asphalt', ASH2, 0.16, lod, fascia_edges=(3,))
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

    # 4. Front Cross-Gable (stopped at u = -15.75 behind the WSW false-front parapet)
    V_EAVE = -14.42
    roof_slab(m, [(-15.75, V_FG_R), (18.42, V_FG_R), (18.42, -5.70), (-15.75, -5.70)],
              z_fg_n, 'roof_asphalt', ASH, 0.18, lod, fascia_edges=(1,))
    roof_slab(m, [(3.80, -5.70), (5.40, -5.70), (5.40, -4.40), (3.80, -4.40)],
              z_fg_n, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(2,))
    U_VL = 1.893
    U_VR = 6.432
    V_APEX = -11.540
    roof_slab(m, [(-15.75, V_EAVE), (U_VL, V_EAVE), (U_FE_R, V_APEX), (U_FE_R, V_FG_R), (-15.75, V_FG_R)],
              z_fg_s, 'roof_asphalt', ASH, 0.18, lod, fascia_edges=(0,))
    roof_slab(m, [(U_VR, V_EAVE), (18.42, V_EAVE), (18.42, V_FG_R), (U_FE_R, V_FG_R), (U_FE_R, V_APEX)],
              z_fg_s, 'roof_asphalt', ASH, 0.18, lod, fascia_edges=(0, 1))

    # 5. SE Projecting Gable + Catslide Roof (asphalt shingles)
    roof_slab(m, [(1.50, -15.10), (U_FE_R, -15.10), (U_FE_R, V_APEX), (U_VL, V_EAVE)],
              z_fe_w, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 3))
    roof_slab(m, [(U_FE_R, -15.10), (11.50, -15.10), (11.50, -14.07), (U_VR, V_EAVE), (U_FE_R, V_APEX)],
              z_fe_e, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 1))
    m.poly([(U_VL, -15.02, 6.68), (U_VR, -15.02, 6.68), (U_FE_R, -15.02, 8.12)], 'clapboard', CLAP)
    if not lod:
        m.poly([(U_VL, -14.07, 6.68), (U_VR, -14.07, 6.68), (U_VR, -15.02, 6.68), (U_VL, -15.02, 6.68)], 'wood', TRIM)

    # 6. South 1-Story Shed Roof along Edge 4 (asphalt shingles)
    roof_slab(m, [(-16.15, -16.65), (3.65, -16.65), (3.65, -13.75), (-16.15, -13.75)],
              z_porch, 'roof_asphalt', ASH, 0.16, lod, fascia_edges=(0, 1, 3))

    # 7. Low Shed Roof over SE Catslide End (asphalt shingles)
    roof_slab(m, [(11.50, -15.10), (14.90, -15.10), (14.90, -14.07), (11.50, -14.07)],
              lambda u, v: 3.13 + 0.30 * (v + 15.10), 'roof_asphalt', ASH, 0.14, lod, fascia_edges=(0, 1, 3))


def build_roofscape(m, lod):
    # Brick chimney on Front Cross-Gable ridge at (u = -5.90, v = -9.68), rising to z = 10.10 m
    m.box(-6.35, -5.45, -10.10, -9.26, 8.75, 10.10, 'brick', BRICK, 'd')
    if not lod:
        m.box(-6.43, -5.37, -10.18, -9.18, 9.78, 9.96, 'stone', STONE_C, '')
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
        m.box(5.28, 5.66, 2.55, 6.85, 3.35, 3.68, 'metal', '#b4b8b4', '')
        m.box(5.05, 5.90, 9.55, 10.45, 3.25, 3.60, 'metal', '#7e8380', 'd')
        m.box(4.98, 5.97, 9.48, 10.52, 3.60, 3.68, 'metal', '#9ea29e', 'd')
        for u, v, z0 in ((5.47, 11.2, 3.25), (-8.5, 4.0, z_west_w(-8.5, 4.0)), (12.5, 3.0, z_east_w(12.5, 3.0))):
            m.tube((u, v, z0 - 0.05), (u, v, z0 + 0.55), 0.08, n=8, slot='metal', color=COPP)
            m.tube((u, v, z0 + 0.55), (u, v, z0 + 0.65), 0.14, n=8, slot='metal', color='#7e8380')


def draw(m, b, lod, pieces):
    build_west_porch_and_front(m, lod)
    build_south_and_east(m, lod)
    build_back_and_east_wing(m, lod)
    build_roofs(m, lod)
    build_roofscape(m, lod)


draw.angle = A
build = turned(draw)
