"""South Prospect. Card 3238 east and south, Fire & Ice north and garage.
Original scan checked against B24. West openings inferred.
"""
from mesh import Mesh
from math import pi

NAME = 'cloud_toa_9431'
IDS = ['toa-9431']


def build(b,lod,m,pieces):
    house = Mesh()
    trim,wall,stone = '#f1efeb','#e7e9e6','#797776'
    glass,slate = '#38434b','#80796e'
    box = house.box

    def wing(x,X,y,Y,ridge,h,slope,base,plinth,angle=0):
        w = Mesh()
        e,E = h-(ridge-y)*slope,h-(Y-ridge)*slope
        w.box(x,X,y,Y,base,plinth,'stone',stone)
        w.extrude([(y,plinth),(Y,plinth),(Y,E),(ridge,h),(y,e)],x,X,'clapboard',wall)
        for v,z,d in [(y,e,-1),(Y,E,1)]:
            u = v+d*.24
            low = z-.24*slope
            w.extrude([(u,low),(ridge,h),(ridge,h+.13),(u,low+.13)],x-.22,X+.22,'roof_asphalt',slate)
            w.box(x-.25,X+.25,u-.05,u+.05,low-.14,low+.03,'wood',trim)
            for end,k in [(x,-1),(X,1)]:
                t=end+k*.23
                w.extrude([(u,low-.16),(ridge,h-.16),(ridge,h),(u,low)],t-.04,t+.04,'wood',trim)
                if not lod and not (abs(end-3.56)<.01 and v>0):
                    w.box(end-.07,end+.07,v-.052,v+.052,plinth+.01,z-.16,'wood',trim)
                    w.tube((end-k*.16,v+d*.084,base),(end-k*.16,v+d*.084,z-.17),.049,slot='metal',color=trim)
        house.add(w,yaw=angle)

    # Street pediment, south cross gable and narrower intermediate ridge.
    wing(3.56,13.78,-4.52,3.6,-.5,8.99,.412,-1.52,.37)
    wing(-6.09,-.72,-9.02,-3.5,-5.63,9.04,.61,-1.17,.35,pi/2)
    wing(-3.95,3.56,-3.64,3.6,-.05,7.81,.435,-1.67,-.46)
    wing(-15.79,-8.03,-.85,6.42,2.83,6.18,.68,-2.28,-1.36)
    box(13.78,13.93,-4.6,3.68,7.08,7.34,'wood',trim)
    box(3.49,9.04,-6.22,-6.04,6.91,7.13,'wood',trim)
    box(9.23,9.93,.88,1.53,7.94,9.69,'brick','#814e41')
    box(9.17,9.99,.82,1.59,9.61,9.8,'brick','#734837')

    # North passage, south sunroom and the glazed street return.
    box(-5.52,-3.95,-3.64,-.85,-1.74,4.29,"clapboard",wall)
    house.extrude([(-3.78,4.29),(-.71,4.29),(-.71,4.48),(-3.78,4.48)],-5.65,-3.88,"roof_asphalt",slate)
    house.extrude([(-.02,6.24),(3.6,6.24),(3.6,7.47),(.9,8.29)],.03,3.58,"clapboard",wall)
    house.extrude([(.84,8.28),(3.84,7.34),(3.84,7.47),(.84,8.41)],-.1,3.61,"roof_asphalt",slate)
    house.extrude([(-.85,-2.03),(4.53,-2.03),(4.53,3.81),(-.85,4.43)],-8.03,-3.95,"clapboard",wall)
    box(-3.95,-3.65,3.6,4.53,-1.76,3.805,'clapboard',wall)
    house.extrude([(-.98,4.44),(4.72,3.78),(4.72,3.9),(-.98,4.56)],-8.23,-3.53,'roof_asphalt',slate)
    box(-3.67,3.5,-6.09,-3.64,-1.65,4.34,'clapboard',wall)
    house.extrude([(-6.34,4.29),(-3.4,4.88),(-3.4,5.01),(-6.34,4.42)],-3.85,3.54,'roof_asphalt',slate)
    box(-3.85,3.54,-6.36,-6.24,4.09,4.32,'wood',trim)
    box(13.76,15.04,-4.52,-1.09,-.22,.75,'stone',stone)
    box(13.77,15.03,-4.5,-1.11,4.13,4.46,'wood',wall)
    box(13.55,15.29,-4.71,-.9,4.46,4.58,'metal','#646564')
    box(13.59,15.22,-4.68,-.93,4.35,4.5,'wood',trim)
    for y in (-4.43,-1.18):
        box(14.91,15.1,y-.092,y+.092,.74,4.14,'wood',trim)
        box(14.87,15.14,y-.14,y+.14,3.95,4.18,'paint','#d8d7d2')

    def window(x,y,angle,z,width=.99,height=1.76):
        f = Mesh()
        w = width/2
        f.box(-w,w,-.037,.009,0,height,'glass',glass)
        if not lod:
            for u in (-w,w):
                f.box(u-.059,u+.059,-.126,.022,.015,height-.015,'wood',trim)
            f.box(-w-.12,w+.12,-.21,0,height-.02,height+.12,'wood',trim)
            f.box(-w-.09,w+.09,-.16,.01,-.067,.02,'wood','#cacac6')
            f.box(-w,w,-.099,-.038,height*.5-.024,height*.5+.024,'wood',trim)
            f.box(-.013,.013,-.06,-.03,.023,height-.026,'wood','#babbba')
        house.add(f,(x,y,z),angle)

    for y in (-2.93,-.45,2.04):
        window(13.78,y,pi/2,4.97)
    window(13.78,2.04,pi/2,1.66)
    window(13.78,-.45,pi/2,1.64)
    for z in (1.48,4.92):
        window(11.54,-4.52,0,z)
        window(6.21,-6.09,0,z)
        window(9.02,-5.22,pi/2,z,.76)
    for j in range(7):
        window(-3.12+j*.994,-6.09,0,2.05,.78,1.89)
    for z in (1.41,4.91):
        for x in (-1.82,1.44,4.86,7.29,10.39,12.72):
            window(x,3.6,pi,z if x>3 else z-.54,.89,1.6)
    for x in (-7.29,-5.94,-4.62):
        window(x,4.53,pi,1.28,.66,1.15)
    for x in (-14.36,-11.97,-9.46):
        window(x,-.85,0,.46,.89,1.29)
    for y in (.4,4.96):
        window(-15.79,y,-pi/2,.14,1.03,1.31)
    window(-15.79,2.83,-pi/2,4.16,.82,.86)

    # Pair of vertically boarded garage leaves on the downhill drive.
    for x in (-13.8,-10.04):
        box(x-1.53,x+1.53,6.41,6.48,-2,1.39,'wood','#c8cac7')
        box(x-1.67,x+1.67,6.39,6.57,1.38,1.57,'wood',trim)
        for u in (x-1.57,x+1.57):
            box(u-.07,u+.07,6.38,6.55,-2.19,1.37,'wood',trim)
        if not lod:
            for j in range(-6,7):
                u=x+j*.229
                box(u-.016,u+.016,6.47,6.51,-1.93,1.35,'wood','#a6a7a5')
            for s in (-1,1):
                box(x+s*.11-.02,x+s*.11+.02,6.48,6.59,-.95,-.67,'metal','#4d5051')
    # Edge 14, two sloping approaches.
    for x,X,z,Z in [(-15.5,-13.8,-2.067,-1.988),(-13.8,-11.95,-1.988,-1.902),
                    (-11.95,-10.04,-1.902,-1.823),(-10.04,-8.37,-1.823,-1.563)]:
        v=[(x,6.42,z+.14),(X,6.42,Z+.14),(X,7.92,Z),(x,7.92,z)]
        for t in (v[:3],[v[0],v[2],v[3]]):
            house.poly(t,'concrete','#96928b')

    # Open east stoop. Side lights face south across the lawn.
    box(13.77,15.04,-4.52,-4.39,.75,1.49,'clapboard',wall)
    window(14.4,-4.52,0,1.51,.95,2.22)
    box(13.83,14.98,-4.46,-4.37,1.49,4.13,'glass',glass)
    box(13.78,13.88,-3.81,-2.68,.76,3.33,'wood','#525958')
    window(13.88,-3.245,pi/2,1.69,.76,1.39)
    for y in (-3.87,-2.62):
        box(13.77,13.97,y-.065,y+.065,.75,3.42,'wood',trim)
    box(13.75,14,-3.97,-2.53,3.39,3.58,'wood','#dededa')
    if not lod:
        box(13.87,13.91,-3.66,-2.83,.91,1.49,'wood','#424847')
        house.tube((13.9,-2.78,1.61),(14.02,-2.78,1.61),.052,slot='metal',color='#977b55')
        box(13.8,14,-2.38,-2.17,2.34,2.69,'metal','#494540')
    if not lod:
        for y in (-3.76,-1.78):
            for x,z in [(15.19,.6),(16.12,.15)]:
                house.tube((x,y,z),(x,y,z+.85),.024,slot="metal",color="#373b39")
            house.tube((15.19,y,1.45),(16.12,y,1),.03,slot="metal",color="#373b39")
    for j in range(4):
        box(15.04+j*.31,15.35+j*.31,-3.87,-1.65,-.18,.6-.15*j,'stone','#938f87')
    m.add(house,yaw=.104)
