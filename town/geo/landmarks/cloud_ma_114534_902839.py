"""Stadium, second south range. North orange shutters and longer east units."""
from mesh import Mesh
from math import atan2, dist
from numpy import interp

NAME = 'stadium_orange'
IDS = ['ma-114534_902839']
WALL = '#cfcecd'
CAP = '#988579'
ORANGE = '#e96a13'
ZINC = '#e6e3dc'


def build(b, lod, m, pieces):
    r = b['ring']

    # Separate roof pitches terminating at the exact survey corners.
    top = [3.01, 3.00, 2.96, 2.97]
    p = [(*a, z) for a, z in zip(r, top)]
    south, north = (sum(x[0] for x in r[1:3])/2, -32.85, 3.19), (3.30, 32.855, 3.20)
    for a, c, d, e in [(p[0], p[1], south, north), (north, south, p[2], p[3])]:
        for tri in [(a,c,d),(a,d,e)]:
            m.poly(tri, 'metal_panel', ZINC)
        if not lod:
            for j in range(1, 73):
                def line(f):
                    return tuple(u+(v-u)*f for u,v in zip(a,c)), tuple(u+(v-u)*f for u,v in zip(e,d))
                u,v = line(j/73)
                x,y = line(j/73+.00065)
                m.poly([(i,k,z+.014) for i,k,z in (u,x,y,v)], 'metal', '#dcdad5')
    m.tube((south[0],south[1]+.08,south[2]),(north[0],north[1]-.08,north[2]),.045,n=6,slot='metal',color=ZINC)
    for i, crown in [(1,south),(3,north)]:
        m.poly([p[i],p[(i+1)%4],crown],'metal_panel',WALL)

    grades = [[-10,-5,-1,2,3,4,4,3,2,2,3,3,4,3,2,0,-4,-8],
              [-8,-7,-14,-15],[-15,-11,-8,-5,-3,-1,0,2,3,5,6,7,8,7,5,3,-1,-6],[-6,-4,-3,-10]]
    for i, a in enumerate(r):
        c = r[(i+1)%4]
        length = dist(a,c)
        f = Mesh('elevation')
        # Recessed curtains behind the exposed edges of the panel piers.
        def sheet(x,y,z,h,tone,depth=0):
            f.poly([(x,depth,z),(y,depth,z),(y,depth,h),(x,depth,h)],'metal_panel',tone)
        if i == 0:
            bays = [(1.52+1.52*(j+.5),1.13,ORANGE) for j in range(12)]
            bays += [(19.76+3.05*(j+.5),2.62,ORANGE) for j in range(15)]
        elif i == 2:
            # Field view up the east drive. Two singles interrupt the wide bays.
            bays = [(1.84,2.58,ORANGE),(4.88,2.58,ORANGE),
                    (7.16,1.09,ORANGE),(8.68,1.09,ORANGE)]
            bays += [(10.98+j*3.04,2.61,ORANGE) for j in range(18)]
        elif i == 3:
            bays = [(3.82,1.16,ORANGE),(5.48,1.16,ORANGE)]
        else:
            bays = []
        eave = min(top[i],top[(i+1)%4])
        f.box(0,length,.01,.16,-.34,-.12,'concrete','#908a82',skip='lr')
        f.box(0,length,.0,.12,2.46,eave-.09,'metal_panel',WALL,skip='lr')
        f.box(0,length,-.08,.13,eave-.11,eave+.066,'metal',CAP,skip='lr')
        last = 0
        for x,width,paint in bays:
            left,right = x-width/2,x+width/2
            sill = interp(x*(len(grades[i])-1)/length,range(len(grades[i])),grades[i])/100+.062
            sheet(last,left,-.13,2.46,WALL)
            sheet(left,right,sill,2.46,paint,.083)
            f.box(left,right,-.092,.1,-.24,sill,'concrete','#b3aca1',skip='lrbd')
            if lod:
                for t in (left,right):
                    f.poly([(t,0,sill),(t,.083,sill),(t,.083,2.46),(t,0,2.46)][::1 if t==left else -1],'metal',CAP)
            if not lod:
                for t in [left,right]:
                    f.box(t-.028,t+.028,-.015,.095,sill,2.46,'metal','#625952',skip='bdu')
                f.box(left,right,-.034,.1,2.407,2.47,'metal','#655b52',skip='lrb')
                for j in range(1,29):
                    h = sill+(2.41-sill)*j/29
                    sheet(left+.028,right-.028,h,h+.009,'#963711',.079)
                f.box(right-.18,right+.025,-.044,.084,sill+.91,sill+.99,'metal','#d5d1c6')
                f.box(right-.11,right-.06,-.065,-.04,sill+.84,sill+.96,'metal','#69665f')
                sheet(right-.045,right+.056,2.5,2.56,'#eee9df',-.012)
            last = right
        sheet(last,length,-.13,2.46,WALL)
        if not lod:
            for j in range(1,round(length/.31)):
                x = length*j/round(length/.31)
                f.box(x,x+.026,-.022,.005,2.47,eave-.11,'metal_panel','#a39888',skip='bdu')
            for x in [.05,length-.05]:
                f.box(x-.05,x+.05,-.035,.03,-.23,eave-.11,'metal',CAP,skip='lru')
        if i==2 and not lod:
            f.box(.1,length-.1,-.097,-.024,2.79,2.831,'metal','#709884')
            for x in (15.62,33.86,52.1):
                f.box(x-.05,x+.05,-.144,-.02,-.22,eave,'metal','#834d43')
        if i==0:
            f.tube((.08,-.15,-.29),(.08,-.15,2.04),.064,n=8,color='#d74020')
        m.add(f,(*a,0),atan2(c[1]-a[1],c[0]-a[0]))
