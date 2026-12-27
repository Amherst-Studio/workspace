"""Aluminum Cape. Surveyed west shed dormer and south garage, entry at mapped east stair. Fenestration designed."""
from mesh import Mesh


NAME = 'south_15356'
IDS = ['toa-15356']


def build(b, lod, m, pieces):
    h = Mesh()
    finish, siding, shingles, leaf, accent = 'clapboard', '#e3e2d6', '#afa99c', '#356056', '#305453'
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

    wall('E',5.29,-2.96,8.12,3.01,[(2.52,.46,1.03,2.13,'door')]+
         [(y,1.02,1.03,1.39,'shutter') for y in (-1.7,.27,4.78,6.83)],.43)
    wall('W',-4,-2.96,8.12,5.37,[(y,z,w,1.12,'sash') for y,z,w in
         [(-.21,1.4,1.57),(3.36,1.31,2.2),(6.71,1.29,1),(-.68,3.92,1.82),(2.92,3.92,1.11),(6.22,3.92,1.84)]])
    for side,y in [('N',8.12),('S',-2.96)]:
        lower = [(-2.02,1.16,1.51,1.3,'sash')] if side=='N' else []
        wall(side,y,-4,5.29,3.01,lower+[(3.6,1.16,1.15,1.29,'sash')])
        # Steep street pitch meets the long dormer above the west wall.
        cap = Mesh()
        cap.extrude([(-3.99,3.01),(-3.99,5.37),(.68,6.81),(5.29,3.01)],
                    -y-.015,-y+.015,finish,siding)
        h.add(cap,yaw=-1.57079632679)
        if side=='N':
            for x in (-1.63,1.46):
                h.box(x-.58,x+.58,8.14,8.23,3.76,5.21,'paint',trim)
                h.box(x-.48,x+.48,8.23,8.24,3.86,5.11,'glass',glass)
                h.box(x-.49,x+.49,8.24,8.27,4.42,4.48,'wood',trim)
    roof = Mesh()
    for a,b,u,v in [(-4.27,.68,5.42,6.95),(.68,5.56,6.95,2.94)]:
        roof.extrude([(a,u-.18),(b,v-.18),(b,v),(a,u)],-8.32,3.14,'paint',trim)
        roof.extrude([(a,u),(b,v),(b,v+.04),(a,u+.04)],-8.35,3.17,'roof_asphalt',shingles)
    h.add(roof,yaw=-1.57079632679)
    h.box(-.79,-.09,2.1,2.87,5.98,7.54,'brick','#965942')
    h.box(-.84,-.04,2.05,2.92,7.54,7.66,'stone','#948778')
    for i in range(3):
        h.box(5.29+.34*i,5.63+.34*i,1.68,3.35,-.9,.44-.14*i,'concrete','#a69d8a')
    # Narrow service vestibule and lower drive wing.
    wall('W',-4.94,-3.07,-1.44,2.62,[(-2.23,.36,.93,2.08,'door')])
    for side,y in [('S',-3.07),('N',-1.44)]:
        wall(side,y,-4.94,-4,2.62)
    h.box(-5.09,-3.97,-3.2,-1.31,2.60,2.83,'metal','#777571')
    wall('E',1.94,-9.36,-2.96,2.62,[(-6.93,.08,3.53,2.32,'garage'),(-4.04,.1,.94,2.07,'door')],.07)
    wall('S',-9.36,-4.93,1.94,2.62,[(-1.46,1.25,1.72,.93,'sash')])
    wall('W',-4.93,-9.36,-4.7,2.62,[(-7.52,1.31,1.11,.87,'sash')])
    wall('N',-4.7,-4.93,-4,2.62)
    wall('W',-4,-4.7,-3.07,2.61,[(-3.86,1.24,.85,.94,'sash')],.33)
    gable('y',-9.36,-2.96,-4.93,1.94,2.74,5.44)
    h.box(-5.64,-4.94,-2.89,-1.58,-.5,.26,'stone','#a39483')
    m.add(h, yaw=0.011)
