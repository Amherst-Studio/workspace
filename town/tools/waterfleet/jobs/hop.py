"""Hop Brook prototype decisions for the Amherst 2026-12-28 atlas.

MassDEP 1:25,000 lines and polygons, MassDOT bridge inventory and six-metre
game terrain. Road geometry from src/map.json at 16f87f29, © OpenStreetMap
contributors (ODbL 1.0, https://www.openstreetmap.org/copyright).
No imagery, invert survey or bridge dimensions verified. Routing across
mapped gaps is a connectivity hypothesis only. Widths are layout estimates
scaled by upstream mapped length, not discharge or surveyed bank widths.
"""

from collections import defaultdict, deque
import json
import math
from pathlib import Path
from statistics import median

_MAP = Path(__file__).resolve().parents[4] / "src" / "map.json"


def _ends(line):
    points = line.get("points") or line["survey"]
    return tuple(points[0][:2]), tuple(points[-1][:2])


def _network(lines, areas):
    """Root the endpoint tree at Hop Brook's contact with Fort River."""
    graph = defaultdict(set)
    names = defaultdict(set)
    outlets = set()
    gaps = {}
    for line in lines:
        a, b = _ends(line)
        graph[a].add(b)
        graph[b].add(a)
        for p in (a, b):
            names[p].add(line["name"])

    for area in areas:
        if not area.get("rings"):
            continue
        contacts = graph.keys() & set(map(tuple, area["rings"][0]))
        if area["name"] == "Fort River" and area["code"] == 6:
            outlets.update(p for p in contacts if "Hop Brook" in names[p])
        # Two small ponds split channels. In P88 only pair dangling Hop
        # ends locally (23 and 119 m), never collapse the entire marsh.
        if area["id"] not in ("P850.0", "P3053.0", "P88.0"):
            continue
        tips = [p for p in contacts if len(graph[p]) == 1]
        limit = 125 if area["id"] == "P88.0" else 45
        matches = {
            p: [q for q in tips if p != q and names[p] == names[q]
                and q not in graph[p] and math.dist(p, q) <= limit]
            for p in tips
        }
        for p, choices in matches.items():
            if len(choices) == 1 and matches[choices[0]] == [p]:
                graph[p].add(choices[0])
                gaps[p] = area["id"]

    if len(outlets) != 1:
        return {}, {}, gaps
    root = next(iter(outlets))
    parent = {root: None}
    queue = deque([root])
    while queue:
        p = queue.popleft()
        for q in graph[p]:
            if q not in parent:
                parent[q] = p
                queue.append(q)
            elif parent[p] != q:
                # No defensible single downstream route through a loop.
                return {}, {}, gaps

    upstream = defaultdict(float)
    directions = {}
    for line in lines:
        a, b = _ends(line)
        if a in parent:
            direction = 1 if parent[a] == b else -1
            directions[line["id"]] = direction
            upstream[a if direction == 1 else b] += line["length"]
    for p in reversed(parent):
        if p != root:
            upstream[parent[p]] += upstream[p]
    return directions, upstream, gaps


