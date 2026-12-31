"""River Drive service buildings in Hadley. Exterior model for lib/landmark.py.

MEASURED
  Keep the record rings and origins. USGS 3DEP MA_Western_1_B24, spring 2024,
  in metres above the median surrounding ground. Exotic has a steep main
  gable, transverse rear gable and two lean-tos. The body shop has a shallow
  main gable, much steeper short south gable, four high clusters and a lower
  east strip. See the per-ID notes for slopes, residuals and discrepancies.
  https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/MA_Western_B24/MA_Western_1_B24/LAZ/

FOUND
  Both are service-shop parcels. MassGIS 2023 and 2025 show the workshops
  north of separate smaller buildings. No geometry is assigned to those.
  https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
  https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
  https://www.exoticautohadley.com/ shows the white gable, horizontal siding,
  textured lower piers, left glazing, two four-light overhead doors, sign,
  electrical service and gridded door in the right wing.

INFERRED
  Front edges 7 and 0 respectively. Exotic dimensions scaled from its images.
  Body-shop recesses follow sparse depth changes. The high returns are vents.
  Rear roof material and slope breaks are interpreted from ortho and scan.

MADE UP
  Exotic non-front openings and hardware, including the recessed work bay.
  Body shop LOOKS UNPROVEN on every side. Bay count, use of the small wing
  as an office, cladding, colours, fittings and generic signs are proposals.
  Both use original mesh and kit text. No source images are required.
"""
import math
import numpy as np
from mesh import Mesh
from letters import sign, width

NAME = 'codex_river_workshops'
IDS = ['ma-112337_907069', 'ma-110660_901998']
TRIM, SEAL, PANE = '#eeeae4', '#272d31', '#25323a'
ZINC, PIPE, CEMENT = '#94938d', '#606467', '#969289'
WHITE, ROCK, DOOR = '#eeeae6', '#e8e6e5', '#e2dfd9'
INK = '#174a72'
SKIN, CAP, LEAF = '#c6c4b9', '#4c5d63', '#b0b3ae'


def panel(m, a, b, z, h, d, slot, colour):
    """Wall coordinates. Negative depth comes towards the player."""
    if b > a and h > z:
        m.poly([(a,d,z), (b,d,z), (b,d,h), (a,d,h)], slot, colour)


def frame(m, a, b, z, h, y, back, w, c, bottom=True):
    for x in (a, b-w):
        m.box(x, x+w, y, back, z, h, 'paint', c, 'b')
    m.box(a+w, b-w, y, back, h-w, h, 'paint', c, 'blr')
    if bottom:
        m.box(a+w, b-w, y, back, z, z+w, 'paint', c, 'blr')


def lettering(m, words, x, y, z, cap, limit, colour, lod):
    h = min(cap, limit / width(words, 1))
    sign(m, words, x, y, z, h, depth=.012, color=colour, lod=lod)


