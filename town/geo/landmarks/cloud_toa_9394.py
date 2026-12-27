"""MEASURED gambrels and open side porch. FOUND west and north on
https://gis.amherstma.gov/images/cards/2533.pdf and
https://ssl.cdn-redfin.com/photo/52/bigphoto/938/72106938_0.jpg .
INFERRED porch rails and reveals. MADE UP rear service entry and south lights.
"""
from mesh import Mesh
from math import pi,radians
NAME='cloud_toa_9394'
IDS=['toa-9394']

def build(b,lod,m,pieces):
    # x runs toward the side porch, y away from the front walk.
    h=Mesh()
    cedar='#704d42'
    edge='#ebe5da'
    roof='#615649'
    rock='#71685a'
    def sash(o,x,y,z,w,t,n=1):
        def strip(l,r,a,b,d,c=edge,slot='wood'):
            o.box(l,r,y-d,y+.01,a,b,slot,c,skip='b')
        l=x-w/2;r=x+w/2
        if lod:
            strip(l-.08,r+.08,z-.08,z+t+.06,.07)
            strip(l,r,z,z+t,.092,'#38434c','glass')
            return
        o.box(l,r,y+.065,y+.084,z,z+t,'glass','#34424e',skip='budlr')
        for j in range(n+1):
            c=l+w*j/n
            o.box(c-.055,c+.055,y-.072,y+.082,z,z+t,'wood',edge,skip='bdu')
        strip(l-.11,r+.11,z-.11,z,.143)
        strip(l-.09,r+.09,z+t,z+t+.083,.104)
        strip(l,r,z+.5*t,z+.5*t+.055,.038)
        for j in range(n):
            a=l+(j+.5)*w/n
            o.box(a-.014,a+.014,y+.024,y+.066,z+.5*t+.05,z+t,'wood',edge,skip='b')
    def elevation(x,y,a,L,base,H,windows):
        o=Mesh()
        if base<1:o.box(0,L,0,.19,-.64,base,'stone',rock,skip='bdulr')
        cuts=sorted({0,L,*[u+w*j/2 for u,z,w,t,n in windows for j in (-1,1)]})
        for l,r in zip(cuts,cuts[1:]):
            v=base
            for u,z,w,t,n in sorted(windows,key=lambda q:q[1]):
                if abs((l+r)/2-u)<w/2:
                    if z>v:o.box(l,r,0,.17,v,z,'wall_shingle',cedar,skip='bdu')
                    v=z+t
            if H>v:o.box(l,r,0,.17,v,H,'wall_shingle',cedar,skip='bdu'+('l' if not l else '')+('r' if r==L else ''))
        for u,z,w,t,n in windows:
            if n:sash(o,u,0,z,w,t,n)
            else:
                o.box(u-w/2,u+w/2,.037,.128,z,z+t,'wood','#c9c4b7')
                for j in (-1,1):
                    p=u+j*w/2
                    o.box(p-.074,p+.074,-.11,.09,z,z+t,'wood',edge,skip='bud')
                o.box(u-w/2-.15,u+w/2+.15,-.14,.07,z+t,z+t+.16,'wood',edge)
                o.box(u-.38,u+.38,-.006,.048,z+1,z+1.93,'glass','#394349')
                if not lod:
                    for j in (.17,.58,1.46):o.box(u-.395,u+.395,-.034,.039,z+j,z+j+.06,'wood',edge)
                    o.tube((u+.354,.041,z+.93),(u+.354,-.13,z+.93),.055,slot='metal',color='#685344')
                    for j in (-1,1):
                        if n==0 and w==1 and j==1:continue
                        p=u+j*1.13
                        o.box(p-.08,p+.08,-.195,.025,z+1.37,z+1.69,'metal','#443b36')
                        o.box(p-.067,p+.067,-.222,-.17,z+1.42,z+1.64,'lit_glass','#e2ce99')
        h.add(o,(x,y,0),a)
    # Follow each roof fold to its bearing line, 40 mm into the roof skin.
    profile=[(-5.67,3.98),(-4.16,7.72),(.14,10.91),(4.28,7.62),(5.62,3.96)]
    def bearing(p,y):
        for (a,z),(b,t) in zip(p,p[1:]):
            if a<=y<=b:return z+(t-z)*(y-a)/(b-a)-.11
        raise ValueError(y)
    west,east=bearing(profile,-5.32),bearing(profile,5.12)
    elevation(-6.17,-5.32,0,11.32,.81,west,[(1.9,1.44,2.59,1.72,3),(5.26,.83,1.16,2.11,0),(8.86,1.42,2.48,1.74,3)])
    elevation(5.15,5.12,pi,11.32,.81,east,[(1.3,1.37,1.29,1.7,2),(4.69,1.37,1.07,1.7,1),(8,1.42,1,1.67,1)])
    for x,k in [(-6.17,1),(5.15,-1)]:
        elevation(x,5.12*k if k==1 else -5.32,-k*pi/2,10.44,.81,4.04,[(u,1.42,1,1.68,1) for u in (2.38,4.04,7.35)])
        g=[(-5.32,4.04),(5.12,4.04),(5.12,east),(4.28,7.51),(.14,10.80),(-4.16,7.61),(-5.32,west)]
        h.poly([(x,y,z)for y,z in g][::-k],'wall_shingle',cedar)
        o=Mesh()
        for u in (-2.6,.15,2.44):
            o.box(u-.57,u+.57,-.025,.035,4.79,6.49,'glass','#3e474a',skip='udb')
            if lod:continue
            for v in (4.74,5.57,6.49):o.box(u-.66,u+.66,-.128,.015,v,v+.075,'wood',edge)
            for v in (u-.584,u+.584):o.box(v-.047,v+.047,-.106,.016,4.815,6.49,'wood',edge)
        o.box(-.79,.79,-.042,.02,7.58,8.9,'glass','#46505a',skip='b')
        for u in (-.83,0,.83):o.box(u-.06,u+.06,-.11,.02,7.54,8.94,'wood',edge)
        h.add(o,(x,0,0),-k*pi/2)
    # Main roof and intersecting western gambrels.
    def fold(o,x,X,p,color):
        o.extrude(p+[(u,v-.15) for u,v in reversed(p)],x,X,'roof_slate',color)
    fold(h,-6.95,5.39,profile,roof)
    for x in (-6.96,5.4):
        for (y,z),(Y,Z) in zip(profile,profile[1:]):h.tube((x,y,z-.11),(x,Y,Z-.11),.123,n=5,slot='wood',color=edge,caps=False)
    for c in (-4.44,2.56):
        q=Mesh()
        hood=[(-2.11,6.87),(-1.59,8.18),(0,9.49),(1.59,8.18),(2.11,6.87)]
        fold(q,-5.87,-1.62,hood,roof)
        h.add(q,(c,0,0),pi/2)
        elevation(c-1.94,-5.56,0,3.88,3.97,6.98,[(1.07,4.59,1.01,1.74,1),(2.8,4.59,1.01,1.74,1)])
        shoulder=bearing(hood,1.94)
        p=[(-1.94,6.98),(1.94,6.98),(1.94,shoulder),(1.59,8.07),(0,9.38),(-1.59,8.07),(-1.94,shoulder)]
        h.poly([(c+u,-5.56,z)for u,z in p],'wall_shingle',cedar)
        for (u,z),(v,t) in zip(p[2:-1],p[3:]):h.tube((c+u,-5.89,z),(c+v,-5.89,t),.115,n=6,slot='wood',color=edge,caps=False)
        h.box(c-.36,c+.36,-5.61,-5.54,7.14,7.91,'glass','#343844')
        for u in (-.4,.4):h.box(c+u-.045,c+u+.045,-5.68,-5.53,7.11,7.95,'wood',edge)
        for z in (7.04,7.95):h.box(c-.49,c+.49,-5.7,-5.53,z,z+.084,'wood',edge)
        for x in (c-1.94,c+1.94):
            h.poly([(x,-5.56,3.97),(x,-5.32,3.97),(x,-4.21,shoulder),(x,-5.56,shoulder)][::1 if x>c else -1],'wall_shingle',cedar)
        h.box(c-1.97,c+1.97,-5.61,-5.27,3.91,4.01,'wood',edge)
    elevation(-2.5,-5.51,0,3.12,3.99,7.05,[(1.56,4.73,2.37,1.59,3)])
    h.box(-2.50,.62,-5.55,-5.29,3.93,4.02,'wood',edge)
    fold(h,-2.54,.67,[(-5.81,6.98),(-2.9,8.64)],roof)
    # Three separate east returns rise above the rear service room.
    for c,w,Y,Z in [(-4.65,1.42,5.94,8.17),(-.92,1.83,5.4,9.24),(3.04,1.22,5.72,8.1)]:
        q=Mesh()
        fold(q,1.78,Y,[(-w,7.11),(0,Z),(w,7.11)],roof)
        q.extrude([(-w,3.98),(w,3.98),(w,7),(0,Z-.13),(-w,7)],4.23,Y-.15,'wall_shingle',cedar)
        h.add(q,(c,0,0),pi/2)
        for u in (c-.46,c+.46):
            h.box(u-.36,u+.36,Y-.17,Y-.09,4.81,6.51,'glass','#39434e')
            if not lod:
                for z in (4.74,5.61,6.51):h.box(u-.41,u+.41,Y-.16,Y-.034,z,z+.073,'wood',edge)
    for x,y,w in [(-4.97,-.22,.88),(5.04,-1.48,.42)]:
        h.box(x-w,x+w,y-.5,y+.5,8.85,11.87,'brick',cedar)
        h.box(x-w-.06,x+w+.06,y-.56,y+.56,11.87,12.02,'stone',rock)
    # Low south veranda and northeast service room.
    h.box(5.14,8.19,-5.26,5.09,-.59,.87,'stone',rock)
    h.extrude([(-5.47,3.92),(5.25,3.92),(5.25,4.09),(0,4.63),(-5.47,4.09)],5.13,8.41,'roof_asphalt',roof)
    for y in (-5.04,-2.15,1.44,4.89):h.box(7.77,7.99,y-.11,y+.11,.86,4,'wood',edge)
    for y in (-5.07,4.93):h.box(5.13,7.95,y-.085,y+.085,1.61,1.71,'wood',edge)
    h.box(7.81,7.93,-5.12,5.03,1.65,1.75,'wood',edge)
    if not lod:
        for j in range(57):
            y=-5+j*.176
            h.box(7.84,7.89,y,y+.044,.87,1.65,'wood',edge,skip='du')
    elevation(-1.47,7.24,pi,6,.78,3.89,[(2.21,1.36,1.68,1.55,2),(4.99,.78,1,2.12,0)])
    elevation(-7.47,7.24,-pi/2,11.25,.78,3.89,[(1.14,1.41,.91,1.55,1),(4.91,1.43,1.8,1.59,2),(8.21,1.41,1,1.55,1)])
    h.box(-7.47,-6.17,-4.01,-3.92,-.6,3.89,'wall_shingle',cedar,skip='l')
    h.box(-1.58,-1.47,5.1,7.23,-.51,3.87,'wall_shingle',cedar)
    h.box(-7.58,-1.39,4.89,7.41,3.87,4.14,'roof_membrane',roof)
    h.box(-7.57,-6.11,-4.1,4.89,3.86,4.12,'roof_membrane',roof)
    # Pediment, paired posts and masonry cheeks.
    h.box(-3.28,1.49,-8.05,-5.3,-.35,.83,'stone',rock)
    for j in range(4):h.box(-2.05,.23,-9.37+j*.33,-9.04+j*.33,-.29,.19+.16*j,'stone','#98897d')
    for x in (-2.8,.99):
        h.box(x-.466,x+.466,-8.19,-7.28,-.37,1.59,'stone',rock)
        h.box(x-.51,x+.51,-8.24,-7.2,1.59,1.72,'stone','#a29281')
        for u in (-.21,.21):
            h.tube((x+u,-7.82,1.72),(x+u,-7.82,3.84),.096,.084,n=8,slot='wood',color=edge)
    q=Mesh()
    q.extrude([(-2.56,3.74),(2.56,3.74),(2.56,3.89),(0,4.86),(-2.56,3.89)],-8.29,-5.27,'wall_shingle',cedar)
    fold(q,-8.49,-5.26,[(-2.79,3.91),(0,4.96),(2.79,3.91)],edge)
    h.add(q,(-.9,0,0),pi/2)
    for u in (-2.8,.99):
        h.box(u-.43,u+.43,-8.28,-5.3,3.61,3.79,'wood',edge)
    h.box(-3.49,1.69,-8.36,-8.2,3.67,3.85,'wood',edge)
    if not lod:
        # Narrow sidelights and projecting casings either side of the leaf.
        for x in (-1.686,-.134):
            h.box(x-.116,x+.116,-5.36,-5.29,.98,2.94,'glass','#414248')
            for u in (x-.144,x+.144):h.box(u-.029,u+.029,-5.446,-5.305,.92,2.96,'wood',edge)
            for z in (.93,1.77,2.91):h.box(x-.118,x+.118,-5.433,-5.31,z,z+.05,'wood',edge)
        for x in (-2.8,.99):
            for j in range(5):
                for k in range(3):
                    u=x-.472+k*.317
                    h.box(u,u+.309,-8.226-.01*((k+j)%3),-8.15,.06+j*.293,.334+j*.293,'stone',('#857b68','#766951','#776c5b')[(k+2*j)%3],skip='b')
        for j in range(26):
            u=1.58+j*.136
            h.box(u,u+.045,-5.727,-5.676,.78,1.5,'wood',edge)
        h.box(1.47,5.18,-5.79,-5.62,1.49,1.57,'wood',edge)
        h.box(1.47,5.18,-5.75,-5.66,.74,.81,'wood',edge)
        h.box(1.47,5.15,-5.65,-5.3,-.39,.78,'stone',rock)
        for j in range(5):h.box(2.65,3.98,-5.71,-5.63,.175+j*.085,.22+j*.085,'metal',edge)
        for x in (-6.03,4.98):
            h.tube((x,-5.41,-.4),(x,-5.41,3.99),.066,slot='metal',color='#4e4643')
        for x in (-7.07,-5.85):
            for j in range(6):
                y=8.18+j*.27
                h.box(x-.033,x+.033,y-.036,y+.036,.765-j*.166,1.68-j*.166,'wood',edge)
            h.tube((x,8.15,1.69),(x,9.56,.84),.042,slot='wood',color=edge)
    h.box(-7.11,-5.81,7.22,8.24,-.52,.78,'concrete',rock)
    for j in range(5):h.box(-7.11,-5.81,9.36-j*.28,9.64-j*.28,-.48,-.05+j*.166,'concrete','#998f85')
    m.add(h,yaw=radians(-80.46))
