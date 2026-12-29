"""Audit the measured roof planes used by scripts/porch-10484.mjs.

Run with --sample <encoded-classified-points> or --fetch <local-archive>.
The photo determines finish and openings only. The scan is too sparse on
the low returns to infer a porch pitch or window size from their refits.
"""

import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SITE = "toa-10484"
STYLE = 1406
SAMPLE_COUNT = 5077
SAMPLE_SHA = "849383120e8640ffa49f9113c7b3c2ba0235dbd7369e8df415b7507b4c498b42"
POINT = np.dtype([("east", "<i2"), ("north", "<i2"), ("up", "<i2"),
                  ("classification", "u1"), ("last", "u1")])

def load_json(name):
    return json.loads((ROOT / name).read_text())


def site():
    records = load_json("town/geo/records/buildings.json")
    record, = (row for row in records if row["id"] == SITE)
    home, = (h for h in load_json("src/cushman-roofs.json")["homes"]
             if h.get("record") == "116301_904308")
    world = load_json("src/map.json")
    anchor, = record["game"]
    matches = [row for row in world["buildings"] if row[:2] == anchor]
    if (not record["protected"] or home["styleId"] != STYLE
            or anchor != [home["x"], home["z"]] or len(matches) != 1):
        raise ValueError("protected site and authored game anchor disagree")
    return record, home, world


def decode_sample(encoded, expected_sha=SAMPLE_SHA, expected_count=SAMPLE_COUNT):
    compressed = base64.b64decode(b"".join(encoded.split()), validate=True)
    decoder = zlib.decompressobj()
    raw = decoder.decompress(compressed, expected_count * POINT.itemsize + 1)
    if (len(raw) != expected_count * POINT.itemsize or not decoder.eof
            or decoder.unused_data or hashlib.sha256(raw).hexdigest() != expected_sha):
        raise ValueError("LiDAR sample length, framing or checksum mismatch")
    return np.frombuffer(raw, dtype=POINT)


def local_xy(east_south, home):
    c, s = math.cos(home["yaw"]), math.sin(home["yaw"])
    return (east_south - [home["x"], home["z"]]) @ [[c, -s], [s, c]]


def roof_height(part, u, v):
    _, _, _, _, axis, ridge_at, ridge, pitch, *_ = part
    return ridge - pitch * abs((u if axis == 1 else v) - ridge_at)


def summarize(residuals):
    errors = abs(residuals)
    return {"n": len(errors), "median_abs_m": float(np.median(errors)),
            "p90_abs_m": float(np.quantile(errors, .9))} if len(errors) else {"n": 0}


