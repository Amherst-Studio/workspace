"""West entry, twin shed dormers and south ell."""
from mesh import Mesh
NAME='cloud_toa_9199'
IDS=['toa-9199']

def build(b,lod,m,pieces):
    a=Mesh()
    white='#ecebe2'
    siding='#dee1da'
    slate='#5c5959'
    def box(x,X,y,Y,z,Z,c=white,s='paint'):
        a.box(x,X,y,Y,z,Z,s,c)
    def room(x,X,y,Y,h):
        box(x,X,y,Y,-1.9,.18,'#847f77','concrete')
        box(x,X,y,Y,.18,h,siding,'clapboard')
    def plane(x,X,y,Y,z,Z,c=slate):
        for d,mat,col in [(0,'roof_asphalt',c),(-.115,'paint',white)]:
            p=[(x,y,z+d),(X,y,Z+d),(X,Y,Z+d),(x,Y,z+d)]
            a.poly(p if not d else p[::-1],mat,col)
        for u,v in zip(p,p[1:]+p[:1]):
            if u[0]==v[0]==0: continue
            a.poly([u,v,(*v[:2],v[2]+.115),(*u[:2],u[2]+.115)],'paint',white)
    def cheek(x,X,y,z,Z,base):
        p=[(x,y,base),(X,y,base),(X,y,Z-.115),(x,y,z-.115)]
        a.poly(p if y<0 else p[::-1],'clapboard',siding)
    room(-5.04,4.82,-4.89,6.54,3.14)
    room(-5.14,-5.04,2.15,6.54,3.14)
    room(4.82,5.17,-4.89,.77,3.14)
    room(-5.04,3.17,-5.09,-4.89,3.14)
    for x,X,z,Z in [(-5.32,0,3.15,8.2),(0,5.4,8.2,3.07)]:
        plane(x,X,-5.27,6.75,z,Z)
        for y in [-5.09,6.54]:
            l,r=((-5.04 if y<0 else -5.14),0) if x else (0,4.82)
            cheek(l,r,y,8.2+l*5.05/5.32,8.2-r*.95,3.14)
    # Long dormer fronts and triangular returns down to the steep outer roof.
    for x,y,Y in [(-4.59,-3.46,5.47),(4.31,-3.42,5.33)]:
        e=8.2-abs(x)*.5
        low=8.2-abs(x)*.95-.12
        box(min(0,x),max(0,x),y,Y,low,e-.115,siding,'clapboard')
        l,r=sorted((0,x*1.044))
        plane(l,r,y-.17,Y+.17,8.2-abs(l)*.5,8.2-abs(r)*.5,'#999896')
        for j in [y,Y]:
            q=[(0,j,e-.115),(x,j,e-.115),(0,j,8.085)]
            a.poly(q if x*j<0 else q[::-1],'clapboard',siding)
    room(-3.11,3.17,-8.09,-5.08,3.22)
    a.extrude([(-8.27,3.17),(-5.08,3.77),(-5.08,3.92),(-8.27,3.32)],-3.3,3.36,'roof_membrane','#817e78')
    a.extrude([(-8.09,3.2),(-5.08,3.2),(-5.08,3.78)],-3.11,3.17,'clapboard',siding)
    room(4.82,6.35,3.45,6.54,3.04)
    plane(4.3,6.55,3.29,6.73,4.14,3.12)
    for y in [3.45,6.54]:
        q=[(4.82,y,3.04),(6.35,y,3.04),(6.35,y,3.1),(4.82,y,3.79)]
        a.poly(q if y<4 else q[::-1],'clapboard',siding)
    box(-2.45,-1.69,-4.63,-3.91,5.72,7.82,'#885e51','brick')
    box(-2.51,-1.63,-4.69,-3.85,7.8,7.99,'#75635b','stone')
    def frame(x,y,w,z,h,n):
        l,r=y-w/2,y+w/2
        box(x-.05,x+.01,l,r,z,z+h,'#384346','glass')
        for j in range(n+1):
            u=l+w*j/n
            box(x-.13,x-.04,u-.04,u+.04,z,z+h)
        for v in [z,z+h*.53,z+h]:
            box(x-.117,x-.043,l,r,v-.035,v+.035)
        box(x-.18,x,l-.09,r+.09,z-.1,z)
        if not lod:
            for j in range(n):
                for k in (1,2):
                    u=l+w*(j+k/3)/n
                    box(x-.08,x-.054,u-.012,u+.012,z+h*.53,z+h)
            box(x-.085,x-.047,l,r,z+h*.76,z+h*.76+.024)
    for y in [-2.28,4.08]:
        frame(-5.14 if y>0 else -5.04,y,2.08,1.25,1.39,3)
        for j in [-1,1]:
            box(-5.26 if y>0 else -5.16,-5.15 if y>0 else -5.05,y+j*1.28-.19,y+j*1.28+.19,1.21,2.69,'#20201f')
    for y in [-1.24,3.2]:
        frame(-4.59,y,1.54,4.06,1.35,2)
        for j in [-1,1]:
            box(-4.71,-4.6,y+j-.17,y+j+.17,4.02,5.46,'#20201f')
    # West vestibule and pediment
    room(-6.15,-5.04,-.55,2.15,3.06)
    box(-6.34,-5,-.66,2.26,3.06,3.19)
    a.extrude([(-.62,3.19),(2.22,3.19),(.8,4.08)],-6.24,-4.32,'clapboard',siding)
    for l,r,z,Z in [(-.76,.8,3.1,4.08),(.8,2.36,4.08,3.1)]:
        a.extrude([(l,z),(r,Z),(r,Z+.11),(l,z+.11)],-6.4,-4.3,'roof_asphalt',slate)
        a.extrude([(l,z-.03),(r,Z-.03),(r,Z+.11),(l,z+.11)],-6.42,-6.39,'paint',white)
    box(-6.21,-6.14,.25,1.35,.5,2.76,'#a2a59c')
    box(-6.23,-6.2,.37,1.23,1.15,2.56,'#354145','glass')
    for z in [1.68,2.36]:
        box(-6.26,-6.22,.37,1.23,z,z+.04)
    for y in [.02,1.58]:
        frame(-6.15,y,.32,1.34,1.36,1)
    for y in [-.4,.23,1.37,2]:
        box(-6.29,-6.16,y-.064,y+.064,.51,2.89)
    box(-6.3,-6.14,-.48,2.08,2.76,2.92)
    box(-6.37,-6.15,.22,1.38,.47,.53)
    # Seven equal rises to the sill landing. Base embedded across the downhill toe.
    for j in range(8):
        x = -9.18 + .29*j
        top = .52 - (7-j)*.156
        box(x, x+.29 if j<7 else -6.145, -.27, 1.87, -.98, top, '#a19e93', 'concrete')
    if not lod:
        for j in range(19):
            z=.25+j*.155
            for l,r in [(-5.09,-3.8),(-.77,-.55),(2.15,2.54),(5.62,6.54)]:
                x=-5.14 if l>2 else -5.04
                box(x-.02,x+.005,l,r,z,z+.019,'#c4c7bf')
        a.tube((-6.21,.37,1.05),(-6.32,.37,1.05),.046,color='#625443')
    m.add(a,yaw=.246)
