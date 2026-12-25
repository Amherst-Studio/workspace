"""Plan of a piece of the towns, to look at.   town/geo/run.sh py ../streets/plot.py x y half-width out.png [test]"""
from ways import *
from PIL import Image, ImageDraw
def draw(x, y, r, out, W, px=1500):
    s = px / (2 * r); im = Image.new('RGB', (px, px), '#7d9455'); d = ImageDraw.Draw(im); z = box(x - r, y - r, x + r, y + r); P = lambda c: [((a - x + r) * s, (b - y + r) * s) for a, b, *_ in c]
    def fill(gs, col, line=None):
        for g in gs:
            for p in parts(g):
                if not p.intersects(z): continue
                if p.interiors: q = p.intersection(z); [d.polygon(P(t.exterior.coords), fill=col) for t in shapely.constrained_delaunay_triangles(q).geoms if t.geom_type == 'Polygon'] if not q.is_empty and q.geom_type in ('Polygon', 'MultiPolygon') else None
                else: d.polygon(P(p.exterior.coords), fill=col, outline=line)
    for q in B['lots']:
        if q.intersects(z): d.line(P(q.exterior.coords), fill='#8fa668')
    fill(B['site'], '#a9909c'); fill(B['water'], '#5a86a8'); fill(B['road'], '#55565a'); fill([p[0] for p in SW if p[1] == 'asphalt'], '#8b8b8b'); fill([p[0] for p in SW if p[1] != 'asphalt'], '#c9c5b8'); C = dict(asphalt='#6a6b70', concrete='#b5b0a4', gravel='#b3a27c', brick='#a4604c', flag='#9b9a93')
    fill([v[0] for v in W['drive'] if v[3][:8] == 'recorded'], '#77787c', '#33343a'); fill([v[0] for v in W['drive'] if v[3][:8] != 'recorded'], '#9d86c9', '#4a2f86'); fill([v[0] for v in W['walk'] if v[3] == 'recorded'], '#e8dcae', '#8a7a3a'); fill([v[0] for v in W['walk'] if v[3] != 'recorded'], '#e8a05a', '#8a4a1a'); fill(PO.near(z), '#a07050'); fill([q[1] for q in B['rec'] if not q[3]], '#d8d2c4', '#444'); fill(B['prot'], '#c05050', '#444')
    for i in HT.query(z, 'intersects'):
        a, b, h = foot(H[i]); q = turn(a, b, h, 0, 1.5); ok = W['ok'].get(i, None); d.line(P([(a, b), q]), fill='#1a9a1a' if ok else '#ff0000' if ok is False else '#0000ff', width=3)
        for g in garages(H[i]): d.line(P([turn(g[0], g[1], g[2], -g[3] / 2, .1), turn(g[0], g[1], g[2], g[3] / 2, .1)]), fill='#ff30ff', width=3)
    im.save(out)
if __name__ == '__main__':
    x, y, r = map(float, sys.argv[1:4]); draw(x, y, r, sys.argv[4], pickle.load(open(f'{D}/out/cache/ways{"_test" if len(sys.argv) > 5 else ""}.pkl', 'rb')))
