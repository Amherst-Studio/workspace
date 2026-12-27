"""1882 duplex. Card west elevation and surveyed hips, designed return elevations."""
from mesh import Mesh


NAME = 'south_15343'
IDS = ['toa-15343']


def build(b, lod, m, pieces):
    h = Mesh()
    finish, siding, shingles, leaf, accent = 'wall_shingle', '#e4e1db', '#706961', '#453032', '#242630'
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

    # Three shuttered bays with a low porch and paired posts.
    front = [(y,z,1.05,1.75,'shutter') for y in (-3.92,-.45,3.04)
             for z in (2.16,5.24) if y != -.45 or z > 3]
    wall('W',-11.38,-5.82,5,7.62,front+[(-.45,1.46,1.24,2.36,'door')],1.42)
    for side,y,stations in [('S',-5.82,(-9.7,-6.8,-3.1)),('N',5,(-9.6,-5.9,-3.4))]:
        wall(side,y,-11.38,-1.15,7.62,[(x,z,.94,1.62,'sash') for x in stations for z in (2.2,5.25)],1.32)
    wall('E',-1.15,-5.82,5,7.62,[],1.32)
    # Hipped front block with a north gable.
    a,b,c,d=-11.72,-.84,-6.13,5.31
    p=(-6.28,-.65,9.67)
    q=(-6.28,5.31,9.67)
    A,B,C,D=[(x,y,7.74) for x,y in [(a,c),(b,c),(b,d),(a,d)]]
    for face in [(A,B,p),(B,C,q,p),(D,A,p,q)]:
        h.poly(face,'roof_asphalt',shingles)
    h.poly([C,D,q],finish,siding)
    h.box(a,b,c,d,7.56,7.74,'wood',trim,skip='u')
    for y in (-5.62,4.78):
        h.box(-11.51,-11.39,y,y+.1,.45,7.6,'metal','#99978e')
    h.box(-7,-6.3,-4.8,-4.04,7.64,9.62,'brick','#945b46')
    h.box(-7.06,-6.24,-4.86,-3.98,9.62,9.75,'stone','#afa298')
    h.box(-13.18,-11.38,-2.37,1.48,-1.2,1.45,'stone','#89827a')
    for i in range(4):
        h.box(-13.5-.31*i,-13.19-.31*i,-1.59,.69,-1.2,1.30-i*.14,'stone','#a49e92')
    for y in (-2.12,-1.82,.94,1.24):
        for z,t,r in [(1.45,1.8,.13),(1.8,4.06,.085),(4.06,4.22,.14)]:
            h.box(-12.91-r,-12.91+r,y-r,y+r,z,t,'wood',trim)
    h.box(-13.32,-11.38,-2.51,1.62,4.22,4.43,'paint',trim)
    h.extrude([(-2.56,4.43),(-.45,4.85),(1.68,4.43)],-13.36,-11.37,'roof_asphalt',shingles)
    # Ell and enclosed gallery, with service doors down the grade.
    wall('N',5,-1.15,12.66,6.16,[(x,z,.92,1.29,'sash') for x in (.5,3,7,10.9) for z in (1.19,4.1)])
    wall('S',-3.51,-1.15,12.66,6.16,[(x,4.71,.9,1.12,'sash') for x in (1,4,8.4,11)]+[(9.44,.18,3.36,2.44,'garage')],.16)
    wall('E',12.66,-3.51,5,6.16,[(-1.51,.13,1,2.2,'door'),(1.7,4.23,1.8,1.32,'sash')],.1)
    # Eastern hip slopes into the low service end.
    SW,SE,NE,NW=[(x,y,6.2) for x,y in [(-1.15,-3.76),(12.93,-3.76),(12.93,5.26),(-1.15,5.26)]]
    west,east=(-1.15,.65,7.93),(9.12,.65,7.93)
    for face in [(SW,SE,east,west),(SE,NE,east),(NE,NW,west,east)]:
        h.poly(face,'roof_asphalt',shingles)
    h.box(-1.15,12.93,-3.76,5.26,6.04,6.2,'wood',trim,skip='u')
    wall('S',-5.1,-1.14,6.37,4.12,[(2.25,1.38,1,2.2,'door'),(.32,2,1.83,1.48,'sash'),(4.63,2,2.62,1.48,'sash')],1.32)
    wall('E',6.37,-5.1,-3.51,4.12,[(-4.3,2,.91,1.4,'sash')])
    h.extrude([(-5.3,4.09),(-5.3,4.37),(-3.46,4.83),(-3.46,4.09)],-1.17,6.51,'roof_asphalt',shingles)
    h.box(1.43,3.18,-7.9,-5.1,-1.2,1.36,'wood','#9f8267')
    for i in range(3):
        h.box(3.17+.32*i,3.49+.32*i,-7.87,-6.66,-.6,1.22-i*.14,'wood','#99836f')
    wall('E',14.33,.33,3.17,4.06,[(1.75,1.8,1.99,1.44,'sash')])
    for side,y in [('S',.33),('N',3.17)]:
        wall(side,y,12.66,14.33,4.06,[(13.47,1.8,.9,1.44,'sash')])
    h.box(12.66,14.49,.21,3.32,4.06,4.47,'roof_asphalt',shingles)
    for i in range(5):
        h.box(12.66+.3*i,12.96+.3*i,-2.27,-.72,-1.2,.09-i*.17,'concrete','#a99d89')
    m.add(h, yaw=0.019)
