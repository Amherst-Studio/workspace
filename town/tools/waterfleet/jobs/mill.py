"""Mill sector prototype decisions for Amherst water fleet atlas v1.

MassDEP 1:25,000 hydrography clipped by MassGIS town limits, MassDOT
inventory and six-metre game terrain, snapshot 2026-12-28. Local road axes
and existing lake footprints from src/map.json (atlas base 16f87f29),
© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright.
Heights can include road fill. Widths are layout priors adjusted for terrain
support, never measured bank lines. No aerial, invert or length-unit check.
Preserve custom Mill geometry and game #225 until integration tests pass.
"""
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

_MAP = Path(__file__).resolve().parents[4] / "src" / "map.json"


def _pairs(flat):
    return list(zip(flat[::2], flat[1::2]))


def _inside(point, ring):
    x, y = point
    inside = False
    a, b = ring[-1]
    for c, d in ring:
        if (b > y) != (d > y) and x < a + (y - b) * (c - a) / (d - b):
            inside = not inside
        a, b = c, d
    return inside


def _lakes(game):
    for kind, coords, *_ in game.get("areas", []):
        if kind == "lake" and len(coords) >= 6:
            ring = _pairs(coords)
            xs, ys = zip(*ring)
            yield min(xs), max(xs), min(ys), max(ys), ring


def _side(a, b, p):
    return (b[0]-a[0]) * (p[1]-a[1]) - (b[1]-a[1]) * (p[0]-a[0])


def _overlap(points, lakes, holes=None):
    """Check containment and proper crossings. Edge contact alone can be a join."""
    if not points:
        return False
    xs, ys = zip(*points)
    xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
    for left, right, top, bottom, ring in lakes:
        if xmax < left or xmin > right or ymax < top or ymin > bottom:
            continue
        if any(_inside(p, ring) for p in points):
            return True
        boundaries = [points]
        if holes is not None:
            if any(_inside(p, points) and not any(_inside(p, h) for h in holes)
                   for p in ring):
                return True
            boundaries.extend(holes)
        for path in boundaries:
            for a, b in zip(path, path[1:]):
                if (max(a[0], b[0]) < left or min(a[0], b[0]) > right or
                        max(a[1], b[1]) < top or min(a[1], b[1]) > bottom):
                    continue
                for i, d in enumerate(ring):
                    c = ring[i-1]
                    if (_side(a, b, c) * _side(a, b, d) < 0 and
                            _side(c, d, a) * _side(c, d, b) < 0):
                        return True
    return False


