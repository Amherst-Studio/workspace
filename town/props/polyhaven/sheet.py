"""Run blender -b -t 4 --python-exit-code 1 -P sheet.py in the asset directory.

Rows are cached in .work. Pass names after -- to force individual rerenders.
Requires Pillow and DejaVu Sans.
"""

import sys
from io import BytesIO
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch import names

WIDTH, HEIGHT, CAPTION = 368, 264, 44
CACHE = Path(".work/sheet")
CACHE.mkdir(parents=True, exist_ok=True)


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        *color,
        1,
    )
    return mat


def surface(base):
    mat = material("Surface", (1, 1, 1))
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    shader = nodes["Principled BSDF"]

    def texture(file):
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(file))
        if file != base:
            tex.image.colorspace_settings.name = "Non-Color"
            tex.image.alpha_mode = "CHANNEL_PACKED"
        return tex.outputs

    diffuse = texture(base)
    link(diffuse["Color"], shader.inputs["Base Color"])
    if base.suffix == ".png":
        link(diffuse["Alpha"], shader.inputs["Alpha"])
    normal = nodes.new("ShaderNodeNormalMap")
    link(
        texture(base.with_name(base.parent.name + "_Normal.png"))["Color"],
        normal.inputs["Color"],
    )
    link(normal.outputs["Normal"], shader.inputs["Normal"])
    mask = texture(base.with_name(base.parent.name + "_Mask.png"))
    channels = nodes.new("ShaderNodeSeparateColor")
    link(mask["Color"], channels.inputs["Color"])
    link(channels.outputs[0], shader.inputs["Metallic"])
    invert = nodes.new("ShaderNodeMath")
    invert.operation = "SUBTRACT"
    invert.inputs[0].default_value = 1
    link(mask["Alpha"], invert.inputs[1])
    link(invert.outputs[0], shader.inputs["Roughness"])
    return mat


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 0
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (0.78, 0.81, 0.85)
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.data.energy = 2.1
    sun.data.angle = 0.12
    sun.rotation_euler = Vector((-0.28, -0.57, 1)).to_track_quat("Z", "Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(material("Ground", (0.60, 0.62, 0.63)))
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 4 * WIDTH / HEIGHT
    camera.rotation_euler = Vector((0.47, -1, 0.53)).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x = 4 * WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 100
    return scene


def render(name, fbx, base, output):
    scene = setup()
    bpy.ops.import_scene.fbx(filepath=str(fbx), use_image_search=False)
    models = [bpy.data.objects[f"{name}_LOD{i}"] for i in range(3)]
    mat = surface(base)
    for obj in models:
        obj.data.materials.clear()
        obj.data.materials.append(mat)

    rotation = scene.camera.rotation_euler.to_matrix()
    right, up, view = rotation.col
    scene.camera.location = view * 10 + up * 0.5

    # One orthographic frame. Keep all three detail views at identical scale
    # and offset, so that changes in the silhouettes remain visible.
    def bounds(obj):
        m = rotation.transposed().to_4x4() @ obj.matrix_world
        x, y, _ = zip(*(m @ vertex.co for vertex in obj.data.vertices))
        return min(x), max(x), min(y), max(y)

    boxes = [bounds(obj) for obj in models]
    left, rightmost, bottom, top = (
        fn(axis) for axis, fn in zip(zip(*boxes), (min, max, min, max))
    )
    pitch = WIDTH / HEIGHT
    scale = min(0.84 / (top - bottom), 0.87 * pitch / (rightmost - left))
    ref = models[0].copy()
    scene.collection.objects.link(ref)

    def place(obj, factor, x, y):
        obj.scale *= factor
        obj.location = (
            obj.location * factor
            + right * x
            + Vector((up.x, up.y, 0)) * (y / (1 - up.z**2))
        )

    for col, obj in enumerate(models):
        place(
            obj,
            scale,
            (col - 0.5) * pitch - scale * (rightmost + left) / 2,
            0.50 - scale * (top + bottom) / 2,
        )

    # Scale the post and its neighbouring LOD0 together for a true size comparison.
    extent = max(top, 1.8 * up.z)
    width = rightmost - left + 0.27
    factor = min(0.84 / (extent - bottom), 0.85 * pitch / width)
    x = -1.5 * pitch - factor * width / 2
    y = 0.5 - factor * (extent + bottom) / 2
    place(ref, factor, x + factor * (0.27 - left), y)
    colors = [
        material("Ink", (0.025, 0.07, 0.085)),
        material("Chalk", (0.93, 0.92, 0.87)),
    ]
    for i in range(6):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=0.042, depth=0.3, location=(0, 0, 0.3 * i + 0.15)
        )
        segment = bpy.context.object
        segment.data.materials.append(colors[i % 2])
        place(segment, factor, x + 0.05 * factor, y)

    scene.render.filepath = str(output.resolve())
    bpy.ops.render.render(write_still=True)
    counts = [len(obj.data.loop_triangles) for obj in models]
    return counts


