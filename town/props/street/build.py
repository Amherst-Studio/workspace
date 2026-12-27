"""Run with Blender 4.3, Pillow, NumPy and DejaVu fonts. See SOURCES.md."""

import json
import random
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
names = [
    "CollectionBox",
    "Mailbox",
    "Meter",
    "BinGrey",
    "BinBlue",
    "BikeRack",
    "Bollard",
    "NewsRed",
    "NewsYellow",
    "AFrame",
]
targets = [1.25, 1.07, 1.45, 1.15, 1.15, 0.86, 0.95, 1.2, 1.2, 1.0]
colors = [
    "204a83",
    "353c40",
    "687477",
    "515557",
    "215393",
    "246763",
    "272c30",
    "b12e24",
    "e2a72c",
    "94613d",
]
# Atlas coordinates in quarter widths. Each finish has its own reflectance.
tiles = [
    (0, 0, 2),
    (2, 0, 1),
    (3, 0, 1),
    (2, 1, 1),
    (3, 1, 1),
    (0, 2, 1),
    (1, 2, 1),
    (0, 3, 1),
    (1, 3, 1),
    (2, 2, 2),
]
paint, steel, rubber, trim, red, wood, dirty, dark, brass, sign = range(10)


def font(size, style="Sans-Bold"):
    return ImageFont.truetype("DejaVu" + style + ".ttf", size)


def artwork():
    im = Image.new("RGB", (512, 512), "#222b2b")
    d = ImageDraw.Draw(im)
    cream = "#e9e6d5"
    gold = "#e6bc70"

    def line(y, txt, size, color=cream, face="Sans-Bold"):
        d.text((256, y), txt, font=font(size, face), anchor="mm", fill=color)

    if name == "AFrame":
        line(68, "Coffee", 90, cream, "Serif-Italic")
        line(135, "•   &   B A K E S   •", 26, gold)
        for y in (165, 407):
            d.line((51, y, 461, y - 3), cream, 2)
            d.line((68, y + 5, 445, y + 4), cream)
        for i, (a, b) in enumerate(
            zip(
                ["Drip coffee", "Cappuccino", "Hot cider", "Maple scone", "Apple tart"],
                ["2.50", "4.00", "3.50", "3.00", "4.50"],
            )
        ):
            y = 199 + 43 * i
            d.text((57, y), a, font=font(33, "Serif-Italic"), anchor="lm", fill=cream)
            d.text((453, y), b, font=font(30, "Serif-Italic"), anchor="rm", fill=gold)
        line(458, "~  baked daily  ~", 33, cream, "Serif-Italic")
    elif name.startswith("News"):
        ink = "#25292a"
        d.rectangle((32, 34, 482, 524), "#555856")
        d.rectangle((37, 38, 475, 513), "#bdbbaa")
        line(87, "The Daily", 69, ink, "Serif-Bold")
        for y in [131, 136, 169, 240, 425]:
            d.line((53, y, 459, y), ink, 2)
        line(153, "W E E K E N D    •    L O C A L    E D I T I O N", 13, ink)
        line(204, "Greenway opens", 40, ink, "Serif-Bold")
        d.rectangle((54, 252, 309, 405), "#899798")
        d.ellipse((195, 261, 245, 311), "#d7c99f")
        for k, c in enumerate(["#606e71", "#495254", "#303b40"]):
            d.polygon(
                [(54, 405)]
                + [
                    (x, 310 + 25 * k + 16 * sin(x / 42 + k * 3) + random.randrange(10))
                    for x in range(54, 310, 3)
                ]
                + [(309, 405)],
                c,
            )
        d.polygon(
            [(105, 405), (234, 351), (206, 349), (255, 347), (187, 369), (161, 405)], "#b4b6aa"
        )
        for x, y, w, h in [
            (320, 252, 135, 160),
            (54, 438, 128, 69),
            (190, 438, 128, 69),
            (326, 438, 128, 69),
        ]:
            for j in range(0, h, 6):
                for u in range(x, x + w - 8, 12):
                    d.line((u, y + j, u + random.randint(6, 11), y + j), ink, 2)
        a = np.array(im, dtype=float)
        yy, xx = np.indices((512, 512))
        a = a * [0.57, 0.66, 0.74] + np.clip((xx + yy * 0.48 - 230) / 180, 0, 1)[:, :, None] * 19
        a += np.clip(1 - abs(xx + yy * 0.4 - 389) / 61, 0, 1)[:, :, None] * 17
        return Image.fromarray(a.astype("uint8"))
    elif name == "Meter":
        d.rectangle((0, 0, 512, 512), "#202b29")
        line(113, "2 HR PARKING", 55)
        d.rectangle((49, 180, 463, 370), "#a5b397")
        line(270, "01:24", 123, "#24302c", "SansMono-Bold")
        line(431, "8 AM  –  6 PM", 44)
    else:
        d.rectangle((0, 0, 512, 512), "#" + colors[index])
        if name == "CollectionBox":
            line(110, "MAIL", 131)
            d.rectangle((48, 221, 464, 476), cream)
            line(269, "COLLECTION", 50, "#273f59")
            line(338, "MON – FRI    5 PM", 38, "#28303d")
            line(402, "SAT   12 NOON", 37, "#28303d")
        elif name.startswith("Bin"):
            line(256, "RECYCLE" if name == "BinBlue" else "TRASH", 86)
            for y in (171, 345):
                d.line((55, y, 457, y), cream, 5)
        else:
            line(256, "MAIL", 121)
    return im


