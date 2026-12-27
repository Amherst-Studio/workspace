"""The Quarters and attached gable, Railroad Street.
MEASURED spring 2024: mono-pitch, offset ridge, two exhaust clusters and entry hood.
FOUND https://www.hadleyquarters.com/ and Restaurant Guru gallery: red west
corner, sash sequence, ramp, gabled porch. See research for attribution.
INFERRED deck transition to local grade. MADE UP unseen bays and service fittings.
"""
import math
from mesh import Mesh
from letters import sign

NAME = 'cloud_ma_110097_899865'
IDS = ['ma-110097_899865']
ANGLE = math.atan2(18.70, 59.76)
RED, GREEN, WHITE = '#c87b78', '#56736b', '#eeeae0'
IRON, GLASS, BASE = '#292e30', '#394852', '#706861'


def elevation(m, lod, at, yaw, length, top, bays, color=RED, plinth=.55):
    """Frame each opening between full-depth wall strips. Local outside is -Y."""
    f = Mesh()
    def skin(a,b,z,h):
        if b>a and h>z:
            f.box(a,b,0,.18,z,h,'clapboard',color,skip='lrudb')
    f.box(0,length,0,.21,-1.14,plinth,'block',BASE,skip='lr')
    cursor = 0
    for c,w,z,h,kind in bays:
        a,b = c-w/2,c+w/2
        skin(cursor,a,plinth,top)
        skin(a,b,plinth,z)
        skin(a,b,h,top)
        cursor=b
        door=kind in ('entry','roll')
        f.box(a,b,.115,.16,z,h,'metal' if door else 'glass',IRON if door else GLASS,skip='lrudb')
        for l,r in [(a-.085,a+.045),(b-.045,b+.085)]:
            f.box(l,r,-.04,.12,z,h,'paint',GREEN,skip='bud')
        f.box(a-.085,b+.085,-.045,.12,h,h+.095,'paint',GREEN,skip='bu')
        f.box(a-.09,b+.09,-.11,.13,z-.065,z,'concrete' if door else 'wood',BASE if door else GREEN,skip='bd')
        if lod: continue
        if kind=='sash':
            for x in [a+.068,b-.068]:
                f.box(x-.023,x+.023,.042,.117,z,h,'paint',WHITE)
            for t in [z+.027,z+.47*(h-z),h-.027]:
                f.box(a+.085,b-.085,.034,.11,t-.027,t+.027,'paint',WHITE)
        elif kind=='west':
            # The planting hides the lower portion. Only the divided frame is visible.
            for x in (a+.08,c,b-.08):
                f.box(x-.039,x+.039,.02,.115,z,h-.095,'paint',WHITE)
            f.box(a+.04,b-.04,.02,.115,h-.095,h,'paint',WHITE)
        elif kind=='entry':
            f.box(a+.12,b-.12,.085,.12,z+.53,h-.14,'glass','#43565c',skip='b')
            f.box(a+.08,b-.08,.065,.12,z+.03,z+.23,'metal','#87918d')
            f.box(a+.045,b-.045,.01,.08,h-.095,h-.02,'metal','#7d8282')
            f.tube((a+.11,-.02,z+.88),(a+.11,-.02,z+1.28),.018,slot='metal',color=WHITE)
            for t in [.9,1.26]:
                f.tube((a+.11,-.02,z+t),(a+.11,.12,z+t),.016,slot='metal',color=WHITE)
        else:
            for k in range(1,6):
                t=z+(h-z)*k/6
                f.box(a+.05,b-.05,.075,.12,t-.016,t+.016,'metal','#565857')
    skin(cursor,length,plinth,top)
    for x in [.085,length-.085]:
        f.box(x-.085,x+.085,-.053,-.001,plinth,top,'wood',GREEN,skip='lr')
    m.add(f,at,yaw)


