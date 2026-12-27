"""West elevation from Amherst card 2777. Rear openings unknown. Wing junctions inferred from 2024 returns."""
from mesh import Mesh
from math import radians, hypot

NAME = 'cloud_toa_9241'
IDS = ['toa-9241']


def build(b, lod, m, pieces):
    house = Mesh()
    white, trim, dark = '#cbc9c3', '#f9f8ef', '#262933'
    roof, glass = '#554c4c', '#39434a'
    def box(a,b,c,d,e,f,col=trim,slot='paint'):
        house.box(a,b,c,d,e,f,slot,col)
    def slope(a,b,y,z,Y,Z):
        house.extrude([(y,z),(Y,Z),(Y,Z-.15),(y,z-.15)],a,b,'roof_asphalt',roof)
    def peak(a,b,c,d,e,h,base):
        # Across the main ridge, including full triangular end cheeks.
        g=Mesh()
        w=(b-a)/2
        g.extrude([(-w,base),(w,base),(w,e-.14),(0,h-.14),(-w,e-.14)],c,d,'clapboard',white)
        for sign in [-1,1]:
            u=sign*(w+.12)
            z=e-.12*(h-e)/w
            g.extrude([(0,h),(u,z),(u,z-.15),(0,h-.15)],c-.12,d+.08,'roof_asphalt',roof)
        house.add(g,((a+b)/2,0,0),radians(90))
    # Continuous main section. The long axis runs from north to south.
    house.extrude([(-6.16,-1.32),(1.38,-1.32),(1.38,5.54),(-2.38,9.55),(-6.16,5.74)],-6.68,5.56,'clapboard',white)
    slope(-7,5.9,-6.55,5.48,-2.38,9.68)
    slope(-7,5.9,-2.38,9.68,1.75,5.27)
    box(-6.95,5.85,-6.56,-6.13,5.23,5.42)
    box(-6.7,5.58,-6.18,1.4,-1.4,-.07,'#95918a','concrete')
    # Rear ell and its return, with a transverse ridge on the outer end.
    ell = Mesh()
    def ell_slope(a,b,y,z,Y,Z):
        ell.extrude([(y,z),(Y,Z),(Y,Z-.15),(y,z-.15)],a,b,'roof_asphalt',roof)
    ell.extrude([(-4.72,-1.2),(2.97,-1.2),(2.97,3.15),(.91,4.43),(-4.72,2.76)],1.28,4.02,'clapboard',white)
    ell_slope(1.25,4.13,-4.98,2.83,.91,4.56)
    ell_slope(1.25,4.13,.91,4.56,3.3,3.08)
    ell.extrude([(-3.68,-1.24),(2.95,-1.24),(2.95,3.12),(.91,4.42),(-3.68,3.06)],4.02,6.65,'clapboard',white)
    ell_slope(4.13,6.8,-3.92,3.16,.91,4.56)
    ell_slope(4.13,6.8,.91,4.56,3.26,3.1)
    house.add(ell,yaw=radians(90))
    peak(-3.68,2.97,5.27,8.52,3.19,3.99,-1.27)
    # South sunroom, east-west ridge.
    house.extrude([(-3.3,-1.1),(.64,-1.1),(.64,2.58),(-1.36,3.70),(-3.3,2.58)],5.5,8.43,'clapboard',white)
    slope(5.46,8.68,-3.54,2.55,-1.36,3.84)
    slope(5.46,8.68,-1.36,3.84,.95,2.53)
    for x in [6.21,7.68]:
        box(x-.56,x+.56,-3.34,-3.28,.77,2.25,glass,'glass')
        for dx in [-.59,0,.59]:
            box(x+dx-.04,x+dx+.04,-3.41,-3.32,.71,2.32)
        box(x-.65,x+.65,-3.42,-3.32,1.47,1.54)
    # Central cross gable and two narrow dormers.
    peak(-2.16,1.05,-6.38,-4.12,5.66,7.46,4.99)
    for x in [-4.42,3.25]:
        peak(x-.63,x+.63,-5.84,-3.14,7.98,8.75,5.96)
    box(1.35,2.09,-2.16,-1.5,8.38,9.96,'#754f47','brick')
    box(1.29,2.15,-2.22,-1.44,9.91,10.06,'#70635d','stone')
    def sash(x,y,z,w,h,pair=False):
        box(x-w/2,x+w/2,y-.022,y+.01,z,z+h,glass,'glass')
        if lod:
            box(x-w/2-.04,x+w/2+.04,y-.12,y-.01,z-.065,z+.01)
            return
        for u in [-w/2,w/2]+([0] if pair else []):
            box(x+u-.036,x+u+.036,y-.128,y+.04,z+.05,z+h-.05)
        for v in [z,z+h]:
            box(x-w/2-.08,x+w/2+.08,y-.157,y+.02,v-.05,v+.05)
        if not lod:
            box(x-w/2,x+w/2,y-.085,y-.01,z+h*.5-.025,z+h*.5+.025)
    for x in [-4.42,3.25]:
        sash(x,-5.84,6.61,.76,1.19)
        for z in [.91,3.55]:
            sash(x,-6.16,z,1.87,1.37,True)
            for dx in [-1.17,1.17]:
                box(x+dx-.17,x+dx+.17,-6.245,-6.15,z-.02,z+1.39,dark)
    x=-.56
    sash(x,-6.16,3.18,.84,1.46)
    for dx in [-.65,.65]:
        sash(x+dx,-6.16,3.18,.23,1.46)
        sash(x+dx,-6.16,.99,.23,1.13)
    for z,r,y in [(6.26,.26,-6.38)]:
        if not lod:
            for n in range(4):
                from math import sin,cos,pi
                u,v=r*cos(n*pi/4),r*sin(n*pi/4)
                house.tube((x-u,y-.115,z-v),(x+u,y-.115,z+v),.012,color=trim)
        for radius,depth,col in [(r+.09,.08,trim),(r,.1,glass)]:
            house.tube((x,y+.01+depth,z),(x,y-depth,z),radius,n=8 if lod else 24,color=col)
    from math import pi,cos,sin
    for j in range(12):
        a,beta=j*pi/12,(j+1)*pi/12
        house.poly([(x,-6.21,4.69),(x+.36*cos(a),-6.21,4.69+.36*sin(a)),(x+.36*cos(beta),-6.21,4.69+.36*sin(beta))],'glass',glass)
    box(-1.04,-.08,-6.21,-6.14,.02,2.19,dark,'wood')
    for dx in [-.87,-.49,.49,.87]:
        box(x+dx-.055,x+dx+.055,-6.36,-6.10,0,2.21)
    box(-1.59,.47,-6.43,-6.13,2.21,2.36)
    box(-1.51,.39,-6.52,-6.13,-.09,.02)
    if not lod:
        for dx in [-1.15,1.15]:
            house.tube((x+dx,-6.15,1.91),(x+dx,-6.39,1.91),.06,color=dark)
            house.lathe([(.03,1.72),(.09,1.8),(.09,2.02),(.01,2.13)],center=(x+dx,-6.39),color=dark)
        box(.47,.86,-6.4,-6.14,.92,1.1,dark,'metal')
        house.tube((-.21,-6.2,.98),(-.21,-6.33,.98),.042,color='#ac9062')
        for u in [-6.61,5.49]:
            box(u-.075,u+.075,-6.26,-6.14,-.12,5.29)
    # Existing walk falls through the hedge. Five rises to the sill.
    for k in range(5):
        start=len(house.v)
        box(-1.57-.01*k,.45+.01*k,-7.31-.29*k,-6.16 if not k else -7.31-.29*(k-1),-1.36-.02*k,-.015-.15475*k,'#837b71','stone')
        for j in range(start,len(house.v)):
            a,d,h=house.v[j]
            if h > -1:
                house.v[j]=(a,d,h + .004*k*(a+.56))
    m.add(house,yaw=radians(-77.45))
