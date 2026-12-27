"""Federal west pediment, elliptical patera and offset fanlight."""
from math import pi, sin, cos
from mesh import Mesh

NAME = 'federal_patera'
IDS = ['ma-109679_899882']


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    trim, wall, green = '#f4f1e9', '#ebe9e1', '#103932'
    # Three distinct spans, the lowest drops south behind the two-storey ell.
    for l,r,s,n,y,h,e in [(-11.77,4.9,-4.77,5.27,-.16,9.12,6.39),
                           (4.9,8.79,-4.77,5.27,.04,7.78,5.89),
                           (8.79,13.61,-4.77,.93,-2.22,5.32,3.37)]:
        box(l,r,s,n,-.74,.46,'stone','#867e74')
        a.extrude([(s,.46),(n,.46),(n,e-.14),(y,h-.14),(s,e-.14)],l,r,'clapboard',wall)
        for u,v,j,k in [(s-.18,y,e-.09,h),(y,n+.18,h,e-.09)]:
            a.extrude([(u,j-.16),(v,k-.16),(v,k),(u,j)],l-.22,r+.15,'roof_asphalt','#686a68')
            a.extrude([(u,j-.24),(v,k-.24),(v,k-.03),(u,j-.03)],l-.27,l-.219,'paint',trim)
        for edge in [s,n]:
            box(l-.12,r+.12,edge-.12,edge+.12,e-.35,e-.17,'wood',trim)
    for x,y,h in [(-4.96,1.61,9.65),(-.63,-1.59,10.19)]:
        box(x-.38,x+.38,y-.48,y+.48,7.3,h,'brick','#814f42')
        box(x-.44,x+.44,y-.54,y+.54,h,h+.16,'stone','#50483f')

    def panel(y,z,w,h,c,d=.09,slot='wood'):
        box(-11.77-d,-11.77+d*.22,y-w/2,y+w/2,z,z+h,slot,c)

    for y in (5.05,1.87,-1.19,-4.58):
        panel(y,.76,.34,5.13,trim,.13)
        panel(y,.42,.43,.34,trim,.16)
        for k in range(3):
            panel(y,5.89+.08*k,.43+.07*k,.08,trim,.16+.035*k)
    panel(.25,6.13,10.36,.2,trim,.27)
    panel(.25,6.33,10.58,.1,trim,.35)

    def opening(x,y,angle,z,w=1.03,h=1.6,shutters=False):
        f=Mesh()
        q=f.box
        q(-w/2,w/2,-.04,.01,0,h,'glass','#45545a')
        for sign in (-1,1):
            u=sign*(w/2+.04)
            if not lod:
                q(u-.047,u+.047,-.128,.018,0,h,'paint',trim)
            if shutters:
                u=sign*(w/2+.31)
                q(u-.205,u+.205,-.09,.006,0,h,'wood',green)
                if not lod:
                    for j in range(13):
                        q(u-.176,u+.176,-.108,-.09,.05+j*.117,.077+j*.117,'wood','#16463c')
        if not lod:
            for j in (0,h/2,h):
                q(-w/2-.1,w/2+.1,-.15,.024,j-.034,j+.034,'wood',trim)
            q(-.018,.018,-.081,-.041,.05,h-.05,'paint',trim)
            q(-w/2-.15,w/2+.15,-.2,0,h+.034,h+.116,'paint',trim)
        a.add(f,(x,y,z),angle)

    for y in (3.42,.32,-2.85):
        opening(-11.77,y,-pi/2,4.01,shutters=True)
        if y>0:
            opening(-11.77,y,-pi/2,1.03,shutters=True)
    for y,angle,xs in [(5.27,pi,[-9.5,-6.14,-1.1,2.23,6.71]),(-4.77,0,[-9.81,-6.92,-3.74,1.46,3.39,6.9])]:
        for x in xs:
            for z in (1.12,3.96):
                opening(x,y,angle,z,.91,1.45)
    opening(11,-4.77,0,.96,.87,1.27)
    opening(11,.93,pi,.96,.87,1.27)
    for y in (-3.32,-.55):
        opening(13.61,y,pi/2,1,.85,1.33)
    opening(8.79,3.36,pi/2,3.84,.86,1.32)

    def arch(y,z,ry,rz,arc):
        n=16 if lod else 40
        curve=[(-11.88,y+ry*cos(j*arc/n),z+rz*sin(j*arc/n)) for j in range(n+1)]
        a.poly(curve[::-1] if arc==pi else curve[:-1][::-1],'glass','#192224')
        for u,v in zip(curve,curve[1:]):
            a.tube(u,v,.066,n=5,color=trim,caps=False)
    arch(.24,7.35,1.37,.54,2*pi)
    arch(-2.85,2.78,.62,.58,pi)
    panel(-2.85,.44,1.16,2.31,trim,.107)
    for z in (1.04,1.76):
        panel(-2.85,z,.78,.67,green,.135,'glass')
    for y in (-3.47,-2.23):
        panel(y,.44,.134,2.31,trim,.18)
    panel(-2.85,2.71,1.57,.11,trim,.21)
    if not lod:
        panel(-3.78,2,.14,.33,'#3b372d',.23,'metal')
        panel(-3.78,2.06,.12,.21,'#ebd296',.245,'glass')
        a.tube((-11.88,-3.31,1.48),(-12.03,-3.31,1.48),.041,slot='metal',color='#976933')
        for t in (pi/4,pi/2,3*pi/4):
            a.tube((-11.9,-2.85,2.79),(-11.9,-2.85+.61*cos(t),2.78+.58*sin(t)),.017,color=trim)
    # Shape the three outer treads down to the south lawn.
    box(-12.65,-11.77,-3.60,-2.1,-.68,.44,'stone','#776959')
    for j in range(1,5):
        step = Mesh()
        step.box(-12.65-.32*j,-12.65-.32*(j-1),-3.60,-2.1,-.68,.44-.17*j,'stone','#776959')
        step.v = [(x,y,z+(y+2.85)*.018*j if z>-.65 else z) for x,y,z in step.v]
        a.add(step)
    m.add(a,yaw=.0238)