def porch(m,lod):
    # The outer approach falls away from the ramp. Taper its first slab down to the pavement.
    deck=Mesh()
    deck.extrude([(-28.65,-.49),(-28.65,-.155),(-16.65,.835),(-13.77,.835),
                  (-13.77,.61),(-16.65,.61)],5.09,6.88,'wood','#827364')
    m.add(deck,yaw=-math.pi/2)
    def rise(x): return min(.835,-.155+(x+28.65)*.0825)
    # The outside of the path is lower. Turn the toe along the measured contour
    # so that the fan meets the full-width deck with no transverse step.
    toe = [(-33,-6.88),(-32.5,-6.43),(-31.5,-5.98),(-30.48,-5.53),(-29.57,-5.09)]
    rim = [(-28.65,-6.88),(-28.65,-5.09),*reversed(toe)]
    edge = [(x,y,-.155+.081*(x+28.65)) for x,y in rim]
    for a,b in zip(edge[1:],edge[2:]):
        m.poly([edge[0],a,b],'concrete',BASE)
    for a,b in zip(edge[1:],edge[2:]+edge[:1]):
        m.poly([(*a[:2],-.60),(*b[:2],-.60),b,a],'concrete',BASE)
    for j in range(10):
        x=-28.65+j*1.2
        m.box(x-.055,x+.055,-6.89,-6.76,-.59,rise(x)+.96,'wood',GREEN)
        if not lod:
            for k in range(1,8):
                u=x+.15*k
                m.box(u-.022,u+.022,-6.85,-6.8,rise(u)+.05,rise(u)+.94,'wood',GREEN)
    m.tube((-28.65,-6.82,.81),(-16.65,-6.82,1.80),.045,n=8,slot='wood',color='#a57d64')
    # Two parallel runs with closed returns, supported off the wall clear of the path.
    def rail(a,b):
        m.tube(a,b,.024,n=8,slot='metal',color=IRON)
    for dz in (.43,.965):
        rail((-28.58,-5.21,rise(-28.58)+dz),(-16.54,-5.21,.835+dz))
    for x in (-28.58,-16.54):
        rail((x,-5.21,rise(x)+.43),(x,-5.21,rise(x)+.965))
    if lod:
        for x in (-28.58,-22.55,-16.54):
            m.box(x-.03,x+.03,-5.22,-5.06,rise(x)+.41,rise(x)+.97,'metal',IRON)
    else:
        for x in (-28.34,-26.55,-24.55,-22.55,-20.55,-18.55,-16.82):
            for dz in (.43,.965):
                z=rise(x)+dz
                rail((x,-5.21,z),(x,-5.21,z-.08))
                rail((x,-5.21,z-.08),(x,-5.055,z-.08))
    m.box(-13.99,-13.88,-6.83,-5.07,1.69,1.79,'wood',GREEN)
    m.box(-14.02,-13.9,-5.22,-5.09,.79,1.8,'wood',GREEN)
    for x in [-16.83,-14.04]:
        m.box(x-.09,x+.09,-6.96,-6.78,-.6,3.39,'wood',GREEN)
    m.box(-16.9,-13.78,-6.93,-6.79,1.71,1.81,'wood',GREEN)
    m.box(-16.87,-13.91,-7,-6.77,3.23,3.43,'wood',GREEN)
    hood=Mesh()
    hood.extrude([(-17.14,3.43),(-15.4,3.94),(-13.66,3.43),(-13.66,3.56),
                  (-15.4,4.05),(-17.14,3.56)],5.04,7.23,'roof_asphalt','#635e54')
    m.add(hood,yaw=-math.pi/2)
    if not lod:
        for x in [-17.14,-13.66]:
            m.tube((x,-7.23,3.48),(-15.4,-7.23,3.98),.078,n=4,slot='paint',color=GREEN)
        m.box(-16.92,-13.9,-6.91,-5.08,3.32,3.41,'wood','#4d3831')
        m.box(-15.65,-15.22,-6.36,-5.91,3.28,3.34,'lit_glass','#ffebc1')
        for k in range(1,10):
            y=-6.83+k*.16
            m.box(-14.01,-13.96,y-.026,y+.026,.8,1.74,'wood',GREEN)
        for k in range(1,16):
            x=-16.83+k*.174
            m.box(x-.026,x+.026,-6.87,-6.81,.8,1.75,'wood',GREEN)


