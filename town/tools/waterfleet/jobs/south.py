"""South Amherst prototype decisions for the 2026-12-28 atlas.

MassDEP/MassGIS 1:25,000 hydrography, MassDOT Bridge Points and game roads
(src/map.json at 16f87f29, © OpenStreetMap contributors, ODbL 1.0
https://www.openstreetmap.org/copyright). Coordinates are east/south metres.
Terrain gives grade clues only. The first lateral offset (6 m) is too far
out to locate small banks, so full widths are layout estimates by stream
class and junction. Screening thresholds are heuristic. No aerial, invert,
clearance or length unit verification. No road grade changes.
"""

import json
import math
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import median

_MAP = Path(__file__).resolve().parents[4] / "src" / "map.json"
_CREDIT = "src/map.json © OpenStreetMap contributors, ODbL 1.0"


def _usable(rows):
    return len(rows) >= 3 and all(len(p) == 7 and all(map(math.isfinite, p)) for p in rows)


def _profile(line):
    rows = line.get("survey", [])
    if not _usable(rows):
        return 0, True, "Insufficient finite survey"
    n = min(len(rows) // 3, max(3, len(rows) // 8))

    def fall(values):
        return median(values[:n]) - median(values[-n:])

    h = [p[4] for p in rows]
    drop = fall(h)
    flank = fall([(p[3] + p[5]) / 2 for p in rows])
    sign = 1 if drop > 0 else -1
    steps = [sign * (a - b) for a, b in pairwise(h)]
    adverse = sum(max(0, -d) for d in steps)
    peak = max(map(abs, steps))
    weak = (len(rows) < 5 or abs(drop) < 0.75 or flank * sign < 0.25
            or adverse > abs(drop) or peak > 3)
    if abs(drop) < 0.75 or flank * sign < 0.25:
        sign = 0
    return sign, weak, (f"Survey n={len(rows)}, median end-window drop in source order "
                        f"{drop:+.2f} m (±6 m mean {flank:+.2f}), adverse total "
                        f"{adverse:.2f} m, largest step {peak:.2f} m")


def _ends(line):
    points = line.get("points") or line.get("survey", [])
    if len(points) >= 2:
        yield tuple(points[0][:2]), 1
        yield tuple(points[-1][:2]), -1


def _stream(line, profiles, nodes, crossings):
    key, name, arc = line["id"], line.get("name"), line["arc"]
    direction, weak, summary = profiles[key]
    evidence = [f"MassDEP arc {arc} {name or 'unnamed'}", summary]
    notes = []
    votes = set()
    incoming = defaultdict(int)
    for point, end in _ends(line):
        for other, other_end in nodes[point]:
            if other["id"] == key:
                continue
            flow, uncertain, _ = profiles[other["id"]]
            if flow and flow != other_end:
                incoming[end] += 1
            if name and name == other.get("name") and flow and not uncertain:
                # Named continuation should enter where its neighbour leaves.
                vote = -end * other_end * flow
                votes.add(vote)
                evidence.append(f"Named continuation {other['id']} supports {vote:+d}")
    if votes and (len(votes) > 1 or direction and direction not in votes):
        direction, weak = 0, True
        notes.append("Resolve grade versus named junction conflict.")
    elif not direction and votes and _usable(line.get("survey", [])):
        direction = next(iter(votes))
    if weak:
        notes.append("Weak or uneven terrain support. Check grade off decks and fills.")
    if not direction:
        notes.append("Hold flow until outlet is resolved.")
    if arc == 5:
        regime, width = "intermittent", 1.2 if name else 0.9
        notes.append("Seasonal bed only by default. Keep dry gaps.")
    elif arc == 4:
        regime = "flowing"
        width = {"Plum Brook": 3.2, "Muddy Brook": 2.4}.get(name, 2.0 if name else 1.6)
        if direction and incoming[direction] >= 2:
            width = round(width + 0.6, 1)
            evidence.append("Receiving multiple inflows at upstream end")
        notes.append("Match bed and stage at connected ends. Taper width through joins.")
    else:
        regime, width, direction = "protected", None, 0
    if crossings:
        notes.append("Check possible buried sections at " + ", ".join(crossings) + ".")
    evidence.append("Prototype full width by arc, name and inflows")
    status = "protect" if regime == "protected" else "review" if weak else "ready"
    return dict(id=key, status=status, direction=direction, width_m=width,
                regime=regime, evidence=evidence, notes=" ".join(notes))


def _area(area, nodes):
    code, minor = area["code"], area.get("minor")
    treatment = {2: "wetland", 1: "open", 6: "river" if minor == 412 else "open"}.get(
        code, "protected")
    rings = area.get("rings", [])
    if not rings or any(len(r) < 4 or r[0] != r[-1] for r in rings):
        treatment = "protected"
    notes = {
        "wetland": "Damp vegetation mask only. Keep seasonal drainage visible.",
        "open": "Still surface. Match shoreline stage and trim incoming ribbons.",
        "river": "Wide channel. Match levels along banks and omit overlapping ribbons.",
        "protected": "Hold for boundary or classification review.",
    }[treatment]
    evidence = [f"MassDEP code {code}, minor {minor}, {len(rings)} rings"]
    status = "protect" if treatment == "protected" else "ready"
    if treatment in ("open", "river"):
        contacts = [(s, end) for xy, ends in nodes.items()
                    if any(math.dist(p, xy) <= 1 for p in rings[0]) for s, end in ends]
        near = sorted({s["id"] for s, _ in contacts})
        if near:
            evidence.append("Ends within 1 m of shoreline vertices: " + ", ".join(near))
        levels = [s["survey"][0 if end == 1 else -1][4] for s, end in contacts
                  if s.get("survey") and len(s["survey"][0 if end == 1 else -1]) == 7]
        if treatment == "open" and levels and max(levels) - min(levels) > 0.5:
            status = "review"
            evidence.append(f"Endpoint terrain range {max(levels) - min(levels):.2f} m")
            notes += " Check for outlet control before sharing a level across the pond."
    return dict(id=area["id"], treatment=treatment, evidence=evidence, status=status,
                notes=notes + " Preserve all interior rings as holes.")


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _delta(a, b):
    return b[0] - a[0], b[1] - a[1]


def _hits(road, line, xy, radius):
    """Local segment intersections and undirected road bearing clockwise from north."""
    coords = road[2]
    for a, b in pairwise(zip(coords[::2], coords[1::2])):
        dx, dy = u = _delta(a, b)
        if math.dist(a, xy) > math.hypot(dx, dy) + radius:
            continue
        for c, d in pairwise(line["points"]):
            v = _delta(c, d)
            det = _cross(u, v)
            if abs(det) < 1e-9:
                continue
            w = _delta(a, c)
            t, s = _cross(w, v) / det, _cross(w, u) / det
            if 0 <= t <= 1 and 0 <= s <= 1:
                distance = math.dist(xy, (a[0] + t * dx, a[1] + t * dy))
                if distance <= radius:
                    yield distance, round(math.degrees(math.atan2(dx, -dy)), 2) % 180


def _matches(roads, index, name, cls):
    return (isinstance(index, int) and 0 <= index < len(roads)
            and roads[index][:2] == [name, cls])


def _structure(item, roads, lines):
    kind = item["kind"].lower()
    form = "culvert" if "culvert" in kind else "girder" if "tee beam" in kind else "unknown"
    evidence = [f"MassDOT {item['id']} {item['category']}, {item['kind']}, "
                f"length_raw={item['length_raw']} (units unverified)", _CREDIT]
    hits = []
    water = item["crosses"].upper().replace("PLUMB BROOK", "PLUM BROOK")
    for _, index, name, cls in item["roads"]:
        if not name or not _matches(roads, index, name, cls):
            continue
        if name.split()[0].upper() not in item["carries"].upper().split():
            continue
        for line in lines:
            if line.get("name") and line["name"].upper() in water:
                for distance, angle in _hits(roads[index], line, item["xy"], 20):
                    hits.append((distance, index, angle, line["id"]))
    index = angle = None
    if hits:
        distance, index, angle, channel = min(hits)
        evidence.append(f"Road {index} intersects {channel} {distance:.2f} m from point")
        if any(i != index and d <= distance + 1 for d, i, _, _ in hits):
            index = angle = None
            evidence.append("Ambiguous split road")
    else:
        evidence.append("No verified local road/channel intersection within 20 m")
    plan = {
        "culvert": "Retain road fill around a clear barrel. Verify portals and invert.",
        "girder": "Check tee-beam soffit and abutments before cutting back fill.",
        "unknown": "Inspect structural form before selecting a deck or barrel.",
    }[form]
    return dict(id=item["id"], status="review", evidence=evidence, form=form,
                road_index=index, bearing_deg=angle, span_m=None,
                notes=f"{item['carries']} over {item['crosses']}. {plan} "
                      "Keep road grade and separate collision from bed. Verify clear span.")


def _candidate(item, roads, lines):
    index, name, cls = item["road"], item["roadName"], item["roadClass"]
    line = lines.get(item["line"])
    matched = (line and _matches(roads, index, name, cls)
               and next(_hits(roads[index], line, item["xy"], 1), None) is not None)
    distance, nearest = item["nearest"]
    evidence = [_CREDIT, f"Nearest inventory {nearest} at {distance:g} m",
                "Intersection reproduced within 1 m" if matched else "Alignment unresolved"]
    target = name or "unnamed way (check path or trail)"
    check = "seasonal ditch or pipe" if line and line["arc"] == 5 else "buried or open crossing"
    return dict(id=item["id"], status="review", evidence=evidence, disposition="inspect",
                notes=f"Possible inventory omission on {target} (road {index}) at "
                      f"{item['line']}. Inspect for {check} and nearby split ways. No build.")


def build(atlas):
    """Return only south decisions, using neighbours of any ownership."""
    try:
        roads = json.loads(_MAP.read_text(encoding="utf-8"))["roads"]
    except (OSError, ValueError, KeyError):
        roads = []
    lines = {s["id"]: s for s in atlas.get("streams", [])}
    profiles = {key: _profile(s) for key, s in lines.items()}
    nodes = defaultdict(list)
    crossings = defaultdict(list)
    for line in lines.values():
        for xy, end in _ends(line):
            nodes[xy].append((line, end))
    for item in atlas.get("candidates", []):
        crossings[item["line"]].append(item["id"])

    def owned(group):
        return (r for r in atlas.get(group, []) if r["owner"] == "south")

    return [
        *(_stream(s, profiles, nodes, crossings[s["id"]]) for s in owned("streams")),
        *(_area(a, nodes) for a in owned("areas")),
        *(_structure(b, roads, lines.values()) for b in owned("structures")),
        *(_candidate(c, roads, lines) for c in owned("candidates")),
    ]
