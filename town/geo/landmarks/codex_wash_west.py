"""Big Y Express Car Wash in Hadley. Single-record model.

MEASURED  Survey ring, center and front from the supplied record. USGS 3DEP
MA_Western_1_B24, tile 18TXM697689, shallow deck fall, steep eaves, stack
clusters and sparse end returns. Model heights are relative to local grade.
FOUND  https://www.bigy.com/page/big-y-express/car-wash confirms the shop.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery shows a
dark T with a red perimeter, an eastern feeder and one western runout.
INFERRED  One westbound tunnel. Open dimensions, lane axis and equipment
clearances are proposals. Leave continuous terrain below the driver's path.
MADE UP  All elevations LOOKS UNPROVEN. Window pattern, painted block, trim,
door leaves, lettering layout, machinery and fittings are original estimates.
"""
from math import atan2, cos, sin, hypot, pi

import numpy as np
from mesh import Mesh
from letters import sign

NAME = 'hadley_big_y_wash_west'
IDS = ['ma-109205_899483']
ANGLE = atan2(7.72, 32.97)
C, S = cos(ANGLE), sin(ANGLE)
# u runs along the road towards the station. Positive v faces the road.
AXES = np.array([[C, -S], [S, C]])
LANE, HALF = 1.80, 1.74
HEAD = {0: 2.78, 2: 2.70}
FOOT = -1.20
PAPER, CREAM, SHADOW = '#edece3', '#d7d6ce', '#a9a898'
BLUE, NAVY, RED = '#204982', '#163764', '#b82639'
ROOF, APRON, HEM = '#777e7c', '#cc9589', '#a34238'
ALLOY, SOOT, GLASS = '#b4bbba', '#282e34', '#3c545d'
CURB, HAZARD = '#94938a', '#e2ad24'
VENTS = [(-8.72, -1.31, 6.00, .255), (4.16, -2.19, 5.63, .224),
         (-8.10, -3.58, 5.38, .148)]


def outline(b):
    if b['id'] != IDS[0] or b.get('protected') or b.get('holes'):
        raise ValueError('Requires the unprotected wash record alone')
    r = np.array(b['ring']) @ AXES
    limits = [(17.104,-2.834), (17.098,5.517), (-16.764,5.517), (-16.758,-2.177),
              (-8.593,-2.178), (-8.591,-8.002), (5.420,-7.996), (5.418,-2.830)]
    if r.shape != (8,2) or not np.allclose(r, limits, atol=.006, rtol=0):
        raise ValueError('Survey changed. Recheck the portal stations.')
    return r


def station(r, i, v=LANE):
    a, b = r[i], r[i+1]
    return a[0] + (b[0]-a[0]) * (v-a[1]) / (b[1]-a[1])


def map_xy(origin, u, v):
    return [origin[0] + u*C - v*S, origin[1] - u*S - v*C]


def solids(meta):
    """Optional pack.arcade_solids result. Two map polygons exclude the bay."""
    if meta.get('style') != NAME:
        raise ValueError('Unexpected landmark style')
    r = outline(meta)
    def ends(v):
        return [(station(r, i, v), v) for i in (0, 2)]
    e, w = ends(LANE+HALF)
    north = [e, r[1], r[2], w]
    e, w = ends(LANE-HALF)
    south = [r[0], e, w, *r[3:]]
    return [(False, np.array([map_xy(meta['origin'], *p) for p in side]))
            for side in (south, north)]


def deck(u, v):
    return 4.019 + .00076*u + .03124*v


