"""Offset gables for toa-9787. Load with town/geo/lib/landmark.py.

MEASURED outer ring, stair footprint, five roof fits and chimney top.
FOUND     Main roof and southern wing visible in MassGIS 2023 aerial.
INFERRED  Ridge locations and the roof continuation over the small bay.
MADE UP   Cladding, chimney section, openings, colours and stair finish.
LOOKS UNPROVEN.
"""

from functools import lru_cache
from math import atan2, hypot
from pathlib import Path

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import triangulate

from kit import G, module
from mesh import Mesh


NAME = "Offset double gable with south stair"
IDS = ["toa-9787"]

WALL = "#b5b1a5"
ROOF = "#514f4c"
END_ROOF = "#595753"


@lru_cache(maxsize=None)
def near_piece(name):
    part = Mesh(name)
    module(str(Path(G) / "kit" / (name + ".py"))).lod0(part)
    return part


def build(b, lod, m, pieces):
    if b["id"] not in IDS or b.get("protected"):
        raise ValueError("Unexpected or protected record")
    fit = b["roof"]
    main, wing, east, south, link = fit["parts"]
    dx, dy = main["axis"]
    length = hypot(dx, dy)
    dx, dy = dx / length, dy / length

    # u increases across the gables to the east, v along their ridges north.
    def uv(x, y):
        return dy * x - dx * y, dx * x + dy * y

    def xyz(u, v, z):
        return dy * u + dx * v, -dx * u + dy * v, z

    def bounds(part):
        return Polygon([uv(*p) for p in part["ring"]]).bounds

    footprint = Polygon([uv(*p) for p in b["ring"]])
    west, bottom, right, top = footprint.bounds
    mw, join, me, _ = bounds(main)
    ww, end, we, _ = bounds(wing)
    _, _, ee, _ = bounds(east)
    _, sv, _, _ = bounds(south)
    _, _, le, _ = bounds(link)
    mr = (mw + me) / 2
    wr = (ww + we) / 2

    def plane(u, v):
        # Carry the main gable over the shallow, angled bay in the ring.
        if (v >= join and u >= mw) or (v < join and u >= le):
            if u > me:
                return east
            return main
        if v < end:
            return south
        if u > we and v < join:
            return link
        return wing

    def height(part, u, v):
        if part is main:
            t = 1 - abs(u - mr) / (me - mr)
        elif part is wing:
            t = 1 - abs(u - wr) / (we - wr)
        elif part is east:
            t = (ee - u) / (ee - me)
        elif part is link:
            t = (le - u) / (le - we)
        else:
            t = (v - sv) / (end - sv)
        return part["eave"] + t * (part["ridge"] - part["eave"])

    # Cut the measured wall footprint at every change of roof plane. Use the
    # same cut lines on adjacent patches so exposed step walls meet exactly.
    us = sorted({west - 1, mw, me, mr, wr, we, le, right + 1})
    vs = sorted({bottom - 1, end, join, top + 1})
    for u0, u1 in zip(us, us[1:]):
        for v0, v1 in zip(vs, vs[1:]):
            part = plane((u0 + u1) / 2, (v0 + v1) / 2)
            cut = footprint.intersection(box(u0, v0, u1, v1))
            for patch in getattr(cut, "geoms", (cut,)):
                if patch.geom_type != "Polygon" or patch.area < 1e-8:
                    continue
                patch = orient(patch, sign=1)
                for tri in triangulate(patch):
                    if not patch.covers(tri):
                        continue
                    corners = list(orient(tri, sign=1).exterior.coords)[:3]
                    m.poly([xyz(u, v, height(part, u, v)) for u, v in corners],
                           "roof_asphalt", END_ROOF if part is south else ROOF)

                coords = list(patch.exterior.coords)
                for a, c in zip(coords, coords[1:]):
                    du, dv = c[0] - a[0], c[1] - a[1]
                    span = hypot(du, dv)
                    if span < 1e-7:
                        continue
                    u = (a[0] + c[0]) / 2 + dv / span * 1e-6
                    v = (a[1] + c[1]) / 2 - du / span * 1e-6
                    other = plane(u, v) if footprint.contains(Point(u, v)) else None
                    if other is part:
                        continue

                    def lower(p):
                        return -1.15 if other is None else height(other, *p)

                    # Draw only the exposed part where two roof levels meet.
                    za, zc = height(part, *a), height(part, *c)
                    la, lc = lower(a), lower(c)
                    da, dc = za - la, zc - lc
                    if max(da, dc) < 1e-6:
                        continue
                    if min(da, dc) <= 0:
                        t = da / (da - dc)
                        cross = xyz(a[0] + t * du, a[1] + t * dv,
                                    za + t * (zc - za))
                        face = ([xyz(*a, la), cross, xyz(*a, za)] if da > 0
                                else [cross, xyz(*c, lc), xyz(*c, zc)])
                    else:
                        face = [xyz(*a, la), xyz(*c, lc),
                                xyz(*c, zc), xyz(*a, za)]
                    m.poly(face, "clapboard", WALL)
                    if not lod and other is None:
                        ou, ov = dv / span, -du / span
                        def band(ha, hc, width, depth, slot, colour):
                            left = a[0] + ou*depth, a[1] + ov*depth
                            right = c[0] + ou*depth, c[1] + ov*depth
                            m.poly([xyz(*left, ha-width), xyz(*right, hc-width),
                                    xyz(*right, hc), xyz(*left, ha)], slot, colour)
                            m.poly([xyz(*a, ha), xyz(*left, ha),
                                    xyz(*right, hc), xyz(*c, hc)], slot, colour)
                        band(za, zc, .2, .07, "paint", "trim")
                        band(.46, .46, 1.61, .018, "stone", "#86837d")

    cx, cy, cap = fit["chimney"]
    cu, cv = uv(cx, cy)
    base = height(main, cu, cv) - 0.65
    m.box(cx - .30, cx + .30, cy - .40, cy + .40, base, cap - .12,
          "brick", "#766356", skip="du")
    m.box(cx - .34, cx + .34, cy - .44, cy + .44, cap - .12, cap,
          "stone", "#78746d", skip="d")

    ring = b["ring"]

    def mount(edge, fraction, z, name, offset=.015, scale=(1, 1, 1)):
        a, c = ring[edge], ring[(edge + 1) % len(ring)]
        vx, vy = c[0] - a[0], c[1] - a[1]
        span = hypot(vx, vy)
        tx, ty = vx / span, vy / span
        x = a[0] + fraction * vx + offset * ty
        y = a[1] + fraction * vy - offset * tx
        if lod == 0:
            m.add(near_piece(name), (x, y, z), atan2(vy, vx), scale)
        elif name != "steps_wood_3":
            door = name == "door_panel"
            w, h = (.91, 2.05) if door else (.92, 1.42)
            w, h = w * scale[0] / 2, h * scale[2]
            m.poly([(x - w*tx, y - w*ty, z), (x + w*tx, y + w*ty, z),
                    (x + w*tx, y + w*ty, z+h), (x - w*tx, y - w*ty, z+h)],
                   "paint" if door else "glass", "#665e52" if door else "#394145")

    # Project the recorded stair footprint onto its adjoining south wall.
    stair = Polygon(b["stairs"][0])
    a, c = ring[1], ring[2]
    vx, vy = c[0] - a[0], c[1] - a[1]
    span = hypot(vx, vy)
    entry = ((stair.centroid.x - a[0]) * vx +
             (stair.centroid.y - a[1]) * vy) / span**2
    projections = [((x-a[0])*vx/span + (y-a[1])*vy/span,
                    (x-a[0])*vy/span - (y-a[1])*vx/span)
                   for x, y in stair.exterior.coords]
    along, out = zip(*projections)
    depth = max(out) - min(out)
    mount(1, entry, .58, "door_panel")
    mount(1, entry, 0, "steps_wood_3", offset=depth/2,
          scale=((max(along)-min(along))/1.30, depth/.84, 1))

    mount(0, .52, 1.03, "win_dh_1x1")
    # Inferred sash bays. The low east shed takes one row, while the main
    # north and west walls and long wing can accommodate two.
    for edge, bays, sills in (
        (1, (.61,), (1.03, 3.67)),
        (2, (.25, .69), (1.02, 3.75)),
        (4, (.49,), (1.07, 3.70)),
        (6, (.50,), (1.02, 4.0)),
        (7, (.50,), (1.02, 4.0)),
        (10, (.19, .51, .82), (.99,)),
        (13, (.22, .52, .81), (1.05, 4.01)),
        (14, (.27, .70), (1.08, 3.98)),
        (15, (.39,), (1.05, 3.76)),
        (16, (.19, .48, .79), (1.02, 3.77)),
    ):
        for bay in bays:
            for sill in sills:
                mount(edge, bay, sill, "win_dh_1x1")
