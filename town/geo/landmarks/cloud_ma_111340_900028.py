"""Roadside cross-gabled cottage. The building up the drive is separate."""
from math import pi, radians
from mesh import Mesh

IDS = ['ma-111340_900028']
NAME = 'hadley_west_ramp'


def build(b, lod, m, pieces):
    cottage = Mesh()
    box = cottage.box
    wall, trim, tile = '#deded6', '#f0efe6', '#583f36'
    glass, rail, door = '#374249', '#605648', '#813c2e'

    # Long ridge and lower projecting gable with a sheltered entry on its west.
    def gable(q,l,r,f,h,ridge,peak,pitch,base):
        def z(t):
            return peak - abs(t-ridge)*pitch
        q.extrude([(f,base),(h,base),(h,z(h)-.10),(ridge,peak-.10),
                   (f,z(f)-.10)],l,r,'clapboard',wall)
        for u,v in [(f-.22,ridge),(ridge,h+.22)]:
            q.extrude([(u,z(u)),(v,z(v)),(v,z(v)-.16),(u,z(u)-.16)],
                      l-.18,r+.18,'paint',trim)
            q.extrude([(u,z(u)+.045),(v,z(v)+.045),(v,z(v)),(u,z(u))],
                      l-.205,r+.205,'roof_asphalt',tile)
        for t in [f-.22,h+.22]:
            q.box(l-.14,r+.14,t-.06,t+.06,z(t)-.12,z(t)-.03,'metal',trim)
    gable(cottage,-5.745,5.685,-3.65,4.26,.06,5.89,.674,-.59)
    wing = Mesh()
    gable(wing,-5.12,-1.95,-2.22,2.085,.02,4.72,.68,-.57)
    cottage.add(wing,yaw=pi/2)
    # Straight cladding follows the small skew of the front sill.
    for i,(x,y) in enumerate(b['ring']):
        u,v=b['ring'][(i+1)%8]
        m.poly([(x*1.004,y*1.004,-.68),(u*1.004,v*1.004,-.68),(u*1.004,v*1.004,.16),(x*1.004,y*1.004,.16)],'block','#86837b')

    def sash(x,y,angle,count,w,low,height,blinds=False):
        q = Mesh()
        d = (w+.076)*count/2
        top = low+height
        q.box(-d,d,-.045,.015,low,top,'glass',glass)
        q.box(-d-.13,d+.13,-.195,.01,low-.084,low,'wood',trim)
        q.box(-d-.09,d+.09,-.164,.01,top,top+.095,'wood',trim)
        if not lod:
            for j in range(count+1):
                t = -d+j*(w+.076)
                q.box(t-.038,t+.038,-.145,-.044,low,top,'wood',trim)
            q.box(-d+.02,d-.02,-.091,-.039,low+height*.49,low+height*.54,'paint',trim)
            for j in range(count):
                mid=-d+(j+.5)*(w+.076)
                q.box(mid-.015,mid+.015,-.071,-.045,low+.02,top-.02,'paint','#babbb2')
            if blinds:
                for k in [-1,1]:
                    q.box(k*(d+.08),k*(d+.43),-.108,0,low,top,'wood','#bebfb4')
                    for n in range(15):
                        z=low+.04+n*height/15
                        q.box(k*(d+.105),k*(d+.405),-.13,-.108,z,z+.023,'wood','#a4a69d')
        cottage.add(q,(x,y,0),angle)
    sash(.05,-5.13,0,3,.76,1.24,1.24)
    sash(-5.75,-1.53,-pi/2,2,.72,1.19,1.49,True)
    sash(-5.75,.15,-pi/2,1,.62,3.74,1.22)
    # Narrow louvred vent above the west attic sash.
    box(-5.81,-5.74,.008,.292,5.12,5.46,'wood',trim)
    box(-5.83,-5.81,.045,.255,5.155,5.425,'metal','#505354')
    if not lod:
        for j in range(4):
            z=5.18+j*.061
            box(-5.86,-5.83,.049,.251,z,z+.024,'paint','#afb1a7')
    sash(-4.57,-3.66,0,1,.72,1.23,1.31)
    sash(4,-3.66,0,2,.69,1.22,1.37,True)
    sash(5.69,.08,pi/2,1,.61,3.77,1.15)
    for y in [-1.75,1.95]:
        sash(5.69,y,pi/2,1,.83,1.24,1.32)
    for x,n,z in [(-4.12,1,1.36),(-1.35,2,1.23),(1.72,1,1.58),(4.29,1,1.19)]:
        sash(x,4.27,pi,n,.72,z,2.62-z)

    def entry(x,y,z):
        q=Mesh()
        q.box(-.48,.48,-.05,.01,z,z+2.1,'wood',door)
        q.box(-.39,.39,-.067,-.05,z+.94,z+1.99,'glass',glass)
        q.box(-.59,.59,-.16,0,z-.065,z,'metal','#88847c')
        q.box(-.59,.59,-.14,0,z+2.1,z+2.22,'wood',trim)
        for t in [-.535,.535]:
            q.box(t-.055,t+.055,-.14,0,z,z+2.1,'paint',trim)
        if not lod:
            for t in [-.2,.2]:
                q.box(t-.168,t+.168,-.072,-.05,z+.15,z+.81,'wood','#713526')
            q.box(.365,.41,-.15,-.042,z+.82,z+1,'metal','#b09567')
            q.box(-.41,.41,-.088,-.038,z+1.48,z+1.52,'wood',door)
            q.box(.67,.8,-.15,.05,z+1.55,z+1.86,'metal','#403a35')
            q.box(.69,.78,-.18,-.15,z+1.62,z+1.8,'glass','#efe0bf')
        cottage.add(q,(x,y,0),-pi/2)
    entry(-5.75,1.12,.38)
    entry(-2.09,-4.42,.445)
    box(-6.23,-5.72,2.07,2.79,-.44,5.57,'brick','#8a513f')
    box(-6.29,-5.67,2.01,2.85,5.57,5.71,'brick','#784435')

    # Taper the plank approach onto the surveyed crossfall.
    box(-7.26,-5.74,.42,2.03,.18,.36,'wood',rail)
    for k in range(2):
        l,r = -7.225+k*.65,-6.575+k*.65
        a,c = [.008,.042,.076][k:k+2]
        A,B,C,D=(l,-3.45,a),(r,-3.45,c),(r,.42,.36),(l,.42,.36)
        for face in [(A,B,C),(A,C,D)]:
            cottage.poly(face,'wood','#8a7960')
        cottage.poly([B,A,(l,-3.45,a-.14),(r,-3.45,c-.14)],'wood',rail)
    for x,z in [(-7.225,.008),(-5.925,.076)]:
        profile=[(-3.43,z-.006),(.42,.355),(.42,.20),(-3.43,z-.16)]
        cottage.extrude(profile,x-.038,x+.038,'wood',rail)
        if not lod:
            cottage.extrude([(-3.45,z+.41),(.42,.77),(.42,.82),(-3.45,z+.46)],
                            x-.029,x+.029,"wood",rail)
        for j in range(4):
            y=-3.39+1.25*j
            h=z+(.36-z)*(y+3.45)/3.87
            box(x-.036,x+.036,y-.036,y+.036,-.56,h+.935,'wood',rail)
        cottage.extrude([(-3.45,z+.9),(.42,1.26),(.42,1.33),(-3.45,z+.97)],
                        x-.05,x+.05,'wood',rail)
    for x in [-7.19,-5.86]:
        box(x-.05,x+.05,1.9,2,-.52,1.32,'wood',rail)
    box(-7.25,-5.79,1.88,2.02,1.26,1.34,'wood',rail)
    box(-7.25,-7.14,.42,1.88,1.26,1.34,'wood',rail)
    # Full-depth landing across the door. Turn the inside rail along
    # the leading edge, leaving the entire jamb-to-jamb path open.
    for j in range(3):
        box(-4.01,-2.79,-5.72+j*.31,-3.65,-.4 if not j else -.085+.165*j,
            .080+.165*j,'wood',rail)
    box(-2.79,-2.07,-5.10,-3.66,-.38,.410,'wood','#766650')
    for x in [-3.98,-2.82]:
        box(x-.036,x+.036,-5.65,-5.58,-.36,1.04,'wood',rail)
        box(x-.036,x+.036,-5.105,-5.033,.395,1.34,'wood',rail)
        cottage.extrude([(-5.68,.99),(-5.07,1.31),(-5.07,1.38),(-5.68,1.06)],
                        x-.046,x+.046,'wood',rail)
    box(-4.016,-3.944,-3.8,-3.73,.41,1.33,'wood',rail)
    box(-4.026,-3.934,-5.07,-3.7,1.31,1.38,'wood',rail)
    box(-2.82,-2.085,-5.108,-5.024,1.305,1.385,'wood',rail)
    box(-2.213,-2.141,-5.099,-5.027,.410,1.33,'wood',rail)
    if not lod:
        for x,y in [(-5.66,-3.86),(5.6,-3.86),(5.6,4.47),(-5.66,4.47)]:
            box(x-.044,x+.044,y-.04,y+.04,-.54,5.85-abs(y-.06)*.674,'metal',trim)
        box(-3.16,-2.78,4.25,4.43,.91,1.47,'metal','#81847e')
        box(-3.03,-2.96,4.27,4.38,-.56,.91,'metal','#797c77')
        for j in range(7):
            box(5.69,5.78,-.29,.37,3.12+j*.058,3.15+j*.058,'metal','#85847d')
    m.add(cottage,yaw=radians(32.5))
