"""Convert Overpass JSON to StreetFixtures.json. Redirect stdout for the QA report.

© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright
Reference query at https://ovp.dresel.systems/api-na/interpreter
[out:json][timeout:25];
(node["emergency"="fire_hydrant"](42.27,-72.64,42.466,-72.258);
 node["amenity"="bench"](42.27,-72.64,42.466,-72.258););out body;

The runtime export withholds flagged, coincident, uncertain and indoor records.
Lifecycle-only records appear only in QA. Controls and traffic posts supply
no fixture evidence. Use 64-bit Unity IDs. yaw is clockwise from north and
meaningful only with hasYaw. No tag implies neither absence nor public access.
"""
import argparse
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from struct import pack, unpack

SRC = Path(__file__).resolve().parents[3] / "src"
HALF = (2.85, 4.3, 5, 5.9, 7)  # town/map/MAP.md
COMPASS = "N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
TYPES = (("amenity", "bench", "bench"), ("emergency", "fire_hydrant", "hydrant"))
RETIRED = ("disused", "abandoned", "removed", "demolished", "razed", "destroyed")


def heading(value):
    value = value.strip().upper()
    if value in COMPASS:
        return COMPASS.index(value) * 22.5
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?°?", value):
        angle = float(value.rstrip("°"))
        if angle <= 360:
            return angle % 360
    return None


def cell(v):
    return math.floor(v / 50)


class Roads:
    """Index raw street segments. Widths are estimates, ignoring grade."""
    def __init__(self, roads, ids):
        self.grid = defaultdict(list)
        xs, zs = [], []
        streets = ((k, p) for _, k, p in roads if k >= 0)
        for way, (kind, p) in zip(ids, streets, strict=True):
            half = HALF[kind]
            xs.extend(p[::2])
            zs.extend(p[1::2])
            for i in range(0, len(p)-2, 2):
                a, b, u, v = p[i:i+4]
                for ix in range(cell(min(a, u)-half), cell(max(a, u)+half)+1):
                    for iz in range(cell(min(b, v)-half), cell(max(b, v)+half)+1):
                        self.grid[ix, iz].append((way, half, a, b, u-a, v-b))
        self.bounds = [min(xs), min(zs), max(xs), max(zs)]

    def overlaps(self, x, z):
        hits = {}
        for way, half, a, b, dx, dz in self.grid.get((cell(x), cell(z)), ()):
            length2 = dx*dx + dz*dz
            if length2:
                t = max(0, min(1, ((x-a)*dx + (z-b)*dz) / length2))
                d = math.hypot(x-a-t*dx, z-b-t*dz)
                if d <= half and d < hits.get(way, math.inf):
                    hits[way] = d
        return [{"wayId": w, "centerlineM": hits[w]} for w in sorted(hits)]


def load_roads():
    roads = json.loads((SRC / "map.json").read_text(encoding="utf8"))["roads"]
    survey = json.loads((SRC / "road-survey.json").read_text(encoding="utf8"))
    return Roads(roads, survey["wayIds"])


def unity_float(v):
    return unpack("f", pack("f", v))[0]