def roof(m, r, far):
    # Corresponding corners on the inner curb and outer drip follow the T.
    # Each panel is mitred, with the high edge and low edge level all round.
    delta = np.array([(1,-1), (1,1), (-1,1), (-1,-1),
                      (-1,-1), (-1,-1), (1,-1), (1,-1)])
    outer, inner = r + .42*delta, r - .53*delta
    high, low = 4.195, 3.055
    # A single planar membrane includes the service wing.
    m.poly([(*p, deck(*p)) for p in inner], 'roof_membrane', ROOF)
    for i in range(len(r)):
        j = (i+1) % len(r)
        a, b, d, e = outer[i], outer[j], inner[i], inner[j]
        m.poly([(*a, low), (*b, low), (*e, high), (*d, high)], 'metal_panel', APRON)
        m.poly([(*e, deck(*e)), (*d, deck(*d)), (*d, high), (*e, high)],
               'metal_panel', HEM)
        for z0, z1, col in [(2.91, 2.965, PAPER), (2.965, low, HEM)]:
            m.poly([(*a,z0), (*b,z0), (*b,z1), (*a,z1)], 'metal_panel', col)
        m.poly([(*b,2.91), (*a,2.91), (*r[i],2.91), (*r[j],2.91)], 'paint', SHADOW)
        if not far:
            # Shallow ribs on the lacquered mansard. Clip the rib ends
            # to the short edge at each hip and run perpendicular to it.
            tangent = (b-a)/np.linalg.norm(b-a)
            run = min(np.dot(e-a,tangent),np.linalg.norm(b-a))
            start = max(0,np.dot(d-a,tangent))
            count = max(2,round((run-start)/.55))
            inward = np.array((-tangent[1],tangent[0]))
            span = np.dot(d-a,inward)
            for k in range(count):
                p = a+tangent*(start+(k+.5)*(run-start)/count)
                q = p+inward*span
                m.tube((*p,low),(*q,high),.016,n=4,slot='metal_panel',color='#aa6257')
            # Small folded top return inside the seam, following the mitres.
            g, h = d-.063*delta[i], e-.063*delta[j]
            m.poly([(*d,high), (*e,high), (*h,high+.012), (*g,high+.012)],
                   'metal_panel', '#c98374')
            m.poly([(*h,high-.045), (*g,high-.045), (*g,high+.012), (*h,high+.012)],
                   'metal_panel', HEM)
    for u, v, z, rad in VENTS:
        z0 = deck(u,v)
        if not far:
            # The short third riser straddles the high curb.
            base = 4.19 if rad < .16 else z0
            m.tube((u,v,z0-.05),(u,v,base+.105),rad+.147,rad+.04,
                   n=14,slot='roof_membrane',color='#565f63')
            for h in (base+.24,z-.19):
                m.tube((u,v,h),(u,v,h+.055),rad+.025,n=14,slot='metal',color=SOOT)
        m.tube((u,v,z0-.06), (u,v,z), rad, n=8 if far else 14, slot='metal', color=ALLOY, caps=False)
        m.tube((u,v,z-.012), (u,v,z+.092), rad*1.21, n=8 if far else 14,
               slot='paint', color=PAPER)


def face(f, a, b, z0, z1, col, slot='paint', y=0):
    """x along a counterclockwise wall, y positive into the building."""
    if b > a and z1 > z0:
        f.poly([(a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1)],slot,col)


def panel(f, a, b, z0, z1, y0, y1, col, slot='metal_panel', skip='b'):
    f.box(a,b,y0,y1,z0,z1,slot,col,skip)


def bays(i, L):
    # Hole description is (left, right, sill, head, function).
    if i == 1:
        return [(x-1.52,x+1.52,.78,2.52,'window')
                for x in (4.05,8.48,L-8.48,L-4.05)]
    if i == 0:
        return [(.62,1.76,.055,2.185,'staff')]
    if i == 5:
        return [(2.05,3.15,.115,2.245,'service'), (8.55,10.50,1.48,2.40,'window')]
    if i == 3:
        return [(3.65,5.42,1.21,2.38,'window')]
    if i == 7:
        return [(5.14,7.56,.92,2.47,'window')]
    return []


def opening(f, a, b, z, h, kind, far):
    door = kind != 'window'
    depth = .195 if door else .145
    for x, side in ((a,'l'),(b,'r')):
        l, r = (x-.075,x) if side == 'l' else (x,x+.075)
        panel(f,l,r,z,h,-.04,depth,ALLOY,skip='bdu')
    for l, r, col in [(h,h+.082,PAPER), (z-.062,z,CURB)]:
        panel(f,a-.08,b+.08,l,r,-.08,depth,col,'concrete' if l < h else 'metal_panel')
    if door:
        panel(f,a,b,z,h,depth-.046,depth,BLUE if kind=='staff' else SHADOW,skip='lrdu')
        if not far:
            hardware(f,a,b,z,h,kind=='staff')
    else:
        face(f,a,b,z,h,GLASS if b-a>2 else '#495963','glass',depth)
        if not far:
            panel(f,a,b,h-.394,h-.347,depth-.097,depth-.079,PAPER,skip='')
            for x in (a+.036,b-.036):
                panel(f,x-.036,x+.036,z,h,depth-.071,depth,ALLOY,skip='bud')
            for z0,col in ((z,PAPER),(h-.061,ALLOY)):
                panel(f,a+.072,b-.072,z0,z0+.061,depth-.075,depth,col)
            count = 4 if b-a > 2.7 else 3
            for j in range(1,count):
                x = a+(b-a)*j/count
                panel(f,x-.024,x+.024,z,h,depth-.078,depth,ALLOY,skip='bud')


