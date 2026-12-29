"""Offline prototype checks for the Amherst v1 MassGIS/MassDEP, MassDOT and
game-survey packet. Game roads © OpenStreetMap contributors, ODbL 1.0.

Run python3 jobs/verify.py [--atlas PATH] [--export NEW_SCRATCH_JSON].
Only sibling Python jobs are loaded. Atlas coordinates are centimetre-rounded
metres east/south. Unity vertices use east/up/north. Bounds are gross placement
guards, allowing banks, abutments and the inventory's 80 m road search radius.
The survey is a terrain reference, not bathymetry. Coincident active stations
should agree within 5 cm. Prototype guardrails flag speeds over 20 m/s,
widths or spans over 500 m, and water rising over 5 cm per station. Review/protect and inactive reaches can document gaps
but cannot authorize construction. These checks cannot certify clearance,
collision, terrain cuts, rendering or Unity integration.
"""

import argparse
from collections import Counter
import importlib.util
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNERS = ("mill", "eastman", "central", "fort", "hop", "south")
GROUPS = ("streams", "areas", "structures", "candidates")
JOBS = (*OWNERS, "hydraulics", "surface", "structures")
FIELDS = {
    "streams": ("direction", "width_m", "regime"),
    "areas": ("treatment",),
    "structures": ("form", "road_index", "bearing_deg", "span_m"),
    "candidates": ("disposition",),
}


def _number(x):
    return type(x) in (int, float) and math.isfinite(x)


def _text(x):
    return isinstance(x, str) and bool(x.strip())


def _vector(row, size):
    return isinstance(row, list) and len(row) == size and all(map(_number, row))


def _rows(rows, size, minimum):
    return (isinstance(rows, list) and len(rows) >= minimum
            and all(_vector(row, size) for row in rows))


