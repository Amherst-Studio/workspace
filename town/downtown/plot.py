"""Plan drawing of a piece of town: town/geo/run.sh py ../downtown/plot.py out.png x0 y0 x1 y1 [pixels per metre]
Grey street, dark grey paved, pale walk, green open, purple hand-made and brown other buildings; red solid things, blue bays (nose marked), yellow doors, white flats."""
import sys, json; from dt import *; from PIL import Image, ImageDraw
out, x0, y0, x1, y1 = sys.argv[1], *map(float, sys.argv[2:6]); s = float(sys.argv[6]) if len(sys.argv) > 6 else 10; W, H_ = int((x1 - x0) * s), int((y1 - y0) * s)
X, Y = np.meshgrid(x0 + (np.arange(W) + .5) / s, y0 + (np.arange(H_) + .5) / s); C = np.array([(170, 200, 150), (150, 100, 80), (150, 150, 155), (105, 105, 112), (225, 220, 205)], np.uint8); im = Image.fromarray(C[kind(X, Y)]); d = ImageDraw.Draw(im); q = lambda p: [((a - x0) * s, (b - y0) * s) for a, b in p]
for B in BUILD.values():
    if x0 - 40 < B.x < x1 + 40 and y0 - 40 < B.y < y1 + 40: d.polygon(q(B.ring), fill=(150, 120, 185) if B.protected else (175, 125, 95), outline=(40, 20, 60)); d.line(q(B.front), fill=(255, 0, 255), width=3); d.text(q([(B.x, B.y)])[0], f'{B.id}\n{B.use} {B.floors}', fill=(0, 0, 0))
J = json.load(open(D + '/out/downtown.json')) if '--bare' not in sys.argv else dict(flats=[], bays=[], doors=[], placements=[])
for f in J['flats']:
    p = list(zip(f['p'][::2], f['p'][1::2]))
    if f['m'] in ('joint', 'brick_joint') or f.get('b') == 'wear': continue
    if f.get('w'): d.line(q(p), fill=(90, 90, 60) if f.get('curb') else (250, 250, 250), width=max(1, int(f['w'] * s)))
    else: d.polygon(q(p), outline=(250, 250, 250))
for b in J['bays']: p = [turn(b['x'], b['y'], b['heading'], u * b['width'] / 2, v * b['length'] / 2) for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))]; d.line(q(p), fill=(40, 90, 230), width=2); d.line(q([turn(b['x'], b['y'], b['heading'], 0, 1), turn(b['x'], b['y'], b['heading'], 0, 2.2)]), fill=(40, 90, 230), width=2)
for i in J['placements']:
    if not (x0 < i[1] < x1 and y0 < i[2] < y1): continue
    for g in outline(i[0], i[1], i[2], i[3], i[5]): d.polygon(q(g.exterior.coords), outline=(210, 20, 20), fill=(240, 110, 90) if i[7].get('b') != 'wear' else None)
    if i[0] not in ('weeds', 'leaves') and s >= 9: d.text(q([(i[1], i[2])])[0], i[0].replace('game/', '')[:12], fill=(120, 0, 0))
for o in J['doors']: d.line(q([turn(o['x'], o['y'], o['heading'], -.5, .1), turn(o['x'], o['y'], o['heading'], .5, .1)]), fill=(255, 220, 0), width=4)
g = 10 if s >= 6 else 20
for x in range(int(x0 // g + 1) * g, int(x1) + 1, g): d.line([((x - x0) * s, 0), ((x - x0) * s, H_)], fill=(0, 0, 0) if x % 50 == 0 else (130, 130, 130)); d.text(((x - x0) * s + 2, 1), str(x), fill=(0, 0, 0))
for y in range(int(y0 // g + 1) * g, int(y1) + 1, g): d.line([(0, (y - y0) * s), (W, (y - y0) * s)], fill=(0, 0, 0) if y % 50 == 0 else (130, 130, 130)); d.text((2, (y - y0) * s + 1), str(y), fill=(0, 0, 0))
im.save(out)
