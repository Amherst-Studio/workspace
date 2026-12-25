"""Small real parts drawn into the near shell of ordinary houses only (HOUSES.md): garage doors for now. The far shell
gets colours, never triangles, from here. `F` is any wall frame with pt(u, z, o) -> (x, y, z): u metres along the wall,
z up, o proud of it (walls.Wall, raised_ranch.Front)."""
from period import shade

GLASS = '#26313a'


def quad(m, F, u0, u1, z0, z1, o, slot, col):
    if u1 - u0 > .005 and z1 - z0 > .005:
        m.poly([F.pt(u0, z0, o), F.pt(u1, z0, o), F.pt(u1, z1, o), F.pt(u0, z1, o)], slot, col)


def bar(m, F, u0, u1, z0, z1, o0, o1, slot, col, sides='lrtb'):
    """A board standing from o0 to o1 off the wall; sides: which of left, right, top, bottom are seen."""
    P = F.pt
    quad(m, F, u0, u1, z0, z1, o1, slot, col)
    if 'l' in sides:
        m.poly([P(u0, z0, o0), P(u0, z0, o1), P(u0, z1, o1), P(u0, z1, o0)], slot, col)
    if 'r' in sides:
        m.poly([P(u1, z0, o1), P(u1, z0, o0), P(u1, z1, o0), P(u1, z1, o1)], slot, col)
    if 't' in sides:
        m.poly([P(u0, z1, o1), P(u1, z1, o1), P(u1, z1, o0), P(u0, z1, o0)], slot, col)
    if 'b' in sides:
        m.poly([P(u0, z0, o0), P(u1, z0, o0), P(u1, z0, o1), P(u0, z0, o1)], slot, col)


def garage_door(m, F, a, b, z0, z1, o, look, casing=True):
    """What stands on the flat door a..b, z0..z1 that lies `o` proud of the wall: the casing with some depth, the
    joints of the four sections, their panels, and a row of lites in the top section of some."""
    col, kind = look['color'], look['kind']
    dark, soft = shade(col, .62), shade(col, .9)
    H, two = z1 - z0, b - a > 3.4
    if casing:
        bar(m, F, a - .1, a, z0, z1 + .11, 0, .055, 'paint', 'trim', 'lr')
        bar(m, F, b, b + .1, z0, z1 + .11, 0, .055, 'paint', 'trim', 'lr')
        bar(m, F, a, b, z1, z1 + .11, 0, .055, 'paint', 'trim', 'b')
    n = 8 if two else 4
    rows = [z0 + H * j / 4 for j in range(5)]
    lites = look['lites']
    if kind in ('raised', 'flush'):
        for z in rows[1:4]:
            quad(m, F, a + .01, b - .01, z - .008, z + .008, o + .006, 'paint', dark)
    if kind == 'raised':
        k = n // 2                                           # long panels: two to a single door, four to a double one
        for j in range(3 if lites else 4):
            for i in range(k):
                u0, u1 = a + (b - a) * i / k + .09, a + (b - a) * (i + 1) / k - .09
                quad(m, F, u0, u1, rows[j] + .09, rows[j + 1] - .09, o + .006, 'paint', soft)
    if kind in ('boards', 'carriage'):
        k = n + 2 if kind == 'boards' else n // 2
        for i in range(1, k):
            u = a + (b - a) * i / k
            quad(m, F, u - .007, u + .007, z0 + .02, z1 - .02, o + .006, 'paint', dark)
        if kind == 'carriage':
            for z in (rows[3] - .05, z0 + .08):
                quad(m, F, a + .01, b - .01, z - .045, z + .045, o + .012, 'paint', soft)
    if lites:
        for i in range(n):
            u0, u1 = a + (b - a) * i / n + .07, a + (b - a) * (i + 1) / n - .07
            quad(m, F, u0, u1, rows[3] + .13, z1 - .1, o + .012, 'glass', GLASS)
