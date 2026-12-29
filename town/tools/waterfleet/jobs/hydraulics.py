"""Prototype low-flow profiles for Amherst waterfleet atlas v1.

MassDEP/MassGIS centre lines, MassDOT water crossing hints and six-metre
game terrain from the supplied 2026-12-28 snapshot. Candidate road data
derived from © OpenStreetMap contributors (ODbL 1.0). Coordinates are east
and south in metres. Only spatial job decisions supply width and direction.

Terrain is a layout constraint. We estimate a recessed stage, a separate
width-scaled bed and a rough Manning velocity, without changing grade or
claiming surveyed inverts, discharge, clearance or a collision solution.
Identical survey xy pairs share a stage and a bed, even across owners.
No proximity snapping across parallel channels or inference through lakes.
Inactive entries have empty samples so consumers cannot draw speculative
water. Arc 5 is dry in this scenario. Review large adjustments before use.
"""

from collections import defaultdict
from graphlib import CycleError, TopologicalSorter
from math import dist, isfinite, sqrt
from statistics import median


def _finite(value):
    return type(value) in (int, float) and isfinite(value)


def _exclusion(stream, record):
    if record is None:
        return "missing_record"
    if record.get("status") == "protect" or record.get("regime") == "protected":
        return "protected"
    if stream.get("arc") == 5 or record.get("regime") == "intermittent":
        return "intermittent_assumed_dry"
    if record.get("status") != "ready":
        return "not_ready"
    if stream.get("arc") != 4 or record.get("regime") != "flowing":
        return "unsupported_regime"
    direction = record.get("direction")
    if type(direction) is not int or direction not in (-1, 1):
        return "unresolved_direction"
    width = record.get("width_m")
    if not _finite(width) or width <= 0:
        return "invalid_width"
    rows = stream.get("survey")
    if not rows or len(rows) < 2:
        return "insufficient_survey"
    if any(len(row) != 7 or not all(map(_finite, row)) for row in rows):
        return "invalid_survey"
    if any(a[:2] == b[:2] for a, b in zip(rows, rows[1:])):
        return "duplicate_station"
    return None


def _remove_cycles(paths, channels):
    """Quarantine contradictory directions without losing adjacent branches."""
    while True:
        graph = TopologicalSorter()
        owners = defaultdict(set)
        for key, path in paths.items():
            for a, b in zip(path, path[1:]):
                graph.add(b, a)
                owners[a, b].add(key)
        try:
            graph.prepare()
            return
        except CycleError as error:
            cycle = error.args[1]
            for edge in zip(cycle, cycle[1:]):
                for key in owners[edge]:
                    channels[key]["flags"] = ["flow_cycle_review"]
                    paths.pop(key, None)


def _profile(rows, crossings, flags):
    # A lower bank can constrain stage, but one low offset may be in a
    # different drainage. Require support at both offsets on that side.
    heights = [min(c - 0.08, max(l12, l6) - 0.12, max(r6, r12) - 0.12)
               for _, _, l12, l6, c, r6, r12 in rows]
    chain = [0.0]
    for a, b in zip(rows, rows[1:]):
        chain.append(chain[-1] + dist(a[:2], b[:2]))

    # Mask possible deck/fill within one survey interval. Interpolate only
    # bracketed gaps, along the stream rather than across a bend.
    anchors = [i for i, row in enumerate(rows)
               if all(dist(row[:2], xy) > 15 for xy in crossings)]
    if len(anchors) < len(rows):
        flags.append("crossing_clearance_review")
        if not anchors or anchors[0] or anchors[-1] != len(rows) - 1:
            flags.append("unbracketed_crossing")
        for i, j in zip(anchors, anchors[1:]):
            if j > i + 1:
                for k in range(i + 1, j):
                    t = (chain[k] - chain[i]) / (chain[j] - chain[i])
                    heights[k] = heights[i] + t * (heights[j] - heights[i])
                if "crossing_interpolated" not in flags:
                    flags.append("crossing_interpolated")

    # Suppress isolated DEM pits and humps away from inventory points too.
    return [heights[0], *(median(heights[i-1:i+2])
                          for i in range(1, len(rows) - 1)), heights[-1]]


