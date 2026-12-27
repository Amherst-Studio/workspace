"""The Stables. Measured broken pitches and rear exhaust clusters, photographed
shingle front and west return. Service fittings and approach levels inferred.
See out/research/ma-112952_901100.md for sources and blind sides.
"""
from math import pi
from mesh import Mesh

NAME = 'cloud_ma_112952_901100'
IDS = ['ma-112952_901100']
RED, WHITE, ROOF = '#c66449', '#eee8df', '#998c81'
IRON, GLASS, BASE = '#353139', '#374248', '#b6aa98'


def build(b, lod, m, pieces):
    # Along the shopfront, with the parking lot at negative Y.
    a = Mesh()
    box = a.box

    def span(obj, left, right, profile, colour=RED):
        obj.extrude([(profile[0][0], -.62), *profile, (profile[-1][0], -.62)],
                    left, right, 'wall_shingle', colour)

    def cover(obj, left, right, profile, slot='roof_asphalt'):
        obj.extrude([(y, z-.12) for y,z in profile] + profile[::-1],
                    left, right, slot, ROOF if slot=='roof_asphalt' else '#b4b2ab')
        for y,z in (profile[0],profile[-1]):
            if .15 <= y <= .18:
                continue
            obj.box(left+.04,right-.04,y-.032,y+.032,z-.16,z-.01,'paint',WHITE)
        if not lod:
            for x in (left-.035,right+.035):
                obj.extrude([(y,z-.16) for y,z in profile]+profile[::-1],
                            x-.035,x+.035,'paint',WHITE)

    # The back shed cuts into the steep north slope. Lower west gable
    # continues onto this shed with no vertical step at the junction.
    span(a,-9.15,-3.42,[(-5.85,3.05),(-2.17,4.48),(-.65,3.94),(5.74,2.88)])
    cover(a,-9.39,-3.36,[(-6.24,2.96),(-2.17,4.55),(-.65,4.03),(5.92,2.97)])
    span(a,-3.43,5.82,[(-5.86,3.57),(-4.32,5.33),(-2.76,6.47),
                       (-1.4,5.66),(.14,3.8),(1,3.66), (5.74,2.85)])
    span(a,5.82,6.8,[(-5.86,3.57),(-4.32,5.33),(-2.76,6.47),
                     (-1.4,5.66),(-.48,4.58)])
    cover(a,-3.62,7.02,[(-6.52,3.0),(-4.43,5.32),(-2.76,6.56),
                          (-1.43,5.81),(.17,3.93)])
    cover(a,-3.42,5.98,[(.16,3.93),(5.9,2.96)])
    span(a,3.18,6.79,[(-6.91,2.78),(-5.81,3.22)])
    span(a,6.78,11,[(-6.91,2.69),(-4.82,4.1),(-2.77,2.83)],'#bf6047')
    cover(a,6.65,11.24,[(-7.15,2.65),(-4.83,4.2),(-2.64,2.85)])
    cover(a,3.12,6.93,[(-7.14,2.79),(-6.09,3.44)])
    span(a,0,5.82,[(5.7,3.27),(9.85,3.13)],'#ac543f')
    cover(a,-.1,5.94,[(5.57,3.37),(9.96,3.24)],'roof_membrane')
    porch = Mesh()
    span(porch,-2.46,.17,[(-8.32,2.77),(-8.32+1.54,3.57),(-5.32,2.77)])
    cover(porch,-2.68,.67,[(-8.56,2.74),(-6.78,3.67),(-5.14,2.77)])
    a.add(porch,( -5.12,-5.86,0),pi/2)

    def post(x,y,z,h,w=.1):
        box(x-w/2,x+w/2,y-w/2,y+w/2,z,h,'paint',WHITE)

    def window(x,y,w,h=1.26,z=1.06,n=8,shutters=True,angle=0):
        f=Mesh()
        def strip(l,r,depth,bottom,top,colour=WHITE,slot='paint'):
            f.box(l,r,-depth,.01,bottom,top,slot,colour,skip='b')
        u=w/2
        strip(-u,u,.04,z,z+h,GLASS,'glass')
        for side in (-1,1):
            k=side*u
            strip(k-.045,k+.045,.15,z-.06,z+h+.065)
            if shutters:
                k+=side*.28
                strip(k-.2,k+.2,.072,z+.02,z+h-.02,IRON,'wood')
                if not lod:
                    for j in range(15):
                        t=z+.055+j*.08
                        strip(k-.17,k+.17,.085,t,t+.022,'#373335')
        strip(-u-.075,u+.075,.16,z+h,z+h+.095)
        strip(-u-.085,u+.085,.2,z-.085,z+.01)
        if not lod:
            for j in range(1,n):
                k=w*j/n-u
                strip(k-.014,k+.014,.078,z+.025,z+h-.016)
            for j in range(1,4):
                k=z+h*j/4
                strip(-u+.01,u-.01,.081,k-.014,k+.014)
        a.add(f,(x,y,0),angle)

    window(-6.14,-5.85,2.48,n=7)
    window(-1.64,-5.86,2.05,n=8)
    window(4.97,-6.91,2.44)
    window(8.96,-6.91,2.09,n=7)
    window(.17,-7.13,.85,1.02,1.29,3,False,-pi/2)
    window(3.18,-7.62,.65,.98,1.34,3,False,pi/2)
    window(-9.15,-2.64,1.52,1.4,.96,5,False,-pi/2)
    for x,y in [(-9.14,-5.85),(-3.42,-5.86),(.18,-8.32),(3.16,-8.32),
                (6.8,-6.91),(10.98,-6.91),(11,-2.78),(0,9.85),(5.82,9.85)]:
        post(x,y,-.42,2.65,.14)
    box(.99,2.37,-8.43,-8.3,.29,2.56,'paint',WHITE)
    box(1.12,2.24,-8.45,-8.42,.32,2.45,'wood','#dbd7ce')
    box(1.21,2.15,-8.47,-8.44,1.24,2.36,'glass',GLASS)
    if not lod:
        for x in (1.52,1.84):
            post(x,-8.48,1.23,2.38,.033)
        for z in (1.6,1.98):
            box(1.2,2.16,-8.5,-8.46,z,z+.032,'paint',WHITE)
        box(2.1,2.18,-8.56,-8.45,.99,1.15,'metal',IRON)
        for x in (1.42,1.94):
            box(x-.18,x+.18,-8.48,-8.44,.46,1.12,'paint',WHITE)
    # Landing with a straight east run and a separate stair down to parking.
    box(.21,3.21,-9.68,-8.29,-.56,.32,'concrete',BASE)
    for j in range(3):
        box(.53,2.83,-10.01-.33*j,-9.67-.33*j,-.57,.165-.155*j,'concrete',BASE)
    ramp=Mesh()
    ramp.extrude([(3.2,-.58),(10.96,-.58),(10.96,-.29),(3.2,.32)],
                 8.22,9.63,'concrete',BASE)
    a.add(ramp,yaw=-pi/2)

    def rail(p,q,r=.028):
        a.tube(p,q,r,n=6,slot='metal',color=IRON)
    for y in (-9.59,-8.31):
        for j in range(6):
            x=3.22+j*1.54
            z=.316-.121*j
            rail((x,y,z-.09),(x,y,z+.91))
        for h in ([.91] if lod else [.46,.91]):
            rail((3.22,y,.316+h),(10.92,y,-.289+h))
    for x in (.6,2.75):
        rail((x,-9.66,.23),(x,-9.66,1.23))
        rail((x,-10.61,-.32),(x,-10.61,.70))
        rail((x,-9.66,1.23),(x,-10.61,.70))
    rail((2.75,-9.66,1.23),(3.22,-9.59,1.226))
    rail((.6,-9.66,1.23),(.6,-8.43,1.23))
    rail((.6,-8.43,.26),(.6,-8.43,1.23))
    for x,y,z,w in [(-1.32,1.49,5.64,.62),(2.42,1.7,4.88,.96),(5,3.7,4,.39)]:
        box(x-w/2,x+w/2,y-.38,y+.38,3.21,z,'metal_panel','#898883')
        box(x-w*.59,x+w*.59,y-.44,y+.44,z-.12,z+.035,'metal','#56565a')
    if not lod:
        for x,y in [(1.64,7.82),(4.66,7.42)]:
            a.tube((x,y,3.2),(x,y,3.65),.115,slot='metal',color='#787576')
        for x,y in [(2.91,9.85),(-6.96,5.74)]:
            box(x-.62,x+.62,y,y+.12,-.07,2.2,'paint',WHITE)
            box(x-.54,x+.54,y+.11,y+.15,-.06,2.1,'metal_panel','#736e65')
            box(x-.48,x-.39,y+.14,y+.23,.93,1.02,'metal',IRON)
            box(x-.15,x+.15,y,y+.19,2.36,2.5,'lit_glass','#ffedcc')
        for x in (-8.94,-3.7,5.56):
            y=9.93 if x>0 else 5.83
            a.tube((x,y,-.12),(x,y,3.02),.064,slot='metal',color=WHITE)
        for j in range(10):
            z=1.1+j*.09
            box(-4.8,-3.9,5.74,5.86,z,z+.06,'metal','#585756')
        # West service return beside the multi-light sash.
        box(-9.27,-9.14,-1.21,-.08,-.11,2.3,'paint',WHITE)
        box(-9.29,-9.26,-1.12,-.17,-.08,2.22,'wood','#ded6cb')
        box(-9.34,-9.28,-1.02,-.94,.89,.98,'metal',IRON)
        box(-9.79,-9.15,-1.34,.06,-.53,-.055,'concrete',BASE)
        for x in (6.14,6.47):
            a.tube((x,-7,2.66),(x,-7.2,2.51),.084,.124,slot='metal',color=WHITE)
            a.tube((x,-7.2,2.51),(x,-7.22,2.495),.1,slot='lit_glass',color='#fff5d8')
        for x in (-9.05,-3.46,10.93):
            y=-6.19 if x<0 else -7.09
            a.tube((x,y,-.31),(x,y,2.6 if x>0 else 2.92),.047,slot='paint',color=WHITE)
        # Service equipment on the unphotographed east return.
        box(5.8,6.05,1.32,2.14,.78,1.64,'metal_panel','#878780')
        for y in (1.49,1.86):
            a.tube((5.97,y,-.12),(5.97,y,.8),.037,slot='metal',color='#66645d')
            a.tube((6.04,y,1.36),(6.12,y,1.36),.13,slot='metal',color='#484b49')
        for j in range(8):
            box(11,11.09,-5.13,-4.41,2.32+j*.088,2.37+j*.088,'wood','#76392f')
        # Painted board between the two west bays.
        box(-4.58,-3.60,-5.96,-5.84,1.69,2.21,'wood','#8f3030')
        # Simple cream lettering, with no reproduction of the emblem.
        paths = ['220201212000','0222 1210','0001122120 0121','00021222212000 0121',
                 '020020','22020020 0111','220201212000']
        for i,path in enumerate(paths):
            for stroke in path.split():
                pts=[(-4.51+.122*i+.042*int(u),-5.977,1.88+.072*int(v))
                     for u,v in zip(stroke[::2],stroke[1::2])]
                for p,q in zip(pts,pts[1:]):
                    a.tube(p,q,.009,n=5,slot='paint',color='#f4dca5')

        # The painted cow on the grass is visible in both winter and summer views.
        def form(x,y,z,l,w,h,c):
            t=Mesh()
            t.lathe([(0,-1),(.72,-.72),(1,0),(.72,.72),(0,1)],
                    n=10,slot='paint',color=c)
            a.add(t,(x,y,z),scale=(l,w,h))

        black='#29272b'
        form(-3.33,-6.98,.83,1.05,.39,.54,WHITE)
        form(-3.91,-7.06,.89,.42,.36,.46,black)
        form(-3.21,-7.24,.9,.32,.17,.37,black)
        form(-2.54,-7,.98,.47,.38,.45,black)
        form(-2.17,-7.17,1.09,.34,.31,.38,black)
        form(-1.99,-7.36,.87,.23,.22,.17,'#484046')
        for side in (-1,1):
            for x in (-4.01,-2.64):
                y=-7+side*.22
                a.tube((x,y,-.45),(x,y,.81),.068,.13,n=8,slot='paint',color=WHITE)
                a.tube((x,y,-.38),(x,y,-.15),.086,n=8,slot='paint',color=black)
            form(-2.22,-7.14+side*.31,1.29,.12,.19,.061,black)
            form(-2.04,-7.18+side*.25,1.14,.042,.042,.042,'#151516')
        a.tube((-4.29,-6.97,.99),(-4.44,-6.95,.06),.039,n=7,slot='paint',color=black)
    m.add(a,yaw=.373)
