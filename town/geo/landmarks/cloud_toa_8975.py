"""Barrett Hall, west entry.
Measured 3DEP spring 2024 ridge and stone hall envelope, east escape landings.
Found https://mass.historicbuildingsct.com/wp-content/uploads/2011/09/Barrett-Hall.jpg
and https://www.amherstiana.org/campus/images/buildings/barrett_2.jpg
Inferred north bays, door details and steel stair subdivisions.
"""
from math import cos,sin,pi
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import q,bx,face,turned

NAME='Barrett Hall'
IDS=['toa-8975']
stone='#999792'
dress='#b7b5ad'
dark='#343a38'
iron='#353335'
sash='#c4c0b4'
glass='#40484a'
W,H=11.185,8.085
ridge=14.4
pitch=.612
def ceiling(y):
    return ridge-.2-pitch*abs(y)

def aperture(f,x,w,a,b,r,kind,lod):
    # Elliptical spring over a recessed sash. Masonry fills the square
    # shoulders all the way out to the horizontal course above.
    l,h=x-w/2,x+w/2
    z=b-r
    n=4 if lod else 12
    depth=.17 if kind!='entry' else .31
    curve=[(x-w/2*cos(i*pi/n),z+r*sin(i*pi/n)) for i in range(n+1)]
    cap=b+.05
    for (s,t),(u,v) in zip(curve,curve[1:]):
        f.poly([(s,0,t),(u,0,v),(u,0,cap),(s,0,cap)],'stone',stone)
        f.poly([(s,depth,t),(u,depth,v),(u,0,v),(s,0,t)],'stone',dress)
        f.poly([(s,depth,t),(x,depth,z-.1),(u,depth,v)],'glass',glass)
        if not lod and r:
            f.poly([(s,-.044,t),(u,-.044,v),(x+(u-x)*1.21,-.044,v+.19),
                    (x+(s-x)*1.21,-.044,t+.19)],'stone',dress)
    for p,d in [(l,1),(h,-1)]:
        pts=[(p,0,a),(p,depth,a),(p,depth,z),(p,0,z)]
        f.poly(pts[::d],'stone',dress)
    f.poly([(l,0,a),(h,0,a),(h,depth,a),(l,depth,a)],'stone',dress)
    f.poly([(l,depth,a),(h,depth,a),(h,depth,z),(x,depth,z-.1),(l,depth,z)],'glass',glass)
    if not lod:
        d=-depth+.035
        for p in (l,h):
            bx(f,p-.095,p+.095,0,.06,a,z,dress)
        if kind in ('entry','exit'):
            color='#234038' if kind=='entry' else dark
            q(f,l,h,a,z,d,color,'wood')
            for p in (l+.08,h-.08):
                bx(f,p-.048,p+.048,d,d+.04,a,z,dress,'wood')
            for p in [l+.16,x+.04]:
                q(f,p,p+w/2-.2,a+.2,a+.79,d+.02,'#344a42','wood')
                q(f,p,p+w/2-.2,a+.92,z-.13,d+.02,'#273738','glass')
                if kind=='exit':
                    for j in range(1,4):
                        q(f,p,p+w/2-.2,a+.92+j*.25,a+.94+j*.25,d+.035,sash,'wood')
            bx(f,h-.23,h-.19,d+.03,d+.11,a+.91,a+1.24,'#ab945d','metal')
        else:
            for i in range(5):
                p=l+w*i/4
                q(f,p-.024,p+.024,a,z,d,sash,'wood')
            for i in range(7):
                p=a+(z-a)*i/6
                q(f,l,h,p-.023,p+.023,d+.01,sash,'wood')
        if r:
            for p,t in curve[2:-1:2]:
                f.tube((x,d*-1,z),(p,-d,t),.018,n=5,slot='metal',color=sash)
            bx(f,x-.09,x+.09,.001,.09,b-.02,b+.26,dress)
        if kind not in ('entry','exit'):
            bx(f,l-.14,h+.14,0,.15,a-.13,a,dress)
    return cap

