from math import cos, sin

from mesh import Mesh

def height(x, y, plane):
    a, b, c = plane
    return a * x + b * y + c


def ridge(y, west, east):
    return (height(0, y, east) - height(0, y, west)) / (west[0] - east[0])


def gabled_barn(b, lod, m, *, yaw, west, east, roof, wall, trim, grade, doors):
    """Close a rectangular farm shed with two measured roof planes."""
    cap_color = trim
    shell = Mesh()
    c, s = cos(yaw), sin(yaw)
    aligned = [(c*x+s*y, -s*x+c*y) for x, y in b["ring"]]
    left, right = min(x for x, y in aligned), max(x for x, y in aligned)
    south, north = min(y for x, y in aligned), max(y for x, y in aligned)
    west_s, west_n = height(left, south, west), height(left, north, west)
    east_s, east_n = height(right, south, east), height(right, north, east)
    rs, rn = ridge(south, west, east), ridge(north, west, east)
    peak_s, peak_n = height(rs, south, west), height(rn, north, west)

    sw, se, ne, nw = (left, south), (right, south), (right, north), (left, north)
    shell.poly([(*sw, grade), (*nw, grade), (*ne, grade), (*se, grade)], "concrete", "#747169")
    shell.poly([(*sw, grade), (*se, grade), (*se, east_s), (rs, south, peak_s), (*sw, west_s)],
               "board_batten", wall)
    shell.poly([(*ne, grade), (*nw, grade), (*nw, west_n), (rn, north, peak_n), (*ne, east_n)],
               "board_batten", wall)
    shell.poly([(*nw, grade), (*sw, grade), (*sw, west_s), (*nw, west_n)], "board_batten", wall)
    shell.poly([(*se, grade), (*ne, grade), (*ne, east_n), (*se, east_s)], "board_batten", wall)
    shell.poly([(*sw, west_s), (rs, south, peak_s), (rn, north, peak_n), (*nw, west_n)],
               "roof_seam", roof)
    shell.poly([(rs, south, peak_s), (*se, east_s), (*ne, east_n), (rn, north, peak_n)],
               "roof_seam", roof)

    # The roof cap follows the meeting line of the two fitted planes.
    cap = .095
    shell.poly([(rs-cap, south, peak_s-.035), (rs, south, peak_s+.055),
                (rn, north, peak_n+.055), (rn-cap, north, peak_n-.035)],
               "roof_seam", cap_color)
    shell.poly([(rs, south, peak_s+.055), (rs+cap, south, peak_s-.035),
                (rn+cap, north, peak_n-.035), (rn, north, peak_n+.055)],
               "roof_seam", cap_color)

    for x, face in ((left, -1), (right, 1)):
        shell.box(x, x+face*.035, south, north, grade, .24, "concrete", "#898478", "l" if face > 0 else "r")
    for y, face in ((south, -1), (north, 1)):
        shell.box(left, right, y, y+face*.035, grade, .24, "concrete", "#898478", "f" if face > 0 else "b")

    if not lod:
        # Raised boards read at walking distance. The openings and their
        # positions are unverified, so keep the wall treatment restrained.
        for x, face, plane in ((left, -1, west), (right, 1, east)):
            count = round((north-south)/.53)
            for i in range(1, count):
                y = south + (north-south)*i/count
                shell.box(x, x+face*.023, y-.026, y+.026, .25,
                          height(x, y, plane)-.09, "wood", trim, "l" if face > 0 else "r")
        for y, face, center in ((south, -1, rs), (north, 1, rn)):
            width = doors[0 if face < 0 else 1]
            count = round((right-left)/.53)
            for i in range(1, count):
                x = left + (right-left)*i/count
                bottom = 3.2 if abs(x-center) < width/2 else .25
                shell.box(x-.026, x+.026, y, y+face*.023, bottom,
                          height(x, y, west if x < center else east)-.09,
                          "wood", trim, "f" if face > 0 else "b")
            if width == 0:
                continue
            shell.box(center-width/2, center+width/2, y, y+face*.065, .11, 3.19, "wood", "#605a50")
            shell.box(center-.024, center+.024, y+face*.065, y+face*.087, .12, 3.18, "wood", "#49453d")
            shell.box(center-width/2-.15, center+width/2+.15, y, y+face*.11, 3.19, 3.29, "wood", trim)
            for dx in (-.27, .27):
                shell.box(center+dx-.028, center+dx+.028, y+face*.06, y+face*.13, 1.16, 1.34,
                          "metal", "#454540")
    m.add(shell, yaw=yaw)
