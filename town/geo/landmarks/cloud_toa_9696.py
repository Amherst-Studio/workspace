"""Italianate with a long west ell and an open east gallery."""
from mesh import Mesh
from math import pi,radians
NAME='cloud_toa_9696'
IDS=['toa-9696']

def build(b,lod,m,pieces):
    t=Mesh()
    B=t.box
    ivory='#e4e3df'
    ink='#302a2a'
    def paint(l,r,f,g,z,h,c=ivory):
        B(l,r,f,g,z,h,'paint',c)
    def siding(l,r,f,g,h):
        B(l,r,f,g,-1.86,.61,'stone','#756c64')
        B(l,r,f,g,.61,h,'clapboard','#f8f7f5')
        paint(l-.05,r+.05,f-.05,g+.05,.6,.74)
    siding(-4.99,4.05,-9.8,2,7.36)
    siding(-3.51,3.97,2,12.3,6.46)
    siding(3.97,5.36,4.27,9.09,6.44)
    # Cross section across the shallow slopes. Keep the overhanging cornice horizontal.
    def low(l,r,f,g,e,h):
        mid=(l+r)/2
        w=Mesh()
        w.extrude([(l,e),(r,e),(r,e+.13),(mid,h),(l,e+.13)],f,g,'roof_seam','#c9c6bf')
        t.add(w,yaw=pi/2)
    # The section's transverse axis points south.
    low(-4.52,5.46,-10.27,2.27,7.53,8.57)
    low(-4.29,3.83,1.94,12.63,6.46,7.36)
    B(3.86,5.55,4.09,9.27,6.44,6.74,'roof_membrane','#c5c3bf')
    paint(-5.36,4.42,-10.15,2.23,7.36,7.53)
    paint(-5.08,4.14,-9.88,2.03,6.68,6.79)
    for x in [-3.19,1.88]:
        B(x-.46,x+.46,-9.86,-9.79,6.95,7.23,'metal','#746e64')
        if not lod:
            for j in range(9):
                paint(x-.43+.1*j,x-.406+.1*j,-9.88,-9.85,6.94,7.24)
    # Panel banks on both sides of the ridge.
    for l,r,rows in [(-4.28,-1.01,[-8.6,-6.87,-5.14,-3.41,-1.68]),(.22,3.55,[-6.87,-5.14,-3.41]),(-2.93,-.25,[3,4.76,6.52]),(.84,3.52,[4.76,6.52,8.28])]:
        for y in rows:
            def height(x):
                return 8.62-.1824*abs(x+.47) if y<0 else 7.41-.18966*abs(x-.23)
            panel=Mesh()
            panel.extrude([(-x,height(x)+d) for x,d in [(l,-.06),(r,-.06),(r,0),(l,0)]],y,y+1.64,"glass","#414655")
            t.add(panel,yaw=pi/2)
    def tall(x,y,z,angle=0,w=1.05,shutters=True):
        q=Mesh()
        R=w/2
        q.box(-R,R,-.072,.01,0,1.76,'glass','#303339',skip='b')
        def board(a,b,d,u,v,c=ivory):
            q.box(a,b,-d,.015,u,v,'paint',c,skip='b')
        for s in [-1,1]:
            k=R*s
            board(k-.055,k+.055,.125,-.04,1.8)
            if shutters:
                k+=.32*s
                board(k-.225,k+.225,.09,-.02,1.78,ink)
                if not lod:
                    for j in range(20):
                        board(k-.203,k+.203,.117,j*.086+.03,j*.086+.068,'#403a37')
        if not lod:
            board(-R-.14,R+.14,.17,-.13,-.04)
            board(-R-.12,R+.12,.16,1.8,1.94)
            board(-R+.03,R-.03,.101,.86,.91)
            board(-.013,.013,.095,.01,1.75)
        t.add(q,(x,y,z),angle)
    for x in [-3.14,-.45,2.17]:
        tall(x,-9.8,4.38)
    for x in [-.45,2.17]:
        tall(x,-9.8,1.16)
    for side,a in [(-4.99,-pi/2),(4.05,pi/2)]:
        for y in [-7.6,-4.23,-.34]:
            for z in [1.29,4.38]:
                tall(side,y,z,a,.92)
        for y in [3.1,6.69,10.69]:
            for z in [.93,3.83]:
                tall(-3.51 if side<0 else (5.36 if y==6.69 else 3.97),y,z,a,.9,False)
    for x in [-2.07,.27,2.63]:
        for z in [.94,3.86]:
            tall(x,12.3,z,pi,1.03,False)
    # Recessed dark door, light transom and paired lamps.
    paint(-3.15,-1.82,-9.91,-9.79,.73,3.61)
    paint(-3.04,-1.93,-9.95,-9.9,.73,3.12,ink)
    B(-3.05,-1.92,-9.98,-9.9,3.19,3.5,'glass','#666460')
    B(-2.06,-2,-10.05,-9.94,1.65,1.8,'metal','#ac8759')
    for x in [-3.14,1.99]:
        B(x-.094,x+.094,-10.49,-10.31,3.21,3.55,'lit_glass','#f4dba5')
        paint(x-.13,x+.13,-10.53,-10.27,3.55,3.63,ink)
        paint(x-.022,x+.022,-10.42,-10.38,3.63,3.81,ink)
    paint(-3.48,3.37,-12.11,-9.8,.6,.73)
    B(-3.68,3.59,-12.38,-9.78,3.89,4.03,'roof_seam','#555554')
    paint(-3.57,3.48,-12.25,-9.79,3.75,3.89)
    posts=[-3.33,-1.21,1.07,3.22]
    for x in posts:
        paint(x-.105,x+.105,-12.08,-11.87,-.22,3.54)
        paint(x-.157,x+.157,-12.13,-11.82,3.54,3.75)
        if not lod:
            for s in [-1,1]:
                if -3.4<x+s*.4<3.36:
                    t.tube((x,-11.97,3.32),(x+s*.41,-11.97,3.78),.052,n=8,color=ivory)
    for l,r in zip(posts[1:],posts[2:]):
        for z in [.83,1.59]:
            paint(l+.1,r-.1,-12.04,-11.92,z,z+.07)
        for j in range(1,6 if lod else 15):
            x=l+.1+(r-l-.2)*j/(6 if lod else 15)
            paint(x-.019,x+.019,-12,-11.96,.9,1.59)
    paint(-3.12,-1.4,-12.11,-12.04,.48,.6)
    for z in [1.02,1.95]:
        paint(-2.94,-2.09,-9.99,-9.94,z,z+.76,"#3e3430")
    for j in range(2):
        B(-3.11,-1.41,-12.79+j*.34,-12.45+j*.34,-.12,.35+j*.19,'concrete','#b7aaa1')
    if not lod:
        for j in range(14):
            x=-4.9+j*.67
            paint(x,x+.095,-10.12,-9.79,7.25,7.36)
    m.add(t,yaw=radians(104.38))
