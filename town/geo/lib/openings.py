"""Windows, doors and garage doors for a house whose walls are already in a Mesh as vertical faces.
The faces of the given colours are merged into one outline per wall plane, holes are cut and the openings are set
into them (lod 0: frame, sill, recessed glass; lod 1: flat panes). Every opening with its trim must lie inside its
wall and clear of the others, or the build stops, so none can cross a corner, an eave or a lower roof.
walls(m, colours) lists the planes; apply() takes openings as (wall, u, width, z0, z1, kind) with u the centre in
metres from the wall's left end, seen from outside. kind: w window, s window with shutters, a small gable window,
d door, p door under a porch hood, h door under a flat hood, g garage door."""
import numpy as np
import shapely as s
from shapely.geometry import Polygon, LineString, box
from shapely.geometry.polygon import orient

GLASS, STEP = '#333d43', '#9a968d'


def _faces(m, colours):
    for k, (idx, slot, col, sm) in enumerate(m.f):
        if col not in colours:
            continue
        p = np.array([m.v[i] for i in idx], float)
        n = sum(np.cross(p[i], p[(i+1) % len(p)]) for i in range(len(p)))
        size = np.linalg.norm(n)
        if size < 1e-6 or abs(n[2]/size) > .01:
            continue
        yield k, p, n/size, col


def walls(m, colours):
    """[(normal, offset, outline in (u,z), face numbers, {colour: outline})], in a repeatable order."""
    planes = []
    for k, p, n, col in _faces(m, colours):
        d = float((p @ n).mean())
        for g in planes:
            if g[0] @ n > .9999 and abs(g[1]-d) < .02:
                break
        else:
            g = (n, d, [])
            planes.append(g)
        t = np.array([-g[0][1], g[0][0], 0.])
        g[2].append((k, col, Polygon(np.c_[p @ t, p[:, 2]]).buffer(0)))
    out = []
    for n, d, faces in planes:
        whole = s.union_all([f.buffer(.004, join_style=2) for _, _, f in faces]).buffer(-.004, join_style=2)
        for part in s.get_parts(whole):
            mine = [(k, c, f) for k, c, f in faces if part.buffer(.01).contains(f.representative_point())]
            if part.area < .4 or not mine:
                continue
            by = {c: s.union_all([f.buffer(.001, join_style=2) for _, cc, f in mine if cc == c]) for c in {c for _, c, _ in mine}}
            out.append((n, d, part, [k for k, _, _ in mine], by))
    # West-facing walls sort last: rounding noise must not decide between -180 and 180 degrees.
    turn = lambda n: round(float(np.arctan2(n[1], n[0]) % (2*np.pi)), 1) if n[0] < 0 else round(float(np.arctan2(n[1], n[0])), 1)
    out.sort(key=lambda w: (turn(w[0]), round(w[1], 1), round(w[2].bounds[0], 1)))
    return out


def describe(m, colours):
    for i, (n, d, part, _, _) in enumerate(walls(m, colours)):
        a, z0, b, z1 = part.bounds
        t = np.array([-n[1], n[0], 0.])
        p, q = n*d+t*a, n*d+t*b
        top = [_top(part, a+(b-a)*f) for f in (.02, .25, .5, .75, .98)]
        print(f'wall {i}: out ({n[0]:.2f},{n[1]:.2f}) len {b-a:.2f} from ({p[0]:.1f},{p[1]:.1f}) to ({q[0]:.1f},{q[1]:.1f}) '
              f'z {z0:.2f}..{z1:.2f} top ' + ' '.join(f'{v:.2f}' for v in top))


def _top(part, u):
    cut = part.intersection(LineString([(u, -20), (u, 40)]))
    return cut.bounds[3] if not cut.is_empty else 0


