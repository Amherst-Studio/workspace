# Round-headed window: arched casing with keystone and impost blocks, lower sash, arched upper sash with a small fan light, sloped sill. 0.9 x 1.7 overall glass.
import numpy as np
NAME='win_arch';SIZE=(.9,1.7);KIND='window'
W,H=SIZE
R=W/2;S=H-R;MID=S*.56;GL='#26313a';P=np.pi
def pt(r,a,y):return (r*np.cos(a),y,S+r*np.sin(a))
def arc(m,r0,r1,y,n,slot,color,outer=True,inner=True):
    A=np.linspace(0,P,n+1)
    for a,b in zip(A,A[1:]):
        m.poly([pt(r0,a,y),pt(r1,a,y),pt(r1,b,y),pt(r0,b,y)],slot,color)
        if outer:m.poly([pt(r1,a,y),pt(r1,a,0),pt(r1,b,0),pt(r1,b,y)],slot,color,True)
        if inner:m.poly([pt(r0,a,0),pt(r0,a,y),pt(r0,b,y),pt(r0,b,0)],slot,color,True)
def slab(m,Q,y,slot,color):
    """Counter-clockwise (x,z) outline standing proud of the wall to y."""
    m.poly([(x,y,z) for x,z in Q],slot,color)
    for p,q in zip(Q,Q[1:]+Q[:1]):m.poly([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],y,q[1]),(p[0],y,p[1])],slot,color)
def lod0(m):
    c=.1;s=.045;n=14
    for k in(-1,1):
        m.box(k*R,k*(R+c),-.045,0,0,S,'paint','trim',skip='bdu')
        m.box(k*(R-.012),k*(R+c+.02),-.058,0,S-.05,S+.025,'paint','trim',skip='b')     # impost block
    arc(m,R,R+c,-.045,n,'paint','trim',outer=False)
    arc(m,R+c-.028,R+c+.012,-.062,n,'paint','trim')                                    # hood bead
    slab(m,[(-.045,H-.015),(.045,H-.015),(.072,H+.165),(-.072,H+.165)],-.085,'paint','trim')   # keystone
    m.extrude([(0,-.07),(-.075,-.07),(-.095,-.03),(0,0)],-R-c-.03,R+c+.03,'paint','trim')
    # upper sash: stiles, meeting rail, arched head
    y=-.036
    for k in(-1,1):m.box(k*(R-s),k*R,y-.01,y+.01,MID-.02,S,'paint','sash',skip='bdu'+('r' if k>0 else 'l'))
    m.box(-R+s,R-s,y-.01,y+.01,MID-.02,MID+.025,'paint','sash',skip='blr')
    arc(m,R-s,R,y-.01,n,'paint','sash',outer=False)
    A=np.linspace(0,P,n+1)
    m.poly([(-R+s,y,MID+.025),(R-s,y,MID+.025)]+[pt(R-s,a,y) for a in A],'glass',GL)
    for x in(-.14,.14):m.box(x-.01,x+.01,y-.009,y,MID+.025,S-.012,'paint','sash',skip='bdu')
    m.box(-R+s,R-s,y-.007,y,S-.012,S+.012,'paint','sash',skip='blr')                    # springline bar
    for a,b in zip(np.linspace(0,P,9),np.linspace(0,P,9)[1:]):                          # fan hub
        m.poly([pt(.15,a,y-.006),pt(.17,a,y-.006),pt(.17,b,y-.006),pt(.15,b,y-.006)],'paint','sash')
    for a in(P/4,P/2,3*P/4):
        dx,dz=.01*np.sin(a),-.01*np.cos(a)
        p,q=pt(.168,a,y-.006),pt(R-s,a,y-.006)
        m.poly([(p[0]+dx,p[1],p[2]+dz),(q[0]+dx,q[1],q[2]+dz),(q[0]-dx,q[1],q[2]-dz),(p[0]-dx,p[1],p[2]-dz)],'paint','sash')
    # lower sash slides behind
    y=-.014;z1=MID+.02
    for k in(-1,1):m.box(k*(R-s),k*R,y-.01,y+.01,0,z1,'paint','sash',skip='bdu'+('r' if k>0 else 'l'))
    m.box(-R+s,R-s,y-.01,y+.01,0,.06,'paint','sash',skip='blr');m.box(-R+s,R-s,y-.01,y+.01,z1-s,z1,'paint','sash',skip='blr')
    m.poly([(-R+s,y,.06),(R-s,y,.06),(R-s,y,z1-s),(-R+s,y,z1-s)],'glass',GL)
    for x in(-.14,.14):m.box(x-.01,x+.01,y-.009,y,.06,z1-s,'paint','sash',skip='bdu')
def lod1(m):
    r=R+.1;A=np.linspace(0,P,8)                       # an odd number of segments keeps the crown flat, not pointed
    slab(m,[(-r,-.06),(r,-.06)]+[(r*np.cos(a),S+r*np.sin(a)) for a in A],-.04,'paint','trim')
    m.poly([(-R+.04,-.047,.05),(R-.04,-.047,.05)]+[pt(R-.04,a,-.047) for a in np.linspace(0,P,6)],'glass',GL)