def assemble(rows):
    ink = "#172e33"
    paper = "#f8faf9"
    accent = "#8fe6c2"
    font = ImageFont.truetype("DejaVuSans.ttf", 18)
    bold = ImageFont.truetype("DejaVuSans-Bold.ttf", 19)
    title = ImageFont.truetype("DejaVuSans-Bold.ttf", 39)
    header = 100
    sheet = Image.new(
        "RGB", (4 * WIDTH, header + len(rows) * (HEIGHT + CAPTION)), paper
    )
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, sheet.width, header), fill=ink)
    d.text((25, 48), "Street furniture", fill=paper, font=title, anchor="lm")
    d.text((416, 50), "POLY HAVEN   /   CC0", fill=accent, font=bold, anchor="lm")
    d.text(
        (sheet.width - 25, 50),
        "1.8 m post in 30 cm bands     /     Detail views matched within each row",
        fill=paper,
        font=font,
        anchor="rm",
    )
    y = header
    for name, file, counts in rows:
        row = Image.open(file)
        sheet.paste(
            Image.blend(row, row.filter(ImageFilter.MedianFilter(3)), 0.5), (0, y)
        )
        y += HEIGHT
        d.rectangle((0, y, WIDTH - 1, y + CAPTION - 1), fill=ink)
        d.text((WIDTH / 2, y + CAPTION / 2), name, fill=paper, font=bold, anchor="mm")
        for i, count in enumerate(counts):
            center = WIDTH * (i + 1.5)
            d.text(
                (center - 24, y + CAPTION / 2),
                f"LOD{i}",
                fill=ink,
                font=bold,
                anchor="rm",
            )
            d.text(
                (center, y + CAPTION / 2),
                f"{count:,} tris",
                fill=ink,
                font=font,
                anchor="lm",
            )
        y += CAPTION
    for quality in range(94, 65, -3):
        data = BytesIO()
        sheet.save(data, "JPEG", quality=quality, optimize=True)
        if data.tell() < 1_400_000:
            break
    Path("sheet.jpg").write_bytes(data.getvalue())


if __name__ == "__main__":
    force = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    rows = []
    for name in names:
        if name == "Skip":
            continue
        fbx = Path(name) / (name + ".fbx")
        base = next(Path(name).glob(name + "_Base.*"))
        file = CACHE / (name + ".png")
        stats = file.with_suffix(".txt")
        if (
            name in force
            or not stats.exists()
            or not file.exists()
            or any(
                f.stat().st_mtime > file.stat().st_mtime
                for f in [Path(__file__), *Path(name).iterdir()]
            )
        ):
            counts = render(name, fbx, base, file)
            stats.write_text(" ".join(map(str, counts)))
        else:
            counts = list(map(int, stats.read_text().split()))
        rows.append((name, file, counts))
    assemble(rows)
