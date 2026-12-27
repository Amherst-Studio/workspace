"""Russell timber barn, west track door and weathered plank elevations."""
from math import pi
from mesh import Mesh

NAME = 'russell_track_barn'
IDS = ['ma-110430_899594']


def build(b, lod, m, pieces):
    h = Mesh()
    red, grey, iron = '#874b3b', '#827263', '#382e28'
    h.extrude([(-5.58,-.45),(5.58,-.45),(5.58,4.22),(.08,7.89),(-5.58,3.98)],
              -7.32,7.32,'board_batten',red)
    for y,z in [(-5.84,3.90),(5.84,4.14)]:
        profile = [(y,z),(.08,8.03),(.08,7.88),(y,z-.15)]
        h.extrude(profile,-7.62,7.62,'roof_seam','#926951')
        if not lod:
            for j in range(25):
                x = -7.54+j*.62
                h.extrude([(u,v+.03 if v in (z,8.03) else v+.14) for u,v in profile],x,x+.035,'metal','#785440')
    h.box(-7.64,7.64,-.03,.19,7.95,8.07,'metal','#674d41')
    for side in (-1,1):
        g = Mesh()
        box = g.box
        box(-5.59,5.59,-.07,.02,4.04,4.17,'wood',iron)
        if not lod:
            for j in range(44):
                x = -5.5+j*.25
                top = 7.78-abs(x)*.69
                box(x,x+.215,-.029,.012,-.3,top,'wood',[red,'#744437',grey,'#734338','#915043'][j%5])
                box(x+.005,x+.21,-.039,-.029,-.28,.42+.13*(j*7%9),'wood',grey)
        # From the west, left is north.
        center = -3.05 if side<0 else .7
        box(center-1.98,center+1.98,-.17,-.04,.03,2.98,'board_batten','#71392b')
        if not lod:
            for j in range(16):
                u = center-1.945+j*.245
                box(u,u+.215,-.182,-.17,.055,2.96,'wood',[red,'#784435','#935746','#714839'][j%4])
        box(-5.42,4.25,-.24,-.05,3,3.12,'metal',iron)
        for x in (center-1.91,center,center+1.91):
            box(x-.05,x+.05,-.21,-.182,.04,3.06,'wood',grey)
            if not lod:
                box(x-.04,x+.04,-.25,-.2,1,1.34,'metal',iron)
        x = 2.34 if side<0 else -3.6
        box(x-.5,x+.5,-.11,0,1.57,2.42,'wood','#b19b7e')
        box(x-.42,x+.42,-.12,-.1,1.66,2.34,'glass','#282827')
        box(x-.03,x+.03,-.16,-.12,1.65,2.35,'wood',grey)
        if side<0:
            box(3.73,4.81,-.09,.03,0,2.15,'wood','#51392c')
            box(3.81,4.74,-.11,-.09,.03,2.08,'board_batten','#674638',skip='b')
            box(3.91,4,-.18,-.1,.95,1.08,'metal',iron)
        h.add(g,(7.32*side,0,0),yaw=side*pi/2)
        f = Mesh()
        for j in range(58 if not lod else 8):
            x = -7.29+j*(.25 if not lod else 1.84)
            f.box(x,x+(.234 if not lod else 1.8),-.045,.014,-.35,3.87 if side<0 else 4.08,
                  'wood',[grey,'#995548','#985846','#83604b','#796757','#905041','#916250'][j%7])
            if not lod:
                f.box(x+.005,x+.23,-.055,-.045,-.32,.9+.19*(j*5%11),'wood','#998e77')
        if side<0:
            for x in (-4.8,3.5):
                f.box(x-.72,x+.72,-.12,0,2.26,2.98,'wood',grey)
                for dx in (-.32,.32):
                    f.box(x+dx-.29,x+dx+.29,-.13,-.1,2.34,2.91,'glass','#322f2a')
        h.add(f,(0,5.58*side,0),yaw=pi if side>0 else 0)
    m.add(h,yaw=.0097)
