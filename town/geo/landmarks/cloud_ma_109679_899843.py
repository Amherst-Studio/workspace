"""Five-bay west elevation and unequal slopes of the rear ell."""
from mesh import Mesh
from math import pi

NAME = 'west_five_bay'
IDS = ['ma-109679_899843']


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    white, trim, slate = '#eae8dd', '#f5f3eb', '#cbc2a9'
    box(-10.67,-3.47,-6.52,5.9,-.58,.33,'stone','#817c70')
    # The two eaves are at different heights. Terminate the full wall
    # profile inside the roof skin so neither rake admits daylight.
    g = Mesh()
    west = 5.53 + .20 * (8.26-5.53)/4.63
    east = 5.73 + .18 * (8.26-5.73)/2.95
    g.extrude([(-10.67,.33),(-3.47,.33),(-3.47,east-.09),
               (-6.24,8.17),(-10.67,west-.09)],-5.9,6.52,'clapboard',white)
    box(-3.48,-3.275,-6.685,6.065,5.52,5.64,'paint',trim)
    for l,r,h,k in [(-10.87,-6.24,5.53,8.26),(-6.24,-3.29,8.26,5.73)]:
        g.extrude([(l,h-.14),(r,k-.14),(r,k),(l,h)],-6.08,6.7,'roof_slate',slate)
    a.add(g,yaw=-pi/2)
    box(-10.84,-10.6,-6.65,6.03,5.32,5.54,'paint',trim)
    for y in (-6.41,5.79):
        box(-10.73,-10.54,y-.10,y+.10,.32,5.32,'paint',trim)
    box(-6.35,-5.35,-1.5,-.12,7.15,9.58,'brick','#8c5040')
    box(-6.43,-5.27,-1.58,-.04,9.58,9.75,'stone','#524c47')

    # Steep south pitch continues across the lower shed.
    for l,r,s,n,peak,h,hs,hn in [(-3.47,4.98,-4.85,7.44,-1.06,5.83,3.04,2.87),
                                  (4.98,13.18,-4.85,1.90,-1.99,5.14,3.05,2.56)]:
        a.extrude([(s,-.52),(n,-.52),(n,hn-.14),(peak,h-.14),(s,hs-.14)],l,r,'clapboard',white)
        for u,v,z,w in [(s,peak,hs,h),(peak,n,h,hn)]:
            a.extrude([(u,z-.14),(v,w-.14),(v,w),(u,z)],l,r,'roof_asphalt','#756f69')
    a.extrude([(-6.515,-.54),(-4.85,-.54),(-4.85,2.98),(-6.515,2.59)],
              -3.47,3.56,'clapboard',white)
    a.extrude([(-6.64,2.5),(-4.83,2.925),(-4.83,3.055),(-6.64,2.63)],-3.48,3.69,'roof_seam','#898882')
    box(4.98,6.56,1.9,7.44,-.52,3.02,'clapboard',white)
    box(4.97,6.61,1.85,7.5,3.02,3.18,'roof_asphalt','#747370')

    def sash(x,y,z,angle,w=.8,h=1.46):
        f = Mesh()
        q = f.box
        q(-w/2,w/2,-.045,.007,0,h,'glass','#485155')
        if not lod:
            for u in (-w/2,w/2):
                q(u-.052,u+.052,-.105,.018,.024,h-.04,'paint',trim)
            for v in (0,h/2,h):
                q(-w/2,w/2,-.095,-.052,v-.032,v+.032,'paint',trim)
            for u in (-w/6,w/6):
                q(u-.013,u+.013,-.069,-.038,.04,h-.04,'paint',white)
            for v in (h/6,h/3,h*2/3,h*5/6):
                q(-w/2,w/2,-.058,-.042,v-.013,v+.013,'paint',white)
            for v in (0,h):
                q(-w/2-.11,w/2+.11,-.17,.013,v-.074,v+.028,'wood',trim)
        a.add(f,(x,y,z),angle)

    for y in (4.34,2.26,-.34,-2.92,-5.05):
        sash(-10.67,y,3.57,-pi/2,.74,1.52)
        if y != -.34:
            sash(-10.67,y,.81,-pi/2,.74,1.47)
    for y,angle in [(-6.52,0),(5.9,pi)]:
        for x in (-9,-5.12):
            for z in (.88,3.58):
                sash(x,y,z,angle)
        sash(-6.49,y,5.87,angle,.62,.94)
    for x in (-1.85,.68,2.49):
        sash(x,-6.52,.72,0,.81,1.23)
    for x in (-1.72,1.15,4.09):
        sash(x,7.44,.81,pi,.87,1.25)
    for x in (5.6,8.65,11.92):
        sash(x,-4.85,.85,0,.88,1.04)
    for y in (-3.33,.36):
        sash(13.18,y,.91,pi/2,.84,1.21)

    # Centre pair with stepped entablature and two bronze lanterns.
    box(-10.74,-10.66,-1,.32,.34,2.63,'wood','#354637')
    for y in (-1.08,.4):
        box(-10.88,-10.64,y-.08,y+.08,.34,2.63,'wood',trim)
    for j in range(4):
        w=.94+j*.105
        box(-10.89-j*.06,-10.64,-.34-w,-.34+w,2.63+j*.105,2.735+j*.105,'wood',trim)
    if not lod:
        for y in (-.67,-.01):
            for z in (.57,1.28,1.96):
                box(-10.77,-10.74,y-.23,y+.23,z,z+.51,'wood','#405143')
            a.tube((-10.75,(y-.34)*.5,1.37),(-10.85,(y-.34)*.5,1.37),.038,slot='metal',color='#ad8b50')
        for y in (-1.55,.87):
            box(-10.93,-10.67,y-.085,y+.085,1.81,2.15,'glass','#cbb588')
            for z in (1.76,2.15):
                box(-10.98,-10.78,y-.12,y+.12,z,z+.05,'metal','#312e27')
    for x,d,z in [(-10.67,.85,.34),(-11.52,.34,.16),(-11.86,.34,-.02)]:
        box(x-d,x,-1.23,.55,-.48,z,'stone','#80796f')
    m.add(a,yaw=.0654)