def apply(m, colours, spec, lod, slot='clapboard', trim='#ecebe4', door='#5a3a34', shutter='#2f4038', floor=.30, ground=0.):
    """Cut and fill. colours: {wall colour: slot or None for `slot`}. Returns the walls."""
    W = walls(m, colours)
    holes, used = {}, {}
    for op in spec:
        i, u, w, z0, z1, kind = op
        n, d, part, _, _ = W[i]
        left = part.bounds[0]
        a, b = left+u-w/2, left+u+w/2
        side = .44 if kind == 's' else .12
        need = box(a-side, z0 if kind in 'dphg' else z0-.14, b+side, z1+(.14 if kind != 'p' else .55))
        if kind == 'g':
            need = box(a-side, max(z0, .25), b+side, z1+.14)
        if not part.buffer(.005).contains(need):
            raise ValueError(f'opening {op} leaves its wall {tuple(round(v,2) for v in part.bounds)}')
        if any(need.intersects(o) for o in used.setdefault(i, [])):
            raise ValueError(f'opening {op} overlaps another')
        used[i].append(need)
        holes.setdefault(i, []).append((a, b, z0, z1, kind))

    # Re-emit the walls with their holes; the far model keeps them whole.
    drop = {k for w in W for k in w[3]} if not lod else set()
    m.f = [f for k, f in enumerate(m.f) if k not in drop]
    for i, (n, d, part, _, by) in enumerate(W):
        t = np.array([-n[1], n[0], 0.])

        def P(u, z, out=0.):
            q = n*(d+out)+t*u
            return (q[0], q[1], z)

        def quad(a, b, z0, z1, out, sl, col):
            m.poly([P(a, z0, out), P(b, z0, out), P(b, z1, out), P(a, z1, out)], sl, col)

        def slab(a, b, z0, z1, back, front, sl, col, skip=''):
            """A block against the wall, front face outward."""
            if not lod:
                if 'f' not in skip:
                    quad(a, b, z0, z1, front, sl, col)
                m.poly([P(a, z1, front), P(b, z1, front), P(b, z1, back), P(a, z1, back)], sl, col)
                m.poly([P(a, z0, back), P(b, z0, back), P(b, z0, front), P(a, z0, front)], sl, col)
                m.poly([P(a, z0, back), P(a, z0, front), P(a, z1, front), P(a, z1, back)], sl, col)
                m.poly([P(b, z0, front), P(b, z0, back), P(b, z1, back), P(b, z1, front)], sl, col)

        mine = holes.get(i, [])
        if not lod:
            cut = s.union_all([box(a, z0, b, z1) for a, b, z0, z1, _ in mine]) if mine else Polygon()
            for col, shape in by.items():
                # The merged outlines overlap by a hair where two colours meet.
                shape = shape.difference(cut)
                cut = s.union_all([cut, by[col].buffer(.0005, join_style=2)])
                for piece in s.get_parts(shape):
                    if piece.geom_type != 'Polygon' or piece.area < .001:
                        continue
                    for tri in s.constrained_delaunay_triangles(piece).geoms:
                        if tri.area > 1e-5:
                            m.poly([P(*c) for c in list(orient(tri).exterior.coords)[:3]], colours[col] or slot, col)
            # Corner boards on the ground-floor walls.
            a, z0, b, _ = part.bounds
            if z0 < .3 and b-a > 1.2:
                for x, y in ((a, a+.11), (b-.11, b)):
                    top = min(_top(part, x+.003), _top(part, y-.003))-.02
                    if top > 1 and not any(x < q and y > p-.1 for p, q, *_ in mine):
                        slab(x, y, .26, top, 0, .028, 'paint', trim)

        for a, b, z0, z1, kind in mine:
            c, leaf = (a+b)/2, kind in 'dphg'
            if lod:
                quad(a-.09, b+.09, z0, z1+.09, .012, 'paint', trim)
                sl, col, o = ('metal_panel', '#d9d8d2', .024) if kind == 'g' else (('wood', door, .024) if leaf else ('glass', GLASS, .024))
                quad(a, b, z0, z1, o, sl, col)
                if kind == 's':
                    for x in (a-.4, b+.1):
                        quad(x, x+.3, z0, z1, .016, 'wood', shutter)
            else:
                deep = -.14 if leaf else -.11
                # Reveals run from the wall face back to the leaf or pane; a window's foot is its sill.
                m.poly([P(a, z0, 0), P(a, z0, deep), P(a, z1, deep), P(a, z1, 0)], 'paint', trim)
                m.poly([P(b, z0, deep), P(b, z0, 0), P(b, z1, 0), P(b, z1, deep)], 'paint', trim)
                m.poly([P(a, z1, 0), P(a, z1, deep), P(b, z1, deep), P(b, z1, 0)], 'paint', trim)
                if leaf:
                    m.poly([P(a, z0, deep), P(a, z0, 0), P(b, z0, 0), P(b, z0, deep)], 'paint', trim)
                sl, col = ('metal_panel', '#d9d8d2') if kind == 'g' else (('wood', door) if leaf else ('glass', GLASS))
                quad(a, b, z0, z1, deep, sl, col)
                slab(a-.09, a, z0, z1, 0, .035, 'paint', trim)
                slab(b, b+.09, z0, z1, 0, .035, 'paint', trim)
                slab(a-.11, b+.11, z1, z1+.11, 0, .05, 'paint', trim)
            if kind == 'g':
                # Drive apron from the threshold down to the ground.
                m.poly([P(a-.1, ground-.3, .9), P(b+.1, ground-.3, .9), P(b+.1, z0, 0), P(a-.1, z0, 0)], 'concrete', STEP)
                if not lod:
                    for j in range(1, 4):
                        z = z0+(z1-z0)*j/4
                        slab(a+.05, b-.05, z-.012, z+.012, deep, deep+.012, 'paint', '#aeada8')
                    for j in range(4):
                        x = a+(b-a)*(j+.5)/4
                        quad(x-.36, x+.36, z1-.42, z1-.16, deep+.006, 'glass', GLASS)
                    slab(c-.09, c+.09, z0+.55, z0+.62, deep, deep+.05, 'metal', '#3c3a36')
                continue
            if leaf:
                if not lod:
                    quad(c-.27, c+.27, z1-.62, z1-.2, deep+.006, 'glass', GLASS)
                    slab(c-.012, c+.012, z1-.62, z1-.2, deep, deep+.02, 'wood', door)
                    for x in (a+.13, c+.04):
                        for p, q in ((z0+.18, z0+.72), (z0+.86, z1-.76)):
                            slab(x, x+(b-a)/2-.17, p, q, deep, deep+.018, 'wood', door)
                    slab(b-.14, b-.07, z0+.98, z0+1.06, deep, deep+.07, 'metal', '#b39457')
                # Landing and steps down to the ground.
                rise = z0-ground
                count = max(1, int(np.ceil(rise/.18)))
                for j in range(count):
                    top = z0-.01-j*rise/count
                    near = 0 if j == 0 else .75+(j-1)*.29
                    far = .75+j*.29
                    base = ground-.45
                    slab(a-.3, b+.3, base, top, near if j else -.14, far, 'concrete', STEP)
                    if lod:
                        m.poly([P(a-.3, top, far), P(b+.3, top, far), P(b+.3, top, near), P(a-.3, top, near)], 'concrete', STEP)
                        quad(a-.3, b+.3, ground-.45, top, far, 'concrete', STEP)
                if kind in 'ph':
                    h = z1+.2
                    reach = 1.25 if kind == 'p' else .8
                    lift = .24 if kind == 'p' else .06
                    lo, hi = a-.42, b+.42
                    top = [P(lo, h+lift, 0), P(lo, h, reach), P(hi, h, reach), P(hi, h+lift, 0)]
                    m.poly(top, 'roof_asphalt', '#55534f')
                    m.poly([(x, y, z-.1) for x, y, z in top][::-1], 'paint', trim)
                    quad(lo, hi, h-.1, h, reach, 'paint', trim)
                    m.poly([P(lo, h-.1, reach), P(lo, h, reach), P(lo, h+lift, 0), P(lo, h+lift-.1, 0)], 'paint', trim)
                    m.poly([P(hi, h-.1, reach), P(hi, h, reach), P(hi, h+lift, 0), P(hi, h+lift-.1, 0)][::-1], 'paint', trim)
                    if kind == 'p':
                        for x in (lo+.06, hi-.16):
                            slab(x, x+.1, ground-.3, h-.08, reach-.18, reach-.08, 'paint', trim)
                            if lod:
                                quad(x, x+.1, ground-.3, h-.08, reach-.08, 'paint', trim)
                    elif not lod:
                        for x in (lo+.1, hi-.16):
                            m.poly([P(x, h-.55, 0), P(x, h-.1, reach-.15), P(x, h-.1, 0)], 'paint', trim)
                            m.poly([P(x, h-.1, 0), P(x, h-.1, reach-.15), P(x, h-.55, 0)], 'paint', trim)
                if not lod:
                    slab(b+.2, b+.32, z0+1.55, z0+1.8, 0, .09, 'lit_glass', '#e8d9b8')
                continue
            if lod:
                continue
            slab(a-.13, b+.13, z0-.09, z0, deep, .085, 'paint', trim)
            frame = deep+.03
            for p, q in ((a, a+.045), (b-.045, b)):
                slab(p, q, z0, z1, deep, frame, 'paint', trim)
            for p, q in ((z0, z0+.045), (z1-.045, z1)):
                slab(a+.045, b-.045, p, q, deep, frame, 'paint', trim)
            mid = (z0+z1)/2
            if kind != 'a':
                slab(a+.045, b-.045, mid-.028, mid+.028, deep, frame+.008, 'paint', trim)
            for j in range(1, 3 if b-a > 1.25 else 2):
                x = a+(b-a)*j/(3 if b-a > 1.25 else 2)
                slab(x-.016, x+.016, z0+.045, z1-.045, deep, deep+.016, 'paint', trim)
            if kind == 's':
                for x in (a-.41, b+.11):
                    slab(x, x+.3, z0-.02, z1+.02, 0, .035, 'wood', shutter)
                    for j in range(1, 8):
                        z = z0+(z1-z0)*j/8
                        slab(x+.035, x+.265, z-.014, z+.014, .035, .05, 'wood', shutter)
    return W
