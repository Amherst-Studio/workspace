"""Field shed. Two-tone roof from aerials, pitch from 3DEP. Vent boards and doors inferred."""
from mesh import Mesh

NAME = 'sunderland_field_shed'
IDS = ['na312-046']


def build(b, lod, m, pieces):
    h = Mesh()
    wood, trim = '#736055', '#574841'
    # Long walls have pivoting vertical curing boards between fixed planks.
    for side in (-1, 1):
        w = Mesh()
        w.box(-23, 23, -4.72, -4.54, -1.25, 5.26, 'board_batten', wood)
        w.box(-23.22, 23.22, -4.98, -4.69, 5.02, 5.14, 'wood', trim)
        if not lod:
            for j in range(76):
                x = -22.7 + j * .605
                w.box(x, x+.19, -4.77, -4.71, .24, 4.88, 'wood',
                      ('#88756a', '#736459', '#816c5d')[j % 3])
                for z in (.49, 4.53):
                    w.box(x+.02, x+.16, -4.795, -4.76, z, z+.06, 'metal', '#403c39')
            for x in (-23, 22.83):
                w.box(x, x+.17, -4.81, -4.7, -.1, 5.1, 'wood', trim)
        h.add(w, yaw=0 if side < 0 else 3.14159265)
        # End walls leave the full center bay clear to the sliding door plane.
        g = Mesh()
        for x in (-4.70, 1.92):
            g.box(x, x+2.78, -23.01, -22.87, -1.2, 5.15, 'board_batten', wood)
        g.poly([(-4.72,-23.01,5.14),(4.72,-23.01,5.14),(0,-23.01,8.42)], 'board_batten', wood)
        g.box(-1.92, 1.92, -23, -22.86, 4.35, 5.17, 'wood', trim)
        g.box(-1.93, 1.93, -22.85, -22.7, -1.24, 4.38, 'board_batten', '#51443b')
        if not lod:
            g.box(-4, 4, -23.16, -22.99, 4.39, 4.52, 'metal', '#444144')
            for x in (-1.97, -.05, 1.87):
                g.box(x, x+.1, -23.04, -22.84, .01, 4.36, 'wood', '#958576')
            for z in (.18, 2.18, 4.1):
                g.box(-1.88, 1.88, -22.97, -22.84, z, z+.12, 'wood', '#826d5b')
            for x in (-.24,.24):
                g.tube((x,-23,1),(x,-23,1.34),.036, color='#262528')
        h.add(g, yaw=side*1.570796327)
    for y0,y1,z0,z1,c in [(-4.96,0,5.16,8.48,'#dfdfda'),(0,4.96,8.48,5.16,'#665654')]:
        h.extrude([(y0,z0),(y1,z1),(y1,z1-.105),(y0,z0-.105)],-23.24,23.24,'roof_seam',c)
    h.box(-23.27,23.27,-.085,.085,8.41,8.51,'metal','#b7b6ae')
    m.add(h, yaw=-.22341636)
