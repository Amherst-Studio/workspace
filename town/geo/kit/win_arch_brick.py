# Round brick-arched window: double sash below a radiating fanlight, ring of brick voussoirs, limestone impost blocks and sill.
import numpy as np
NAME='win_arch_brick';SIZE=(1.2,2.4);KIND='window'
W,H=SIZE;R=W/2;S=H-R;C=.06;P=np.pi;MID=S*.5
ST='#d2ccba';BR=('#8c4232','#9c5040');MORTAR='#c4b9a8';GL='#26313a'
def pt(r,a,y):return (r*np.cos(a),y,S+r*np.sin(a))
def wedge(m,r0,r1,a,b,y,slot,color,outer=False,inner=False,sm=False):
    m.poly([pt(r0,a,y),pt(r1,a,y),pt(r1,b,y),pt(r0,b,y)],slot,color)
    if outer:m.poly([pt(r1,a,y),pt(r1,a,0),pt(r1,b,0),pt(r1,b,y)],slot,color,sm)
    if inner:m.poly([pt(r0,a,0),pt(r0,a,y),pt(r0,b,y),pt(r0,b,0)],slot,color,sm)
def bar(m,p,q,t,y):
    d=np.array([q[0]-p[0],q[1]-p[1]]);n=np.array([-d[1],d[0]])/np.linalg.norm(d)*t/2
    m.poly([(p[0]-n[0],y,p[1]-n[1]),(q[0]-n[0],y,q[1]-n[1]),(q[0]+n[0],y,q[1]+n[1]),(p[0]+n[0],y,p[1]+n[1])],'paint','sash')
def lod0(m):
    s=.05;n=14;A=np.linspace(0,P,n+1)
    for k in(-1,1):
        m.box(k*R,k*(R+C),-.045,0,0,S,'paint','trim',skip='bdu')
        m.box(k*(R+C),k*(R+C+.3),-.05,0,S-.14,S,'stone',ST,skip='b')                       # impost block
    for a,b in zip(A,A[1:]):wedge(m,R,R+C,a,b,-.045,'paint','trim',inner=True,sm=True)
    r0,r1=R+C,R+C+.3                                                                        # brick ring on a mortar bed
    V=np.linspace(0,P,22)
    for i,(a,b) in enumerate(zip(V,V[1:])):
        wedge(m,r0,r1,a+.006,b-.006,-.028,'brick',BR[i%2])
    for a,b in zip(A,A[1:]):wedge(m,r0,r1,a,b,-.014,'stone',MORTAR,outer=True,sm=True)
    m.extrude([(0,-.12),(-.085,-.12),(-.11,-.035),(0,0)],-R-C-.07,R+C+.07,'stone',ST)
    y=-.04
    for k in(-1,1):m.box(k*(R-s),k*R,y-.01,y+.01,MID-.02,S,'paint','sash',skip='bdu'+('r' if k>0 else 'l'))
    m.box(-R+s,R-s,y-.01,y+.01,MID-.025,MID+.03,'paint','sash',skip='blr')
    m.box(-R+s,R-s,y-.012,y,S-.025,S+.02,'paint','sash',skip='blr')                        # springline transom
    for a,b in zip(A,A[1:]):wedge(m,R-s,R,a,b,y-.01,'paint','sash',inner=True,sm=True)
    m.poly([(-R+s,y,MID+.03),(R-s,y,MID+.03)]+[pt(R-s,a,y) for a in A],'glass',GL)
    for x in(-.19,.19):m.box(x-.011,x+.011,y-.01,y,MID+.03,S-.025,'paint','sash',skip='bdu')
    z=(MID+S)/2;m.box(-R+s,R-s,y-.0055,y,z-.011,z+.011,'paint','sash',skip='blr')
    F=np.linspace(0,P,9)
    for a,b in zip(F,F[1:]):wedge(m,.19,.215,a,b,y-.01,'paint','sash')                   # fan hub and spokes
    for a in F[2:-1:2]:
        p,q=pt(.217,a,0),pt(R-s-.004,a,0);bar(m,(p[0],p[2]),(q[0],q[2]),.022,y-.008)
    y=-.016;z1=MID+.02
    for k in(-1,1):m.box(k*(R-s),k*R,y-.01,y+.01,0,z1,'paint','sash',skip='bdu'+('r' if k>0 else 'l'))
    m.box(-R+s,R-s,y-.01,y+.01,0,.07,'paint','sash',skip='blr');m.box(-R+s,R-s,y-.01,y+.01,z1-s,z1,'paint','sash',skip='blr')
    m.poly([(-R+s,y,.07),(R-s,y,.07),(R-s,y,z1-s),(-R+s,y,z1-s)],'glass',GL)
    for x in(-.19,.19):m.box(x-.011,x+.011,y-.01,y,.07,z1-s,'paint','sash',skip='bdu')
    z=(.07+z1-s)/2;m.box(-R+s,R-s,y-.0055,y,z-.011,z+.011,'paint','sash',skip='blr')
def lod1(m):
    A=np.linspace(0,P,8)
    for a,b in zip(A,A[1:]):wedge(m,R+C,R+C+.3,a,b,-.02,'brick',BR[0])
    r=R+C;m.poly([(-r,-.04,0),(r,-.04,0)]+[pt(r,a,-.04) for a in A],'paint','trim')
    m.poly([(-R+.04,-.047,.05),(R-.04,-.047,.05)]+[pt(R-.04,a,-.047) for a in np.linspace(0,P,6)],'glass',GL)
    m.box(-R-C-.07,R+C+.07,-.1,0,-.12,0,'stone',ST,skip='bdlr')
