"""Central Amherst decisions for waterfleet atlas v1 (2026-12-28).

MassDEP 1:25,000 hydrography clipped to MassGIS Amherst. Heights are game
terrain in metres, including fills. Widths are prototype full ribbon widths
below survey resolution, never bank or invert measurements. No aerial or
field verification. Road hints and lake overlap checks use src/map.json
(16f87f29 snapshot, © OpenStreetMap contributors, ODbL 1.0,
https://www.openstreetmap.org/copyright). No map I/O during build.
"""

from collections import defaultdict
from math import dist, isfinite
from statistics import median


# At least one exterior MassDEP vertex inside the indexed game lake.
# Do not stamp another surface even when the shorelines disagree.
_EXISTING_LAKES = {
    "P1806.0": 108, "P3146.0": 109, "P4664.0": 101, "P4670.0": 100,
    "P6616.0": 219, "P6915.0": 222, "P7362.0": 229,
}

# Local layout constraints from the atlas and its adjoining reaches.
_REACH_NOTES = {
    "L15456.0": "Check the side slope across the terrain hump before fitting a bed.",
    "L10426.0": "Check the steep cross slope at the Adams head. Avoid tracing the high bank.",
    "L15819.0": "Check the outlet of pond P6918.0 before joining L15456.0.",
    "L14400.2": "Check buried drainage through campus. Keep clipped fragments separate.",
    "L14400.0": "Do not bridge the town clip gap to L14400.2.",
    "L14846.0": "Check the P1806.0 outlet and seasonal connection to Fort River.",
    "L15223.0": "Join Amethyst Brook at the Fort River head. Check X051 for fill.",
    "L15873.0": "Amethyst enters Fort River with Adams Brook at their common low end.",
}


def _valid_section(row):
    return (isinstance(row, (list, tuple)) and len(row) == 7
            and all(isinstance(h, (int, float)) and isfinite(h) for h in row))