def lamp(f, x, z):
    panel(f,x-.153,x+.153,z,z+.235,-.143,0,SOOT)
    panel(f,x-.129,x+.129,z+.022,z+.172,-.159,-.14,'#fff0ca','lit_glass')
    panel(f,x-.182,x+.182,z+.174,z+.227,-.196,-.137,NAVY)


def grille(f, x, z, w, h, depth=0):
    panel(f,x-w/2,x+w/2,z,z+h,depth-.048,depth,SOOT)
    for dz in np.arange(.062,h-.012,.075):
        panel(f,x-w/2+.022,x+w/2-.022,z+dz-.032,z+dz,
              depth-.091,depth-.047,ALLOY)


def hardware(f, a, b, z, h, staff):
    mid = (a+b)*.5
    y = .149
    # Boot plate, three hinges, pull, top rail and hydraulic closer.
    panel(f,a+.025,b-.025,z+.034,z+.248,y-.009,y,ALLOY,'metal')
    for dz in (.34,1.05,1.78):
        panel(f,a+.008,a+.044,z+dz,z+dz+.135,y-.023,y,ALLOY,'metal')
    x = b-.121
    panel(f,x-.053,x+.053,z+.84,z+1.13,y-.014,y,SOOT)
    for t in (.90,1.07):
        f.tube((x,y-.012,z+t),(x,y-.107,z+t),.018,n=8,slot='metal',color=ALLOY)
    f.tube((x,y-.109,z+.877),(x,y-.109,z+1.091),.021,n=10,slot='metal',color=PAPER)
    panel(f,a+.061,a+.33,h-.142,h-.056,y-.06,y,ALLOY)
    f.tube((a+.21,y-.067,h-.061),(mid,y-.121,h+.025),.014,n=6,slot='metal',color=SOOT)
    panel(f,a-.06,b+.06,z-.024,z+.014,-.103,.14,ALLOY,'metal','b')
    panel(f,a-.077,b+.077,-.28,z-.026,-.094,0,CURB,'concrete','bd')
    if staff:
        panel(f,mid-.371,mid+.371,z+1.015,h-.208,y-.022,y,ALLOY)
        face(f,mid-.333,mid+.333,z+1.063,h-.244,'#273b4e','glass',y-.031)
        panel(f,mid-.335,mid+.335,z+1.583,z+1.62,y-.055,y-.026,ALLOY)
        panel(f,a-.077,b+.077,h+.14,h+.465,-.055,0,NAVY)
        sign(f,'STAFF',mid,-.055,h+.217,.16,depth=.012,color=PAPER)
    else:
        grille(f,mid,z+.37,.57,.345,y)
        lamp(f,mid,h+.21)


def headline(f, text, x, y, z, height, depth, color, far):
    # Preserve the actual type at LOD1 by dropping only the extrusion sides.
    letters = Mesh()
    sign(letters, text, x, y, z, height, depth=depth, color=color, lod=0)
    if far:
        letters.f = [face for face in letters.f if len(face[0]) == 3]
    f.add(letters)


def ends(f, x, w, i, far):
    entry = i == 0
    # The cabinet mounts across the eave. Graphic is independent of
    # operator artwork. No posted height or clearance claim on the facade.
    panel(f,x-2.16,x+2.16,3.012,3.64,-.48,-.11,NAVY,skip='')
    headline(f,'CAR WASH',x,-.48,3.14,.37,.028,PAPER,far)
    for side in (-1,1):
        p = x + side*(w+.237)
        # Wall-mounted guards, completely outside the moving envelope.
        panel(f,p-.105,p+.105,-.25,1.075,-.18,0,HAZARD,skip='bd')
        if far:
            continue
        for z in (.715,.903):
            panel(f,p-.106,p+.106,z,z+.074,-.195,-.178,SOOT)
        panel(f,p-.12,p+.12,1.075,1.126,-.202,0,HAZARD)
        panel(f,p-.112,p+.112,-.18,.218,-.21,-.175,'#726856','metal')
        # Photoelectric switch and conduit on both jambs.
        j = x + side*(w+.047)
        panel(f,j-.029,j+.029,.39,.53,-.109,-.045,SOOT)
        f.tube((j,-.06,.531),(j,-.06,2.656),.014,n=6,slot='metal',color=ALLOY)
    # Left of the entry and right of the exit are the south service cheeks.
    sx = x-w-.47 if entry else x+w+.51
    if not far:
        panel(f,sx-.159,sx+.159,1.32,2.27,-.143,0,SOOT)
        for z,col in [(1.553,'#58c695' if entry else '#234747'),
                      (2.032,'#742e35' if entry else '#d74b44')]:
            f.tube((sx,-.139,z),(sx,-.174,z),.109,n=12,slot='metal',color=ALLOY)
            f.tube((sx,-.17,z),(sx,-.20,z),.085,.074,n=12,slot='lit_glass',color=col)
            panel(f,sx-.14,sx+.14,z+.115,z+.154,-.279,-.142,SOOT)
        lamp(f,sx,2.476)
    # Plain direction board on the opposite cheek.
    cx = x + (w+.96)*(1 if entry else -1)
    panel(f,cx-.571,cx+.571,1.196,2.088,-.067,0,PAPER)
    panel(f,cx-.548,cx+.548,1.23,2.055,-.081,-.066,BLUE if entry else RED)
    if not far:
        sign(f,'ENTER' if entry else 'EXIT',cx,-.081,1.722,.202,depth=.017,color=PAPER)
        # Graphics point down at the lane or bar entry from the exit.
        if entry:
            arrow = [(-.174,1.62),(-.234,1.342),(.065,1.353),(-.015,1.436),
                     (.201,1.57),(.128,1.658),(-.098,1.525)]
            f.poly([(cx+t,-.094,z) for t,z in arrow],'paint',PAPER)
        else:
            face(f,cx-.32,cx+.32,1.40,1.518,PAPER,y=-.094)
        lamp(f,cx,2.415)


