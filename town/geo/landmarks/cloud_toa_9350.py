"""Amity Place south pair. East fronts on town cards 6335 and 3738.
Measured two longitudinal ridges, transverse pediment and wrap porch.
Inferred west openings, porch framing and grade transitions.
"""
from math import pi
from mesh import Mesh

NAME = 'Amity Place porch pair'
IDS = ['toa-9350']
WHITE = '#fffefa'
TRIM = '#e9e9e5'
SHUTTER = '#362d3b'
SLATE = '#403f42'


def build(b,lod,m,pieces):
    a = Mesh()
    # x follows the frontage northward, y points west.
    def house(x0,x1,y,w,h,pitch,foot=-.65,cross=False,pediment=None):
        g = Mesh()
        e = h-pitch*w
        g.extrude([(y-w,foot),(y+w,foot),(y+w,e),(y,h),(y-w,e)],x0,x1,'clapboard',WHITE)
        for side in (-1,1):
            v = y+side*(w+.21)
            z = e-.21*pitch
            # Return the east eave into the projecting pediment on both sides.
            spans = [(x0-.16,x1+.16)]
            if pediment and side == -1:
                left,right = pediment
                spans = [(x0-.16,left),(right,x1+.16)]
                g.extrude([(y-w,e),(y,h),(y,h+.13),(y-w,e+.13)],
                          left,right,'roof_asphalt',SLATE)
            for l,r in spans:
                g.extrude([(v,z),(y,h),(y,h+.13),(v,z+.13)],l,r,'roof_asphalt',SLATE)
                g.box(l-.02,r+.02,v-.055,v+.055,z-.105,z+.07,'paint',TRIM)
            for x in [x0-.19,x1+.17]:
                g.extrude([(v,z-.045),(y,h-.045),(y,h+.14),(v,z+.14)],x,x+.016,'paint',TRIM)
        a.add(g,yaw=pi/2 if cross else 0)

    house(-11.68,1.32,-.42,4.90,9.24,.52)
    house(1.32,16.37,.79,3.79,7.13,.55,-1.47,pediment=(5.38,11.10))
    house(-3.15,6.72,-8.24,2.86,7.04,.54,-.48,True)
    a.box(-2.81,.51,4.45,5.4,-.44,3.39,'clapboard',WHITE)
    a.box(-2.96,.69,4.41,5.55,3.39,3.56,'roof_membrane',SLATE)
    for x,y,z,t in [(-6.04,-.43,8.71,10.75),(5.97,.59,6.37,8.12)]:
        a.box(x-.38,x+.38,y-.4,y+.4,z,t,'brick','#c6c2b7')
        a.box(x-.45,x+.45,y-.475,y+.475,t,t+.14,'concrete','#a9a298')

    def sash(x,y,z,rot=0,door=False,shutters=True,h=1.45):
        f = Mesh()
        if door:
            f.box(-.56,.56,-.063,.032,0,2.25,'wood','#c7c6b8')
            f.box(-.39,.39,-.087,-.051,1.03,2.06,'glass','#324145')
            if not lod:
                for u in (-.39,.39):
                    f.box(u-.03,u+.03,-.132,-.06,.19,.86,'paint',TRIM)
                f.box(.4,.465,-.17,-.06,.89,1.01,'metal','#b6a367')
                f.box(-.91,-.74,-.16,.007,1.59,1.96,'metal',SHUTTER)
                f.box(-.88,-.77,-.183,-.14,1.63,1.92,'lit_glass','#ffebca')
        else:
            f.box(-.43,.43,-.05,.024,0,h,'glass','#435155')
            if shutters:
                for side in (-1,1):
                    u=side*.71
                    f.box(u-.19,u+.19,-.102,.007,-.014,h+.024,'wood',SHUTTER)
                    if not lod:
                        for j in range(9):
                            f.box(u-.164,u+.164,-.124,-.094,.08+j*h/9,.106+j*h/9,'wood','#343438')
        if not lod:
            k = .58 if door else .45
            height = 2.25 if door else h
            for side in (-k,k):
                f.box(side-.043,side+.043,-.154,.013,-.026,height+.051,'wood',TRIM)
            for t in (0,height):
                f.box(-k-.095,k+.095,-.19,.048,t-.04,t+.043,'paint',TRIM)
            if not door:
                for u in (-.142,.142):
                    f.box(u-.012,u+.012,-.084,-.037,0,h,'paint',WHITE)
                for t in (.25,.5,.75):
                    f.box(-.43,.43,-.097,-.03,t*h-.018,t*h+.018,'wood',TRIM)
        a.add(f,(x,y,z),rot)

    for x in (-10.35,-8.1,-5.19,-2.51,-.31):
        sash(x,-5.32,4.67,h=1.43)
        sash(x,-5.32,.74 if x==-5.19 else 1.47,door=x==-5.19)
    for x in (2.66,5.03,7.19,9.31,12.13,14.81):
        if 5.38 < x < 11.1:
            # Card 3738: two tall sashes flanked by four shutters, with
            # only a sliver of white siding between the inner shutters.
            sash(8.24+(-.97 if x<8.24 else .97),-3.15,3.68,h=1.76)
        else:
            sash(x,-3,3.76,h=1.12)
        sash(x,-3.15 if 5.38<x<11.1 else -3,.47 if x==12.13 else 1.09,door=x==12.13,h=1.37)
    for x,y,z in [(-9,4.48,1.42),(-5.31,4.48,1.42),(-1.17,5.4,1.42),
                  (3.1,4.58,.84),(6.77,6.72,.92),(9.25,6.72,.92),(13.53,4.58,.71)]:
        sash(x,y,z,pi,shutters=False)
        sash(x,4.48 if x<0 else y,z+(3.12 if x<0 else 2.42),pi,shutters=False,h=1.32)
    for x,yaw,z in [(-11.68,-pi/2,1.42),(16.37,pi/2,.59)]:
        for y in (-1.68,1.92):
            sash(x,y,z,yaw)
            sash(x,y,z+2.84,yaw,shutters=False,h=1.28)
        sash(x,.36,6.71 if x<0 else 5.27,yaw,shutters=False,h=1.05)

    # A light horizontal cornice separates the tall pair from the vent.
    a.box(5.46,11.02,-3.36,-3.12,5.54,5.63,'paint',TRIM)

    def porch(l,r,back,front,deck,e,posts,door,steps,drop,north=False):
        a.box(l,r,front,back,-1.14,deck,'wood','#aba9a1',skip='f' if north else '')
        a.extrude([(front-.15,e),(back,e+.53),(back,e+.65),(front-.15,e+.12)],
                  l-.16,r+.16,'roof_asphalt',SLATE)
        a.box(l-.19,r+.19,front-.21,front-.06,e-.18,e+.035,'paint',TRIM)
        for u in posts:
            a.box(u-.087,u+.087,front+.025,front+.199,deck-.08,e+.14,'wood',TRIM)
            if not lod:
                for z in [deck+.05,e-.22]:
                    a.box(u-.139,u+.139,front-.012,front+.247,z,z+.141,'paint',WHITE)
                for sign in (-1,1):
                    a.tube((u,front+.1,e-.54),(u+.36*sign,front+.1,e-.09),.05,n=6,color=TRIM)
        for j in range(steps):
            y = front-.305*j
            z = deck-(j+1)*drop
            a.box(door-.91,door+.91,y-.305,y,-1.03,z,'wood','#bcb9ac',
                  skip='f' if north else '')
            if north:
                # The visible riser is pale paint, the tread is weathered wood.
                a.poly([(door-.91,y-.305,-1.03),(door+.91,y-.305,-1.03),
                        (door+.91,y-.305,z),(door-.91,y-.305,z)],'paint',WHITE)
        if north:
            for x,X,c in [(l,door-.91,'#aba9a1'),(door-.91,door+.91,WHITE),
                          (door+.91,r,'#aba9a1')]:
                a.poly([(x,front,-1.14),(X,front,-1.14),(X,front,deck),(x,front,deck)],
                       'paint' if c==WHITE else 'wood',c)
        for u in (door-.925,door+.925):
            y = front-.305*steps
            a.box(u-.06,u+.06,y-.06,y+.06,-1.06,deck-steps*drop+.97,'paint',TRIM)
            a.tube((u,y,deck-steps*drop+.91),(u,front+.12,deck+.91),.051,n=6,color=TRIM)
        for x0,x1 in zip(posts,posts[1:]):
            if x0<=door<=x1:continue
            a.box(x0,x1,front+.06,front+.16,deck+.79,deck+.88,'paint',TRIM)
            if not lod:
                for j in range(1,16):
                    u=x0+(x1-x0)*j/16
                    a.box(u-.02,u+.02,front+.088,front+.135,deck,deck+.81,'wood',TRIM)

    porch(-11.65,-3.1,-5.27,-7.52,.73,3.78,[-11.51,-9.04,-6.12,-4.26,-3.25],-5.19,4,.168)
    # Walk at the stair toe is -0.602 / -0.651 / -0.687 across its width.
    # Keep the pad above the uphill edge. Its short apron takes the crossfall.
    pad = -.597
    porch(9.83,15.22,-2.98,-5.13,.46,3.25,[9.98,11.2,13.06,15.1],
          12.13,6,(.46-pad)/7,north=True)
    concrete = '#a6a49b'
    a.box(11.22,13.04,-7.31,-6.96,-.87,pad,'concrete',concrete,skip='f')
    # Triangulate the transition to the three measured walk elevations.
    walk = [(11.22,-.602),(12.13,-.651),(13.04,-.687)]
    for (x,z),(X,Z) in zip(walk,walk[1:]):
        l,r = (x,-8.21,z),(X,-8.21,Z)
        u,v = (x,-7.31,pad),(X,-7.31,pad)
        a.poly([l,r,v],'concrete',concrete)
        a.poly([l,v,u],'concrete',concrete)
        a.poly([(x,-8.21,-.87),(X,-8.21,-.87),r,l],'concrete',concrete)
    for x,z in (walk[0],walk[-1]):
        side = [(x,-8.21,-.87),(x,-7.31,-.87),(x,-7.31,pad),(x,-8.21,z)]
        a.poly(side if x>12 else side[::-1],'concrete',concrete)
    a.poly([(11.22,-7.31,-.87),(13.04,-7.31,-.87),(13.04,-8.21,-.87),
            (11.22,-8.21,-.87)],'concrete',concrete)
    # South and west returns of the veranda.
    a.box(-13.89,-11.68,-5.22,6.7,-.76,.713,'wood','#aaa49a')
    a.box(-11.68,-7.34,4.48,6.7,-.79,.71,'wood','#aaa49a')
    for l,r,y,Y in [(-13.97,-11.66,-5.31,6.83),(-11.66,-7.21,4.48,6.83)]:
        a.box(l,r,y,Y,3.86,4.02,'roof_asphalt',SLATE)
        for u in (l+.18,r-.18):
            for v in (y+.16,Y-.16):
                a.box(u-.08,u+.08,v-.08,v+.08,.68,3.92,'wood',TRIM)
    for v in (-2.6,.24,3.03):
        a.box(-13.8,-13.64,v-.075,v+.075,.65,3.96,'wood',TRIM)
    # Chamfer between the southern colonnade and the east steps.
    corner = [(-13.89,-5.22),(-13.29,-6.5),(-11.65,-7.52),(-11.65,-5.22)]
    for z,t,c in [(.718,1.34,'#aaa49a'),(3.98,.16,SLATE)]:
        a.poly([(*p,z) for p in corner],'wood',c)
        a.poly([(*p,z-t) for p in reversed(corner)],'wood',c)
        for u,v in zip(corner,corner[1:]+corner[:1]):
            a.poly([(*u,z-t),(*v,z-t),(*v,z),(*u,z)],'wood',c)
    a.box(-13.35,-13.17,-6.48,-6.32,.7,3.92,'wood',TRIM)
    # West deck footprint follows the surveyed return.
    deck = [(5.44,6.68),(10.6,6.67),(10.61,8.67),(3.69,8.69),(3.67,4.54),(5.44,4.54)]
    a.poly([(*p,.32) for p in deck],'wood','#9b9081')
    for u,v in zip(deck,deck[1:]+deck[:1]):
        a.poly([(*u,-.38),(*v,-.38),(*v,.32),(*u,.32)],'wood','#918476')
    for u in (3.81,7.64,10.47):
        a.box(u-.065,u+.065,8.48,8.62,-.4,1.24,'wood',WHITE)
    a.box(3.73,10.55,8.46,8.64,1.21,1.29,'wood',TRIM)
    if not lod:
        for j in range(36):
            u=3.96+.177*j
            a.box(u-.023,u+.023,8.51,8.57,.29,1.22,'wood',WHITE)
        for j in range(6):
            a.box(8.01,8.47,-3.28,-3.14,5.72+j*.074,5.76+j*.074,'metal','#82867f')
    a.box(-13.81,-13.63,-5.07,6.56,1.48,1.57,'wood',TRIM)
    if not lod:
        for j in range(63):
            v=-5.02+.184*j
            a.box(-13.74,-13.69,v-.024,v+.024,.71,1.51,'wood',WHITE)
        for u,y,h in [(-11.49,-5.37,6.66),(1.16,-5.37,6.66),(16.17,-3.05,4.92)]:
            a.box(u-.051,u+.051,y-.068,y+.068,-1.39 if u>15 else -.43,h,'metal',TRIM)
    m.add(a,yaw=pi/2+.063)