def fit_scan(record, home, xyz, classes, last):
    """Fit roof flanks near existing planes and report the gate explicitly."""
    local = local_xy(xyz[:, :2] * [1, -1] + record["origin"], home)
    # Use class 2 directly. A robust plane helps where the site is sloped.
    ground = xyz[classes == 2]
    design = np.column_stack((ground[:, :2], np.ones(len(ground))))
    keep = np.ones(len(ground), dtype=bool)
    ground_fit = None
    for _ in range(3):
        if keep.sum() < 12 or np.linalg.matrix_rank(design[keep]) < 3:
            break
        plane = np.linalg.lstsq(design[keep], ground[keep, 2], rcond=None)[0]
        residual = ground[:, 2] - design @ plane
        ground_fit = {**summarize(residual[keep]), "east_grade": float(plane[0]),
                      "north_grade": float(plane[1]), "class_2_total": len(ground)}
        keep = abs(residual - np.median(residual[keep])) <= .35
    ground_fit = ground_fit or {"class_2_total": len(ground)}

    u, v = local.T
    results = []
    ridges = []
    for part in home["parts"]:
        left, top, right, bottom, axis, ridge_at, *_ = part
        cross, along = (u, v) if axis == 1 else (v, u)
        planes = []
        inside = ((u > left + .20) & (u < right - .20)
                  & (v > top + .20) & (v < bottom - .20))
        candidate = inside & last & np.isin(classes, [1, 6, 8])
        residual = xyz[:, 2] - roof_height(part, u, v)
        for direction in (-1, 1):
            flank = candidate & ((cross - ridge_at) * direction > .15)
            inliers = flank & (abs(residual) <= .35)
            result = {"candidates": int(flank.sum()), **summarize(residual[inliers])}
            offset = cross[inliers] - ridge_at
            long = along[inliers]
            if len(offset) >= 12 and np.ptp(offset) >= .75 and np.ptp(long) >= .75:
                design = np.column_stack((offset, long, np.ones(len(offset))))
                if np.linalg.matrix_rank(design) == 3:
                    plane = np.linalg.lstsq(design, xyz[inliers, 2], rcond=None)[0]
                    slope, along_slope, height = plane
                    revised = xyz[inliers, 2] - design @ plane
                    result.update(slope=float(slope), along_grade=float(along_slope),
                                  refit=summarize(revised))
                    planes.append(plane)
            results.append(result)
        ridge = None
        if len(planes) == 2 and planes[0][0] > 0 > planes[1][0]:
            cross_delta, along_delta, up_delta = planes[0] - planes[1]
            offset = -up_delta / cross_delta
            drift = -along_delta / cross_delta
            du, dv = (drift, 1) if axis == 1 else (1, drift)
            c, s = math.cos(home["yaw"]), math.sin(home["yaw"])
            bearing = math.degrees(math.atan2(c*du-s*dv, -s*du-c*dv)) % 180
            ridge = {"bearing_deg_mod_180": bearing,
                     "cross_at_along_zero_m": float(ridge_at + offset),
                     "height_at_along_zero_m": float(planes[0][2] + planes[0][0]*offset)}
        ridges.append(ridge)
    return {"gate_m": .35, "ground": ground_fit, "flanks": results, "ridges": ridges}


def distance_to_roads(points, roads):
    segments = [np.array(coords).reshape(-1, 2) for _, kind, coords, *_ in roads
                if kind >= 0 and len(coords) >= 4]
    starts = np.concatenate([p[:-1] for p in segments])
    ends = np.concatenate([p[1:] for p in segments])
    directions = ends - starts
    square = np.sum(directions**2, axis=1)
    square[square == 0] = 1
    return [float(np.min(np.linalg.norm(
        p - starts - directions * np.clip(np.sum((p - starts) * directions, axis=1)
                                          / square, 0, 1)[:, None], axis=1)))
            for p in points]


def validate_fit(home, audit):
    """Require two opposing flanks on each of the two principal ridges."""
    for idx, part in enumerate(home["parts"][:2]):
        ridge = audit["ridges"][idx]
        if ridge is None:
            raise ValueError(f"Insufficient returns on roof {idx}")
        if (abs(ridge["height_at_along_zero_m"] - part[6]) > .15
                or abs(ridge["cross_at_along_zero_m"] - part[5]) > .35):
            raise ValueError(f"Check survey registration on roof {idx}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--sample", type=Path, help="private Base64 sample")
    source.add_argument("--fetch", type=Path, help="private classified houses.fetch archive")
    args = parser.parse_args()
    record, home, world = site()
    if args.sample:
        points = decode_sample(args.sample.read_bytes())
        xyz = np.column_stack([points["east"], points["north"], points["up"]]) / 100
        classes, last = points["classification"], points["last"] == 1
        label = "checksum-verified supplied sample"
    else:
        with np.load(args.fetch) as data:
            xyz, classes, last = data["p"] / 100, data["cls"], data["last"] == 1
        keep = ((abs(xyz[:, 0]) <= 9) & (abs(xyz[:, 1]) <= 10)
                & (xyz[:, 2] >= -2) & (xyz[:, 2] <= 10))
        xyz, classes, last = xyz[keep], classes[keep], last[keep]
        if not np.any(classes == 2):
            raise ValueError("No ground returns for vertical alignment")
        xyz[:, 2] -= np.median(xyz[classes == 2, 2])
        label = "independent 2015 USGS fetch"
    centerline, = distance_to_roads([[home["x"], home["z"]]], world["roads"])
    audit = fit_scan(record, home, xyz, classes, last)
    print(json.dumps({"source": label, "points": len(xyz),
                      "anchor_to_public_centerline_m": centerline,
                      **audit}, indent=2))
    validate_fit(home, audit)


if __name__ == "__main__":
    main()
