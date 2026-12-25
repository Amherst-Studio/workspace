# Lantern sconce beside a door: metal back plate and stem on the wall, a four-sided lantern with lit panes, a flared cap and finial. Wall at y=0, z=0 at the foot of the lantern.
import numpy as np
IRON='#2b2d30'
NAME='sconce';SIZE=(.16,.3);KIND='trim'
HX=.06;HY=.06;YC=-.08;Z0=.02;Z1=.22;GLOW='#f0cf8a'
def quad(m,pts,ref,slot,col):
    """Planar quad whose normal points away from ref."""
    p=[np.array(q,float) for q in pts];n=np.cross(p[1]-p[0],p[2]-p[0])
    if n@(np.mean(p,0)-np.array(ref,float))<0:pts=list(reversed(pts))
    m.poly(pts,slot,col)
def cap(m):
    bx,by=.08,HY;tx,ty=.02,.02;zt=.30
    B=[(-bx,YC-by,Z1),(bx,YC-by,Z1),(bx,YC+by,Z1),(-bx,YC+by,Z1)]
    T=[(-tx,YC-ty,zt),(tx,YC-ty,zt),(tx,YC+ty,zt),(-tx,YC+ty,zt)]
    ref=(0,YC,(Z1+zt)/2)
    for i in range(4):quad(m,[B[i],B[(i+1)%4],T[(i+1)%4],T[i]],ref,'metal',IRON)
    quad(m,T,(0,YC,Z1),'metal',IRON);quad(m,B,(0,YC,zt),'metal',IRON)
def lod0(m):
    m.box(-.04,.04,-.012,0,.12,.24,'metal',IRON,skip='b')          # back plate
    m.box(-.012,.012,-.024,0,.17,.19,'metal',IRON,skip='b')        # stem into the lantern
    for sx in(-1,1):
        for sy in(-1,1):
            cx=sx*(HX-.006);cy=YC+sy*(HY-.006)
            m.box(cx-.006,cx+.006,cy-.006,cy+.006,Z0,Z1,'metal',IRON)   # corner posts
    a=HY-.012;zl,zh=Z0+.01,Z1-.01;a2=HX-.012
    m.box(-HX-.002,-HX,YC-a,YC+a,zl,zh,'lit_glass',GLOW,skip='rfbud')
    m.box(HX,HX+.002,YC-a,YC+a,zl,zh,'lit_glass',GLOW,skip='lfbud')
    m.box(-a2,a2,YC-HY-.002,YC-HY,zl,zh,'lit_glass',GLOW,skip='lrbud')
    cap(m)
    m.box(-.07,.07,YC-.07,YC+.07,0,Z0,'metal',IRON,skip='bu')      # foot plate
def lod1(m):
    m.box(-HX,HX,YC-HY,YC+HY,Z0,Z1,'lit_glass',GLOW,skip='b')
    bx,by=.08,HY;tx,ty=.02,.02;zt=.30
    B=[(-bx,YC-by,Z1),(bx,YC-by,Z1),(bx,YC+by,Z1),(-bx,YC+by,Z1)]
    T=[(-tx,YC-ty,zt),(tx,YC-ty,zt),(tx,YC+ty,zt),(-tx,YC+ty,zt)]
    ref=(0,YC,(Z1+zt)/2)
    for i in range(4):quad(m,[B[i],B[(i+1)%4],T[(i+1)%4],T[i]],ref,'metal',IRON)
    quad(m,T,(0,YC,Z1),'metal',IRON)
    m.box(-.07,.07,YC-.07,YC+.07,0,Z0,'metal',IRON,skip='bu')
