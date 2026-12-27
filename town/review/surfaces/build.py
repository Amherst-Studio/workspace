"""Run from geo with run.sh py, then run.sh blender, then run.sh py ... pack OUTPUT."""

import itertools
import json
import math
import sys
import zlib
from pathlib import Path

import mesh
import numpy as np

G = Path.cwd()
D = Path("/tmp/surface438-review")
IDS = {"house": "toa-64", "shop": "ma-114259_902069"}
sys.path.insert(0, str(G / "engine"))


# Representative fired faces (sRGB), ignoring mortar. No tint on the scans.
BRICKS = {
    "trial_red": (165, 98, 68),
    "trial_brown": (111, 74, 64),
    "trial_buff": (149, 124, 102),
}
SCANS = {**dict(zip(BRICKS, (3.0, 1.07, 1.24))), "trial_roof": 2.24}
EXTRA = ["runoff", "dust", *SCANS]


def assign(d):
    for i, c in enumerate(d["colors"]):
        mask = (d["slot"] == 4) & (d["color"] == i)
        if not mask.any():
            continue
        rgb = np.array(list(bytes.fromhex(c[1:])))
        closest = min(BRICKS, key=lambda k: np.linalg.norm(rgb - BRICKS[k]))
        d["slot"][mask] = len(mesh.SLOTS) + EXTRA.index(closest)
        print("saved swatch", c, closest)
    d["slot"][d["slot"] == 10] = len(mesh.SLOTS) + EXTRA.index("trial_roof")


def shells():
    import compile as compiler
    import pavement
    import terrain

    # Isolated review stand. Neither survey nor ground pages ship in this checkout.
    terrain.height = lambda *args: 0.0
    pavement.over = lambda *args: 0.0
    records = {
        r["id"]: r for r in json.loads(Path("records/buildings.json").read_text())
    }
    for key in IDS.values():
        r = records[key]
        assert not r["protected"] and not (G / "out/landmarks" / f"{key}.npz").exists()
        compiler.compile_to(r, str(D / "before"))


def pack_sample(out):
    import pack

    # Keep the production shell, kit and slot lists untouched.
    pack.G = str(D)
    for name in ("records", "lib"):
        if not (D / name).exists():
            (D / name).symlink_to(G / name)
    scales = json.loads((G / "tex/scale.json").read_text())
    (D / "tex").mkdir(exist_ok=True)
    pack.MODELS = set()
    pack.without_record = lambda known: []
    pack.SLOTS = [*mesh.SLOTS, "runoff", "dust"]
    scales.update(SCANS)
    pack.DETAIL += ("runoff", "dust")
    # Slot names carry stable finish age through the existing per-cell batching.
    for key in IDS.values():
        path = D / "after" / f"{key}.npz"
        meta, lods = mesh.load(path)
        slots = lods[0]["slot"]
        source = slots.copy()
        for s in (0, 1, *range(20, 24)):
            if not np.any(source == s):
                continue
            kind = (mesh.SLOTS + EXTRA)[s]
            name = kind + "@" + str(zlib.crc32(key.encode()) % 997)
            slots[source == s] = len(pack.SLOTS)
            pack.SLOTS.append(name)
            if kind in scales:
                scales[name] = scales[kind]
                pack.DETAIL += (name,)
        save(D / "packed" / path.name, meta, lods)
    pack.SHELLS = str(D / "packed")
    (D / "tex/scale.json").write_text(json.dumps(scales))
    sample = D / "sample"
    sample.write_text("\n".join(IDS.values()))
    sys.argv = ["pack.py", "--sample", str(sample), "--out", out]
    pack.main()


def save(path, meta, lods):
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        path,
        meta=json.dumps(meta),
        **{k + str(i): v for i, d in enumerate(lods) for k, v in d.items()},
    )


