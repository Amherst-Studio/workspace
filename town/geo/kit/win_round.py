# Round gable oculus: moulded ring casing with four key blocks, inner sash ring and a cross muntin. 0.6 across, z=0 at the bottom of the glass circle.
import numpy as np
NAME='win_round';SIZE=(.6,.6);KIND='window'
R=.3;Z=.3
def pt(r,a,y):return (r*np.cos(a),y,Z+r*np.sin(a))
def ring(m,r0,r1,y,n,slot,color,outer=True,inner=True):
    A=np.arange(n+1)*2*np.pi/n
    for a,b in zip(A,A[1:]):
        m.poly([pt(r0,a,y),pt(r1,a,y),pt(r1,b,y),pt(r0,b,y)],slot,color)
        if outer:m.poly([pt(r1,a,y),pt(r1,a,0),pt(r1,b,0),pt(r1,b,y)],slot,color,True)
        if inner:m.poly([pt(r0,a,0),pt(r0,a,y),pt(r0,b,y),pt(r0,b,0)],slot,color,True)
def block(m,a,r0,r1,h0,h1,y):
    c,s=np.cos(a),np.sin(a)
    P=[(r0*c+h0*s,Z+r0*s-h0*c),(r1*c+h1*s,Z+r1*s-h1*c),(r1*c-h1*s,Z+r1*s+h1*c),(r0*c-h0*s,Z+r0*s+h0*c)]
    m.poly([(x,y,z) for x,z in P],'paint','trim')
    for p,q in zip(P,P[1:]+P[:1]):m.poly([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],y,q[1]),(p[0],y,p[1])],'paint','trim')
def lod0(m):
    n=20
    ring(m,.355,.395,-.052,n,'paint','trim')                                          # outer bead
    ring(m,R,.355,-.038,n,'paint','trim',outer=False)                                 # flat casing
    ring(m,.252,R,-.028,n,'paint','sash',outer=False)                                 # sash
    A=np.arange(n)*2*np.pi/n
    m.poly([pt(.256,a,-.014) for a in A],'glass','#26313a')
    m.box(-.011,.011,-.024,-.014,Z-.254,Z+.254,'paint','sash',skip='bdu')
    m.box(-.254,.254,-.020,-.014,Z-.011,Z+.011,'paint','sash',skip='blr')
    for k in range(4):block(m,k*np.pi/2,.29,.425,.032,.048,-.066)
def lod1(m):
    A=(np.arange(8)+.5)*2*np.pi/8;r=.41
    m.poly([pt(r,a,-.04) for a in A],'paint','trim')
    for a,b in zip(A,np.roll(A,-1)):m.poly([pt(r,a,-.04),pt(r,a,0),pt(r,b,0),pt(r,b,-.04)],'paint','trim')
    m.poly([pt(.28,a,-.047) for a in A],'glass','#26313a')