def facade(f,L,side,lod):
    front=side=='W'
    end=side in 'WE'
    mid=L/2
    bays=[mid-4.48,mid,mid+4.48] if end else [1.98+i*3.68 for i in range(6)]
    last=0
    top=ceiling(H)
    for j,x in enumerate(bays):
        entry=end and j==1
        w=(1.48 if front else 1.04) if entry else 1.16
        left,right=x-w/2,x+w/2
        q(f,last,left,-2.48,top,0,stone,'stone')
        a=.47 if entry and front else 1.42
        q(f,left,right,-2.48,a,0,stone,'stone')
        p=aperture(f,x,w,a,a+2.12+.74 if entry and front else 3.77,.74 if entry and front else .24,'entry' if entry and front else 'window',lod)
        exitdoor=entry and not front
        b=4.64 if exitdoor else 5.37
        q(f,left,right,p,b,0,stone,'stone')
        p=aperture(f,x,w,b,7.28 if exitdoor else 8.14,w/2,'exit' if exitdoor else 'window',lod)
        q(f,left,right,p,top,0,stone,'stone')
        last=right
    q(f,last,L,-2.48,top,0,stone,'stone')
    bx(f,0,L,0,.09,4.21,4.56,dress)
    bx(f,0,L,0,.14,4.56,4.62,'#898881')
    if not lod:
        for j in range(17):
            if j==8:continue
            size=.63 if j%2 else .39
            for x in [0,L-size]:
                bx(f,x,x+size,0,.064,j*.5+.16,j*.5+.63,dress)
    if not lod and side=='S':
        # Small vents set into the exposed foundation.
        for x in [3.9,10.4,18.65]:
            a=.58 if side=='S' else -.16
            bx(f,x-.43,x+.43,0,.025,a,a+.29,dark,'metal')
            for k in range(3):
                bx(f,x-.44,x+.44,.025,.05,a+.03+k*.091,a+.06+k*.091,iron,'metal')
    if end:
        f.poly([(0,0,top),(L,0,top),(mid,0,ceiling(0))],'stone',stone)
        n=12 if lod else 32
        for i in range(n):
            def pt(i,r,d):
                a=i*2*pi/n
                return (mid+r*cos(a),-d,11.31+r*sin(a))
            f.poly([pt(i,.86,.11),pt(i+1,.86,.11),pt(i+1,.68,.11),pt(i,.68,.11)],'stone',dress)
            f.poly([pt(i,.68,.11),pt(i+1,.68,.11),pt(i+1,.68,.02),pt(i,.68,.02)],'stone',dark)
            f.poly([(mid,-.02,11.31),pt(i,.68,.02),pt(i+1,.68,.02)],'glass','#22252a')
            if not lod and i%2==0:
                f.tube((mid,-.055,11.31),pt(i,.68,.055),.021,n=5,slot='metal',color=sash)
        if front:
            for x in [mid-1.27,mid+1.27]:
                bx(f,x-.37,x+.37,0,.075,5.39,8.02,dress)
                q(f,x-.295,x+.295,5.5,7.91,.092,glass,'glass')
                if not lod:
                    for j in range(1,6):
                        q(f,x-.3,x+.3,5.5+j*.4,5.53+j*.4,.11,sash,'wood')
                    q(f,x-.02,x+.02,5.5,7.91,.12,sash,'wood')
                bx(f,x-.47,x+.47,0,.17,8.02,8.15,dark)
            bx(f,mid-1.84,mid+1.84,0,.21,5.19,5.36,dress)
            if not lod:
                for x in [mid-1.4,mid+1.4]:
                    bx(f,x-.055,x+.055,0,.345,3.99,4.09,iron,'metal')
                    f.tube((x,-.32,4.04),(x,0,3.66),.031,n=6,slot='metal',color=iron)
                bx(f,mid-.55,mid-.28,-.258,-.192,2.42,2.5,iron,'metal',skip='')
            bx(f,mid-1.98,mid+1.98,0,.46,4.09,4.19,dark,'metal',skip='')
            # Nearly flush walk in front of the central doorway.
            a,b=mid-1.23,mid+1.23
            f.poly([(a,-1.52,.426),(b,-1.52,.455),(b,0,.47)],'stone',dress)
            f.poly([(a,-1.52,.426),(b,0,.47),(a,0,.47)],'stone',dress)
            f.poly([(a,-1.52,-.1),(b,-1.52,-.1),(b,-1.52,.455),(a,-1.52,.426)],'stone',stone)
            for x,z,s in [(a,.426,1),(b,.455,-1)]:
                f.poly([(x,-1.52,z),(x,0,.47),(x,0,-.1),(x,-1.52,-.1)][::s],'stone',stone)
    else:
        bx(f,0,L,0,.18,8.73,8.85,dark,'metal')
        bx(f,0,L,0,.32,8.85,9.04,'#686869','metal')
        if not lod:
            for x in [.8,L-.8]:
                f.tube((x,-.2,-2.45),(x,-.2,8.91),.065,n=8,slot='metal',color=dark)

