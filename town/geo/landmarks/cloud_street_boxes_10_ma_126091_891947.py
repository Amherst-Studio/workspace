"""Cold Spring campus, Belchertown.
MEASURED 2024 low decks and raised clipped hall at the elbow.
FOUND https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
Playground, loop and dark roofs. District context in the research note.
INFERRED school, entry facing the loop. MADE UP brick, openings and hardware.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh, uv, face, wall, W, bx, q, shade, plant

def facade(f, length, edge, height, lod):
    doors = entries.get(edge, ())
    count = spacing.get(edge, int(length / bay))
    openings = []
    for fraction in doors:
        x = fraction * length
        openings.append(W(x, door_width, .1, 2.2, door=True, depth=.24, leaf=accent))
        if not lod:
            half = door_width / 2
            bx(f, x-half-.18, x+half+.18, 0, .66, -.18, .1, '#99968b', 'concrete')
            bx(f, x-.19, x+.19, -.21, -.13, 2.02, 2.09, '#888783', 'metal')
            for side in (-1, 1):
                u = x + side * (half + .06)
                bx(f, u-.045, u+.045, -.08, -.01, .1, 2.32, trim, 'paint')
            bx(f, x-half-.11, x+half+.11, -.09, -.01, 2.21, 2.33, trim, 'paint')
            if edge == front and height > 2.84:
                bx(f, x-half-.36, x+half+.36, 0, 1.12, 2.56, 2.73, accent, 'metal', '')
                bx(f, x-.26, x+.26, .32, .52, 2.52, 2.56, '#efe1be', 'lit_glass')
    for j in range(count):
        x = length * (j+.5) / count
        width = min(window_width, length/count-.46)
        if any(abs(x-d*length) < (width+door_width)/2+.23 for d in doors):
            continue
        openings.append(W(x, width, sill, lintel, depth=.16, frame=trim,
                          glass=('#36474e','#40545c')[j%2], bars=bars, head=None))
    wall(f, length, -1.2, height, shade(body, 1-.022*(edge%3)), openings, lod, material)
    if not lod and length > 2.7:
        # Service grille at the end of the bay.
        for j in range(5):
            q(f, .06, .32, .32+j*.045, .35+j*.045, .006, '#504f48', 'metal')


NAME = 'cloud_street_boxes_10_ma_126091_891947'
IDS = ['ma-126091_891947']
material, body, trim, accent = 'brick', '#934f39', '#dedac8', '#285753'
window_width, bay, bars, sill, lintel = 2.65, 3.85, (3, 1), .74, 3.14
front, door_width = 3, 2.04
entries = {3:(.5,), 6:(.13,.9), 7:(.5,), 11:(.38,), 12:(.13,), 14:(.5,)}
spacing = {0:3, 1:3, 2:0, 4:0, 5:0, 8:7, 9:2, 10:8, 13:1, 15:0}

def build(b, lod, m, pieces):
    angle = -76.063
    ring = uv(b['ring'], angle)
    shell = Mesh()
    def deck(x, y):
        return 4.81 - .009*x + .006*y

    shell.poly([(x,y,deck(x,y)) for x,y in ring], 'roof_membrane', '#454b42')
    for i, (a,c) in enumerate(zip(ring, ring[1:]+ring[:1])):
        def draw(f, length):
            h,k = deck(*a),deck(*c)
            facade(f, length, i, 4.12, lod)
            for low,high,slot,col in (([4.12]*2,[h-.2,k-.2],material,body),
                                      ([h-.2,k-.2],[h,k],'metal',accent)):
                f.poly([(0,0,low[0]),(length,0,low[1]),(length,0,high[1]),(0,0,high[0])],slot,col)
        face(shell, a, c, draw)
    hall = [(-18.1,-15.6),(-14.1,-19.2),(-1.04,-19.2),(-1.04,-7.83),(-7.34,-1.53),(-18.1,-1.3)]
    shell.poly([(x,y,6.66) for x,y in hall], 'roof_membrane', '#43483f')
    for a,c in zip(hall,hall[1:]+hall[:1]):
        def high(f,length):
            wall(f,length,4.39,6.51,body,[],lod)
            q(f,0,length,6.51,6.66,0,accent,'metal')
        face(shell,a,c,high)
    for x,y in [(-16,8),(-17,20),(12,-16),(-29,-10)]:
        plant(shell,x,y,deck(x,y)-.07,1.26,1.05,.56,lod)
    m.add(shell,yaw=math.radians(angle))