def convert(data, roads):
    if data.get("remark"):
        raise ValueError("Incomplete Overpass response")
    stamp = data["osm3s"]["timestamp_osm_base"]
    datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    flags = {k: [] for k in ("duplicate", "private", "retired", "road", "outOfWorld")}
    report = {
        "sourceDate": stamp,
        "attribution": "© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright",
        "coverage": "Supplied OSM nodes only. Unmapped is unknown. Ground position error unknown.",
        "worldXZ": roads.bounds,
        "geometry": "src/map.json street extent and class widths, src/road-survey.json way IDs. 2D estimates only.",
        "flags": flags,
    }
    west, north, east, south = roads.bounds
    seen, positions, items = {}, {}, []
    for node in data["elements"]:
        if node["type"] != "node":
            continue
        tags = node.get("tags", {})
        kinds = [kind for key, val, kind in TYPES if tags.get(key) == val]
        former = any(tags.get(f"{prefix}:{key}") == val
                     for prefix in RETIRED for key, val, _ in TYPES)
        if not kinds and not former:
            continue
        ident = node["id"]
        if type(ident) is not int or not 0 < ident < 2**63 or len(kinds) > 1:
            raise ValueError(f"Invalid or ambiguous fixture ID {ident}")
        lon, lat = node["lon"], node["lat"]
        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            raise ValueError(f"Invalid coordinates for {ident}")
        if ident in seen:
            if seen[ident] != (lon, lat, tags):
                raise ValueError(f"Conflicting duplicate node {ident}")
            flags["duplicate"].append({"id": ident, "sameId": True})
            continue
        seen[ident] = lon, lat, tags
        if tags.get("access") in ("private", "no"):
            flags["private"].append(ident)
        if former or any(tags.get(k) == "yes" for k in RETIRED):
            flags["retired"].append(ident)
        if not kinds:
            continue
        kind = kinds[0]
        key = kind, lon, lat
        if key in positions:
            flags["duplicate"].append({"id": ident, "coincidentWith": positions[key]})
        else:
            positions[key] = ident
        x, z = (lon + 72.515)*82350, (42.39 - lat)*111090
        if not (west <= x <= east and north <= z <= south):
            flags["outOfWorld"].append(ident)
        hits = roads.overlaps(x, z)
        if hits or tags.get("fire_hydrant:position") in ("street", "road"):
            flags["road"].append({"id": ident, "estimatedOverlaps": hits,
                                  "taggedPosition": tags.get("fire_hydrant:position")})
        yaw = heading(tags.get("direction", ""))
        items.append(dict(id=ident, kind=kind, x=x, z=z, yaw=yaw or 0.0, hasYaw=yaw is not None))
    items.sort(key=lambda item: item["id"])
    report["counts"] = dict(Counter(i["kind"] for i in items))
    report["withYaw"] = sum(i["hasYaw"] for i in items)
    report["maxUnityRoundingErrorM"] = max(
        (math.hypot(unity_float(i["x"])-i["x"], unity_float(i["z"])-i["z"])
         for i in items), default=None)
    return {"version": 1, "sourceDate": stamp, "items": items}, report


def runtime(data, roads):
    """Keep observations for QA, but fail closed on conflicts in the shipped file."""
    result, audit = convert(data, roads)
    flags = audit["flags"]
    omit = set(flags["private"] + flags["retired"] + flags["outOfWorld"])
    omit.update(row["id"] for row in flags["road"])
    for row in flags["duplicate"]:
        if "coincidentWith" in row:
            omit.update((row["id"], row["coincidentWith"]))
    seen = {}
    for node in data["elements"]:
        if node["type"] != "node":
            continue
        t = node.get("tags", {})
        if not any(t.get(k) == v for k, v, _ in TYPES):
            continue
        ident = node["id"]
        point = node["lon"], node["lat"]
        if seen.setdefault(point, ident) != ident:
            omit.update((ident, seen[point]))
        if ("fixme" in t or "FIXME" in t or t.get("access", "yes") not in ("yes", "public", "permissive")
                or t.get("indoor", "no") != "no" or t.get("level", "0") != "0"
                or t.get("location") in ("indoor", "underground")
                or t.get("fire_hydrant:type", "pillar") != "pillar"):
            omit.add(ident)
    result["items"] = [item for item in result["items"] if item["id"] not in omit]
    result["attribution"] = audit["attribution"]
    audit["withheld"] = sorted(omit)
    audit["exported"] = dict(Counter(i["kind"] for i in result["items"]))
    return result, audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--osm", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=Path("StreetFixtures.json"))
    args = parser.parse_args()
    if args.osm.resolve() == args.out.resolve():
        parser.error("Output would overwrite input")
    result, audit = runtime(json.loads(args.osm.read_text(encoding="utf8")), load_roads())
    args.out.write_text(json.dumps(result, allow_nan=False) + "\n", encoding="utf8")
    print(json.dumps(audit, allow_nan=False))
