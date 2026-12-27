"""Blender comparison using the sibling game's linear gain and tangent normal textures."""

import json
import sys
import zlib
from pathlib import Path

import bpy
import mathutils
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from build import BRICKS, EXTRA, IDS, SCANS, D, G, mesh

T = G.parents[2] / "game/Assets/Resources/Fabric"
scales = json.loads(Path("tex/scale.json").read_text())
schemes = json.loads(Path("lib/schemes.json").read_text())
names = mesh.SLOTS + EXTRA
scales.update(SCANS)
smooth = dict(mesh.SMOOTH, paint=0.36, brick=0.17, roof_asphalt=0.11)


def material(s):
    if s in mats:
        return mats[s]
    m = mats[s] = bpy.data.materials.new(s)
    m.use_nodes = True
    tree = m.node_tree
    new = tree.nodes.new
    link = tree.links.new
    b = tree.nodes["Principled BSDF"]

    def tex(path):
        t = new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(path), check_existing=True)
        t.image.colorspace_settings.name = "Non-Color"
        t.image.alpha_mode = "CHANNEL_PACKED"
        return t.outputs

    if s == "trial_marks":
        b.inputs["Base Color"].default_value = (0.018, 0.012, 0.007, 1)
        link(tex(ROOT / "trial_marks.png")[1], b.inputs["Alpha"])
        return m
    if s in ("dust", "runoff"):
        b.inputs["Base Color"].default_value = (
            (0.52, 0.42, 0.29, 1) if s == "dust" else (0.018, 0.012, 0.007, 1)
        )
        v = new("ShaderNodeSeparateXYZ")
        link(new("ShaderNodeTexCoord").outputs["UV"], v.inputs[0])
        scale = new("ShaderNodeMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = 0.15 if s == "dust" else 0.68
        link(v.outputs[1], scale.inputs[0])
        link(scale.outputs[0], b.inputs["Alpha"])
        return m
    src = new("ShaderNodeVertexColor").outputs[0]
    b.inputs["Roughness"].default_value = 1 - smooth.get(s, 0)
    b.inputs["Metallic"].default_value = 0.55 if s == "metal" else 0
    if s in scales and s != "glass":
        mult = new("ShaderNodeMixRGB")
        mult.blend_type = "MULTIPLY"
        mult.inputs[0].default_value = 1
        link(src, mult.inputs[1])
        base = (ROOT if s in SCANS else T) / (s + "_base.png")
        if after and s == "clapboard":
            base = ROOT / "trial_lap_base.png"
        tile = tex(base)
        if s in BRICKS:
            mix = new("ShaderNodeMixRGB")
            link(tile[1], mix.inputs[0])
            link(src, mix.inputs[2])
            lum = new("ShaderNodeVectorMath")
            lum.operation = "DOT_PRODUCT"
            lum.inputs[1].default_value = (0.2126, 0.7152, 0.0722)
            link(src, lum.inputs[0])
            link(lum.outputs["Value"], mix.inputs[1])
            link(mix.outputs[0], mult.inputs[1])
        link(tile[0], mult.inputs[2])
        src = mult.outputs[0]
        normal = new("ShaderNodeNormalMap")
        normal.inputs[0].default_value = 0.9
        link(
            tex((ROOT if s in SCANS else T) / (s + "_normal.png"))[0], normal.inputs[1]
        )
        link(normal.outputs[0], b.inputs["Normal"])
        if after and (s in SCANS or s == "clapboard"):
            mask = tex(ROOT / (s + "_mask.png"))
            inv = new("ShaderNodeMath")
            inv.operation = "MULTIPLY_ADD"
            inv.inputs[1].default_value = -age
            inv.inputs[2].default_value = 1
            link(mask[1], inv.inputs[0])
            link(inv.outputs[0], b.inputs["Roughness"])
            # Approximate sky fraction in the preview only. URP applies AO to indirect light.
            sep = new("ShaderNodeSeparateXYZ")
            link(mask[0], sep.inputs[0])
            ao = new("ShaderNodeMixRGB")
            ao.blend_type = "MULTIPLY"
            ao.inputs[0].default_value = 0.45
            link(src, ao.inputs[1])
            link(sep.outputs[1], ao.inputs[2])
            src = ao.outputs[0]
    if not after and s in ("brick", "clapboard", "roof_asphalt", "paint"):
        # Approximate the old transparent wash in Blender. Unity Perlin differs.
        noise = new("ShaderNodeTexNoise")
        stretch = new("ShaderNodeVectorMath")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = (32, 2, 1)
        link(new("ShaderNodeTexCoord").outputs["UV"], stretch.inputs[0])
        link(stretch.outputs[0], noise.inputs[0])
        noise.inputs["Scale"].default_value = 1
        strength = new("ShaderNodeMath")
        strength.operation = "MULTIPLY_ADD"
        strength.use_clamp = True
        strength.inputs[1].default_value = 0.26 if s == "roof_asphalt" else 0.19
        strength.inputs[2].default_value = -0.067
        link(noise.outputs[0], strength.inputs[0])
        wash = new("ShaderNodeMixRGB")
        link(strength.outputs[0], wash.inputs[0])
        link(src, wash.inputs[1])
        wash.inputs[2].default_value = (0.14, 0.15, 0.09, 1)
        src = wash.outputs[0]
    link(src, b.inputs["Base Color"])
    return m


def obj(d, at=(0, 0, 0), yaw=0, sx=1, sz=1):
    me = bpy.data.meshes.new("surface")
    count = len(d["pos"])
    me.from_pydata(d["pos"].tolist(), [], np.arange(count).reshape(-1, 3).tolist())
    uv = d["uv"].copy()

    def linear(c):
        h = scheme.get(c, c)
        return [
            ((int(h[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (1, 3, 5)
        ]

    col = np.ones((count, 4), np.float32)
    col[:, :3] = np.array([linear(c) for c in d["colors"]])[d["color"]]
    slots = np.unique(d["slot"])
    for slot in slots:
        s = names[slot]
        me.materials.append(material(s))
        if s in scales and s != "glass":
            uv[d["slot"] == slot] /= scales[s]
            if s in BRICKS:
                col[d["slot"] == slot, :3] *= 2.5
            elif s in SCANS:
                col[d["slot"] == slot, :3] = 1
            else:
                col[d["slot"] == slot, :3] *= 1.25
    me.uv_layers.new().data.foreach_set("uv", uv.ravel())
    me.color_attributes.new("paint", "FLOAT_COLOR", "CORNER").data.foreach_set(
        "color", col.ravel()
    )
    me.polygons.foreach_set(
        "material_index", np.searchsorted(slots, d["slot"][::3]).astype(np.int32)
    )
    me.polygons.foreach_set("use_smooth", np.ones(count // 3, bool))
    me.update()
    me.normals_split_custom_set(d["nrm"].tolist())
    o = bpy.data.objects.new("surface", me)
    sc.collection.objects.link(o)
    o.location = at
    o.rotation_euler.z = yaw
    o.scale = (sx, 1, sz)


draft = "draft" in sys.argv
for label, key in IDS.items():
    if "house-only" in sys.argv and label != "house":
        continue
    for stage in ["after"] if draft or "after" in sys.argv else ["before", "after"]:
        after = stage == "after"
        age = 0.9 + 0.1 * (zlib.crc32(key.encode()) % 997) / 997
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        mats = {}
        m, L = mesh.load(D / stage / f"{key}.npz")
        scheme = schemes[m["scheme"]]
        obj(L[0])
        for name, x, y, z, yaw, sx, sz in m["pieces"]:
            obj(
                mesh.load((D if after else G) / "out/kit" / f"{name}.npz")[1][0],
                (x, y, z),
                yaw,
                sx,
                sz,
            )
        bpy.ops.mesh.primitive_plane_add(size=200)
        ground = bpy.data.materials.new("ground")
        ground.diffuse_color = (
            (0.17, 0.2, 0.125, 1) if label == "house" else (0.18, 0.18, 0.17, 1)
        )
        bpy.context.object.data.materials.append(ground)
        sc.world = bpy.data.worlds.new("sky")
        sc.world.use_nodes = True
        bg = sc.world.node_tree.nodes["Background"]
        bg.inputs[0].default_value = (0.72, 0.81, 0.94, 1)
        bpy.ops.object.light_add(type="SUN")
        sun = bpy.context.object
        bpy.ops.object.camera_add()
        cam = sc.camera = bpy.context.object
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 3 if draft else 32
        sc.cycles.max_bounces = 2
        sc.cycles.use_denoising = False
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.render.resolution_x = 480 if draft else 960
        sc.render.resolution_y = 320 if draft else 640
        n = mathutils.Vector((*m["front_n"], 0)).normalized()
        r = mathutils.Vector((-n.y, n.x, 0))
        up = mathutils.Vector((0, 0, 1))
        sun.rotation_euler = (
            (-n * 0.46 + r - up * 0.31).to_track_quat("-Z", "Y").to_euler()
        )
        for dist in [3, 15, 1] if after and label == "shop" else [3, 15]:
            house = label == "house"
            target = n * (7.22 if house else 19.48) + r * (
                (1.38 if house else -10.95) if dist == 3 else (0 if house else -2)
            )
            cam.location = target + n * dist - r * (0.6 if dist == 3 else 2) + up * 1.62
            if house and dist == 15:
                cam.location = target + n * dist - r * 12 + up * 6.4
                target -= n * 4
            if not house and dist == 3:
                cam.location = target + n * dist - r * 3.66 + up * 2.18
                target -= r * 1.25 + n * 0.9
            if dist == 1:
                target = n * 16.7 - r * 11.61 - up * 1.6
                cam.location = target + up * 3.1 - r + n * 0.21
            cam.rotation_euler = (
                (target + up * (1.5 if dist == 3 else 3.1) - cam.location)
                .to_track_quat("-Z", "Y")
                .to_euler()
            )
            cam.data.lens = 32 if dist <= 3 else (32 if house else 23)
            for light in ["sun"] if draft or dist == 1 else ["sun", "overcast"]:
                bg.inputs[1].default_value = 0.46 if light == "sun" else 0.95
                sun.data.energy = 3.1 if light == "sun" else 0
                sc.render.filepath = str(
                    (D if draft else ROOT) / f"{label}-{dist}m-{light}-{stage}.png"
                )
                bpy.ops.render.render(write_still=True)
                print("saved", sc.render.filepath)