def _stream(line, network):
    directions, upstream, gaps = network
    key = line["id"]
    a, b = _ends(line)
    evidence = [f"MassDEP {line['name'] or 'unnamed'} arc {line['arc']}"]
    warnings = []
    rows = line.get("survey", [])
    valid = len(rows) >= 2 and all(len(r) == 7 and all(map(math.isfinite, r)) for r in rows)
    trend = 0
    if valid:
        # Median of inner three tracks suppresses one-track spikes. Compare
        # end windows with the middle to reject a single local hump.
        z = [median(r[3:6]) for r in rows]
        n = max(2, len(z) // 5) if len(z) >= 5 else 1
        start, end = median(z[:n]), median(z[-n:])
        drop = start - end
        centre = median(r[4] for r in rows[:n]) - median(r[4] for r in rows[-n:])
        evidence.append(f"{len(z)} samples, inner median drop {drop:.2f} m in source order")
        if (len(z) >= 5 and abs(drop) >= 0.15 and drop * centre > 0
                and min(start, end) < median(z[n:-n]) < max(start, end)):
            trend = 1 if drop > 0 else -1
        if max(abs(x-y) for x, y in zip(z, z[1:])) > 1.0:
            warnings.append("Abrupt terrain step, check fill and bed levels.")
    if not trend:
        warnings.append("Weak or missing survey slope.")
    if not valid:
        warnings.append("Withhold geometry until survey is usable.")
    direction = directions.get(key, trend)
    if key in directions:
        evidence.append("Endpoint tree to Fort River via Hop Brook")
        if trend and trend != direction:
            warnings.append("Survey opposes outlet routing.")
    elif trend:
        evidence.append("Local grade only, no outlet path")
    for gap in sorted({gaps[p] for p in (a, b) if p in gaps}):
        warnings.append(f"Check continuity at {gap}, do not span the gap.")
    if key == "L13909.0":
        warnings.append("Check raised terminal sample against Fort River water level.")
    if key == "L15776.0":
        warnings.append("Check lateral channel offset near Norwottuck A08030.")
    if key == "L20343.0":
        warnings.append("Exclude Station Road deck hump from bed fit at A08033.")

    regime = {4: "flowing", 5: "intermittent"}.get(line["arc"], "protected")
    width = None
    if regime == "protected" or not valid:
        direction = 0
    elif direction:
        # Sublinear growth through confluences, capped below survey spacing.
        length = upstream.get(a if direction == 1 else b, line["length"])
        width = round(min(5.5, 1.2 + math.sqrt(length / 1000)), 1)
        evidence.append(f"Width proxy from {length:.0f} m mapped channel including reach")
        if regime == "intermittent":
            width = min(width, 1.2)
            warnings.append("Seasonal channel, keep dry by default.")
    if not direction:
        warnings.append("Skip active water until resolved.")
    status = "protect" if regime == "protected" else "review" if warnings else "ready"
    return dict(id=key, direction=direction, width_m=width, regime=regime,
                evidence=evidence, status=status,
                notes=" ".join(warnings) or "Prototype grade only, fit bed separately.")


def _area(area):
    code, minor = area["code"], area["minor"]
    treatment = {1: "open", 2: "wetland", 6: "open"}.get(code, "protected")
    if code == 6 and (minor == 412 or area["name"].endswith(" River")):
        treatment = "river"
    rings = area.get("rings", [])
    valid = rings and all(len(r) >= 4 and r[0] == r[-1] for r in rings)
    notes = {"wetland": "Mask only, no standing sheet.",
             "river": "Match channel levels at contacts.",
             "open": "Fit still water within shoreline.",
             "protected": "Skip unsupported classification."}
    return dict(id=area["id"], treatment=treatment,
                status="protect" if treatment == "protected" else "ready" if valid else "review",
                evidence=[f"MassDEP code {code}, minor {minor}, {len(rings)} rings"],
                notes=notes[treatment] + (" Preserve all holes." if valid else " Check rings before use."))


def _nearest(xy, points):
    """Distance and segment vector in east/south coordinates."""
    best = (math.inf, None)
    for (x, y), (u, v) in zip(points, points[1:]):
        dx, dy = u-x, v-y
        norm = dx*dx + dy*dy
        if norm:
            t = min(1, max(0, ((xy[0]-x)*dx + (xy[1]-y)*dy) / norm))
            distance = math.dist(xy, (x+t*dx, y+t*dy))
            if distance < best[0]:
                best = distance, (dx, dy)
    return best


def _road(roads, index, name, kind):
    if 0 <= index < len(roads) and roads[index][:2] == [name, kind]:
        coords = roads[index][2]
        return list(zip(coords[::2], coords[1::2]))
    return []


def _crosses(road, channel, xy):
    """Require a transverse segment intersection within 5 m of inventory."""
    for (x, y), (u, v) in zip(road, road[1:]):
        dx, dy = u-x, v-y
        for (a, b), (c, d) in zip(channel, channel[1:]):
            ex, ey = c-a, d-b
            det = dx*ey - dy*ex
            if abs(det) <= 0.25 * math.hypot(dx, dy) * math.hypot(ex, ey):
                continue
            t = ((a-x)*ey - (b-y)*ex) / det
            s = ((a-x)*dy - (b-y)*dx) / det
            if 0 <= t <= 1 and 0 <= s <= 1 and math.dist(xy, (x+t*dx, y+t*dy)) < 5:
                return True
    return False


def _structure(item, roads, lines):
    evidence = [f"MassDOT {item['kind']}, raw length {item['length_raw']} (units unchecked)"]
    index = bearing = None
    form = "girder" if "girder" in item["kind"].lower() else "unknown"
    hop = [line for line in lines if line["name"] == "Hop Brook"]
    channel = min(hop, key=lambda line: _nearest(item["xy"], line["points"])[0],
                  default=None)
    if channel:
        distance, _ = _nearest(item["xy"], channel["points"])
        evidence.append(f"Mapped {channel['id']} offset {distance:.2f} m")
    notes = "Verify carrier and opening before construction."
    if item["id"] == "A08030":
        notes = ("Norwottuck trail alignment absent from road hints. Survey deck axis and "
                 "channel offset, preserve existing trail and inspect adjacent gaps.")
    elif item["id"] == "A08033":
        notes = "Station Road alignment unconfirmed."
        for hint, i, name, kind in item["roads"]:
            points = _road(roads, i, name, kind)
            offset, vector = _nearest(item["xy"], points)
            if (name == "Station Road" and vector and offset < 3 and abs(offset-hint) < 0.1
                    and channel and distance < 5
                    and _crosses(points, channel["points"], item["xy"])):
                index = i
                bearing = round(math.degrees(math.atan2(vector[0], -vector[1])) % 360, 2)
                evidence.append(f"{name} {i} offset {offset:.2f} m, map tangent at mapped crossing")
                notes = ("Check both approaches beyond short road segment. Verify span and "
                         "soffit, retain grade and deck collision, cut only confirmed fill "
                         "below deck and fit separate bed and bank colliders.")
                break
    return dict(id=item["id"], form=form, road_index=index, bearing_deg=bearing,
                span_m=None, status="review", notes=notes, evidence=evidence)


def _candidate(item, roads, lines):
    name, index = item["roadName"], item["road"]
    points = _road(roads, index, name, item["roadClass"])
    line = lines.get(item["line"])
    evidence = [f"{name} [{index}] at {item['line']}, inventory {item['nearest'][0]} m away"]
    notes = "Inspect for omitted culvert or grade separation and nearby crossings. No construction."
    if line and points:
        road_offset = _nearest(item["xy"], points)[0]
        stream_offset = _nearest(item["xy"], line["points"])[0]
        evidence.append(f"Road/channel offsets {road_offset:.2f}/{stream_offset:.2f} m")
        if max(road_offset, stream_offset) > 1:
            notes += " Reconcile map mismatch."
        if sum(map(math.dist, points, points[1:])) < 15:
            notes += " Check short road link and adjoining segments for deck limits."
        if line["arc"] == 5:
            notes += " Check seasonal drainage."
    else:
        notes += " Missing matching road or channel geometry."
    return dict(id=item["id"], status="review", disposition="inspect",
                evidence=evidence, notes=notes)


def build(atlas):
    """Return one decision per owned feature without mutating source geometry."""
    lines = atlas.get("streams", [])
    areas = atlas.get("areas", [])
    network = _network(lines, areas)
    by_id = {line["id"]: line for line in lines}
    roads = []
    if (atlas.get("structures") or atlas.get("candidates")) and _MAP.is_file():
        roads = json.loads(_MAP.read_text(encoding="utf-8"))["roads"]
    result = [_stream(line, network) for line in lines if line["owner"] == "hop"]
    result.extend(_area(a) for a in areas if a["owner"] == "hop")
    result.extend(_structure(s, roads, lines) for s in atlas.get("structures", [])
                  if s["owner"] == "hop")
    result.extend(_candidate(c, roads, by_id) for c in atlas.get("candidates", [])
                  if c["owner"] == "hop")
    return result
