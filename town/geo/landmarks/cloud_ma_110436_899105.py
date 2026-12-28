"""Low rotated ranch, two front valleys and shallow rear extension."""
import numpy as np
import mesh
import math
IDS=['ma-110436_899105']
NAME='cross_gable_ranch'
SEAT={IDS[0]:0}

def envelope(b,lod,m,pieces):
    # Work in the frame of the long front wall.
    u=np.subtract(b['ring'][3],b['ring'][2])
    u/=np.linalg.norm(u)
    rot=np.array([u,[-u[1],u[0]]])
    ring=np.asarray(b['ring'])@rot.T
    N,S,L,R,J=np.array([[-.0161,-.4185,4.83644],[-.0104,.4226,5.37598],
                        [.4338,.0033,7.009],[-.4074,-.0218,1.6136],[.0016,-.1818,3.6871]])
    def cross(f,g):
        return np.linalg.solve([f[:2],g[:2]],[-f[2],-g[2]])
    def vx(x):return np.array([1.,0.,-x])
    def hy(y):return np.array([0.,1.,-y])
    def point(p,h):
        return (*(p@rot),h)
    def level(plane,p):
        return plane@[*p,1.]
    trim='#e8e4da'
    def deck(plane,polygon,edges):
        top=[point(p,level(plane,p)) for p in polygon]
        soffit=[(x,y,z-.115) for x,y,z in top]
        m.poly(top,'roof_asphalt','#7f7976')
        m.poly(soffit[::-1],'wood',trim)
        for j in edges:
            k=(j+1)%len(top)
            m.poly([soffit[j],soffit[k],top[k],top[j]],'wood',trim)
    # Intersections of fitted planes determine the valleys and ridge ends.
    west,east=vx(-9.59),vx(9.96)
    lip,front,back=hy(-7.39),hy(-6.025),hy(5.055)
    w,e=cross(west,N-S),cross(east,N-S)
    apex=cross(S-L,L-R)
    a,bay=cross(front,S-L),cross(front,S-R)
    mid=cross(lip,L-R)
    # Terminate the north roof at the shallow extension. Keep the eave
    # on the uncovered section only, with a short return at the change in pitch.
    rear=vx(5.94)
    knot=cross(rear,N-J)
    deck(N,[w,cross(rear,N-S),cross(rear,back),cross(west,back)],[2,3])
    deck(N,[cross(rear,N-S),e,cross(east,N-J),knot],[1])
    a0=cross(rear,back)
    m.poly([point(a0,level(N,a0)-.115),point(knot,level(N,knot)-.115),
            point(a0,level(J,a0)-.115)],'wood',trim)

    deck(L,[cross(vx(a[0]),lip),mid,apex,a],[0,3])
    deck(R,[mid,cross(vx(bay[0]),lip),bay,apex],[0,1])
    # Divide south surface along the valley apex to keep every polygon convex.
    deck(S,[cross(west,front),a,apex,cross(west,hy(apex[1]))],[0,3])
    deck(S,[bay,cross(east,front),cross(east,hy(apex[1])),apex],[0,1])
    deck(S,[cross(west,hy(apex[1])),cross(east,hy(apex[1])),e,w],[1,3])
    deck(J,[knot,cross(east,N-J),cross(east,hy(7.48)),cross(rear,hy(7.48))],[1,2,3])
    # Join the rear return to the main wall just below the soffit.
    corner=ring[6]
    join=corner+(ring[7]-corner)*(5.94-corner[0])/(ring[7,0]-corner[0])
    m.poly([point(corner,level(N,corner)-.115),point(join,level(N,join)-.115),
            point(join,level(J,join)-.115),point(corner,level(J,corner)-.115)],'clapboard','#cfcbc1')
    for j,(p,q) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        # Wall splits at the ridge, the two front valleys and the rear tie-in.
        def wall(t):
            pos=p+(q-p)*t
            n,s,l,r,h=[level(f,pos) for f in (N,S,L,R,J)]
            z=min(n,max(s,min(l,r)))
            if j in (3,4,5) and pos[1]>2.5:z=max(z,h)
            return pos,z-.115
        splits=[0,1]
        for plane in (N-S,L-R,S-L,S-R,N-J):
            f,g=level(plane,p),level(plane,q)
            if f*g<0:splits.append(f/(f-g))
        splits.sort()
        m.poly([point(p,-.55),point(q,-.55),point(q,.24),point(p,.24)],'concrete','#989183')
        for i,k in zip(splits,splits[1:]):
            lo,h0=wall(i)
            hi,h1=wall(k)
            m.poly([point(lo,.24),point(hi,.24),point(hi,h1),point(lo,h0)],'clapboard','#cfcbc1')

