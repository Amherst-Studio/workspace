"""Procedural grey leather for the 2004-07 Highlander. One position per tile.

Sample pixel centres (i+.5)/N, left to right in u and bottom to top in v
(rear to front for horizontal surfaces). Flip rows for top-origin images.
_MM gives approximate unwrapped width and length in millimetres. Bake normals
from (-dh/dx, -dh/dy, 1) using those dimensions, with +y along increasing v.
Albedo is sRGB, smoothness is linear. Tiles include panel edges and do not
repeat. Use 1024 px for stitching and filter the baked maps for smaller LODs.

Cut lines, perforation pitch and wear are artistic estimates for light grey
Limited leather, not measured patterns. Vary seed between adjacent seats.
"""
import numpy as np
from scipy.ndimage import map_coordinates

_MM = {
    'front_back': (510, 490), 'front_base': (515, 485),
    'middle_back': (430, 460), 'middle_base': (430, 465),
    'third_back': (495, 445), 'third_base': (495, 420),
    'head': (255, 155), 'arm': (198, 300),
}


def _fade(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def _bell(t):
    return np.exp(-t*t)


def leather(u, v, kind, seed=7):
    """Return (sRGB RGB, relief in mm, smoothness) as float32 arrays."""
    if kind not in _MM:
        raise ValueError('unknown leather panel: ' + str(kind))
    u, v = np.asarray(u, np.float32), np.asarray(v, np.float32)
    if u.shape != v.shape:
        raise ValueError('u and v must have the same shape')
    width, length = _MM[kind]
    x, y = u*width, v*length
    rng = np.random.default_rng([seed, list(_MM).index(kind)])
    pixel = max(width, length) / max(1, int(np.sqrt(u.size)))
    blur = .45*pixel

    def noise(scale):
        # Fixed physical lattice, independent of the requested bake resolution.
        shape = (int(length/scale)+6, int(width/scale)+6)
        field = rng.standard_normal(shape, dtype=np.float32)
        coords = [y.ravel()/scale+2, x.ravel()/scale+2]
        return map_coordinates(field, coords, order=3).reshape(u.shape)

    def line(d, radius):
        # Approximate pixel integration for narrow features.
        r = np.hypot(np.float32(radius), np.float32(blur))
        return (radius/r)*_bell(d/r)

    cloud = noise(58)
    mottling = noise(14)
    pores = noise(1.35)
    tooth = noise(.62)
    # Connected valleys around softly rounded, irregular islands of hide.
    grain = .31 - _bell((pores+.24*tooth)*3.1)
    grain += .26*tooth + .12*noise(2.6)
    grain *= min(1., .55/pixel)
    scallop = .25*mottling + .09*noise(5)
    X = x - width*.5
    seat = kind not in ('head', 'arm')
    back = kind.endswith('_back')
    if seat:
        # Front buckets have stronger waist shaping than the rear benches.
        curve = {'front': .048, 'middle': .023, 'third': .018}[kind.split('_')[0]]
        half = width*(.30 - curve*_bell((v-.37)/.32) + .015*v)
        side = half - np.abs(X) + scallop
        bow = (X/width)**2
        lower = y - length*((.19 if back else .13) + .21*bow) + scallop
        upper = length*((.79 if back else .84) - .16*bow) - y + scallop
        end = np.minimum(lower, upper)
        inset = np.minimum(side, end)
        bolster = _fade(.5-side/9)
        insert = _fade(.5+inset/6)
    else:
        # Rounded end panels on the head restraint and a perimeter welt
        # on the console lid. Both use plain hide.
        side = width*.365 - np.abs(X) - 8*(2*v-1)**4 + scallop
        bolster = _fade(.5-side/7)
        insert = 0.

    wear = _fade(.50+.18*cloud+.09*mottling)
    tone = 2.55*cloud + 1.25*mottling + 4.6*grain
    tone += 2.1*insert - (7.0-1.9*wear)*bolster
    height = .045*cloud + .024*mottling + (.056-.013*bolster)*grain
    gloss = .425 + .038*bolster + .035*wear - .032*insert + .024*grain
    gloss += .009*mottling

    def seam(d, along, mask=1., parallel=True):
        # d > 0 is the insert side. Two lips roll into a compressed join.
        nonlocal height, tone, gloss
        gap = line(d, .80)
        roll = line(d+2.5, 2.1) + .68*line(d-2.25, 1.85)
        trough = line(d, 4.6)
        height += mask*(.45*roll - .49*trough - .68*gap)
        tone += mask*(3.6*roll - 12*trough - 44*gap)
        gloss -= mask*(.065*trough + .09*gap)
        for offset in ((3.6, 7.0) if parallel else (3.6,)):
            phase = (along/4.25 + .035*mottling) % 1
            across = d+offset+.12*(phase-.5)
            needle = line(across,.62)*line((phase-.5)*4.25,.51)
            thread = line(across,.31)*_fade((np.abs(phase-.5)-.045)/.16)
            bed = line(across,.76)
            height += mask*(.22*thread-.16*needle-.06*bed)
            tone += mask*(32*thread-36*needle-6*bed)
            gloss -= mask*(.08*thread+.06*needle)

    if seat:
        # Mild puckering where the cover is drawn down to the foam.
        pull = line(side, 13)*(.5+.22*mottling)
        height -= pull*.42
        tone -= pull*4
        seam(side, y)
        seam(end, x, _fade(side/3), parallel=False)
        # Staggered perforations with unpunched seam allowances.
        pitch = 5.2
        row = np.floor(y/4.5+.5)
        dx = (x+pitch*.5*(row % 2)+.15*cloud) % pitch - pitch*.5
        dy = y-4.5*row+.13*mottling
        radius = np.hypot(dx,dy)
        mask = _fade((inset-10)/2)
        hole = mask*line(radius,.65)
        rim = mask*line(radius-.86,.34)
        height += .043*rim - .39*hole
        tone += 3*rim - 55*hole
        gloss -= .14*hole
    elif kind == 'head':
        seam(side, y, parallel=False)
    else:
        # Rounded rectangle signed distance, with stitching toward centre.
        a, b = np.abs(X)-width*.5+31, np.abs(y-length*.5)-length*.5+31
        outline = np.hypot(np.maximum(a,0),np.maximum(b,0)) + np.minimum(np.maximum(a,b),0)
        # Arc length on the stitch line keeps stitches evenly spaced on bends.
        radius = 17-3.6
        arc = radius*np.arctan2(np.maximum(b,0),np.maximum(a,0))
        quarter = (width+length)*.5-62+radius*np.pi/2
        along = length*.5-31 + np.minimum(b,0) + arc - np.minimum(a,0)
        along = np.where(X<0, 2*quarter-along, along)
        along = np.where(y<length*.5, 4*quarter-along, along)
        along *= round(4*quarter/4.25)*4.25/(4*quarter)
        side = 17-outline-scallop
        seam(-side, along, parallel=False)

    # Short tension folds running in from joins, strongest on the cushion.
    for sign in (-1,1):
        inward = width*.30 - sign*X
        if kind == 'arm':
            inward += width*.12
        for j in range(5 if seat else 2):
            t = rng.uniform(.12,.88)
            span = rng.uniform(.08,.22)*width
            slope = rng.uniform(-.56,.56)
            dist = y-t*length - slope*inward - .002*inward**2 + .6*mottling
            taper = _bell((inward-rng.uniform(-22,14))/span)
            # Put each fold on just one piece of leather.
            panel = -side if seat and j < 3 else side
            taper *= _fade((panel-2)/7)
            if seat and j >= 3:
                taper *= _fade((end-2)/7)
            strength = (.65 if back else 1.) if seat else .38
            fold = taper*strength*(line(dist,1.5)-.44*line(dist-3,2.8))
            height -= .30*fold
            tone -= 10.5*fold
            gloss -= .012*fold

    # Subtle edge occlusion where the cover turns under the foam.
    edge = np.minimum(np.minimum(x,width-x),np.minimum(y,length-y))
    tone -= 8*line(edge,7)
    tone -= np.median(tone)
    if seat:
        # Soft contact shadow at the join of backrest and cushion.
        tone -= (17 if back else 22)*line(y,46)
    rgb = np.array([136,135,132],np.float32) + tone[...,None]
    rgb[...,0] += .52*cloud
    rgb[...,2] -= .45*cloud
    return (np.clip(rgb/255,0,1).astype(np.float32), height.astype(np.float32),
            np.clip(gloss,0,1).astype(np.float32))