def _pool(paths, estimates):
    """Pool uphill neighbours until every downstream step is level or lower.

    Generalization of adjacent-violator pooling to a branching network.
    Each station gets one vote. This is a feasible smoothing heuristic on
    branches, not a least-squares guarantee. Every merge removes one block.
    """
    parent = {p: p for p in estimates}
    count = dict.fromkeys(parent, 1)
    stage = {p: median(values) for p, values in estimates.items()}
    edges = [(a, b) for path in paths.values() for a, b in zip(path, path[1:])]

    def root(p):
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    changed = True
    while changed:
        changed = False
        for a, b in edges:
            u, v = root(a), root(b)
            if stage[u] >= stage[v]:
                continue
            size = count[u] + count[v]
            stage[u] += (stage[v] - stage[u]) * count[v] / size
            count[u] = size
            parent[v] = u
            changed = True
    return {p: stage[root(p)] for p in parent}


def _samples(path, stage, depth, width, flags):
    samples = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        length = dist(a, p) + dist(p, b)
        slope = (stage[a] - stage[b]) / length
        # Rectangular hydraulic radius, rough natural channel n=0.045.
        # Bound the rendering speed. No invented minimum on level pools.
        radius = depth[p] / (1 + 2 * depth[p] / width)
        speed = radius ** (2 / 3) * sqrt(slope) / 0.045
        if speed > 2.5 and "speed_capped" not in flags:
            flags.append("speed_capped")
        scale = min(speed, 2.5) / dist(a, b)
        sample = [*p, stage[p] - depth[p], stage[p],
                  (b[0] - a[0]) * scale, (b[1] - a[1]) * scale, width]
        if not all(map(isfinite, sample)) or sample[2] >= sample[3]:
            raise ValueError(f"invalid hydraulic sample at {p}")
        samples.append(sample)
    return samples


def build(atlas, records):
    """Return a channel per atlas stream. No input mutation or file access."""
    streams = {s["id"]: s for s in atlas["streams"]}
    if len(streams) != len(atlas["streams"]):
        raise ValueError("duplicate stream id")
    decisions = {}
    for record in records:
        key = record["id"]
        if key in streams:
            if key in decisions:
                raise ValueError(f"duplicate decision for {key}")
            decisions[key] = record

    channels = {}
    paths = {}
    for key in sorted(streams):
        stream = streams[key]
        reason = _exclusion(stream, decisions.get(key))
        channels[key] = {"samples": [], "flags": [reason] if reason else [],
                         "active": False}
        if not reason:
            points = [tuple(row[:2]) for row in stream["survey"]]
            paths[key] = points[::decisions[key]["direction"]]
    _remove_cycles(paths, channels)

    water = [s["xy"] for s in atlas.get("structures", [])
             if s.get("crosses", "").startswith("WATER")]
    hints = defaultdict(list)
    for candidate in atlas.get("candidates", []):
        hints[candidate["line"]].append(candidate["xy"])

    estimates = defaultdict(list)
    depth = {}
    for key, path in paths.items():
        flags = channels[key]["flags"]
        flags.extend(["estimated_stage_and_bed", "manning_velocity_estimate"])
        rows = streams[key]["survey"]
        levels = _profile(rows, water + hints[key], flags)
        # Use the deeper bed at a confluence to avoid a sill at the mouth.
        d = min(1.5, max(0.12, 0.16 * sqrt(decisions[key]["width_m"])))
        for row, level in zip(rows, levels):
            p = tuple(row[:2])
            estimates[p].append(level)
            depth[p] = max(depth.get(p, 0), d)

    stage = _pool(paths, estimates)
    for key, path in paths.items():
        flags = channels[key]["flags"]
        if any(len(estimates[p]) > 1 for p in path):
            flags.append("shared_junction")
        rows = streams[key]["survey"]
        # Separate potential overbank/floating water from deep cuts under
        # fill. These are visual review tolerances in game metres.
        offsets = [stage[tuple(row[:2])] - row[4] for row in rows]
        if max(map(abs, offsets)) > 1:
            flags.append("grade_difference_over_1m_review")
        if max(offsets) > 0.3:
            flags.append("water_above_centre_over_30cm_review")
        if any(stage[tuple(r[:2])] > min(max(r[2:4]), max(r[5:])) + 0.15
               for r in rows):
            flags.append("possible_overbank_review")
        if any(stage[a] == stage[b] for a, b in zip(path, path[1:])):
            flags.append("level_pool")
        if stage[path[0]] == stage[path[-1]]:
            flags.append("no_net_drop_review")
        samples = _samples(path, stage, depth, decisions[key]["width_m"], flags)
        channels[key]["samples"] = samples[::decisions[key]["direction"]]
        channels[key]["active"] = True
    return channels
