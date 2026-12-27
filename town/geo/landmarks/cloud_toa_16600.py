"""The Heirloom Collective, Hadley. Source notes and limits in out/research/toa-16600.md.
MEASURED: street ridge, opposing cross gables, ring and grade (USGS spring 2024).
FOUND: https://www.theheirloomcollective.us/location/hadley
INFERRED: door configuration, trim and sign dimensions. MADE UP: service fittings.
"""
from math import atan2, hypot, pi
from mesh import Mesh
from letters import sign

NAME = 'cloud_toa_16600'
IDS = ['toa-16600']
BLUE, WHITE, INK = '#607186', '#ebeae8', '#18202a'
ROOF = '#505052'


def elevation(length, bays, lod, tone=BLUE):
    """Wall coordinates run left to right as seen from outside."""
    face = Mesh()
    box = face.box
    def field(a, b, bottom, top):
        if top > bottom and b > a:
            box(a, b, 0, .19, bottom, top, 'clapboard', tone, 'lrud')
    start = 0
    for centre, width, kind in bays:
        a, b = centre-width/2, centre+width/2
        sill, head = (1.02, 2.51) if kind == 'sash' else (.065, 2.21)
        if kind == 'pair':
            sill, head = -.08, 2.065
        field(start, a, 0, EAVE)
        field(a, b, 0, sill)
        field(a, b, head, EAVE)
        start = b
        door = kind != 'sash'
        frame = INK if door else WHITE
        box(a,b,.119,.155,sill,head,'metal' if kind=='service' else 'glass',
            '#758392' if kind=='service' else '#304353','lrud')
        for x in (a,b):
            box(x-.054,x+.054,-.062,.18,sill-.02,head+.05,'paint',WHITE)
        box(a,b,-.064,.17,head-.045,head+.065,'paint',WHITE)
        if kind == 'pair':
            box(a,b,-.095,.16,-.102,-.068,'metal','#acaeac')
        else:
            box(a,b,-.095,.16,sill-.031,sill+.035,'metal' if door else 'paint',WHITE)
        if lod:
            continue
        for x in (a+.075,b-.075):
            box(x-.022,x+.022,.054,.127,sill+.044,head-.06,'metal',frame)
        if not door:
            box(a,b,.058,.125,1.74,1.79,'paint',WHITE)
            box(a,b,-.055,.008,sill-.12,sill-.05,'wood',WHITE)
            continue
        for z in (sill+.03,head-.12):
            box(a+.076,b-.076,.04,.113,z,z+.086,'metal',INK)
        handles = [b-.18]
        if kind=='pair':
            for x in (centre-.035,centre+.035):
                box(x-.03,x+.03,.04,.107,sill+.051,head-.059,'metal',INK)
            handles = [centre-.11, centre+.11]
            box(a,b,.035,.102,.85,.925,'metal',INK)
            box(a+.073,b-.073,.02,.094,sill+.009,sill+.22,'metal',INK)
        for x in handles:
            box(x-.018,x+.018,-.079,-.039,.84,1.24,'metal','#b0b3b7')
            for z in (.87,1.21):
                box(x-.015,x+.015,-.042,.12,z,z+.03,'metal',INK)
            box(x-.092,x+.092,.008,.06,head-.124,head-.056,'metal','#868c90')
        for x in (a-.31,b+.31):
            box(x-.09,x+.09,-.14,0,2.39,2.65,'metal',INK)
            box(x-.069,x+.069,-.13,-.04,2.34,2.4,'lit_glass','#e0d6bd')
    field(start,length,0,EAVE)
    for x in (0,length-.18):
        box(x,x+.18,-.041,.04,.01,EAVE-.31,'wood',WHITE,'lr')
    box(0,length,-.05,.06,EAVE-.33,EAVE-.055,'paint',WHITE,'lr')
    box(0,length,-.151,.09,EAVE-.11,EAVE+.035,'paint',WHITE,'lr')
    if bays and bays[0][2] == 'pair':
        for a,b in ((0,2.88),(4.82,length)):
            box(a,b,-.016,.18,-.31,.015,'concrete','#898889','lr')
    else:
        box(0,length,-.016,.18,-.31,.015,'concrete','#898889','lr')
    cuts = [0]
    for x,w,k in bays:
        if k != 'sash':
            cuts.extend([x-w/2-.06,x+w/2+.06])
    cuts.append(length)
    for a,b in zip(cuts[::2],cuts[1::2]):
        box(a,b,-.035,.01,.012,.18,'paint',WHITE,'lr')
    return face


