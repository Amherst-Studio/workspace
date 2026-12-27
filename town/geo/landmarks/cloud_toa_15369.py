"""Ranch with red clapboards and glazed link from town card. Surveyed parallel ridges, designed deck elevation."""
from mesh import Mesh


NAME = 'south_15369'
IDS = ['toa-15369']


def build(b, lod, m, pieces):
    h = Mesh()
    finish, siding, shingles, leaf, accent = 'clapboard', '#883c38', '#645f5c', '#e3e2d9', '#39392e'
    trim = '#efece0'
    glass = '#344651'

    def wall(side, line, a, b, top, openings=(), base=.31):
        """Local stations run east on N/S and north on W/E."""
        panel = Mesh()
        sign = 1 if side in 'SE' else -1

        def block(x, w, z, height, depth, thick, color, slot='paint'):
            u = sign*x
            panel.box(u-w/2, u+w/2, -depth-thick, -depth, z, z+height, slot, color,
                      skip='lrudb' if lod or depth <= -.14 else 'b')

        block((a+b)/2, b-a, -1.2, base+1.2, -.14, .14, '#908879', 'concrete')
        # Form the siding between openings, retaining a deep jamb.
        cuts = {base, top}
        for x, z, w, height, kind in openings:
            cuts.update([z, z+height])
        levels = sorted(cuts)
        for lo, hi in zip(levels, levels[1:]):
            if hi-lo < .005:
                continue
            end = a
            for x, z, w, height, kind in sorted(openings):
                if z <= lo and hi <= z+height:
                    if x-w/2-end > .005:
                        block((end+x-w/2)/2, x-w/2-end, lo, hi-lo, -.16, .16, siding, finish)
                    end = x+w/2
            if b-end > .005:
                block((end+b)/2, b-end, lo, hi-lo, -.16, .16, siding, finish)
        if not lod:
            for x in (a+.064, b-.064):
                block(x, .12, base, top-base, 0, .045, trim)
        for x, z, w, height, kind in openings:
            door = kind == 'door'
            garage = kind == 'garage'
            block(x, w, z, height, (0 if lod else -.145), (0 if lod else .06), leaf if door else '#514943' if garage else glass,
                  'wood' if garage or door else 'glass')
            if lod:
                continue
            for j in (-1, 1):
                block(x+j*w/2, .096, z, height, -.1, .17, trim)
                if kind == 'shutter':
                    block(x+j*(w/2+.24), .34, z, height, .01, .055, accent)
                    for dz in (.07, height-.14):
                        block(x+j*(w/2+.24), .30, z+dz, .07, .065, .02, accent)
            block(x, w+.2, z+height-.04, .125, -.09, .19, trim)
            block(x, w+.23, z-.06, .085, -.1, .26, trim)
            if garage:
                for i in range(1, 5):
                    block(x, w-.12, z+i*height/5, .022, -.085, .018, '#827d71')
                for j in range(6):
                    block(x+(j-2.5)*w/6.4, w/7.4, z+height*.83, .23, -.084, .022, glass, 'glass')
            elif door:
                block(x, w*.63, z+.98, height-.1-1.02, -.085, .034, glass, 'glass')
                for j in (-1, 1):
                    block(x+j*w*.19, w*.29, z+.15, .68, -.085, .045, leaf)
                block(x+w*.37, .08, z+.88, .18, -.08, .115, '#ad894d', 'metal')
                block(x-w*.71, .18, z+1.63, .29, 0, .2, '#393833', 'metal')
                block(x-w*.71, .14, z+1.68, .19, .2, .02, '#ffe2a0', 'lit_glass')
            else:
                count = max(1, round(w/.91))
                for j in range(1, count):
                    block(x+w*(j/count-.5), .085, z+.04, height-.08, -.08, .12, trim)
                block(x, w, z+height*.49, .055, -.08, .105, trim)
                for j in range(count):
                    block(x+w*((j+.5)/count-.5), .026, z+.06, height-.12, -.068, .031, trim)
        h.add(panel, (0,line,0) if side in 'NS' else (line,0,0),
              dict(S=0, E=1.570796, N=3.141593, W=-1.570796)[side])

    def gable(axis, a, b, low, high, eave, peak, over=.24):
        """Ridge follows axis. Carry the roof past both rakes."""
        roof = Mesh()
        mid = (high+low)/2
        edge = eave-over*(peak-eave)/(mid-low)
        roof.extrude([(low,eave-.16), (high,eave-.16), (mid,peak-.16)],
                     a, b, finish, siding)
        for u, v, z, t in ((low-over,mid,edge,peak), (mid,high+over,peak,edge)):
            roof.extrude([(u,z-.17),(v,t-.17),(v,t-.04),(u,z-.04)],
                         a-over, b+over, 'paint', trim)
            roof.extrude([(u,z-.04),(v,t-.04),(v,t),(u,z)],
                         a-over-.02, b+over+.02, 'roof_asphalt', shingles)
        if axis == 'y':
            h.add(roof, (low+high,0,0), 1.57079632679)
        else:
            h.add(roof)

    # The front photo has two wide paired lights and a recessed white entry.
    wall('W',-5.33,-10.35,-1.64,3.57,[(-8.16,1.97,2.24,1.13,'sash'),
         (-2.94,1.29,1.47,2.04,'door')],1.23)
    wall('W',-3.9,-1.64,3.85,3.56,[(.2,1.89,2.4,1.34,'sash'),
         (2.77,1.34,1.47,1.95,'door')],1.22)
    wall('N',-1.64,-5.33,-3.9,3.55,base=.32)
    wall('S',-10.35,-5.33,5,3.57,[(-2.78,1.93,1.41,1.13,'sash'),(2.39,1.84,1.72,1.2,'sash')])
    wall('E',5,-10.35,3.85,3.57,[(y,z,w,1.19,'sash') for y,z,w in
         [(-8.64,1.89,1.19),(-5.8,1.89,1.19),(-2.58,2.1,.94),(1.24,1.72,2.56)]])
    wall('N',3.85,3.47,5,3.57,base=.33)
    gable('y',-10.37,3.85,-4.49,5.36,3.54,5.95)
    # Shallow extension of the west pitch over the entry.
    h.box(-5.61,-4.29,-10.6,-1.47,3.44,3.62,'wood',trim)
    h.box(-5.68,-4.29,-10.65,-1.42,3.62,3.72,'roof_asphalt',shingles)
    h.box(-5.31,-4.39,-10.33,-10.18,3.38,3.55,'wood',trim)
    for i in range(3):
        h.box(-5.7-.34*i,-5.33-.34*i,-4.18,-1.82,-1.2,1.26-.14*i,'concrete','#9c9588')
        h.box(-4.25-.34*i,-3.9-.34*i,1.73,3.78,-1.2,1.31-.13*i,'stone','#a79e92')
    # Garage sits two feet below the living-room floor.
    wall('W',-3.9,3.85,12.4,3.39,[(8.7,.87,5.32,2.23,'garage')],.84)
    wall('N',12.4,-3.9,3.47,3.39,[(-.43,1.94,1.86,.86,'sash')])
    wall('E',3.47,3.85,12.4,3.39,[(5.72,.54,1,2.11,'door'),(10.2,1.7,1.67,1.01,'sash')])
    gable('y',3.84,12.4,-3.9,3.47,3.54,5.47)
    h.box(-.9,-.27,.13,.95,5.24,6.67,'brick','#8c5542')
    h.box(-.96,-.21,.07,1.01,6.67,6.8,'stone','#99887a')
    h.box(3.47,5.53,3.88,8.42,.29,.52,'wood','#997459')
    for y in (4.05,5.48,6.91,8.26):
        h.box(5.33,5.46,y,y+.12,-1.2,1.49,'wood',trim)
    h.box(5.3,5.49,4,8.4,1.49,1.58,'wood',trim)
    for j in range(6):
        h.box(4.2,5.53,8.42+j*.28,8.7+j*.28,-1.2,.36-j*.18,'wood','#977456')
    # White rake across the shallow entry gable.
    h.extrude([(-4.27,3.65),(-2.94,4.27),(-1.61,3.65)],-5.78,-4.11,'wood',trim)
    h.extrude([(-4.39,3.68),(-2.94,4.39),(-1.49,3.68),(-1.49,3.6),(-2.94,4.31),(-4.39,3.6)],
              -5.84,-4.08,'roof_asphalt',shingles)
    m.add(h, yaw=-0.039)
