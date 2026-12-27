"""1713 West Street house. Tour p.33 west facade and porch, scan ridges and stacks, inferred ell fenestration."""
import math
from mesh import Mesh

IDS = ["ma-109668_900007"]
NAME = "cloud_ma-109668_900007"


def build(b, lod, m, pieces):
    house = Mesh()
    siding, white, shutter = '#e8dfd2', '#f3efe6', '#0b1110'
    roof, glass, brick = '#805f43', '#485158', '#61221e'

    def wall(at, angle, width, h, bays, front=False, screens=False):
        f = Mesh()
        f.box(0,width,0,.13,-1.2,.26,'stone','#897e70',skip='lru')
        f.box(0,width,0,.13,.26,h,'clapboard',siding,skip='lrd')
        f.box(-.025,width+.025,-.095,.01,h-.21,h-.04,'paint',white)
        if not lod and not screens:
            for t in (.075,width-.075):
                f.box(t-.07,t+.07,-.055,.046,.24,h-.15,'wood',white,skip='d')
        for x,z in bays:
            w = .47 if front else .43
            top = z+(1.55 if front else 1.32)
            f.box(x-w,x+w,-.042,.01,z,top,'glass',glass)
            if front:
                for d in (-1,1):
                    u=x+d*(w+.29)
                    f.box(u-.205,u+.205,-.087,.015,z-.015,top+.015,'paint',shutter)
                    if not lod:
                        for j in range(1,14):
                            f.box(u-.17,u+.17,-.104,-.08,z+j*.109,z+j*.109+.028,'paint','#0c1010')
            if lod:
                continue
            for u in (x-w-.033,x+w+.033):
                f.box(u-.04,u+.04,-.121,.024,z-.02,top+.085,'wood',white)
            f.box(x-w-.115,x+w+.115,-.175,.03,z-.087,z,'paint',white)
            f.box(x-w-.09,x+w+.09,-.135,.018,top,top+.1,'wood',white)
            for j in range(1,6):
                mid=z+(top-z)*j/6
                r=.035 if j==3 else .011
                f.box(x-w,x+w,-.084,-.033,mid-r,mid+r,'wood',white)
            for u in (x-w/3,x+w/3):
                f.box(u-.011,u+.011,-.072,-.025,z+.01,top-.01,'wood',white)
        if screens:
            for z in (.29,3.09):
                for j in range(4):
                    l,r=width*j/4,width*(j+1)/4
                    f.box(l+.06,r-.06,-.039,.01,z+.61,z+2.42,'glass','#787b77')
                    if not lod:
                        f.box(l,l+.115,-.103,.035,z,z+2.49,'wood',white)
                        f.box(l,r,-.12,.03,z+.56,z+.65,'wood',white,skip='lr')
                        f.box((l+r)/2-.02,(l+r)/2+.02,-.08,-.025,z+.64,z+2.43,'wood',white)
                        for k in range(1,7):
                            t=l+k*(r-l)/7
                            f.box(t-.02,t+.02,-.07,.01,z,z+.56,'wood',white)
        if front:
            x=6.86
            f.box(x-.56,x+.56,-.049,.035,.24,2.32,'wood',white)
            f.box(x-.51,x+.51,-.068,.011,2.32,2.55,'glass',glass)
            f.box(x-1.24,x+1.24,-.29,.045,2.6,2.79,'wood',white)
            f.box(x-1.04,x+1.04,-.97,.12,-.58,.13,'stone','#948f87')
            f.box(x-.97,x+.97,-.6,.06,.13,.27,'stone','#aea598')
            for d in (-1,1):
                u=x+d*.76
                f.box(u-.17,u+.17,-.18,.04,.27,2.61,'wood',white)
                if not lod:
                    for z in (.3,2.42):
                        f.box(u-.21,u+.21,-.235,.02,z,z+.16,'wood',white)
                    for z,h in ((.39,.54),(1.04,.67),(1.82,.35)):
                        v=x+d*.25
                        f.box(v-.192,v+.192,-.084,-.04,z,z+h,'wood','#e7e4dc')
                    v=x+d*1.29
                    f.box(v-.074,v+.074,-.23,.015,1.81,2.12,'metal',shutter)
                    f.box(v-.058,v+.058,-.254,-.21,1.86,2.07,'lit_glass','#e3cf9c')
                    f.lathe([(.15,2.12),(.027,2.23)],center=(v,-.16),slot='metal',color=shutter)
                    f.box(x+d*.51,x+d*.15,-.194,-.04,3.13,3.245,'wood',white)
                    f.tube((x+d*.4,-.235,3.12),(x+d*.4,-.156,3.12),.112,slot='wood',color=white)
                    f.tube((x+d*.92,-.15,2.8),(x+d*.49,-.15,3.23),.1,n=4,slot='wood',color=white)
            if not lod:
                for j in range(-2,3):
                    u=x+j*.2
                    f.box(u-.018,u+.018,-.09,-.05,2.33,2.57,'wood',white)
                f.box(x+.44,x+.49,-.167,-.04,1.07,1.33,'metal','#685037')
                f.box(x-.12,x+.12,-.21,.04,2.78,3.23,'wood',white)
        house.add(f,(*at,0),angle)

    west, north, east = -math.pi/2, math.pi, math.pi/2
    wall((-8.38,9.07),west,14,5.8,[(x,z) for z in (.92,3.7)
        for x in (2.13,4.18,6.86,9.54,11.59) if z>1 or x!=6.86],True)
    wall((-1.04,9.07),north,7.34,5.8,[(x,z) for x in (2.19,4.86) for z in (.92,3.76)])
    wall((-1.04,5.9),east,3.17,5.8,[(1.57,.88),(1.57,3.75)])
    wall((-8.38,-4.93),0,7.34,5.8,[(.7,1.03)])
    # Main ridge and unequal pitches, with the original long brick stack.
    for y,d in ((9.07,1),(-4.93,-1)):
        g=[(-8.38,y,5.8),(-1.04,y,5.8),(-4.16,y,8.4)]
        house.poly(g[::-1] if d>0 else g,'clapboard',siding)
        if d>0:
            house.box(-4.55,-3.77,y,y+.065,6.26,7.31,'glass',glass)
    for x,h in ((-8.65,5.58),(-.84,5.43)):
        a=(-4.16,-5.15,8.43)
        c=(x,-5.15,h)
        p=[a,c,(x,9.3,h),(-4.16,9.3,8.43)]
        house.poly(p if x> -4 else p[::-1],'roof_asphalt',roof)
        for y in (-5.15,9.3):
            house.tube((-4.16,y,8.39),(x,y,h-.04),.099,n=4,slot='wood',color=white)
        house.box(x-.042,x+.042,-5.16,9.31,h-.13,h+.008,'wood',white)
    # Two tiers of screens under the shallow south extension.
    wall((-7.87,-4.93),west,4.04,5.69,[],screens=True)
    wall((-7.87,-8.97),0,7.03,5.69,[],screens=True)
    wall((-.84,-8.97),east,4.04,5.69,[],screens=True)
    house.extrude([(-9.13,5.74),(-4.9,6.72),(-4.9,6.54),(-9.13,5.56)],-8,-.71,'roof_asphalt',roof)
    for x,d in ((-7.87,-1),(-.84,1)):
        skirt=[(x,-8.97,5.69),(x,-4.93,5.69),(x,-4.93,6.63),(x,-8.97,5.7)]
        house.poly(skirt if d>0 else skirt[::-1],'clapboard',siding)
        house.tube((x+.08*d,-9.12,5.65),(x+.08*d,-4.96,6.63),.102,n=4,slot='wood',color=white)
    wall((-1.04,-4.93),east,2.3,5.8,[(1.26,3.86)])
    # Rear kitchen ell with two successive offsets and a low south shed.
    wall((7.99,5.9),north,9.03,5.55,[(x,z) for x in (1.34,3.4,6.83) for z in (.88,3.49)])
    wall((7.99,3.22),east,2.68,5.55,[(1.34,1),(1.34,3.55)])
    wall((9.67,3.22),north,1.68,5.96,[(.84,3.76)])
    wall((9.67,-2.63),east,5.85,5.58,[(1,3.8),(3.22,3.8),(4.89,1.08)])
    wall((-1.04,-2.63),0,10.71,5.58,[(x,3.79) for x in (1.34,3.98,6.96,9.21)])
    house.extrude([(-2.79,5.55),(1.16,6.71),(3.35,6.15),(3.35,5.46),(-2.79,5.4)],-2.6,9.83,'roof_asphalt',roof)
    house.extrude([(3.22,6.18),(6.04,5.5),(6.04,5.37),(3.22,6.04)],-2.55,8.1,'roof_asphalt',roof)
    wall((-.84,-6.63),0,5.55,3.35,[(1.15,1),(2.75,1),(4.33,1)])
    wall((4.71,-6.63),east,2.58,3.35,[(1.27,1)])
    house.extrude([(-6.76,3.38),(-2.53,3.72),(-2.53,3.5),(-6.76,3.2)],-.91,4.78,'roof_membrane','#736a62')
    wall((4.71,-4.05),0,8.37,3.04,[(1.29,.98),(3.08,.98),(6.93,.98)])
    wall((13.08,.95),north,3.41,3.02,[(1.7,.93)])
    wall((13.08,-4.05),east,5,3.04,[(1.25,1.03),(3.75,1.03)])
    house.extrude([(-4.19,3),(-2.07,4.33),(1.1,2.99),(1.1,2.84),(-4.19,2.85)],4.65,13.23,'roof_asphalt',roof)
    house.box(9.1,10.14,-4.15,-4.01,.11,2.28,'wood','#586354')
    house.box(8.92,10.32,-4.78,-4.03,-.67,.13,'stone','#9c9489')
    if not lod:
        for x in (9.045,10.195):
            house.box(x-.065,x+.065,-4.19,-4.02,.13,2.42,'wood',white)
        house.box(9,10.25,-4.23,-4.02,2.29,2.43,'wood',white)
        house.box(9.26,9.98,-4.174,-4.13,1.14,2.08,'glass',glass)
        house.box(9.19,9.24,-4.25,-4.13,.98,1.19,'metal','#9c8257')
        house.box(8.83,10.41,-5.1,-4.25,-.71,-.055,'stone','#878278')
        house.box(8.75,10.5,-5.43,-4.29,-.76,-.23,'stone','#766e62')
    for x,y,w,d,h in ((-4.1,1.46,.93,1.78,10.02),(4.26,1.68,.62,.91,9.1)):
        house.box(x-w/2,x+w/2,y-d/2,y+d/2,h-3,h,'brick',brick)
        house.box(x-w/2-.06,x+w/2+.06,y-d/2-.06,y+d/2+.06,h-.17,h+.03,'brick','#743e31')
    m.add(house,yaw=.097)
