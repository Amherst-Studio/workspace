# Sliding barn door: board-and-batten leaf hung from two roller straps on a steel track, framed and X braced. Built like win_dh_6x6.py.
import math
NAME='barn_slide';SIZE=(3.0,3.0);KIND='door'
W,H=SIZE
def prism(m,pts,yf,yb,slot,col):
    m.poly([(x,yf,z) for x,z in pts],slot,col)
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)];m.poly([(a[0],yf,a[1]),(a[0],yb,a[1]),(b[0],yb,b[1]),(b[0],yf,b[1])],slot,col)
def brace(m,x0,x1,z0,z1,up,yf,yb,t=.16):
    """Diagonal board that ends flush inside the frame opening x0..x1, z0..z1."""
    dx,dz=x1-x0,z1-z0;a=t*.5*math.hypot(dx,dz)/dz;b=t*.5*math.hypot(dx,dz)/dx
    p=[(x0,z0),(x0+a,z0),(x1,z1-b),(x1,z1),(x1-a,z1),(x0,z0+b)]
    if not up:p=[(x0+x1-x,z) for x,z in p][::-1]
    prism(m,p,yf,yb,'wood','trim')
def lod0(m):
    w=W/2+.05;top=H+.04;z0=.03;f=.17;yl,yf=-.075,-.105
    m.box(-w,w,yl,-.03,z0,top,'board_batten','door',skip='b')
    for a,b in((-w,-w+f),(w-f,w)):m.box(a,b,yf,yl,z0,top,'wood','trim',skip='bdu')
    mid=(z0+top)/2
    for a,b in((z0,z0+f),(mid-f/2,mid+f/2),(top-f,top)):m.box(-w+f,w-f,yf,yl,a,b,'wood','trim',skip='blr')
    for a,b in((z0+f,mid-f/2),(mid+f/2,top-f)):
        brace(m,-w+f,w-f,a,b,True,-.099,yl);brace(m,-w+f,w-f,a,b,False,-.092,yl)
    m.box(-1.98,1.98,-.15,-.125,H+.2,H+.27,'metal','#2b2b2c')                                  # track
    for x in(-1.85,-.62,.62,1.85):m.box(x-.035,x+.035,-.125,0,H+.21,H+.26,'metal','#2b2b2c',skip='bf')
    for x in(-1.05,1.05):
        m.box(x-.04,x+.04,-.175,-.155,H-.3,H+.33,'metal','#2b2b2c')                            # strap
        for z in(H-.22,H-.06):m.box(x-.018,x+.018,-.185,-.175,z-.018,z+.018,'metal','#77787a',skip='b')
        m.box(x-.04,x+.04,-.155,yf,H-.3,top-.02,'metal','#2b2b2c',skip='fb')
        m.tube((x,-.158,H+.32),(x,-.112,H+.32),.08,n=10,slot='metal',color='#2b2b2c')          # wheel
    m.box(w-.13,w-.07,-.165,yf,1.08,1.36,'metal','#2b2b2c',skip='b')                           # handle
def lod1(m):
    w=W/2+.05;top=H+.04
    m.box(-w,w,-.08,-.03,.03,top,'board_batten','door',skip='b')
    f=.17;mid=(.03+top)/2
    def quad(pts,y):m.poly([(x,y,z) for x,z in pts],'wood','trim')
    for a,b in((-w,-w+f),(w-f,w)):quad([(a,.03),(b,.03),(b,top),(a,top)],-.095)
    for a,b in((.03,.2),(mid-f/2,mid+f/2),(top-f,top)):quad([(-w+f,a),(w-f,a),(w-f,b),(-w+f,b)],-.095)
    for a,b in((.03+f,mid-f/2),(mid+f/2,top-f)):
        x=w-f;t=.11
        quad([(-x,a),(x,b-t),(x,b),(-x,a+t)],-.091);quad([(x,a),(x,a+t),(-x,b),(-x,b-t)],-.086)
    m.box(-1.98,1.98,-.15,-.125,H+.2,H+.27,'metal','#2b2b2c',skip='b')
    for x in(-1.05,1.05):m.poly([(x-.05,-.17,H-.3),(x+.05,-.17,H-.3),(x+.05,-.17,H+.4),(x-.05,-.17,H+.4)],'metal','#2b2b2c')
