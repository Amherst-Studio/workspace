"""Wood-shingle Cape. West facade and chimney from winter card, long back dormer from lidar. Designed side and rear lights."""
from mesh import Mesh


NAME = 'south_15293'
IDS = ['toa-15293']


def build(b, lod, m, pieces):
    h = Mesh()
    finish, siding, shingles, leaf, accent = 'wall_shingle', '#795b48', '#76665c', '#7c9c9e', '#263b32'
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
            block(x, w, z, height, (0 if lod else -.145), (0 if lod else .06), leaf if door else trim if garage else glass,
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

    wall('W',-5.72,-2.12,10.29,3.07,[(4.17,.75,1.07,2.1,'door')]+
         [(y,1.26,.88,1.37,'shutter') for y in (-.31,2.05,6.35,8.72)],.72)
    wall('N',10.29,-5.72,3.49,3.07,[(-3.6,1.31,1.11,1.36,'sash'),(1.32,1.24,1.23,1.41,'sash')])
    wall('S',-2.12,-5.72,3.49,3.07,[(-4.78,1.38,.81,1.15,'sash')])
    gable('y',-2.14,10.31,-5.72,3.49,3.23,6.29)
    # Rear shed roof cut back from both rakes.
    wall('E',3.49,-2.12,10.29,5.47,[(y,3.9,1.46,1.24,'sash') for y in (.25,4.28,8.12)]
         +[(7.36,1.26,2.14,1.29,'sash')])
    dormer=Mesh()
    dormer.extrude([(-1.09,6.17),(3.45,3.15),(3.45,5.49)],-9.61,1.42,finish,siding)
    dormer.extrude([(-1.1,6.17),(3.76,5.44),(3.76,5.64),(-1.1,6.31)],-9.75,1.53,'roof_asphalt',shingles)
    h.add(dormer,yaw=-1.57079632679)
    for x in (-2.45,.09):
        h.box(x-.53,x+.53,10.32,10.39,3.47,4.69,'paint',trim)
        h.box(x-.44,x+.44,10.39,10.42,3.56,4.6,'glass',glass)
        h.box(x-.45,x+.45,10.42,10.44,4.03,4.09,'paint',trim)
    h.box(-2.58,-1.84,4.55,5.18,5.05,7.23,'brick','#914f39')
    h.box(-2.62,-1.8,4.51,5.22,7.23,7.35,'brick','#764032')
    for i in range(3):
        h.box(-6.12-.32*i,-5.72-.32*i,3.36,4.99,-1,.73-i*.14,'stone','#a39788')
    for y in (3.36,4.99):
        for x,z in [(-5.99,.72),(-6.66,.43)]:
            h.box(x-.04,x+.04,y-.04,y+.04,z,z+.86,'metal',trim)
        h.tube((-5.81,y,1.68),(-6.75,y,1.25),.043,slot='metal',color=trim)
    # Mudroom and double garage on a lower parallel ridge.
    wall('W',-3.67,-12,-2.12,3.11,[(-8.43,.64,5.28,2.17,'garage'),(-3.89,.7,1.48,2.06,'door')],.61)
    wall('S',-12,-3.67,3.49,3.11,[(-.25,1.57,1.59,1.03,'sash')])
    wall('E',3.49,-12,-2.12,3.11,[(-9,1.64,1.31,.94,'sash'),(-5.96,1.64,1.31,.94,'sash')])
    gable('y',-12.02,-2.12,-3.67,3.49,3.27,5.61)
    # Glazed garden porch
    wall('E',7.5,-1.48,4.55,2.97,[(1.48,1.13,5.11,1.48,'sash')])
    for side,y in [('N',4.55),('S',-1.48)]:
        wall(side,y,3.49,7.5,2.97,[(5.59,1.13,3.17,1.48,'sash')],.34)
    gable('x',3.49,7.52,-1.48,4.55,3.11,4.31)
    h.box(-4.22,-3.67,-4.88,-2.92,-1.2,.67,'stone','#a3927d')
    m.add(h, yaw=0.19)
