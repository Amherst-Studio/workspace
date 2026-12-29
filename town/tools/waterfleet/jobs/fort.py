"""Fort River decisions for the 2026-12-28 Amherst water atlas.

MassDEP 1:25,000 lines and polygons, MassDOT bridge inventory and game
terrain profiles. Road axes from src/map.json at 16f87f29, © OpenStreetMap
contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright).
No imagery, invert or field checks. Six-metre lateral samples cannot resolve
small channels. Widths are full prototype priors with a modest adjustment
for bilateral relief, never measured bank lines. Road bearings follow vertex
order. Inventory lengths have unverified units and are not clear spans.
"""

from collections import defaultdict, deque
import json
from math import atan2, cos, degrees, dist, isfinite, radians, sin
from pathlib import Path
from statistics import median


_MAP = Path(__file__).resolve().parents[4] / "src" / "map.json"


def _network(atlas):
    """Trace upstream from the wide Fort, collapsing only on-line open pools."""
    pools = {}
    outlets = set()
    joins = defaultdict(list)
    ends = {tuple(p) for line in atlas["streams"]
            for p in (line["points"][0], line["points"][-1])}
    for area in atlas["areas"]:
        if area["code"] != 6:
            continue
        contacts = ends.intersection(map(tuple, area["rings"][0]))
        for point in contacts:
            joins[point].append(area["id"])
            if area["name"] == "Fort River" and area["minor"] == 412:
                outlets.add(point)
            elif area["minor"] == 421:
                pools[point] = area["id"]

    edges = defaultdict(set)
    for line in atlas["streams"]:
        start, end = (tuple(line["points"][i]) for i in (0, -1))
        for point in (start, end):
            joins[point].append(line["id"])
        if line["name"] == "Fort River":
            a, b = pools.get(start, start), pools.get(end, end)
            edges[a].add(b)
            edges[b].add(a)

    rank = dict.fromkeys(outlets, 0)
    queue = deque(outlets)
    while queue:
        node = queue.popleft()
        for neighbor in edges[node]:
            if neighbor not in rank:
                rank[neighbor] = rank[node] + 1
                queue.append(neighbor)
    return joins, {p: rank.get(pools.get(p, p)) for p in ends}


def _record(item, status, evidence, notes, **fields):
    return dict(id=item["id"], status=status, evidence=evidence, notes=notes, **fields)