def _profile(line):
    rows = line.get("survey", [])
    if len(rows) < 2 or any(len(p) != 7 or not all(
            isinstance(v, (float, int)) and math.isfinite(v) for v in p) for p in rows):
        return 0, True, "Missing or invalid survey", None

    # Compare independent end windows. Check the middle as well to catch
    # reaches where both endpoints sit on embankments or opposite slopes.
    n = min(5, max(1, len(rows) // 5))
    z = [p[4] for p in rows]
    drop = median(z[:n]) - median(z[-n:])
    shoulder = [median(p[3:6]) for p in rows]
    check = median(shoulder[:n]) - median(shoulder[-n:])
    direction = 0 if abs(drop) < 0.25 or drop * check < 0 else (1 if drop > 0 else -1)
    rise = max((b - a) * direction for a, b in zip(z, z[1:]))
    weak = (len(z) < 5 or abs(drop) < 0.5 or not direction or rise > 1.0
            or drop * (z[0] - z[-1]) <= 0 or abs(drop) / max(1, line["length"]) > 0.12)
    support = sum(min(p[2], p[6]) - p[4] >= 0.35 for p in rows) / len(rows)
    return direction, weak, (
        f"Game DEM n={len(z)}, end-window drop {drop:+.2f} m, "
        f"three-track drop {check:+.2f} m, bilateral relief at ±12 m {support:.0%}"), support


def _network(lines):
    profiles = {s["id"]: _profile(s) for s in lines}
    nodes = defaultdict(list)
    for s in lines:
        if len(s["points"]) >= 2:
            for sign, point in zip((1, -1), (s["points"][0], s["points"][-1])):
                nodes[tuple(point)].append((s, sign))
    return profiles, nodes


def _continuity(line, profiles, nodes):
    """Vote only from independently oriented neighbours at exact joins."""
    votes = {}
    if len(line["points"]) < 2:
        return votes
    for sign, point in zip((1, -1), (line["points"][0], line["points"][-1])):
        neighbours = nodes[tuple(point)]
        for other, end in neighbours:
            # Parallel branches meet at both ends and are not successive.
            if other is line or (line["points"][-1 if sign == 1 else 0] ==
                                 other["points"][-1 if end == 1 else 0]):
                continue
            direction, weak, *_ = profiles[other["id"]]
            if not direction:
                continue
            same = line["name"] and line["name"] == other["name"]
            # At a confluence don't extend a main stem upstream into a
            # tributary. Through a weak wetland link use the surveyed exit.
            wetland_exit = (line["id"] == "L13925.0" and other["id"] == "L12613.0"
                            and end == direction)
            if wetland_exit or same or (len(neighbours) == 2 and not weak) or (
                    not weak and end == direction and
                    all(s is other or profiles[s["id"]][1] for s, _ in neighbours)):
                votes[other["id"]] = -sign * end * direction
    return votes


def _stream(line, profiles, nodes, lakes):
    key, name = line["id"], line["name"]
    direction, weak, report, support = profiles[key]
    evidence = [f"MassDEP arc {line['arc']} {name}, {line['length']:.1f} m", report]
    notes = []
    votes = _continuity(line, profiles, nodes)
    if votes:
        evidence.append("Adjacent flow votes " + ", ".join(
            f"{k} {v:+d}" for k, v in sorted(votes.items())))
        choices = set(votes.values())
        if weak and len(choices) == 1 and support is not None:
            direction = next(iter(choices))
            notes.append("Check weak grade against connected flow.")
        elif choices != {direction}:
            weak = True
            notes.append("Reconcile conflicting junction grades.")
    if key == "L15756.0" and name == "Mill River":
        # The small apparent rise under Route 116 is bracketed by two
        # reaches. Follow the outlet even if the upstream vote is noisy.
        if "L9660.0" in votes and support is not None:
            direction = votes["L9660.0"]
            notes.append("Carry Mill flow toward L9660.0 across A08025 despite local rise.")
    if key in {"L15633.0", "L15634.0"}:
        notes.append("Keep both Mill branches between split and rejoin. Check flow partition.")
    if key in {"L13610.0", "L13840.0", "L13925.0"}:
        notes.append("Check wetland P6118.0 between L13256.0 and the L12613.0 outlet.")
    if weak:
        notes.append("Poor slope support. Check short samples, flat ground or road spikes.")
    dry = line["arc"] == 5
    width = {"Mill River": 10, "Cushman Brook": 4.5, "Doolittle Brook": 2.8}.get(name, 2.2)
    if key in {"L15633.0", "L15634.0"}:
        width = 6
    if dry:
        width = 1.1
        notes.append("Seasonal drainage only. Keep dry pending runoff.")
    if direction:
        width = round(width * (0.9 + 0.3 * support), 2)
        notes.append("Full width estimated from channel class and relief.")
    else:
        notes.append("Flow unresolved. Withhold ribbon.")
    overlap = _overlap(line["points"], lakes)
    protect = name == "Mill River" or overlap or line["arc"] not in (4, 5)
    if overlap:
        evidence.append("Channel overlaps existing game lake")
    if protect:
        notes.append("Preserve existing geometry. Resolve footprint and level joins before replacement.")
    return dict(id=key, status="protect" if protect else "review" if weak else "ready",
                direction=direction, width_m=width if direction else None,
                regime="protected" if protect else "intermittent" if dry else "flowing",
                evidence=evidence, notes=" ".join(notes))


def _area(area, lakes):
    rings, code, name = area["rings"], area["code"], area["name"]
    evidence = [f"MassDEP {code}/{area['minor']} {name}, {area['area']:.1f} m²"]
    treatment = {1: "open", 2: "wetland", 6: "open"}.get(code, "protected")
    if code == 6 and ("river" in name.lower() or area["minor"] == 412):
        treatment = "river"
    if rings and _overlap(rings[0], lakes, rings[1:]):
        evidence.append("Area overlaps existing game lake")
        if code != 2:
            treatment = "protected"
    if name in {"Factory Hollow Pond", "Mill River", "Atkins Reservoir"} or not rings:
        treatment = "protected"
    notes = {"wetland": "Use a seasonal mask. No deep surface.",
             "open": "Check still-water level against shoreline before filling.",
             "river": "Match longitudinal channel levels through the wide reach.",
             "protected": "Retain existing footprint and check clipped shore joins."}[treatment]
    if name == "Factory Hollow Pond":
        notes += " Check Cushman inlet at State Street and Mill outlet separately."
    return dict(id=area["id"], status="protect" if treatment == "protected" else "ready",
                treatment=treatment, evidence=evidence,
                notes=f"{notes} Preserve original rings including {max(0, len(rings)-1)} holes.")


def _project(xy, points):
    """Nearest segment distance and digitized bearing in east/south space."""
    best = math.inf, None
    for (x, y), (u, v) in zip(points, points[1:]):
        dx, dy = u - x, v - y
        if dx or dy:
            t = ((xy[0]-x)*dx + (xy[1]-y)*dy) / (dx*dx + dy*dy)
            t = max(0, min(1, t))
            d = math.hypot(x + t*dx - xy[0], y + t*dy - xy[1])
            if d < best[0]:
                best = d, round(math.degrees(math.atan2(dx, -dy)), 2) % 360
    return best


def _road(xy, hints, roads):
    matches = []
    for expected, index, name, kind in hints:
        if type(index) is int and 0 <= index < len(roads):
            road = roads[index]
            if (name, kind) == tuple(road[:2]):
                distance, bearing = _project(xy, _pairs(road[2]))
                if distance <= 5 and abs(expected - distance) < 0.5:
                    matches.append((distance, index, bearing))
    return min(matches, default=(None, None, None))


def _crossing_evidence(line, xy, bearing):
    """Report local skew and possible fill without treating DEM as an invert."""
    distance, axis = _project(xy, line["points"])
    evidence = []
    if math.isfinite(distance):
        evidence.append(f"Channel offset {distance:.2f} m, arc {line['arc']}")
    if axis is not None and bearing is not None:
        angle = abs((axis - bearing + 90) % 180 - 90)
        evidence.append(f"Acute road/channel angle {angle:.1f} degrees")
    survey = line.get("survey", [])
    if len(survey) >= 5 and all(len(row) == 7 for row in survey):
        i = min(range(len(survey)), key=lambda j: math.dist(xy, survey[j][:2]))
        if 2 <= i < len(survey) - 2:
            relief = survey[i][4] - (survey[i-2][4] + survey[i+2][4]) / 2
            if math.isfinite(relief):
                evidence.append(f"Centre DEM {relief:+.2f} m vs mean two stations either side")
    return evidence


def _structure(s, roads, lines):
    kind = s["kind"].lower()
    form = next((f for f in ("culvert", "truss", "girder", "slab") if f in kind), "unknown")
    distance, index, bearing = _road(s["xy"], s["roads"], roads)
    evidence = [f"MassDOT {s['ref']} {s['carries']} / {s['crosses']}, {s['kind']}",
                f"Inventory length_raw={s['length_raw']}, units and clear span unverified"]
    if index is not None:
        evidence.append(f"Map road {index} offset {distance:.2f} m, digitized tangent")
    else:
        evidence.append("No local road matching inventory hints within 5 m")
    nearby = [(d, line["id"], line) for line in lines
              if (d := _project(s["xy"], line["points"])[0]) <= 20]
    protect = "MILL RIVER" in s["crosses"].upper()
    notes = []
    if nearby:
        _, key, line = min(nearby)
        name = line["name"]
        evidence.extend(_crossing_evidence(line, s["xy"], bearing))
        evidence.append(f"Nearest mapped channel {key} {name}")
        protect |= name == "Mill River"
        if name and name.upper() not in s["crosses"].upper():
            notes.append("Resolve inventory and hydrography name mismatch.")
    else:
        notes.append("No mapped stream within 20 m. Check polygon and alignment.")
    if protect:
        notes.append("Protect existing Mill crossing until replacement passes clearance tests.")
    notes.append("Verify skew, span and invert. Retain road grade and deck collision.")
    if form == "culvert":
        notes.append("If blocked, cut fill only inside surveyed portals, line barrel and "
                     "move collision to walls and roof. Keep continuous bed below.")
    else:
        notes.append("If blocked, replace fill between verified abutments with an open "
                     "waterway, separate bed and bank colliders. Test under-deck clearance.")
    return dict(id=s["id"], status="protect" if protect else "review", form=form,
                road_index=index, bearing_deg=bearing, span_m=None, evidence=evidence,
                notes=" ".join(notes))


def _candidate(c, roads, lines, candidates):
    road, xy = c["road"], c["xy"]
    label = c["roadName"] or "unnamed path or road"
    evidence = [f"Geometric intersection {c['line']} with {label} ({road})"]
    if c.get("nearest"):
        distance, key = c["nearest"]
        evidence.append(f"Nearest inventory {key} at {distance} m")
    _, index, bearing = _road(xy, [(0, road, c["roadName"], c["roadClass"])], roads)
    if index is not None:
        evidence.append(f"Map tangent {bearing:.2f} degrees")
    notes = [f"Inspect {label} for an omitted crossing or buried drain. No automatic build."]
    if index is None:
        notes.append("Recheck road alignment.")
    if c["roadClass"] == 0:
        notes.append("Confirm trail versus vehicle access and check for a ford.")
    line = lines.get(c["line"])
    if line:
        evidence.extend(_crossing_evidence(line, xy, bearing))
        if line["arc"] == 5:
            notes.append("Check seasonal runoff.")
    repeated = sorted(o["id"] for o in candidates if o is not c and o["road"] == road)
    if repeated:
        notes.append("Check separate sites on this road including " + ", ".join(repeated) + ".")
    return dict(id=c["id"], status="review", disposition="inspect",
                notes=" ".join(notes), evidence=evidence)


def build(atlas):
    """Use the whole network as context and emit only the mill partition."""
    try:
        with _MAP.open(encoding="utf-8") as source:
            game = json.load(source)
    except FileNotFoundError:
        game = {}
    roads = game.get("roads", [])
    lakes = list(_lakes(game))
    lines = atlas.get("streams", [])
    profiles, nodes = _network(lines)
    lookup = {s["id"]: s for s in lines}
    candidates = atlas.get("candidates", [])
    records = []
    for group, make in (
        ("streams", lambda s: _stream(s, profiles, nodes, lakes)),
        ("areas", lambda a: _area(a, lakes)),
        ("structures", lambda s: _structure(s, roads, lines)),
        ("candidates", lambda c: _candidate(c, roads, lookup, candidates)),
    ):
        for item in atlas.get(group, []):
            if item["owner"] == "mill":
                result = make(item)
                if not game:
                    result["evidence"].append("Game map unavailable, check for custom overlap")
                    if result["status"] == "ready":
                        result["status"] = "review"
                records.append(result)
    return records
