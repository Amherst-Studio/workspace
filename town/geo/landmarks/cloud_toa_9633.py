"""Amity Place courtyard row. South paired doors and stepped sash heads from
assessor photos. North glazing, decks and end openings inferred. Dimensions in
a frame along the common ridge. See out/research/toa-9633.md.
"""
from mesh import Mesh
from math import pi, atan2

NAME, IDS = 'cloud_toa_9633', ['toa-9633']
WALL, EDGE, WHITE = '#cdc7bb', '#586071', '#e4e4dc'
ROOF, BASE, DARK = '#515460', '#87827b', '#333742'


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    # Continuous attic with lower north skirt, four projecting bedroom gables.
    box(-10.64, 10.55, -5.20, 5.37, -.76, .18, 'concrete', BASE)
    a.extrude([(-5.20,.18), (5.37,.18), (5.37,5.09), (-.08,9.25),
               (-5.20,5.39)], -10.64, 10.55, 'clapboard', WALL)
    a.extrude([(-5.56,5.1), (-.08,9.24), (5.65,4.87), (5.65,5.02),
               (-.08,9.39), (-5.56,5.25)], -10.88, 10.80, 'roof_asphalt', ROOF)
    box(-10.9,10.82,-.18,.02,9.33,9.42,'metal',EDGE)

    def sash(q, x, y, sill, w, h, pane):
        # The dark outer casing stands proud of the recessed white sash.
        def band(c, width, z, height, depth, colour, slot='paint'):
            if lod:
                q.poly([(c-width/2,y-depth,z),(c+width/2,y-depth,z),
                        (c+width/2,y-depth,z+height),(c-width/2,y-depth,z+height)],slot,colour)
            else:
                q.box(c-width/2,c+width/2,y-depth,y+.012,z,z+height,slot,colour,skip="blrdu" if depth<.12 else "b")
        band(x,w+.14,sill-.075,h+.15,.058,EDGE)
        band(x,w,sill,h,.073,WHITE)
        band(x,w-.09,sill+.048,h-.096,.082,pane,'glass')
        if lod:
            return
        for side in [-1,1]:
            band(x+side*(w/2+.037),.072,sill-.01,h+.01,.17,EDGE)
        band(x,w+.19,sill-.093,.078,.21,EDGE)
        band(x,w+.16,sill+h,.083,.165,EDGE)
        band(x,w-.04,sill+h*.5,.045,.108,WHITE)
        for j in range(1, 3 if w<.86 else 4):
            band(x+w*(j/(3 if w<.86 else 4)-.5),.014,sill+.04,h-.08,.097,'#bbbebe')
        for t in [.25,.75]:
            band(x,w-.07,sill+h*t,.015,.096,'#c1c2ba')

    for j,(left,right) in enumerate([(-10.63,-6.96),(-3.68,.17),(1.48,5.27),(6.64,10.55)]):
        x=(left+right)/2
        w=(right-left)/2
        q=Mesh()
        q.box(left,right,-6.17,-5.17,-.72,.18,'concrete',BASE)
        wall=Mesh()
        height=6.815-1.50*w/(w+.19)
        wall.extrude([(-w,.18),(w,.18),(w,height),(0,6.815),(-w,height)],
                     -6.17,-5.17,'clapboard',WALL)
        q.add(wall,(x,0,0),pi/2)
        for s in [-1,1]:
            e=x+s*(w+.19)
            q.box(x+s*w-.065,x+s*w+.065,-6.24,-6.13,.14,5.47,'paint',EDGE)
            # Valley intersects the common roof before the main ridge.
            v=[(x,-6.48,6.95),(e,-6.48,5.45),(e,-5.29,5.45),(x,-3.31,6.95)]
            if s<0:
                v.reverse()
            q.poly(v,'roof_asphalt',ROOF)
            l,r=sorted([(x,6.95),(e,5.45)])
            q.poly([(l[0],-6.48,l[1]-.16),(r[0],-6.48,r[1]-.16),
                    (r[0],-6.48,r[1]),(l[0],-6.48,l[1])],'paint',EDGE)
            q.poly([(X,Y,Z-.135) for X,Y,Z in reversed(v)],'paint',EDGE)
            q.box(e-.05,e+.05,-6.49,-5.22,5.28,5.46,'metal',EDGE)
        for dx,width in [(-1.04,.65),(0,1.02),(1.04,.65)]:
            sash(q,x+dx,-6.17,.69,width,1.84,'#414951')
            sash(q,x+dx,-6.17,3.44,width,1.94 if not dx else 1.31,
                 ['#515b65','#62696d','#748089','#56616d'][j])
        q.box(x-.23,x+.23,-6.23,-6.16,5.88,6.31,'metal',DARK)
        if not lod:
            for i in range(6):
                q.box(x-.23,x+.23,-6.26,-6.22,5.9+i*.07,5.92+i*.07,'metal',EDGE)
            for dx in (-.35,.35):
                q.box(x+dx-.09,x+dx+.09,-6.27,-6.15,5.62,5.77,'metal',BASE)
            for i in range(34):
                z=.27+i*.159
                q.box(left+.06,right-.06,-6.182,-6.16,z,z+.023,'clapboard','#b0aa99')
        a.add(q)

    for x,h,step in [(-6.27,.014,-.151),(-4.37,.069,-.103),(.82,.016,None),(5.96,.087,None)]:
        box(x-.574,x+.574,-5.32,-5.18,h,2.31,'paint',EDGE)
        box(x-.49,x+.49,-5.34,-5.30,h+.004,2.23,'wood',DARK)
        box(x-.59,x+.59,-6.40,-5.19,-.56,h,'concrete','#a49d91')
        if step is not None:
            box(x-.585,x+.585,-6.73,-6.39,-.54,step,'concrete',BASE)
        if not lod:
            for z in [.25,.85,1.45]:
                for dx in [-.215,.215]:
                    box(x+dx-.173,x+dx+.173,-5.365,-5.33,h+z,h+z+.48,'wood','#414451')
            box(x+.35,x+.39,-5.43,-5.35,h+.86,h+1.04,'metal','#b5a579')
            box(x-.1,x+.1,-5.39,-5.19,2.83,3.1,'metal',EDGE)
            box(x-.07,x+.07,-5.42,-5.38,2.87,3.06,'lit_glass','#ecdbb7')

    # Entry recesses have uninterrupted horizontal courses between the bays.
    if not lod:
        for l,r in [(-6.96,-3.68),(.17,1.48),(5.27,6.64)]:
            for i in range(32):
                z=.27+i*.159
                box(l,r,-5.211,-5.185,z,z+.023,'clapboard','#b8b29f')
    # Low single-storey end projections under the main gable walls.
    for s,edge,width,mid in [(-1,-10.64,.99,-.69),(1,10.55,.97,-.605)]:
        q=Mesh()
        span=2.03 if s<0 else 2.215
        q.box(-span,span,-width,0,-.65,.19,'concrete',BASE)
        # Run the closed wall and roof profiles along the short return.
        # One shared pitch fixes the bearing line at both side walls.
        gable=Mesh()
        run=span+.20
        bearing=4.29-1.59*span/run
        gable.extrude([(-span,.19),(span,.19),(span,bearing),
                       (0,4.29),(-span,bearing)],-width,0,'clapboard',WALL)
        gable.extrude([(-run,2.70),(0,4.29),(run,2.70),(run,2.83),
                       (0,4.42),(-run,2.83)],-1.20,.01,'roof_asphalt',ROOF)
        q.add(gable,yaw=pi/2)
        for k in [-1,1]:
            sash(q,k*.61,-width,.85,1,1.53,'#55616b')
            sash(q,k*2.85,0,3.38,.83,1.42,'#55616b')
        a.add(q,(edge,mid,0),s*pi/2)

    rear=Mesh()
    for l,r in [(-9.33,-6.28),(-4.11,-1.15),(.93,4.06),(6.20,9.30)]:
        x=-(l+r)/2
        rear.box(-r,-l,-6.35,-5.35,-.62,.18,'concrete',BASE)
        def underside(y):
            return 4.17+(y+6.57)*1.01/1.33

        rear.extrude([(-6.35,.18),(-5.35,.18),(-5.35,underside(-5.35)),
                      (-6.35,underside(-6.35))],-r,-l,'clapboard',WALL)
        rear.extrude([(-6.57,4.17),(-5.24,5.18),(-5.24,5.34),(-6.57,4.33)],-r-.11,-l+.11,'roof_asphalt',ROOF)
        for dx in [-.54,.54]:
            sash(rear,x+dx*.93,-6.35,.208,.81,2.03,'#485563')
            sash(rear,x+dx,-6.35,3.03,.86,1.09,'#596571')
        # Ledger and outer beam carry the boards into the wall and posts.
        rear.box(x-1.17,x+1.17,-8.29,-6.33,.017,.09,'wood','#897560')
        for y in (-6.40,-8.15):
            rear.box(x-1.15,x+1.15,y-.085,y+.085,-.155,.019,'wood','#766453')
        for dx in (-1.12,0,1.12):
            rear.box(x+dx-.044,x+dx+.044,-8.20,-6.34,-.111,.018,'wood','#806c59')
        rear.box(x-1.04,x+1.04,-6.62,-6.32,.085,.115,'metal',EDGE)
        rear.box(x-1.12,x+1.12,-8.225,-8.12,.95,1.04,'wood',EDGE)
        if not lod:
            for i in range(-7,8):
                rear.box(x+.136*i-.025,x+.136*i+.025,-8.19,-8.14,.08,.98,'wood',EDGE)
        for dx in [-1.09,1.09]:
            rear.box(x+dx-.07,x+dx+.07,-8.24,-8.10,-.74,1.02,'wood',EDGE)
            rear.box(x+dx-.055,x+dx+.055,-8.22,-6.32,.95,1.04,'wood',EDGE)
            if not lod:
                for i in range(11):
                    y=-8.03+.15*i
                    rear.box(x+dx-.025,x+dx+.025,y,y+.045,.08,.99,'wood',EDGE)
    a.add(rear,yaw=pi)
    for x in (-5.05,1.07,6.19):
        box(x-.39,x+.39,2.12,2.96,6.99,9.89,'clapboard',WALL)
        box(x-.43,x+.43,2.07,3.01,9.86,10,'metal',EDGE)
    m.add(a,yaw=atan2(.062,.998))
