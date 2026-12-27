"""Middle house, driveway elevation facing south.
Measured stepped east-west roofs, two south sheds and chimney returns.
Found paired upper sash, entry lights, long sunroom, dormer and two
stair runs in the public exterior galleries. Unseen bays invented.
"""
from math import pi
from mesh import Mesh

NAME = 'middle_south_gallery'
IDS = ['ma-110198_899829']


def build(b,lod,m,pieces):
    q = Mesh(NAME)
    box = q.box
    milk, linen, shadow = '#f3efe5','#fcfbf7','#c8c3b9'
    slate, pane = '#77746c','#373b3b'

    # Separate sections on the three successively lower ridges.
    def range_roof(a,c,y,z,run,pitch,lip,base):
        e = z-run*pitch
        q.extrude([(y-run,base),(y+run,base),(y+run,e-.145),
                   (y,z-.145),(y-run,e-.145)],a,c,'clapboard',linen)
        for side in (-1,1):
            tip = y+side*(run+lip)
            t = e-pitch*lip
            q.extrude([(tip,t),(y,z),(y,z-.15),(tip,t-.15)],
                      a-.26,c+.26,'roof_asphalt',slate)
            box(a-.27,c+.27,tip-.056,tip+.056,t-.21,t-.005,'paint',milk)
            for x in [a-.29,c+.26]:
                q.extrude([(tip,t),(y,z),(y,z-.21),(tip,t-.21)],x,x+.03,'wood',milk)
        return e-.14

    main = range_roof(-1.84,8.02,-.79,9.17,4.39,.733,.28,5.67)
    ell = range_roof(-6.8,-1.83,.49,6.86,2.56,.698,.21,4.65)
    end = range_roof(-9.29,-6.73,.36,4.92,2.59,.676,.22,2.76)

    # Independent wall courses between the sash openings. A zero light
    # count is a raised-panel door. Nine-light uppers span the porch.
    def face(x,y,angle,width,sill,cap,openings):
        f = Mesh('lights')
        def panel(a,c,z,t):
            if c>a and t>z:
                f.box(a,c,0,.15,z,t,'clapboard',linen,skip='lrbud')
        last = 0
        for mid,w,z,t,n in openings:
            a,c = mid-w/2,mid+w/2
            panel(last,a,sill,cap)
            panel(a,c,sill,z)
            panel(a,c,t,cap)
            last = c
            for u in (a,c):
                f.box(u-.048,u+.048,-.065,.104,z-.02,t+.02,'paint',milk,skip='bud' if lod else 'b')
            for h in (z,t):
                f.box(a-.076,c+.076,-.107,.121,h-.051,h+.051,'wood',milk,skip='bud' if lod else 'b')
            door = n==0
            if door:
                f.box(a,c,.062,.13,z,t,'wood',milk,skip='lrudb')
                a,c,z,t,n = a+.12,c-.12,z+1,t-.15,3
            f.box(a,c,.045 if door else .092,.11,z,t,'glass',pane,skip='lrudb')
            if not door:
                h = z+(t-z)*.46
                f.box(a,c,-.01,.102,h-.029,h+.029,'paint',milk,skip='bud' if lod else 'b')
                z = h
            if not lod:
                for j in range(1,n):
                    u = a+(c-a)*j/n
                    f.box(u-.012,u+.012,.009,.099,z,t,'paint',shadow,skip='bud' if lod else 'b')
                for j in [1,2]:
                    h = z+(t-z)*j/3
                    f.box(a,c,.003,.093,h-.011,h+.011,'paint',shadow,skip='bud' if lod else 'b')
                if door:
                    for u in (a,mid+.05):
                        f.box(u,u+.29,.034,.078,z-.88,z-.19,'wood',linen)
                    f.tube((a-.024,.09,z-.04),(a-.024,-.061,z-.04),.042,slot='metal',color='#866944')
                else:
                    f.box(a-.103,c+.103,-.144,.035,t+.051,t+.103,'paint',milk)
        panel(last,width,sill,cap)
        q.add(f,(x,y,0),angle)

    # South facade steps forward twice. Lower enclosed gallery has four
    # close-spaced units east of the sheltered central door.
    box(-1.84,8.02,-5.18,3.6,-.77,.85,'stone','#948975')
    face(-1.84,-5.187,0,9.86,3.33,main,[(2.43,.81,4.04,5.44,3),(7.42,.81,4.04,5.44,3)])
    face(-1.84,-6.26,0,3.82,.85,3.54,[(1.33,.77,1.53,3.04,3),(3.09,.77,1.53,3.04,3)])
    box(-1.84,1.98,-6.26,-5.17,-.74,.85,'concrete','#a69981')
    box(-1.84,-1.67,-6.25,-5.15,.838,3.54,'clapboard',linen)
    face(1.98,-6.05,0,1.75,.87,3.55,[(.875,1.02,.89,3.03,0)])
    box(1.82,3.84,-6.06,-5.16,-.71,.87,'block','#948979')
    face(3.73,-7.06,0,4.29,.85,3.5,[(.58+j*1.045,.918,1.53,3.1,3) for j in range(4)])
    box(3.73,8.02,-7.06,-5.17,-.69,.85,'concrete','#a29883')
    box(3.737,3.89,-7.04,-5.16,.84,3.5,'clapboard',linen)
    box(7.845,8.012,-7.045,-5.16,.84,3.5,'clapboard',linen)
    box(1.826,1.98,-6.24,-5.16,.84,3.5,'clapboard',linen)
    for x in [-1.8,1.92,3.77,7.97]:
        y = -6.26 if x<2 else -7.06
        box(x-.074,x+.074,y-.079,y+.082,.78,3.51,'wood',milk)
    # Shallow eaves, independent drip edges at the change of depth.
    for a,c,y,h in [(-2.11,2.43,-6.64,3.62),(1.69,8.34,-7.42,3.73),(-6.24,-1.91,-4.07,3.37)]:
        rear = -4.97 if a>-3 else -1.95
        q.extrude([(y,h),(rear,h+.31),(rear,h+.15),(y,h-.16)],a,c,'roof_membrane','#565554')
        box(a-.02,c+.02,y-.033,y+.07,h-.22,h-.045,'paint',milk)
    # Close the two shallow wedges from the casing line to the soffit.
    q.extrude([(-7.05,3.45),(-5.17,3.45),(-5.17,3.86),(-7.05,3.62)],
              3.744,8.017,"clapboard",linen)
    q.extrude([(-6.25,3.48),(-5.17,3.48),(-5.17,3.75),(-6.25,3.54)],
              -1.834,1.967,"clapboard",linen)
    box(1.965,3.742,-6.042,-5.175,3.49,3.748,"clapboard",linen)
    for x in [1.97,3.72]:
        box(x-.076,x+.076,-7.158,-6.98,-.57,3.6,'wood',milk)
        box(x-.12,x+.12,-7.18,-6.94,3.39,3.55,'wood',shadow)
    box(1.912,3.79,-7.186,-5.99,.656,.874,'wood','#b4a694')
    # East gable and north return.
    for z,t,starts in [(.85,3.37,[1.86,6.61]),(3.37,main,[1.86,6.61])]:
        face(8.025,-5.18,pi/2,8.78,z,t,[(u,.83,z+.65,z+2.03,3) for u in starts])
    for z,t in [(.85,3.36),(3.36,main)]:
        face(8.02,3.605,pi,9.86,z,t,[(u,.87,z+.66,z+2.05,3) for u in [1.52,4.96,8.08]])
    box(-1.84,-1.68,-5.16,3.58,.85,5.71,'clapboard',linen)
    for x in (-1.79,7.97):
        for y in (-5.12,3.54):
            box(x-.093,x+.093,y-.092,y+.092,.78,5.81,'wood',milk)

    # Western ell, lower shed and porch.
    box(-6.8,-1.85,-2.07,3.05,-.93,.69,'block','#948d80')
    face(-6.8,-2.075,0,4.95,.69,ell,[(1.54,1.01,.69,2.81,0),(3.46,.72,1.92,2.66,2)])
    face(-1.85,3.055,pi,4.95,.69,ell,[(1.46,.84,1.51,2.82,2),(3.64,.84,1.51,2.82,2)])
    box(-6.8,-6.61,-2.055,3.04,.69,4.67,'clapboard',linen)
    box(-9.29,-6.73,-2.23,2.95,-.99,-.57,'block','#847d70')
    face(-9.29,-2.235,0,2.56,-.57,end,[(.79,.92,-.55,1.55,0)])
    box(-9.29,-9.12,-2.21,2.939,-.57,2.78,'clapboard',linen)
    box(-9.26,-6.74,2.8,2.95,-.57,2.78,'clapboard',linen)
    box(-9.06,-7.94,-2.57,-2.18,-.89,-.59,'concrete','#968d7f')
    # Gabled dormer cheeks go down through the sloping roof surface.
    dorm = Mesh('dormer')
    dorm.extrude([(3.02,4.32),(4.55,4.32),(4.55,5.55),(3.785,6.21),(3.02,5.55)],
                 -2.36,-.48,'clapboard',linen)
    for u in [2.87,4.7]:
        dorm.extrude([(u,5.56),(3.785,6.36),(3.785,6.21),(u,5.41)],-2.55,-.34,'roof_asphalt',slate)
        dorm.extrude([(u,5.56),(3.785,6.36),(3.785,6.2),(u,5.4)],-2.59,-2.55,'wood',milk)
    q.add(dorm,yaw=pi/2)
    face(-4.54,-2.48,0,1.51,3.61,5.51,[(.755,.79,4.02,5.31,3)])
    for x in (-4.53,-3.05):
        box(x-.05,x+.05,-2.5,-2.,3.48,5.5,'paint',milk)
    box(-6.08,-1.85,-3.92,-2.017,.49,.68,'wood','#9e8d78')
    box(-6.077,-1.88,-3.89,-2.14,-.93,.49,'concrete','#a79d8a')
    for x in [-5.945,-3.85,-2.015]:
        box(x-.07,x+.07,-3.92,-3.78,.58,3.29,'paint',milk)
    box(-6.05,-1.923,-3.954,-3.809,1.52,1.61,'wood',milk)
    if not lod:
        for j in range(25):
            x = -5.86+j*.156
            box(x,x+.035,-3.902,-3.851,.656,1.54,'wood',milk)

    # Two open stair approaches. The ell run descends west along the porch.
    for side in [False,True]:
        stair = Mesh('stairs')
        run = .268 if side else .308
        z = .68 if side else .874
        half = .62 if side else .926
        rise = .164 if side else .162
        for j in range(7):
            y = -run*(j+1)
            top = z-(j+1)*rise
            stair.box(-half,half,y+.009,y+run+.009,-.947,top,'wood',linen,skip='lrbud')
            if not lod:
                stair.box(-half-.023,half+.023,y-.033,y+run+.009,top-.039,top+.006,'wood','#ab9e89')
            else:
                stair.box(-half,half,y,y+run+.013,top-.04,top,'wood',shadow,skip='lrfbd')
        for sign in (-1,1):
            x = sign*half
            stair.extrude([(-7*run,-.94),(0,-.94),(0,z),(-7*run,z-7*rise)],
                          x-.05,x+.05,'wood',shadow)
            for y,h in [(0,z),(-6.7*run,z-7*rise)]:
                stair.box(x-.054,x+.054,y-.055,y+.055,-.91,h+.89,'wood',milk)
                if not lod:
                    stair.box(x-.085,x+.085,y-.085,y+.085,h+.89,h+.94,'paint',milk)
            stair.tube((x,-6.7*run,z-7*rise+.86),(x,0,z+.86),.045,n=6,color=milk)
        q.add(stair,(-6.08,-3.31,0) if side else (2.85,-7.18,0),-pi/2 if side else 0)
    for x,y,z,t in [(3.33,-.72,8.56,10.44),(-6.06,.4,6.12,8.12)]:
        box(x-.245,x+.245,y-.27,y+.27,z,t,'brick','#c49a80')
        box(x-.3,x+.3,y-.32,y+.32,t,t+.108,'brick','#976c51')
    if not lod:
        q.tube((1.35,-2.85,7.51),(1.35,-2.85,8.29),.057,slot='metal',color='#464340')
        for x,y in [(7.96,3.62),(-1.79,3.62),(8.03,-5.14)]:
            box(x-.058,x+.058,y-.071,y+.071,.03,5.715,'metal','#c7c6bc')
        for x in (2.14,3.56):
            box(x-.069,x+.069,-6.22,-6.035,2.39,2.63,'lit_glass','#f3e3be')
            box(x-.096,x+.096,-6.23,-6.03,2.63,2.71,'metal','#49453a')
    m.add(q,yaw=.098)
