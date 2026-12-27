"""Shallow hipped west block with a south portico and east tail."""
from mesh import Mesh
from math import pi,radians
IDS=['toa-9636']
NAME='cloud_toa_9636'

def build(b,lod,m,pieces):
    t=Mesh()
    B=t.box
    trim='#f3eee4'
    clap='#ece4e1'
    slate='#888b89'
    pine='#48494a'
    def mass(l,r,f,g,h):
        B(l,r,f,g,-1.32,.32,'stone','#867d72')
        B(l,r,f,g,.32,h,'clapboard',clap)
        for x in [l,r]:
            B(x-.045,x+.045,f-.06,f+.06,.29,h-.02,'paint',trim)
    mass(-5.57,4.64,-11.52,.3,7.08)
    mass(-3.82,3.42,.3,8.88,6.56)
    mass(3.42,4.59,.94,3.89,6.54)
    mass(-2.3,3.43,8.88,14.84,3.13)
    def hip(l,r,f,g,z,L,R,F,G,h):
        B(l,r,f,g,z-.23,z,'paint',trim)
        p=[(l,f,z),(r,f,z),(r,g,z),(l,g,z)]
        q=[(L,F,h),(R,F,h),(R,G,h),(L,G,h)]
        for j in range(4):
            t.poly([p[j-1],p[j],q[j],q[j-1]],'roof_asphalt',slate)
        t.poly(q,'roof_asphalt',slate)
    hip(-6.02,5.09,-11.99,.77,7.31,-1.21,-.59,-7.43,-5.47,9.25)
    hip(-2.61,3.74,8.69,15.15,3.36,-.71,.53,9.47,11.85,4.27)
    B(-4,3.64,.14,9.53,6.56,6.82,'roof_membrane','#aaa9a3')
    B(3.64,4.83,.7,4.13,6.54,6.86,'roof_membrane','#afaea6')
    B(-.89,-.21,-8.34,-7.42,8.7,10.55,'brick','#955e4b')
    B(-.97,-.13,-8.42,-7.34,10.55,10.69,'brick','#875947')
    # Shutter pairs and recessed divided lights.
    def light(x,y,z,a=0,w=1.04,green=True):
        q=Mesh()
        def face(l,r,d,f,g,c=trim,mat='paint'):
            q.box(l,r,-d,.025,f,g,mat,c,skip='b')
        k=w*.5
        face(-k,k,.061,0,1.68,'#35424a','glass')
        for j in [-1,1]:
            u=k*j
            face(u-.05,u+.05,.108,-.035,1.72)
            if green:
                v=u+.31*j
                face(v-.216,v+.216,.086,-.01,1.7,pine)
                if not lod:
                    for n in range(17):
                        face(v-.19,v+.19,.106,.095*n+.048,.095*n+.082,'#585858')
        if not lod:
            face(-k-.13,k+.13,.17,-.13,-.035)
            face(-k-.09,k+.09,.137,1.72,1.815)
            for j in [1,2,3]:
                face(-k+.035,k-.035,.084,j*.42-.024,j*.42+.024)
            for u in [-k/3,k/3]:
                face(u-.013,u+.013,.092,.02,1.66)
        t.add(q,(x,y,z),a)
    for z in [1.22,4.63]:
        for x in [-4.04,-1.64,.76,3.16]:
            light(x,-11.52,z)
        for y in [-9.5,-6.74,-3.57,-.96]:
            light(-5.57,y,z,-pi/2)
            if z>4 or y!=-3.57:
                light(4.64,y,z,pi/2)
        for y in [1.94,4.96,7.27]:
            light(-3.82,y,z,-pi/2,.91,False)
        for y in [2.39,5.49,7.82]:
            light(4.59 if y<4 else 3.42,y,z,pi/2,.87,False)
    for x in [-2.48,.03,2.36]:
        light(x,8.88,4.3,pi,.89,False)
    for x in [-1.15,1.94]:
        light(x,14.84,.96,pi,1.39,False)
    for x,a in [(-2.3,-pi/2),(3.43,pi/2)]:
        for y in [10.52,13.12]:
            light(x,y,1.09,a,1.2,False)
    # Side entry on the surveyed low south projection.
    B(4.64,6.38,-5.36,-1.69,-.93,.28,'stone','#89776c')
    B(4.57,6.56,-5.54,-1.51,3.66,3.88,'paint',trim)
    B(4.59,6.61,-5.58,-1.47,3.88,4.02,'roof_seam','#666662')
    for y in [-5.13,-1.92]:
        B(6.01,6.23,y-.11,y+.11,.5,3.44,'paint',trim)
        for h in [.28,3.44]:
            B(5.96,6.28,y-.16,y+.16,h,h+.22,'paint',trim)
    B(4.61,4.76,-4.28,-2.82,.28,3.17,'paint',trim)
    B(4.76,4.81,-4.12,-2.98,.3,2.69,'wood',pine)
    B(4.75,4.83,-4.1,-3,2.79,3.03,'glass','#44525c')
    for z in [.52,1.54]:
        for y in [-4.01,-3.5]:
            B(4.81,4.84,y,y+.4,z,z+.84,'paint','#385548')
    for y in [-4.49,-2.61]:
        B(4.62,4.85,y-.09,y+.09,2.22,2.56,'lit_glass','#f4d295')
    for j in range(3):
        B(6.38+j*.32,6.7+j*.32,-4.43,-2.67,-.89,.108-j*.172,'concrete','#aa9d91')
    m.add(t,yaw=radians(-77.49))