def bevel(d, limit, kit):
    import bmesh
    import bpy

    # Weld only matching trim, never wall faces or glass. Leave open backs open.
    pos = d["pos"]
    mask = np.isin(d["slot"], [0] if kit else [0, 14])
    mask &= np.repeat(pos[:, 2].reshape(-1, 3).max(1) <= limit, 3)
    if kit:
        # Keep the original door fields, panel reveals, sash and sloping sill profile.
        mask &= d["colors"][d["color"]] == "trim"
        mask &= np.repeat(pos[:, 2].reshape(-1, 3).max(1) > 0, 3)
    if not kit:
        mask &= np.repeat(pos[:, 2].reshape(-1, 3).min(1) >= -0.3, 3)
    parts = [{k: v[~mask] for k, v in d.items() if k != "colors"}]
    for sl, co in set(zip(d["slot"][mask], d["color"][mask])):
        points = pos[mask & (d["slot"] == sl) & (d["color"] == co)]
        verts, inv = np.unique(points, axis=0, return_inverse=True)
        me = bpy.data.meshes.new("trim")
        me.from_pydata(verts.tolist(), [], inv.reshape(-1, 3).tolist())
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.normal_update()
        edges = [e for e in bm.edges if e.is_contiguous and e.calc_face_angle() < 0.001]
        bmesh.ops.dissolve_edges(bm, edges=edges, use_verts=False)
        bm.normal_update()
        edges = [
            e
            for e in bm.edges
            if e.is_contiguous
            and 1.2 < e.calc_face_angle() < 1.9
            and e.calc_length() > 0.05
        ]
        bmesh.ops.bevel(bm, geom=edges, offset=0.008, segments=1, clamp_overlap=True)
        bm.normal_update()
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new("trim", me)
        bpy.context.scene.collection.objects.link(obj)
        mod = obj.modifiers.new("Area weighted", "WEIGHTED_NORMAL")
        mod.mode = "FACE_AREA"
        mod.weight = 80
        result = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        loops = [l for t in result.loop_triangles for l in t.loops]
        p = np.array(
            [result.vertices[result.loops[l].vertex_index].co[:] for l in loops],
            np.float32,
        )
        n = np.array([result.corner_normals[l].vector[:] for l in loops], np.float32)
        # Bevel intersections can leave zero-area corner triangles.
        a, b, c = p.reshape(-1, 3, 3).transpose(1, 0, 2)
        valid = np.repeat(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-8, 3)
        p, n = p[valid], n[valid]
        n /= np.linalg.norm(n, axis=1)[:, None]
        parts.append(
            {
                "pos": p,
                "nrm": n,
                "uv": p[:, :2],
                "slot": np.full(len(p), sl),
                "color": np.full(len(p), co),
            }
        )
    return dict(
        colors=d["colors"],
        **{k: np.concatenate([a[k] for a in parts]) for k in parts[0]},
    )


def marks(d, m):
    # UV v controls opacity on a shared linear ramp. Taper runs to the bottom.
    def strip(start, along, down, slot=18, taper=1, strength=0.34):
        a = np.array(start)
        b = a + along
        c = (a + b) / 2 + down
        p = np.array([a, b, c + along * taper / 2, c - along * taper / 2])
        n = np.cross(down, along)
        n = n / np.linalg.norm(n)
        idx = [0, 3, 2, 0, 2, 1]
        for k, v in {
            "pos": p[idx],
            "nrm": [n] * 6,
            "uv": np.array([[0, strength], [1, strength], [1, 0], [0, 0]])[idx]
            if slot == 18
            else np.array([[0, 1], [1, 1], [1, 0], [0, 0]])[idx],
            "slot": [slot] * 6,
            "color": [0] * 6,
        }.items():
            d[k] = np.concatenate([d[k], np.asarray(v, d[k].dtype)])

    up = np.array([0.0, 0.0, 1.0])
    # Rectangular wall quads, skipping pilasters and below-grade faces.
    for i in range(0, len(d["pos"]) - 5, 3):
        if d["slot"][i] == 15 and m["style"] == "retail":
            a, b, c = d["pos"][i : i + 3]
            n = d["nrm"][i]
            if (
                abs(a[2] - 0.65) < 0.02
                and abs(a[2] - b[2]) < 0.001
                and np.linalg.norm(b - a) > 1
            ):
                r = (b - a) / np.linalg.norm(b - a)
                for edge in (a + 0.08 * r, b - 0.16 * r):
                    strip(edge + n * 0.025, r * 0.08, -up * 0.32, 18, 0.2)
                strip(a + n * 0.026, b - a, -up * 0.018, 19)
        if d["slot"][i] not in (1, 4):
            continue
        a, b, c = d["pos"][i : i + 3]
        n = d["nrm"][i]
        if abs(n[2]) > 0.01 or abs(b[2] - a[2]) > 0.001 or np.linalg.norm(b - a) < 1:
            continue
        if a[2] < 0.5 and c[2] > 0.1:
            base = a + n * 0.009 - up * a[2]
            # Lower edge strongest, reverse both axes to preserve winding.
            if m["style"] == "retail":
                # Piecewise varying splash height with a continuous faded edge.
                length = np.linalg.norm(b - a)
                count = int(np.ceil(length / 0.19))
                rng = np.random.default_rng(i)
                heights = (
                    0.5
                    + 0.05 * np.sin(np.arange(count + 1) * 0.43)
                    + rng.uniform(-0.045, 0.045, count + 1)
                )
                for k in range(count):
                    start = base + (b - a) * (1 - k / count) + up * 0.15
                    strip(
                        start,
                        (a - b) / count,
                        up * (heights[k] - 0.15),
                        strength=rng.uniform(0.75, 1.0),
                    )
                    d["pos"][-6:][[2, 4], 2] = heights[k + 1]
                    # A few isolated splash flecks above the continuous damp.
                    for _ in range(2):
                        at = (
                            start
                            + (a - b) / count * rng.random()
                            + n * 0.007
                            + up * rng.uniform(0.11, 0.40)
                        )
                        strip(
                            at,
                            (a - b) / length * rng.uniform(0.009, 0.027),
                            up * rng.uniform(0.012, 0.038),
                            taper=0.22,
                            strength=0.56,
                        )
            else:
                strip(base + (b - a), a - b, up * min(0.48, c[2]))
        if (
            abs(n[:2] @ m["front_n"]) < 0.95
            and c[2] > 2.8
            and abs(c[2] - d["pos"][i + 5, 2]) < 0.01
        ):
            strip(a + n * 0.009 + up * (c[2] - a[2]), b - a, -up * 0.24)
    for name, x, y, z, yaw, sx, sz in m["pieces"]:
        r = np.array([math.cos(yaw), math.sin(yaw), 0])
        n = np.cross(r, up)
        p = np.array([x, y, z])
        if name.startswith("win_"):
            for side in (-1, 1):
                strip(
                    p + r * (side * 0.44 - 0.057) + n * 0.014 - up * 0.04,
                    r * 0.114,
                    -up * 0.53,
                    18,
                    0.15,
                )

        if name.startswith("downspout"):
            strip(p + n * 0.014 - r * 0.1 + up * 0.78, r * 0.2, -up * 0.74, 18, 0.35)
        if name == "door_panel":
            # Fade wear toward the edge of a thumb-sized oval around the pull.
            centre = p + n * 0.049 + r * 0.39 + up * 0.985
            t = np.linspace(0, 2 * np.pi, 13)
            ring = (
                centre
                + np.cos(t[:, None]) * 0.065 * r
                + np.sin(t[:, None]) * 0.096 * up
            )
            fan = np.array(
                [[centre, a, b] for a, b in itertools.pairwise(ring)]
            ).reshape(-1, 3)
            for k, v in {
                "pos": fan,
                "nrm": [n] * 36,
                "uv": [[0, 1], [0, 0], [0, 0]] * 12,
                "slot": [19] * 36,
                "color": [0] * 36,
            }.items():
                d[k] = np.concatenate([d[k], np.asarray(v, d[k].dtype)])
            strip(p + n * 0.136 - r * 0.52, r * 1.04, -up * 0.025, 19)


