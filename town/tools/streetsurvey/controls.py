"""Read-only review: controls.py --rules RoadRules.json [--massdot FILE|live].
Distances are planar residuals in game metres, not survey accuracies.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from math import dist, hypot
from pathlib import Path
import sys
from urllib.request import urlopen

SRC = Path(__file__).resolve().parents[3] / "src"
URL = ("https://gis.massdot.state.ma.us/arcgis/rest/services/Assets/SignsSignals/"
       "MapServer/0/query?f=geojson&outSR=4326&geometry=-72.64,42.27,-72.258,42.466"
       "&inSR=4326&geometryType=esriGeometryEnvelope&outFields=*&where=1%3D1")
KINDS = {"stop": 1, "give_way": 2, "traffic_signals": 3}


def nearest(p, rows):
    return min(((round(dist(p, r[:2]), 3), i) for i, r in enumerate(rows)),
               default=(None, None))


def network(roads, survey):
    # Only the ordered prefix has OSM identity. Keep both incoming tangents
    # at interior vertices, excluding prohibited movements.
    legs = defaultdict(list)
    names = defaultdict(set)
    for i, way in enumerate(survey["wayIds"]):
        name, _, xy = roads[i]
        t = survey["tags"].get(str(way), {})
        one = t.get("oneway", "yes" if t.get("junction") in ("roundabout", "circular") else "")
        line = list(zip(xy[::2], xy[1::2]))
        for a, b in zip(line, line[1:]):
            length = dist(a, b)
            if not length:
                continue
            for p, q, direction, blocked in (
                (b, a, "forward", one == "-1"),
                (a, b, "backward", one in ("yes", "true", "1")),
            ):
                if name:
                    names[p].add(name)
                if not blocked:
                    legs[p].append((i, direction, (p[0]-q[0])/length, (p[1]-q[1])/length))
    return legs, names


def audit(roads, survey, posts, rules, geo):
    ways = survey["wayIds"]
    legs, names = network(roads, survey)
    nodes = {n: ((x, z), t) for n, x, z, t in survey["points"] if t.get("highway") in KINDS}
    bars = rules["bars"]
    by_node = defaultdict(list)
    groups = defaultdict(list)
    controls, hardware, approaches, sites = [], [], [], []
    objects = [(x, z) for _, x, z in posts]
    for j, b in enumerate(bars):
        x, z, u, v, _, k, g, phase, i, n, span, allway, reach, *other = b
        issues = []
        if not 0 <= i < len(ways):
            raise ValueError(f"unknown road on bar {j}")
        if n in nodes:
            by_node[n].append(j)
            p, t = nodes[n]
            if KINDS[t["highway"]] != k:
                issues.append("wrong kind")
            if t.get("stop") == "all" and not allway:
                issues.append("missing all-way plaque")
            if allway and t.get("stop") == "minor":
                issues.append("check all-way plaque")
            if dist(p, (x, z)) > 35:
                issues.append("distant source")
        else:
            issues.append("unknown source" if n > 0 else "local control")
        if k == 3:
            groups[g].append(j)
            if not g:
                issues.append("ungrouped")
        for h, a in enumerate(bars[:j]):
            if dist(a[:2], b[:2]) < 9 and a[2]*u + a[3]*v > .85:
                issues.append(f"overlap with {h}")
        controls.append(dict(bar=j, road=i, street=roads[i][0], way=ways[i], source=n,
                             point=b[:2], forward=b[2:4], kind=k, group=g, phase=phase,
                             allWay=allway, review=issues))
        base = [x+u*span-v*reach, z+v*span+u*reach]
        for index, anchor in enumerate([base, other] if other else [base]):
            role = "mesh anchor" if k == 3 and other else "secondary" if index else "base"
            d, h = nearest(anchor, objects)
            hardware.append(dict(bar=j, role=role, model=anchor, nearestPost=posts[h] if h is not None else None,
                                 postOffsetM=d))
    for ids in groups.values():
        if len({bars[j][7] for j in ids}) < 2:
            for j in ids:
                controls[j]["review"].append("single phase")
        if any(dist(bars[a][:2], bars[b][:2]) > 75 for a in ids for b in ids):
            for j in ids:
                controls[j]["review"].append("spread group")

    # A short road entirely inside a paired signal site is not another entry.
    paired = {nodes[b[9]][0]: b[6] for b in bars
              if b[5] == 3 and len(b) == 15 and b[9] in nodes}
    for n, (p, t) in nodes.items():
        k = KINDS[t["highway"]]
        direction = t.get("direction", t.get("traffic_signals:direction"))
        incoming = legs.get(p, [])
        selected = [l for l in incoming if direction in (None, "both", l[1])]
        # An undirected mid-block node or minor stop does not establish priority.
        ambiguous = (not direction and t.get("stop") != "all" and len(incoming) > 1
                     and (k != 3 or len(incoming) < 3))
        if direction in ("forward", "backward") and len(selected) > 1:
            ambiguous = True
        special = k == 3 and t.get("traffic_signals") not in (None, "signal", "traffic_lights")
        used = set()
        for i, side, u, v in selected:
            def fits(b):
                return (b[8] == i and b[2]*u+b[3]*v > .75
                        and dist(b[:2], p) <= 35)

            hits = [j for j in by_node[n] if fits(bars[j])]
            used.update(hits)
            nearby = [j for j, b in enumerate(bars) if b[9] != n and fits(b)]
            xy = roads[i][2]
            ends = tuple(xy[:2]), tuple(xy[-2:])
            internal = (p in paired and p in ends and 0 < dist(*ends) < 33
                        and all(paired.get(e) == paired[p] for e in ends))
            if internal:
                action = "check internal bar" if hits else "internal link"
            elif special or ambiguous or len(hits) > 1:
                action = "unresolved"
            elif not hits:
                action = "check source/cluster" if nearby else "check missing"
            elif bars[hits[0]][5] != k:
                action = "check replacement"
            else:
                action = "matched"
            approaches.append(dict(node=n, streets=sorted(names[p]), road=i, way=ways[i],
                                   street=roads[i][0], direction=side, forward=[u, v],
                                   expectedKind=None if ambiguous or special or internal else k, bars=hits, nearby=nearby,
                                   action=action, confidence="low" if action == "unresolved" or not hits else "medium"))
        if not selected:
            q = min(names, key=lambda a: dist(a, p), default=None)
            approaches.append(dict(node=n, action="unresolved", confidence="low",
                                   nearestStreets=sorted(names[q]), vertex=q,
                                   distanceM=dist(q, p) if q else None,
                                   reason="no aligned incoming vertex"))
        for j in by_node[n]:
            b = bars[j]
            dx, dz = b[0]-p[0], b[1]-p[1]
            controls[j].update(offsetM=[dx, dz], errorM=round(hypot(dx, dz), 3),
                               lateralM=round(dz*b[2]-dx*b[3], 3))
            if abs(controls[j]["lateralM"]) > 5 or dx*b[2]+dz*b[3] > 5:
                controls[j]["review"].append("check placement")
            if incoming and j not in used:
                controls[j]["review"].append("check road/direction")
        if k == 3 and len({bars[j][6] for j in by_node[n]}) > 1:
            for j in by_node[n]:
                controls[j]["review"].append("split group")

    # Street blades are labels. Compare with named vertices, never assign priority.
    junctions = [p for p in names if len(names[p]) >= 2]
    label_checks = []
    for h, sign in enumerate(rules.get("signs", [])):
        d, j = nearest(sign[:2], junctions)
        if j is not None and d <= 20:
            streets = sorted(names[junctions[j]])
            if not set(sign[6:8]) <= set(streets):
                label_checks.append(dict(sign=h, streets=streets, vertex=junctions[j], offsetM=d))
    signals = [j for j, b in enumerate(bars) if b[5] == 3]
    if geo.get("exceededTransferLimit") or geo.get("type") != "FeatureCollection":
        raise ValueError("incomplete or invalid MassDOT GeoJSON")
    for f in geo["features"]:
        if f["geometry"]["type"] != "Point":
            raise ValueError("expected WGS84 Point")
        lon, lat = f["geometry"]["coordinates"][:2]
        p = [(lon+72.515)*82350, (42.39-lat)*111090]
        t = f["properties"]
        d, h = nearest(p, [bars[j] for j in signals])
        sites.append(dict(id=f.get("id", t.get("OBJECTID")), signal=t.get("SIGNALID"),
                          location=t.get("DESCRIPTION"), type=t.get("SIGNAL_TYPE"),
                          updated=t.get("DATEUpdated"), point=p, barOffsetM=d,
                          nearestSignalBar=signals[h] if h is not None else None,
                          review=d is None or d > 50))
    return dict(counts=dict(nodes=len(nodes), bars=Counter(b[5] for b in bars),
                            labelReviews=len(label_checks), groups=len(groups), actions=Counter(a["action"] for a in approaches),
                            issues=Counter(s for c in controls for s in c["review"]),
                            sites=len(sites), distantSites=sum(s["review"] for s in sites)),
                osm=survey["origin"], controlsDate=survey["controlsDate"],
                coverage="Unknown outside mapped evidence. Vertex matches only. "
                         "Town of Amherst 2009 TRAFFIC_SIGN has no legend. MassDOT sites only. "
                         "Offsets include intentional setbacks. Review only.",
                ways=len(ways), posts=len(posts), nodes=nodes, approaches=approaches,
                bars=controls, groups=groups, modeledHardware=hardware, massdot=sites,
                labelReviews=label_checks,
                labels={key: rules.get(key, []) for key in ("signs", "marker", "oneWay")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules", required=True, help="RoadRules.json or - for stdin")
    parser.add_argument("--massdot", default="live", help="live or WGS84 GeoJSON path")
    args = parser.parse_args()
    live = args.massdot == "live"
    if live:
        with urlopen(URL, timeout=30) as response:
            geo = json.load(response)
    else:
        geo = json.loads(Path(args.massdot).read_bytes())
    rules = json.load(sys.stdin) if args.rules == "-" else json.loads(Path(args.rules).read_bytes())
    roads, survey, posts = [json.loads((SRC / (name+".json")).read_bytes())
                            for name in ("map", "road-survey", "traffic-posts")]
    result = audit(roads["roads"], survey, posts, rules, geo)
    result.update(rules=args.rules, siteSource=URL if live else args.massdot,
                  runUTC=datetime.now(timezone.utc).isoformat())
    json.dump(result, sys.stdout, indent=2, allow_nan=False)


if __name__ == "__main__":
    main()
