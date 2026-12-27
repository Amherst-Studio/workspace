"""Amity and Sunset. Survey, sources and inferred sides in out/research/toa-9365.md."""
from mesh import Mesh
from math import radians

NAME = 'cloud_toa_9365'
IDS = ['toa-9365']


def build(b, lod, m, pieces):
    h = Mesh()
    trim, lap, roof = '#f4f1e9', '#e5dfd1', '#a17e6b'
    # The north gable and two progressively lower south ridges.
    def section(l, r, y, end, ridge, eave, peak, base, material):
        h.box(l,r,y,end,base,.08,'stone','#898275',skip='u')
        h.box(l,r,y,end,.08,eave,'clapboard',lap,skip='ud')
        for v in (y,end):
            p=[(l,v,eave),(r,v,eave),(ridge,v,peak)]
            h.poly(p if v==y else p[::-1],'clapboard',lap)
        for x in (l,r):
            a=x+(-.23 if x==l else .23)
            z=eave-.23*(peak-eave)/abs(x-ridge)
            h.extrude([(y-.23,z),(end+.23,z),(end+.23,z+.12),(y-.23,z+.12)],a-.04,a+.04,'paint',trim)
            q=[(a,y-.21,z+.12),(ridge,y-.21,peak+.12),(ridge,end+.21,peak+.12),(a,end+.21,z+.12)]
            top = q if x==l else q[::-1]
            soffit = [(u,v,w-.135) for u,v,w in top]
            h.poly(top,'roof_asphalt',material)
            h.poly(soffit[::-1],'wood',trim)
            for i in range(4):
                h.poly([soffit[i-1],soffit[i],top[i],top[i-1]],'paint',trim)
            for v in (y-.21,end+.21):
                h.tube((a,v,z+.05),(ridge,v,peak+.05),.095,n=6,color=trim)
            if not lod:
                for v in (y,end):
                    h.box(x-.065,x+.065,v-.065,v+.065,.115 if y< -12 else .09,eave,'paint',trim)
                h.box(a-.055,a+.055,y-.25,end+.25,z-.07,z+.035,'metal','#d2ccb9')
                h.tube((x,y+.27,base+.13),(x,y+.27,eave),.053,n=8,color=trim)
    section(-4.49,4.68,-1.98,13.19,.21,5.65,8.17,-.91,roof)
    section(-1.83,4.34,-9.66,-1.94,1.35,4.24,6.14,-.53,'#795b52')
    section(-1.805,4.315,-16.28,-9.62,1.34,2.65,4.71,-.61,'#795b52')
    section(-1.41,1.91,13.17,15.04,.25,2.85,3.46,-.61,'#76554b')
    # Enclosed west gallery and small east return.
    for l,r,y,Y,z in [(-7.91,-4.48,-2.25,4.1,2.91),(4.67,5.7,-.37,2.17,3.02)]:
        h.box(l,r,y,Y,-1,.28,'stone','#86827a')
        h.box(l,r,y,Y,.28,z,'clapboard',lap)
        h.box(l-.16,r+.16,y-.16,Y+.16,z,z+.14,'paint',trim)
        h.box(l-.18,r+.18,y-.18,Y+.18,z+.14,z+.19,'roof_membrane','#665956')

    def sash(x,y,angle,z,w=.82,H=1.48,door=False):
        f=Mesh()
        a=w/2
        f.box(-a-.09,a+.09,-.074,.014,z-.054,z+H+.09,'paint',trim)
        f.box(-a,a,-.086,-.073,z,z+H,'wood' if door else 'glass','#263949' if door else '#46555b')
        if not lod:
            for t in (-a,a):
                f.box(t-.044,t+.044,-.16,-.07,z,z+H,'paint',trim)
            f.box(-a-.12,a+.12,-.2,-.07,z-.086,z+.012,'wood',trim)
            f.box(-a-.11,a+.11,-.16,-.07,z+H,z+H+.11,'paint',trim)
            if door:
                for t in (-.22,.22):
                    for u,v in [(.12,.91),(1.05,1.92)]:
                        f.box(t-.17,t+.17,-.106,-.081,z+u,z+v,'wood','#31475b')
                f.tube((.38,-.09,z+1),(.38,-.21,z+1),.047,n=8,slot='metal',color='#bf985d')
            else:
                for dz in (.25,.5,.75):
                    f.box(-a,a,-.125,-.083,z+H*dz-.018,z+H*dz+.018,'paint',trim)
                for t in (-a/3,a/3):
                    f.box(t-.012,t+.012,-.116,-.085,z,z+H,'paint',trim)
        h.add(f,(x,y,0),radians(angle))

    for x in (-3.28,.13,3.27):
        sash(x,13.19,180,3.53)
    for x in (-.18,.63):
        sash(x,13.19,180,6.14,.6,1.04)
    for x in (-1.41,1.91):
        sash(x,14.13,90 if x>0 else -90,.91,.66,1.17)
    sash(.25,15.04,180,.085,1.03,2.11,True)
    for y in (5.36,8.21,11.29):
        for z in (.88,3.53):
            sash(4.68,y,90,z)
    for y in (5.22,7.75,10.87,1.1):
        sash(-4.49,y,-90,3.53)
        if y>4.2 and y!=7.75:
            sash(-4.49,y,-90,.81)
    for y in (-1.21,.29,1.79,3.24):
        sash(-7.91,y,-90,.92,1.04,1.29)
    sash(5.7,.9,90,1,.9,1.22)
    for y in (-3.34,-5.65,-8.27,-11.35,-14.73):
        walls = (-1.805,4.315) if y < -9.66 else (-1.83,4.34)
        for x,ang in zip(walls,(-90,90)):
            sash(x,y,ang,.85,.78,1.27)
    for x in (-.3,2.8):
        sash(x,-16.28,0,.8,.88,1.3)
    sash(-4.49,7.75,-90,.08,.95,2.12,True)
    for n in range(5):
        h.box(-5.35-.30*n,-4.49 if not n else -5.05-.30*n,7.02,8.48,-.95,.075-.178*n,'concrete','#aaa396')
    for n in range(3):
        start = len(h.v)
        h.box(-.43,.93,15.04 if not n else 15.61+.30*n,15.91+.30*n,-.63,.08-.171*n,'stone','#a09a90')
        # Fan the two lower treads to follow the crossfall.
        for j in range(start, len(h.v)):
            x, y, z = h.v[j]
            if z > -.60:
                h.v[j] = (x, y, z + .024*n*(x-.25))
    if not lod:
        for x in (-.53,1.03):
            h.box(x-.055,x+.055,15.04,15.19,1.64,1.9,'metal','#403c36')
            h.box(x-.044,x+.044,15.18,15.22,1.7,1.86,'lit_glass','#e6cd94')
        for z in (2.71,5.42):
            h.box(-4.57,4.75,13.19,13.29,z,z+.1,'paint',trim)
        for x in (-.4,.9):
            h.box(x-.07,x+.07,15.04,15.25,.08,2.31,"paint",trim)
        h.box(-.55,1.05,15.04,15.27,2.26,2.42,"paint",trim)
        h.box(-6.14,-5.7,-2.46,-2.23,.92,1.49,"metal","#87847b")
        h.tube((-5.9,-2.38,-.71),(-5.9,-2.38,.95),.033,n=7,color="#75736e")
        for y in (7.08,8.42):
            for x,z in [(-5.23,.075),(-6.4,-.637)]:
                h.tube((x,y,z-.05),(x,y,z+.86),.04,n=8,color=trim)
            h.tube((-5.23,y,.935),(-6.4,y,.223),.045,n=8,color=trim)
        for x in (-3.28,.13,3.27):
            h.box(x-.59,x+.59,13.19,13.39,5.1,5.18,"paint",trim)
    m.add(h,yaw=radians(21.9))