def _plain(value, path):
    """Check optional metadata too, without allowing JSON's NaN extension."""
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"{path}: non-string key")
            _plain(item, f"{path}.{key}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            _plain(item, f"{path}[{i}]")
    elif value is not None and type(value) not in (str, bool) and not _number(value):
        raise ValueError(f"{path}: nonfinite or non-JSON value")


def _bounds(points):
    return [(min(axis), max(axis)) for axis in zip(*points)]


def _inside(point, bounds, margin):
    return all(lo - margin <= x <= hi + margin
               for x, (lo, hi) in zip(point, bounds))


def _points(group, src):
    if group == "streams":
        return src["points"]
    if group == "areas":
        return src["rings"][0]
    return [src["xy"]]


def _sources(atlas, issues):
    _plain(atlas, "atlas")
    if not isinstance(atlas, dict) or type(atlas.get("version")) != int or atlas["version"] != 1:
        raise ValueError("expected v1 atlas")
    if not _text(atlas.get("base")) or not _rows(atlas.get("town"), 2, 3):
        raise ValueError("missing base or invalid town boundary")
    town = _bounds(atlas["town"])
    sources = {}
    for group in GROUPS:
        if not isinstance(atlas.get(group), list):
            raise ValueError(f"missing or invalid atlas.{group}")
        for src in atlas[group]:
            if not isinstance(src, dict) or not _text(src.get("id")):
                raise ValueError(f"{group}: invalid source id")
            key = src["id"]
            if key in sources:
                issues.append(f"{key}: duplicate atlas id")
            sources[key] = group, src
            if src.get("owner") not in OWNERS:
                issues.append(f"{key}: unknown owner")
            if group == "streams":
                survey = src.get("survey")
                if (src.get("arc") not in (4, 5) or not _rows(src.get("points"), 2, 2)
                        or not _rows(survey, 7, 2)):
                    issues.append(f"{key}: invalid stream geometry or survey")
                    continue
                if (any(survey[i][:2] != src["points"][i] for i in (0, -1))
                        or any(math.dist(a[:2], b[:2]) > 15.02 for a, b in zip(survey, survey[1:]))
                        or any(not _inside(p[:2], town, 1) for p in survey)):
                    issues.append(f"{key}: survey endpoints, spacing or bounds")
            elif group == "areas":
                rings = src.get("rings")
                if (src.get("code") not in (1, 2, 6) or not isinstance(rings, list)
                        or not rings or any(not _rows(r, 2, 4) or r[0] != r[-1]
                                            for r in rings)):
                    issues.append(f"{key}: invalid area code or rings")
                    continue
            elif not _vector(src.get("xy"), 2):
                issues.append(f"{key}: invalid xy")
                continue
            elif group == "candidates":
                if sources.get(src.get("line"), (None,))[0] != "streams":
                    issues.append(f"{key}: missing stream reference")
            if any(not _inside(p, town, 1) for p in _points(group, src)):
                issues.append(f"{key}: outside town bounds")
    if atlas["base"] == "16f87f2971d00b583bc0b93f4c53fcbbf2f99711":
        for group, expected in zip(GROUPS, (151, 132, 27, 65)):
            if len(atlas[group]) != expected:
                issues.append(f"{group}: expected {expected} sources in the pinned snapshot")
    if not sources:
        issues.append("empty atlas")
    return sources


def _record(group, src, row, issues):
    key = src["id"]
    ready = row.get("status") == "ready"
    evidence = row.get("evidence")
    if (row.get("status") not in ("ready", "review", "protect")
            or not isinstance(evidence, list) or not evidence or not all(map(_text, evidence))
            or not _text(row.get("notes"))):
        issues.append(f"{key}: invalid status, evidence or notes")
    if row.get("owner", src["owner"]) != src["owner"]:
        issues.append(f"{key}: wrong owner")
    missing = [f for f in FIELDS[group] if f not in row]
    if missing:
        issues.append(f"{key}: missing {', '.join(missing)}")
        return
    if group == "streams":
        direction, width, regime = (row[f] for f in FIELDS[group])
        if (type(direction) != int or direction not in (-1, 0, 1)
                or (width is not None and (not _number(width) or not 0 < width <= 500))
                or regime not in ("flowing", "intermittent", "protected")
                or (src["arc"] == 5 and regime == "flowing")):
            issues.append(f"{key}: invalid direction, width or regime")
    elif group == "areas":
        allowed = ("wetland", "protected") if src["code"] == 2 else ("open", "river", "protected")
        if row["treatment"] not in allowed:
            issues.append(f"{key}: incompatible area treatment")
    elif group == "candidates":
        if row["disposition"] not in ("inspect", "duplicate", "exclude"):
            issues.append(f"{key}: invalid candidate disposition")
    else:
        form, road, angle, span = (row[f] for f in FIELDS[group])
        if (form not in ("truss", "girder", "slab", "culvert", "other", "unknown")
                or (road is not None and (type(road) != int or road < 0))
                or (angle is not None and (not _number(angle) or not 0 <= angle < 360))
                or (span is not None and (not _number(span) or not 0 < span <= 500))):
            issues.append(f"{key}: invalid structure form, road, bearing or span")
        if ready and (form == "unknown" or None in (road, angle, span)
                      or (key == "A08031" and form != "truss")
                      or (src.get("kind", "").lower().startswith("culvert") and form != "culvert")):
            issues.append(f"{key}: unverified structure marked ready")


def _channels(sources, records, channels, issues):
    if not isinstance(channels, dict):
        raise ValueError("channels must be a dictionary")
    streams = {k: s for k, (g, s) in sources.items() if g == "streams"}
    for key in sorted(channels.keys() - streams.keys()):
        issues.append(f"{key}: unexpected channel")
    levels = {}
    for key, src in streams.items():
        item = channels.get(key)
        if not isinstance(item, dict) or type(item.get("active")) != bool:
            issues.append(f"{key}: missing channel or invalid active flag")
            continue
        active = item["active"]
        row = records[key]
        flags = item.get("flags")
        if not isinstance(flags, list) or not all(map(_text, flags)):
            issues.append(f"{key}: invalid flags")
        if active and (row["status"] != "ready" or row["regime"] != "flowing"
                       or not row["direction"] or row["width_m"] is None):
            issues.append(f"{key}: unsafe active channel")
        if not active and not flags and row["status"] == "ready" and row["regime"] == "flowing":
            issues.append(f"{key}: unexplained inactive channel")
        samples = item.get("samples")
        survey = src["survey"]
        if not _rows(samples, 7, 0) or ((active or samples) and len(samples) != len(survey)):
            issues.append(f"{key}: invalid samples or survey count mismatch")
            continue
        for i, (sample, station) in enumerate(zip(samples, survey)):
            x, south, bed, water, vx, vs, width = sample
            where = f"{key} sample {i}"
            if math.dist(sample[:2], station[:2]) > .02:
                issues.append(f"{where}: survey order or position mismatch")
            if (bed > water or not 0 <= width <= 500 or (active and (bed == water or width == 0))
                    or bed < min(station[2:]) - 100 or water > max(station[2:]) + 100):
                issues.append(f"{where}: unsafe bed, water level or width")
            if not active:
                if vx or vs:
                    issues.append(f"{where}: inactive channel has velocity")
                continue
            if math.hypot(vx, vs) > 20:
                issues.append(f"{where}: implausible velocity")
            if i and row["direction"] * (water - samples[i-1][3]) > .050001:
                issues.append(f"{where}: water rises downstream")
            a, b = survey[max(0, i-1)], survey[min(i+1, len(survey)-1)]
            if row["direction"] * (vx*(b[0]-a[0]) + vs*(b[1]-a[1])) < -1e-6:
                issues.append(f"{where}: reversed velocity")
            other, level = levels.setdefault(tuple(station[:2]), (key, water))
            if abs(level - water) > .050001:
                issues.append(f"{where}: water level discontinuity with {other}")


def _cross(a, b, p):
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])


