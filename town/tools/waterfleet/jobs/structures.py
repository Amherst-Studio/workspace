"""Amherst prototype superstructures, in Unity metres.

Only the spatial job's ready decision verifies the carried way, bearing and
span. MassDOT length_raw, year and category are never dimensional inputs.
For the indexed snapshot, check the tangent and project onto src/map.json
(© OpenStreetMap contributors, ODbL 1.0, https://osm.org/copyright).
Interpolate pavement from src/street-widths.json (town survey / MassDOT).
The optional atlas roads array supports self-contained extracts.

Optional reviewed record fields: deck_y (game datum), deck_width_m (overall),
clear_height_m (soffit to foundation), skew_deg (opening toward increasing
road station on the right), pier_stations_m (signed from centre). No assumed
midstream piers. Otherwise use local six-metre survey heights near the road,
a level grade, perpendicular opening and schematic structural proportions.
These are layout estimates, never invert, hydraulic or load ratings. Every
part requires review. Replace road surface and cut fill/collision only after
checking approaches, portals, water levels and existing custom geometry.
No terrain modification or automatic collider generation here.
"""

import json
import math
from collections import Counter
from pathlib import Path

_SRC = Path(__file__).resolve().parents[4] / "src"
_BASE = "16f87f2971d00b583bc0b93f4c53fcbbf2f99711"
_FORMS = ("girder", "slab", "truss", "culvert")


def _number(value, low, high):
    return type(value) in (float, int) and low <= value <= high


def _pair(value):
    return (isinstance(value, (list, tuple)) and len(value) == 2
            and all(_number(v, -100000, 100000) for v in value))


def _sources(atlas):
    if "roads" in atlas or atlas.get("base") != _BASE:
        return atlas.get("roads"), {}
    try:
        roads = json.loads((_SRC / "map.json").read_text(encoding="utf8"))["roads"]
    except FileNotFoundError:
        return None, {}
    try:
        rows = json.loads((_SRC / "street-widths.json").read_text(encoding="utf8"))
    except FileNotFoundError:
        return roads, {}
    return roads, {i: samples for i, _, _, samples in rows["streets"]}


