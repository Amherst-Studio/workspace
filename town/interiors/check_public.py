"""Validate the seven public interiors from generated files. Run with [room ...].

Measurements here are local to room exports. Exterior cuts, animation and live
movement still need a player test. No Blender, Unity or generator imports.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np
from shapely.affinity import rotate, translate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely.validation import explain_validity


OUT = Path(__file__).resolve().parent / "out"
ROOMS = ("homedepot", "walmart", "cinemark", "cvs", "antonios", "library", "townhall")


def finite(value):
    if isinstance(value, (list, dict)):
        for item in value.values() if isinstance(value, dict) else value:
            finite(item)
    elif isinstance(value, float) and not math.isfinite(value):
        raise ValueError("nonfinite number in JSON")


def mesh(path):
    with np.load(path, allow_pickle=False) as data:
        xyz = data["pos0"]
        n = len(xyz)
        if n == 0 or n % 3 or xyz.shape != (n, 3) or not np.isfinite(xyz).all():
            raise ValueError(f"{path.name} invalid triangle positions")
        for field, shape in (("nrm0", (n, 3)), ("uv0", (n, 2)), ("slot0", (n,)), ("color0", (n,))):
            a = data[field]
            if a.shape != shape or not np.isfinite(a).all():
                raise ValueError(f"{path.name} invalid {field}")
        slots = np.asarray(json.loads(data["meta"].item())["slots"])
        return xyz.astype(float).reshape(-1, 3, 3), slots[data["slot0"][::3]]


def intersections(triangles, low, high):
    """Triangle vs box separating axis test. Catches even a pane with all
    vertices outside the opening, without treating an overlapping AABB as a hit.
    """
    candidates = np.flatnonzero(((triangles.max(1) >= low) & (triangles.min(1) <= high)).all(1))
    if not len(candidates):
        return candidates
    t = triangles[candidates] - (low + high) / 2
    edges = np.roll(t, -1, axis=1) - t
    normal = np.cross(edges[:, 0], edges[:, 1])
    hit = (normal != 0).any(1)
    half = (high - low) / 2
    for axis in [normal] + [np.cross(edge, v) for edge in edges.transpose(1, 0, 2) for v in np.eye(3)]:
        p = np.einsum("ijk,ik->ij", t, axis)
        extent = abs(axis) @ half
        hit &= (p.min(1) <= extent) & (p.max(1) >= -extent)
    return candidates[hit]


def blocked(room, out):
    # Room-local Y points in. Leave 2 cm for jambs, 4 cm for header and sill.
    door = room["door"]
    half = door["width"] / 2 - .02
    low = np.array([-half, -.05, .04])
    high = np.array([half, door["wall"] + .05, door["height"] - .04])
    triangles, slots = mesh(out / (room["name"] + ".npz"))
    hits = Counter(slots[intersections(triangles, low, high)].tolist())
    models = {}
    for model, x, y, z, yaw, scale in room["instances"]:
        if model not in models:
            if Path(model).name != model:
                raise ValueError("invalid instance name")
            models[model] = mesh(out / "models" / (model + ".npz"))
        triangles, slots = models[model]
        angle = math.radians(yaw)
        c, s = math.cos(angle), math.sin(angle)
        placed = (triangles * scale) @ [[c, s, 0], [-s, c, 0], [0, 0, 1]] + [x, y, z]
        hits.update(slots[intersections(placed, low, high)].tolist())
    return hits


def reachable(room):
    """Walk is already inset for a pedestrian. Apply Rooms19Room.Walkable's
    remaining box exclusions and select the component touching the threshold.
    """
    walk = room["walk"]
    floor = Polygon(walk["outer"], walk["holes"])
    if not floor.is_valid or floor.is_empty:
        raise ValueError("invalid walk polygon: " + explain_validity(floor))
    obstacles = []
    for b in room["boxes"]:
        if b["z0"] < 1.5 and b["z1"] > .25:
            rect = box(-b["hx"], -b["hy"], b["hx"], b["hy"])
            obstacles.append(translate(rotate(rect, b["yaw"], origin=(0, 0)), b["x"], b["y"]))
    free = floor.difference(unary_union(obstacles))
    # Advance the centre by its radius beyond the inner wall, plus 1 cm
    # to be strictly inside the rounded exported ring.
    start = Point(0, room["door"]["wall"] + walk["radius"] + .01)
    for part in getattr(free, "geoms", [free]):
        if part.contains(start):
            return part, free
    raise ValueError(f"threshold blocked at {start}")


def cart_bay(free, spots):
    """Match ShopCart.Park's first qualifying bay, including the handle."""
    for i in range(10):
        for x in (2.3, -2.3):
            y = 3 + .75 * i
            if any(abs(p["x"] - x) < .7 and abs(p["y"] - y + .35) < 1.35 for p in spots):
                continue
            if all(free.contains(Point(x + .26*k, y + .25*j))
                   for j in range(-5, 3) for k in (-1, 0, 1)):
                return box(x - .26, y - 1.25, x + .26, y + .5)
    raise ValueError("no free Home Depot cart bay")


def check(name, out=OUT):
    room = json.loads((out / (name + ".json")).read_text())
    finite(room)
    if room["name"] != name:
        raise ValueError("wrong room name")
    door = room["door"]
    radius = room["walk"]["radius"]
    if radius <= 0 or door["width"] <= 2 * radius or door["height"] < 1.7 or door["wall"] < 0:
        raise ValueError(f"invalid opening {door} for walk radius {radius}")
    hits = blocked(room, out)
    connected, free = reachable(room)
    faults = []
    if hits:
        faults.append(f"fixed triangles in doorway {dict(hits)}")
    targets = [("spawn", room["spawn"])] + [(a["label"], a) for a in room["actions"]]
    for label, target in targets:
        if not connected.contains(Point(target["x"], target["y"])):
            faults.append(f"unreachable {label} at ({target['x']}, {target['y']})")
    extra = ""
    if name == "homedepot":
        bay = cart_bay(free, room["spots"])
        if not connected.covers(bay):
            faults.append("cart or handle inaccessible from entrance")
        extra = f", cart ({bay.centroid.x:.2f}, {bay.centroid.y + .375:.2f})"
    print(f"{name} measured: door {door['width']:.2f} × {door['height']:.2f} m, "
          f"connected walk {connected.area:.1f} m², {len(targets)} targets, "
          f"{sum(hits.values())} fixed triangles in doorway{extra}")
    return faults


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rooms", nargs="*", help=", ".join(ROOMS))
    names = parser.parse_args().rooms or ROOMS
    failed = False
    for name in names:
        if name not in ROOMS:
            parser.error(f"unknown public room {name}")
        try:
            errors = check(name)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            errors = [str(exc)]
        for error in errors:
            print(f"{name} FAIL: {error}")
            failed = True
    print("Advisory: check exterior alignment, moving leaves and traversal in the player.")
    raise SystemExit(int(failed))