EAVE = 3.46


def gable(m, start, end, ridge, peak, base, depth):
    """White tympanum at the wall and two sloping asphalt leaves running inward."""
    mid = (ridge, peak)
    profile = [(start,base), mid, (end,base)]
    m.poly([(x,0,z) for x,z in reversed(profile)], 'board_batten', WHITE)
    for (a,h),(b,k) in zip(profile,profile[1:]):
        strip = Mesh()
        strip.extrude([(-a,h-.06),(-b,k-.06),(-b,k+.035),(-a,h+.035)],
                      -.15,depth,'roof_asphalt',ROOF)
        strip.extrude([(-a,h-.19),(-b,k-.19),(-b,k-.04),(-a,h-.04)],
                      -.17,.02,'wood',WHITE)
        m.add(strip,yaw=pi/2)


def porch(wall, lod):
    """Local Y points inward. The lower roof sits in front of the tall gable."""
    # Reviewer grade at the wall, -0.24 and -1 m: -0.11, -0.116, -0.16.
    # Keep the toe just under pavement and the entire slab below the sill.
    wall.extrude([(-1.06,-.32), (.21,-.32), (.21,-.08), (-.08,-.08),
                  (-1.06,-.161)], 2.62,5.08,'concrete','#adaaa2')
    # Projecting blue returns framed by white boards. Right side partly hidden.
    for x in (1.36,5.98):
        wall.box(x,x+.48,-1.02,.03,-.3,2.82,'clapboard',BLUE)
        for a in (x-.018,x+.39):
            wall.box(a,a+.108,-1.065,-.92,-.14,2.84,'wood',WHITE)
        wall.box(x-.025,x+.505,-1.08,-.9,-.18,.09,'paint',WHITE)
        if not lod:
            wall.box(x-.035,x+.515,-1.095,-.87,2.64,2.79,'wood',WHITE)

    # Sloping shed cheeks and a short cross ridge over the doors. The
    # 2024 returns rise from about 3 m at the lip to 3.6 m at the wall.
    wall.extrude([(-1.15,2.73),(.025,2.73),(.025,3.6),(-1.15,2.98)],
                 1.16,6.66,'roof_asphalt',ROOF)
    wall.box(1.14,6.68,-1.183,-1.12,2.7,3.01,'wood',WHITE)
    wall.box(1.18,6.64,-1.13,.01,2.695,2.74,'paint','#dcdad3')
    for x in (1.145,6.645):
        wall.extrude([(-1.16,2.72),(.02,2.72),(.02,3.57),(-1.16,2.96)],
                     x,x+.031,'wood',WHITE)
    hood = Mesh()
    gable(hood,2.66,5.16,3.91,3.73,2.99,1.19)
    wall.add(hood,(0,-1.12,0))
    if not lod:
        wall.box(1.1,6.72,-1.205,-1.165,2.714,2.778,'paint','#d4d2ce')
        for x in (2.72,4.98):
            wall.box(x-.095,x+.095,-.75,-.55,2.67,2.71,'lit_glass','#f2e7ce')


