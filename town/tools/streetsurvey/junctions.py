"""Inventory inferred road junctions. Run with --root WORKSPACE --out DIRECTORY."""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

GAP = 3  # metres, review only


def flow(tags, forward):
    value = tags.get("oneway")
    if value is None and (tags.get("junction") == "roundabout"
                          or tags.get("highway") == "motorway"):
        value = "yes"
    if value in ("yes", "1", "true", "-1"):
        outbound = forward != (value == "-1")
        return not outbound, outbound
    if value in ("no", "0", "false"):
        return True, True
    return None, None


def grade(tags):
    for key in ("bridge", "tunnel"):
        if tags.get(key, "no") != "no":
            return key + str(tags.get("layer", ""))
    return str(tags.get("layer", 0))


def key(p):
    return f"{p[0]:.1f},{p[1]:.1f}@{p[2]}"


def cells(a, b, pad=0):
    def span(x, y):
        return range(math.floor((min(x, y)-pad)/32), math.floor((max(x, y)+pad)/32)+1)
    for i in span(a[0], b[0]):
        for j in span(a[1], b[1]):
            yield i, j


def misses(graph, segments):
    grid = defaultdict(list)
    for a, b, road in segments:
        for cell in cells(a, b):
            grid[cell].append((a, b, road))
    for p, edges in sorted(graph.items()):
        if len(edges) != 1:
            continue
        source = next(iter(edges.values()))[0]
        nearest = {}
        for cell in cells(p, p, GAP):
            for a, b, road in grid[cell]:
                if road == source or a[2] != p[2]:
                    continue
                dx, dz = b[0]-a[0], b[1]-a[1]
                t = ((p[0]-a[0])*dx + (p[1]-a[1])*dz)/(dx*dx + dz*dz)
                t = min(1, max(0, t))
                gap = math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dz)
                if gap <= GAP:
                    item = (gap, key(a), key(b))
                    nearest[road] = min(item, nearest.get(road, item))
        for road, (gap, a, b) in sorted(nearest.items()):
            yield dict(endpoint=key(p), road_id=source, target_id=road,
                       segment=[a, b], gap_m=round(gap, 4))


def inventory(rows, survey):
    graph = defaultdict(dict)
    roads, segments = {}, []
    motor = ((i, row) for i, row in enumerate(rows) if row[1] >= 0)
    for (i, (name, kind, coords)), way in zip(motor, survey["wayIds"], strict=True):
        tags = survey["tags"].get(str(way), {}) if way else {}
        roads[i] = dict(way_id=way or None, name=name or None, kind=kind,
                        highway=tags.get("highway"), junction=tags.get("junction"),
                        oneway=tags.get("oneway"))
        points = [(x or 0, z or 0, grade(tags))
                  for x, z in zip(coords[::2], coords[1::2], strict=True)]
        for a, b in zip(points, points[1:]):
            if a == b:
                continue
            segments.append((a, b, i))
            for p, q in ((a, b), (b, a)):
                graph[p].setdefault(q, (i, *flow(tags, p == a)))

    nodes = []
    for p, edges in sorted(graph.items()):
        if len(edges) < 3:
            continue
        legs = []
        for q, (i, inbound, outbound) in edges.items():
            angle = math.degrees(math.atan2(q[0]-p[0], p[1]-q[1]))
            legs.append(dict(road_id=i, neighbor=key(q), bearing=round(angle % 360, 4) % 360,
                             inbound=inbound, outbound=outbound, **roads[i]))
        legs.sort(key=lambda leg: (leg["bearing"], leg["road_id"], leg["neighbor"]))
        nodes.append(dict(key=key(p), x=p[0], z=p[1], leg_count=len(legs), approaches=legs))
    return dict(
        attribution=survey["origin"], controlsDate=survey.get("controlsDate"),
        geometry_date=None, position_error_m=None, coordinate_step_m=0.1,
        nearest_grid_max_error_m=math.sqrt(2)*0.05,
        coordinates="x=(longitude+72.515)*82350, z=(42.39-latitude)*111090 metres",
        coverage=[
            "src/map.json kind >= 0, road_id is row index. src/road-survey.json wayIds in motor order.",
            "Grid error assumes nearest rounding only. Absolute accuracy unknown.",
            "Inferred shared vertices only. No original road node IDs or grade tags in snapshot.",
            "Rounding can join distinct nodes. Separate grades can split structure ends.",
            "First record per coincident edge. Roundabout and divided nodes stay separate.",
            "Bearing outward clockwise from north to next vertex. Null means unknown.",
            "Flow from oneway or implicit motorway/roundabout only. No access or turn rules.",
            "controlsDate dates controls only. No controls, physical posts or sign meanings inferred.",
            "Near misses are dangling ends near another road, never snapped."],
        roads=roads, junctions=nodes, near_limit_m=GAP, near_misses=list(misses(graph, segments)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    def read(name):
        return json.loads((args.root / "src" / name).read_text(encoding="utf8"))

    result = inventory(read("map.json")["roads"], read("road-survey.json"))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "junctions.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
