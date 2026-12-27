"""Cross gables and stacked bays. Evidence, measurements and designed elevations in out/research/toa-9710.md."""
NAME = 'cloud_toa_9710'
IDS = ['toa-9710']
wall, trim, roof, leaf, glass = '#a49c6d #f2ebdc #858381 #54362b #354552'.split()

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
        box(x,X,y,Y,-1.28,.57,'concrete','#88837b','u')
        box(x,X,y,Y,.57,h,'clapboard',wall,'d')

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
                part(-a,a,.02,.102,h*.51,h*.51+.064)
                part(-a,a,.02,.085,h-.05,h-.008)
                for i in range(bays):
                    u = -a+(i+.5)*w/bays
                    part(u-.013,u+.013,.03,.062,.06,h*.5)
        m.add(f,(x,y,z),angle)

    # Long front gable and transverse south ridge
    block(-6.85,-1.89,-8.47,.91,6.13)
    def longitudinal(l,r,y,Y,x,h,p):
        q=Mesh()
        q.extrude([(-r,h-p*(r-x)-.18),(-x,h-.18),(-l,h-p*(x-l)-.18),
                   (-l,6.13 if h>7 else 4.72),(-r,6.13 if h>7 else 4.72)],y,Y,'clapboard',wall)
        m.add(q,yaw=pi/2)
        for u,v in [(l-.32,x),(x,r+.32)]:
            slab([(a,b,h-p*abs(a-x)) for a,b in [(u,y-.34),(v,y-.34),(v,Y+.32),(u,Y+.32)]],.19)
    longitudinal(-6.85,-1.89,-8.47,.91,-4.08,7.89,.51)
    block(-1.92,5.26,-6.83,-.85,6.26)
    m.extrude([(-6.83,6.26),(-3.89,7.76),(-.85,6.26)],-3.91,5.26,'clapboard',wall)
    for a,d in [(-7.21,-3.89),(-3.89,-.53)]:
        slab([(x,y,7.91-.51*abs(y+3.89)) for x,y in [(-3.91,a),(5.65,a),(5.65,d),(-3.91,d)]],.19)
    # Recessed link, bright low-pitch roof and steeper east end
    block(-2.04,3.39,-.88,9.27,6.16)
    block(3.38,4.96,-.84,2.99,3.30)
    slab([(3.28,-.92,4.25),(5.21,-.92,3.46),(5.21,3.25,3.46),(3.28,3.25,4.25)])
    cheek=Mesh()
    cheek.extrude([(-4.96,3.3),(-4.96,3.42),(-3.39,4.07),(-3.39,3.3)],-.84,2.99,"clapboard",wall)
    m.add(cheek,yaw=pi/2)
    edge=Mesh()
    edge.extrude([(-3.39,6.16),(-3.39,6.24),(-.92,6.44),(2.04,6.2),(2.04,6.16)],-.88,9.27,"clapboard",wall)
    m.add(edge,yaw=pi/2)
    for l,r in [(-2.23,.92),(.92,3.61)]:
        slab([(a,d,6.62-.079*abs(a-.92)) for a,d in [(l,-1.71),(r,-1.71),(r,9.44),(l,9.44)]],.19,'roof_membrane','#e2dfd4')
    block(-2.03,3.38,9.26,13.52,4.72)
    longitudinal(-2.03,3.38,9.26,13.52,.71,6.6,.62)
    box(2.74,3.33,-5.62,-5.08,6.55,9.54,'brick','#8a4e38')
    box(2.7,3.37,-5.66,-5.04,9.51,9.69,'brick','#744634')
    # Two storeys of three-sided projecting windows
    def bay(x,y,yaw,w):
        q=Mesh()
        for z in [.53,3.37]:
            q.box(-w,w,-.78,.02,z,z+.36,'wood',trim)
            q.box(-w,w,-.74,.015,z+.35,z+2.84,'paint','#eee6d4')
            q.box(-w-.08,w+.08,-.86,.07,z+2.74,z+2.88,'paint',trim)
            for u in [-w*.48,w*.48]:
                opening(x+u*cos(yaw)+.74*sin(yaw),y+u*sin(yaw)-.74*cos(yaw),z+.52,w*.74,1.99,yaw)
            for v in [-1,1]:
                opening(x+v*w*cos(yaw)+.39*sin(yaw),y+v*w*sin(yaw)-.39*cos(yaw),z+.55,.49,1.94,yaw+v*pi/2)
        q.box(-w+.04,w-.04,-.71,.03,-.81,.54,'brick','#865844')
        q.box(-w-.11,w+.11,-.93,.07,6.25,6.38,'metal','#827868')
        m.add(q,(x,y,0),yaw)
    bay(5.26,-4.04,pi/2,1.08)
    bay(-4.36,-8.47,0,1.68)
    for x in [-.42,1.77,4.09]:
        opening(x,-6.83,4.13,.91,1.78)
    opening(.14,-6.83,.65,1.04,2.29,door=True)
    opening(2.83,-6.83,1.17,1.39,1.86,bays=2)
    for z in [1.28,4.22]:
        for y in [-6.76,-4.16,-1.16]:
            opening(-6.85,y,z,.93,1.58,-pi/2)
        for x in [-5.64,-3.48]:
            opening(x,.91,z,1,1.59,pi)
        for y in [2.45,5.23,8.06]:
            opening(-2.04,y,z,.97,1.5,-pi/2)
        for y in [4.53,6.43,8.42]:
            opening(3.39,y,z,.82,1.49,pi/2)
        opening(5.26,-1.8,z,.69,1.37,pi/2)
    opening(4.96,1.62,1.43,1.17,1.16,pi/2)
    for x in [.55,2.18]:
        opening(x,13.52,1.14,1.05,1.5,pi)
    opening(-1.18,13.52,.215,.93,2.12,pi,True)
    for j in range(3):
        box(-1.85,-.48,13.51 if not j else 14.29+.29*j,14.58+.29*j,-.76,.19-.163*j,'concrete','#918f88')
    for y in [10.62,12.32]:
        opening(3.38,y,1.12,.9,1.62,pi/2)
        opening(-2.03,y,1.16,.83,1.46,-pi/2)
    # Treated porch floor with a clear stair bay
    box(-1.88,5.22,-9.35,-6.81,.31,.6,'wood','#776552')
    box(-1.85,5.17,-9.26,-6.82,-.83,.32,'wood','#544237')
    slab([(-2.05,-9.56,3.73),(5.43,-9.56,3.73),(5.43,-6.8,4.07),(-2.05,-6.8,4.07)],.22,'metal','#a1998b')
    for j in range(5):
        box(-.73,1.01,-9.64-j*.29,-9.35-j*.29,-.66,.444-.156*j,'wood','#796b57')
    box(-1.91,5.21,-9.31,-9.09,3.39,3.63,"wood",trim)
    for x in [-1.71,-.8,1.09,3.1,5.04]:
        box(x-.064,x+.064,-9.26,-9.13,.58,3.56,'wood',trim)
        if not lod:
            for z,r in [(.6,.105),(1.36,.095),(3.04,.09),(3.37,.117)]:
                box(x-r,x+r,-9.2-r,-9.2+r,z,z+.12,'wood',trim)
            for dx in [-.32,.32]:
                m.tube((x,-9.19,3.11),(x+dx,-9.19,3.48),.037,n=6,color=trim)
    for a,d in [(-1.73,-.8),(1.09,5.04)]:
        for z in [.73,1.51]:
            box(a,d,-9.27,-9.12,z,z+.086,'wood',trim)
        if not lod:
            for j in range(int((d-a)/.103)):
                u=a+.065+j*.103
                box(u,u+.037,-9.22,-9.17,.78,1.51,'wood',trim)
    for z in [.68,1.46]:
        box(4.99,5.11,-9.18,-6.79,z,z+.09,'wood',trim)
    if not lod:
        for x in [-.53,.81]:
            box(x-.09,x+.09,-7.07,-6.82,2.31,2.64,'metal','#59483a')
            box(x-.06,x+.06,-7.09,-7.05,2.36,2.58,'lit_glass','#e7d7ad')
        for j in range(51):
            x=-1.62+j*.13
            box(x,x+.043,-9.25,-9.15,3.24,3.46,'wood',trim)
        for j in range(9):
            box(5.25,5.32,-4.52,-3.56,6.61+j*.054,6.64+j*.054,'wood',trim)
        for z in [1.28,1.73]:
            box(5.23,5.4,-6.43,-6.13,z,z+.32,'metal','#928e82')
        m.tube((5.33,-6.26,-.55),(5.33,-6.26,2),.041,slot='metal',color='#a09883')
        for j in range(21):
            y=-9.045+j*.106
            box(5.02,5.07,y,y+.039,.76,1.52,'wood',trim)
    target.add(m,yaw=-1.34034367)
