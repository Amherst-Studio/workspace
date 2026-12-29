"""Eastman Brook and adjacent Amherst tributaries, waterfleet atlas v1.

MassDEP/MassGIS 1:25,000 arcs and polygons, MassDOT Bridge Points and the
2026-12-28 game survey. Road geometry from src/map.json (16f87f29),
© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright.
All distances in game metres, second coordinate positive south. The 6 m grid
cannot resolve brook banks or inverts. Widths are prototype corridor estimates
by reach role with a small cross-section adjustment. Neither grade nor bridge
inventory length measures clearance. No field, imagery or lidar verification.
"""

import json
from math import atan2, degrees, dist, hypot, isfinite
from pathlib import Path
from statistics import median

_MAP = Path(__file__).resolve().parents[4] / "src" / "map.json"


def _segments(points):
    for a, b in zip(points, points[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        if hypot(dx, dy) > 1e-6:
            yield a, dx, dy


def _distance(point, segment):
    a, dx, dy = segment
    x, y = point[0] - a[0], point[1] - a[1]
    t = max(0, min(1, (x * dx + y * dy) / (dx * dx + dy * dy)))
    return hypot(x - t * dx, y - t * dy)


def _profile(line):
    """Compare spatial blocks so a single high deck cannot set the sign."""
    survey = line.get("survey", [])
    if len(survey) < 3 or any(len(p) != 7 or not all(map(isfinite, p)) for p in survey):
        return 0, None, "Insufficient finite survey samples"
    z = [p[4] for p in survey]
    n = len(z)
    k = min(6, n)
    blocks = [median(z[i*n//k:(i+1)*n//k]) for i in range(k)]
    drop = blocks[0] - blocks[-1]
    end = z[0] - z[-1]
    sign = 1 if drop > 0 else -1
    falls = sum(sign * (a - b) > 0 for a, b in zip(blocks, blocks[1:]))
    relief = median((p[3] + p[5]) / 2 - p[4] for p in survey)
    evidence = (f"{n} game samples, signed centre fall {end:.2f} m, "
                f"outer block fall {drop:.2f} m, {falls}/{k-1} consistent steps, "
                f"median ±6 m relief {relief:.2f} m")
    supported = abs(drop) >= 0.4 and sign * end >= 0.4 and falls >= 0.7 * (k - 1)
    return sign if supported else 0, relief, evidence


def _stream(line, lines, profiles, areas, town):
    direction, relief, survey = profiles[line["id"]]
    name = line.get("name", "")
    arc = line["arc"]
    evidence = [f"MassDEP arc {arc} {name}".rstrip(), survey]
    notes = []
    review = not direction
    if review:
        notes.append("Weak or conflicting grade. Check levels before routing.")
    points = line.get("points", [])
    if len(points) < 2 or not any(_segments(points)):
        direction, review = 0, True
        notes.append("Missing usable centreline.")
    else:
        # One pass using only independently supported neighbours, including
        # other owners. Never propagate an inferred direction around a loop.
        outlets = []
        clipped = 0
        for side, point in ((1, points[-1]), (-1, points[0])):
            if any(_distance(point, seg) <= 0.1 for seg in _segments(town)):
                clipped += 1
                evidence.append(f"{'End' if side == 1 else 'Start'} on municipal boundary")
                notes.append("Leave clipped ends open. Do not connect across off-map gaps.")
            incoming, outgoing = [], []
            for other in lines:
                if other is line or not other.get("points"):
                    continue
                flow = profiles[other["id"]][0]
                for start, index in ((1, 0), (-1, -1)):
                    if dist(point, other["points"][index]) <= 0.25:
                        label = f"{other['id']} {other.get('name', '')}".strip()
                        evidence.append(f"{'End' if side == 1 else 'Start'} joins {label}")
                        if flow:
                            (outgoing if flow == start else incoming).append(other)
                        if other.get("name") == "Mill River":
                            notes.append("Tie into protected Mill River without replacing its banks.")
                            outlets.append(side)
            if outgoing and incoming and not name:
                outlets.append(side)
            if name and len(incoming) >= 2 and any(o.get("name") == name for o in incoming):
                outlets.append(-side)
            for area in areas:
                if area["code"] in (1, 6) and area.get("rings") and any(
                    _distance(point, seg) <= 0.5 for seg in _segments(area["rings"][0])
                ):
                    evidence.append(f"{'End' if side == 1 else 'Start'} meets {area['id']}")
                    notes.append(f"Match shoreline level at {area['id']}, do not span the pool.")
        if clipped == 2:
            review = True
            notes.append("Both ends clipped. Verify downstream continuity outside town.")
        if outlets and relief is not None:
            # Flat lower Eastman below Swamp Brook and the short intermittent
            # feeder at the three-way junction need independent sign checks.
            z = line["survey"]
            fall = z[0][4] - z[-1][4]
            if len(set(outlets)) > 1 or (direction and direction != outlets[0]):
                direction, review = 0, True
                notes.append("Conflicting junction evidence. Hold flow.")
            elif not direction and fall * outlets[0] >= 0.3:
                direction = outlets[0]
                notes.append("Provisional sign from junction topology and endpoint fall.")

    if arc == 5:
        regime, width = "intermittent", 1.3
        notes.append("Seasonal swale. Keep dry by default.")
    elif arc == 4:
        regime = "flowing"
        width = 3.0 if name else 2.0
        if name == "Eastman Brook":
            # Different valley scales above the ponds, along the lower valley
            # and below the Swamp Brook confluence in this snapshot.
            width = {"L15121.0": 4.2, "L14118.0": 5.4}.get(line["id"], 3.4)
    else:
        regime, direction = "protected", 0
        width = None
    if width is not None and relief is not None:
        width = round(width + min(0.5, max(0, relief)), 1)
        notes.append("Full width estimated from reach role and coarse side relief.")
    else:
        width = None
    status = "protect" if regime == "protected" else "review" if review else "ready"
    return dict(status=status, direction=direction, width_m=width, regime=regime,
                evidence=evidence, notes=" ".join(dict.fromkeys(notes)))


def _area(area):
    code, minor = area["code"], area["minor"]
    treatment = {1: "open", 2: "wetland", 6: "river" if minor == 412 else "open"}.get(
        code, "protected")
    notes = {"wetland": "Keep as a damp mask without continuous deep water.",
             "river": "Match channel levels through the polygon.",
             "open": "Use a local still-water level. Check shoreline grade.",
             "protected": "Hold unclassified polygon."}
    return dict(status="protect" if treatment == "protected" else "ready",
                treatment=treatment, evidence=[f"MassDEP code {code}, minor {minor}"],
                notes=notes[treatment] + " Preserve all rings and holes.")


def _alignment(site, roads):
    matches = []
    for _, index, name, road_class in site.get("roads", []):
        if not 0 <= index < len(roads):
            continue
        actual, kind, coords = roads[index]
        if (actual, kind) != (name, road_class) or len(coords) % 2:
            continue
        for segment in _segments(list(zip(coords[::2], coords[1::2]))):
            gap = _distance(site["xy"], segment)
            if gap <= 5:
                matches.append((gap, index, segment))
    if not matches:
        return None, None, "No matching road segment within 5 m"
    gap, index, (_, dx, dy) = min(matches)
    if any(i != index and d - gap < 0.5 for d, i, _ in matches):
        return None, None, "Ambiguous road alignment"
    bearing = round(degrees(atan2(dx, -dy)), 2) % 360
    return index, bearing, f"OSM road {index}, offset {gap:.2f} m, bearing in vertex order"


def _crossing_offset(point, road, line):
    """Nearest actual segment intersection, excluding parallel alignments."""
    coords = road[2]
    best = None
    for (x, y), dx, dy in _segments(list(zip(coords[::2], coords[1::2]))):
        for (a, b), u, v in _segments(line):
            det = dx * v - dy * u
            if abs(det) < 1e-8:
                continue
            t = ((a - x) * v - (b - y) * u) / det
            w = ((a - x) * dy - (b - y) * dx) / det
            if 0 <= t <= 1 and 0 <= w <= 1:
                gap = dist(point, (x + t * dx, y + t * dy))
                if best is None or gap < best:
                    best = gap
    return best


def _structure(site, roads, lines):
    kind = site.get("kind", "").lower()
    form = next((f for f in ("culvert", "slab", "truss", "girder") if f in kind), "unknown")
    index, bearing, alignment = _alignment(site, roads)
    evidence = [f"MassDOT {site['kind']} over {site['crosses']}", alignment,
                f"Raw length {site.get('length_raw')}, units and clear span unverified"]
    notes = ["Retain road grade and collision. Verify span, skew and invert before cutting fill."]
    nearby = min(((_distance(site["xy"], s), l["id"], l.get("name", ""))
                  for l in lines for s in _segments(l.get("points", []))), default=None)
    if nearby and nearby[0] <= 20:
        gap, key, name = nearby
        evidence.append(f"Nearest MassDEP line {key} {name}, offset {gap:.2f} m")
        if index is not None:
            line = next(l for l in lines if l["id"] == key)
            offset = _crossing_offset(site["xy"], roads[index], line["points"])
            if offset is None or offset > 10:
                notes.append("Road and channel lack a local intersection. Check adjacent links.")
                index = bearing = None
            else:
                evidence.append(f"Road/channel intersection {offset:.2f} m from inventory point")
        if name and name.upper() not in site["crosses"].upper():
            notes.append("Resolve inventory and mapped brook name mismatch below confluence.")
    else:
        notes.append("No mapped line within 20 m. Check water alignment.")
    if form == "culvert":
        notes.append("Route a separate open bore under fill. Keep collision out of the barrel.")
    elif form == "slab":
        notes.append("Support slab outside banks. Separate deck collider from open channel.")
    return dict(status="review", form=form, road_index=index, bearing_deg=bearing,
                span_m=None, evidence=evidence, notes=" ".join(notes))


def _candidate(site, roads):
    i = site["road"]
    label = site.get("roadName") or "unnamed path or road"
    gap, key = site["nearest"]
    evidence = [f"Atlas intersection with {site['line']}", f"Inventory {key} {gap} m away"]
    if 0 <= i < len(roads) and roads[i][:2] == [site.get("roadName"), site["roadClass"]]:
        coords = roads[i][2]
        segments = _segments(list(zip(coords[::2], coords[1::2])))
        offset = min((_distance(site["xy"], s) for s in segments), default=None)
        if offset is not None:
            evidence.append(f"OSM segment offset {offset:.2f} m")
    if len(evidence) == 2:
        evidence.append("Road geometry unavailable or inconsistent with atlas hint")
    return dict(status="review", disposition="inspect", evidence=evidence,
                notes=f"Possible omitted crossing on {label} ({i}, class {site['roadClass']}). "
                      "Inspect grade and drainage for buried pipe or trail ford. Do not build.")


def build(atlas):
    """Return only owned records, retaining source order within each layer."""
    lines = atlas.get("streams", [])
    areas = atlas.get("areas", [])
    profiles = {line["id"]: _profile(line) for line in lines}
    roads = []
    if any(row["owner"] == "eastman" for layer in ("structures", "candidates")
           for row in atlas.get(layer, [])):
        try:
            roads = json.loads(_MAP.read_text(encoding="utf-8"))["roads"]
        except (OSError, ValueError, KeyError):
            pass  # Remain in review without a verified road or bearing.
    handlers = {
        "streams": lambda row: _stream(row, lines, profiles, areas, atlas.get("town", [])),
        "areas": _area,
        "structures": lambda row: _structure(row, roads, lines),
        "candidates": lambda row: _candidate(row, roads),
    }
    return [{"id": row["id"], **handler(row)} for layer, handler in handlers.items()
            for row in atlas.get(layer, []) if row["owner"] == "eastman"]
