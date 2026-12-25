# Pointed church window: stone surround and hood mould, two lancets and a roundel in stone tracery, leaded glass, sloped sill.
import numpy as np
NAME='win_gothic';SIZE=(1.1,3.0);KIND='window'
W,H=SIZE;h=W/2;S=H-W*3**.5/2
ST='#d2ccba';ST2='#bdb6a2';GL='#2b3346';LEAD='#4b4d4f'
def arch(d,n,cx=0.,z=None,hw=h):
    """Points from the right springer over the apex to the left, d outside an equilateral arch of half width hw."""
    z=S if z is None else z;R=2*hw+d;A=np.arccos(hw/R)
    r=[(cx-hw+R*np.cos(a),z+R*np.sin(a)) for a in np.linspace(0,A,n+1)]
    return r+[(2*cx-x,q) for x,q in r[-2::-1]]
def ring(m,d0,d1,y,n,slot,color,outer=True,inner=True):
    I,O=arch(d0,n),arch(d1,n)
    for i in range(len(I)-1):
        a,b,c,d=I[i],O[i],O[i+1],I[i+1]
        m.poly([(p[0],y,p[1]) for p in(a,b,c,d)],slot,color)
        if outer:m.poly([(b[0],y,b[1]),(b[0],0,b[1]),(c[0],0,c[1]),(c[0],y,c[1])],slot,color)
        if inner:m.poly([(a[0],0,a[1]),(a[0],y,a[1]),(d[0],y,d[1]),(d[0],0,d[1])],slot,color)
def strip(m,P,w,y,yb=-.012,sides=True,slot='stone',color=ST,closed=False):
    P=np.array(P,float);n=len(P)
    T=[P[(i+1)%n if closed else min(i+1,n-1)]-P[i-1 if closed else max(i-1,0)] for i in range(n)]
    N=np.array([(-t[1],t[0]) for t in T]);N/=np.linalg.norm(N,axis=1)[:,None]
    L,R=P+N*w/2,P-N*w/2
    for i in range(n if closed else n-1):
        j=(i+1)%n;m.poly([(q[0],y,q[1]) for q in(R[i],R[j],L[j],L[i])],slot,color)
        if sides:
            for a,b in((R[i],R[j]),(L[j],L[i])):m.poly([(a[0],yb,a[1]),(b[0],yb,b[1]),(b[0],y,b[1]),(a[0],y,a[1])],slot,color)
def lod0(m):
    n=6
    for k in(-1,1):
        m.box(k*h,k*(h+.14),-.07,0,0,S,'stone',ST,skip='bdu')
        m.box(k*(h+.14),k*(h+.24),-.1,0,S-.1,S+.0,'stone',ST2,skip='b')                    # hood stops
    ring(m,0,.14,-.07,n,'stone',ST,outer=False)
    ring(m,.14,.215,-.1,n,'stone',ST2)                                                     # hood mould
    m.extrude([(0,-.2),(-.09,-.2),(-.14,-.09),(0,0)],-h-.18,h+.18,'stone',ST)
    y=-.016
    m.poly([(-h,y,0),(h,y,0)]+[(x,y,z) for x,z in arch(0,n)],'glass',GL)
    z0=S-.05
    strip(m,[(0,0),(0,z0)],.07,-.058)                                                      # mullion
    strip(m,arch(0,4,-h/2,z0,h/2),.055,-.05);strip(m,arch(0,4,h/2,z0,h/2),.055,-.0455)
    c=(0,S+.585);a=np.linspace(0,2*np.pi,13)[:-1]
    strip(m,[(.19*np.cos(t),c[1]+.19*np.sin(t)) for t in a],.05,-.063,closed=True)
    for t in(np.pi/4,3*np.pi/4):
        d=np.array([np.cos(t),np.sin(t)]);p=np.array(c)
        strip(m,[p-d*.165,p+d*.165],.026,-.04 if t<2 else -.035,sides=False)              # cross in the roundel
    for z in np.linspace(0,z0,6)[1:]:                                                      # saddle bars
        strip(m,[(-h,z),(h,z)],.018,-.022,sides=False,slot='metal',color=LEAD)
    for x in(-h/2,h/2):strip(m,[(x,0),(x,z0+.4)],.012,-.028,sides=False,slot='metal',color=LEAD)
def lod1(m):
    O=arch(.18,3)
    m.poly([(-h-.18,-.03,0),(h+.18,-.03,0)]+[(x,-.03,z) for x,z in O],'stone',ST)
    m.poly([(-h+.02,-.037,0),(h-.02,-.037,0)]+[(x,-.037,z) for x,z in arch(-.02,3)],'glass',GL)
    m.box(-.035,.035,-.05,-.037,0,S,'stone',ST,skip='bdulr')
    m.box(-h-.18,h+.18,-.11,0,-.2,0,'stone',ST,skip='bdlr')
