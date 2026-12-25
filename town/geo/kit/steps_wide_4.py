# Wide concrete entrance steps: 4 risers of 0.165, 0.32 treads, sloped cheek walls, side and centre handrails.
# z=0 is the foot; the flight rises toward +Y and the top tread meets the landing at y=+D/2.
NAME='steps_wide_4';N=4
R,T,CW=.165,.32,.28
D=N*T;SIZE=(4.0,N*R);KIND='stair'
X=2.0-CW;CON='#aaa69c';CAP='#c2bdb0';RAIL='#3b3d3f'
y0=-D/2;yb=D/2;TOP=N*R
def cheek(m,x0,x1):
    # side profile (y,z): low block at the foot, sloping up to a level block at the top
    P=[(y0-.12,0),(yb,0),(yb,TOP+.16),(yb-T,TOP+.16),(y0-.12+T*.5,R+.16),(y0-.12,R+.16)]
    m.poly([(x1,a,b) for a,b in P],'concrete',CON)
    m.poly([(x0,a,b) for a,b in P[::-1]],'concrete',CON)
    for p,q in zip(P[1:],P[2:]+P[:1]):
        top=p!=(yb,0) and p!=(y0-.12,R+.16)
        m.poly([(x0,*p),(x0,*q),(x1,*q),(x1,*p)],'concrete',CAP if top else CON)
def rail(m,x):
    a=(x,y0+.1,R+.9);b=(x,yb-.12,TOP+.9)
    m.tube(a,b,.025,n=6,slot='metal',color=RAIL,caps=False)
    m.tube((x,y0-.15,R+.9),a,.025,n=6,slot='metal',color=RAIL)
    m.tube(b,(x,yb+.1,TOP+.9),.025,n=6,slot='metal',color=RAIL)
    for y,z,h in((y0+.1,R,R+.9),(yb-.12,TOP,TOP+.9)):m.tube((x,y,z),(x,y,h),.022,n=6,slot='metal',color=RAIL,caps=False)
def lod0(m):
    for i in range(N):
        a=y0+i*T;z0,z1=i*R,(i+1)*R
        m.poly([(-X,a,z0),(X,a,z0),(X,a,z1-.045),(-X,a,z1-.045)],'concrete',CON)
        m.box(-X,X,a-.025,a,z1-.045,z1,'concrete',CAP,skip='blru')                          # nosing
        m.poly([(-X,a-.025,z1),(X,a-.025,z1),(X,a+T,z1),(-X,a+T,z1)],'concrete',CAP)
    cheek(m,-2.0,-X);cheek(m,X,2.0)
    m.poly([(X,yb,0),(-X,yb,0),(-X,yb,TOP),(X,yb,TOP)],'concrete',CON)
    for x in(-X+.1,0,X-.1):rail(m,x)
def lod1(m):
    for i in(0,2):                                   # two double risers
        a=y0+i*T;z0,z1=i*R,(i+2)*R
        m.poly([(-X,a,z0),(X,a,z0),(X,a,z1),(-X,a,z1)],'concrete',CON)
        m.poly([(-X,a,z1),(X,a,z1),(X,a+2*T,z1),(-X,a+2*T,z1)],'concrete',CAP)
    for s in(-1,1):m.box(s*X,s*2.0,y0-.1,yb,0,(R+TOP)/2+.16,'concrete',CON,skip='bd')
    def face(x0,x1,ya,za,yb_,zb):m.poly([(x0,ya,za),(x1,ya,za),(x1,yb_,zb),(x0,yb_,zb)],'metal',RAIL)
    for x in(-X+.1,0,X-.1):
        face(x-.035,x+.035,y0+.1,R+.87,yb-.12,TOP+.93)              # sloped bar, seen from the foot and above
        face(x-.03,x+.03,y0+.1,R,y0+.1,R+.9)                        # lower post
    for x in(-X+.1,X-.1):face(x-.03,x+.03,yb-.12,TOP,yb-.12,TOP+.9)
