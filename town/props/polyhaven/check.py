"""Check actual exported data with blender -b --python-exit-code 1 -P check.py."""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from io_scene_fbx import parse_fbx
from PIL import Image

sys.path.insert(0, str(Path.cwd()))
from fetch import names


def children(node, tag):
    return [child for child in node.elems if child.id == tag]


def one(node, tag):
    (child,) = children(node, tag)
    return child


def check(entry):
    name = entry["name"]
    directory = Path(name)
    fbx = directory / (name + ".fbx")
    root, _ = parse_fbx.parse(str(fbx))
    settings = one(one(root, b"GlobalSettings"), b"Properties70")
    props = {p.props[0]: p.props[-1] for p in settings.elems}
    # FBX expresses a unit in centimetres. 100 means one metre per coordinate.
    assert props[b"UnitScaleFactor"] == 100 and props[b"UpAxis"] == 1
    objects = one(root, b"Objects")
    assert len(children(objects, b"Material")) == 1
    assert len(children(objects, b"Geometry")) == 3
    for geometry in children(objects, b"Geometry"):
        for channel in (b"Normals", b"Tangents"):
            values = one(one(geometry, b"LayerElement" + channel[:-1]), channel).props[
                0
            ]
            assert len(values) and np.isfinite(values).all()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx), use_image_search=False)
    models = bpy.context.scene.objects
    assert len(models) == 3
    expected = np.array([entry["size_m"][key] for key in "xyz"])
    for i, count in enumerate(entry["triangles"]):
        obj = models[f"{name}_LOD{i}"]
        mesh = obj.data
        assert len(mesh.materials) == 1 and len(mesh.uv_layers) == 1
        assert len(mesh.loop_triangles) == count == len(mesh.polygons)
        assert 0 < count <= [9000 if name.startswith("Shrub") else 6000, 1260, 300][i]
        assert np.allclose(obj.scale, 1) and np.allclose(obj.location, 0)
        v = np.array([obj.matrix_world @ x.co for x in mesh.vertices])[:, [0, 2, 1]]
        lo, hi = v.min(0), v.max(0)
        assert abs(lo[1]) < 1e-5 and np.allclose((hi + lo)[[0, 2]], 0, atol=1e-5)
        assert np.allclose(hi - lo, expected, rtol=0.05)
        if name in ("Hydrant", "LitterBin", "Bench"):
            axis, target = {
                "Hydrant": (1, 0.75),
                "LitterBin": (1, 0.95),
                "Bench": (0, 1.5),
            }[name]
            assert abs(hi[axis] / target * (2 if axis == 0 else 1) - 1) < 0.05
        if name == "CafeSet":
            tabletop = v[(abs(v[:, 0]) < 0.30) & (abs(v[:, 2]) < 0.30), 1]
            assert abs(tabletop.max() / 0.74 - 1) < 0.05, tabletop.max()
    plant = name.startswith(("Planter", "Shrub"))
    for suffix in ("Base.png" if plant else "Base.jpg", "Normal.png", "Mask.png"):
        with Image.open(directory / (name + "_" + suffix)) as im:
            im.load()
            assert im.size == (entry["texture_size"],) * 2
            if suffix == "Mask.png":
                assert im.mode == "RGBA" and im.getextrema()[2] == (0, 0)
            if suffix == "Base.png":
                assert im.mode == "RGBA"
    print("Verified", name, entry["triangles"], flush=True)


entries = json.loads(Path("manifest.json").read_text())
assert [e["name"] for e in entries] == [n for n in names if n != "Skip"]
for entry in entries:
    check(entry)
with Image.open("sheet.jpg") as sheet:
    sheet.verify()
size = sum(
    p.stat().st_size
    for p in Path(".").rglob("*")
    if p.is_file() and p.parts[0] not in (".work", "__pycache__")
)
assert size <= 70000000
print("Pack bytes", size)
