"""Circular storage building at the Middle Street municipal yard in Hadley.

MEASURED: scan profile, north loading gable, low skirt, and almost level ground.
FOUND: MassGIS 2025 aerial shows the dome, pale perimeter, gable and roof ring.
INFERRED: asphalt and concrete materials, loading opening below the north gable.
MADE UP: opening jambs, steel guards, and construction details of the wall base.
"""
import math

from mesh import Mesh

NAME = "cloud_survey_25_ma_110513_898112"
IDS = ["ma-110513_898112"]

APEX = (1.59, -.24)
RADIUS = 10.37
ROOF = "#8b8674"
GABLE = "#686966"
RIM = "#cfcec4"
WALL = "#88867d"
BASE = "#97958a"
OPENING = "#312f2b"
GUARD = "#9a783c"

# The gable axis points northwest into the yard. Work from its outward normal.
ANGLE = math.radians(108)
OUT = (math.cos(ANGLE), math.sin(ANGLE))
ACROSS = (OUT[1], -OUT[0])
PORTAL_HALF_SPAN = 2.85
PORTAL_FACE = math.sqrt(RADIUS**2 - PORTAL_HALF_SPAN**2)


def project(u, v, height):
    return (u * ACROSS[0] + v * OUT[0], u * ACROSS[1] + v * OUT[1], height)


def roof_height(x, y):
    radius = math.dist((x, y), APEX)
    dome = 11.30 - .552 * radius - .0277 * radius**2
    across = x * ACROSS[0] + y * ACROSS[1]
    outward = x * OUT[0] + y * OUT[1]
    gable = 8.95 - .25 * outward - .69 * abs(across)
    if outward > 3.5 and gable > dome:
        return gable
    return dome


def perimeter(count):
    """Circular eave interrupted by the straight face of the gabled entrance."""
    half_angle = math.asin(PORTAL_HALF_SPAN / RADIUS)
    start = ANGLE + half_angle
    step = (math.tau - 2 * half_angle) / count
    for i in range(count + 1):
        angle = start + step * i
        yield RADIUS * math.cos(angle), RADIUS * math.sin(angle)
    for across in (1.9, 1.15, 0, -1.15, -1.9):
        yield project(across, PORTAL_FACE, 0)[:2]


def lift(point):
    return (*point, roof_height(*point))


def build(record, lod, mesh, pieces):
    boundary = list(perimeter(52 if lod == 0 else 28))
    rings = 13 if lod == 0 else 7
    previous = None
    for j in range(1, rings + 1):
        fraction = j / rings
        current = [
            lift((APEX[0] + (x - APEX[0]) * fraction, APEX[1] + (y - APEX[1]) * fraction))
            for x, y in boundary
        ]
        for i, a in enumerate(current):
            n = (i + 1) % len(current)
            b = current[n]
            color = GABLE if min(a[1], b[1]) > 6 and abs(a[0] * ACROSS[0] + a[1] * ACROSS[1]) < 2.7 else ROOF
            if previous is None:
                mesh.poly([lift(APEX), a, b], "roof_asphalt", color, True)
            else:
                mesh.poly([previous[i], a, b], "roof_asphalt", color, True)
                mesh.poly([previous[i], b, previous[n]], "roof_asphalt", color, True)
        previous = current

    for i, a in enumerate(previous):
        b = previous[(i + 1) % len(previous)]
        slot = "metal_panel" if i >= len(previous) - 6 else "concrete"
        color = WALL if slot == "metal_panel" else BASE
        if i >= len(previous) - 6:
            ua = a[0] * ACROSS[0] + a[1] * ACROSS[1]
            ub = b[0] * ACROSS[0] + b[1] * ACROSS[1]
            if max(abs(ua), abs(ub)) <= 1.91:
                # The continuous header spans the opening and its reveal.
                mesh.poly([(*a[:2], 4.0), (*b[:2], 4.0), b, a], slot, color)
                continue
        mesh.poly([(*a[:2], -.18), (*b[:2], -.18), b, a], slot, color)
        mesh.poly([
            (a[0] * 1.003, a[1] * 1.003, a[2] - .14),
            (b[0] * 1.003, b[1] * 1.003, b[2] - .14),
            (b[0] * 1.003, b[1] * 1.003, b[2]),
            (a[0] * 1.003, a[1] * 1.003, a[2]),
        ], "metal_panel", RIM)

    entrance = Mesh()
    # Built in local wall coordinates, with the service yard on the negative y side.
    entrance.box(-1.9, 1.9, .50, .62, -.18, 4.02, "wood", OPENING)
    entrance.box(-1.99, -1.90, -.07, .51, -.14, 4.04, "metal_panel", WALL)
    entrance.box(1.90, 1.99, -.07, .51, -.14, 4.04, "metal_panel", WALL)
    entrance.box(-1.99, 1.99, -.07, .51, 4.00, 4.13, "metal_panel", WALL)
    entrance.box(-1.9, 1.9, 0, .52, -.17, 0, "concrete", BASE)
    if not lod:
        for u in (-2.10, 2.10):
            entrance.tube((u, -.24, -.08), (u, -.24, .84), .067, n=10, slot="metal", color=GUARD)
    mesh.add(entrance, at=project(0, PORTAL_FACE, 0), yaw=ANGLE + math.pi / 2)

    if not lod:
        # Small pale fixtures form the ring visible around the high roof.
        for i in range(16):
            angle = i * math.tau / 16
            x, y = 1.1 + 3.55 * math.cos(angle), -.15 + 3.55 * math.sin(angle)
            z = roof_height(x, y)
            mesh.box(x - .105, x + .105, y - .10, y + .10, z - .14, z + .09, "metal_panel", RIM)
