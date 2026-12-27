"""First Churches, Northampton.
MEASURED 2024 twin nave pitches, cross roofs, rear wings and 54.24 m spire.
FOUND https://commons.wikimedia.org/wiki/File:First_Church,_Main_Street,_Northampton,_2011.jpg
brownstone, pointed portals, divided west lights, clock and tall louvres.
INFERRED belfry taper, truncated tower base at measured lot line.
MADE UP hidden aisle windows, clock hands, lancet tracery and annex doors.
"""
import math
from shapely.geometry import Polygon,box
from shapely.geometry.polygon import orient
from mesh import Mesh

IDS=['ma-106746_897150']
NAME='cloud_street_boxes_04_ma_106746_897150'
ROCK='#b6763d'
SAND='#b78359'
DARK='#593c30'
SLATE='#484647'
GLASS='#546062'


def build(b,lod,m,pieces):
    a=math.radians(-37)
    c,s=math.cos(a),math.sin(a)
    ring=[(c*x+s*y,c*y-s*x) for x,y in b['ring']]
    site=Polygon(ring)
    q=Mesh()

    def arch(w,x,z,r,h,door=False,vent=False):
        # Local coordinates in a recessed panel, outside toward -Y.
        def profile(radius,foot):
            return [(x-radius,foot),(x+radius,foot)]+[
                (x+radius*t,z+h+radius*1.47*(1-abs(t)**1.62))
                for t in (1,.83,.61,.33,0,-.33,-.61,-.83,-1)]
        outer=profile(r+.18,z-.09)
        inner=profile(r,z)
        w.poly([(u,.176,v) for u,v in inner],'glass',GLASS if not vent else '#292826')
        for i in range(len(inner)):
            def P(path,k,d):
                u,v=path[k]
                return u,d,v
            w.poly([P(outer,i-1,.02),P(outer,i,.02),P(inner,i,.02),P(inner,i-1,.02)],'stone',SAND)
            if not lod:
                w.poly([P(inner,i-1,.02),P(inner,i,.02),P(inner,i,.18),P(inner,i-1,.18)],'stone',DARK)
        if lod:return
        if door:
            for side in (-1,1):
                u=x+side*r*.49
                w.box(u-.48*r,u+.48*r,.112,.17,z,z+2.1,'wood','#66372b')
                for k in range(2):
                    w.box(u-.36*r,u+.36*r,.097,.12,z+.14+k*.94,z+.91+k*.94,'wood','#4c2b24')
                u=x+side*.14
                w.box(u-.026,u+.026,.044,.117,.85,1.36,'metal','#ce9e57')
            w.box(x-r-.1,x+r+.1,-.37,.2,z-.13,z-.01,'stone',SAND)
        elif vent:
            for j in range(9):
                w.box(x-r+.03,x+r-.03,.05,.162,z+.24+j*h/9,z+.48+j*h/9,'metal','#645c52')
        else:
            for u in (-.66,-.33,0,.33,.66):
                w.box(x+r*u-.05,x+r*u+.05,.08,.17,z+.02,z+h,'stone',SAND)
            for j in range(1,4):
                v=z+j*h/4
                w.box(x-r+.01,x+r-.01,.064,.13,v,v+.061,'metal',DARK)
            if r>2:
                for dx,dz in [(0,2.2),(-1.0,.48),(1.0,.48)]:
                    for R,d,col in ((.94,.129,SAND),(.78,.112,GLASS)):
                        w.tube((x+dx,d,z+h+dz),(x+dx,d+.012,z+h+dz),R,n=16,slot='stone',color=col)

    def panel(j,u,v,windows):
        nonlocal site
        p,r=ring[j],ring[(j+1)%len(ring)]
        t=math.atan2(r[1]-p[1],r[0]-p[0])
        def world(x,y):
            return p[0]+x*math.cos(t)-y*math.sin(t),p[1]+x*math.sin(t)+y*math.cos(t)
        site=site.difference(Polygon([world(x,y) for x,y in [(u,-.1),(v,-.1),(v,.21),(u,.21)]]))
        w=Mesh()
        for z,R,h,door in windows:
            arch(w,(u+v)/2,z,R,h,door)
        for z in (.34,5.7):
            if z>4 and j not in (7,8,9):continue
            if z<1 and windows[0][-1]:continue
            w.box(u+.01,v-.01,.009,.215,z,z+.16,'stone',SAND)
        q.add(w,(*p,0),t)

    panel(8,6.55,15.35,[(.11,1.41,2.45,True),(7,3.42,6.68,False)])
    panel(8,1.1,5.25,[(.11,1.06,2.28,True)])
    for j,centres in [(7,[17.3,24.4,28.65,32.9,37.15,41.4]),
                      (9,[7.8,12,16.2,20.4,25.4,30.6])]:
        for x in centres:
            if not lod:panel(j,x-1.64,x+1.64,[(1.55,.98,5.04,False)])
    if not lod:
        for x in (1.8,4.5,7.1):panel(5,x-1.08,x+1.08,[(1,.61,2.71,False)])
        panel(4,4,7.4,[(.1,.88,2.1,True)])
        for x in (4,8,12):
            panel(15,x-1.45,x+1.45,[(.83,.74,1.44,False)])

    def plane(bounds,z,material=SLATE,foot=-1.2):
        parts=site.intersection(box(*bounds))
        for g in getattr(parts,'geoms',[parts]):
            if g.geom_type!='Polygon' or g.area<.001:continue
            path=list(orient(g).exterior.coords)
            pts=[(x,y,z(x,y)) for x,y in path]
            q.poly(pts[:-1],'roof_slate',material)
            for p,r in zip(pts,pts[1:]):
                q.poly([(*p[:2],foot),(*r[:2],foot),r,p],'stone',ROCK)

    # Expose the clock shaft through the north-east corner of the roof.
    tower=site.intersection(box(24.41,4.12,32,11))
    site=site.difference(box(24.41,4.12,32,11))
    # Nave and aisle pitches change at the clerestory.
    for lo,hi in [(-14,-8.1),(-8.1,-1.74),(-1.74,4.6),(4.6,12)]:
        def nave(x,y):
            d=abs(y+1.74)
            return 23.43-1.35*min(d,6.35)-.724*max(0,d-6.35)
        plane((-3.22,lo,32,hi),nave)
    # Opposed transept gables. Clip their returns to the nave slopes.
    for side in (-1,1):
        y=10.56 if side==1 else -12.52
        for x,X in [(.44,3.52),(3.52,6.6)]:
            def cross(u):return 17.4-1.16*abs(u-3.52)
            def join(u):
                h=cross(u)
                return -1.74+side*(6.35+(14.8575-h)/(.724 if h<14.8575 else 1.35))
            A,B=(x,X) if side<0 else (X,x)
            q.poly([(A,y,cross(A)),(B,y,cross(B)),(B,join(B),cross(B)),(A,join(A),cross(A))],'roof_slate',SLATE)
            q.poly([(A,y,9.95),(B,y,9.95),(B,y,cross(B)),(A,y,cross(A))],'stone',ROCK)
            for u in (x,X):
                if u==3.52:continue
                face=[(u,y,9.95),(u,y,cross(u)),(u,join(u),cross(u))]
                q.poly(face if u==B else face[::-1],'stone',ROCK)

    # Chapel and cross passage, then the western range and low link.
    for y,Y in [(-14,-1.9),(-1.9,11)]:
        plane((-6.84,y,-3.22,Y),lambda u,v:10.56-.242*abs(v+1.9))
    for x,X in [(-13.47,-8.55),(-8.55,-6.84)]:
        for y,Y in [(-14,-12.4),(-12.4,-10),(-10,-2.74),(-2.74,6.05),(6.05,11)]:
            def chapel(u,v):
                return 11.96-1.14*abs(u+8.55)-.65*max(0,v-6.05,-10-v)
            plane((max(-10.7,x) if y>=-12.4 and Y<=-2.74 else x,y,X,Y),chapel)
    for x,X in [(-23.54,-18.13),(-18.13,-16.65)]:
        plane((x,-20,X,-2.74),lambda u,v:11.11-1.12*abs(u+18.13))
    plane((-16.65,-20,-13.47,-12.4),lambda u,v:11.11-1.12*abs(u+18.13))
    for y,Y in [(-12.4,-7.94),(-7.94,-2.74)]:
        plane((-16.65,y,-10.7,Y),lambda u,v:9.62-.395*abs(v+7.94))
    q.box(-18.94,-17.47,-13.91,-12.38,10.03,12.24,'stone',ROCK)
    plane((-24,-5,-23.54,-2.74),lambda u,v:5.42)
    plane((-24,-2.74,-13.47,8),lambda x,y:5.44-.015*y,'#817970')
    plane((-24,8,-13.47,11),lambda x,y:5.32-.54*(y-8))
    for y,Y in [(-5,3.45),(3.45,8)]:
        plane((-37,y,-24,Y),lambda u,v:max(1.55,5.34-abs(v-3.45)))
    site=tower
    plane((24,4,32,11),lambda x,y:13.1)

    # Tower is narrower on the street side in the record than in the cloud.
    # Keep the whole shaft within the survey and centre the needle above it.
    cx,cy=26.79,7
    q.box(24.55,29.03,4.27,9.73,10,28.24,'stone',ROCK)
    for x in (24.43,28.71):
        for y in (4.15,9.37):
            q.box(x,x+.53,y,y+.56,12.96,28.55,'stone',DARK)
    for z in (17.51,23.21,27.97):
        q.box(24.4,29.18,4.11,9.89,z,z+.25,'stone',SAND)
    for x,y,t in [(29.24,7,90),(24.34,7,-90),(cx,9.95,180),(cx,4.05,0)]:
        w=Mesh()
        arch(w,0,16.1,1.33,4.61,vent=True)
        for R,D,col in [(1.62,.088,DARK),(1.41,.063,SAND),(1.23,.04,'#e3d6bf')]:
            w.tube((0,D,25.52),(0,D+.022,25.52),R,n=12 if lod else 32,slot='stone',color=col)
        if not lod:
            for j in range(12):
                u=math.pi*j/6
                w.tube((.99*math.cos(u),.013,25.52+.99*math.sin(u)),
                       (1.16*math.cos(u),.013,25.52+1.16*math.sin(u)),.042,n=5,slot='metal',color=DARK)
            for X,Z in [(-.66,.42),(.65,.79)]:
                w.tube((0,.008,25.52),(X,.008,25.52+Z),.056,n=6,slot='metal',color='#262425')
        q.add(w,(x,y,0),math.radians(t))
    q.box(24.42,29.16,4.12,9.88,28.25,28.61,'stone',ROCK)
    for i in range(8):
        def vertex(j,r,h):
            t=math.pi*(j+.5)/4
            return cx+r*math.cos(t),cy+r*math.sin(t)*1.17,h
        A,B=vertex(i,2.56,28.6),vertex(i+1,2.56,28.6)
        tip=(27.61,7,54.24)
        q.poly([A,B,tip],'roof_slate',DARK if i%2 else ROCK)
        if not lod:q.tube(A,tip,.076,.022,n=6,slot='stone',color=SAND)
    if not lod:
        # Narrow string courses, lanterns and concentric stone archivolts.
        p,r=ring[8:10]
        t=math.atan2(r[1]-p[1],r[0]-p[0])
        w=Mesh()
        for x,z,R,h in [(10.95,.11,1.41,2.45),(10.95,7,3.42,6.68),(3.175,.11,1.06,2.28)]:
            for radius,col in [(R+.29,DARK),(R+.44,SAND)]:
                def rim(k):
                    u=k/12-1
                    return x+radius*u,.088,z+h+radius*1.47*(1-abs(u)**1.62)
                for k in range(24):
                    w.tube(rim(k),rim(k+1),.066,n=6,slot='stone',color=col,caps=False)
                for u in (x-radius,x+radius):
                    w.tube((u,.088,z),(u,.088,z+h),.066,n=6,slot='stone',color=col)
        for u in (8.53,13.34):
            w.box(u-.11,u+.11,.038,.211,2.16,2.82,'metal','#493931')
            w.box(u-.08,u+.08,.009,.042,2.25,2.68,'lit_glass','#f7d398')
        q.add(w,(*p,0),t)
    m.add(q,yaw=a)