def service(f, i, L):
    # Services are fixed to the walls. Keep the entire drive free of pads.
    if i in (3,4,5,7):
        for x in ([.35,L-.35] if i==5 else [.38]):
            panel(f,x-.055,x+.055,.19,2.905,-.122,-.012,ALLOY,skip='u')
            for h in (.34,1.94,2.68):
                panel(f,x-.07,x+.07,h,h+.054,-.149,0,SHADOW)
            panel(f,x-.075,x+.075,.117,.257,-.196,0,SOOT)
    if i == 5:
        for x in (5.62,6.14):
            panel(f,x-.195,x+.195,.824,1.56,-.168,0,'#888e8a')
            f.tube((x,-.167,1.31),(x,-.267,1.31),.139,n=12,slot='metal',color=ALLOY)
            f.tube((x,-.262,1.31),(x,-.277,1.31),.106,n=12,slot='glass',color=GLASS)
            for z,h in ((.179,.84),(1.54,2.902)):
                f.tube((x,-.081,z),(x,-.081,h),.041,n=7,slot='metal',color=ALLOY)
            panel(f,x-.078,x+.078,2.306,2.369,-.145,0,SOOT)
        grille(f,12.09,1.354,1.203,.981)
    if i == 4:
        grille(f,2.35,1.65,1.48,.801)
    if i == 6:
        grille(f,2.77,1.44,.936,.82)
    if i == 7:
        lamp(f,3.35,2.332)
        # Hose coil and brass taps on a dark bracket.
        panel(f,1.68,2.22,.74,1.69,-.077,0,SOOT)
        for x in (1.77,2.12):
            f.tube((x,-.072,1.53),(x,-.224,1.53),.042,n=8,slot='metal',color=HAZARD)
        for j in range(2):
            pts = [(1.947+.253*cos(t),-.107-.048*j,1.025+.342*sin(t))
                   for t in np.linspace(0,2*pi,17)]
            for p,q in zip(pts,pts[1:]):
                f.tube(p,q,.023,n=6,slot='paint',color=BLUE,caps=False)
    if i == 3:
        lamp(f,6.65,2.16)
    if i == 1:
        # Six clusters in the scan flank a long blank central strip. Keep
        # landscaping out of the building. Use that cadence for the light bays.
        for x in (1.86,6.31,10.71,L-10.71,L-6.31,L-1.86):
            panel(f,x-.145,x+.145,.188,2.91,-.126,0,'#cac9bf', 'block', 'bu')
            panel(f,x-.179,x+.179,.195,.694,-.157,-.114,NAVY)
            panel(f,x-.179,x+.179,2.645,2.895,-.157,-.114,PAPER)
            fixture = Mesh()
            lamp(fixture,0,2.168)
            f.add(fixture,(x,-.126,0))
        for z, col in ((.914,NAVY),(2.658,RED)):
            panel(f,L/2-4.81,L/2+4.81,z,z+.034,-.15,-.123,col)