def build(b,lod,m,pieces):
    envelope(b,lod,m,pieces)
    a,c=np.asarray(b['ring'])[2:4]
    u=c-a
    u/=np.linalg.norm(u)
    yaw=math.atan2(u[1],u[0])
    brick='#975d48'
    trim='#ece8dd'
    dark='#3f4c48'
    stack=mesh.Mesh()
    for x,y,h in [(-4.56,1.96,5.61),(3.18,.76,5.83)]:
        stack.box(x-.34,x+.34,y-.46,y+.46,3.45,h-.085,'brick',brick,skip='du')
        stack.box(x-.4,x+.4,y-.52,y+.52,h-.085,h,'concrete','#a49f91',skip='d')
        if not lod:
            for t in [-.192,.192]:
                stack.box(x-.126,x+.126,y+t-.13,y+t+.13,h,h+.105,'brick','#744330',skip='d')
                stack.box(x-.094,x+.094,y+t-.10,y+t+.10,h+.103,h+.108,'metal','#342f2d',skip='d')
    m.add(stack,yaw=yaw)
    face=mesh.Mesh()
    def box(x,w,z,h,p,q,slot,col):
        face.box(x-w/2,x+w/2,-q,-p,z,z+h,slot,col,skip='b')
    # Front composition is a design hypothesis. Use the open approach to the east.
    x=9.28
    box(x,3.48,-.052,2.442,0,.103,'wood',trim)
    box(x,3.19,-.052,2.273,.099,.122,'paint','#c5bfae')
    if not lod:
        for j in range(4):
            for i in range(4):
                t=x+(i-1.5)*.776
                box(t,.672,.023+j*.551,.426,.12,.145,'wood',trim)
                box(t,.582,.066+j*.551,.34,.143,.154,'glass' if j==3 else 'paint',dark if j==3 else '#cec8b8')
        box(x,3.62,2.38,.064,0,.18,'metal',dark)
    else:
        for i in range(4):
            t=x+(i-1.5)*.776
            face.box(t-.291,t+.291,-.142,-.12,1.742,2.082,'glass',dark,skip='blrud')
    x=4.14
    box(x,1.33,.275,2.244,0,.109,'wood',trim)
    box(x,1.052,.275,2.116,.101,.147,'paint','#4f695f')
    box(x,.829,1.39,.862,.142,.165,'glass','#435562')
    if not lod:
        for dx in [-.14,.14]:
            box(x+dx,.035,1.39,.862,.163,.187,'wood',trim)
        for h in [1.664,1.946]:
            box(x,.825,h,.035,.162,.196,'wood',trim)
        box(x+.417,.06,1.183,.168,.145,.224,'metal','#9e8b67')
    box(x,1.826,-.42,.695,0,1.014,'concrete','#b6af9e')
    box(x,1.916,-.42,.545,1.013,1.355,'concrete','#aba597')
    m.add(face,at=(*a,0),yaw=yaw)
    ring=np.array(b['ring'])
    for edge,positions in [(0,[(2.65,2.66,3)]),(2,[(1.49,1.66,2),(6.34,1.15,1)]),(3,[(2.75,1.4,1),(8.37,.84,1)]),(4,[(1.59,1.62,2)]),(6,[(2.53,.96,1),(6.29,1.54,2),(11.36,1.53,2),(13.83,.9,1)]),(7,[(2.81,1.23,1),(7.06,1.22,1)])]:
        a=ring[edge];vec=ring[(edge+1)%8]-a
        f=mesh.Mesh()
        skip='blrud' if lod else 'b'
        for xc,w,n in positions:
            z=.92 if edge!=3 else 1.26
            h=1.25 if edge!=3 else .82
            f.box(xc-w/2,xc+w/2,-.021 if lod else -.081,0,z,z+h,'wood',trim,skip=skip)
            for j in range(n):
                x=xc-w/2+(j+.5)*w/n
                f.box(x-w/n/2+.061,x+w/n/2-.061,-.038 if lod else -.098,0 if lod else -.078,z+.081,z+h-.081,'glass','#455862',skip=skip)
                if not lod:
                    f.box(x-w/n/2,x+w/n/2,-.128,-.096,z+h*.45,z+h*.45+.052,'wood',trim,skip='b')
                    f.box(x-.019,x+.019,-.119,-.096,z+.081,z+h-.081,'wood',trim,skip='b')
            if not lod:
                f.box(xc-w/2-.059,xc+w/2+.059,-.159,0,z-.045,z+.027,'wood',trim,skip='b')
        m.add(f,at=(*a,0),yaw=math.atan2(vec[1],vec[0]))

    # Keep utilities and a secondary entry aligned with the original rear wall.
    def attach(edge,t,name,z,sz=1.0,depth=0.0):
        d=ring[(edge+1)%8]-ring[edge]
        v=d/np.linalg.norm(d)
        p=ring[edge]+v*t+np.array([v[1],-v[0]])*depth
        if not lod:
            pieces.append((name,*p,z,math.atan2(v[1],v[0]),1.,sz))
    attach(2,5.04,'sconce',1.95)
    attach(2,6.54,'hose_bib',.316)
    attach(7,1.36,'electric_meter',-.17)
    attach(6,5.1,'ac_condenser',-.119)
    attach(6,9.48,'door_half_glass',.32,.963)
    back=mesh.Mesh()
    if lod:
        back.box(8.86,10.1,-.018,0,.32,2.49,'wood',trim,skip='blrud')
        back.box(8.95,10.01,-.042,0,.32,2.396,'paint','#804240',skip='blrud')
    for i in range(3):
        y=1.04+.305*i
        back.box(8.74,10.22,-y,0 if i==0 else .306-y,-.47,.32-i*.166,'concrete','#a39886',skip='bd')
    v=ring[7]-ring[6]
    m.add(back,at=(*ring[6],0),yaw=math.atan2(v[1],v[0]))
    # Project the downspout into the small front gable eave.
    corner=mesh.Mesh()
    if not lod:
        corner.box(.137,.218,-.102,0,.08,2.879,'metal',trim,skip='b')
        corner.box(.131,.224,-.976,0,2.792,2.982,'metal',trim,skip='b')
        corner.box(.132,.223,-.348,0,.078,.149,'metal',trim,skip='b')
    v=ring[1]-ring[0]
    m.add(corner,at=(*ring[0],0),yaw=math.atan2(v[1],v[0]))
