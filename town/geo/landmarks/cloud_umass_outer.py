"""Shared helpers for the umass-outer batch (cloud_umass_outer_*.py). Not a landmark itself.
Coordinates are the building frame (u,v); walls run counter-clockwise so outside is on the right, as in cloud_common.py."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME,IDS='cloud_umass_outer',[]      # building every file in this folder stays harmless

def lerp(T,x):
    """Piecewise straight table [(x,y),..]."""
    if x<=T[0][0]:return T[0][1]
    for (a,p),(b,r) in zip(T,T[1:]):
        if x<=b:return p+(r-p)*(x-a)/(b-a)
    return T[-1][1]

def beam(m,a,b,w,h,slot,color,skip=''):
    """Straight rectangular bar from a to b (3D points), w wide and h deep, hung below the line a-b."""
    ax,ay,az=a;bx_,by,bz=b;L=math.hypot(bx_-ax,by-ay)
    if L<1e-6:
        m.box(ax-w/2,ax+w/2,ay-w/2,ay+w/2,az,bz,slot,color,skip);return
    nx,ny=(by-ay)/L*w/2,-(bx_-ax)/L*w/2              # right-hand side
    R0,R1,L0,L1=(ax+nx,ay+ny),(bx_+nx,by+ny),(ax-nx,ay-ny),(bx_-nx,by-ny)
    F=dict(u=[(*R0,az),(*R1,bz),(*L1,bz),(*L0,az)],d=[(*L0,az-h),(*L1,bz-h),(*R1,bz-h),(*R0,az-h)],
        r=[(*R0,az-h),(*R1,bz-h),(*R1,bz),(*R0,az)],l=[(*L1,bz-h),(*L0,az-h),(*L0,az),(*L1,bz)],
        s=[(*L0,az-h),(*R0,az-h),(*R0,az),(*L0,az)],e=[(*R1,bz-h),(*L1,bz-h),(*L1,bz),(*R1,bz)])
    for k,p in F.items():
        if k not in skip:m.poly(p,slot,color)

def curtain(f,L,z0,top,lod,unit=1.6,rows=(1.1,3.9,6.7,9.5,12.3,15.1),glass=('#35505a','#3c5963','#2f4852'),mull='#c3c8c9',slot='metal',door=None,d=.12,low=None,solid=None):
    """Glass wall with mullions. top: height or function of x (straight between mullions). door=(x0,x1,z,leaves).
    solid(x,z) -> colour of an opaque panel instead of glass, or None."""
    t=top if callable(top) else (lambda x:top)
    n=max(1,round(L/unit));X=[L*i/n for i in range(n+1)];rows=[r for r in rows if r>z0+.4]
    if lod:
        k=max(1,n//4);Y=[X[i] for i in range(0,n,k)]+[L]
        for a,b in zip(Y,Y[1:]):f.poly([(a,0,z0),(b,0,z0),(b,0,t(b)),(a,0,t(a))],'glass',glass[0])
        return
    for i,(a,b) in enumerate(zip(X,X[1:])):
        Z=[z0]+[r for r in rows if r<min(t(a),t(b))-.3]
        for j,za in enumerate(Z):
            last=j==len(Z)-1;c=solid((a+b)/2,za) if solid else None
            if door and a>=door[0]-.01 and b<=door[1]+.01 and za<door[2]-.1:continue
            f.poly([(a,0,za),(b,0,za),(b,0,t(b) if last else Z[j+1]),(a,0,t(a) if last else Z[j+1])],'metal_panel' if c else 'glass',c or glass[(i*7+j*3)%len(glass)])
            if j:q(f,a,b,za-.04,za+.04,d*.5,mull,slot)
    for i,x in enumerate(X):
        zb=door[2] if door and door[0]+.01<x<door[1]-.01 else z0
        x0,x1=max(0,x-.04),min(L,x+.04);zt=min(t(x0),t(x1))-.02
        bx(f,x0,x1,0,d,zb,zt,mull,slot,'bdu')
    if door:
        a,b,z,k=door;w=(b-a)/k
        bx(f,a,b,0,d,z-.1,z+.1,mull,slot,'b')
        for i in range(k):
            x0,x1=a+i*w,a+(i+1)*w
            q(f,x0+.07,x1-.07,z0+.2,z-.17,-.03,'#2b3f47','glass')
            for p in ((x0,x0+.07,z0,z-.1),(x1-.07,x1,z0,z-.1),(x0+.07,x1-.07,z0,z0+.2),(x0+.07,x1-.07,z-.17,z-.1)):q(f,*p,-.02,DARK,'metal')
            h=x1-.17 if i%2==0 else x0+.13
            bx(f,h,h+.04,0,.07,z0+.8,z0+1.4,'#b9bcbd','metal')

def rollup(f,x,w,z0,z1,color='#8d9496'):
    """Service door of ribbed steel, set in a frame on the wall face."""
    q(f,x-w/2,x+w/2,z0,z1,.03,color,'metal_panel')
    for i in range(1,int((z1-z0)/.45)):q(f,x-w/2+.04,x+w/2-.04,z0+i*.45-.02,z0+i*.45+.02,.045,shade(color,.75),'metal')
    for a,b,c,d in ((x-w/2-.12,x-w/2,z0,z1+.12),(x+w/2,x+w/2+.12,z0,z1+.12),(x-w/2,x+w/2,z1,z1+.12)):bx(f,a,b,0,.1,c,d,DARK,'metal')