def opening(m, hole, lod, fine):
    a, b, z, h, kind = hole
    bay = kind in ('pair', 'body', 'work')
    window = kind in ('light', 'office', 'side')
    d = .46 if kind == 'body' else (.19 if bay else .135)
    centre = (a+b)/2
    trim = CAP if kind in ('body', 'office', 'counter') else TRIM
    leaf = DOOR if kind in ('pair', 'work', 'grid') else LEAF
    if not lod:
        # Return the wall thickness into the actual hole. The four return
        # faces stop at the leaf, leaving a continuous dark reveal.
        for x, other in ((a, a-.075), (b, b+.075)):
            m.box(x, other, -.038, d, z, h, 'paint', trim, 'bldu' if x == a else 'brdu')
        m.box(a-.075, b+.075, -.04, d, h, h+.082, 'paint', trim, 'b')
        if window:
            m.box(a-.09, b+.09, -.098, d, z-.065, z, 'concrete', CEMENT, 'b')
        else:
            # A driveable bevel outside the reveal. The toe continues into
            # the foundation so the apron never shows daylight below it.
            if bay:
                m.extrude([(-.18,z-.36),(d,z-.36),(d,z),(.013,z),(-.18,z-.082)],
                          a,b,'concrete',CEMENT)
            else:
                m.box(a,b,-.085,d,z-.32,z,'concrete',CEMENT,'b')
        if fine:
            m.box(a-.097, b+.097, -.078, 0, h+.082, h+.103, 'metal', ZINC, 'bd')
    else:
        d = 0
        if bay:
            # Keep a readable shadow at distance even after collapsing the reveals.
            for x in (a, b-.063):
                panel(m,x,x+.063,z,h,-.014,'paint',PIPE)
            panel(m,a+.063,b-.063,h-.09,h,-.014,'paint',PIPE)
            panel(m,a+.063,b-.063,z,z+.049,-.014,'paint',PIPE)
    if bay:
        panel(m, a, b, z, h, d, 'metal_panel', leaf)
        double = kind == 'pair'
        if not lod:
            frame(m, a, b, z, h, d-.018, d, .035, SEAL)
            for k in range(1, 6):
                t = z + (h-z)*k/6
                m.box(a+.036, b-.036, d-.009, d, t-.008, t+.008, 'metal', '#9b9994', 'b')
            m.box(a+.042, b-.042, d-.027, d, z+.036, z+.101, 'metal', ZINC, 'b')
        # Window cassettes. Two rows on the photographed paired doors.
        cols = 2 if double else (6 if kind == 'body' else 4)
        cell = (b-a)/cols
        for row in ((3,4) if double else (3,)):
            high = z + (row+.5)*(h-z)/6
            for col in range(cols):
                x = a + (col+.5)*cell
                span = cell*(.29 if double else .39)
                hh = .208 if double else .148
                if not lod:
                    frame(m, x-span, x+span, high-hh, high+hh, d-.05, d-.002, .037, SEAL)
                panel(m, x-span, x+span, high-hh, high+hh, d-.024, 'glass',
                      '#352e2d' if double else '#35454d')
        if fine:
            m.box(centre-.16, centre+.16, d-.071, d-.018, z+.35, z+.38, 'metal', PIPE, 'b')
            for x in (a+.105,b-.105):
                m.box(x-.032, x+.032, d-.025, d, z+.2, z+.31, 'metal', ZINC, 'b')
        return

    if window:
        panel(m, a, b, z, h, d, 'glass', PANE if kind != 'office' else '#33454b')
        if not lod:
            frame(m, a, b, z, h, d-.042, d, .056, ZINC if kind == 'side' else trim)
            if kind != 'side':
                for k in range(1,3):
                    x = a + k*(b-a)/3
                    m.box(x-.022,x+.022,d-.036,d,z+.056,h-.056,'metal',trim,'bdu')
                t = z+.65*(h-z)
                m.box(a+.056,b-.056,d-.047,d,t-.024,t+.024,'paint',trim,'blr')
        return

    glazed = kind in ('entry', 'counter')
    if kind == 'entry':
        # Transom above a normal-height swinging leaf.
        panel(m,a,b,z+2.1,h,d,'glass',PANE)
        if not lod:
            frame(m,a,b,z+2.1,h,d-.042,d,.042,ZINC)
        h = z+2.1
    panel(m, a, b, z, h, d, 'glass' if glazed else 'paint', PANE if glazed else leaf)
    if kind == 'grid':
        panel(m, a+.118, b-.118, h-1.035, h-.125, d-.014, 'glass', PANE)
    if lod:
        return
    frame(m,a,b,z,h,d-.042,d,.068,ZINC if glazed else trim)
    m.box(a+.068,b-.068,d-.035,d,z+.068,z+.22,'metal',ZINC,'blr')
    if kind == 'grid':
        for k in (1,2):
            x = a+.118 + k*(b-a-.236)/3
            t = h-1.035 + k*.91/3
            m.box(x-.011,x+.011,d-.031,d,h-1.035,h-.125,'paint',TRIM,'b')
            m.box(a+.118,b-.118,d-.037,d,t-.012,t+.012,'paint',TRIM,'b')
    if fine:
        x = b-.15
        m.box(x-.043,x+.043,d-.064,d,z+.89,z+1.12,'metal',PIPE,'b')
        for t in (z+.94,z+1.26):
            m.tube((x,d-.016,t),(x,d-.134,t),.018,n=8,slot='metal',color=ZINC)
        m.tube((x,d-.134,z+.92),(x,d-.134,z+1.28),.019,n=10,slot='metal',color=TRIM)
        m.box(a+.09,a+.36,d-.078,d,h-.135,h-.048,'metal',PIPE,'b')
        m.tube((a+.14,d-.078,h-.09),(a+.41,.01,h+.023),.011,n=6,slot='metal',color=ZINC)
        for height in (.26,1.04,1.86):
            m.tube((a+.066,d-.053,z+height),(a+.066,d-.053,z+height+.114),
                   .014,n=7,slot='metal',color=PIPE)
        if glazed:
            m.box(a+.068,b-.068,d-.048,d,z+.77,z+.822,'metal',ZINC,'blr')
            if kind == 'entry':
                lettering(m,'OFFICE', centre, d-.02,z+1.54,.103,b-a-.23,TRIM,lod)


