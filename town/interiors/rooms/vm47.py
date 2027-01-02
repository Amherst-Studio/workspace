"""Valley Mutual R03. Use a scratch checkout for --study, or --game with locked assets."""
from pathlib import Path
import sys

INTERIORS = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(INTERIORS), str(INTERIORS / 'tex'), str(INTERIORS / 'rooms')]
from lib import Mesh, Room
import vm47_art as detail
import vm47_wings as stairs
import vm47_props as props
from vm47_shell import OUTLINE, placement

DECK = 3.947


def lighting(r):
    r.light(0.0, 3.45, 3.35, K=3000, lm=2200, size=0.34, range=6.5,
            shadow=False, cone=108, aim=(0.0, 3.85, 0.0), of="foyer opal pendant")

    r.light(-7.05, 11.20, 6.90, K=3500, lm=4100, size=0.46, range=9.2,
            shadow=False, cone=106, aim=(-5.90, 10.70, 1.20), of="left stair and till light")
    r.light(7.05, 11.20, 6.90, K=3500, lm=4100, size=0.46, range=9.2,
            shadow=False, cone=106, aim=(5.90, 10.70, 1.20), of="right stair and till light")

    r.light(0.0, 12.85, 4.45, K=3000, lm=2350, size=0.30, range=6.0,
            shadow=False, cone=90, aim=(0.0, 13.20, 1.25), of="clock pendant")

    r.light(-11.65, 14.95, 3.48, K=4100, lm=2900, size=0.55, range=6.0,
            shadow=False, cone=110, aim=(-11.65, 14.95, 0.0), of="kitchen ceiling panel")
    r.light(11.65, 14.95, 3.48, K=3600, lm=2350, size=0.42, range=6.0,
            shadow=False, cone=110, aim=(11.65, 14.95, 0.0), of="archive ceiling panel")
    r.light(-11.65, 14.95, 6.98, K=3200, lm=2300, size=0.48, range=5.8,
            shadow=False, cone=112, aim=(-11.65, 14.95, 3.947), of="meeting ceiling panel")
    r.light(11.65, 14.95, 6.98, K=3900, lm=2000, size=0.40, range=5.8,
            shadow=False, cone=112, aim=(11.65, 14.95, 3.947), of="radio ceiling panel")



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


def structure(r):
    front = r.wall(0, .85)
    r.info['door'].update(width=2.56, height=2.7, at=(0, .85, 1), wall=.18)
    r.door(front, front.u(0, .85), 2.56, 2.7, kind='glass', leaves=2, floor='#a47d55')
    for side in (-1, 1):
        for x, y in ((6.3, 5.2), (11.5, 10.5)):
            w = r.wall(side*x, y)
            r.window(w, w.u(side*x, y), 2.32, .6, 3.1, bars=(2, 0), sill=False)
    r.shell(wall=('plaster', '#e9ddc5'), floor=('boards', '#a47d55'),
            ceiling=('plaster', '#ede6d6'), skirt=('#ccbb9b', .14), cell=1)
    detail.deck(r.m)
    detail.rail(r.m)
    detail.wellrail(r.m)
    detail.ceiling(r.m)
    detail.pendant(r.m)
    detail.wings(r.m)
    detail.projection(r.m)
    detail.console(r.m)
    detail.booth(r.m)
    detail.islands(r.m)
    detail.desks(r.m)
    detail.stools(r.m)
    detail.coffee(r.m)
    detail.archive(r.m)
    detail.lockers(r.m)
    detail.copies(r.m)
    detail.meet(r.m)
    detail.studio(r.m)
    detail.lounge(r.m)
    detail.galleryart(r.m)
    detail.rug(r.m)
    detail.frames(r.m)
    detail.pendants(r.m)
    detail.carpet(r.m)
    detail.tablets(r.m)
    detail.border(r.m)
    stairs.stairs(r.m)
    stairs.runner(r.m)
    stairs.handrail(r.m)


