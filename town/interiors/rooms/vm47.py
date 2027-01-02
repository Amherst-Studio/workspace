"""Number 47. Fictional lobby study in the existing Rooms19 authoring frame.

Run --study only in an isolated copy. Never put the study's origin into
the town registry. Supply a reviewed shell placement to build() for packing.
"""
from pathlib import Path
import sys

INTERIORS = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(INTERIORS), str(INTERIORS / 'tex'), str(INTERIORS / 'rooms')]
from lib import Mesh, Room, Sheet
import vm47_art as art
import vm47_props as props


def shell(r):
    """Finish a 22 × 20 m Room with a 7.2 m ceiling."""
    front = r.wall(0, 0)
    left = r.wall(-11, 7)
    frame = '#e8dfcd'
    entry_width, entry_height, depth = 2.4, 2.7, .18
    r.info['door'].update(width=entry_width, height=entry_height, at=(0, 0, 1), wall=depth)
    r.door(front, front.u(0, 0), entry_width, entry_height, kind='glass', leaves=2,
           depth=depth, frame=frame, case=.06, floor='#a47d55')

    r.window(left, left.u(-11, 7), 10, .4, 3.1, depth=depth,
             bars=(5, 0), frame=frame, sill=False, case=0)
    r.shell(wall=('plaster', '#e9ddc5'), floor=('boards', '#a47d55'),
            ceiling=('plaster', '#f0e9d9'), skirt=(frame, .12), cell=1)


def lighting(r):
    # Five active ceiling fixtures from the existing grid.
    for name, x, y, aim, kelvin, lumens, cone, reach in (
        ('lounge downlight', -6, 3.3, (-6, 4, 0.8), 3000, 3000, 82, 11),
        ('media downlight', 6, 3.3, (8, 4, 0.6), 3500, 2800, 80, 11),
        ('left counter downlight', -6, 8.1, (-7, 10, 1.0), 3700, 3600, 78, 12),
        ('right counter downlight', 6, 8.1, (7, 10, 1.0), 3700, 3600, 78, 12),
        ('dial wash', 0, 8.1, (0, 14, 2), 3500, 2800, 55, 12),
    ):
        r.light(x, y, 7.05, K=kelvin, lm=lumens, size=0.55,
                range=reach, shadow=False, cone=cone, aim=aim, of=name)

    r.light(-10.7, 11.7, 2.85, K=5100, lm=3400, size=1.2,
            range=15, shadow=False, cone=94, aim=(-3.5, 13.5, 1.2),
            of='left window fill')


def views(r):
    r.view("entry", (0, 1.8, 1.60), (0, 14, 2), 90)
    r.view("reverse", (2.8, 13.1, 1.62), (0, 1.8, 1.60), 84)
    r.view("seated", (-3, 5, 1.25), (10, 4, 1.6), 62)
    r.view("counters", (2.5, 3.4, 1.74), (1.25, 10, 1.15), 104)


def valley_mutual_signs(room_id="vm47"):
    from PIL import ImageFont
    from ink import Pack

    blue, brass, cream = "#17383f", "#c6a36b", "#fff1d5"
    pack = Pack(f"sign_{room_id}", 1024, 1024, back=blue)

    def tile(name, w, h):
        _, draw = pack.new(name, w, h, blue)
        draw.rectangle((8, 8, w - 9, h - 9), outline=brass, width=3)
        return draw

    def label(draw, x, y, value, size, color=cream):
        try:
            face = ImageFont.truetype("DejaVuSerif-Bold.ttf", size)
        except OSError:
            face = ImageFont.load_default(size=size)
        draw.text((x, y), value, fill=color, font=face, anchor="mm")

    draw = tile("lobby", 720, 280)
    draw.line((222, 44, 222, 236), fill=brass, width=3)
    label(draw, 118, 84, "NUMBER", 22, brass)
    label(draw, 118, 157, "47", 100)
    label(draw, 465, 118, "VALLEY MUTUAL", 43)
    label(draw, 465, 181, "MEMBER LOBBY", 25, brass)

    draw = tile("directory", 400, 480)
    label(draw, 200, 65, "VALLEY MUTUAL", 30)
    label(draw, 200, 114, "NUMBER 47", 23, brass)
    for y, value in ((206, "MEMBER DESK"), (290, "WAITING AREA"), (374, "EXIT TO FOYER")):
        draw.line((36, y - 35, 364, y - 35), fill=brass, width=2)
        label(draw, 200, y, value, 27)

    draw = tile("member_desk", 512, 96)
    label(draw, 256, 48, "MEMBER DESK", 36)
    return pack


def place(r, maker, x, y, z=0, yaw=0):
    part = Mesh()
    maker(part)
    r.m.add(part, (x, y, z), yaw)