def wall(m, p, q, profile, skin, holes, lod, fine, extras=None, foot=-1.2):
    """Split at actual openings and material changes. Profile distances run
    left to right as seen from outside. Two heights at one x form a step."""
    f = Mesh()
    length = math.dist(p,q)
    top = [(0, profile[0][1]), *profile[1:-1], (length,profile[-1][1])]
    for (x0,z0),(x1,z1) in zip(top,top[1:]):
        if x1 <= x0:
            continue
        def roof(x):
            return z0 + (z1-z0)*(x-x0)/(x1-x0)
        split = {x0,x1}
        for a,b,z,h,kind in holes:
            split.update(x for x in (a,b) if x0 < x < x1)
        if z0 != z1:
            for k,_,_ in skin:
                if min(z0,z1)<k<max(z0,z1):
                    split.add(x0 + (x1-x0)*(k-z0)/(z1-z0))
        xs = sorted(split)
        for a,b in zip(xs,xs[1:]):
            gaps = [(z,h) for l,r,z,h,_ in holes if l < (a+b)/2 < r]
            assert len(gaps) <= 1 and all(h < min(roof(a),roof(b)) for _,h in gaps)
            bands = [(foot, 30)] if not gaps else [(foot,gaps[0][0]),(gaps[0][1],30)]
            for low, high in bands:
                lo = foot
                for hi, slot, colour in skin:
                    bottom = max(lo,low)
                    A, B = min(hi,high,roof(a)), min(hi,high,roof(b))
                    if max(A,B) > bottom+.0001:
                        pts = [(a,0,bottom),(b,0,bottom)]
                        if B > bottom+.0001:
                            pts.append((b,0,B))
                        if A > bottom+.0001:
                            pts.append((a,0,A))
                        f.poly(pts,slot,colour)
                    lo = hi
    for hole in holes:
        assert 0 < hole[0] < hole[1] < length
        opening(f, hole, lod, fine)
    if extras:
        extras(f, length)
    m.add(f, (*p,0), yaw=math.atan2(q[1]-p[1],q[0]-p[0]))


def slope(m, plan, plane, slot, colour, lod, fascia=TRIM, omit=()):
    """CCW roof plane, fascia and underside. Omit internal ridge edges."""
    a = [(x,y,plane(x,y)) for x,y in plan]
    b = [(x,y,z-.142) for x,y,z in a]
    m.poly(a,slot,colour)
    if not lod:
        m.poly(b[::-1],'paint',fascia)
    for i in range(len(a)):
        if i not in omit:
            j = (i+1)%len(a)
            m.poly([b[i],b[j],a[j],a[i]],'paint',fascia)


