"""Road-facing Cape, glazed porch and linked garage."""
from mesh import Mesh
from math import pi, radians, cos, sin

IDS = ['ma-111321_899954']
NAME = 'hadley_linked_cape'


def build(b, lod, m, pieces):
    a = radians(-146.55)
    house = Mesh()
    white, siding, roof = '#edece6', '#dadad6', '#b2aba0'
    dark, glass = '#28292a', '#39444a'
    box = house.box

    # Keep the slight differences between the two sides of the link.
    for i, (x, y) in enumerate(b['ring']):
        u, v = b['ring'][(i+1) % len(b['ring'])]
        m.poly([(x,y,-.7),(u,v,-.7),(u,v,-.44),(x,y,-.44)],'concrete','#948d82')

    def pitch(target, left, right, front, back, ridge, top, slope, wall=siding):
        def z(y):
            return top - slope*abs(y-ridge)
        target.extrude([(front,-.46+.003*left),(back,-.46+.003*left),(back,z(back)-.1),
                        (ridge,top-.1),(front,z(front)-.1)],left,right,'clapboard',wall)
        f, h = front-.19, back+.19
        for y,t in [(f,ridge),(ridge,h)]:
            profile = [(y,z(y)),(t,z(t)),(t,z(t)-.135),(y,z(y)-.135)]
            target.extrude(profile,left-.15,right+.15,'paint',white)
            target.extrude([(u,v+.035) for u,v in
                            [(y,z(y)),(t,z(t)),(t,z(t)-.045),(y,z(y)-.045)]],
                           left-.18,right+.18,'roof_asphalt',roof)
        if not lod:
            for y in (f,h):
                target.box(left-.14,right+.14,y-.05,y+.05,z(y)-.11,z(y)-.015,'metal',white)

    pitch(house,-7.78,3.06,-4.51,4.41,.04,6.76,.765)
    pitch(house,-10.50,-7.78,-4.51,.28,-2.12,4.57,.70)
    cross = Mesh()
    pitch(cross,-5.93,-2.4,-3.30,1.29,-1.04,5.28,.81)
    pitch(cross,-2.18,5.63,-10.47,-5.30,-7.98,4.59,.68)
    house.add(cross,yaw=pi/2)
    pitch(house,3.05,5.38,-1.16,1.06,-.04,3.91,.74)
    box(-7.79,-7.16,-1.85,-1.05,3.65,7.25,'brick','#874f40')
    box(-7.84,-7.11,-1.90,-1,7.25,7.40,'brick','#734438')

    def opening(x,y,w,z,h,turn=0,picture=False,door=False):
        q = Mesh()
        def bar(l,r,f,g,b,t,col=white,mat='paint'):
            q.box(l,r,f,g,b,t,mat,col)
        d=w/2
        if lod and not door:
            q.poly([(-d,-.04,z),(d,-.04,z),(d,-.04,z+h),(-d,-.04,z+h)],"glass",glass)
            bar(-d-.06,d+.06,-.065,0,z-.05,z)
            if not picture:
                bar(-d,d,-.056,-.041,z+h/2,z+h/2+.045)
            if picture:
                for k in [-1,1]:
                    bar(k*(d+.1),k*(d+.46),-.09,0,z,z+h,dark)
            house.add(q,(x,y,0),turn)
            return
        bar(-d,d,-.038,.01,z,z+h,'#969997' if door else glass,'wood' if door else 'glass')
        for k in [-1,1]:
            bar(k*d,k*(d+.083),-.135,0,z,z+h)
            if picture:
                bar(k*(d+.1),k*(d+.46),-.09,0,z,z+h,dark)
                if not lod:
                    for j in range(15):
                        bar(k*(d+.13),k*(d+.43),-.105,-.09,z+.06+j*.085,z+.08+j*.085,'#39393a')
        bar(-d-.1,d+.1,-.15,0,z-.065,z)
        bar(-d-.1,d+.1,-.15,0,z+h,z+h+.09)
        if door:
            bar(-d+.09,d-.09,-.06,-.035,z+.72,z+h-.09,glass,'glass')
            bar(d-.11,d-.05,-.16,-.03,z+.91,z+1.05,dark,'metal')
            for t in [.14,.76,1.43]:
                bar(-d+.05,d-.05,-.08,-.045,z+t,z+t+.05)
        elif not picture:
            bar(-d+.002,d-.002,-.085,-.03,z+h*.5,z+h*.5+.05)
            if not lod:
                for k in [-1,1]:
                    bar(k*w/6-.01,k*w/6+.01,-.073,-.038,z+.01,z+h-.01)
                for j in [1,3]:
                    bar(-d+.01,d-.01,-.062,-.033,z+h*j/4,z+h*j/4+.02)
        house.add(q,(x,y,0),turn)

    # One fixed light, flanked by two narrow double-hung units.
    opening(-5.36,-4.52,2.80,1.16,1.38,picture=True)
    for k in [-1,1]:
        x=-5.36+k*.81
        box(x-.047,x+.047,-4.64,-4.55,1.16,2.54,'paint',white)
        box(x+k*.047,x+k*.59,-4.61,-4.555,1.83,1.88,'paint',white)
    for x in [.59,1.49]:
        opening(x,-5.94,.71,1.16,1.4)
    for x in [-.11,2.19]:
        box(x-.19,x+.19,-6.02,-5.93,1.16,2.56,'wood',dark)
    for x in [-10,-9.14,-8.28]:
        opening(x,-4.52,.64,1.05,1.42)
    opening(-2.4,-4.52,.93,.56,2.08,door=True)
    for r,y,col in [(.36,-6.03,white),(.293,-6.055,glass)]:
        house.tube((1.04,-5.92 if r>.3 else -6.03,3.93),(1.04,y,3.93),r,n=24,color=col)
    for x in [.90,1.04,1.18]:
        box(x-.016,x+.016,-6.08,-6.05,3.69,4.17,'paint',white)
    box(.76,1.32,-6.08,-6.05,3.91,3.95,'paint',white)
    for j in range(3):
        box(-3.10,-1.70,-6.16+j*.31,-4.51,.21+.16*j-.16 if j else -.23,.21+.16*j,'concrete','#a49d91')
    for x in [-3.07,-1.73]:
        for y,z in [(-5.51,.53),(-4.64,.53)]:
            box(x-.024,x+.024,y-.025,y+.025,z,1.35,'metal',dark)
        box(x-.03,x+.03,-5.55,-4.61,1.32,1.38,'metal',dark)
    # Garage door and sloped drive lip, with a crown toward the west jamb.
    box(5.8,9.92,-2.21,-2.16,.04,2.23,'metal_panel','#bcbcb9')
    for x in [5.74,9.98]:
        box(x-.06,x+.06,-2.34,-2.18,-.13,2.36,'paint',white)
    box(5.67,10.05,-2.34,-2.18,2.23,2.37,'paint',white)
    for j in range(1,5):
        box(5.81,9.91,-2.225,-2.21,.04+j*.43,.06+j*.43,'metal','#989995')
    for l,r,z,t in [(5.8,7.86,.007,-.005),(7.86,9.92,-.005,-.037)]:
        A,B,C,D=(l,-3.68,z),(r,-3.68,t),(r,-2.18,.055),(l,-2.18,.055)
        for face in [(A,B,C),(C,D,A)]:
            house.poly(face,'concrete','#918e87')
    # Inferred rear rooms, end sash and utility fittings.
    for x in [-6.3,-3.6,.2,1.7]:
        opening(x,4.42,.96,1.10,1.32,pi)
    opening(-2,4.42,.92,.30,2.1,pi,door=True)
    for j in range(3):
        box(-2.7,-1.3,4.4,6.05-j*.32,(-.205+.16*j if j else -.6),-.045+.16*j,'concrete','#928e87')
    opening(-7.79,2.4,.86,1.2,1.31,-pi/2)
    opening(3.07,2.58,.92,1.11,1.4,pi/2)
    opening(10.48,2.6,1,.98,1,pi/2)
    opening(7.9,5.65,1.1,1,1,pi)
    if not lod:
        for x,y,h in [(-7.72,-4.72,3.13),(-10.44,-4.72,2.78),(3,4.6,3.28),(10.68,5.58,2.74)]:
            box(x-.045,x+.045,y-.04,y+.04,-.55,h,'metal',white)
        for x,y,z in [(-3.12,-4.64,2.29),(7.86,-2.31,2.63),(-1.3,4.53,1.92)]:
            box(x-.08,x+.08,y-.08,y+.08,z,z+.25,'metal',dark)
            box(x-.06,x+.06,y-.09,y+.09,z+.05,z+.20,'glass','#e7d6ae')
        box(2.3,2.64,4.40,4.57,.82,1.29,'metal','#757976')
        box(2.44,2.49,4.42,4.49,-.5,.83,'metal','#737774')
    m.add(house,yaw=a)
