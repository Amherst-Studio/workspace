"""Arrowhead split ridge. Measurements and photo links in out/research/ma-111897_900631.md.
USGS establishes both pitches. The porch, shutter groups and clipped garage
corners follow the listing. Rear sash divisions and the east end are inferred.
"""
from mesh import Mesh
from math import pi

NAME = 'Arrowhead recessed gallery'
IDS = ['ma-111897_900631']


def build(b,lod,m,pieces):
    q = Mesh()
    box = q.box
    trim,side,stone = '#f6f3eb','#d1d1d4','#968c80'
    dark,glass = '#272328','#34414b'
    def casing(a,b,y,z,h):
        box(a,b,y-.081,y+.065,z,h,'paint',trim)

    def opening(x,y,w,z,h,n,shutters=True):
        # Glass sits inside a cut in the frontage, behind the sash.
        l,r = x-w/2,x+w/2
        box(l,r,y+.078,y+.115,z,h,'glass',glass)
        casing(l-.07,l+.018,y,z,h)
        casing(r-.018,r+.07,y,z,h)
        casing(l-.07,r+.07,y,h,h+.088)
        box(l-.1,r+.1,y-.14,y+.1,z-.068,z,'wood',trim)
        for j in range(1,n):
            u=l+j*w/n
            casing(u-.043,u+.043,y,z+.01,h-.01)
        if shutters:
            for a in (l-.42,r+.08):
                box(a,a+.34,y-.055,y+.015,z-.02,h+.02,'wood',dark)
                if not lod:
                    for j in range(19):
                        t=z+.06+j*(h-z-.12)/18
                        box(a+.03,a+.31,y-.077,y-.052,t,t+.021,'wood','#393337')
        if lod:
            return
        mid=(z+h)/2
        box(l,r,y+.003,y+.072,mid-.027,mid+.027,'wood',trim)
        for j in range(n):
            for f in (1/3,2/3):
                u=l+(j+f)*w/n
                box(u-.009,u+.009,y+.046,y+.08,mid+.03,h,'wood',trim)
        box(l,r,y+.034,y+.061,(mid+h)/2-.01,(mid+h)/2+.01,'wood',trim)

    # Recessed board panel between the garage and the lower east eave.
    def frontage(a,b,y,top,holes,finish='clapboard',tint=side):
        x=a
        for u,v,z,h in holes:
            if u>x:
                box(x,u,y,y+.18,.19,top,finish,tint)
            if z>.19:
                box(u,v,y,y+.18,.19,z,finish,tint,skip='u')
            box(u,v,y,y+.18,h,top,finish,tint,skip='d')
            x=v
        box(x,b,y,y+.18,.19,top,finish,tint)

    frontage(-8.64,-4.35,-5.71,3.24,[(-7.93,-5.07,0,2.19)])
    frontage(-4.35,3.02,-4.43,3.46,[(-2.43,.03,1.13,2.54),(.94,1.96,.34,2.44)],
             'board_batten','#ebe6da')
    opening(-1.2,-4.43,2.46,1.13,2.54,3)
    frontage(3.02,9.61,-4.53,3.22,[(3.93,5.59,1.12,2.54),(7.04,8.7,1.12,2.54)])
    for x in (4.76,7.87):
        opening(x,-4.53,1.66,1.12,2.54,2)
    # Storm door, sidelight trim, porch lantern.
    box(.94,1.96,-4.33,-4.22,.34,2.44,'wood','#473633')
    box(1.02,1.88,-4.365,-4.325,.51,2.35,'glass','#25313a')
    for x in (.94,1.96):
        box(x-.061,x+.061,-4.49,-4.31,.34,2.44,'paint',dark)
    casing(.85,2.05,-4.43,2.44,2.55)
    if not lod:
        box(1.01,1.89,-4.405,-4.354,1.19,1.235,'wood',dark)
        box(1.01,1.89,-4.404,-4.346,.43,.52,'wood',dark)
        box(.905,1.995,-4.528,-4.29,2.414,2.456,'wood',dark)
    box(.87,2.03,-4.65,-4.28,.32,.357,'metal','#a2947c')
    if not lod:
        box(1.72,1.88,-4.45,-4.35,1.31,1.349,'metal','#ccb171')
        box(.51,.63,-4.56,-4.41,2,2.28,'metal',dark)
        q.lathe([(.02,1.88),(.107,1.98),(.101,2.16),(.02,2.23)],8,(.57,-4.64),'glass','#ecce96')
        q.tube((.57,-4.64,2.16),(.57,-4.64,2.27),.15,.02,8,'metal',dark)
    box(-4.46,3.09,-5.96,-4.23,-.51,.33,'concrete',stone)
    box(.675,2.225,-6.41,-5.95,-.34,.168,'concrete','#ac9e90')
    box(-4.38,3.1,-5.91,-4.29,2.89,3.26,'paint',trim)
    for x in (-1.78,2.67):
        box(x-.078,x+.078,-5.86,-5.7,.31,2.91,'wood',trim)
        if not lod:
            q.extrude([(-5.866,2.66),(-5.866,2.89),(-5.68,2.89),(-5.68,2.66)],x-.099,x+.099,'paint',trim)
    for a,b in ((-4.35,.57),(2.34,3.04)):
        for z in (.41,1.17):
            box(a,b,-5.84,-5.71,z,z+.074,'wood',trim)
        n=int((b-a)/(.35 if lod else .113))
        for j in range(n):
            x=a+(j+.5)*(b-a)/n
            box(x-.025,x+.025,-5.81,-5.75,.484,1.17,'wood',trim)
    for x in (.57,2.34):
        box(x-.069,x+.069,-5.85,-5.69,.32,1.27,'wood',trim)
        box(x-.095,x+.095,-5.87,-5.67,1.27,1.32,'wood',trim)

    # Panel door and elliptical fan lights.
    box(-7.93,-5.07,-5.63,-5.57,-.014,2.19,'paint','#e5e5e2')
    for x,s in ((-7.93,1),(-5.07,-1)):
        casing(x-.065,x+.065,-5.71,-.06,2.22)
        # Opaque chamfer between header and jamb, immediately behind the rake.
        corner=[(x,1.78),(x+.41*s,2.19),(x,2.19)][::s]
        q.poly([(u,-5.737,z) for u,z in corner],'paint',trim)
        q.poly([(u,-5.686,z) for u,z in reversed(corner)],'paint',trim)
        for (u,z),(v,h) in zip(corner,corner[1:]+corner[:1]):
            q.poly([(u,-5.737,z),(u,-5.686,z),(v,-5.686,h),(v,-5.737,h)],'paint',trim)
        q.tube((x,-5.755,1.78),(x+.41*s,-5.755,2.19),.065,n=6,slot='paint',color=trim)
    casing(-7.94,-5.06,-5.71,2.19,2.29)
    if not lod:
        for x in (-7.15,-5.85):
            for j in range(3):
                z=.08+.5*j
                box(x-.58,x+.58,-5.657,-5.627,z,z+.39,'paint',trim)
            box(x-.45,x+.45,-5.666,-5.62,1.68,1.953,'glass',glass)
            for s in (-1,1):
                q.tube((x,-5.68,1.68),(x+.36*s,-5.68,1.96),.023,n=6,slot='paint',color=trim)
    cx,half,wall,sill,level,toe=-6.5,1.5,-5.95,-5.58,-.014,[-.152,-.089,-.073]
    # Two strips keep the three surveyed toe elevations across the drive.
    for j in range(2):
        a = cx + (j-1)*half
        b = a + half
        outer = wall - 1.5
        lip = [(a,outer,toe[j]),(b,outer,toe[j+1])]
        slab = lip + [(b,sill,level),(a,sill,level)]
        q.poly(slab,'concrete',stone)
        for u,v in zip(slab,slab[1:]+slab[:1]):
            if u[0] == v[0] == cx:
                continue
            q.poly([(*u[:2],-.58),(*v[:2],-.58),v,u],'concrete',stone)

    # Rear patio access between the garage and the bedroom wing.
    box(-8.62,-4.35,-5.53,5.75,.19,3.23,'clapboard',side)
    box(-4.35,3.02,-4.25,5.75,.19,3.21,'clapboard',side)
    box(3.02,9.61,-4.35,4.5,.19,3.19,'clapboard',side)
    box(-8.65,-4.32,-5.54,5.76,-.63,.19,'concrete',stone)
    box(-4.32,3.02,-4.46,5.76,-.63,.19,'concrete',stone)
    box(3.02,9.62,-4.54,4.51,-.62,.19,'concrete',stone)
    box(-2,-.02,5.74,5.83,.33,2.43,'glass',glass)
    for x in (-1.99,-1.01,-.03):
        box(x-.05,x+.05,5.73,5.88,.32,2.5,'paint',trim)
    box(-2.07,.05,5.74,5.87,2.43,2.51,'paint',trim)
    box(-2.19,.2,5.71,7.21,-.54,.33,'concrete',stone)
    for j in range(2):
        box(-1.75,-.25,7.21+j*.305,7.515+j*.305,-.48,.165-j*.165,'concrete',stone)
    if not lod:
        for x,y in ((-8.53,5.76),(9.52,4.52)):
            box(x-.05,x+.05,y,y+.09,-.48,2.95,'paint',trim)
            box(x-.06,x+.06,y-.028,y+.25,2.88,2.96,'paint',trim)
        box(-3.75,-3.48,5.73,5.91,.79,1.22,'metal','#80786e')
        q.tube((-3.61,5.83,-.39),(-3.61,5.83,.8),.035,n=6,slot='metal',color=stone)
    for x,y,w in [(-6.3,5.75,.89),(1.68,5.75,1.53),(5,4.5,.87),(7.95,4.5,1.35)]:
        box(x-w/2,x+w/2,y-.01,y+.055,1.13,2.5,'glass',glass)
        for a in (x-w/2,x+w/2):
            box(a-.046,a+.046,y-.02,y+.105,1.1,2.54,'paint',trim)
        for z in (1.09,1.8,2.5):
            box(x-w/2+.02,x+w/2-.02,y+.006,y+.089,z,z+.05,'wood',trim)
    # Two shuttered sashes visible end-on in the wider lawn view.
    for y in (.12,3.46):
        box(-8.675,-8.6,y-.47,y+.47,1.12,2.5,'glass',glass)
        for s in (-1,1):
            u=y+.69*s
            box(-8.69,-8.615,u-.155,u+.155,1.1,2.53,'wood',dark)
            u=y+.48*s
            box(-8.75,-8.61,u-.046,u+.046,1.09,2.54,'wood',trim)
        for z in (1.07,1.8,2.49):
            box(-8.735,-8.614,y-.46,y+.46,z,z+.058,'wood',trim)
    if not lod:
        for x in (-1.78,2.67):
            for s in (-1,1):
                q.tube((x,-5.76,2.57),(x+s*.31,-5.76,2.9),.056,n=6,slot='wood',color=trim)
        for x in (-6.61,-6.39):
            box(x-.053,x+.053,-5.91,-5.68,2.44,2.56,'paint',trim)
        box(.69,.756,-4.488,-4.41,1.33,1.46,'metal','#72644e')
    for y in (-2,2):
        box(9.6,9.65,y-.47,y+.47,1.1,2.52,'glass',glass)
        for a in (y-.5,y+.5):
            box(9.59,9.72,a-.05,a+.05,1.05,2.56,'paint',trim)
        for z in (1.06,1.8,2.5):
            box(9.61,9.71,y-.48,y+.48,z,z+.07,'wood',trim)

    for l,r,f,t,z,peak,end in [(-8.86,3.16,-5.95,6.01,3.27,6.19,3.13),
                                 (2.87,9.83,-4.79,4.73,3.27,5.54,3.1)]:
        ridge=-.19
        q.extrude([(f+.21,2.98),(f+.21,z),(ridge,peak-.08),(t-.21,end),(t-.21,2.98)],
                  l+.2,r-.2,'clapboard',side)
        q.extrude([(f,z-.16),(f,z),(ridge,peak),(t,end),(t,end-.16),(ridge,peak-.16)],
                  l,r,'roof_asphalt','#86847b',caps=False)
        for a in (l-.01,r-.035):
            q.extrude([(f-.012,z-.18),(f-.012,z-.02),(ridge,peak-.02),(t+.012,end-.02),(t+.012,end-.18),(ridge,peak-.18)],
                      a,a+.045,'paint',trim)
        for y,h in ((f,z),(t,end)):
            box(l,r,y-.052,y+.052,h-.21,h-.026,'paint',trim)
        if not lod:
            for x in (l+.26,r-.26):
                box(x-.045,x+.045,f+.1,f+.23,-.39,z-.18,'paint',trim)
                box(x-.047,x+.047,f,f+.24,z-.27,z-.16,'paint',trim)
    box(5.19,5.6,.57,.99,4.74,6.14,'block','#baa997')
    box(5.13,5.66,.51,1.05,6.14,6.22,'concrete',stone)
    box(-4.41,-3.42,-1.65,-1.08,5.25,7.42,'brick','#8b6967')
    box(-4.47,-3.36,-1.71,-1.02,7.42,7.53,'concrete','#837870')
    # Module field over the south face of the short roof.
    for y in (-4.02,-2.96,-2.28,-1.23):
        z=5.54+(y+.19)*2.27/4.6
        box(3.5,9.24,y-.026,y+.026,z-.021,z+.053,'metal','#484a50')
    for i in range(1 if lod else 6):
        for j in range(1 if lod else 2):
            l=3.45+i*.977
            f=-4.35+j*1.72
            t=f+(3.42 if lod else 1.695)
            def height(v):
                return 5.54+.493*(v+.19)+.112
            a,b=height(f),height(t)
            q.extrude([(f,a-.085),(f,a),(t,b),(t,b-.085)],l,l+(5.84 if lod else .953),'metal_panel','#293549')
    m.add(q,yaw=.160496)
