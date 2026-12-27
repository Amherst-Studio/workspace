"""Colonial with compound front gables and twin carriage doors. Town photograph west, other openings designed around survey planes."""
from mesh import Mesh


NAME = 'south_15357'
IDS = ['toa-15357']


def build(b, lod, m, pieces):
    h = Mesh()
    finish, siding, shingles, leaf, accent = 'clapboard', '#e6d7b7', '#796f66', '#eee6d8', '#453337'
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

        block((a+b)/2, b-a, -2.35, base+2.35, -.14, .14, '#908879', 'concrete')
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

    # West wall set back behind the open porch.
    wall('W',-4.35,-2.15,9.29,6.95,[(.95,1.82,1.26,2.19,'door'),
         (-.95,2.24,.98,1.56,'sash'),(3.35,2.25,1.11,1.55,'sash'),
         (7.32,2.21,1.85,1.64,'shutter')]+[(y,5.07,w,1.55,'shutter')
         for y,w in [(-.94,.91),(1.02,1.21),(3.32,.92),(7.33,1.87)]],1.78)
    wall('N',9.29,-4.35,5.7,6.95,[(x,z,1.13,1.42,'sash') for x in (-2.55,2.61) for z in (2.29,5.14)])
    wall('E',5.7,3.12,9.29,6.95,[(y,z,1.31,1.51,'sash') for y in (4.78,7.7) for z in (2.24,5.07)])
    gable('y',-2.28,9.31,-4.35,5.7,7.08,11.19)
    gable('x',-4.38,.56,-2.12,4.37,7.09,10.38)
    h.box(-4.54,-4.39,.76,1.57,7.79,9.08,'wood',trim)
    h.box(-4.56,-4.54,.84,1.49,7.88,8.99,'glass',glass)
    h.box(-4.61,-4.56,1.13,1.2,7.89,8.99,'wood',trim)
    # Shallow bow at the north bay.
    h.box(-4.98,-4.35,6.03,8.58,-1.2,4.08,finish,siding)
    for y in (6.19,6.97,7.75):
        h.box(-5.01,-4.98,y,y+.69,2.09,3.86,'glass',glass)
        h.box(-5.06,-5.01,y,y+.69,2.96,3.02,'wood',trim)
    h.box(-5.15,-4.33,5.9,8.71,4.08,4.38,'roof_asphalt',shingles)
    # Pediment and square columns over the open porch.
    h.box(-6.36,-4.35,-2.13,4.83,-1.2,1.8,'concrete','#aba28e')
    for y in (-1.91,-.34,2.19,4.63):
        h.box(-6.21,-6.03,y-.09,y+.09,1.87,4.41,'paint',trim)
        for z in (1.8,4.26):
            h.box(-6.28,-5.96,y-.16,y+.16,z,z+.14,'wood',trim)
    h.box(-6.48,-4.32,-2.18,4.95,4.41,4.56,'wood',trim)
    awning=Mesh()
    awning.extrude([(-6.55,4.57),(-4.3,5.11),(-4.3,4.57)],-4.98,2.2,'roof_asphalt',shingles)
    h.add(awning,yaw=-1.57079632679)
    gable('x',-6.43,-4.35,-.41,2.29,4.77,5.43,.15)
    for i in range(3):
        h.box(-6.68-i*.32,-6.36-i*.32,-.19,2.1,-1.2,1.65-i*.15,'stone','#aba293')
    # Garage ridge ties into the lower southern main pitch.
    wall('W',-6.38,-9.12,-2.15,4.58,[(y,1.18,2.82,2.42,'garage') for y in (-7.33,-3.94)],1.16)
    wall('S',-9.12,-6.38,4.74,6.09,[(x,2.24,1.34,1.23,'sash') for x in (-3.83,.21,3)]+[(.5,4.44,1,1.2,'sash')])
    wall('N',-2.15,-6.38,-4.35,4.58)
    gable('x',-6.4,.7,-9.12,-2.15,4.73,8.48)
    gable('y',-9.14,-2.15,-4.28,5.47,6.17,10.54)
    h.box(-6.46,-6.41,-6.16,-5.11,5.15,6.78,'glass',glass)
    for y in (-6.59,-4.99):
        h.box(-6.53,-6.41,y,y+.31,5.09,6.84,'wood',accent)
    for z in (5.09,5.95,6.78):
        h.box(-6.54,-6.46,-6.24,-5.02,z,z+.073,'paint',trim)
    h.box(-6.53,-6.46,-5.67,-5.59,5.16,6.78,'paint',trim)
    wall('E',4.74,-9.12,-2.28,6.33,[(-5.59,4.14,1.66,1.52,'sash'),(-7.39,2.06,1.21,1.35,'sash')])
    gable('x',1,4.78,-8.36,-2.78,6.31,9.06)
    # Rear dining projection and long run of stairs to the lower lawn.
    wall('E',7.39,-2.28,3.12,6.91,[(.39,1.72,1.96,2.23,'door'),(.39,5,2.09,1.56,'sash')])
    for side,y,x in [('N',3.12,5.7),('S',-2.28,4.74)]:
        wall(side,y,x,7.39,6.91,[((x+7.39)/2,z,.96,1.53,'sash') for z in (2.2,5.08)],.34)
    gable('x',2.22,7.41,-2.28,3.12,7.06,9.45)
    h.box(7.39,9.45,-1.72,2.74,1.45,1.7,'wood','#a28464')
    for x in (7.64,8.45,9.29):
        for y in (-1.58,2.58):
            h.box(x-.08,x+.08,y-.08,y+.08,-2.25,2.67,'wood',trim)
    for y in (-1.58,2.58):
        h.box(7.39,9.46,y-.09,y+.09,2.67,2.76,'wood',trim)
    for j in range(17):
        h.box(9.45+j*.229,9.679+j*.229,.16,1.21,1.33-j*.19,1.68-j*.19,'wood','#aa8768')
    for y in (.15,1.23):
        for j in (0,8,16):
            h.box(9.47+j*.229,9.55+j*.229,y-.04,y+.04,1.59-j*.19,2.6-j*.19,'wood',trim)
        h.tube((9.47,y,2.61),(13.27,y,-.54),.052,slot='wood',color=trim)
    for y1,y2 in [(-1.58,.15),(1.23,2.58)]:
        h.box(9.28,9.42,y1,y2,2.64,2.74,'wood',trim)
    m.add(h, yaw=0.017)