def build(b,lod,m,pieces):
    s=Mesh()
    front=[(x,.92,1.67,3.39,'sash') for x in (3.05,4.99,9.03)]
    front += [(15.11,1.14,.85,2.98,'entry'),(20.5,.9,1.67,3.39,'sash')]
    front += [(x,.95,1.58,3.25,'sash') for x in (24,30,32.1,39.7)]
    elevation(s,lod,(-30.52,-5.08,0),0,44.78,3.76,front)
    elevation(s,lod,(14.26,5.4,0),math.pi,44.78,3.76,
              [(x,.87,1.5,3.04,'sash') for x in (4,11,18,20,30,36,41)])
    elevation(s,lod,(-30.52,5.4,0),-math.pi/2,10.48,3.76,
              [(3.1,.89,1.66,3.37,'sash'),(6.8,1.75,.57,2.75,'west'),(9.22,.92,1.66,3.37,'sash')])
    def roof(y): return 4.275-.07034*y
    # Continue the east end behind both annex pitches and across the trail-side
    # recess. Stop just inside the roof sandwich, including at the low eave.
    high,low = roof(-5.08)-.13,roof(5.4)-.13
    s.poly([(14.26,-5.08,-1.14),(14.26,5.4,-1.14),(14.26,5.4,.55),
            (14.26,-5.08,.55)],'block',BASE)
    s.poly([(14.26,-5.08,.55),(14.26,5.4,.55),(14.26,5.4,low),
            (14.26,-5.08,high)],'clapboard',RED)
    s.poly([(-30.52,5.4,3.76),(-30.52,-5.08,3.76),(-30.52,-5.08,high),
            (-30.52,5.4,low)],'clapboard',RED)
    s.poly([(-30.52,-5.08,3.76),(14.26,-5.08,3.76),(14.26,-5.08,high),
            (-30.52,-5.08,high)],'clapboard',RED)
    for y0,y1,drop,slot,col in [(-5.29,5.55,.155,'wood',GREEN),(-5.31,5.57,.063,'roof_membrane','#dedbd3')]:
        dz=.063 if slot=='wood' else 0
        s.extrude([(y0,roof(y0)-drop),(y1,roof(y1)-drop),(y1,roof(y1)-dz),(y0,roof(y0)-dz)],-30.7,14.35,slot,col)
    s.box(-30.58,-30.36,-5.14,-4.91,.56,4.45,'paint',GREEN)
    s.box(-30.56,14.26,-5.126,-5.055,4.29,4.46,'wood',GREEN,skip='r')
    # Lower annex has a separate asymmetric ridge and stops short of the trail wall.
    for at,yaw,L,H,bays in [
        ((14.26,-5.08,0),0,17.84,2.71,[(4.5,2.8,-.91,1.92,'roll'),(10,.96,-.88,1.23,'entry'),(14.1,.91,.21,1.62,'sash')]),
        ((32.1,-5.08,0),math.pi/2,9.23,2.71,[(2.5,1.12,.35,1.65,'sash'),(6,1.12,.35,1.65,'sash')]),
        ((32.1,4.15,0),math.pi,17.84,2.71,[(x,.85,1,2.23,'sash') for x in (4,9.5,14)])]:
        elevation(s,lod,at,yaw,L,H,bays,'#85504a',-1.0)
    s.extrude([(-5.08,2.71),(-.95,4.1),(4.15,2.71)],14.28,32.1,'clapboard','#85504a')
    s.extrude([(-5.27,2.63),(-.95,4.09),(4.32,2.6),(4.32,2.71),(-.95,4.2),(-5.27,2.78)],14.22,32.27,'roof_asphalt','#acaaa0')
    # Two distinct high return clusters on the white deck.
    for x,y,h in [(-12.2,3.68,5.22),(-10.73,.22,5.1)]:
        s.box(x-.41,x+.41,y-.5,y+.5,roof(y)-.06,h-.19,'metal_panel','#86837d')
        s.box(x-.46,x+.46,y-.55,y+.55,h-.19,h,'metal','#575c59')
    porch(s,lod)
    # Split each surveyed rise into quarters. Fade the slight crossfall to
    # zero at the level top tread, 10 mm below the west sill.
    grade=[(-2.58,-.137),(-2,-.127),(-1.4,-.117),(-.8,-.104),(-.21,-.106)]
    for j in range(4):
        x=-31.69+j*.315
        h=[(y,g+(.56-g)*(j+1)/4) for y,g in grade]
        for (y,z),(v,w) in zip(h,h[1:]):
            s.poly([(x,y,z),(x+.315,y,z),(x+.315,v,w),(x,v,w)],'concrete',BASE)
            s.poly([(x,v,-.36),(x,y,-.36),(x,y,z),(x,v,w)],'concrete',BASE)
        for y,z in (h[0],h[-1]):
            side=[(x,y,-.36),(x+.315,y,-.36),(x+.315,y,z),(x,y,z)]
            s.poly(side if y< -2 else side[::-1],'concrete',BASE)
    # Keep the skirt out of the opening and off the concrete threshold.
    for a,b in [(-5.06,-2.36),(-.44,5.38)]:
        s.box(-30.55,-30.5,a,b,.49,.64,'wood',GREEN)
    s.box(-30.49,14.23,-5.115,-5.07,.49,.64,'wood',GREEN)
    if not lod:
        for x,y,z in [(-30.74,-1.42,3.31),(-18.94,-5.35,3.36)]:
            s.tube((x,y,z),(x,y,z-.17),.081,n=10,slot='lit_glass',color='#ffdeb1')
            s.tube((x,y,z-.01),(x,y,z+.09),.147,.05,slot='metal',color=IRON)
            s.tube((x,y,z+.07),(max(-30.49,x),max(-5.06,y),z+.11),.034,slot='metal',color=IRON)

    if not lod:
        s.box(-19.72,-18.6,-5.17,-5.06,1.95,3.14,'wood',IRON)
        for label,z in [('THE',2.72),('QUARTERS',2.44)]:
            sign(s,label,-19.16,-5.17,z,.142,0,.014,'paint','#efce83',lod=lod)
        for x in [-29.7,-20,-7.4,8.6,13.65]:
            s.tube((x,5.53,-.02),(x,5.53,3.86),.062,slot='metal',color=GREEN)
        s.box(-30.52,14.29,5.38,5.58,3.71,3.84,'metal',GREEN)
        # Louver bank and boxed disconnect on the unwitnessed service return.
        for x in (-3.8,5.8):
            s.box(x-.57,x+.57,5.38,5.49,2.35,3.13,'metal',GREEN)
            for j in range(8):
                z=2.42+j*.085
                s.box(x-.5,x+.5,5.48,5.57,z,z+.037,'metal',IRON)
        s.box(11.42,11.97,5.36,5.64,1.11,1.81,'metal_panel','#87867c')
        for x in (11.54,11.86):
            s.tube((x,5.48,-.07),(x,5.48,1.15),.037,slot='metal',color=IRON)
    m.add(s,yaw=ANGLE)