def textures():
    rng = np.random.default_rng(index + 152)
    random.seed(index)
    q = 512 if name == "BikeRack" else 256
    palette = [
        colors[index],
        "acb2b2",
        "232428",
        "ded8c6",
        "ae3828",
        "926846",
        colors[index],
        "34393e",
        "b08a54",
        "ffffff",
    ]
    if name == "Mailbox":
        palette[dirty] = palette[wood]
    maps = [
        Image.new("RGB", (4 * q, 4 * q)),
        Image.new("RGB", (4 * q, 4 * q)),
        Image.new("RGBA", (4 * q, 4 * q)),
    ]
    for k, (x, y, w) in enumerate(tiles):
        n = w * q

        def noise(h, b=None, n=n):
            a = rng.normal(size=(h, b or h)).astype("f")
            return np.array(Image.fromarray(a).resize((n, n), Image.Resampling.BICUBIC))

        v, u = np.indices((n, n)) / n
        edge = np.minimum.reduce([u, v, 1 - u, 1 - v])
        grain = noise(n)
        clouds = noise(6) + noise(19) * 0.58 + noise(61) * 0.3
        woodgrain = k == wood or (
            (name == "AFrame" and k in (paint, dirty)) or (name == "Mailbox" and k == dirty)
        )
        fleck = noise(110) + grain * 0.6
        grit = np.clip((0.42 - (1 - v) + clouds * 0.089) * 3, 0, 1) if k == dirty else 0
        if woodgrain:
            rings = np.sin(u * 263 + noise(3, 9) * 2 + noise(6, 35) * 0.3)
            clouds += noise(6, 136) * 2.3 + noise(30, 200) + rings * 1.8
        scratches = Image.new("L", (n, n))
        pen = ImageDraw.Draw(scratches)
        for _ in range(n // 5):
            a, b = random.randrange(n), random.randrange(n)
            pen.line(
                (a, b, a + random.gauss(0, 8), b + random.gauss(0, 6)), random.randrange(30, 195)
            )
        sc = np.asarray(scratches) / 255
        chips = np.clip((0.028 - edge) * 58 + fleck * 0.51 - 0.73, 0, 1) * (edge < 0.042)
        if k == sign:
            chips *= 0
        intensity = clouds * 4 + grain * 2.8 + fleck * (6 if k == steel else 1.6)
        base = (
            np.array(list(bytes.fromhex(palette[k])))
            if k != sign
            else np.asarray(artwork().resize((n, n)))
        )
        if k == trim and name.startswith("News"):
            tag = Image.new("RGB", (256, 256), "#243342")
            d = ImageDraw.Draw(tag)
            d.text((128, 78), "NEWS", font=font(66), anchor="mm", fill="#e7e3d8")
            d.line((20, 127, 236, 127), "#d3b173", 5)
            d.text((128, 182), "50¢", font=font(68), anchor="mm", fill="#e7e3d8")
            base = np.asarray(tag.resize((n, n)))
        if k == sign and name == "AFrame":
            base = base * (1 - np.clip(grain * 0.09 + 0.05, 0, 0.35)[:, :, None])
        rgb = base + (intensity + chips * 74 + sc * 72)[:, :, None]
        rgb = rgb * (1 - np.asarray(grit)[..., None] * 0.54) + np.asarray(grit)[..., None] * [
            51,
            40,
            30,
        ]
        metal = [0, 225, 0, 0, 0, 0, 0, 110, 190, 0][k]
        smooth = [
            131,
            150,
            49,
            103,
            157,
            51,
            85,
            128,
            144,
            201 if name.startswith("News") or name == "Meter" else 65,
        ][k]
        height = clouds * 0.9 + fleck * 0.55 - sc * 10 - chips * 6
        gy, gx = np.gradient(height)
        normal = np.stack([-gx, gy, np.full_like(gx, 31)], 2)
        normal = 128 + 127 * normal / np.linalg.norm(normal, axis=2, keepdims=True)
        ao = 248 - 21 * np.exp(-edge * 45) - grit * 35 + clouds * 2
        mask = np.stack(
            [metal + chips * 35, ao, ao * 0, smooth + clouds * 6 + grain * 2 - grit * 34 - sc * 48],
            2,
        )
        for im, data in zip(maps, [rgb, normal, mask]):
            im.paste(Image.fromarray(np.uint8(np.clip(data, 0, 255))), (x * q, y * q))
    for m, suffix in zip(maps, ["Base", "Normal", "Mask"]):
        m.save(folder / f"{name}_{suffix}.png", compress_level=4)


# Each component is built in metres with Z up and its display side at -Y.
I = Matrix.Identity(4)
T = Matrix.Translation


def rot(a, axis):
    return Matrix.Rotation(a, 4, axis)


def mesh(vertices, faces, k, mat=I, wrap=None, bevel=0):
    offset = len(verts)
    verts.extend(transform @ mat @ Vector(p) for p in vertices)
    lo = np.min(vertices, axis=0)
    span = np.maximum(np.ptp(vertices, axis=0), 1e-8)
    for i, f in enumerate(faces):
        polys.append([j + offset for j in f])
        p = [Vector(vertices[j]) for j in f]
        normal = (p[1] - p[0]).cross(p[2] - p[0])
        axis = max(range(3), key=lambda j: abs(normal[j]))
        a, b = [(1, 2), (0, 2), (0, 1)][axis]
        tile = k if isinstance(k, int) else k[i]
        tx, ty, w = tiles[tile]
        for j in f:
            u, v = [(vertices[j][m] - lo[m]) / span[m] for m in (a, b)]
            if wrap and len(f) == 4 and i < wrap[1]:
                n = wrap[0]
                u = (i % n + int(j % n != i % n)) / n
                v = (j // n) / (len(vertices) // n - 1)
            if axis == 1 and normal.y > 0 and tile == sign:
                u = 1 - u
            pad = 0.009 / w
            uv.append(
                (
                    (tx + w * (pad + (1 - 2 * pad) * u)) / 4,
                    1 - (ty + w * (pad + (1 - 2 * pad) * (1 - v))) / 4,
                )
            )
        smooth_faces.append(bool(wrap and i < wrap[1]))
    if bevel and high:
        bevels.append((offset, len(verts), bevel))


def loft(rings, k, mat=I, wrap=False, caps=True, bevel=0):
    n = len(rings[0])
    end = n * (len(rings) - 1)
    f = [
        (j + i, j + (i + 1) % n, j + n + (i + 1) % n, j + n + i)
        for j in range(0, end, n)
        for i in range(n)
    ]
    if caps:
        f.extend([tuple(reversed(range(n))), tuple(range(end, end + n))])
    mesh([p for ring in rings for p in ring], f, k, mat, (n, end) if wrap else None, bevel)


def box(p, size, k=paint, b=0, m=I):
    x, y, z = [d / 2 for d in size]
    loft([[(-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)] for h in (-z, z)], k, m @ T(p), bevel=b)


def turn(p, profile, k=steel, n=16, axis="Z"):
    r = {"X": rot(pi / 2, "Y"), "Y": rot(-pi / 2, "X"), "Z": I}[axis]
    loft(
        [
            [(rad * cos(2 * pi * i / n), rad * sin(2 * pi * i / n), h) for i in range(n)]
            for h, rad in profile
        ],
        k,
        T(p) @ r,
        True,
    )


def cyl(p, r, length, k=steel, n=16, axis="Z", lip=0):
    h = length / 2
    profile = [(-h, r), (h, r)]
    if lip and high:
        profile = [(-h, r - lip), (-h + lip, r), (h - lip, r), (h, r - lip)]
    turn(p, profile, k, n, axis)


def tube(points, r, k=steel, n=8):
    pts = list(map(Vector, points))
    rings = []
    for i, p in enumerate(pts):
        tangent = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if not i:
            a = tangent.orthogonal().normalized()
        b = tangent.cross(a).normalized()
        a = b.cross(tangent)
        rings.append(
            [tuple(p + r * (a * cos(j * 2 * pi / n) + b * sin(j * 2 * pi / n))) for j in range(n)]
        )
    loft(rings, k, wrap=True, caps=False)


def panel(p, w, h, k=sign, m=I):
    mesh(
        [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)],
        [(0, 1, 2, 3)],
        k,
        m @ T(p),
    )


def arch(p, width, depth, h, k, r=None, steps=None):
    r = r or width / 2
    n = steps or (24 if high else 12)
    points = [(-width / 2, 0), (width / 2, 0)] + [
        (width / 2 * cos(i * pi / n), h - r + r * sin(i * pi / n)) for i in range(n + 1)
    ]
    loft([[(x, y, z) for x, z in points] for y in (depth / 2, -depth / 2)], k, T(p), bevel=0.003)


def bolt(x, y, z, r=0.009):
    if high:
        cyl((x, y, z), r, 0.008, steel, 8, "Y", 0.0015)


def collection():
    global transform
    for x in (-0.264, 0.264):
        for y in (-0.202, 0.202):
            box((x, y, 0.171), (0.055, 0.059, 0.32), dirty, 0.005)
            box((x, y, 0.012), (0.081, 0.081, 0.024), dark, 0.004)
            bolt(x, y - 0.03, 0.265)
    # Barrel roof runs across the front between two raised cheek plates.
    transform = rot(pi / 2, "Z")
    arch((0, 0, 0.295), 0.466, 0.554, 0.952, paint)
    for y in (-0.279, 0.279):
        arch((0, y, 0.288), 0.482, 0.018, 0.962, paint)
    transform = I
    box((0, 0, 0.314), (0.582, 0.492, 0.053), paint, 0.005)
    box((0, -0.237, 0.62), (0.493, 0.022, 0.516), dark, 0.005)
    box((0, -0.246, 0.62), (0.478, 0.019, 0.497), paint, 0.005)
    panel((0, -0.256, 0.647), 0.287, 0.271)
    box((0, -0.226, 0.996), (0.493, 0.049, 0.224), rubber, 0.008)
    box((0, -0.255, 0.982), (0.465, 0.026, 0.18), paint, 0.009)
    box((0, -0.248, 1.113), (0.526, 0.071, 0.022), paint, 0.006)
    tube(
        [
            (-0.16, -0.26, 1.035),
            (-0.16, -0.301, 1.035),
            (0.16, -0.301, 1.035),
            (0.16, -0.26, 1.035),
        ],
        0.014,
        steel,
        10 if high else 5,
    )
    cyl((0.177, -0.26, 0.41), 0.021, 0.012, steel, 12, "Y")
    for x in (-0.215, 0.215):
        cyl((x * 0.6, -0.25, 0.365), 0.012, 0.127, paint, 8, "X")
    if high:
        for x in (-0.215, 0.215):
            for z in (0.4, 0.848, 0.937, 1.07):
                bolt(x, -0.269 if z > 0.9 else -0.256, z)
            cyl((x * 0.6, -0.25, 0.872), 0.012, 0.127, paint, 10, "X")
        box((0, 0.235, 0.66), (0.48, 0.012, 0.569), dark, 0.003)
        box((0, 0.244, 0.66), (0.466, 0.015, 0.554), paint, 0.005)
        cyl((0, 0.255, 0.865), 0.025, 0.014, steel, 16, "Y")


def mailbox():
    global transform
    box((0.148, 0, 0.48), (0.089, 0.089, 0.96), dirty, 0.003)
    box((0.019, 0, 0.998), (0.597, 0.097, 0.092), wood, 0.004)
    box((0, 0, 0), (0.071, 0.074, 0.385), wood, 0.003, T((-0.029, 0, 0.815)) @ rot(-pi / 4, "Y"))
    box((0, 0, 1.056), (0.474, 0.166, 0.024), wood, 0.002)
    transform = rot(-pi / 2, "Z")
    arch((0, 0, 1.07), 0.17, 0.483, 0.222, paint)
    arch((0, -0.243, 1.066), 0.181, 0.024, 0.232, dark)
    arch((0, -0.257, 1.072), 0.17, 0.011, 0.22, paint)
    panel((0, -0.263, 1.163), 0.142, 0.11)
    cyl((0, -0.261, 1.078), 0.009, 0.178, steel, 10, "X")
    box((0, -0.243, 1.29), (0.03, 0.087, 0.012), steel, 0.002)
    box((0, -0.268, 1.273), (0.025, 0.012, 0.045), steel, 0.002)
    if high:
        arch((0, 0.24, 1.067), 0.177, 0.014, 0.227, paint)
        for y in (-0.178, 0.178):
            box((0, y, 1.085), (0.175, 0.012, 0.034), dark, 0.001)
    transform = I
    cyl((0.054, -0.09, 1.158), 0.026, 0.016, steel, 12, "Y")
    box((0.054, -0.103, 1.252), (0.018, 0.009, 0.205), red, 0.002)
    box((0.01, -0.103, 1.327), (0.083, 0.009, 0.055), red, 0.002)
    for x, z in [(0.054, 1.158), (0.148, 0.991), (0.148, 0.742), (-0.14, 0.99)]:
        bolt(x, -0.109 if z > 1 else -0.048, z)


def meter():
    n = 24 if high else 10
    turn(
        (0, 0, 0),
        [(0, 0.069), (0.009, 0.072), (0.026, 0.069), (0.032, 0.047), (0.085, 0.04)],
        dirty,
        n,
    )
    cyl((0, 0, 0.546), 0.031, 1.022, steel, n)
    turn(
        (0, 0, 1),
        [(0, 0.039), (0.038, 0.046), (0.057, 0.074), (0.08, 0.08), (0.167, 0.08), (0.187, 0.068)],
        paint,
        n,
    )
    cyl((0, -0.066, 1.117), 0.069, 0.066, dark, n, "Y", 0.005)
    cyl((0, -0.101, 1.117), 0.057, 0.01, paint, n, "Y", 0.003)
    cyl((0, -0.11, 1.117), 0.015, 0.012, brass, 12, "Y")
    arch((0, 0, 1.141), 0.189, 0.147, 0.302, paint, 0.097)
    arch((0, 0, 1.213), 0.222, 0.152, 0.237, steel, 0.113)
    arch((0, -0.079, 1.232), 0.193, 0.015, 0.202, rubber, 0.102)
    panel((0, -0.087, 1.33), 0.158, 0.122)
    box((0, -0.084, 1.216), (0.157, 0.019, 0.077), paint, 0.008)
    box((-0.044, -0.098, 1.212), (0.039, 0.017, 0.061), steel, 0.004)
    box((-0.044, -0.109, 1.213), (0.007, 0.006, 0.044), rubber)
    cyl((0.024, -0.108, 1.211), 0.03, 0.04, steel, n, "Y", 0.004)
    box(
        (0.024, -0.132, 1.211),
        (0.076, 0.018, 0.019),
        dark,
        0.004,
        T((0.024, 0, 1.211)) @ rot(-0.64, "Y") @ T((-0.024, 0, -1.211)),
    )
    if high:
        arch((0, 0.078, 1.283), 0.164, 0.012, 0.14, dark, 0.084)
        for x in (-0.068, 0.068):
            for z in (1.246, 1.186):
                bolt(x, -0.095, z, 0.004)
        for x in (-0.047, 0, 0.047):
            cyl((x, 0.089, 1.337), 0.014, 0.015, red if x == 0 else rubber, 12, "Y")
        for z in (0.15, 0.986, 1.023):
            cyl((0, 0, z), 0.034, 0.014, dark, 18)
        box((0, -0.119, 1.117), (0.003, 0.008, 0.019), rubber)


def cart():
    def shell(zs, k, r=0.053):
        rings = []
        for h, w, d, y in zs:
            ring = []
            count = 5 if high else 2
            for j, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
                for a in np.linspace(j * pi / 2, (j + 1) * pi / 2, count):
                    ring.append(
                        ((w / 2 - r) * sx + r * cos(a), y + (d / 2 - r) * sy + r * sin(a), h)
                    )
            rings.append(ring)
        loft(rings, k)

    shell(
        [(0, 0.52, 0.543, -0.072), (0.027, 0.551, 0.566, -0.069), (0.284, 0.585, 0.607, -0.05)],
        dirty,
    )
    shell(
        [(0.279, 0.585, 0.607, -0.05), (0.32, 0.594, 0.702, -0.003), (0.708, 0.644, 0.75, -0.004)],
        paint,
    )
    shell([(0.68, 0.657, 0.76, 0), (0.704, 0.682, 0.777, 0), (1.035, 0.714, 0.792, 0)], paint)
    for s in [-1, 1]:
        x = 0.206 * s
        box((x, -0.349, 0.348), (0.155, 0.098, 0.694), dirty, 0.024)
        box((0.33 * s, 0, 0.877), (0.042, 0.51, 0.318), paint, 0.019)
        if high:
            for y in (-0.246, 0.235):
                box((0.297 * s, y, 0.499), (0.028, 0.03, 0.375), paint, 0.009)
        x = 0.316 * s
        wheel_start = len(verts)
        n = 32 if high else 12
        cyl((x, 0.276, 0.142), 0.142, 0.097, rubber, n, "X", 0.014)
        cyl((x + 0.047 * s, 0.276, 0.142), 0.104, 0.015, dark, n, "X", 0.006)
        cyl((x + 0.055 * s, 0.276, 0.142), 0.035, 0.027, steel, n // 2, "X", 0.004)
        if high:
            for j in range(9):
                box(
                    (0, 0, 0.065),
                    (0.013, 0.013, 0.074),
                    rubber,
                    0,
                    T((x + 0.056 * s, 0.276, 0.142)) @ rot(j * 2 * pi / 9, "X"),
                )
        # Keep tire profiles circular when adapting the footprint to X-major.
        for v in verts[wheel_start:]:
            v.y = 0.276 + (v.y - 0.276) / 0.90
        box((0.271 * s, 0.386, 1.038), (0.065, 0.18, 0.085), paint, 0.016)
    cyl((0, 0.276, 0.142), 0.018, 0.652, dark, 10, "X")
    cyl((0, 0.458, 1.047), 0.024, 0.589, rubber, 14 if high else 6, "X")
    cyl((0, -0.393, 0.49), 0.016, 0.323, steel, 12 if high else 6, "X")
    shell([(1.004, 0.732, 0.811, 0), (1.047, 0.752, 0.829, 0)], paint)
    shell(
        [
            (1.047, 0.75, 0.833, 0),
            (1.064, 0.75, 0.833, 0),
            (1.104, 0.697, 0.779, 0),
            (1.115, 0.603, 0.694, 0),
        ],
        rubber,
    )
    for x in (-0.246, 0, 0.246):
        box((x, 0, 1.116), (0.072, 0.593, 0.043), dark, 0.019)
    for y in (-0.281, 0.281):
        box((0, y, 1.116), (0.521, 0.066, 0.038), dark, 0.016)
    if high:
        box((0, -0.411, 1.042), (0.29, 0.07, 0.035), rubber, 0.011)
    box((0, -0.39, 0.844), (0.36, 0.02, 0.25), paint, 0.009)
    panel((0, -0.401, 0.844), 0.33, 0.236)


def bollard():
    profile = [
        (0, 0.139),
        (0.014, 0.146),
        (0.037, 0.146),
        (0.046, 0.14),
        (0.056, 0.128),
        (0.075, 0.124),
        (0.083, 0.13),
        (0.096, 0.13),
        (0.102, 0.12),
        (0.147, 0.11),
        (0.164, 0.101),
        (0.173, 0.106),
        (0.189, 0.106),
        (0.2, 0.098),
        (0.718, 0.088),
        (0.733, 0.097),
        (0.746, 0.097),
        (0.755, 0.091),
        (0.779, 0.096),
        (0.79, 0.111),
        (0.799, 0.115),
        (0.817, 0.115),
        (0.826, 0.124),
        (0.845, 0.124),
        (0.858, 0.115),
        (0.864, 0.097),
        (0.873, 0.09),
        (0.878, 0.076),
        (0.897, 0.073),
        (0.917, 0.064),
        (0.934, 0.048),
        (0.946, 0.026),
        (0.95, 0.006),
    ]
    if not high:
        profile = [
            profile[j] for j in [0, 2, 4, 8, 11, 12, 13, 14, 16, 18, 21, 22, 23, 24, 27, 29, 31, 32]
        ]
    turn((0, 0, 0), profile, dirty, 36 if high else 14)
    if high:
        for i in range(16):
            a = 2 * pi * i / 16
            tube(
                [(0.096 * cos(a), 0.096 * sin(a), 0.191), (0.086 * cos(a), 0.086 * sin(a), 0.73)],
                0.0065,
                paint,
                7,
            )
        for i in range(4):
            a = pi * i / 2
            cyl((0.126 * cos(a), 0.126 * sin(a), 0.055), 0.011, 0.018, dark, 6)


def news():
    box((0, 0, 0.045), (0.547, 0.49, 0.09), dirty, 0.015)
    box((0, 0, 0.322), (0.438, 0.409, 0.495), dirty, 0.014)
    box((0, 0, 0.79), (0.54, 0.483, 0.564), paint, 0.016)
    box((0, 0, 1.073), (0.562, 0.505, 0.036), paint, 0.008)
    box((0, -0.066, 1.138), (0.304, 0.315, 0.124), paint, 0.012)
    box((0, -0.227, 1.139), (0.274, 0.012, 0.096), dark, 0.004)
    for x in (-0.099, -0.059):
        box((x, -0.238, 1.142), (0.026, 0.012, 0.06), steel, 0.002)
    cyl((0.081, -0.245, 1.139), 0.032, 0.028, steel, 16, "Y", 0.005)
    box((0.081, -0.263, 1.139), (0.032, 0.016, 0.007), rubber)
    box((0, -0.249, 0.786), (0.502, 0.026, 0.506), rubber, 0.005)
    box((0, -0.268, 0.786), (0.484, 0.03, 0.491), paint, 0.009)
    box((0, -0.282, 0.777), (0.429, 0.016, 0.384), dark, 0.005)
    panel((0, -0.291, 0.777), 0.41, 0.366)
    tube(
        [
            (-0.12, -0.28, 0.997),
            (-0.12, -0.326, 0.997),
            (0.12, -0.326, 0.997),
            (0.12, -0.28, 0.997),
        ],
        0.012,
        steel,
        10 if high else 5,
    )
    for s in (-1, 1):
        cyl((0.151 * s, -0.283, 0.548), 0.013, 0.115, steel, 12 if high else 6, "X")
        for z in (0.573, 0.979):
            bolt(0.225 * s, -0.284, z, 0.006)
        for j in range(4):
            box((s * 0.271, 0.107, 0.576 + 0.021 * j), (0.006, 0.156, 0.009), dark, 0.002)
        if high:
            box((0.18 * s, -0.21, 0.319), (0.012, 0.015, 0.404), paint, 0.004)
            for z in (0.19, 0.41):
                bolt(0.178 * s, -0.218, z, 0.006)
    box((0, -0.208, 0.305), (0.292, 0.012, 0.144), dark, 0.004)
    panel((0, -0.215, 0.305), 0.28, 0.133, trim)
    for x in (-0.099, -0.059):
        box((x, -0.241, 1.142), (0.005, 0.01, 0.044), rubber)
    if high:
        for x in (-0.128, 0.128):
            for z in (1.105, 1.171):
                bolt(x, -0.233, z, 0.004)
        box((-0.002, -0.245, 1.141), (0.054, 0.029, 0.038), steel, 0.004)
        box((-0.002, -0.262, 1.142), (0.043, 0.012, 0.016), rubber, 0.002)
        for z in (0.594, 0.96):
            box((0, -0.293, z), (0.424, 0.009, 0.009), steel, 0.002)
        box((0, 0.243, 0.787), (0.466, 0.013, 0.468), paint, 0.006)
        cyl((0, -0.211, 0.437), 0.022, 0.022, steel, 16, "Y")


def board():
    global transform
    for s in (1, -1):
        transform = rot(0 if s == 1 else pi, "Z") @ T((0, -0.018, 0.991)) @ rot(-0.263, "X")
        for x in (-0.271, 0.271):
            box((x, 0, -0.507), (0.054, 0.034, 1.02), paint, 0.004)
            box((x, 0, -1.004), (0.058, 0.041, 0.034), rubber, 0.003)
            for h in (-0.044, -0.862, -0.489):
                bolt(x, -0.019, h, 0.006)
        for z in (-0.025, -0.871):
            box((0, 0, z), (0.496, 0.033, 0.05), paint, 0.003)
        box((0, 0, -0.446), (0.497, 0.016, 0.807), rubber, 0.003)
        panel((0, -0.009, -0.447), 0.49, 0.8)
        box((0, -0.027, -0.847), (0.492, 0.052, 0.018), wood, 0.003)
        if high:
            for x in (-0.241, 0.241):
                box((x, -0.013, -0.445), (0.011, 0.012, 0.8), wood, 0.002)
            cyl((0.096, -0.046, -0.832), 0.006, 0.074, trim, 8, "X")
        transform = I
        cyl((s * 0.196, 0, 0.989), 0.011, 0.071, brass, 12, "X")
        box((s * 0.298, 0, 0.512), (0.007, 0.301, 0.017), brass, 0.002)
        for y in (-0.14, 0, 0.14) if high else (0,):
            cyl((s * 0.303, y, 0.512), 0.011, 0.009, steel, 10, "X")


def rack():
    global transform
    for y in (-0.745, 0, 0.745):
        a = np.linspace(pi, 0, 19 if high else 7)
        path = (
            [(-0.295, y, 0), (-0.295, y, 0.524)]
            + [(0.295 * cos(t), y, 0.541 + 0.295 * sin(t)) for t in a]
            + [(0.295, y, 0.524), (0.295, y, 0)]
        )
        tube(path, 0.024, steel, 12 if high else 6)
        for x in (-0.295, 0.295):
            cyl((x, y, 0.012), 0.081, 0.024, dark, 16 if high else 7, "Z", 0.004)
            if high:
                for dx in (-0.052, 0.052):
                    cyl((x + dx, y, 0.03), 0.01, 0.012, steel, 6)
    for s in (-1, 1):
        transform = T((s * 0.035, s * 0.62, 0)) @ rot(pi if s == 1 else 0, "Z")
        color = paint if s == 1 else red

        def bar(a, b, r=0.015, k=color):
            tube([a, b], r, k, 8 if high else 4)

        def circle(x, y, z, r, k, thick, count=32, start=0, end=2 * pi):
            rings = []
            sides = 7 if high else 4
            for a in np.linspace(start, end, count + 1):
                rings.append(
                    [
                        (
                            x + (r + thick * cos(t)) * cos(a),
                            y + thick * sin(t),
                            z + (r + thick * cos(t)) * sin(a),
                        )
                        for t in np.linspace(0, 2 * pi, sides, endpoint=False)
                    ]
                )
            loft(rings, k, wrap=True, caps=False)

        for x in (-0.537, 0.537):
            circle(x, 0, 0.343, 0.321, rubber, 0.022, 40 if high else 20)
            if high:
                circle(x, 0, 0.343, 0.297, steel, 0.009, 36)
                circle(
                    x,
                    0,
                    0.343,
                    0.373,
                    dark,
                    0.016,
                    21,
                    -0.11 if x < 0 else 0.7,
                    pi + 0.44 if x < 0 else pi + 0.14,
                )
                bar((x, 0, 0.343), (x - 0.357, 0, 0.441), 0.003, steel)
            else:
                circle(
                    x,
                    0,
                    0.343,
                    0.373,
                    dark,
                    0.016,
                    9,
                    -0.11 if x < 0 else 0.7,
                    pi + 0.44 if x < 0 else pi + 0.14,
                )
            cyl((x, 0, 0.343), 0.025, 0.129, steel, 12 if high else 6, "Y")
            count = 28 if high else 8
            for j in range(count):
                a = 2 * pi * j / count
                tube(
                    [
                        (
                            x + 0.018 * cos(a + 0.61),
                            0.026 * (-1) ** j,
                            0.343 + 0.018 * sin(a + 0.61),
                        ),
                        (x + 0.306 * cos(a), 0, 0.343 + 0.306 * sin(a)),
                    ],
                    0.00165 if high else 0.003,
                    steel,
                    3,
                )
        # U-lock embracing the seat tube and the adjacent hoop.
        tube(
            [
                (-0.315, 0.052, 0.58),
                (-0.315, -0.137, 0.58),
                (-0.286, -0.179, 0.58),
                (-0.18, -0.179, 0.58),
                (-0.12, -0.131, 0.58),
                (-0.12, 0.052, 0.58),
            ],
            0.009,
            rubber,
            8 if high else 4,
        )
        cyl((-0.217, 0.044, 0.58), 0.017, 0.226, dark, 10 if high else 5, "X")
        crank = (-0.075, 0, 0.297)
        seat = (-0.224, 0, 0.782)
        head = (0.372, 0, 0.778)
        bar(crank, seat, 0.021)
        bar(crank, (0.409, 0, 0.637), 0.022)
        bar((0.414, 0, 0.618), (0.35, 0, 0.842), 0.023)
        bar(seat if s == 1 else (-0.117, 0, 0.44), head, 0.018)
        bar(seat, (-0.261, 0, 0.903), 0.013, steel)
        bar((0.35, 0, 0.842), (0.334, 0, 0.929), 0.014, steel)
        bar((0.334, 0, 0.929), (0.422, 0, 0.953), 0.014, steel)
        for side in (-1, 1):
            hub = (-0.537, side * 0.052, 0.343)
            bar(hub, seat, 0.01)
            bar(hub, crank, 0.012)
            tube(
                [
                    (0.406, 0, 0.639),
                    (0.424, side * 0.049, 0.594),
                    (0.495, side * 0.05, 0.371),
                    (0.537, side * 0.05, 0.343),
                ],
                0.013,
                color,
                8 if high else 4,
            )
            bar((0.422, 0, 0.953), (0.374, side * 0.238, 0.997), 0.011, steel)
            bar((0.374, side * 0.229, 0.995), (0.319, side * 0.308, 0.999), 0.016, rubber)
            bar(
                (-0.075, 0.061 * side, 0.297),
                (-0.013 if side > 0 else -0.137, 0.08 * side, 0.297 + side * 0.138),
                0.009,
                steel,
            )
            box(
                (-0.075 + side * 0.062, 0.122 * side, 0.297 + side * 0.138),
                (0.074, 0.09, 0.022),
                rubber,
                0.005,
            )
            if high:
                bar((0.368, side * 0.214, 0.995), (0.409, side * 0.262, 0.957), 0.007, steel)
                tube(
                    [
                        (0.402, side * 0.228, 0.966),
                        (0.49, side * 0.126, 0.888),
                        (0.491, side * 0.071, 0.758),
                        (0.431, side * 0.05, 0.685),
                    ],
                    0.003,
                    rubber,
                    5,
                )
                bar((-0.582, 0.065 * side, 0.752), hub, 0.006, steel)
                bar((-0.325, side * 0.06, 0.752), seat, 0.006, steel)
                bar((-0.749, side * 0.06, 0.753), (-0.301, side * 0.06, 0.753), 0.009, dark)
        cyl(crank, 0.039, 0.123, dark, 10, "Y")
        circle(-0.075, -0.06, 0.297, 0.094, steel, 0.009, 20 if high else 9)
        for h in (-1, 1):
            bar((-0.075, -0.06, 0.297 + h * 0.091), (-0.537, -0.06, 0.343 + h * 0.034), 0.005, dark)
        cyl((-0.537, -0.059, 0.343), 0.036, 0.018, dark, 12, "Y")
        loft(
            [
                [
                    (x * w, y * w, z)
                    for x, y in [
                        (-0.112, -0.057),
                        (-0.087, -0.086),
                        (-0.043, -0.087),
                        (0.041, -0.031),
                        (0.138, -0.021),
                        (0.138, 0.021),
                        (0.041, 0.031),
                        (-0.043, 0.087),
                        (-0.087, 0.086),
                        (-0.112, 0.057),
                    ]
                ]
                for z, w in [(-0.031, 0.74), (0.002, 1), (0.026, 0.93)]
            ],
            rubber if s == 1 else wood,
            T((-0.255, 0, 0.91)),
        )
        if high:
            for x in (-0.72, -0.58, -0.43, -0.331):
                bar((x, -0.06, 0.753), (x, 0.06, 0.753), 0.006, dark)
            box((-0.75, 0, 0.731), (0.02, 0.085, 0.039), red, 0.006)
            cyl((0.459, 0, 0.806), 0.038, 0.063, dark, 12, "X", 0.005)
            cyl((0.493, 0, 0.806), 0.031, 0.008, trim, 12, "X")
            for a in np.linspace(0, pi * 2, 5, endpoint=False):
                bar(
                    (-0.075, -0.06, 0.297),
                    (-0.075 + 0.09 * cos(a), -0.06, 0.297 + 0.09 * sin(a)),
                    0.005,
                    steel,
                )
            for x in (-0.537, 0.537):
                box((x + 0.232, 0, 0.343), (0.027, 0.015, 0.068), brass, 0.003)
    transform = I


def build():
    global transform, verts, polys, uv, bevels, smooth_faces
    transform = I
    verts, polys, uv, bevels, smooth_faces = [], [], [], [], []
    [collection, mailbox, meter, cart, cart, rack, bollard, news, news, board][index]()
    label = name + "_LOD" + str(int(not high))
    data = bpy.data.meshes.new(label)
    data.from_pydata(verts, [], polys)
    layer = data.uv_layers.new()
    for l, v in zip(layer.data, uv):
        l.uv = v
    for f, smooth in zip(data.polygons, smooth_faces):
        f.use_smooth = smooth
    obj = bpy.data.objects.new(label, data)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    if bevels:
        weights = data.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        values = [0.0] * len(verts)
        for a, b, r in bevels:
            values[a:b] = [r] * (b - a)
        for e in data.edges:
            weights.data[e.index].value = values[e.vertices[0]] / 0.03
        mod = obj.modifiers.new("Rolled edges", "BEVEL")
        mod.limit_method = "WEIGHT"
        mod.width = 0.03
        mod.use_clamp_overlap = False
        mod.segments = 1
        mod.harden_normals = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.modifier_add(type="TRIANGULATE")
    bpy.ops.object.modifier_apply(modifier=obj.modifiers[0].name)
    data = obj.data
    points = np.array([v.co[:] for v in data.vertices])
    center = (points.min(0) + points.max(0)) / 2
    center[2] = points[:, 2].min()
    # Include lid pulls, cash door and handles in the horizontal envelope.
    sx, sy = (1.10, 0.90) if name.startswith("Bin") else (1, 1)
    if name.startswith("News"):
        sx = 1.06
    if name == "Meter":
        sy = 0.92
    data.transform(Matrix.Diagonal((sx, sy, 1, 1)) @ T(-Vector(center)))
    data.materials.append(material)
    print(label, len(data.polygons), flush=True)
    return obj


def shade():
    material.use_nodes = True
    nt = material.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    def connect(a, b):
        nt.links.new(a, b)

    for suffix in ("Base", "Normal", "Mask"):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(folder / f"{name}_{suffix}.png"))
        if suffix != "Base":
            tex.image.colorspace_settings.name = "Non-Color"
        if suffix == "Base":
            connect(tex.outputs[0], bsdf.inputs["Base Color"])
        if suffix == "Normal":
            node = nt.nodes.new("ShaderNodeNormalMap")
            connect(tex.outputs[0], node.inputs["Color"])
            connect(node.outputs[0], bsdf.inputs["Normal"])
        if suffix == "Mask":
            tex.image.alpha_mode = "CHANNEL_PACKED"
            rgb = nt.nodes.new("ShaderNodeSeparateColor")
            connect(tex.outputs[0], rgb.inputs[0])
            connect(rgb.outputs[0], bsdf.inputs["Metallic"])
            invert = nt.nodes.new("ShaderNodeMath")
            invert.operation = "SUBTRACT"
            invert.inputs[0].default_value = 1
            connect(tex.outputs[1], invert.inputs[1])
            connect(invert.outputs[0], bsdf.inputs["Roughness"])


def export(pair):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in pair:
        obj.select_set(True)
    path = folder / (name + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=str(path),
        use_selection=True,
        axis_forward="-Z",
        axis_up="Y",
        use_tspace=True,
        bake_space_transform=True,
        apply_scale_options="FBX_SCALE_UNITS",
        bake_anim=False,
        add_leaf_bones=False,
        object_types={"MESH"},
        path_mode="STRIP",
    )
    # Remove the exporter's placeholder document URL without changing FBX offsets.
    path.write_bytes(path.read_bytes().replace(b"/foobar.fbx", b"asset00.fbx"))
    assert all(key in path.read_bytes() for key in (b"LayerElementNormal", b"LayerElementTangent"))
    bpy.ops.import_scene.fbx(filepath=str(path), use_image_search=False)
    imported = list(bpy.context.selected_objects)
    result = {}
    assert len(imported) == 2
    for obj in imported:
        points = np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
        dims = np.ptp(points, axis=0)
        assert dims[0]+1e-5 >= dims[1]
        count = len(obj.data.polygons)
        lod = obj.name.split("_")[-1][:4]
        assert all(len(f.vertices) == 3 for f in obj.data.polygons)
        assert count <= (14000 if name == "BikeRack" else 5000)
        measured = dims[2]
        if name == "Mailbox":
            measured = min(z for x, y, z in points if z > 1.069 and x > 0.21 and abs(y) > 0.068)
        elif name == "BikeRack":
            measured = max(z for x, y, z in points if abs(y) < 0.04)
        assert abs(measured / targets[index] - 1) < 0.05, (name, measured)
        assert abs(points[:, 2].min()) < 0.0001 and len(obj.material_slots) == 1
        assert max(abs(points.min(0)[:2] + points.max(0)[:2])) < 0.001
        assert len(obj.data.uv_layers) == 1
        result[lod] = {
            "triangles": count,
            "referenceHeight_m": round(float(measured), 4),
            "dimensionsXYZ_m": dims[[0, 2, 1]].round(4).tolist(),
        }
        bpy.data.objects.remove(obj, do_unlink=True)
    assert 0.15 <= result["LOD1"]["triangles"] / result["LOD0"]["triangles"] <= 0.25
    return result


args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
pairs = []
manifest = {}
for index, name in enumerate(names):
    if args and name not in args and "--reuse" not in args:
        continue
    folder = root / name
    folder.mkdir(exist_ok=True)
    if "--reuse" not in sys.argv:
        textures()
    material = bpy.data.materials.new(name)
    pair = []
    for high in [True, False]:
        pair.append(build())
    manifest[name] = export(pair)
    manifest[name].update(
        fbx=f"{name}/{name}.fbx",
        material=name,
        textures={t: f"{name}/{name}_{t}.png" for t in ["Base", "Normal", "Mask"]},
        resolution=2048 if name == "BikeRack" else 1024,
        reference="floor" if name == "Mailbox" else "hoop" if name == "BikeRack" else "overall",
    )
    shade()
    pairs.append(pair)
    for obj in pair:
        obj.hide_render = True
if not args or "--reuse" in args:
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def sheet():
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.81, 0.89, 1, 1)
    bg.inputs[1].default_value = 0.88
    bpy.ops.object.light_add(type="SUN", location=(-3, -4, 6))
    light = bpy.context.object
    light.rotation_euler = (0.49, -0.66, -0.2)
    light.data.energy = 2.65
    light.data.angle = 0.27
    bpy.ops.mesh.primitive_plane_add(size=100)
    bpy.context.object.data.materials.append(bpy.data.materials.new("Studio"))
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    scene.camera = cam
    cam.data.type = "ORTHO"
    width, height = 1160, 700
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    sheet = Image.new("RGB", (width * 2 + 12, 5 * (height + 68) + 12 * 4), "#d1d3d4")
    d = ImageDraw.Draw(sheet)
    for j, pair in enumerate(pairs):
        key = pair[0].name.split("_")[0]
        bike = key == "BikeRack"
        angle = radians(-35 if key == "Mailbox" else 19 if bike else 28)
        tilt = radians(24 if bike else 13)
        view = rot(angle, "Z")
        center = Vector((0, 0, 0.78 if bike else 0.85))
        cam.location = center + view @ Vector((0, -8 * cos(tilt), 8 * sin(tilt)))
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = 5.95 if bike else 3.55
        for obj, x in zip(pair, [-1.38, 1.38] if bike else [-0.756, 0.756]):
            obj.hide_render = False
            obj.location = view @ Vector((x, 0, 0))
        posts = []
        for i in range(9):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, i * 0.2 + 0.1))
            post = bpy.context.object
            post.dimensions = (0.037, 0.037, 0.2)
            mat = bpy.data.materials.new("Reference")
            mat.diffuse_color = (0.11, 0.14, 0.15, 1) if i % 2 == 0 else (0.66, 0.68, 0.67, 1)
            post.data.materials.append(mat)
            posts.append(post)
        path = root / ".daylight.png"
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        x = j % 2 * (width + 12)
        y = j // 2 * (height + 80)
        sheet.paste(Image.open(path).convert("RGB"), (x, y + 68))
        path.unlink()
        d.rectangle((x, y, x + width - 1, y + 67), fill="#233039")
        d.text((x + 22, y + 33), key, font=font(31), fill="white", anchor="lm")
        d.text(
            (x + width - 22, y + 34),
            "LOD0   /   1.8 m   /   LOD1",
            font=font(23, "Sans"),
            fill="#d5e5eb",
            anchor="rm",
        )
        for obj in pair + posts:
            obj.hide_render = True
        sheet.save(root / "sheet.jpg", quality=93)


if not args or "--reuse" in args:
    sheet()
