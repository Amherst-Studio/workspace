"""Hip roof with glazed south porch. Evidence, measurements and designed elevations in out/research/toa-9619.md."""
NAME = 'cloud_toa_9619'
IDS = ['toa-9619']
wall, trim, roof, leaf, glass = '#f8eccb #f3f1df #aba9a4 #203e32 #354552'.split()

from mesh import Mesh
from math import pi, sin, cos

def build(b, lod, target, pieces):
    m = Mesh()
    box = m.box
    def slab(points, depth=.15, material='roof_asphalt', tone=roof):
        low = [(x,y,z-depth) for x,y,z in points]
        m.poly(points, material, tone)
        m.poly(low[::-1], 'paint', trim)
        for j,a in enumerate(points):
            k = (j+1)%len(points)
            m.poly([low[j],low[k],points[k],a], 'paint', trim)

    def block(x,X,y,Y,h):
        box(x,X,y,Y,-1.28,.42,'concrete','#88837b','u')
        box(x,X,y,Y,.42,h,'clapboard',wall,'d')

    def opening(x,y,z,w,h,angle=0,door=False,bays=1):
        f = Mesh()
        def part(l,r,d,D,a,b,c=trim,slot='paint'):
            f.box(l,r,-D,-d,a,b,slot,c,'b' if not lod else 'bdulr')
        a = w/2
        part(-a,a,-.012,.035,.012,h-.012,leaf if door else glass,'wood' if door else 'glass')
        for u in [-a,a]:
            part(u-.057,u+.057,-.024,.145,0,h)
        part(-a-.09,a+.09,-.015,.18,h,h+.105)
        part(-a-.08,a+.08,-.02,.21,-.07,0)
        if not lod:
            for i in range(1,bays):
                u = -a+i*w/bays
                part(u-.044,u+.044,.014,.12,.008,h-.048)
            if door:
                part(-a+.12,a-.12,.032,.055,.91,h-.14,glass,'glass')
                for u in [-.18,.18]:
                    part(u-.135,u+.135,.03,.067,.14,.76,leaf,'wood')
                part(a-.16,a-.085,.03,.11,.83,1.07,'#aa9062','metal')
                f.tube((a-.12,-.1,.95),(a-.12,-.18,.95),.04,slot='metal',color='#c5aa79')
            else:
                part(-a,a,.02,.102,h*.48,h*.48+.048)
                part(-a,a,.02,.085,h-.05,h-.008)
                for i in range(bays):
                    u = -a+(i+.5)*w/bays
                    part(u-.013,u+.013,.03,.062,.03,h-.06)
        m.add(f,(x,y,z),angle)

    block(-5.08,5.52,-7.65,4.8,6.88)
    # Hip with a short longitudinal ridge
    a,b1,c,d = [(-5.55,-8.15,6.54),(6,-8.15,6.54),(6,5.28,6.54),(-5.55,5.28,6.54)]
    e,f = (.17,-2.22,11.05),(.17,-.48,11.05)
    for p in ([a,b1,e],[b1,c,f,e],[c,d,f],[d,a,e,f]):
        slab(p,.22)
    for x,X,y,Y in [(-5.07,.64,6.46,8.97),(-5.07,3.32,4.78,6.46)]:
        block(x,X,y,Y,3.29)
        m.extrude([(y,3.3),(Y,3.3),(Y,4.24-.19*(Y-4.8)),(y,4.24-.19*(y-4.8))],x,X,'clapboard',wall)
    for x,X,y,Y in [(-5.37,.96,6.82,9.38),(-5.37,3.62,4.76,6.82)]:
        slab([(u,v,4.39-.19*(v-4.8)) for u,v in [(x,y),(X,y),(X,Y),(x,Y)]])
    # Dormer and flared cap
    box(-1.32,1.56,-7.31,-3.3,6.85,9.31,'clapboard',wall)
    for j in [-.78,.12,1.02]:
        opening(j,-7.31,7.7,.78,1.42)
    h=(-1.68,-7.65,9.42),(1.92,-7.65,9.42),(1.92,-3.5,9.42),(-1.68,-3.5,9.42)
    for j in range(4):
        slab([h[j-1],h[j],(.12,-5.59,10.55)])
    box(4.02,4.77,-3.55,-2.82,7.1,11.21,'brick','#884e3d')
    box(3.96,4.83,-3.62,-2.75,11.17,11.34,'brick','#704336')
    # Sunroom
    # Short dormers centred over the east and south slopes
    box(1.7,5.13,-2.13,.31,6.96,9.13,'clapboard',wall)
    m.extrude([(-2.13,9.1),(-.95,10.02),(.31,9.1)],1.7,5.13,'clapboard',wall)
    for y,z,Y,Z in [(-2.38,9.09,-.95,10.23),(-.95,10.23,.56,9.09)]:
        slab([(1.69,y,z),(5.35,y,z),(5.35,Y,Z),(1.69,Y,Z)])
    opening(5.13,-.95,7.41,1.84,1.43,pi/2,bays=2)
    slab([(-1.64,1,9.97),(1.46,1,9.97),(1.46,4,9.38),(-1.64,4,9.38)])
    m.extrude([(1.26,7.31),(3.84,7.31),(3.84,9.27),(1.26,9.79)],-1.46,1.28,'clapboard',wall)
    opening(-.09,3.84,7.6,2.14,1.39,pi,bays=3)
    box(5.51,8.18,-7.57,-.26,-.6,3.82,'clapboard',trim)
    box(5.49,8.4,-7.76,-.12,3.8,4,'roof_membrane','#bcbab2')
    opening(6.85,-7.57,.96,2.14,2.33,bays=3)
    for y in [-6.25,-3.93,-1.61]:
        opening(8.18,y,.98,2.05,2.29,pi/2,bays=3)
    for x in [5.66,6.88,8.1]:
        box(x-.07,x+.07,-7.65,-7.5,4,4.64,'wood',trim)
    box(5.51,8.18,-7.68,-7.48,4.6,4.71,'wood',trim)
    if not lod:
        for j in range(14):
            x=5.75+j*.17
            box(x,x+.05,-7.61,-7.55,4,4.61,'wood',trim)
    for x in [-1.8,2.61]:
        opening(x,-7.65,4.48,1.15,1.74)
        for u in (x-1.1,x+.66):
            box(u,u+.44,-7.77,-7.64,4.43,6.26,'wood',leaf)
    opening(-4.13,-7.65,2,.9,1.19)
    opening(2.6,-7.65,1.43,3.02,1.81,bays=3)
    for x in [.49,4.23]:
        box(x,x+.44,-7.78,-7.64,1.41,3.3,'wood',leaf)
    for x in [-4,-1.92,.64,3.93]:
        opening(x,4.8,4.55,1.08,1.58,pi)
    for y in [-5.92,-2.1,.72,3.44]:
        opening(-5.08,y,4.54,1.06,1.64,-pi/2)
        opening(5.52,y,4.54,.98,1.61,pi/2)
        opening(-5.08,y,1.34,1.07,1.73,-pi/2)
    opening(5.52,3.94,1.32,.8,1.6,pi/2)
    for x in [-3.98,-2.32,-.6]:
        opening(x,8.97,.93,1.12,1.44,pi)
    opening(1.98,6.46,1.05,1.33,1.49,pi)
    # Split the tread along its centre. Each station rises uniformly
    # from its surveyed toe height to the same level landing.
    opening(3.32,5.64,.411,.95,2.07,pi/2,True)
    box(3.3,4.48,5.01,6.34,-.75,.38,'concrete','#999790')
    side = [(5.01,-.077),(5.675,-.095),(6.34,-.110)]
    for step in (1,2):
        for (y,a),(Y,b) in zip(side,side[1:]):
            m.extrude([(y,-.75),(Y,-.75),(Y,.38+(b-.38)*step/3),
                       (y,.38+(a-.38)*step/3)],4.18+.3*step,4.48+.3*step,
                      'concrete','#999790')
    # Entry, sidelights, entablature and stairs
    opening(-1.8,-7.65,.84,1.09,2.28,door=True)
    for x in [-2.58,-1.02]:
        opening(x,-7.65,1.14,.21,1.96)
    box(-3.03,-.57,-8.78,-7.63,-.4,.81,'wood',leaf)
    front = [(-3.03,-.235),(-1.8,-.217),(-.57,-.177)]
    flight = Mesh()
    for step in range(1,6):
        for (x,a),(X,b) in zip(front,front[1:]):
            flight.extrude([(-X,-.4),(-x,-.4),(-x,.81+(a-.81)*step/6),
                            (-X,.81+(b-.81)*step/6)],-8.78-.30*step,-8.48-.30*step,
                           'wood',leaf)
    m.add(flight,yaw=pi/2)
    for x in [-3.01,-.59]:
        box(x-.108,x+.108,-8.76,-8.54,.75,3.6,'wood',trim)
        box(x-.15,x+.15,-8.8,-8.5,3.31,3.55,'wood',trim)
        box(x-.061,x+.061,-10.3,-10.17,-.29,1.02,'wood',trim)
        m.tube((x,-10.25,.85),(x,-8.65,1.67),.056,n=6,color=trim)
        if not lod:
            for j in range(9):
                y=-10.12+j*.158
                box(x-.025,x+.025,y,y+.05,-.09+.082*j,.94+.084*j,'wood',trim)
    box(-3.36,-.24,-9,-7.62,3.49,3.83,'wood',trim)
    box(-3.42,-.18,-9.08,-7.61,3.82,3.91,'metal','#a3aaa3')
    for x in [-3.17,-.43]:
        box(x-.065,x+.065,-8.88,-8.75,3.9,4.4,'wood',trim)
    box(-3.26,-.34,-8.9,-8.72,4.35,4.46,'wood',trim)
    if not lod:
        for j in range(14):
            x=-3.06+j*.19
            box(x,x+.042,-8.84,-8.78,3.9,4.37,"wood",trim)
        for x in [-2.85,-.75]:
            box(x-.07,x+.07,-7.89,-7.63,2.35,2.59,"metal",leaf)
            box(x-.055,x+.055,-7.91,-7.87,2.39,2.55,"lit_glass","#ffeac4")
    target.add(m,yaw=-1.3285555)
