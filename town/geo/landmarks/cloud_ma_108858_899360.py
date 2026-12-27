"""JJ Brothers, Hadley.
MEASURED  2024 transverse section, asymmetric south pitch and low west shed.
FOUND  Yellow vertical boards, display pane, utilities, vents and sign from
https://www.restaurantji.com/ma/hadley/jj-brothers-tacos-and-market-/photos/
INFERRED  South entry from approach. MADE UP  Unseen openings, fixtures and rear.
"""
from math import atan2, pi
from mesh import Mesh
from letters import sign

NAME = 'cloud_ma_108858_899360'
IDS = ['ma-108858_899360']
W = '#eee9de'
Y = '#ffc656'
R = '#866c45'
D = '#393534'
G = '#292f32'


def build(b, lod, m, pieces):
    # Face west. The right end of the storefront is the south passage.
    a = Mesh()
    box = a.box
    def panel(x, X, y, z, Z, color, slot='paint', depth=.06):
        box(x, X, y, y+depth, z, Z, slot, color)

    def pipe(p, q, radius=.035, color=W):
        a.tube(p, q, radius, n=8, color=color)

    def roof(p, q, start, end):
        x,z = p
        X,Z = q
        face = [(x,start,z),(X,start,Z),(X,end,Z),(x,end,z)]
        a.poly(face,'roof_asphalt',R)
        bottom = [(u,v,h-.13) for u,v,h in face]
        a.poly(bottom[::-1],'paint',W)
        for i in range(4):
            j = (i+1)%4
            a.poly([bottom[i],bottom[j],face[j],face[i]],'paint',W)

    def frame(x, X, y, z, Z):
        panel(x+.04,X-.04,y+.10,z+.04,Z-.04,G,'glass',.025)
        for u in [x,X-.064]:
            panel(u,u+.064,y-.04,z,Z,"#ffefd7",depth=.16)
        for h in [z,Z-.065]:
            panel(x+.064,X-.064,y-.04,h,h+.065,"#ffefd7",depth=.16)
        panel(x-.03,X+.03,y-.08,z-.05,z+.009,"#ffefd7",depth=.21)

    # Perimeter base and west display opening.
    box(-5.82,5.82,-7.68,7.68,-.62,.29,'concrete','#aaa08c')
    for l,r,h,H in [(-5.82,-1.56,.29,2.64),(.99,5.82,.29,2.64),
                    (-1.56,.99,.29,.45),(-1.56,.99,2.36,2.64)]:
        panel(max(l,-5.66),min(r,5.66),-7.69,h,H,Y,'paint',.17)
    frame(-1.56,.99,-7.69,.45,2.36)
    panel(-1.49,.92,-7.617,1.22,1.31,'#886445','wood')
    panel(2.88,3.86,-7.74,1.44,2.05,'#241f21')
    # Roof planes, across the long gable and the shallower south run.
    profile = [(-6.04,2.98),(-.85,5.44),(3.42,3.34),(6.04,2.87)]
    for p,q in zip(profile,profile[1:]):
        roof(p,q,-3.85,7.91)
    for y,reverse in [(-3.72,False),(7.704,True)]:
        pts = [(-5.82,y,2.69),(5.82,y,2.69),(5.82,y,2.87),
               (3.42,y,3.29),(-.85,y,5.39),(-5.82,y,3.02)]
        a.poly(pts[::-1] if reverse else pts,'paint',Y)
    panel(-5.66,5.66,7.52,.29,2.71,Y,'paint',.17)
    # Sloped shed and its tapered cheeks.
    a.extrude([(-7.99,2.57),(-3.66,3.23),(-3.66,3.36),(-7.99,2.70)],
              -5.99,5.99,'roof_asphalt',R)
    panel(-6,6,-8.01,2.54,2.69,W)
    for side in [-1,1]:
        x = side*5.82
        pts = [(x,-7.69,2.59),(x,-3.7,2.59),(x,-3.7,3.28),(x,-7.69,2.63)]
        a.poly(pts[::side],'paint',Y)
        # Shafts below the two eaves, split around the south entrance.
        for y,v in ([(-7.69,-2.9),(-1.7,7.69)] if side>0 else [(-7.69,7.69)]):
            box(x,x-side*.16,y,v,.29,2.59,'paint',Y)
        box(x,x-side*.16,-3.7,7.69,2.59,2.85 if side>0 else 2.99,'paint',Y)
        box(x+side*.04,x-side*.18,-7.75,-7.58,.25,2.57,'paint',W)
        box(x+side*.04,x-side*.18,7.58,7.75,.25,2.87,'paint',W)
    box(5.66,5.82,-2.9,-1.7,2.40,2.59,'paint',Y)
    box(5.62,5.68,-2.91,-1.69,.28,2.41,'metal_panel',D)
    box(5.69,5.71,-2.77,-1.83,.59,2.28,'glass',G)
    for y in [-2.89,-1.79]:
        box(5.64,5.89,y,y+.09,.27,2.37,'paint',W)
    box(5.61,5.91,-2.92,-1.68,2.37,2.46,'paint',W)
    # Inferred south approach. Keep the landing level and bury the toe
    # just below the sampled game ground (-.017 to -.027 m at x=8).
    approach = Mesh()
    approach.extrude([(5.79,-.23),(8.0,-.23),(8.0,-.035),
                      (6.67,.27),(5.79,.27)],1.53,3.07,'concrete','#b9af9e')
    a.add(approach,yaw=-pi/2)
    # High louvre above the display and free-standing board on the shed.
    panel(-1.15,-.55,-3.77,4.28,4.91,W)
    panel(-1.09,-.61,-3.785,4.32,4.83,D)
    for x in [-2.14,-1.19,-.24,.71,1.66]:
        panel(x,x+.045,-6.97,2.84,3.46,D,'metal')
    panel(-2.19,1.75,-7.03,3.02,3.95,W,depth=.105)
    sign(a,'JJ BROTHERS TACOS',-.22,-7.03,3.41,.25,depth=.02,color='#b62d36',lod=lod)
    sign(a,'& MARKET',-.22,-7.03,3.15,.15,depth=.02,color='#185c3b',lod=lod)
    if not lod:
        for side in [-1,1]:
            for i in range(1,70):
                y = -7.6+.216*i
                if side>0 and -3.1<y<-1.5:
                    continue
                x = side*5.82
                box(x-side*.02,x+side*.009,y,y+.012,.31,2.56 if y<-3.7 else 2.78,'paint','#daa63c')
        for i in range(37):
            x = -5.49+i*.304
            pipe((x,-7.89,2.57),(x,-7.89,2.44),.013,D)
            pipe((x,-7.89,2.45),(x,-7.89,2.40),.026,W)
        # Round exhaust visible around the right corner in the oblique photo.
        pipe((5.79,-5.88,1.52),(6.08,-5.88,1.52),.24,'#aaa9a1')
        pipe((6.08,-5.88,1.52),(6.13,-5.88,1.52),.20,D)
        for i in range(5):
            h = 1.39+.06*i
            box(6.12,6.15,-6.02,-5.74,h,h+.022,'metal','#b5afa4')
        panel(-.68,.12,-7.65,1.73,2.03,D,depth=.024)
        sign(a,'OPEN',-.28,-7.65,1.81,.14,depth=.01,color=W)
        for i in range(52):
            x = -2.19+i*.0757
            for h in [3.02,3.88]:
                panel(x,x+.075,-7.043,h,h+.067,
                      ['#bb3639','#d68e25','#23754c','#30658c'][i%4],depth=.014)
        for i in range(1,55):
            x = -5.82+i*.211
            if not -1.6<x<1.05:
                panel(x,x+.012,-7.701,.3,2.55,'#b98c37','wood',.014)
        for h in [4.38,4.51,4.64,4.77]:
            panel(-1.1,-.6,-3.83,h,h+.035,W)
        for x in [-5.69,5.69]:
            pipe((x,-7.83,.17),(x,-7.83,2.44),.055)
            pipe((x,-7.83,2.44),(x,-8,2.58),.055)
            pipe((x,-7.83,.17),(x,-8.03,.11),.055)
        panel(-5.4,-5.06,-7.84,1.05,1.52,W,'metal',.16)
        pipe((-5.23,-7.86,1.35),(-5.23,-7.96,1.35),.12,'#85857e')
        for x in [-5.25,-4.65]:
            pipe((x,-7.8,-.2),(x,-7.8,1.06 if x<-5 else .61),.043)
        for x in [2.64,2.94]:
            pipe((x,-5.36,3.03),(x,-5.36,3.76),.046,D)
        pipe((4.72,-4.56,3.16),(4.72,-4.56,3.55),.196,'#8a8985')
        pipe((4.72,-4.56,3.53),(4.72,-4.56,3.61),.23,'#b3aca0')
        pipe((-4.55,-5.2,3.11),(-4.55,-5.2,3.75),.034,D)
        pipe((-4.55,-5.2,3.7),(-4.55,-5.26,3.81),.33,'#9c9d99')
        pipe((5.86,-2.66,1.1),(5.86,-2.66,1.46),.019)
        for z in [1.1,1.46]:
            pipe((5.68,-2.66,z),(5.86,-2.66,z),.019)
        box(5.83,5.93,-2.91,-1.69,.27,.32,'metal','#98978b')
        box(5.71,5.75,-2.77,-1.83,.62,.69,'metal',D)
        box(5.71,5.75,-2.77,-1.83,2.16,2.22,'metal',D)
        box(5.8,5.99,-1.51,-1.32,2.13,2.4,'metal',D)
        box(5.96,6,-1.49,-1.34,2.16,2.34,'paint',W)
        # Service side faces east into the narrow gap.
        panel(1.7,2.8,7.69,.23,2.37,'#746754','metal_panel')
        for x in [1.69,2.78]:
            panel(x,x+.06,7.72,.24,2.4,W)
        pipe((1.88,7.74,1.22),(1.88,7.83,1.22),.044,D)
        panel(-3.2,-2.32,7.7,1.6,2.18,D)
        for i in range(6):
            panel(-3.2,-2.32,7.75,1.61+i*.09,1.65+i*.09,'#a99d85')
        for y in [.2,1.38,4.6]:
            box(-5.91,-5.79,y,y+.94,1.18,2.29,'paint',W)
            box(-5.93,-5.91,y+.06,y+.88,1.25,2.22,'glass',G)
            box(-5.96,-5.93,y+.06,y+.88,1.74,1.79,'paint',W)
    m.add(a,yaw=atan2(-15.39,.86))
