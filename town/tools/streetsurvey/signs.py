"""Audit RoadRules furniture. Run signs.py --rules PATH > sign-fits.json."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from math import dist, hypot
from pathlib import Path

SRC = Path(__file__).resolve().parents[3] / "src"
ARRAYS = ("signs", "marker", "oneWay", "bars")
TOWN = {
    "source": "Town of Amherst 2009 Landbase, CC BY 4.0",
    "url": "https://www.arcgis.com/sharing/rest/content/items/8ac63f8b93674729b2c7c0a3bb53ac39/data",
    "archiveSha256": "dbdfffcfd5fcc1ce58caefc97fc2507ff32768a7c45d53a5861395543f1a68ff",
    "layer": "data/TOA_2009_Landbase.gdb/TOA09_INFRA",
    "filter": "TRAFFIC_SIGN only, excludes 136 TRAFFIC_POLE records",
}


def base(key, row):
    if key != "bars":
        return row[:2]
    x, z, u, v = row[:4]
    along, right = row[10], row[12]
    return [x + u*along - v*right, z + v*along + u*right]


def cell(p):
    return tuple(int(x // 32) for x in p)


def index(roads, survey, profile):
    ways = survey["wayIds"]
    if len(roads) != len(ways) or profile and len(profile) != len(roads):
        raise ValueError("Road index mismatch")
    grid = defaultdict(list)
    for i, (name, kind, flat) in enumerate(roads):
        points = list(zip(flat[::2], flat[1::2]))
        widths = profile[i][3] if profile else None
        for j, (a, b) in enumerate(zip(points, points[1:])):
            length = dist(a, b)
            if not length:
                continue
            u, v = ((y-x)/length for x, y in zip(a, b))
            width = (max(widths[j:j+2]) if widths and len(widths) == len(points)
                     else (5.7, 8.6, 10, 11.8, 14)[kind])
            segment = i, a, b, u, v, length, width/2
            x, z = cell(a)
            X, Z = cell(b)
            for m in range(min(x, X)-1, max(x, X)+2):
                for n in range(min(z, Z)-1, max(z, Z)+2):
                    grid[m, n].append(segment)
    return grid


def checks(key, row, p, grid, roads, survey, profile, walks):
    x, z = p
    fx, fz = row[2:4]
    common = set()
    legs = [set(), set()]
    matches = set()
    conflict = False
    for i, a, b, u, v, length, half in grid.get(cell(p), ()):
        dx, dz = x-a[0], z-a[1]
        t = min(length, max(0, dx*u + dz*v))
        d = hypot(dx-t*u, dz-t*v)
        conflict |= d < half + .6
        if d > 16:
            continue
        name = roads[i][0]
        dot = fx*u + fz*v
        if key == "signs":
            for k, (du, dv) in enumerate((row[2:4], row[4:6])):
                if name and name == row[6+k] and abs(du*u + dv*v) >= .94:
                    for node in (a, b):
                        if dist(node, p) <= 16:
                            legs[k].add((node, i))
            continue
        tags = survey.get("tags", {}).get(str(survey["wayIds"][i]), {})
        one = profile[i][0] if profile else {"yes": 1, "-1": -1}.get(tags.get("oneway"), 0)
        if key == "oneWay":
            # tools/roads.mjs freePost: 3 right, 4 left, 13 no entry.
            facing = {3: one*(fx*v-fz*u), 4: one*(fz*u-fx*v), 13: -one*dot}
            if row[5] == i and facing.get(row[4], 0) >= .85:
                matches.add(i)
        elif abs(dot) >= .94 and (not one or dot*one > 0):
            if key == "marker" and d <= half+4 and dot*(u*dz-v*dx) > 0:
                matches.add(i)
            if key == "bars" and row[8] == i and fx*(z-row[1])-fz*(x-row[0]) > 0:
                matches.add(i)
    if key == "signs" and row[6] != row[7]:
        common = {n for n, i in legs[0]} & {n for n, i in legs[1]}
        # A short move must not cross either street axis at this node.
        common = {(a, b) for a, b in common if all(
            (u*(z-b)-v*(x-a)) * (u*(row[1]-b)-v*(row[0]-a)) > 0
            for u, v in (row[2:4], row[4:6]))}
        matches = {i for group in legs for n, i in group if n in common}
    walk = any(left <= x <= right and top <= z <= bottom and
               sum((az > z) != (bz > z) and x < ax+(z-az)*(bx-ax)/(bz-az)
                   for (ax, az), (bx, bz) in edges) % 2
               for left, right, top, bottom, edges in walks)
    return dict(approach=bool(matches), wayIds=[survey["wayIds"][i] for i in sorted(matches)],
                roadConflict=conflict, sidewalkConflict=True if walk else None,
                ambiguousRoad=len(common) > 1 if key == "signs" else len(matches) > 1)


def audit(rules, roads, survey, posts, polygons):
    profile = rules.get("profile")
    grid = index(roads, survey, profile)
    walks = []
    for _, ring, *_ in polygons:
        xs, zs = zip(*ring)
        walks.append((min(xs), max(xs), min(zs), max(zs), list(zip(ring, ring[1:]+ring[:1]))))
    points = {fid: p for fid, *p in posts}
    if len(points) != len(posts):
        raise ValueError("Duplicate municipal FID")
    signs = rules["signs"]
    explicit = rules.get("streetSurvey", {"baseCount": len(signs), "fits": []})
    start = explicit["baseCount"]
    if start < 0 or start + len(explicit["fits"]) != len(signs):
        raise ValueError("Stale streetSurvey")
    fixed = {("signs", i): f[0] for i, f in enumerate(explicit["fits"], start)}
    # tools/name-posts.mjs also fits Weaver outside the appended survey.
    for i, s in enumerate(signs[:start]):
        if s[6:8] == ["Weaver Circle", "Cherry Lane"] and 3938 in points and dist(s[:2], points[3938]) <= 1.75:
            fixed["signs", i] = 3938
    if len(set(fixed.values())) != len(fixed) or not points.keys() >= set(fixed.values()):
        raise ValueError("Repeated or missing surveyed FID")
    rows = {(k, i): r for k in ARRAYS for i, r in enumerate(rules[k])}
    bases = {idx: base(idx[0], r) for idx, r in rows.items()}
    companions = [r[13:15] for r in rules["bars"] if len(r) >= 15]
    nearby = {}
    claims = Counter()
    for idx, p in bases.items():
        if idx in fixed:
            continue
        nearby[idx] = sorted(fid for fid, q in points.items() if dist(p, q) <= 3)
        claims.update(nearby[idx])
    result = {k: {} for k in ARRAYS}
    for idx, r in rows.items():
        k, i = idx
        old = bases[idx]
        ids = nearby.get(idx, [])
        fid = fixed.get(idx, ids[0] if len(ids) == 1 else None)
        ambiguous = idx not in fixed and (len(ids) > 1 or claims[fid] > 1 or fid in fixed.values())
        q = points.get(fid, old)
        p = old if idx in fixed else q
        check = checks(k, r, p, grid, roads, survey, profile, walks)
        if k == "bars" and r[10] * ((p[0]-r[0])*r[2] + (p[1]-r[1])*r[3]) < 0:
            check["approach"] = False
        check["ambiguousPost"] = ambiguous
        check["duplicate"] = (any(other != idx and dist(p, b) < 1.5 for other, b in bases.items())
                              or any(dist(p, b) < 1.5 for b in companions)
                              or any(f != fid and dist(p, points[f]) < 1.5 for f in claims))
        held = k == "bars" and (r[5] != 1 or len(r) > 13)
        ok = (fid is not None and not held and check["approach"] and not ambiguous
              and not any(check[t] for t in ("duplicate", "ambiguousRoad", "roadConflict", "sidewalkConflict")))
        status = ("preserved" if idx in fixed else "special" if held else
                  "suggestion" if ok else "review" if ids else "unknown")
        entry = dict(original=old, fid=fid if status in ("preserved", "suggestion") else None,
                     proposed=p if status in ("preserved", "suggestion") else None,
                     candidates=ids, historical=points.get(fid), status=status, checks=check,
                     errorM=round(dist(old, q), 4) if fid is not None else None)
        if k == "signs":
            entry["labels"] = r[6:8]
        if k == "bars":
            entry.update(control=r[:2], kind=r[5], sourceOSM=r[9], companion=r[13:15] or None)
        result[k][i] = entry
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules", required=True, type=Path)
    args = parser.parse_args()
    raw = args.rules.read_bytes()
    roads = [r for r in json.loads((SRC/"map.json").read_bytes())["roads"] if r[1] >= 0]
    survey = json.loads((SRC/"road-survey.json").read_bytes())
    posts = json.loads((SRC/"traffic-posts.json").read_bytes())
    walks = json.loads((SRC/"lane-fronts.json").read_bytes())["walks"]
    result = audit(json.loads(raw), roads, survey, posts, walks)
    result["sources"] = dict(town=TOWN, points=len(posts), rulesSha256=hashlib.sha256(raw).hexdigest(),
                             osm=survey["origin"], controlsDate=survey["controlsDate"], roads=len(roads))
    result["limits"] = (
        "x=(lon+72.515)*82350, z=(42.39-lat)*111090 metres. errorM is original base to unique historical point, not accuracy. "
        "3 m search. No current presence, type or legend verified. Unmapped is unknown. "
        "Road envelopes inferred from profiles or class widths. Sidewalk test covers only "
        "lane-fronts walks. Signals and yields held. Suggestions require field review.")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
