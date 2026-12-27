"""MEASURED long ridge and west stair. FOUND north/west on
https://gis.amherstma.gov/images/cards/5666.pdf . INFERRED applied gambrel
verge, shutter dimensions, door panels. MADE UP east and south fenestration.
"""
from math import pi,radians
from mesh import Mesh
NAME='cloud_toa_9493'
IDS=['toa-9493']

def build(b,lod,m,pieces):
    h=Mesh()
    white='#e1e1d6'
    trim='#efeee4'
    ink='#303532'
    gray='#646462'
    oak='#806953'
    def face(x,y,a,length,bays):
        s=Mesh()
        s.box(0,length,0,.2,-1.49,.55,'concrete','#8b837a',skip='dulrb')
        def board(l,r,z,t,d=.1,c=trim):
            s.box(l,r,-d,.02,z,t,'wood',c,skip='b')
        # Build siding around individual reveals.
        cuts=sorted({0,length,*[u+j*w/2 for u,z,w,n in bays for j in (-1,1)]})
        for l,r in zip(cuts,cuts[1:]):
            base=.55
            for u,z,w,n in sorted(bays,key=lambda v:v[1]):
                if abs((l+r)/2-u)<w/2:
                    if z>base:s.box(l,r,0,.15,base,z,'clapboard',white,skip='bdu')
                    base=z+(2.09 if not n else 1.44)
            s.box(l,r,0,.15,base,5.99,'clapboard',white,skip='bdu'+('l' if l==0 else '')+('r' if r==length else ''))
        for u,z,w,n in bays:
            l=u-w/2;r=u+w/2;t=z+(2.09 if not n else 1.44)
            s.box(l,r,.064,.12,z,t,'glass' if n else 'wood','#39494f' if n else '#c3bfae',skip='udblr')
            for p in (l,r):s.box(p-.054,p+.054,-.082,.08,z,t,'wood',trim,skip='bdu')
            board(l-.09,r+.09,t,t+.096)
            if n:
                board(l-.1,r+.1,z-.073,z,.14)
                if n==2:board(u-.047,u+.047,z,t,.064)
                if not lod:
                    board(l,r,z+.68,z+.739,.045)
                if x>0 and y>0 or x<0 and y>0 and z>3.8:
                    for p in (l-.305,r+.305):
                        if u==1.32 and p>u:continue
                        board(p-.183,p+.183,z-.01,t+.01,.052,ink)
                        if not lod:
                            for j in range(13):board(p-.155,p+.155,z+.065+j*.106,z+.097+j*.106,.066,'#39433d')
            else:
                s.box(l+.12,r-.12,.025,.078,z+1.07,t-.16,'glass','#455057',skip='b')
                if not lod:
                    for j in (-.18,.18):s.box(u+j-.145,u+j+.145,.031,.065,z+.14,z+.87,'wood',trim)
                    s.tube((l+.1,.06,z+.94),(l+.1,-.068,z+.94),.043,n=8,slot='metal',color='#665641')
                    board(l-.32,l-.18,z+1.52,z+1.81,.17,ink)
                    s.box(l-.305,l-.195,-.191,-.165,z+1.58,z+1.76,'lit_glass','#e7d4ad')
        h.add(s,(x,y,0),a)
    face(3.87,9.2,pi,7.74,[(1.32,1.12,1.06,1),(3.23,1.12,.87,1),(5.42,.57,.98,0),(3.84,4.11,1.65,2)])
    face(-3.87,9.2,-pi/2,18.51,[(2.55,4.08,1.33,2),(5.9,4.09,.79,1),(7.9,3.56,.95,0),(10.9,4.12,.83,1),(15.32,4.08,1.52,2),(2.35,1.12,.92,1),(10.44,1.13,1.48,2),(15.25,1.14,.89,1)])
    face(-3.87,-9.31,0,7.74,[(u,z,1.14,2)for z in (1.07,4.05)for u in (1.61,5.68)])
    face(3.87,-9.31,pi/2,18.51,[(u,z,w,n)for z in (1.09,4.09)for u,w,n in [(2.2,1.5,2),(6.7,.87,1),(10.53,.87,1),(15.57,1.51,2)]])
    for y,k in [(9.2,-1),(-9.31,1)]:
        h.poly([(-3.87*k,y,5.99),(3.87*k,y,5.99),(0,y,7.98)],'clapboard',white)
    g=Mesh()
    g.extrude([(-4.17,5.81),(0,7.93),(4.17,5.81),(4.17,5.96),(0,8.08),(-4.17,5.96)],-9.6,9.53,'roof_asphalt',gray)
    h.add(g,yaw=pi/2)
    for k in (-1,1):
        x=3.96*k
        h.box(x-.108,x+.108,-9.54,9.49,5.77,5.94,'wood',trim)
        for y in (-9.19,9.04):h.tube((x,y,-1.47),(x,y,5.83),.052,n=6,slot='metal',color=trim)
        # Broken rake returns over the narrow shed hood.
        for A,B in [((3.65,3.52),(2.14,6.87)),((2.14,6.87),(0,7.98))]:
            h.tube((k*A[0],9.51,A[1]),(k*B[0],9.51,B[1]),.116,n=7,slot='wood',color=trim,caps=False)
            h.tube((k*A[0],9.33,A[1]),(k*B[0],9.33,B[1]),.144,n=7,slot='metal',color='#575453',caps=False)
    h.extrude([(9.18,3.54),(10.47,3.2),(10.47,3.34),(9.18,3.68)],-3.72,3.72,'roof_asphalt','#595555')
    h.box(-3.74,3.74,10.42,10.54,3.16,3.32,'wood',trim)
    h.box(-.83,-.21,4.16,4.91,7.12,8.84,'brick','#805248')
    h.box(-.9,-.14,4.1,4.97,8.84,8.98,'stone','#746e67')
    for y in (9.2,-9.31):
        for x in (-3.8,3.8):
            h.box(x-.083,x+.083,y-.067,y+.067,.54,5.98,'wood',trim)
    h.box(-.44,.44,9.19,9.28,6.61,6.96,'metal',ink)
    for j in range(3):h.box(-.46,.46,9.26,9.31,6.62+j*.117,6.66+j*.117,'wood',white)
    # Crossfall eases out over the first steps to meet level thresholds.
    def flight(l,r,toe,end,n,z0,z1,dz,mat,col):
        # Stone bears on a continuous footing below grade. Only the timber
        # stair has a fixed thickness relative to its sloping tread surface.
        masonry=mat=='stone'
        footing=-.24
        for j in range(1,n):
            y=toe+(end-toe)*(j-1)/(n-1)
            Y=toe+(end-toe)*j/(n-1)
            a=z0+(dz-z0)*j/n;d=z1+(dz-z1)*j/n
            h.poly([(l,Y,a),(r,Y,d),(r,y,d),(l,y,a)],mat,col)
            left,right=(footing,footing) if masonry else (a-.21,d-.21)
            h.poly([(l,y,left),(l,y,a),(r,y,d),(r,y,right)],mat,col)
            for x,z,k in [(l,a,1),(r,d,-1)]:
                bottom=footing if masonry else z-.21
                points=[(x,Y,bottom),(x,Y,z),(x,y,z),(x,y,bottom)]
                h.poly(points[::k],mat,col)
            h.poly([(l,y,left),(r,y,right),(r,Y,right),(l,Y,left)],mat,col)
    flight(-2.28,-.82,10.75,10.09,3,.016,.142,.57,'stone','#968d82')
    h.box(-2.28,-.82,9.17,10.09,-.24,.57,'stone','#968d82')
    flight(-5,-3.9,7.5,2.47,22,-.398,-.258,3.56,'wood',oak)
    h.box(-5.04,-3.86,.05,2.47,3.35,3.56,'wood',oak)
    for x in (-4.96,-3.95):
        h.box(x-.052,x+.052,7.36,7.47,-.66,.84,'wood',oak)
        for y in (.14,2.38):h.box(x-.058,x+.058,y-.058,y+.058,-1.13,4.49,'wood',oak)
        for z in (0,.91):
            h.tube((x,2.46,3.49+z),(x,7.47,-.24+z),.076,n=5,slot='wood',color=oak)
        if not lod:
            for j in range(21):
                y=2.62+j*.234;z=3.48-(y-2.46)*.745
                h.box(x-.025,x+.025,y-.027,y+.027,z-.025,z+.9,'wood',oak)
    if not lod:
        for j in range(12):
            v=.28+j*.173
            h.box(-4.99,-4.934,v,v+.04,3.55,4.42,'wood',oak)
        for j in range(5):
            u=-4.83+j*.173
            h.box(u,u+.04,.108,.162,3.55,4.42,'wood',oak)
    h.box(-5.03,-3.88,.07,.19,4.41,4.52,'wood',oak)
    h.box(-5.03,-4.9,.15,2.45,4.4,4.51,'wood',oak)
    m.add(h,yaw=radians(-.83))