def bands(d, seed):
    """Change tile phase at real horizontal joints, by whole shingle tabs."""
    rng = np.random.default_rng(seed)
    keep = np.ones(len(d["pos"]), bool)
    extra = []
    for i in range(0, len(keep) - 5, 3):
        s = d["slot"][i]
        if not keep[i] or s != 10:
            continue
        j = slice(i, i + 6)
        uv = d["uv"][j]
        a, b, c = uv[:3]
        if not (
            np.all(d["slot"][j] == s)
            and abs(a[1] - b[1]) < 0.001
            and abs(b[0] - c[0]) < 0.001
            and b[0] - a[0] > 3
            and c[1] - b[1] > 1
            and len(np.unique(d["pos"][j], axis=0)) == 4
        ):
            continue
        step, origin, width, num = 0.56, 0.0518, 0.32, 7
        cuts = np.arange(-32, 33) * step - origin
        edges = [a[1], *cuts[(cuts > a[1] + 0.02) & (cuts < c[1] - 0.02)], c[1]]
        keep[j] = False
        for lo, hi in itertools.pairwise(edges):
            part = {k: v[j].copy() for k, v in d.items() if k != "colors"}
            v = np.where(uv[:, 1] > a[1] + 0.01, hi, lo)
            part["pos"] += ((v - uv[:, 1]) / (c[1] - a[1]))[:, None] * (
                part["pos"][2] - part["pos"][1]
            )
            part["uv"][:, 1] = v
            part["uv"][:, 0] += rng.integers(num) * width
            extra.append(part)
    for k in d:
        if k != "colors":
            d[k] = np.concatenate([d[k][keep]] + [a[k] for a in extra])


def prepare():
    for label, key in IDS.items():
        m, L = mesh.load(D / "before" / f"{key}.npz")
        total = [len(L[0]["pos"]) // 3]
        L[0] = bevel(L[0], 4, False)
        marks(L[0], m)
        seed = zlib.crc32(key.encode())
        bands(L[0], seed)
        assign(L[0])
        for s, period in [(1, 3), *enumerate(SCANS.values(), 20)]:
            L[0]["uv"][L[0]["slot"] == s, 0] += period * (seed % 997) / 997
        total.append(len(L[0]["pos"]) // 3)
        for piece in m["pieces"]:
            name = piece[0]
            meta, lods = mesh.load(G / "out/kit" / f"{name}.npz")
            total[0] += len(lods[0]["pos"]) // 3
            if piece[3] < 4 and name.startswith(("door_", "win_")):
                lods[0] = bevel(lods[0], (4 - piece[3]) / piece[6], True)
                piece[0] = name + "_close"
            if name.startswith("win_"):
                piece[0] += "_438"
            total[1] += len(lods[0]["pos"]) // 3
            save(D / "out/kit" / f"{piece[0]}.npz", meta, lods)
        assert total[1] < 24000
        print("saved", label, total, seed % 997)
        save(D / "after" / f"{key}.npz", m, L)


if __name__ == "__main__":
    if "bpy" in sys.modules:
        prepare()
    elif len(sys.argv) > 1:
        pack_sample(sys.argv[2])
    else:
        shells()