def roof(m):
    for a,b in [(-H-.46,0),(0,H+.46)]:
        P=[(-W-.32,a),(W+.32,a),(W+.32,b),(-W-.32,b)]
        A=[(x,y,ceiling(y)) for x,y in P]
        B=[(x,y,z+.2) for x,y,z in A]
        m.poly(B,'roof_slate','#69756f')
        m.poly(A[::-1],'wood',dark)
        for i in range(4):
            j=(i+1)%4
            if A[i][1] or A[j][1]:
                m.poly([A[i],A[j],B[j],B[i]],'metal',dark)

def escape(m,lod):
    def steel(a,b,c,d,e,f):
        m.box(a,b,c,d,e,f,'metal',iron)
    def rail(a,b):
        m.tube(a,b,.036,n=4 if lod else 8,slot='metal',color=iron)
    steel(W,13,-3.23,-2.1,2.44,2.6)
    steel(W,12.08,-.59,.99,4.48,4.64)
    for x in (11.32,12.89):
        for y in (-3.12,-2.21):
            steel(x-.045,x+.045,y-.045,y+.045,-.95,2.44)
    for x in (11.25,12.94):
        rail((x,-3.18,2.55),(x,-3.18,3.6))
    rail((11.25,-3.18,3.6),(12.94,-3.18,3.6))
    for x,y,a,b,n,z in [(11.22,-.59,12.04,-2.1,12,4.64),(12.08,-2.1,12.94,.62,18,2.6)]:
        run=(b-y)/(n-1)
        rise=(z+.49)/18 if n==18 else .17
        for j in range(1,n):
            t=z-j*rise
            steel(x,a,y+(j-1)*run,y+j*run,t-.054,t)
        for u in [x+.035,a-.035]:
            rail((u,y-run*.5,z-rise*.5),(u,b,z-n*rise))
            rail((u,y,z+.94),(u,b,z-n*rise+.94))
            for j in range(0,n,1 if not lod else n-1):
                v=y+j*run
                rail((u,v,z-rise*j-.18),(u,v,z+.94-j*n*rise/(n-1)))
    # Close the two short edges of the return, leaving both flights open.
    rail((11.255,-2.1,3.54),(11.25,-3.18,3.6))
    rail((12.005,-.59,5.58),(12.005,.94,5.58))
    rail((12.005,.94,4.6),(12.005,.94,5.58))
    rail((12.005,.94,5.58),(W,.94,5.58))
    rail((12.905,-2.1,3.54),(12.94,-3.18,3.6))
    # Diagonal supports return from the bearing posts to the deck.
    if not lod:
        for y in [-3.12,-2.21]:
            rail((12.89,y,1.72),(12.16,y,2.48))
        for u in [-.21,.61]:
            rail((W,u,3.84),(12.02,u,4.52))
    # The grade falls across the stair. Taper the foot outward.
    a,b=12.08,12.94
    A,B,C,D=(a,.62,-.49),(b,.62,-.49),(b,1.14,-.703),(a,1.14,-.554)
    m.poly([A,B,C],'concrete',stone);m.poly([A,C,D],'concrete',stone)
    for p,q_ in [(A,B),(B,C),(C,D),(D,A)]:
        m.poly([p,p[:2]+(-.95,),q_[:2]+(-.95,),q_],'concrete',stone)

def draw(m,b,lod,pieces):
    corners=[(-W,-H),(W,-H),(W,H),(-W,H)]
    for i,s in enumerate('SENW'):
        face(m,corners[i],corners[(i+1)%4],lambda f,L:facade(f,L,s,lod))
    roof(m)
    escape(m,lod)
draw.angle=.218
build=turned(draw)