def _covers_hole(tri, ring):
    # Positive overlap, allowing shared shoreline edges and vertices.
    edges = list(zip(tri, tri[1:] + tri[:1]))
    x, y = (sum(axis)/3 for axis in zip(*tri))
    inside = False
    for p, q in zip(ring, ring[1:]):
        if (p[1] > y) != (q[1] > y) and x < p[0]+(y-p[1])*(q[0]-p[0])/(q[1]-p[1]):
            inside = not inside
        signs = [_cross(a, b, p) for a, b in edges]
        if min(signs) > 1e-8 or max(signs) < -1e-8:
            return True
        for (a, b), sign in zip(edges, signs):
            if sign*_cross(a, b, q) < -1e-12 and _cross(p, q, a)*_cross(p, q, b) < -1e-12:
                return True
    return inside


def _mesh(mesh, where, group, src, row, issues):
    vertices, faces = mesh.get("vertices"), mesh.get("triangles")
    if not _text(mesh.get("role")) or not _text(mesh.get("material")):
        issues.append(f"{where}: missing role or material")
    if not _rows(vertices, 3, 3) or not isinstance(faces, list) or not faces:
        issues.append(f"{where}: invalid vertices or triangles")
        return
    bounds = _bounds(_points(group, src))
    margin = 80 + (row.get("span_m") or 0) if group == "structures" else 10 + (row.get("width_m") or 0)
    if any(not _inside((x, -z), bounds, margin) or abs(y) > 500 for x, y, z in vertices):
        issues.append(f"{where}: vertices outside source bounds (expected x, height, -south)")
    seen = set()
    for i, face in enumerate(faces):
        if (not isinstance(face, list) or len(face) != 3
                or any(type(j) != int or not 0 <= j < len(vertices) for j in face)):
            issues.append(f"{where}: invalid triangle indices at {i}")
            return
        a, b, c = (vertices[j] for j in face)
        normal = [_cross((a[j], a[j-1]), (b[j], b[j-1]), (c[j], c[j-1])) for j in range(3)]
        if math.hypot(*normal) <= 1e-8:
            issues.append(f"{where}: degenerate triangle {i}")
            return
        signature = tuple(sorted(face))
        if signature in seen:
            issues.append(f"{where}: duplicate triangle {i}")
            return
        seen.add(signature)
        if group == "areas" and abs(normal[0]) > 1e-8:
            tri = [(x, -z) for x, _, z in (a, b, c)]
            if any(_covers_hole(tri, ring) for ring in src["rings"][1:]):
                issues.append(f"{where}: triangle {i} fills a hole")
                return


def _records(sources, records, issues):
    if not isinstance(records, list):
        raise ValueError("records must be a list")
    indexed = {}
    for i, row in enumerate(records):
        if not isinstance(row, dict) or not _text(row.get("id")):
            issues.append(f"record {i}: missing id")
            continue
        key = row["id"]
        if key not in sources:
            issues.append(f"{key}: unknown record")
        elif key in indexed:
            issues.append(f"{key}: duplicate record")
        else:
            indexed[key] = row
            _record(*sources[key], row, issues)
    for key in sorted(sources.keys() - indexed.keys()):
        issues.append(f"{key}: missing record")
    return indexed


def _meshes(sources, records, channels, meshes, issues):
    if not isinstance(meshes, list):
        raise ValueError("meshes must be a list")
    required = set()
    for key, (group, src) in sources.items():
        row = records[key]
        if row["status"] != "ready" or group == "candidates":
            continue
        if group == "streams" and not channels[key]["active"]:
            continue
        if group == "areas" and row["treatment"] == "protected":
            continue
        required.add(key)
    made = set()
    signatures = set()
    for i, mesh in enumerate(meshes):
        if not isinstance(mesh, dict) or not _text(mesh.get("id")):
            issues.append(f"mesh {i}: missing id")
            continue
        key = mesh["id"]
        where = f"{key} mesh {i}"
        if key not in required:
            issues.append(f"{where}: unauthorized geometry (unknown, candidate, inactive or protected/review)")
            continue
        made.add(key)
        group, src = sources[key]
        if records[key].get("treatment") == "wetland":
            label = (str(mesh.get("role")) + " " + str(mesh.get("material"))).lower()
            if "water" in label and not any(token in label for token in ("wetland", "mask", "marsh")):
                issues.append(f"{where}: wetland rendered as water")
        _mesh(mesh, where, group, src, records[key], issues)
        if not issues:
            vertices = mesh["vertices"]
            signature = (key, frozenset(tuple(sorted(tuple(vertices[j]) for j in face))
                                        for face in mesh["triangles"]))
            if signature in signatures:
                issues.append(f"{where}: duplicate mesh geometry")
            signatures.add(signature)
    for key in sorted(required - made):
        issues.append(f"{key}: missing mesh")