def _stream(line, joins, ranks):
    main = line["name"] == "Fort River"
    seasonal = line["arc"] == 5
    regime = {4: "flowing", 5: "intermittent"}.get(line["arc"], "protected")
    start, end = (tuple(line["points"][i]) for i in (0, -1))
    first, last = ranks[start], ranks[end]

    def contacts(point):
        return ", ".join(sorted(set(joins[point]) - {line["id"]})) or "none"

    evidence = [f"MassDEP arc {line['arc']} · {line['length']} m",
                "Start contacts " + contacts(start),
                "End contacts " + contacts(end)]
    rows = line["survey"]
    if (regime == "protected" or len(rows) < 2 or start == end
            or any(len(p) != 7 or not all(map(isfinite, p)) for p in rows)
            or tuple(rows[0][:2]) != start or tuple(rows[-1][:2]) != end):
        return _record(line, "protect", evidence, "Check survey coverage and arc before use.",
                       direction=0, width_m=None, regime="protected")

    # Disjoint windows suppress isolated road crowns without averaging
    # through a whole short reach. Check raw ends independently.
    n = min(4, len(rows) // 2)
    drop = median(p[4] for p in rows[:n]) - median(p[4] for p in rows[-n:])
    raw = rows[0][4] - rows[-1][4]
    relief = median(min(p[3], p[5]) - p[4] for p in rows)
    evidence.append(f"Centre drop in listed order {raw:.2f} m, {n}-sample "
                    f"median drop {drop:.2f} m, lower 6 m flank relief {relief:.2f} m")
    direction = 0
    notes = []
    if main and first is not None and last is not None and first != last:
        direction = 1 if first > last else -1
        evidence.append(f"Fort links to wide river {first} to {last}, through open pools")
    elif not main and (first is None) != (last is None):
        # A branch touching the trunk is an inlet only with downhill support.
        toward = 1 if first is None else -1
        if raw * toward > 0 and drop * toward > 0:
            direction = toward
            evidence.append("Tributary falls toward connected Fort node")
    elif raw * drop > 0 and abs(drop) >= 0.2 and line["length"] >= 6:
        direction = 1 if drop > 0 else -1

    weak = (n < 2 or drop * direction < 0.2 or raw * direction < 0.2
            or abs(drop - raw) > 0.75)
    if weak:
        notes.append("Weak or conflicting slope support. Check pool levels and road "
                     "fill before grading a separate bed.")
    if not direction:
        notes.append("Hold flow unresolved.")
    if seasonal:
        notes.append("Seasonal swale only. Keep dry outside runoff events.")
    if main:
        notes.append("Match stage through pool and wetland joins without flooding masks.")
    if line["id"] == "L15256.0":
        notes.append("Keep Route 9 grade at A08005 independent of bed.")
    if line["id"] == "L14845.0":
        notes.append("Join Adams and Amethyst brooks. Check Pelham Road slab clearance.")
    if not notes:
        notes.append("Blend tributary into receiving water at common stage.")

    # Flat floodplains may be broad. Only narrow the trunk when *both*
    # sides rise, and keep dimensions on the same scale at each join.
    confined = max(0.0, min(1.0, relief / 0.5))
    width = 10 - 2 * confined if main else (1.2 if seasonal else 3) + confined
    evidence.append("Prototype width from channel class and paired 6 m flanks")
    return _record(line, "review" if weak or seasonal else "ready", evidence,
                   " ".join(notes), direction=direction, width_m=round(width, 2),
                   regime=regime)


def _area(area):
    code, minor = area["code"], area["minor"]
    treatment = {1: "open", 2: "wetland", 6: "open"}.get(code, "protected")
    if code == 6 and minor == 412:
        treatment = "river"
    notes = {
        "river": "Join the linear Fort at the upstream neck. Vary stage along the "
                 "channel. Retain Hop Brook mouth and #225 crossing clearances.",
        "wetland": "Preserve marsh mask and ground relief. No permanent deep sheet.",
        "open": "Use a local pool stage. Trim entering ribbons at the shoreline.",
        "protected": "Hold unknown hydrography class.",
    }[treatment]
    status = "protect" if treatment == "protected" else "ready"
    if code == 6 and minor not in (412, 421):
        status = "review"
        notes += " Verify water type and permanence."
    if area["id"] == "P642.0":
        notes += " Tie L20136 and L20599 to one pool level despite DEM reversal."
    evidence = [f"MassDEP {code}/{minor}, {area['area']} m², {len(area['rings'])-1} holes"]
    return _record(area, status, evidence, notes + " Keep all interior rings.",
                   treatment=treatment)


def _axis(roads, index, name, road_class, xy):
    if not roads or not 0 <= index < len(roads):
        return None
    actual, kind, coords = roads[index]
    if (actual, kind) != (name, road_class):
        return None
    points = list(zip(coords[::2], coords[1::2]))
    best = None
    for (x, y), (u, v) in zip(points, points[1:]):
        dx, dy = u - x, v - y
        if not dx and not dy:
            continue
        t = ((xy[0]-x)*dx + (xy[1]-y)*dy) / (dx*dx + dy*dy)
        t = min(1, max(0, t))
        gap = dist(xy, (x+t*dx, y+t*dy))
        if best is None or gap < best[0]:
            best = gap, (x+t*dx, y+t*dy), round(degrees(atan2(dx, -dy)) % 360, 2) % 360
    return best


_CARRIED = {
    "A08003": "South Pleasant Street",  # Route 116 transitions to West St
    "A08004": "South East Street",
    "A08005": "Belchertown Road",
    "A08006": "Pelham Road",
}
_TRAIL = "Norwottuck Rail Trail"
_PLANS = {
    "A08003": "Check Route 116 name transition to West Street and both banks across "
              "the South Pleasant segment join before seating girders.",
    "A08004": "Retain #225 reference and road grade. Survey both Fort banks across "
              "2042/4742 and preserve Hop Brook mouth. Replace only blocking fill "
              "and its collider with a load-bearing culvert roof, sidewalls and "
              "continuous bed. Keep bore clear and test driving and swimming.",
    "A08005": "Fit box girders across the 1837/2046 join after checking skew and soffit.",
    "A08006": "Check slab seats on both banks and clearance below Pelham Road.",
    "A08014": "Carry bikes above Snell Street. Retain road clearance and separate collision.",
    "A08015": "Trail over South East Street, separate from A08004. Road 4669 is "
              "below. Trace missing trail approach from A08031 before fitting girders.",
    "A08021": "Locate House Pond Brook independently before sizing the pedestrian span.",
    "A08031": "Preserve Norwottuck deck truss and check against #225. Trail 7728 stops short. "
              "Verify continuation toward A08015 and bank seats before replacement.",
}


def _intercepts(origin, angle, paths):
    """Signed chainages on the local tangent, not measured spans.

    Use half-open segments so a shared vertex counts once. Reject distant
    intersections beyond the immediate crossing neighborhood.
    """
    dx, dy = sin(radians(angle)), -cos(radians(angle))
    for key, points in paths:
        for a, b in zip(points, points[1:]):
            ax, ay = a[0] - origin[0], a[1] - origin[1]
            bx, by = b[0] - origin[0], b[1] - origin[1]
            left, right = dx * ay - dy * ax, dx * by - dy * bx
            if (left > 0) == (right > 0):
                continue
            t = left / (left - right)
            offset = dx * (ax + t * (bx - ax)) + dy * (ay + t * (by - ay))
            if abs(offset) <= 40:
                yield key, round(offset, 2)


def _structure(item, roads, atlas):
    key = item["id"]
    kind = item["kind"].lower()
    form = next((word for word in ("culvert", "truss", "girder", "slab")
                 if word in kind), "unknown")
    evidence = [f"MassDOT {item['ref']} {item['kind']}, raw length {item['length_raw']}",
                f"{item['carries']} over {item['crosses']}"]
    offset_warning = ""
    options = []
    for hint, index, name, road_class in item["roads"]:
        if key not in _PLANS or name != _CARRIED.get(key, _TRAIL):
            continue
        axis = _axis(roads, index, name, road_class, item["xy"])
        if axis and abs(axis[0] - hint) <= 0.5:
            options.append((axis[0], index, axis[2], name, axis[1]))
    index = bearing = None
    if options:
        gap, choice, angle, name, origin = min(options)
        evidence.append(f"OSM {name} {choice} offset {gap:.2f} m")
        if gap <= 6:
            index, bearing = choice, angle
            if item["crosses"].startswith("WATER"):
                target = item["crosses"].removeprefix("WATER ")
                paths = [(p["id"], p["points"]) for p in atlas["streams"]
                         if p["name"].upper() == target]
                paths.extend((p["id"], ring) for p in atlas["areas"]
                             if p["name"].upper() == target for ring in p["rings"])
                hits = sorted(_intercepts(origin, angle, paths))
                if hits and min(abs(value) for _, value in hits) > 6:
                    offset_warning = (" Mapped water is offset. Locate the opening on "
                                      "the road at the channel after checking the offset.")
                evidence.append(f"Local tangent intersections relative to road "
                                f"projection (m) {hits}" if hits else
                                "No matching mapped water intersection within 40 m")
    if index is None:
        evidence.append("No verified carried axis within 6 m")
    status = "protect" if key in ("A08004", "A08015", "A08031") else "review"
    notes = _PLANS.get(key, "Verify carried route.") + " Confirm units and clear span."
    return _record(item, status, evidence, notes + offset_warning, form=form, road_index=index,
                   bearing_deg=bearing, span_m=None)


def _candidate(item, roads):
    axis = _axis(roads, item["road"], item["roadName"], item["roadClass"], item["xy"])
    label = item["roadName"] or "unnamed path"
    evidence = [f"{item['line']} intersects {label} {item['road']}",
                f"Nearest inventory {item['nearest']}"]
    if axis:
        evidence.append(f"Road offset {axis[0]:.2f} m")
    notes = ("Check path continuity and possible missing ford or drain."
             if item["roadClass"] < 0 else
             "Inspect both verges for an omitted culvert and check ditch connectivity.")
    return _record(item, "review", evidence, notes + " No construction from point alone.",
                   disposition="inspect")


def build(atlas):
    """Return new decision records in atlas order, using all owners for joins."""
    roads = None
    if (atlas["structures"] or atlas["candidates"]) and _MAP.is_file():
        with _MAP.open(encoding="utf-8") as source:
            roads = json.load(source)["roads"]
    joins, ranks = _network(atlas)
    builders = {
        "streams": lambda item: _stream(item, joins, ranks),
        "areas": _area,
        "structures": lambda item: _structure(item, roads, atlas),
        "candidates": lambda item: _candidate(item, roads),
    }
    return [builder(item) for group, builder in builders.items()
            for item in atlas[group] if item["owner"] == "fort"]