def downpipe(f,x,h):
    f.box(x-.048,x+.048,-.116,-.018,.13,h,'metal',ZINC)
    for z in (.49,h-.56):
        f.box(x-.063,x+.063,-.128,0,z,z+.041,'metal',PIPE,'b')
    f.tube((x,-.067,.19),(x,-.245,.083),.056,n=8,slot='metal',color=ZINC)


def meter(f,x,h):
    f.box(x-.155,x+.155,-.135,0,1.25,1.72,'metal',ZINC,'b')
    f.tube((x,-.13,1.51),(x,-.235,1.51),.112,n=12,slot='metal',color=PIPE)
    f.tube((x,-.23,1.51),(x,-.25,1.51),.089,n=12,slot='glass',color='#a7b5b0')
    for a,b in ((.08,1.25),(1.72,h)):
        f.tube((x,-.069,a),(x,-.069,b),.027,n=8,slot='metal',color=PIPE)
    for t in (1.94,h-.21):
        f.box(x-.073,x+.073,-.102,0,t,t+.041,'metal',ZINC,'b')


def lantern(f,x,z):
    f.box(x-.118,x+.118,-.14,0,z,z+.18,'metal',PIPE,'b')
    f.box(x-.096,x+.096,-.158,-.066,z-.082,z+.036,'lit_glass','#e9dab6','bu')
    f.box(x-.135,x+.135,-.182,0,z+.176,z+.208,'metal',SEAL,'b')


def grille(f,x,z,w):
    panel(f,x-w,x+w,z,z+.49,-.018,'metal',SEAL)
    frame(f,x-w,x+w,z,z+.49,-.062,0,.034,ZINC)
    for t in range(6):
        h = z+.056+t*.067
        f.box(x-w+.035,x+w-.035,-.058,-.018,h,h+.026,'metal',PIPE,'b')


def pipe(m,x,y,z,r):
    m.tube((x,y,z-.15),(x,y,z+.105),r*1.65,n=10,slot='metal',color=PIPE)
    m.tube((x,y,z+.09),(x,y,z+.61),r,n=10,slot='metal',color=ZINC)
    m.tube((x,y,z+.58),(x,y,z+.68),r*1.3,n=10,slot='metal',color=SEAL)
    m.tube((x,y,z+.68),(x,y,z+.75),r*1.6,.026,n=10,slot='metal',color=ZINC)


def business_sign(f, lod, fine):
    # Broad sign above the left bay, centred on the gable itself.
    x = 6.42
    f.box(x-2.27,x+2.27,-.1,0,3.84,4.65,'metal',SEAL,'b')
    panel(f,x-2.24,x+2.24,3.87,4.62,-.113,'paint',TRIM)
    lettering(f,'EXOTIC',x-1.21,-.114,4.037,.4,1.86,INK,lod)
    lettering(f,'AUTOMOTIVE',x+.975,-.114,4.365,.174,2.23,INK,lod)
    lettering(f,'SERVICE & SALES',x+.975,-.114,3.98,.177,2.32,INK,lod)
    panel(f,x-.165,x+2.12,4.248,4.282,-.127,'paint',INK)
    if fine:
        for a in (x-1.73,x+1.73):
            f.tube((a,0,4.72),(a,-.29,4.77),.019,n=8,slot='metal',color=PIPE)
            f.box(a-.084,a+.084,-.37,-.23,4.72,4.8,'metal',SEAL)
            panel(f,a-.068,a+.068,4.729,4.765,-.377,'lit_glass','#eedabe')
        for a in (x-.81,x+.81):
            f.box(a-.08,a+.08,-.034,0,5.84,6.02,'paint',TRIM,'b')
            f.tube((a,-.03,5.95),(a,-.18,5.884),.028,n=7,slot='paint',color=TRIM)


