"""Run from this directory with blender -b --factory-startup -P build.py [-- Name ...]."""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path.cwd()))
from fetch import ids, names

plants = {
    "PlanterBox01": "potted_plant_02",
    "PlanterBox02": "potted_plant_02",
    "PlanterPotClay": "potted_plant_04",
}
rotate = {"CafeSet", "PlasticCrate", "PicnicTable", "Shrub02", "Shrub04"}


def bounds(mesh):
    coords = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", coords)
    v = coords.reshape(-1, 3)
    return v.min(0), v.max(0)


def fit(mesh, size=None):
    lo, hi = bounds(mesh)
    extent = hi - lo
    offset = -(lo + hi) / 2
    offset[2] = -lo[2]
    scale = size / extent if size is not None else np.ones(3)
    mesh.transform(Matrix.Diagonal((*scale, 1)) @ Matrix.Translation(offset))
    return extent


def source(name, asset):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for code in [asset] + ([plants[name]] if name in plants else []):
        bpy.ops.import_scene.gltf(filepath=str(Path(".work") / code / "model.gltf"))
    bpy.ops.object.select_all(action="DESELECT")
    for obj in list(bpy.context.scene.objects):
        key = obj.name
        if (
            "_aged" in key
            or "_rust" in key
            or (name in ("Shrub02", "Shrub03") and not key.endswith("_a"))
            or (
                key.startswith("potted")
                and not key.endswith(("_leaves", "_plant", "_ground"))
            )
        ):
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        mesh = obj.data
        mesh.transform(obj.matrix_world)
        obj.matrix_world = Matrix.Identity(4)
        if key.startswith("potted"):
            scale, z = (
                (1.47, -0.018)
                if name == "PlanterPotClay"
                else (0.84, 0.134 if name == "PlanterBox01" else 0.167)
            )
            mesh.transform(Matrix.Translation((0, 0, z)) @ Matrix.Scale(scale, 4))
        if name == "CafeSet":
            lo, hi = bounds(mesh)
            mesh.transform(Matrix.Translation((0, 0, -lo[2])))
            if key.endswith("_table"):
                cafe_scale = 0.74 / (hi[2] - lo[2])
        if name in plants or name in ("CafeSet", "PicnicTable"):
            uv = mesh.uv_layers.active.data
            for face in mesh.polygons:
                right = (
                    key.startswith("potted")
                    or key.endswith("_table")
                    or face.material_index == 1
                )
                for j in face.loop_indices:
                    uv[j].uv.x = (uv[j].uv.x + int(right)) * 0.5
        mesh.materials.clear()
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
    bpy.ops.object.join()
    obj = bpy.context.object
    mesh = obj.data
    if mesh.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if name in ("Shrub01", "Shrub04"):
        # The glTF contains a whole nursery row in a single object.
        low, high = (0.45, 0.8) if name == "Shrub01" else (0.09, 0.24)
        bmesh.ops.delete(
            bm, geom=[v for v in bm.verts if not low < v.co.x < high], context="VERTS"
        )
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000001)
    bm.normal_update()
    for edge in bm.edges:
        if edge.calc_face_angle(0) > math.radians(48):
            edge.smooth = False
    bm.to_mesh(mesh)
    bm.free()
    if name in rotate:
        mesh.transform(Matrix.Rotation(math.pi / 2, 4, "Z"))
    size = fit(mesh)
    if name == "Bench":
        size[0] = 1.5
    if name in ("Hydrant", "LitterBin"):
        size *= (0.75 if name == "Hydrant" else 0.95) / size[2]
    if name == "CafeSet":
        size *= cafe_scale
    fit(mesh, size)
    mesh.materials.append(bpy.data.materials.new(name))
    return obj, size


def components(bm):
    left = set(bm.verts)
    while left:
        seed = min(left, key=lambda v: v.index)
        left.remove(seed)
        group = [seed]
        for v in group:
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in left:
                    left.remove(w)
                    group.append(w)
        yield group


