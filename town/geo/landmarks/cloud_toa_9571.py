"""Court below the turnaround. North lawn entries, south patio screens."""
from math import pi
from mesh import Mesh

IDS=['toa-9571']
NAME='amity_circle_lawn'
white='#e4e5df'
blue='#78838a'
dark='#374958'
roof='#a59e92'


def build(b,lod,m,pieces):
    h=Mesh()
    box=h.box
    def volume(l,r,s,n,e):
        box(l,r,s,n,-1.79,.33,'concrete','#918876')
        box(l,r,s,n,.33,e,'clapboard',blue)

    returns=[(-10.1,-7.22,7.16),(-4.95,-5.26,5.58),(.21,-5.26,5.58),(5.47,-5.26,5.58),(10.62,-3.34,6.04)]
    def run(l,r,s,n,y,z):
        a=z-.75*(y-s)
        c=z-.75*(n-y)
        base=min(a,c)-.2
        volume(l,r,s,n,base)
        h.extrude([(s,base),(n,base),(n,c-.14),(y,z-.14),(s,a-.14)],l,r,'clapboard',blue)
        for edge in (s-.19,n+.19):
            t=z-abs(edge-y)*.75
            h.extrude([(edge,t),(edge,t-.14),(y,z-.14),(y,z)],l-.15,r+.15,'roof_asphalt',roof)
            start=l-.16
            for x,wall,_ in returns:
                if edge<s and wall==s:
                    box(start,x-1.61,edge-.04,edge+.04,t-.24,t-.1,'paint',white)
                    start=x+1.61
            box(start,r+.16,edge-.04,edge+.04,t-.24,t-.1,'paint',white)
    run(-12.9,-7.72,-7.22,3.39,-2.03,11.05)
    run(-7.72,7.8,-5.26,5.17,-.07,9.63)
    run(7.8,13.47,-3.34,7.14,1.77,9.88)
    run(-14.6,-12.9,-4.57,.91,-1.86,6.04)
    run(13.47,14.4,.3,4.57,2.4,5.81)

    def window(x,y,z,w,t,angle=0):
        f=Mesh()
        a=w/2
        f.box(-a-.05,a+.05,-.085,.018,z-.045,z+t+.05,'paint',white)
        f.box(-a,a,-.095,-.076,z,z+t,'glass',dark,skip='lrudb' if lod else '')
        if not lod:
            for u in (-a,a):
                f.box(u-.027,u+.027,-.145,-.066,z+.01,z+t-.01,'paint',white)
            f.box(-a-.063,a+.063,-.16,-.06,z-.07,z-.012,'paint',white)
            for j in (1,2,3):
                q=z+t*j/4
                d=.024 if j==2 else .008
                f.box(-a+.01,a-.01,-.117,-.09,q-d,q+d,'paint',white)
            for u in (-a/3,a/3):
                f.box(u-.009,u+.009,-.105,-.087,z+.015,z+t-.015,'paint',white)
        h.add(f,(x,y,0),angle)

    # The east door opens beside a glazed return. Western bay stands a storey above the garden.
    for x,n,y,e in [(-11.06,4.21,3.39,6.85),(-5.87,6.12,5.17,5.53),(-.76,6.12,5.17,5.55),(4.42,6.29,5.17,5.58),(11.5,8.02,7.14,5.96)]:
        volume(x-1.86,x+1.86,y,n,e)
        bay=Mesh()
        bay.extrude([(-1.86,e),(0,e+1.43),(1.86,e)],y-1.94,n,'clapboard',blue)
        for u in (-2.08,2.08):
            bay.extrude([(0,e+1.59),(u,e-.01),(u,e-.17),(0,e+1.43)],y-1.94,n+.18,'roof_asphalt',roof)
            bay.extrude([(0,e+1.55),(u,e-.05),(u,e-.2),(0,e+1.4)],n+.18,n+.23,'paint',white)
        h.add(bay,(x,0,0),pi/2)
        box(x-.21,x+.21,n,n+.11,e+.59,e+1.12,'paint',white)
        for j in (-1,0,1):
            window(x+j*1.04,n,e-4.46,.69 if j else 1.16,1.8,pi)
            window(x+j*1.04,n,e-1.84,.69 if j else 1.16,1.12 if j else 1.74,pi)
        if not lod:
            for j in range(6):
                z=e+.65+j*.072
                box(x-.17,x+.17,n+.1,n+.13,z,z+.041,'metal',dark)
            for u in (x-1.81,x+1.81):
                box(u-.047,u+.047,n-.06,n+.06,.3,e-.04,'paint',white)
            h.tube((x-1.89,n,.03),(x-1.89,n,e-.07),.044,n=6,slot='metal',color=white)
    for z in (1.19,4.04):
        window(9.64,7.59,z,.62,1.59,-pi/2)

    for x,y,z,slope in [(-8.47,3.39,-.36,.065),(-3.3,5.17,.212,.007),(1.82,5.17,.272,.008),(7.05,5.17,.316,-.014),(8.72,7.14,.351,.01)]:
        step=Mesh()
        step.box(-.58,.58,0,.95,-1.12,z,'concrete','#a6a18f')
        step.v=[(a,c,t+slope*a/.58 if t==z and c>.9 else t) for a,c,t in step.v]
        h.add(step,(x,y,0))
        box(x-.53,x+.53,y-.02,y+.1,z,z+2.26,'paint',white)
        box(x-.44,x+.44,y+.092,y+.11,z+.04,z+2.19,'wood','#652723')
        box(x-.35,x+.35,y+.11,y+.123,z+.28,z+2.04,'glass',dark)
        if not lod:
            for u in (x-.49,x+.49):
                box(u-.038,u+.038,y+.08,y+.19,z+.01,z+2.24,'paint',white)
            box(x-.51,x+.51,y+.09,y+.22,z-.02,z+.029,'metal',white)
            box(x+.33,x+.42,y+.12,y+.21,z+.91,z+1.02,'metal','#c7ad80')
            box(x-.075,x+.075,y,y+.13,z+2.54,z+2.74,'metal','#555555')
            box(x-.052,x+.052,y+.13,y+.15,z+2.58,z+2.69,'lit_glass','#f3ebdb')

    for x,y,t in returns:
        volume(x-1.51,x+1.51,y-1,y,t-.97)
        h.extrude([(y-1,t-.97),(y,t-.97),(y,t-.19),(y-1,t-.94)],x-1.51,x+1.51,'clapboard',blue)
        h.extrude([(y,t-.06),(y-1.19,t-.95),(y-1.19,t-1.09),(y,t-.2)],x-1.61,x+1.61,'roof_asphalt',roof)
        for u in (-.58,.58):
            window(x+u,y-1,.43,1.01,2.1)
            if x<-8:window(x+u,y-1,3.57,.86,1.32)
        if -6<x<6:
            for k in (1.12,3.23):
                box(x+2.12,x+2.21,y-k-.05,y-k+.05,-.62,1.54,'wood','#574d46')
            for z in (-.21,1.47):
                box(x+2.11,x+2.22,y-3.29,y-1.06,z,z+.08,'wood','#574d46')
            if not lod:
                for j in range(23):
                    a=j*.16-1.56
                    for d in (-1,1):
                        def slat(q):
                            return (x+2.16,y-1.12-a-q,-.16+q if d>0 else 1.5-q)
                        h.tube(slat(max(0,-a)),slat(min(1.66,2.11-a)),.023,n=4,slot='wood',color='#685b52')
    for z in (1.12,3.06):
        window(-14.6,-1.79,z,1.51,1.34,-pi/2)
        window(14.4,2.41,z,1.34,1.31,pi/2)
    window(-12.9,-2.15,6.73,1.51,1.65,-pi/2)
    window(13.47,1.65,6.25,1.15,1.39,pi/2)
    for x,cap in [(-2.92,7.06),(2.36,7.41),(7.4,8.89)]:
        box(x-.44,x+.44,-4.85,-3.91,5.45,cap,'clapboard',blue)
        box(x-.48,x+.48,-4.91,-3.85,cap,cap+.12,'metal',dark)
    m.add(h,yaw=.06)