def _profile(line):
    """Require agreement between end windows and the broad terrain trend."""
    rows = line.get("survey") or []
    if len(rows) < 3 or not all(map(_valid_section, rows)):
        return 0, [], "Insufficient or invalid survey."
    # Reject a single high centre sample across a section. The outer ±12 m
    # can already be on the valley wall. Use separate longitudinal windows
    # so a single bad endpoint cannot reverse a well sampled tributary.
    z = [median(p[3:6]) for p in rows]
    k = max(1, len(z) // 10)
    third = len(z) // 3
    drop = median(z[:k]) - median(z[-k:])
    trend = median(z[:third]) - median(z[-third:])
    evidence = [f"{len(z)} sections, inner median start minus end {drop:.2f} m, "
                f"outer thirds {trend:.2f} m"]
    if abs(drop) < 0.4 or abs(trend) < 0.2 or drop * trend <= 0:
        return 0, evidence, "Flat or conflicting grades. Hold flow pending outlet checks."
    direction = 1 if drop > 0 else -1
    low = float("inf")
    rise = 0
    for i in range(len(z))[::direction]:
        low = min(low, z[i])
        if z[i] - low > rise:
            rise = z[i] - low
            peak = rows[i][:2]
    warning = ""
    if rise >= 1:
        warning = f"Downstream terrain rises {rise:.2f} m near {peak}. Check fill and bed."
    elif len(rows) < 5 or abs(drop) < 1 or abs(drop) < 0.001 * line.get("length", 0):
        warning = "Sparse or weak grade. Check levels."
    return direction, evidence, warning


def _ends(line):
    points = line.get("points") or line.get("survey") or []
    return [tuple(points[i][:2]) for i in (0, -1)] if points else []


def _stream(line, profile, junctions, crossings):
    direction, evidence, warning = profile
    arc = line["arc"]
    name = line.get("name") or ""
    evidence = [f"MassDEP arc {arc} {name}".strip(), *evidence]
    notes = []
    ends = _ends(line)
    if arc not in (4, 5) or line.get("protected") or name.casefold() == "mill river":
        return dict(status="protect", evidence=evidence, direction=0, width_m=None,
                    regime="protected", notes="Retain existing channel and collision.")
    if len(set(ends)) < 2:
        direction, warning = 0, "Missing or coincident endpoints."
    feeders = []
    if direction:
        start, finish = ends[::direction]
        for point, label in ((start, "upstream"), (finish, "downstream")):
            others = sorted((key, other_name, incoming) for key, other_name, incoming
                            in junctions[point] if key != line["id"])
            if others:
                evidence.append(label + " junction with " + ", ".join(
                    f"{key} {other_name}".strip() for key, other_name, _ in others))
            if point == start:
                feeders = [key for key, _, incoming in others if incoming is True]
            elif others and all(incoming is True for _, _, incoming in others):
                notes.append("No mapped outflow at junction. Check for a sink.")
            if (point == start and len(others) >= 2
                    and all(incoming is False for _, _, incoming in others)):
                # A common source is possible, but do not drive a suspected
                # tributary away from a confluence on terrain evidence alone.
                notes.append("All reaches point away from this junction. Verify the outlet.")
                direction = 0
    # Conservative size classes. Keep the Adams trunk wider at both
    # Heatherstone joins. Amethyst is the other main Fort headwater.
    if arc == 5:
        width = 1.0
        notes.append("Seasonal drainage only. Default dry and retain road grade.")
    elif name == "Amethyst Brook":
        width = 4.0
    elif name == "Adams Brook":
        width = 3.5 if len(feeders) >= 2 else 2.5
    else:
        width = 2.0 if name or len(feeders) >= 2 else 1.5
    evidence.append(f"Prototype width class, {len(feeders)} supported incoming reaches")
    if warning:
        notes.append(warning)
    if crossings:
        notes.append("Check openings at " + ", ".join(sorted(crossings)) + ". Keep road fill intact.")
    if line["id"] in _REACH_NOTES:
        notes.append(_REACH_NOTES[line["id"]])
    return dict(status="review" if notes else "ready", direction=direction,
                width_m=width, regime="intermittent" if arc == 5 else "flowing",
                evidence=evidence, notes=" ".join(notes) or
                "Fit a separate bed and share water level at connected endpoints.")


def _area(area):
    rings = area.get("rings") or []
    code = area["code"]
    name = (area.get("name") or "").casefold()
    evidence = [f"MassDEP area {code}, minor {area.get('minor')}, {len(rings)} rings"]
    lake = _EXISTING_LAKES.get(area["id"])
    if lake is not None:
        evidence.append(f"Exterior overlaps src/map.json lake at areas[{lake}]")
    if (lake is not None or name in ("campus pond", "mill river") or area.get("protected")
            or code not in (1, 2, 6) or not rings
            or any(len(r) < 4 or r[0] != r[-1] for r in rings)):
        return dict(status="protect", treatment="protected", evidence=evidence,
                    notes="Preserve existing geometry. Reconcile source outlines before meshing.")
    if code == 2:
        treatment = "wetland"
        note = "Use a shallow vegetation mask without continuous open water."
    elif code == 6 and ("river" in name.split() or area.get("minor") == 412):
        treatment = "river"
        note = "Match graded edges to adjoining reaches and avoid overlapping ribbons."
    else:
        treatment = "open"
        note = "Fit still water to the local shore and check outlet elevation."
    return dict(status="ready", treatment=treatment, evidence=evidence,
                notes=note + " Preserve all interior holes.")


def _candidate(item, nearby, line):
    road = item["road"]
    kind = "trail/path" if item["roadClass"] < 0 else "road"
    evidence = [f"Game {kind} {road}, class {item['roadClass']} intersects {item['line']}"]
    if item.get("nearest"):
        distance, key = item["nearest"]
        evidence.append(f"Nearest inventory point {key} at {distance} m")
    notes = [f"Inspect {item.get('roadName') or kind} [{road}] for a missing opening, "
             "buried drain or offset. Keep grade and collision. No automatic construction."]
    if line and line.get("survey") and all(map(_valid_section, line["survey"])):
        rows = line["survey"]
        i = min(range(len(rows)), key=lambda j: dist(rows[j][:2], item["xy"]))
        if 2 <= i < len(rows) - 2:
            delta = rows[i][4] - (rows[i-2][4] + rows[i+2][4]) / 2
            evidence.append(f"Centre terrain {delta:+.2f} m vs flanking sample mean (±2 stations)")
            if delta > 0.6:
                notes.append("Possible fill. Locate inlet and outlet before sizing a separate bore.")
    peers = sorted(c["id"] for c in nearby if c["id"] != item["id"]
                   and dist(c["xy"], item["xy"]) <= 15)
    if peers:
        notes.append("Check for a shared opening with " + ", ".join(peers) + ".")
    return dict(status="review", disposition="inspect", evidence=evidence,
                notes=" ".join(notes))


def _structure(item):
    # No central inventory points in v1. A future ownership change must
    # never turn a nearby road hint or source length into verified geometry.
    return dict(status="protect", form="unknown", road_index=None, bearing_deg=None,
                span_m=None, evidence=[f"MassDOT {item['id']} {item.get('kind', '')}".strip()],
                notes="Retain crossing. Verify alignment, span units and opening before replacement.")


def build(atlas):
    """Return only central decisions, using all owners for junction context."""
    lines = {r["id"]: r for r in atlas.get("streams", [])}
    profiles = {}
    junctions = defaultdict(list)
    by_line = defaultdict(list)
    for key, line in lines.items():
        profiles[key] = _profile(line)
        direction = profiles[key][0]
        for point, sign in zip(_ends(line), (-1, 1)):
            incoming = sign == direction if direction else None
            junctions[point].append((key, line.get("name") or "", incoming))
    for c in atlas.get("candidates", []):
        by_line[c["line"]].append(c)

    records = []
    for group in ("streams", "areas", "structures", "candidates"):
        for row in atlas.get(group, []):
            if row["owner"] != "central":
                continue
            key = row["id"]
            if group == "streams":
                fields = _stream(row, profiles[key], junctions, [c["id"] for c in by_line[key]])
            elif group == "areas":
                fields = _area(row)
            elif group == "structures":
                fields = _structure(row)
            else:
                fields = _candidate(row, by_line[row["line"]], lines.get(row["line"]))
            records.append({"id": key, **fields})
    return records