def build(b, lod, m, pieces):
    # Work from the northeast corner along the parking face, then into the lot.
    pts = b['ring']
    dx,dy = (pts[1][i]-pts[0][i] for i in (0,1))
    angle = atan2(dy,dx)
    hall = Mesh()
    for i,(a,c) in enumerate(zip(pts,pts[1:]+pts[:1])):
        run,rise = c[0]-a[0], c[1]-a[1]
        openings = {0:[(3.85,1.94,'pair')], 1:[(2.89,.84,'sash'),(6.93,.84,'sash')],
                    4:[(8.5,1.08,'service')]}
        wall = elevation(hypot(run,rise), openings.get(i,[]), lod,
                         ['#60728a',BLUE,'#53667a',BLUE,'#526378',BLUE][i])
        if i==0:
            gable(wall,.25,7.45,3.85,5.43,3.44,3.83)
            # White bargeboard returns and lower cornice below the cross gable.
            wall.box(.17,7.53,-.189,.01,3.22,3.46,'wood',WHITE)
            wall.box(.12,7.58,-.212,-.14,3.24,3.31,'paint','#cfcecb')
            porch(wall, lod)
            if not lod:
                for x in (3.74,3.96):
                    wall.box(x-.044,x+.044,.014,.064,.78,1.3,'metal','#474c50')
                wall.box(5.12,5.25,-.066,0,1.03,1.25,'metal',INK)
                wall.box(5.14,5.23,-.075,-.05,1.14,1.22,'glass','#778384')
            wall.box(7.24,7.44,-.044,.02,.15,3.27,'paint',WHITE)
            wall.box(12.13,16.16,-.088,.01,1.36,2.61,'metal',INK)
            if not lod:
                for text,z in [('THE HEIRLOOM',2.06),('COLLECTIVE',1.59)]:
                    sign(wall,text,14.145,-.094,z,.31,0,.025,'paint',WHITE)
                wall.box(12.24,16.05,-.103,-.08,1.44,1.464,'paint',WHITE)
                wall.box(12.24,16.05,-.103,-.08,2.51,2.534,'paint',WHITE)
        if i in (1,5):
            mid = 4.9
            wall.poly([(0,0,EAVE),(9.8,0,EAVE),(mid,0,6.01)],'board_batten',WHITE)
            if not lod:
                for j in range(10):
                    z = 4.67+j*.061
                    wall.box(mid-.14,mid+.14,-.036,0,z,z+.039,'metal','#66696b')
            if i == 1:
                # The small dark fitting just under the gable and the
                # intermediate board where the return starts.
                wall.box(9.72,9.9,-.052,.03,.16,3.18,'wood',WHITE)
                wall.box(4.8,5,-.175,0,2.95,3.19,'metal',INK)
                wall.box(4.825,4.975,-.146,-.04,2.91,2.96,'lit_glass','#ebe5ce')
        if i==2:
            gable(wall,-.03,5.65,2.84,4.89,3.45,7.63)
        if not lod and i in (3,4,5):
            wall.box(.38,.48,-.117,0,.13,3.36,'metal',WHITE)
            for z in (.42,1.93,3.03):
                wall.box(.364,.496,-.132,-.09,z,z+.05,'metal','#babbb9')
        if i==4 and not lod:
            wall.box(2,2.55,-.17,0,.88,1.62,'metal','#8c9399')
            for x in (2.11,2.27,2.43):
                wall.box(x,x+.042,-.095,0,.08,.89,'metal','#737679')
            for j in range(9):
                wall.box(11,11.84,-.052,0,1.9+j*.063,1.94+j*.063,'metal',INK)
        m.add(wall,(*a,0),atan2(rise,run))
    for a,h,c,k in [(-.12,3.43,4.89,6.02),(4.89,6.02,9.92,3.43)]:
        hall.extrude([(a,h-.09),(c,k-.09),(c,k),(a,h)],-.14,20.85,'roof_asphalt',ROOF)
        for x in (-.16,20.71):
            hall.extrude([(a,h-.22),(c,k-.22),(c,k-.07),(a,h-.07)],x,x+.16,'wood',WHITE)
    m.add(hall,(*pts[0],0),angle)