def front_detail(f, lod, fine, holes):
    business_sign(f,lod,fine)
    if not fine:
        return
    meter(f,12.43,4.12)
    # These labels occupy the panes themselves. No sticker artwork.
    labels = iter(('ALIGNMENTS','SUSPENSIONS','BRAKES','TIRES WHEELS',
                   'DIAGNOSTICS','DETAILING','ELECTRICAL','OIL CHANGE'))
    for a,b,z,h,kind in holes:
        if kind == 'pair':
            for row in (3,4):
                for col in (.25,.75):
                    lettering(f,next(labels),a+(b-a)*col,.162,z+(h-z)*(row+.5)/6-.046,
                              .092,.81,TRIM,lod)
        if kind == 'grid':
            lantern(f,a-.226,z+1.48)
    f.box(.34,.47,-.078,0,1.04,1.21,'metal',PIPE,'b')
    panel(f,.36,.45,1.095,1.15,-.088,'paint',SEAL)


def exotic_shop(m, p, lod, fine):
    # Preserve the two independent fits, including their slight skew relative
    # to the outline. The intersection moves south towards the rear.
    def north(x,y):
        return .502*x - .0236*y + 4.3004

    def south(x,y):
        return -.5039*x + .0209*y + 10.8739

    def crest(y):
        return (south(0,y)-north(0,y))/1.0059

    def main(x,y=0.):
        return min(north(x,y),south(x,y))

    peak = crest(0)
    shed = lambda x: 5.12 - .162*x
    wing = lambda y: 4.93 - .383*abs(y-13.38)
    lean = lambda x: 4.125 - .339*x
    left, right = -.22, 13.055
    front_y, rear_y = -.39, 11.57
    ridge = [(crest(y),y) for y in (front_y,rear_y)]
    slope(m, [(left,front_y),*ridge,(left,rear_y)], north,
          'roof_asphalt','#808381',lod,omit=(1,))
    slope(m, [ridge[0],(right,front_y),(right,rear_y),ridge[1]], south,
          'roof_asphalt','#808381',lod,omit=(3,))
    slope(m,[(12.82,-.25),(16.74,-.25),(16.74,6.09),(12.82,6.09)],
          lambda x,y: shed(x),'roof_asphalt','#979993',lod,omit=(3,))
    for a,b,omit in ((9.65,13.38,(2,)),(13.38,16.39,(0,))):
        slope(m,[(-8.02,a),(1.49,a),(1.49,b),(-8.02,b)],
              lambda x,y: wing(y),'metal_panel','#c0c4be',lod,omit=omit)
    slope(m,[(1.34,11.26),(4.33,11.26),(4.33,16.36),(1.34,16.36)],
          lambda x,y: lean(x),'metal_panel','#d0d0c7',lod,omit=(0,3))

    def edge(k, top, skin, holes=(), extra=None):
        if isinstance(top,(float,int)):
            top = [(0,top),(1,top)]
        wall(m, p[k],p[(k+1)%10],top,skin,holes,lod,fine,extra,foot=-.82)

    plinth = [(.153,'concrete',CEMENT)]
    front = plinth+[(3.05,'stone',ROCK),(20,'clapboard',WHITE)]
    side = plinth+[(3.04,'block','#d8d6cf'),(20,'clapboard','#dfdcd6')]
    light = plinth+[(20,'clapboard',WHITE)]
    service = [(.49,'concrete','#a5a399'),(20,'metal_panel','#d0d1c9')]
    holes = [(.61,1.61,.085,2.615,'entry'), (1.82,3.39,.18,2.615,'side'),
             (4.84,7.97,.031,3.666,'pair'), (8.49,11.62,.016,3.666,'pair'),
             (13.37,14.29,.016,2.116,'grid')]
    # Divide the unbroken survey edge at the change in roof height.
    seam = p[0] + (p[1]-p[0])*(12.829/p[1,0])
    wall(m,p[0],seam,[(0,main(0)),(peak,main(peak)),(12.829,main(12.829))],
         front,holes[:-1],lod,fine,lambda f,L: front_detail(f,lod,fine,holes),foot=-.82)
    wall(m,seam,p[1],[(0,shed(12.829)),(1,shed(16.545))],light,
         [(13.37-12.829,14.29-12.829,.016,2.116,'grid'),
          (1.83,3.32,.91,1.95,'light')],lod,fine,foot=-.82)
    edge(1,shed(16.545),light,[(1.76,3.26,.96,1.94,'side')],
         lambda f,L: downpipe(f,L-.18,2.30) if fine else None)
    edge(2,[(0,shed(16.545)),(1,shed(12.829))],light)
    # Close only the visible upper return where the low side shed abuts the hall.
    m.poly([(12.829,0,2.91),(12.829,p[3,1],2.91),(12.829,p[3,1],main(12.829,p[3,1])),
            (12.829,0,main(12.829))],'clapboard',WHITE)
    edge(3,[(0,main(12.829,p[3,1])),(1,main(12.829,p[4,1]))],side,[(1.11,3.38,1.37,2.52,'light')],
         lambda f,L: downpipe(f,L-.22,4.48) if fine else None)
    back_peak = crest(11.282)
    edge(4,[(0,main(12.829,11.282)),(12.829-back_peak,main(back_peak,11.282)),
            (1,main(4.157,11.282))],
         side,[(1.21,2.18,.157,2.257,'grid'),(4.41,6.27,1.34,2.35,'light')],
         lambda f,L: grille(f,3.3,2.47,.43) if fine else None)
    m.poly([(4.157,11.281,2.57),(0,11.281,2.57),(0,11.281,main(0,11.281)),
            (4.157,11.281,main(4.157,11.281))],'clapboard',WHITE)
    edge(5,lean(4.16),service)
    edge(6,[(0,lean(4.16)),(2.79,lean(1.37)),(2.79,wing(16.165)),(1,wing(16.165))],
         service,[(4.7,6.29,1.73,2.61,'light')],
         lambda f,L: (grille(f,8.21,2.06,.43),downpipe(f,11.61,3.65)) if fine else None)
    # End of the transverse roof above the lean-to.
    m.poly([(1.37,11.29,3.5),(1.37,16.165,3.5),(1.37,16.165,wing(16.165)),
            (1.37,13.38,wing(13.38)),(1.37,11.29,wing(11.29))],'metal_panel','#c3c5bc')
    edge(7,[(0,wing(16.165)),(2.785,wing(13.38)),(1,wing(9.823))],service,
         [(2.05,4.28,1.59,2.6,'light')])
    edge(8,wing(9.823),service,[(1.37,4.67,.391,3.323,'work'),(5.47,6.44,.362,2.462,'grid')],
         lambda f,L: (lantern(f,5.96,2.68), downpipe(f,.2,3.39)) if fine else None)
    edge(9,[(0,main(0,9.827)),(1,main(0))],side,[(1.5,3.63,1.48,2.58,'light'),(6.23,8.08,1.46,2.56,'light')],
         lambda f,L: (grille(f,4.93,2.36,.39),downpipe(f,L-.22,4.10)) if fine else None)
    m.poly([(0,11.281,3.42),(0,9.827,3.42),(0,9.827,main(0,9.827)),(0,11.281,main(0,11.281))],
           'clapboard',WHITE)
    if fine:
        for x in (left,right):
            m.tube((x,-.32,main(x,-.32)-.132),(x,11.5,main(x,11.5)-.132),
                   .077,n=8,slot='metal',color=TRIM)
        # Short leaders from eave edges back to the wall-mounted rain pipes.
        for x,y,dx in ((left,.218,.161),(right,11.06,-.164)):
            t = main(x,y)-.164
            m.tube((x,y,t),(x+dx,y,t-.076),.047,n=8,slot='metal',color=ZINC)
        m.box(16.686,16.806,-.214,6.053,2.254,2.365,'metal',TRIM)
        for y in (9.65,16.39):
            m.box(-7.92,1.32,y-.06,y+.06,wing(y)-.164,wing(y)-.051,'metal',ZINC)