def bounds(r):
    r.block(-3.7, 3.7, .85, 5.2, 3.63, DECK, 'booth floor')
    r.block(-9, 9, 5.2, 7.25, 3.63, DECK, 'bridge')
    r.block(-14, 14, 14.55, 19.25, 3.63, DECK, 'gallery')
    r.block(-2.55, 2.55, 1.35, 2.7, DECK, 5.6, 'projector')
    r.block(-13.1, -10.85, 12.65, 17.55, DECK, 5.2, 'meeting table')
    r.block(12.6, 13.85, 11.1, 18.55, DECK, 5.8, 'studio')
    for side in (-1, 1):
        def box(a, b, *rest):
            r.block(*sorted((a*side, b*side)), *rest)
        for a, b, y, end in ((4, 6.35, 7.25, 13.85), (9, 14, 10.5, 13.85),
                             (4, 14, 13.85, 14.55)):
            box(a, b, y, end, 3.63, DECK, 'gallery')
        for i in range(22):
            box(6.35, 9, 7.25+i*.30, 7.55+i*.30, 0, DECK*(i+1)/22, 'step')
        for z, cap in ((0, 3.63), (DECK, 7.2)):
            box(9.25, 9.45, 10.5, 14.3, z, cap, 'wing')
            box(9.25, 9.45, 16.6, 19.25, z, cap, 'wing')
            box(9.25, 9.45, 14.3, 16.6, z+2.5, cap, 'lintel')
        box(1.2, 3.7, 5, 5.2, DECK, 7.2, 'booth')
        box(2.2, 5.3, 17.2, 18.65, DECK, 5.1, 'lounge')
        box(1.95, 3.35, 2.05, 4.75, 0, 1.2, 'bench')
        box(2.72, 4.8, 6.75, 8.6, 0, .9, 'sofas')
        box(2.6, 6.1, 10.55, 11.35, 0, 1.5, 'desk')
        for x in (3.47, 5.22):
            box(x-.26, x+.26, 11.67, 12.19, 0, 1.02, 'chair')
            place(r, props.terminal, side*x, 10.97, 1.05)
        box(12.75, 13.85, 11, 18.8, 0, 2.9, 'cabinet')
        box(4.2, 8.6, 17.65, 19.04, 0, 2.4, 'staff')


def chamber(r):
    # Only the sliding assembly is in this isolated depth band. The exporter
    # leaves the passage clear. The runtime gates it until the leaf is clear.
    for sign in (-1, 1):
        a, b = sorted((sign*1.3, sign*3.6))
        r.m.box(a, b, 14.55, 14.75, 0, 3.63, 'grain', '#593f34')
        r.block(a, b, 14.55, 14.75, 0, 3.63, 'wall')
        x = 3.6*sign
        r.m.box(x-.10, x+.10, 14.75, 19.25, 0, 3.63, 'brick', '#9e644d')
        r.block(x-.10, x+.10, 14.75, 19.25, 0, 3.63, 'wall')
        x = sign*1.805
        r.m.box(x-.975, x+.975, 17.25, 18.25, 0, .90, 'grain', '#77543d')
        r.block(x-.975, x+.975, 17.25, 18.25, 0, 1.1, 'counter')
        place(r, props.tray, x, 17.75, .90)
        for dx in (-.25, 0, .25):
            place(r, props.bundle, x+dx, 17.75, .95)
    r.m.box(-1.3, 1.3, 14.55, 14.75, 3.15, 3.63, 'grain', '#593f34')
    r.block(-1.3, 1.3, 14.55, 14.75, 3.15, 3.63, 'lintel')
    r.m.box(-1.34, 1.34, 14.26, 14.32, .01, 3.18, 'metal', '#684f37')
    for make, y in ((props.dial, 14.145), (props.hands, 14.034)):
        part = Mesh()
        make(part)
        r.m.add(part, (0, y, 1.81), scale=.975)


def build(record, origin, heading, floor):
    valley_mutual_signs().save()
    r = Room('vm47', 'Valley Mutual', record, origin, heading, OUTLINE, 7.25,
             floor=floor, seed=47, sign='Valley Mutual', kind='civic', hours=[[0, 24]],
             sun=270, sound='Clock and low voices', access=dict(way='fade', why='Retained game shell'),
             inferred='Fictional two-level set', spawn=dict(x=0, y=1.85, yaw=180), wear=.20)
    structure(r)
    bounds(r)
    chamber(r)
    lighting(r)
    r.shadows()
    r.view('entry', (0, 1.65, 1.62), (0, 14, 2.5), 89)
    r.view('hall', (0, 5.63, 1.62), (0, 14, 2.52), 112)
    r.view('gallery', (5.15, 14.97, 5.55), (-1.8, 8.15, 2.8), 96)
    r.view('meeting', (-10, 15.45, 5.56), (-12.2, 15, 4.98), 98)
    return r


if __name__ == '__main__':
    if sys.argv[1:] == ['--study']:
        room = build('vm47-study', (0, 0), 0, 0)
        room.info['access']['enabled'] = False
    elif len(sys.argv) == 3 and sys.argv[1] == '--game':
        room = build(*placement(sys.argv[2]))
    else:
        raise SystemExit('Use --study in scratch, or --game <Amherst streaming data directory>')
    room.save()
