"""Plan pictures. town/geo/run.sh py ../campus/plotnet.py x0 y0 x1 y1 scale out.png [net|json]"""
from cm import *
from PIL import Image, ImageDraw
a, b, c, d, s = map(float, sys.argv[1:6]); out = sys.argv[6]; what = sys.argv[7] if len(sys.argv) > 7 else 'net'
W, H = int((c - a) * s), int((d - b) * s); im = Image.new('RGB', (W, H), (150, 172, 122)); R = ImageDraw.Draw(im); q = lambda p: ((p[0] - a) * s, (p[1] - b) * s)
def fill(g, col, line=None):
    for p in parts(g):
        if not p.intersects(box(a, b, c, d)): continue
        if p.interiors:
            m = Image.new('L', (W, H)); E = ImageDraw.Draw(m); E.polygon([q(v) for v in p.exterior.coords], fill=255); [E.polygon([q(v) for v in i.coords], fill=0) for i in p.interiors]; im.paste(col, mask=m)
        else: R.polygon([q(v) for v in p.exterior.coords], fill=col)
        if line: [R.line([q(v) for v in r.coords], fill=line) for r in [p.exterior, *p.interiors]]
if __name__ == '__main__':
    fill(POND, (90, 130, 170)); fill(STREETS, (80, 80, 86))
    if what == 'net':
        from net import *; N = network(); fill(unary_union(LOTS), (125, 125, 130), (60, 60, 60)); fill(PLAZAS, (190, 150, 130))
        for (u, v), k in N.e.items(): R.line([q(N.p[u]), q(N.p[v])], fill=dict(main=(255, 90, 0), walk=(240, 230, 60), side=(250, 250, 250), trail=(120, 90, 50))[k['cls']], width=max(1, int(WIDE[k['cls']] * s * .8)))
        for u, v in N.cross: R.line([q(N.p[u]), q(N.p[v])], fill=(0, 230, 255), width=3)
    if what == 'shape':
        from shape import SH; [fill(p, (128, 158, 92)) for p in SH['lawn']]; fill(SH['lot'], (105, 105, 110), (60, 60, 60)); fill(SH['drive'], (92, 92, 98), (60, 60, 60)); fill(SH['plaza'], (186, 130, 110), (90, 50, 40)); [fill(SH['walk'][k], v, (70, 70, 70)) for k, v in dict(concrete=(214, 208, 194), asphalt=(120, 120, 124), gravel=(180, 160, 120), brick=(170, 95, 75)).items()]
    [fill(B.poly, (150, 95, 80) if not B.protected else (170, 60, 120), (80, 40, 30)) for B in ALL]
    if what == 'net':
        for e in N.doors: p = q((e['x'], e['y'])); r = 4 if e['main'] else 2; R.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill={'model': (255, 0, 0), 'path': (0, 0, 255), 'front': (160, 0, 200)}[e['src']])
    for g in range(-1500, -500, 50): R.text((q((g, b))[0], 1), str(g), fill=(0, 0, 90)); R.line([q((g, b)), q((g, d))], fill=(170, 185, 150))
    for g in range(-550, 500, 50): R.text((1, q((a, g))[1]), str(g), fill=(0, 0, 90)); R.line([q((a, g)), q((c, g))], fill=(170, 185, 150))
    im.save(out)