def prune(mesh, name):
    # Remove small independent hardware before collapse so it cannot consume
    # the entire budget at the expense of the large continuous surfaces.
    limit = {
        "Hydrant": 0.15,
        "LitterBin": 0.24,
        "PowerBox01": 0.08,
        "Manhole": 0.2,
        "CafeSet": 0.3,
        "PlanterBox01": 0.21,
        "PlanterBox02": 0.21,
        "Shrub04": 0.023,
        "WoodenCrate": 0.11,
    }.get(name)
    if limit is None:
        return
    bm = bmesh.new()
    bm.from_mesh(mesh)
    drop = []
    for group in components(bm):
        xyz = np.array([v.co for v in group])
        extent = np.ptp(xyz, 0)
        if name == "Hydrant" and len(group) in (912, 1179, 1243):
            # Retain both side caps and the pipes between them and the barrel.
            continue
        if np.linalg.norm(extent) < limit:
            drop.extend(group)
        elif (
            name.startswith("PlanterBox")
            and len(group) < 300
            and xyz[:, 2].max() < 0.47
        ):
            # Reduce each outer board to its four original corner samples.
            center = xyz.mean(0)
            axis = int(np.argmin(extent))
            if extent[axis] < 0.06 and np.median(extent) > 0.075:
                uv = bm.loops.layers.uv.active
                direction = np.sign(center[axis])
                loops = [
                    l
                    for v in group
                    for l in v.link_loops
                    if l.face.normal[axis] * direction > 0.8
                ]
                if not loops:
                    continue
                corners = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    vec = np.roll([0, a, b], axis) / extent
                    corners.append(max(loops, key=lambda l: l.vert.co.dot(vec)))
                if len({l.vert for l in corners}) != 4:
                    continue
                verts = [bm.verts.new(l.vert.co) for l in corners]
                if direction < 0:
                    verts.reverse()
                    corners.reverse()
                face = bm.faces.new(verts)
                for dest, src in zip(face.loops, corners):
                    dest[uv].uv = src[uv].uv
                drop.extend(group)
        elif name == "CafeSet":
            # Keep broad faces of slats and folding rails for distant views.
            faces = {f for v in group for f in v.link_faces}
            main = max(faces, key=lambda f: (f.calc_area(), -f.index))
            normal = main.normal.copy()
            if normal.z < 0:
                normal.negate()
            for f in list(faces):
                if f.normal.dot(normal) < 0.82:
                    bm.faces.remove(f)
    bmesh.ops.delete(bm, geom=drop, context="VERTS")
    bmesh.ops.delete(
        bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES"
    )
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()


def close_lattice(obj, level):
    # Coarse distance-field remesh. The diamond perforations alone have a
    # higher topological triangle minimum than the entire distant mesh.
    from mathutils.bvhtree import BVHTree

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    tree = BVHTree.FromBMesh(bm)
    bm.clear()
    lo, hi = bounds(obj.data)
    step = 0.006
    radius = 0.015 if level == 1 else 0.019
    start = lo - radius - 2 * step
    dims = np.ceil((hi + radius - start) / step).astype(int) + 2
    occupied = np.array(
        [
            tree.find_nearest(p, radius)[0] is not None
            for p in np.indices(dims).reshape(3, -1).T * step + start
        ]
    ).reshape(dims)
    vertices = {}
    for axis in range(3):
        for side in (-1, 1):
            shell = occupied & ~np.roll(occupied, -side, axis=axis)
            for cell in np.argwhere(shell):
                corners = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    key = tuple(cell * 2 + np.roll([side, a, b], axis))
                    if key not in vertices:
                        vertices[key] = bm.verts.new(start + np.array(key) * step / 2)
                    corners.append(vertices[key])
                bm.faces.new(corners[::side])
    for _ in range(6):
        bmesh.ops.smooth_vert(
            bm,
            verts=list(bm.verts),
            factor=0.7,
            use_axis_x=True,
            use_axis_y=True,
            use_axis_z=True,
        )
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    fit(obj.data, hi - lo)


