"""Comparison sheets from render3.py's pictures: today's tree beside the new one at 60, 15 and 5 m, front lit above, back lit below.
Names that start with shrub_ go on shrubs-front.jpg and shrubs-back.jpg instead: 2, 10 and 40 m, each at the level the game would show.
usage: geo/run.sh py flora/src/sheet3.py PICDIR REVIEW name [name ...]"""
import sys
from PIL import Image, ImageDraw, ImageFont
P, OUT = sys.argv[1:3]; TREES = [n for n in sys.argv[3:] if not n.startswith('shrub_')]; SHRUBS = [n for n in sys.argv[3:] if n.startswith('shrub_')]
F = ImageFont.load_default(22)


def grid(rows, w, h, name):
    im = Image.new('RGB', (len(rows[0]) * (w + 4), len(rows) * (h + 4)), 'white'); d = ImageDraw.Draw(im)
    for y, row in enumerate(rows):
        for x, (f, label) in enumerate(row):
            i = Image.open(f'{P}/{f}.png').convert('RGB'); at = (x * (w + 4), y * (h + 4))
            im.paste(i.resize((w, h), Image.LANCZOS), at)
            b = d.textbbox((at[0] + 8, at[1] + 6), label, font=F); d.rectangle((b[0] - 5, b[1] - 4, b[2] + 5, b[3] + 4), fill=(20, 24, 30)); d.text((at[0] + 8, at[1] + 6), label, font=F, fill='white')
    im.save(f'{OUT}/{name}.jpg', quality=90); print(name, im.size)


for s in ('front', 'back') if SHRUBS else ():
    grid([[(f'{n}_{m:02d}m_{s}', f"{n[6:-2].replace('_', ' ')} {m} m {s} lit") for m in (2, 10, 40)] for n in SHRUBS], 520, 416, f'shrubs-{s}')
if not TREES: sys.exit()
for t in TREES:
    grid([[(f'{t}_{m:02d}m_{s}_{k}', f"{'today' if k == 'old' else 'new'} {m} m {s} lit") for m in (60, 15, 5) for k in ('old', 'new')] for s in ('front', 'back')], 400, 500, f'compare-{t}')
for m in (60, 15, 5):
    grid([[(f'{t}_{m:02d}m_{s}_{k}', f"{'today' if k == 'old' else t} {s}") for t in half for k in ('old', 'new')] for half in (TREES[:4], TREES[4:]) for s in ('front', 'back')], 300, 375, f'all-{m:02d}m')

W, H = 1000, 480; o = Image.new('RGB', (2 * W + 4, (len(TREES) + 1) // 2 * (H + 4)), 'white'); d = ImageDraw.Draw(o)      # the three levels of every tree
for i, t in enumerate(TREES):
    x = Image.open(f'{P}/{t}_lods_front.png').convert('RGB'); h = round(x.height * W / x.width); x = x.resize((W, h)); x = x.crop((0, h - H, W, h)) if h > H else x
    at = (i % 2 * (W + 4), i // 2 * (H + 4)); o.paste(x, at); d.text((at[0] + 8, at[1] + 6), f'{t}: 6000 / 2000 / 600 triangles', font=F, fill='black')
o.save(f'{OUT}/levels.jpg', quality=90)
