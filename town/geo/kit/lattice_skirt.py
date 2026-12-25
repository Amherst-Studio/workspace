# Porch skirt: diagonal lattice of flat strips in a board frame, dark under the porch behind it.
# 1.2 wide, 0.6 tall, z=0 is the ground. The diagonals repeat every 0.15, so sections join without a break.
NAME='lattice_skirt';SIZE=(1.2,.6);KIND='rail'
F=.06;X=.6-.035;Z0,Z1=F,.6-F
def clip(P,axis,lim,sign):
    out=[]
    for a,b in zip(P,P[1:]+P[:1]):
        da,db=sign*(lim-a[axis]),sign*(lim-b[axis])
        if da>=0:out.append(a)
        if da*db<0:t=da/(da-db);out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
    return out
def strips(m,d,y,step=.15,w=.034):
    h=w/2*2**.5
    for i in range(-8,9):
        c=(i+.5)*step                                  # line x - d*z = c
        P=[(c-h+d*-.1,-.1),(c+h+d*-.1,-.1),(c+h+d*.7,.7),(c-h+d*.7,.7)]
        for axis,lim,sign in((0,X,1),(0,-X,-1),(1,Z1,1),(1,Z0,-1)):
            P=clip(P,axis,lim,sign) if P else P
        Q=[]
        for p in P:
            if not Q or abs(p[0]-Q[-1][0])+abs(p[1]-Q[-1][1])>1e-4:Q.append(p)
        if len(Q)<3:continue
        area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(Q,Q[1:]+Q[:1]))/2
        if abs(area)<2e-4:continue
        m.poly([(x,y,z) for x,z in Q],'paint','trim')
def frame(m):
    m.box(-.6,.6,-.022,.012,Z1,.6,'paint','trim',skip='b')
    m.box(-.6,.6,-.022,.012,0,Z0,'paint','trim',skip='bd')
    for a,b in((-.6,-X),(X,.6)):m.box(a,b,-.022,.012,Z0,Z1,'paint','trim',skip='bud')
def back(m,col,y):m.poly([(-X,y,Z0),(X,y,Z0),(X,y,Z1),(-X,y,Z1)],'paint',col)
def lod0(m):
    frame(m);strips(m,1,-.012);strips(m,-1,-.004);back(m,'#201d19',.008)
def lod1(m):
    for z0,z1 in((Z1,.6),(0,Z0)):m.poly([(-.6,-.022,z0),(.6,-.022,z0),(.6,-.022,z1),(-.6,-.022,z1)],'paint','trim')
    for a,b in((-.6,-X),(X,.6)):m.poly([(a,-.022,Z0),(b,-.022,Z0),(b,-.022,Z1),(a,-.022,Z1)],'paint','trim')
    back(m,'#a9a9a3',-.008)