def run(atlas, records, channels, meshes):
    """Return blocking issues. Stop at broken dependencies to avoid cascades."""
    issues = []
    try:
        sources = _sources(atlas, issues)
        if not issues:
            _plain(records, "records")
            indexed = _records(sources, records, issues)
        if not issues:
            _plain(channels, "channels")
            _channels(sources, indexed, channels, issues)
        if not issues:
            _plain(meshes, "meshes")
            _meshes(sources, indexed, channels, meshes, issues)
    except (ValueError, TypeError, OverflowError, RecursionError) as exc:
        issues.append(f"invalid input: {exc}")
    return issues


def _load(name):
    path = HERE / (name + ".py")
    if not path.is_file():
        raise FileNotFoundError(f"missing job {name}")
    spec = importlib.util.spec_from_file_location(f"_waterfleet_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.build


def _export(path, payload):
    if path.suffix.lower() != ".json" or HERE.parents[3] in path.resolve().parents:
        raise ValueError("export must be a new scratch .json outside the checkout")
    data = json.dumps(payload, allow_nan=False, separators=(",", ":"))
    with path.open("x", encoding="utf-8") as out:
        out.write(data)


def _build(atlas, sources, jobs, issues):
    records = []
    for owner in OWNERS:
        batch = jobs[owner](atlas)
        if not isinstance(batch, list):
            raise ValueError(f"{owner}: expected list")
        for row in batch:
            if isinstance(row, dict) and row.get("id") in sources:
                key = row["id"]
                if sources[key][1]["owner"] != owner:
                    issues.append(f"{owner}: emitted another owner's id {key}")
        records.extend(batch)
    _plain(records, "records")
    indexed = _records(sources, records, issues)
    if issues:
        return
    print("records", len(records), dict(Counter(r["status"] for r in records)))
    for row in records:
        if row["status"] != "ready" or row.get("disposition") == "inspect":
            print(row["id"], row["status"], row["notes"])
    channels = jobs["hydraulics"](atlas, records)
    _plain(channels, "channels")
    _channels(sources, indexed, channels, issues)
    if issues:
        return
    print("channels", len(channels), "active", sum(c["active"] for c in channels.values()))
    for key, channel in channels.items():
        if channel["flags"] or not channel["active"]:
            print(key, "active" if channel["active"] else "inactive", *channel["flags"])
    meshes = []
    for name, groups, args in (("surface", ("streams", "areas"), (atlas, records, channels)),
                               ("structures", ("structures",), (atlas, records))):
        batch = jobs[name](*args)
        if not isinstance(batch, list):
            raise ValueError(f"{name}: expected list")
        for mesh in batch:
            if isinstance(mesh, dict) and sources.get(mesh.get("id"), (None,))[0] not in groups:
                issues.append(f"{name}: invalid mesh source {mesh.get('id')}")
        meshes.extend(batch)
    issues.extend(run(atlas, records, channels, meshes))
    if issues:
        return
    vertices = [v for mesh in meshes for v in mesh["vertices"]]
    print("meshes", len(meshes), "vertices", len(vertices),
          "triangles", sum(len(m["triangles"]) for m in meshes),
          "Unity bounds", _bounds(vertices))
    return dict(base=atlas["base"], records=records, channels=channels, meshes=meshes,
                roads="© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas", type=Path, default=HERE.parent / "atlas.json")
    parser.add_argument("--export", type=Path, help="new scratch JSON outside checkout")
    args = parser.parse_args(argv)
    issues = []
    jobs = {}
    for name in JOBS:
        try:
            jobs[name] = _load(name)
        except Exception as exc:
            issues.append(f"{name}: {exc}")
    try:
        atlas = json.loads(args.atlas.read_bytes())
        sources = _sources(atlas, issues)
        print("base", atlas["base"], "town bounds", _bounds(atlas["town"]))
        print("sources", len(sources), {g: len(atlas[g]) for g in GROUPS})
        if not issues:
            payload = _build(atlas, sources, jobs, issues)
            if not issues and args.export:
                _export(args.export, payload)
                print("exported", args.export)
    except Exception as exc:
        issues.append(f"{type(exc).__name__}: {exc}")
    for issue in issues:
        print(issue, file=sys.stderr)
    return int(bool(issues))


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main())
