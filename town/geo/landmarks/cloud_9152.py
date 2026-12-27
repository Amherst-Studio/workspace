"""Mayo-Smith House. Survey ring in the court frame, QL1 hip and ridge profiles.
Town views establish the arcade, left entrance, paired sashes and dormers.
Unseen service elevations, sash divisions and small fittings are inferred.
"""
from math import atan2, cos, sin, pi, hypot
import numpy as np
from shapely import Polygon, MultiPoint, ops
from mesh import Mesh

NAME = 'mayo_smith'
IDS = ['toa-9152']
BRICK = '#b16c3a'
LIME = '#ded2b5'
SASH = '#e8dfc9'
SLATE = '#7f7659'
IRON = '#434343'


def build(b, lod, m, pieces):
    yaw=.59
    house=Mesh()
    ring=np.array(b['ring']) @ np.array([[cos(yaw),-sin(yaw)],[sin(yaw),cos(yaw)]])
    plan=Polygon(ring)

    def height(x,y):
        # The two return ridges run along different bearings.
        east,north=x*cos(yaw)-y*sin(yaw),x*sin(yaw)+y*cos(yaw)
        west=min(10.65-1.12*abs(east+.118*north+11.21),
                 6.5+1.21*(.974*north-.225*east+21.1),
                 6.5+1.35*(5.14-.974*north+.225*east))
        right=min(10.57-1.12*abs(east-.015*north-9.87),
                  6.45+2.95*(24.8-north),6.5+1.02*(north-1.1))
        cap=12.54-.19*abs(y+.38)
        hip=min(cap,7.45+1.14*(6.08-y),7.48+1.16*(y+6.9),
                7.5+1.08*(13.74-x),7.48+1.13*(x+6.20))
        link=min(10.54-.24*abs(y),7.47+1.1*(6.1-y),7.45+1.07*(y+6.9),
                 7.4+1.14*(east+10.08),7.25+1.19*(north+8.63),7.4+1.08*(-x))
        gable=min(10.56-1.04*abs(x+7.43),10.51-1.28*max(0,-y-6.92),10.6-1.2*max(0,y+2))
        cross=min(10.63-1.11*abs(north+5.05),10.65-1.17*max(0,-east-10.55),10.5-1.2*max(0,east+4))
        wing=min(10.38-.98*abs(y+1.36),10.45-1.4*max(0,x-14.34),7.55+1.23*(x-10))
        if -9.65<x<-5.6 and y < -6.56:
            return 6.25
        if -5.6<=x<-3.2 and y<-6.5:
            return 7.48+1.16*(y+6.9)
        if x>14.6 and y<-.86:
            return 7.55
        return max(7.55 if x>13 and y<-.45 else 6.35,cross,west,right,hip,link,gable,wing)

    # Sample the fitted surfaces at ridge breaks, valleys and eaves. Clip each
    # facet back to the surveyed outline, including the two polygonal bays.
    points=[]
    for a,c in zip(ring,np.roll(ring,-1,axis=0)):
        points.extend(np.linspace(a,c,int(np.linalg.norm(c-a)/2)+2))
    for x in (-14,-12,-10,-8,-6,-4,-2,-1,4,9,10,11,12,13.5,15):
        for y in (-6.4,-4,-3,-.38,2.2,4,5.7):
            points.append((x,y))
    for n in range(-22,25):
        e=10+.015*n if n>5 else -11.21-.118*n
        for d in (0,):
            points.append(((e+d)*cos(yaw)+n*sin(yaw),n*cos(yaw)-(e+d)*sin(yaw)))
    for x in (-10,-7.43,-5):
        for y in (-7,-6,-4,-2):
            points.append((x,y))
    for e in (-10.5,-9,-8,-7,-6,-5,-4):
        for n in (-8,-5,-2):
            points.append((e*cos(yaw)+n*sin(yaw),n*cos(yaw)-e*sin(yaw)))
    for x in (-9.52,-8.45,-7.4,-6.45,-5.65):
        points.extend([(x,-6.54),(x,-6.59)])
    for x in (12.4,13.7,14.45,15.1):
        points.extend([(x,-1.4),(x,-2.8)])
    for face in ops.triangulate(MultiPoint(points)):
        cut=face.intersection(plan)
        if cut.area<.0001:
            continue
        for part in getattr(cut,'geoms',[cut]):
            if part.area<.0001:
                continue
            vertices=list(ops.orient(part).exterior.coords)[:-1]
            for k in range(1,len(vertices)-1):
                house.poly([(x,y,height(x,y)) for x,y in (vertices[0],vertices[k],vertices[k+1])],'roof_slate',SLATE)

    def panel(w,a,c,z,h,y=0,slot='brick',color=BRICK):
        if c-a>.001 and h-z>.001:
            w.poly([(a,y,z),(c,y,z),(c,y,h),(a,y,h)],slot,color)

    def opening(w,a,c,z,h,door=False,depth=.18):
        # Recess the entire sash behind a four-sided return.
        path=[(a,z),(c,z),(c,h),(a,h)]
        for (u,v),(x,y) in zip(path,path[1:]+path[:1]):
            w.poly([(u,0,v),(x,0,y),(x,depth,y),(u,depth,v)],'stone',LIME)
        panel(w,a,c,z,h,depth,'wood' if door else 'glass','#453229' if door else '#405260')
        if lod:
            return
        for u in (a,c):
            w.box(u-.055,u+.055,-.04,depth-.01,z,h,'wood',SASH)
        w.box(a-.12,c+.12,-.17,depth,z-.105,z-.023,'stone',LIME)
        w.box(a-.09,c+.09,-.065,.12,h+.01,h+.14,'stone',LIME)
        mid=(a+c)/2
        if door:
            for u in (a+.13,mid+.06):
                w.box(u,u+(c-a)*.5-.2,depth-.06,depth+.01,z+.19,z+.84,'wood','#644439')
                panel(w,u,u+(c-a)*.5-.2,z+1,h-.18,depth-.085,'glass','#334350')
            for u in (mid-.1,mid+.1):
                for v in (z+.85,z+1.28):
                    w.tube((u,depth-.14,v),(u,depth,v),.027,n=7,slot='metal',color='#ac8656')
                w.tube((u,depth-.14,z+.85),(u,depth-.14,z+1.28),.032,n=7,slot='metal',color='#ac8656')
        else:
            w.box(mid-.042,mid+.042,.016,.16,z,h,'wood',SASH)
            w.box(a,c,.021,.15,(z+h)/2-.04,(z+h)/2+.04,'wood',SASH)
            for t in (.25,.75):
                u=a+(c-a)*t
                w.box(u-.013,u+.013,.116,.165,z,h,'wood',SASH)
                v=z+(h-z)*t
                w.box(a,c,.12,.16,v-.014,v+.014,'wood',SASH)

    def row(w,length,lo,hi,bays,sill,head):
        end=0
        for x,width in bays:
            a,c=x-width/2,x+width/2
            panel(w,end,a,lo,hi)
            panel(w,a,c,lo,sill)
            panel(w,a,c,head,hi)
            opening(w,a,c,sill,head)
            end=c
        panel(w,end,length,lo,hi)

    def court(w,length):
        # Entrance and four arches, including the broad central pier.
        panel(w,0,.66,-1.2,4.57)
        panel(w,.66,2.31,-1.2,.34)
        panel(w,.66,2.31,3.09,4.57)
        opening(w,.66,2.31,.34,3.09,True,.37)
        panel(w,2.31,3.2,-1.2,4.57)
        w.box(.31,2.66,-.57,.38,.01,.329,'stone',LIME)
        for x in (.5,2.47):
            w.box(x-.14,x+.14,-.22,.02,.35,3.2,'stone',LIME)
        w.box(.28,2.69,-.3,.12,3.2,3.45,'stone',LIME)
        w.poly([(.34,-.21,3.45),(2.62,-.21,3.45),(1.48,-.21,4.14)],'stone',LIME)
        if not lod:
            for u in (.52,2.44):
                w.box(u-.22,u+.22,-.28,.044,.34,.62,'stone',LIME)
                w.box(u-.22,u+.22,-.27,.044,2.96,3.18,'stone',LIME)
            w.box(.88,2.08,-.26,.04,3.75,3.91,'stone',LIME)
            w.box(1.08,1.88,-.25,.03,3.92,4.06,'stone',LIME)
            w.tube((1.48,-.2,3.71),(1.48,-.33,3.71),.16,n=12,slot='metal',color=IRON)
        last=3.2
        for x in (5.12,8.74,12.68,16.36):
            r=1.61
            panel(w,last,x-r,-1.2,4.57)
            panel(w,x-r,x+r,-1.2,.27)
            last=x+r
            for u in (x-r,x+r):
                w.box(u-.085,u+.085,-.13,1.75,.28,2.75,'stone',LIME)
            count=3 if lod else 18
            for j in range(count):
                def arc(k,t,y):
                    a=k*pi/count
                    return (x+t*cos(a),y,2.74+t*sin(a))
                a,c=arc(j,r,0),arc(j+1,r,0)
                w.poly([c,a,(a[0],0,4.57),(c[0],0,4.57)],'brick',BRICK)
                w.poly([a,c,arc(j+1,r,1.76),arc(j,r,1.76)],'stone',LIME)
                w.poly([arc(j,r,-.12),arc(j,r+.16,-.12),arc(j+1,r+.16,-.12),arc(j+1,r,-.12)],'stone',LIME)
            if not lod:
                w.box(x-.12,x+.12,-.19,.08,4.26,4.55,'stone',LIME)
        panel(w,last,length,-1.2,4.57)
        w.box(3.16,length-.25,-.19,1.86,.03,.27,'stone','#ada28c')
        w.box(3.17,length-.23,.05,1.81,4.39,4.54,'paint',LIME)
        rear=Mesh()
        row(rear,length,.27,4.56,[(x,1.6) for x in (5.12,8.74,12.68,16.36)],.87,3.24)
        w.add(rear,(0,1.78,0))
        row(w,length,4.57,7.34,[(x,1.65) for x in (1.55,5.12,8.74,12.68,16.36)],5.02,7.04)
        for x in (3.06,10.69,18.29):
            w.box(x-.23,x+.23,-.17,.02,.28,7.37,'stone',LIME)
        w.box(0,length,-.1,.01,4.59,4.72,'brick','#71382c')

    def dormer(x,y,angle,base):
        w=Mesh()
        if lod:
            w.box(0,1.32,0,1.4,0,1.43,'roof_slate',SLATE,skip='fdb')
            opening(w,0,1.32,0,1.43)
            house.add(w,(x-.66*cos(angle),y-.66*sin(angle),base),angle)
            return
        row(w,1.32,0,1.35,[(.66,.99)],.12,1.16)
        w.box(0,1.32,.01,1.42,0,1.34,'roof_slate',SLATE,skip='fbud')
        w.box(-.14,1.46,-.18,1.49,1.35,1.47,'metal','#444448',skip='db')
        house.add(w,(x-.66*cos(angle),y-.66*sin(angle),base),angle)

    bays={0:1,1:1,2:1,3:5,4:2,5:4,6:5,7:3,8:3,9:1,10:1,11:1,12:3,13:2,14:2,15:1,16:1,17:1,18:1,20:1}
    for j,(a,c) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        w=Mesh()
        angle=atan2(*(c-a)[::-1])
        length=hypot(*(c-a))
        h=7.34 if j in (6,19) else 6.18
        if j==19:
            court(w,length)
        elif j==8:
            x=length*.51
            panel(w,0,x-.67,-1.2,3.58)
            panel(w,x+.67,length,-1.2,3.58)
            panel(w,x-.67,x+.67,-1.2,.54)
            panel(w,x-.67,x+.67,2.86,3.58)
            opening(w,x-.67,x+.67,.54,2.86,True)
            for q in range(3):
                w.box(x-.95,x+.95,-1.2+q*.34,-.86+q*.34 if q<2 else .05,-.3,.23+.15*q,'stone',LIME)
            row(w,length,3.58,h,[(x,1.25)],4.05,5.8)
            if not lod:
                for u in (1.45,8.32):
                    w.box(u-.34,u+.34,-.14,.02,1.34,1.93,'metal',IRON)
                    for k in range(5):
                        w.box(u-.3,u+.3,-.18,-.13,1.38+k*.11,1.42+k*.11,'metal','#797670')
                    w.tube((u,-.21,.16),(u,-.21,2.42),.042,slot='metal',color=IRON)
                    w.tube((u,-.18,1.05),(u,-.35,1.05),.17,slot='metal',color='#858074')
                for u in (x-1,x+1):
                    w.tube((u,-1.18,1.18),(u,-.08,1.48),.04,slot='metal',color=IRON)
                    for y,z in [(-1.18,1.18),(-.08,1.48)]:
                        w.tube((u,y,.08),(u,y,z),.04,slot='metal',color=IRON)
        else:
            count=bays[j]
            if lod and count>=2:
                count-=1
            width=min(length/count*.58,1.7)
            windows=[(length*(k+.5)/count,width) for k in range(count)]
            row(w,length,-1.2,3.64,windows,.83,3.22)
            row(w,length,3.64,h,windows,4.14,h-.39)
        # Follow the varying attic perimeter under the hips.
        samples=np.linspace(a,c,int(length/2)+2)
        for u,v in zip(samples,samples[1:]):
            house.poly([(*u,h),(*v,h),(*v,height(*v)),(*u,height(*u))],'brick',BRICK)
        if not lod and j in (16,17,18):
            w.box(0,length,-.14,.03,3.65,4.06,'stone',LIME,skip='lr')
            for u in (.08,length-.08):
                w.box(u-.07,u+.07,-.13,.03,1.1,6.12,'stone',LIME)
        if not lod:
            w.box(0,length,-.19,.04,h-.1,h+.06,'wood',SASH,skip='lr')
            if j!=19:
                w.box(0,length,-.09,.01,.38,.54,'stone',LIME,skip='lr')
            if j in (3,5,6,7,12,14):
                w.tube((.16,-.15,.18),(.16,-.15,h),.066,slot='metal',color=IRON)
        house.add(w,(*a,0),angle)
    if not lod:
        # Small hipped dormer on the returning wall to the left of the portal.
        u,v=ring[14],ring[15]
        angle=atan2(*(v-u)[::-1])
        x,y=(u+v)*.5
        dormer(x-.91*sin(angle),y+.91*cos(angle),angle,7.21)
    for x in (.2,4,7.72):
        dormer(x,-5.63,0,8.97)
    for x in (1,5,8.2):
        dormer(x,4.88,pi,9)
    for x,y,h in [(-5.33,-4.14,13.15),(-6,4.46,12.78),(12.7,2.94,13.47),(12.95,-3.04,13.48)]:
        house.box(x-.49,x+.49,y-.75,y+.75,7.35,h,'brick','#803d2c',skip='ud')
        house.box(x-.56,x+.56,y-.85,y+.85,h,h+.18,'stone','#a0826d',skip='d')
    if not lod:
        # Half-timbered gable above the projecting left bay.
        house.poly([(-9.48,-7.03,6.27),(-5.53,-7.03,6.27),(-7.43,-7.03,10.51)],'stucco',LIME)
        for x in (-8.62,-8.03,-7.44,-6.85,-6.26):
            house.box(x-.055,x+.055,-7.12,-7.01,6.3,10.48-2.12*abs(x+7.43),'wood',IRON)
        for x in (-9.48,-5.53):
            house.tube((x,-7.1,6.26),(-7.43,-7.1,10.54),.105,n=6,slot='wood',color=IRON)
    house.box(-1.48,9.49,-.85,-.12,12.21,13.75,'metal_panel','#595656')
    house.box(-1.61,9.62,-.95,-.02,13.75,14.08,'metal','#807874')
    m.add(house,yaw=yaw)