def simplify(obj, budget):
    mesh = obj.data
    if len(mesh.polygons) > budget:
        mod = obj.modifiers.new("Collapse", "DECIMATE")
        mod.use_collapse_triangulate = True
        mod.ratio = budget / len(mesh.polygons)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    mesh.validate()
    mesh.update()
    return len(mesh.polygons)


def build(name, asset):
    original, size = source(name, asset)
    counts = []
    for level, budget in enumerate(
        (9000 if name.startswith("Shrub") else 6000, 1200, 250)
    ):
        obj = original.copy()
        obj.data = original.data.copy()
        bpy.context.collection.objects.link(obj)
        obj.name = obj.data.name = f"{name}_LOD{level}"
        if level == 1 and name.startswith("PlanterBox"):
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            nails = [
                v
                for group in components(bm)
                if len(group) <= 26
                and np.linalg.norm(np.ptp([w.co for w in group], axis=0)) < 0.06
                for v in group
            ]
            bmesh.ops.delete(bm, geom=nails, context="VERTS")
            bm.to_mesh(obj.data)
            bm.free()
        if level == 2:
            prune(obj.data, name)
            budget = {
                "Hydrant": 298,
                "LitterBin": 290,
                "LawnChair": 292,
                "Manhole": 288,
                "PlanterBox01": 290,
                "PlanterBox02": 290,
                "Shrub04": 285,
                "CafeSet": 290,
            }.get(name, budget)
        if name == "PlasticCrate" and level:
            bpy.context.view_layer.objects.active = obj
            close_lattice(obj, level)
        count = simplify(obj, budget)
        if level == 2 and name in ("Hydrant", "LitterBin", "LawnChair"):
            obj.data.set_sharp_from_angle(angle=math.radians(44))
        if name == "PlasticCrate" and level:
            if not obj.data.uv_layers:
                obj.data.uv_layers.new()
            mod = obj.modifiers.new("Reproject", "DATA_TRANSFER")
            mod.object = original
            mod.use_loop_data = True
            mod.data_types_loops = {"UV"}
            mod.loop_mapping = "POLYINTERP_NEAREST"
            bpy.ops.object.modifier_apply(modifier=mod.name)
        fit(obj.data, size)
        counts.append(count)
    bpy.data.objects.remove(original, do_unlink=True)
    Path(name).mkdir(exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=f"{name}/{name}.fbx",
        object_types={"MESH"},
        axis_forward="-Z",
        axis_up="Y",
        apply_scale_options="FBX_SCALE_UNITS",
        bake_space_transform=True,
        use_tspace=True,
        bake_anim=False,
        path_mode="STRIP",
    )
    # Strip Blender's dummy absolute document URL without changing FBX offsets.
    output = Path(name) / (name + ".fbx")
    output.write_bytes(output.read_bytes().replace(b"/foobar.fbx", b"PolyHvn.fbx"))
    sources = [asset] + ([plants[name]] if name in plants else [])
    entry = {
        "name": name,
        "id": asset,
        "url": "https://polyhaven.com/a/" + asset,
        "licence": "CC0-1.0",
        "size_m": dict(zip("xyz", [round(float(v), 6) for v in size[[0, 2, 1]]])),
        "triangles": counts,
        "texture_size": 2048 if ids.index(asset) < 4 else 1024,
    }
    if len(sources) > 1:
        entry.update(
            plant_id=sources[1], plant_url="https://polyhaven.com/a/" + sources[1]
        )
    print("BUILT", name, counts, size, flush=True)
    Path(".work", name + ".json").write_text(json.dumps(entry))


args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
for name, asset in zip(names, ids):
    if name != "Skip" and (not args or name in args):
        build(name, asset)
if all(Path(".work", n + ".json").exists() for n in names if n != "Skip"):
    entries = [
        json.loads(Path(".work", n + ".json").read_text()) for n in names if n != "Skip"
    ]
    Path("manifest.json").write_text(json.dumps(entries, indent=2) + "\n")
