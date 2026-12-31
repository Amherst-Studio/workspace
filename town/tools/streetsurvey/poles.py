"""Review signal bases only. Run with GDAL Python and --rules RoadRules.json
[--lpk Amherst_MA_Basemap_2009.lpk] [--out signal-poles.json].
"""
import argparse
from collections import defaultdict
import hashlib
import json
from math import dist, hypot
from pathlib import Path
from urllib.request import urlopen

SRC = Path(__file__).resolve().parents[3] / "src"
URL = "https://www.arcgis.com/sharing/rest/content/items/8ac63f8b93674729b2c7c0a3bb53ac39/data"
SHA = "dbdfffcfd5fcc1ce58caefc97fc2507ff32768a7c45d53a5861395543f1a68ff"
LIMIT, SEARCH = 4, 8  # metre review thresholds, not survey accuracy


def landbase(data, signs):
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Unexpected 2009 landbase digest")
    from osgeo import gdal, ogr, osr

    ogr.UseExceptions()
    name = "/vsimem/amherst09.lpk"
    gdal.FileFromMemBuffer(name, data)
    try:
        db = ogr.Open("/vsizip/{" + name + "}/data/TOA_2009_Landbase.gdb")
        layer = db.GetLayerByName("TOA09_INFRA")
        crs = layer.GetSpatialRef().Clone()
        crs.StripVertical()
        wgs = osr.SpatialReference()
        wgs.ImportFromEPSG(4326)
        wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        transform = osr.CoordinateTransformation(crs, wgs)

        def point(feature):
            geom = feature.GetGeometryRef()
            if geom.GetGeometryName() != "POINT":
                raise ValueError(feature.GetFID())
            lon, lat, _ = transform.TransformPoint(geom.GetX(), geom.GetY())
            return [round((lon + 72.515) * 82350, 3), round((42.39 - lat) * 111090, 3)]

        # Independent registration check against traffic-posts.py. Never match signs.
        ref = layer.GetFeature(6286)
        if ref["TYPE"] != "TRAFFIC_SIGN" or dist(point(ref), signs[6286]) > .06:
            raise ValueError("Sign registration failed")
        layer.SetAttributeFilter("TYPE = 'TRAFFIC_POLE'")
        poles = {f.GetFID(): point(f) for f in layer}
        if len(poles) != 136 or len(signs) != 5428 or poles.keys() & signs.keys():
            raise ValueError("Check physical inventories")
        return poles
    finally:
        gdal.Unlink(name)


def on_approach(bar, coords):
    # Require a roughly parallel mapped segment within 5 m of the bar.
    x, z, u, v = bar[:4]
    for a, b, c, d in zip(coords[::2], coords[1::2], coords[2::2], coords[3::2]):
        dx, dz = c-a, d-b
        length = hypot(dx, dz)
        if not length or abs(u*dx + v*dz) < .8*length:
            continue
        t = ((x-a)*dx + (z-b)*dz) / length**2
        t = min(1, max(0, t))
        if hypot(x-a-t*dx, z-b-t*dz) <= 5:
            return True
    return False


def match(bars, poles, controls, ways, roads):
    signals = {}
    nearby = defaultdict(list)
    claims = defaultdict(set)
    groups = defaultdict(set)
    inventory = sorted(poles.items())
    for i, b in enumerate(bars):
        if b[5] != 3:
            continue
        x, z, u, v, width, _, group, _, road, source, span, _, reach = b[:13]
        old = [x + u*span - v*reach, z + v*span + u*reach]
        row = dict(index=i, source=source, group=group, old=old)
        signals[i] = row
        groups[source].add(group)
        if len(b) > 13 or source == 66764005:
            row["reason"] = "paired mesh" if len(b) > 13 else "2025 Eastman anchor"
        elif not (group > 0 and source in controls and dist(b[:2], controls[source]) <= 35
                  and 0 <= road < min(len(ways), len(roads))
                  and on_approach(b, roads[road][2])
                  and abs(hypot(u, v)-1) < .001 and span > 0 and reach > width > 0):
            row["reason"] = "unknown control, road or approach"
        else:
            row["way"] = ways[road]

        # Reserve even special anchors and competing groups before selecting anything.
        for fid, p in inventory:
            d = dist(old, p)
            if len(b) == 15 and dist(b[13:], p) <= SEARCH:
                claims[fid].add(i)
            if d > SEARCH:
                continue
            claims[fid].add(i)
            dx, dz = p[0]-x, p[1]-z
            forward = u*dx + v*dz
            lateral = u*dz - v*dx
            if source in controls:
                cx, cz = controls[source]
                beyond = u*(p[0]-cx) + v*(p[1]-cz)
                if forward > 0 and beyond > 0 and lateral > width:
                    nearby[i].append((fid, d))

    candidates, quarantine = [], []
    for i, row in signals.items():
        options = nearby[i]
        if "reason" not in row:
            if len(groups[row["source"]]) != 1:
                row["reason"] = "conflicting source groups"
            elif not options:
                row["reason"] = "unmatched"
            elif len(options) > 1:
                row["reason"] = "ambiguous poles"
            else:
                fid, d = options[0]
                row.update(fid=fid, new=poles[fid], delta_m=round(d, 3))
                if any(signals[j]["group"] != row["group"] for j in claims[fid]):
                    row["reason"] = "competing groups"
                elif len(claims[fid]) > 1:
                    row["reason"] = "ambiguous approaches"
                elif d > LIMIT:
                    row["reason"] = "excessive displacement"
                else:
                    row["reason"] = "unique historical match, verify current base"
                    candidates.append(row)
                    continue
        row["options"] = [dict(fid=f, delta_m=round(d, 3)) for f, d in options]
        quarantine.append(row)
    return dict(candidates=candidates, quarantine=quarantine,
                unused_fids=sorted(poles.keys() - {r["fid"] for r in candidates}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules", required=True, type=Path)
    parser.add_argument("--lpk", type=Path)
    parser.add_argument("--out", type=Path, default=Path("signal-poles.json"))
    args = parser.parse_args()
    rules = args.rules.read_bytes()
    survey = json.loads((SRC / "road-survey.json").read_bytes())
    roads = json.loads((SRC / "map.json").read_bytes())["roads"]
    signs = {f: p for f, *p in json.loads((SRC / "traffic-posts.json").read_bytes())}
    controls = {f: [x, z] for f, x, z, t in survey["points"]
                if t.get("highway") == "traffic_signals"}
    data = args.lpk.read_bytes() if args.lpk else urlopen(URL, timeout=60).read()
    poles = landbase(data, signs)
    report = match(json.loads(rules)["bars"], poles, controls, survey["wayIds"], roads)
    report.update(town="Town of Amherst 2009 landbase CC BY 4.0, TOA09_INFRA TRAFFIC_POLE",
                  url=URL, sha256=SHA, rules_sha256=hashlib.sha256(rules).hexdigest(),
                  osm=survey["origin"], controlsDate=survey["controlsDate"],
                  coverage="2009 inventory only. Unmapped is unknown. Group inferred from "
                           "rules. Delta is base separation in metres, current error unknown.",
                  limit_m=LIMIT, search_m=SEARCH)
    with args.out.open("x") as output:
        json.dump(report, output, indent=2, allow_nan=False)
        output.write("\n")


if __name__ == "__main__":
    main()