def body_shop(m, p, lod, fine):
    # Measured shallow pitches. The south gable is much steeper and
    # terminates over the cutout, well short of the full depth of the shop.
    def hall(x):
        return min(4.094+.0824*x, 5.77-.0855*x)

    def office(x):
        return min(.3975*x-4.287, 13.67-.3892*x)

    def low(x,y):
        return 5.0856-.0044*x-.1177*y

    joint = 18.458
    crown = (5.77-4.094)/(.0824+.0855)
    apex = (13.67+4.287)/(.3975+.3892)
    step = 19.05
    for a,b,ridge in ((-.184,crown,1),(crown,18.59,3)):
        slope(m,[(a,-.24),(b,-.24),(b,step+.112),(a,step+.112)],
              lambda x,y: hall(x),'metal_panel','#c5c9c5',lod,TRIM,(ridge,))
    for a,b,ridge in ((18.445,apex,1),(apex,25.79,3)):
        slope(m,[(a,-.19),(b,-.19),(b,6.982),(a,6.982)],
              lambda x,y: office(x),'roof_asphalt','#858783',lod,TRIM,(ridge,))
    slope(m,[(-.149,step-.02),(18.61,step-.02),(18.61,22.84),(-.149,22.84)],
          low,'metal_panel','#bcc7c9',lod,TRIM,(0,))
    # Raised main east gable over the lean-to.
    m.poly([(joint,step,2.65),(0,step,2.79),(0,step,hall(0)),
            (crown,step,hall(crown)),(joint,step,hall(joint))],'metal_panel',SKIN)
    # Upper end of the hall visible over the adjoining short office roof.
    m.poly([(joint,0,2.97),(joint,6.809,2.97),(joint,6.809,hall(joint)),
            (joint,0,hall(joint))],'metal_panel',SKIN)

    def hall_detail(f,L):
        # Generic trade wording only. No assumed operator name or logo.
        f.box(7.11,11.79,-.087,0,3.375,4.095,'paint',CAP,'b')
        lettering(f,'AUTO BODY',9.45,-.088,3.534,.405,4.1,TRIM,lod)
        if fine:
            for x in (.66,6.74,12.15,17.89):
                lantern(f,x,3.58)
            for a,b in ((.085,.27),(18.18,18.368)):
                f.box(a,b,-.043,0,.39,3.96,'metal',TRIM,'b')
            for x in (1.05,6.42,12.33,17.72):
                f.box(x-.07,x+.07,-.139,0,.099,.953,'metal',CAP,'b')
                f.box(x-.076,x+.076,-.149,-.016,.744,.824,'paint','#d3ab63','b')
            grille(f,7.52,2.62,.354)

    def desk_detail(f,L):
        f.box(1.12,3.023,-.076,0,2.73,3.22,'paint',CAP,'b')
        lettering(f,'OFFICE',2.07,-.077,2.834,.263,1.68,TRIM,lod)
        if fine:
            lantern(f,2.09,2.44)
            grille(f,4.24,3.8,.37)
            f.box(1.28,2.87,-.326,.004,-.42,.106,'concrete',CEMENT,'bd')
            downpipe(f,L-.183,3.53)
            f.box(1.26,1.41,-.071,0,1.16,1.358,'metal',PIPE,'b')
            f.tube((1.335,-.069,1.25),(1.335,-.088,1.25),.037,n=8,slot='metal',color=TRIM)

    shop = [(.335,'concrete',CEMENT),(.9,'block','#a8a9a2'),(20,'metal_panel',SKIN)]
    end = [(.27,'concrete',CEMENT),(20,'clapboard','#d4d2c8')]
    rear = [(.129,'concrete','#93948d'),(20,'metal_panel','#bbbdb5')]
    split = p[0] + (p[1]-p[0])*(joint/p[1,0])
    wall(m,p[0],split,[(0,hall(0)),(crown,hall(crown)),(1,hall(joint))],shop,
         [(1.214,6.262,.091,3.60,'body'),(7.565,8.561,.113,2.213,'grid'),
          (8.987,11.624,1.16,2.345,'office'),(12.51,17.52,.141,3.70,'body')],
         lod,fine,hall_detail)
    wall(m,split,p[1],[(0,office(joint)),(apex-joint,office(apex)),(1,office(p[1,0]))],
         end,[(1.55,2.59,.144,2.244,'counter'),(3.061,5.828,.865,2.24,'office')],
         lod,fine,desk_detail)
    wall(m,p[1],p[2],[(0,office(p[1,0])),(1,office(p[2,0]))],end,
         [(1.18,2.72,1.04,2.142,'light'),(4.24,5.71,1.04,2.142,'light')],lod,fine,
         lambda f,L: downpipe(f,L-.17,3.53) if fine else None)
    wall(m,p[2],p[3],[(0,office(p[2,0])),(p[2,0]-apex,office(apex)),(1,office(joint))],
         end,[(1.51,3.02,1.23,2.21,'side'),(5.04,6.028,.167,2.267,'grid')],lod,fine,
         lambda f,L: lantern(f,5.53,2.503) if fine else None)
    wall(m,p[3],p[4],[(0,hall(joint)),(step-p[3,1],hall(joint)),
                       (step-p[3,1],low(joint,step)),(1,low(joint,p[4,1]))],shop,
         [(2.1,4.4,1.562,2.61,'light'),(6.647,8.91,1.562,2.61,'light')],lod,fine,
         lambda f,L: (meter(f,1.02,3.86),grille(f,10.69,2.49,.54),
                      downpipe(f,11.92,3.96)) if fine else None)
    wall(m,p[4],p[5],[(0,low(joint,p[4,1])),(1,low(0,p[5,1]))],rear,
         [(3.28,4.82,1.021,1.819,'light'),(11.68,13.215,1.021,1.819,'light')],lod,fine,
         lambda f,L: (grille(f,7.25,1.185,.594),downpipe(f,.29,2.19),
                      downpipe(f,L-.29,2.28)) if fine else None)
    wall(m,p[5],p[0],[(0,low(0,p[5,1])),(p[5,1]-step,low(0,step)),
                       (p[5,1]-step,hall(0)),(1,hall(0))],shop,
         [(6.01,7.016,.161,2.261,'grid'),(10.58,12.67,1.68,2.649,'light'),
          (16.21,18.51,1.68,2.649,'light')],lod,fine,
         lambda f,L: (lantern(f,6.5,2.54),grille(f,14.38,2.18,.475),
                      downpipe(f,4.01,3.89),downpipe(f,L-.32,3.89)) if fine else None)
    if not lod:
        for x,y,r in ((7.52,1.95,.153),(7.16,18.1,.193),(15.53,18.11,.202),(8.4,19.0,.254)):
            pipe(m,x,y,hall(x),r)
    if fine:
        for x in (-.184,18.59):
            m.box(x-.066,x+.066,-.218,step+.104,hall(x)-.18,hall(x)-.059,'metal',ZINC)
        m.box(25.726,25.85,-.138,6.94,office(25.79)-.185,office(25.79)-.069,'metal',ZINC)
        for x in (i*.574+.31 for i in range(32)):
            m.tube((x,.03,hall(x)+.007),(x,18.993,hall(x)+.007),
                   .014,n=5,slot='metal',color='#b6bbb9')


def build(b, lod, m, pieces):
    if b.get('protected') or b['id'] not in IDS or b['holes']:
        raise ValueError('Unexpected or protected record')
    exotic = b['id'] == IDS[0]
    edge = 7 if exotic else 0
    ring = np.roll(np.asarray(b['ring'], float), -edge, axis=0)
    a = ring[0]
    u = ring[1]-a
    u /= np.linalg.norm(u)
    # Map each surveyed corner into a street frame, with +Y into the shop.
    p = (ring-a) @ np.array([u, [-u[1],u[0]]]).T
    if len(p) != (10 if exotic else 6) or abs(p[1,0]-(16.545 if exotic else 25.625)) > .015:
        raise ValueError('Survey changed, recheck roof intersections before reuse')
    part = Mesh()
    draw = exotic_shop if exotic else body_shop
    draw(part, p, lod, not lod)
    m.add(part, (*a,0), yaw=math.atan2(u[1],u[0]))
