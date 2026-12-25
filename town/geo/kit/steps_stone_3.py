# Granite steps: three courses of two blocks each, arrises dressed off, joints staggered.
# z=0 is the foot, rising toward +Y to 0.54 at y=+0.45.
NAME='steps_stone_3';N=3
R,T,W,B=.18,.3,.65,.018
D=N*T;SIZE=(2*W,N*R);KIND='stair'
SPLIT=(.11,-.19,.23)
COL=(('#a29e96','#97938c'),('#9a968f','#a6a299'),('#a09c93','#96928b'))
def block(m,x0,x1,y0,y1,z0,z1,col,left,right):
    P=lambda *p:m.poly(list(p),'stucco',col);b=B
    P((x0+b,y0,z0),(x1-b,y0,z0),(x1-b,y0,z1-b),(x0+b,y0,z1-b))
    P((x0+b,y0,z1-b),(x1-b,y0,z1-b),(x1-b,y0+b,z1),(x0+b,y0+b,z1))
    P((x0+b,y0+b,z1),(x1-b,y0+b,z1),(x1-b,y1,z1),(x0+b,y1,z1))
    P((x1,y0+b,z1-b),(x1,y1,z1-b),(x1-b,y1,z1),(x1-b,y0+b,z1))
    P((x1-b,y0,z0),(x1,y0+b,z0),(x1,y0+b,z1-b),(x1-b,y0,z1-b))
    P((x1-b,y0,z1-b),(x1,y0+b,z1-b),(x1-b,y0+b,z1))
    P((x0,y1,z1-b),(x0,y0+b,z1-b),(x0+b,y0+b,z1),(x0+b,y1,z1))
    P((x0,y0+b,z0),(x0+b,y0,z0),(x0+b,y0,z1-b),(x0,y0+b,z1-b))
    P((x0,y0+b,z1-b),(x0+b,y0,z1-b),(x0+b,y0+b,z1))
    if right:P((x1,y0+b,z0),(x1,y1,z0),(x1,y1,z1-b),(x1,y0+b,z1-b))
    if left:P((x0,y1,z0),(x0,y0+b,z0),(x0,y0+b,z1-b),(x0,y1,z1-b))
    if z0>0:P((x0+b,y0,z0),(x0,y0+b,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0+b,z0),(x1-b,y0,z0))   # seat on the course below
    P((x1,y1,z0),(x0,y1,z0),(x0,y1,z1-b),(x0+b,y1,z1),(x1-b,y1,z1),(x1,y1,z1-b))
def lod0(m):
    for i in range(N):
        y,z=-D/2+i*T,i*R
        block(m,-W,SPLIT[i],y,D/2,z,z+R,COL[i][0],True,False)
        block(m,SPLIT[i],W,y,D/2,z,z+R,COL[i][1],False,True)
def lod1(m):
    for i in range(N):m.box(-W,W,-D/2+i*T,D/2,i*R,(i+1)*R,'stucco','#9d9991',skip='db')
