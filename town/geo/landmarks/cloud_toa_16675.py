"""Front repair garage, north facing.
MEASURED  May 2024 scan, ridge 6.81 along edge 0, two 1:3 planes, cupola 8.02.
FOUND  Operator profile and testimonial photos, two office pairs, three bays,
east door and flanking windows. https://www.amherstma.gov/ArchiveCenter/ViewFile/Item/935
INFERRED  Wall inset under roof, jamb dimensions, sill levels and sign layout.
MADE UP  Unseen west and rear fittings, door panel divisions and cap vents.
"""
from math import atan2, pi
from mesh import Mesh
from letters import sign, signband

NAME = 'cloud_toa_16675'
IDS = ['toa-16675']
IVORY = '#e6e4e1'
GREEN = '#416357'
ROOF = '#426255'
WHITE = '#f7f6f0'
IRON = '#25312e'
GLASS = '#34454d'


def build(b, lod, m, pieces):
    body = Mesh()
    a, c = b['ring'][:2]
    yaw = atan2(c[1]-a[1], c[0]-a[0])
    # Along the surveyed ridge. North and south have slightly unequal runs.
    for y, h in [(-5.89, 4.87), (5.89, 4.81)]:
        body.extrude([(-.065, 6.81), (y, h), (y, h-.12), (-.065, 6.69)],
                     -8.68, 8.68, 'roof_seam', ROOF)
        if not lod:
            for j in range(-18, 19):
                x = j*.46
                body.extrude([(-.065, 6.81), (y, h), (y, h+.023), (-.065, 6.833)],
                             x-.013, x+.013, 'metal', GREEN)
    body.box(-8.69, 8.69, -.18, .05, 6.75, 6.85, 'metal', GREEN)
    body.box(-.52, .52, -.58, .46, 6.49, 7.66, 'metal_panel', IVORY)
    for j in range(4):
        l = Mesh()
        l.box(-.47, .47, -.541, -.51, 6.88, 7.56, 'metal', '#80877d')
        if not lod:
            for k in range(9):
                z = 6.91 + k*.073
                l.extrude([(-.57,z),(-.53,z+.04),(-.53,z+.065),(-.57,z+.025)],
                          -.45,.45,'metal',IVORY)
        l.box(-.49,.49,-.63,-.49,7.59,7.68,'metal',GREEN)
        l.poly([(-.63,-.63,7.68),(.63,-.63,7.68),(0,0,8.02)],'roof_seam',ROOF)
        body.add(l, (0,-.06,0), j*pi/2)

    def elevation(at, angle, width, holes, end=False):
        # x increases to the viewer's right. Depth is positive into the wall.
        w = Mesh()
        box = w.box
        top = 4.84 if end else (4.86 if angle == pi else 4.92)

        def skin(left, right, low, high):
            for base, cap, colour in [(-.58,.88,GREEN),(.88,top,IVORY)]:
                z, t = max(low,base), min(high,cap)
                if t <= z:
                    continue
                box(left,right,0,.19,z,t,'metal_panel',colour,skip='blrdu')
                if not lod:
                    for i in range(1, int(width/.305)+1):
                        x = i*.305
                        if left+.024 < x < right-.024:
                            box(x-.016,x+.016,-.019,.002,z,t,'metal',colour,skip='bdu')
            if low < .88 < high:
                box(left,right,-.036,0,.865,.905,'metal',GREEN)

        def lamp(x,z):
            box(x-.12,x+.12,-.16,0,z,z+.14,'metal',IRON)
            box(x-.095,x+.095,-.145,-.04,z-.045,z,'lit_glass','#f3e4be')

        prev = 0
        for x, span, sill, head, kind in holes:
            left, right = x-span/2, x+span/2
            skin(prev,left,-.58,top)
            skin(left,right,-.58,sill)
            skin(left,right,head,top)
            prev = right
            colour = GREEN if kind == 'bay' else WHITE
            for j in (left,right):
                box(j-.05,j+.05,-.058,.165,sill,head,'metal',colour,skip='ud')
            box(left-.05,right+.05,-.066,.16,head,head+.09,'metal',colour)
            if kind == 'window':
                box(left+.05,right-.05,-.015,.135,head-.042,head,'metal',WHITE,skip='lru')
                box(left,right,.125,.155,sill,head,'glass',GLASS)
                box(left-.065,right+.065,-.095,.14,sill-.06,sill+.03,'metal',WHITE)
                box(x-.025,x+.025,.055,.128,sill,head,'metal',WHITE)
                if not lod:
                    for j in (left+.07,right-.07):
                        box(j-.019,j+.019,.07,.138,sill,head,'metal',WHITE)
            else:
                box(left,right,.135,.17,sill,head,'metal',WHITE)
                box(left,right,-.18,.18,-.58,sill,'concrete','#ada99e')
                # Outer samples in mm, left to right as seen from outside.
                # The north wall runs west, opposite increasing ridge x.
                grades = {
                    6.61: (-200, -220, -240, -254, -262),
                    10.51: (-269, -278, -280, -288, -301),
                    14.41: (-313, -312, -310, -313, -316),
                    5.65: (-43, -47, -52, -57, -61),
                }[x]
                inner = [(left+span*j/4, -.18, sill) for j in range(5)]
                lip = [(p[0], -.92, (z+6)/1000) for p,z in zip(inner,grades)]
                def skirt(p):
                    return (p[0],p[1],-.54)
                for j in range(4):
                    a0,a1 = inner[j:j+2]
                    b0,b1 = lip[j:j+2]
                    for face in [(b0,b1,a1),(a1,a0,b0),(skirt(b0),skirt(b1),b1,b0)]:
                        w.poly(face,'concrete','#a49f94')
                for p,q in [(inner[0],lip[0]),(lip[-1],inner[-1])]:
                    w.poly([skirt(p),skirt(q),q,p],'concrete','#a49f94')
                if kind == 'bay' and not lod:
                    for k in range(1,8):
                        z = sill + k*(head-sill)/8
                        box(left+.05,right-.05,.114,.14,z-.009,z+.009,'metal','#999e98')
                    for j in (left+.22,right-.22):
                        box(j-.09,j+.09,.075,.14,sill+.45,sill+.49,'metal',IRON)
                    box(left,right,.083,.14,sill,sill+.068,'metal',IRON)
                if kind == 'entry':
                    box(x-.035,x+.035,.035,.14,sill,head,'metal',WHITE)
                    for j in (x-.36,x+.36):
                        box(j-.218,j+.218,.08,.14,sill+1.04,head-.18,'glass',GLASS)
                    if not lod:
                        box(x+.08,x+.155,.012,.136,sill+.9,sill+1.24,'metal',IRON)
                        w.tube((x+.12,-.05,sill+1),(x+.30,-.05,sill+1),.024,slot='metal',color=GREEN)
                        box(x-.155,x-.08,.012,.13,sill+.9,sill+1.24,'metal',IRON)
                        w.tube((x-.12,-.05,sill+1),(x-.30,-.05,sill+1),.024,slot='metal',color=GREEN)
                        for hinge in (.25,1.02,1.8):
                            for edge in (left+.064,right-.064):
                                box(edge-.013,edge+.013,.044,.127,sill+hinge,sill+hinge+.12,'metal',GREEN)
                        for side in (-1,1):
                            w.tube((x+side*.12,-.055,sill+1),(x+side*.12,.052,sill+1),
                                   .032,slot='metal',color=IRON)
                        box(x+.16,x+.47,.038,.14,head-.105,head-.03,'metal',IRON)
                    lamp(x,head+.3)
        skin(prev,width,-.58,top)
        if end:
            if not lod:
                for i in range(1,36):
                    x = i*.305
                    z = 6.66 - abs(x-width/2)/3
                    box(x-.016,x+.016,-.019,.002,top,z,'metal',IVORY,skip='bdu')
            peak = width/2 + (-.065 if angle > 0 else .065)
            w.poly([(0,0,top),(width,0,top),(width,0,4.98),(peak,0,6.76),(0,0,4.98)],
                   'metal_panel',IVORY)
        else:
            box(-.29,width+.29,-.395,.014,top-.16,top+.025,'metal',GREEN)
            for x in (.13,width-.13):
                box(x-.055,x+.055,-.14,0,-.5,top-.1,'metal',GREEN)
                if not lod:
                    box(x-.046,x+.046,-.35,-.04,top-.36,top-.12,'metal',GREEN)
                    for z in (.55,2.6,4.1):
                        box(x-.069,x+.069,-.148,.005,z,z+.04,'metal',IRON)
        if angle == pi:
            box(6.03,11.57,-.135,0,3.48,4.54,'metal',IRON)
            box(6.1,11.5,-.16,-.13,3.55,4.47,'paint',WHITE)
            sign(w,'MOTOR WORKS',8.8,-.16,3.93,.41,0,.018,'paint',GREEN,lod=lod)
            if not lod:
                sign(w,'EUROPEAN AUTO CENTER',8.8,-.16,3.62,.207,0,.012,'paint',IRON,lod=lod)
                signband(w,'ENGINE DIAGNOSIS',5.04,8.18,-.025,3.315,3.47,0,color=GREEN,band=WHITE,lod=lod)
                signband(w,'SERVICE A & B',1.05,3.86,-.025,2.88,3.19,0,color=GREEN,band=WHITE,lod=lod)
            for x in (2.15,14.92):
                lamp(x,4.12)
            if not lod:
                for x in (6.34,7.57,8.8,10.03,11.26):
                    w.tube((x,-.01,4.65),(x,-.61,4.77),.026,slot='metal',color=IRON)
                    w.tube((x,-.61,4.57),(x,-.61,4.77),.16,.04,slot='metal',color=IRON)
        elif angle == 0 and not lod:
            lamp(12.2,3.35)
            box(1.4,2,-.21,0,.92,1.76,'metal','#80867c')
            for x in (1.5,1.84):
                box(x-.024,x+.024,-.13,-.07,-.38,1,'metal',IRON)
            w.tube((1.7,-.2,1.45),(1.7,-.29,1.45),.12,slot='glass',color=GLASS)
        elif angle < 0 and not lod:
            box(5,6,-.06,0,4.1,4.78,'metal',IRON)
            for j in range(7):
                z = 4.13+j*.09
                box(5.04,5.96,-.11,-.055,z,z+.05,'metal',GREEN)
        body.add(w,at,angle)

    elevation((8.38,5.49,0),pi,16.76,[
        (1.36,1.38,1.16,2.22,'window'),(3.56,1.38,1.16,2.22,'window'),
        (6.61,3.2,-.13,3.22,'bay'),(10.51,3.2,-.2,3.22,'bay'),
        (14.41,3.2,-.207,3.22,'bay')])
    elevation((8.38,-5.49,0),pi/2,10.98,[
        (2.45,1.33,1.21,2.24,'window'),(5.65,1.54,-.02,2.08,'entry'),
        (9.19,1.43,1.19,2.25,'window')],True)
    elevation((-8.38,-5.49,0),0,16.76,[])
    elevation((-8.38,5.49,0),-pi/2,10.98,[],True)
    m.add(body,yaw=yaw)