def apparatus(m):
    # Raised rails flank the path. Do not skin over, flatten or replace ground.
    for s in (-1,1):
        y = LANE+s*2.03
        m.box(-15.93,16.28,y-.111,y+.111,-.35,.195,'concrete',CURB,'d')
        m.box(-15.86,16.22,y-.106,y+.106,.195,.245,'paint',HAZARD,'d')
        for u in (-13.4,-8.4,2.3,9.1,14.65):
            v = LANE+s*2.28
            m.box(u-.094,u+.094,v-.084,v+.084,-.175,3.19,'metal',ALLOY,'du')
            m.box(u-.145,u+.145,v-.135,v+.135,.208,.693,'paint',BLUE)
            for z in (.821,1.469,2.09,2.51):
                m.tube((u,v,z),(u,v-s*.256,z+.052),.038,.066,n=6,slot='metal',color=ALLOY)
        # Parked vertical brushes outside the open path, alternating cloth.
        for x in (-3.13,6.42):
            v = LANE + 2.222*s
            m.tube((x,v,.12),(x,v,3.17),.08,n=8,slot='metal',color=SOOT)
            for j in range(9):
                mat = ('#264865','#417798','#5992ac','#356284')[j%4]
                z = .29+.249*j
                m.tube((x,v,z),(x,v,z+.224),.336,.302,n=12,slot='paint',color=mat)
    for x in (-13.4,-8.4,2.3,9.1,14.65):
        m.box(x-.16,x+.16,LANE-2.41,LANE+2.41,2.885,3.202,'metal_panel',BLUE,'u')
        m.box(x-.17,x+.17,LANE-1.78,LANE+1.78,2.841,2.89,'lit_glass','#d3eeff','u')
    for x in (-11.1,-5.6,-.32,4.53,11.8):
        m.box(x-.109,x+.109,LANE-1.92,LANE+1.92,3.10,3.20,'lit_glass',PAPER,'u')


def elevation(m, r, i, far):
    a, b = r[i], r[(i+1)%8]
    dx, dy = b-a
    L = hypot(dx,dy)
    f = Mesh()
    cuts = bays(i,L)
    if i in HEAD:
        x = (LANE-a[1])*L/dy
        w = HALF*L/abs(dy)
        cuts.append((x-w,x+w,FOOT,HEAD[i],'through'))
    # Split the wall and plinth exactly at all rough openings, in both LODs.
    cursor = 0.
    for l, right, z, h, kind in sorted(cuts)+[(L,L,FOOT,2.91,None)]:
        for x0,x1,bottom,top in ((cursor,l,FOOT,2.91),(l,right,FOOT,z),(l,right,h,2.91)):
            for za,zb,co,slot in [(FOOT,.18,CURB,'concrete'),(.18,.60,NAVY,'block'),
                                  (.60,.665,RED,'paint'),(.665,2.91,CREAM,'block')]:
                face(f,x0,x1,max(za,bottom),min(zb,top),co,slot)
        if kind == 'through':
            for jamb in (l,right):
                panel(f,jamb-.09 if jamb==l else jamb,jamb if jamb==l else jamb+.09,
                      FOOT,h,-.046,.30,BLUE,skip='du')
            panel(f,l-.09,right+.09,h,h+.106,-.046,.30,BLUE,skip='')
        elif kind:
            opening(f,l,right,z,h,kind,far)
        cursor = right

    if i == 1:
        x = L/2
        panel(f,x-4.88,x+4.88,.88,2.73,-.126,0,PAPER)
        headline(f,'BIG Y EXPRESS',x,-.126,2.10,.425,.038,RED,far)
        headline(f,'CAR WASH',x,-.126,1.08,.805,.044,NAVY,far)
    if i in HEAD:
        ends(f,x,w,i,far)
    if not far:
        service(f,i,L)
    m.add(f, (*a,0), atan2(dy,dx))


def tunnel(m, r):
    west, east = station(r,2), station(r,0)
    for side in (-1,1):
        v = LANE + side*2.53
        y = LANE + side*HALF
        for end, i in ((west,2),(east,0)):
            x = end + (.29 if i==2 else -.29)
            m.box(x-.034,x+.034,y,v,FOOT,3.20,'block',SHADOW,'ud')
        m.box(west+.29,east-.29,v,v+.12*side,FOOT,3.2,'block',CREAM,'ud')
    m.box(west+.29,east-.29,LANE-2.53,LANE+2.53,3.20,3.27,'metal_panel',SHADOW,'u')
    for end, i in ((west,2),(east,0)):
        x = end + (.29 if i==2 else -.29)
        m.box(x-.03,x+.03,LANE-HALF,LANE+HALF,HEAD[i]+.01,3.20,'metal_panel',ALLOY,'u')


def build(b, lod, m, pieces):
    r = outline(b)
    f = Mesh()
    roof(f,r,lod)
    for i in range(len(r)):
        elevation(f,r,i,lod)
    tunnel(f,r)
    if not lod:
        apparatus(f)
    m.add(f,yaw=ANGLE)