def lounge(r):
    # Two groups facing the tables. The aisle between them stays empty.
    for side in (-1, 1):
        x = side * 6.35
        place(r, props.sofa, x, 5.92)
        r.block(x-1.02, x+1.02, 5.46, 6.38, 0, .9, 'sofa')
        for dx in (-.64, .64):
            place(r, props.seat, x+dx, 2.68, yaw=180)
            r.block(x+dx-.48, x+dx+.48, 2.23, 3.13, 0, .9, 'armchair')
        place(r, props.table, x, 4.31)
        r.block(x-.43, x+.43, 3.88, 4.74, 0, .46, 'round_table')
    place(r, props.ticket, -6.35, 4.31, .462, 13)
    r.story('A curled ticket. Number 46. Someone was here first.', -6.35, 4.31, .48)
    r.act('read', -5.45, 4.31, 90, 'Number 46')
    r.block(10.72, 11, 2, 7, 0, 3.3, 'media')
    # The screen faces into the room. Give it its own sign atlas region.
    screen = Mesh()
    screen.quad(-1.12, 1.12, 1.10, 2.31, 0, 'sign', '#ffffff', Sheet('sign')['lobby'])
    r.m.add(screen, (10.724, 4.5, 0), -90)


def wings(r):
    for side in (-1, 1):
        for y in (7.6, 13.25):
            x = 8.85 * side
            r.block(x-.24, x+.24, y-.24, y+.24, 0, 3.55, 'pier')
        for x in (6.68 * side, 8.33 * side):
            place(r, props.counter, x, 10)
            place(r, props.terminal, x, 10, 1.03)
            r.block(x-.825, x+.825, 9.57, 10.43, 0, 1.45, 'counter')
        # Closed exhibit pose. A mission version must replace both the
        # panel and this block with its synchronized moving counterpart.
        x = 4.95 * side
        place(r, props.gate, x, 10)
        r.block(x-.88, x+.88, 9.93, 10.07, 0, 2.1, 'gate')
        r.block(*sorted((4.1*side, 8.3*side)), 19.56, 20, 0, 7.13, 'wall')


def clock(r):
    # A theatrical partition. Keep the circular leaf independent of the
    # fixed trim so it can also be inspected with the leaf absent.
    for x0, x1 in ((-4, -1.52), (1.52, 4)):
        r.m.box(x0, x1, 14.12, 14.35, 0, 4.4, 'grain', '#563b32')
        r.block(x0, x1, 14.12, 14.35, 0, 4.4, 'wall')
    r.m.box(-1.52, 1.52, 14.12, 14.35, 3.20, 4.4, 'grain', '#563b32')
    for x in (-4, 4):
        r.m.box(x-.08, x+.08, 14.12, 19.98, 0, 4.40, 'brick', '#9c6250')
        r.block(x-.08, x+.08, 14.12, 19.98, 0, 4.40, 'wall')
    r.m.box(-1.52, 1.52, 13.79, 14.35, 0, .30, 'metal', '#79532e')
    place(r, props.dial, 0, 13.93, 2.08)
    place(r, props.hands, 0, 13.818, 2.08)
    for x in (-1.84, 1.84):
        place(r, props.cap, x, 13.75, 2.08)
    r.block(-1.52, 1.52, 13.79, 14.35, 0, 3.20, 'clock')
    r.block(-3.8, 3.8, 19.54, 20, 0, 3.0, 'wall')
    for x in (-1.55, 1.55):
        r.m.box(x-.66, x+.66, 17.15, 17.95, 0, .9, 'grain', '#674639')
        r.block(x-.66, x+.66, 17.15, 17.95, 0, 1.02, 'counter')
        place(r, props.tray, x, 17.55, .90)
        for dx in (-.25, 0, .25):
            place(r, props.bundle, x+dx, 17.55, .95)


def build(record, origin, heading, floor):
    valley_mutual_signs().save()
    r = Room('vm47', 'Valley Mutual', record, origin, heading,
             [(-11, 0), (11, 0), (11, 20), (-11, 20)], 7.2, floor=floor,
             seed=47, sign='Valley Mutual', kind='civic', hours=[[0, 24]], sun=270,
             sound='Clock and low voices', access=dict(way='fade', why='Interior study'),
             inferred='Fictional stage, dimensions and all fittings',
             spawn=dict(x=0, y=1.55, yaw=180), wear=.28)
    shell(r)
    for detail in (art.ceiling, art.lamps, art.gallery, art.piers, art.brick,
                   art.soffit, art.floortrim, art.entrymat, art.media, art.vases,
                   art.clockrim, art.queue, art.booths):
        detail(r.m)
    lounge(r)
    wings(r)
    clock(r)
    lighting(r)
    r.shadows()
    views(r)
    return r


if __name__ == '__main__':
    if sys.argv[1:] != ['--study']:
        raise SystemExit('Use --study in a disposable Cloud checkout only.')
    room = build('vm47-study', (0, 0), 0, 0)
    room.info['access']['enabled'] = False  # never ship a placeholder location
    room.save()