def _project(x, south, dx, ds, coords, samples):
    """Nearest segment, with angular tie break at a vertex."""
    if len(coords) % 2 or not all(_number(v, -100000, 100000) for v in coords):
        return None
    best = None
    for j in range(0, len(coords) - 2, 2):
        a, b, c, d = coords[j:j+4]
        u, v = c - a, d - b
        length = math.hypot(u, v)
        if length < .01:
            continue
        t = max(0., min(1., ((x-a)*u + (south-b)*v) / length**2))
        px, ps = a + u*t, b + v*t
        fit = abs(u*dx + v*ds) / length
        key = (math.hypot(px-x, ps-south), -fit)
        if best is None or key < best[0]:
            width = None
            if len(samples)*2 == len(coords):
                w0, w1 = samples[j//2:j//2+2]
                if all(_number(w, 1, 35) for w in (w0, w1)):
                    width = w0 + t*(w1-w0)
            best = key, px, ps, width
    if best and best[0][0] <= 10 and -best[0][1] >= math.cos(math.radians(20)):
        return best[1:]


def _grade(streams, x, south, dx, ds, span):
    # Reconstruct all five survey positions. Prefer the upper road envelope
    # near the axis over a potentially submerged centre-channel sample.
    nearby = []
    for line in streams:
        rows = line.get("survey", [])
        for i, row in enumerate(rows):
            if len(row) != 7 or not _pair(row[:2]):
                continue
            a, b = rows[max(0, i-1)][:2], rows[min(len(rows)-1, i+1)][:2]
            if not (_pair(a) and _pair(b)):
                continue
            u, v = b[0]-a[0], b[1]-a[1]
            length = math.hypot(u, v)
            for off, h in zip((-12, -6, 0, 6, 12), row[2:]):
                if (off and not length) or not _number(h, -500, 1000):
                    continue
                p = row[0]-x - off*v/(length or 1)
                q = row[1]-south + off*u/(length or 1)
                along, across = abs(p*dx+q*ds), abs(q*dx-p*ds)
                if along <= min(22, span/2+9) and across <= 6:
                    nearby.append((across + .2*along, h))
    if nearby:
        return max(h for _, h in sorted(nearby)[:5])


def _layout(site, record, roads, widths, streams):
    form = record.get("form")
    span, angle = record.get("span_m"), record.get("bearing_deg")
    index = record.get("road_index")
    if (form not in _FORMS or not _number(span, 1, 200)
            or not _number(angle, 0, 360) or type(index) is not int or index < 0
            or not _pair(site.get("xy"))):
        return
    kind = (site.get("kind") or "").lower()
    if (("culvert" in kind and form != "culvert")
            or ("truss" in kind and form != "truss")
            or ("slab" in kind and form != "slab")
            or (("girder" in kind or "beam" in kind) and form != "girder")):
        return
    x, south = site["xy"]
    dx, ds = math.sin(math.radians(angle)), -math.cos(math.radians(angle))
    hints = [r for r in site.get("roads", []) if len(r) == 4 and r[1] == index]
    trail = site.get("category") in ("Bikeway", "Pedestrian")
    pavement = None
    flags = ["level grade and schematic member sizes", "check fill and collision removal",
             "check portal clearance and support locations"]
    if roads is not None:
        flags.append("road alignment © OpenStreetMap contributors, ODbL 1.0")
        if index >= len(roads):
            return
        name, cls, coords = roads[index]
        if hints and hints[0][2:] != [name, cls]:
            return
        projected = _project(x, south, dx, ds, coords, widths.get(index, []))
        if projected is None:
            return
        x, south, pavement = projected
    else:
        if "roads" in site and not hints:
            return
        if hints and not _number(hints[0][0], 0, 10):
            return
        cls = hints[0][3] if hints else None
        flags.append("inventory centre only, recheck road alignment")
    if cls is not None and (not _number(cls, -10, 10) or (cls < 0) != trail):
        return
    width = record.get("deck_width_m")
    if width is None:
        if pavement is not None:
            flags.append("pavement from town survey / MassDOT street-widths.json")
        if pavement is None:
            pavement = 3.5 if trail or (cls is not None and cls < 0) else 7.5
            flags.append("nominal pavement width")
        width = pavement + .8
        flags.append("estimated edge allowance")
    y = record.get("deck_y")
    if y is None:
        if not site.get("crosses", "WATER").startswith("WATER"):
            return
        y = _grade(streams, x, south, dx, ds, span)
        flags.append("survey proxy for deck height, verify both approaches")
    clear = record.get("clear_height_m")
    if clear is None:
        clear = min(4., max(1., span*.55)) if form == "culvert" else 3.
        flags.append("estimated vertical opening, verify invert and water clearance")
    skew = record.get("skew_deg", 0)
    if "skew_deg" not in record:
        flags.append("assumed square crossing, check channel axis")
    if not (_number(width, 2, 40) and _number(y, -500, 1000)
            and _number(clear, .5, 30) and _number(skew, -55, 55)):
        return
    piers = record.get("pier_stations_m", [])
    if (not isinstance(piers, list) or (piers and form == "culvert")
            or not all(_number(p, -span/2, span/2) for p in piers)):
        return
    stations = [-span/2, *sorted(piers), span/2]
    if piers and any(b-a < 2 for a, b in zip(stations, stations[1:])):
        return
    return _parts(site["id"], index, form, x, south, dx, ds, y, width, span,
                  clear, math.tan(math.radians(skew)), stations, flags)


def _parts(identity, index, form, x, south, dx, ds, y, width, span,
           clear, shear, stations, flags):
    meshes = {}
    half, edge = span/2, width/2

    def solid(role, start, end, left, right, bottom, top, material="concrete", rise=0):
        # Right, up, forward is right-handed. Shear across the deck for
        # parallel skewed seats. Rise tilts a web between vertical end cuts.
        mesh = meshes.setdefault(role, dict(
            id=identity, role=role, material=material, vertices=[], triangles=[],
            road_index=index, review_required=True, assumptions=flags.copy()))
        base = len(mesh["vertices"])
        for station, lift in ((start, 0), (end, rise)):
            for r, h in ((left, bottom), (right, bottom), (right, top), (left, top)):
                t = station + shear*r
                mesh["vertices"].append([x + dx*t - ds*r, y + h + lift,
                                         -south - ds*t - dx*r])
        for a, b, c, d in ((0,3,2,1), (4,5,6,7), (0,1,5,4),
                           (1,2,6,5), (2,3,7,6), (3,0,4,7)):
            mesh["triangles"].extend([[base+a, base+b, base+c],
                                      [base+a, base+c, base+d]])

    if form == "culvert":
        wall = min(.55, span*.12)
        roof = min(.65, .17 + span*.04)
        floor = -roof-clear
        solid("culvert_roof", -half, half, -edge, edge, -roof, 0)
        solid("culvert_invert", -half, half, -edge, edge, floor-wall, floor)
        for sign in (-1, 1):
            a, b = sorted((sign*half, sign*(half-wall)))
            solid("culvert_wall", a, b, -edge, edge, floor, -roof)
            l, r = sorted((sign*edge, sign*(edge+.25)))
            solid("headwall", -half, half, l, r, -roof, .35)
            for side in (-1, 1):
                a, b = sorted((side*half, side*(half-wall)))
                solid("portal_jamb", a, b, l, r, floor-wall, -roof)
        return list(meshes.values())

    solid("deck", -half, half, -edge, edge, -.20, 0, "pavement")
    for sign in (-1, 1):
        l, r = sorted((sign*edge, sign*(edge-.22)))
        solid("curb", -half, half, l, r, 0, .18)
        # Keep posts on the curb, outside the nominal paved width.
        centre = (l+r)/2
        count = math.ceil(span/2.4)
        for i in range(count+1):
            t = -half+.10 + (span-.20)*i/count
            solid("rail_post", t-.055, t+.055, centre-.055, centre+.055,
                  .18, 1.05, "steel")
        solid("rail", -half, half, centre-.08, centre+.08, 1.05, 1.16, "steel")
        inner = centre-sign*.055
        a, b = sorted((inner, inner-sign*.05))
        solid("rail", -half, half, a, b, .57, .67, "steel")
    longest = max(b-a for a, b in zip(stations, stations[1:]))
    if form == "slab":
        seat = -.20 - max(.22, longest/24)
        solid("slab", -half, half, -edge, edge, seat, -.20)
    elif form == "girder":
        seat = -.20 - max(.42, longest/19)
        gaps = max(1, math.ceil((width-1)/2.4))
        for i in range(gaps+1):
            r = (width-1)*(i/gaps-.5)
            solid("girder", -half, half, r-.06, r+.06, seat+.07, -.27, "steel")
            for h in (seat, -.27):
                solid("flange", -half, half, r-.20, r+.20, h, h+.07, "steel")
        # Transverse diaphragms between webs, clear of the flanges.
        bays = math.ceil(span/4)
        for j in range(bays+1):
            t = -half+.10 + (span-.20)*j/bays
            for i in range(gaps):
                left = (width-1)*(i/gaps-.5)
                right = (width-1)*((i+1)/gaps-.5)
                solid("floorbeam", t-.065, t+.065, left+.06, right-.06,
                      seat+.08, -.28, "steel")
    else:
        # Deck truss: paired Warren webs below the floor beams.
        seat = -.45 - max(.85, longest/9)
        for sign in (-1, 1):
            r = sign*(edge-.35)
            for h in (seat, -.61):
                solid("truss_chord", -half, half, r-.12, r+.12, h, h+.16, "steel")
        for start, end in zip(stations, stations[1:]):
            panels = 2*max(1, round((end-start)/5))
            step = (end-start)/panels
            for i in range(panels):
                t = start+i*step
                h, k = (-.61, seat+.16) if i%2 == 0 else (seat+.16, -.61)
                for sign in (-1, 1):
                    r = sign*(edge-.35)
                    solid("truss_web", t, t+step, r-.075, r+.075,
                          h-.10, h+.10, "steel", k-h)
                if i%2 == 0:
                    solid("floorbeam", t, t+.16, -edge, edge, -.45, -.20, "steel")
        solid("floorbeam", half-.16, half, -edge, edge, -.45, -.20, "steel")

    for sign in (-1, 1):
        a, b = sorted((sign*half, sign*(half-min(.6, span*.1))))
        solid("abutment", a, b, -edge, edge, seat-clear, seat)
    for t in stations[1:-1]:
        solid("pier_cap", t-.5, t+.5, -edge, edge, seat-.4, seat)
        for r in (-edge/2, edge/2):
            solid("pier", t-.35, t+.35, r-.35, r+.35, seat-clear, seat-.4)
    return list(meshes.values())


def build(atlas, records):
    """Return role-batched closed solids. Ambiguous decisions fail closed."""
    sites = atlas.get("structures", [])
    counts = Counter(row["id"] for row in sites)
    decisions = {row["id"]: row for row in records}
    votes = Counter(row["id"] for row in records)
    roads, widths = _sources(atlas)
    result = []
    for site in sites:
        identity = site["id"]
        if counts[identity] != 1 or votes[identity] != 1:
            continue
        record = decisions[identity]
        if (record.get("status") != "ready" or site.get("protected")
                or record.get("protected") or site.get("status") == "protect"):
            continue
        parts = _layout(site, record, roads, widths, atlas.get("streams", []))
        if parts:
            result.extend(parts)
    return result
