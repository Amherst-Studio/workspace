"""Twin porch approaches, pale yellow siding, facet bays and cross hips.
Front and west detailing follow the card. Back sash spacing inferred."""
from mesh import Mesh
import math

IDS=['toa-8956']
NAME='northampton_twin_porches'


def build(b,lod,m,pieces):
    house=Mesh()
    ivory='#f9f8ef'
    yellow='#eae3c9'
    slate='#aaa495'
    def trim(x,X,y,Y,z,Z):
        house.box(x,X,y,Y,z,Z,'paint',ivory)
    def hip(x,X,y,Y,z,a,A,c,C,h):
        foot=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)]
        ridge=[(a,c,h),(A,c,h),(A,C,h),(a,C,h)]
        for i in range(4):
            house.poly([foot[i-1],foot[i],ridge[i],ridge[i-1]],'roof_asphalt',slate)
        house.poly(ridge,'roof_seam',slate)

    def wall(x,X,y,Y,h):
        house.box(x,X,y,Y,-1.78,1.12,'brick','#755345')
        house.box(x,X,y,Y,1.12,h,'clapboard',yellow)
        trim(x-.08,X+.08,y-.08,Y+.08,1.09,1.24)
        trim(x-.13,X+.13,y-.13,Y+.13,h-.39,h-.16)
        house.box(x-.32,X+.32,y-.32,Y+.32,h-.16,h,'paint',ivory,'u')
    wall(-7.51,6.24,-7.9,3.32,8.08)
    hip(-7.9,6.63,-8.31,3.74,8.08,-2.32,.91,-2.59,-1.92,11.78)
    wall(-6.1,4.18,3.32,9.15,8.01)
    hip(-6.46,4.57,-2.55,9.52,8.01,-1.2,-.88,-1.9,6.69,11.56)
    # Projected hip above the side gallery. Full soffit below its four pitches.
    house.poly([(2.82,-2.88,7.43),(2.82,4.7,7.43),(7.54,4.7,7.43),(7.54,-2.88,7.43)],'paint',ivory)
    wall(4.18,7.21,3.32,4.37,7.43)
    house.box(6.24,7.21,.97,3.32,-1.5,7.44,"clapboard",yellow)
    hip(2.82,7.54,-2.88,4.7,7.43,3.76,4.22,-1.32,1.22,9.5)
    house.box(4.2,6.62,4.37,5.51,-1.63,3.91,'clapboard',yellow)
    house.box(4.05,6.78,4.25,5.68,3.91,4.11,'roof_membrane',slate)
    house.box(-5.71,2.67,9.15,10.45,-1.72,4.29,"clapboard",yellow)
    house.box(-5.93,2.91,9.08,10.72,4.29,4.5,"roof_membrane",slate)
    for x,y,w in [(-4.85,-2.31,1.47),(1.88,3.27,1.03)]:
        house.box(x-w/2,x+w/2,y-.33,y+.33,8.71,12.41,'brick','#925c47')
        house.box(x-w/2-.06,x+w/2+.06,y-.4,y+.4,12.41,12.59,'brick','#7a4b3d')

    def light(x,y,z,w,h,r=0,shutter=False):
        f=Mesh()
        a=w/2
        f.box(-a-.09,a+.09,-.068,.018,-.1,h+.11,'paint',ivory,'b')
        f.box(-a,a,-.081,-.06,0,h,'glass','#39444a','b')
        if shutter:
            for j in (-1,1):
                s=j*(a+.34)
                f.box(s-.23,s+.23,-.13,.02,-.05,h+.03,'wood','#2c3a32','b')
                if not lod:
                    for t in (.07,h/2+.04):
                        f.box(s-.19,s+.19,-.15,-.12,t,t+h/2-.12,'wood','#35423c')
        if not lod:
            f.box(-a-.15,a+.15,-.19,-.04,-.14,-.035,'paint',ivory)
            f.box(-a-.13,a+.13,-.16,-.03,h+.04,h+.16,'paint',ivory)
            for t in (-a,a):
                f.box(t-.035,t+.035,-.13,-.05,.018,h-.01,'paint',ivory)
            for u in (-a/3,a/3):
                f.box(u-.015,u+.015,-.098,-.08,.015,h-.015,'paint',ivory)
            for v in (.25,.5,.75):
                f.box(-a,a,-.117,-.072,h*v-.02,h*v+.02,'paint',ivory)
        house.add(f,(x,y,z),r)

    def bay(points,cx,cy):
        for p,q in zip(points,points[1:]):
            x,y=p
            X,Y=q
            w=math.hypot(X-x,Y-y)
            rot=math.atan2(Y-y,X-x)
            for z,Z,slot,color in [(-1.8,1.12,'brick','#74513f'),(1.12,8.04,'clapboard',yellow)]:
                house.poly([(x,y,z),(X,Y,z),(X,Y,Z),(x,y,Z)],slot,color)
            house.poly([(x,y,8.04),(X,Y,8.04),(cx,cy,10.52)],'roof_asphalt',slate)
            for z in (1.78,5.46):
                light((x+X)/2,(y+Y)/2,z,min(w*.61,1.36),1.72,rot)
            for z in (1.2,4.61,7.91):
                house.tube((x,y,z),(X,Y,z),.105,n=4,color=ivory)
            house.tube((x,y,1.14),(x,y,7.99),.072,n=4,color=ivory)
        for index,sign in [(0,1),(-1,-1)]:
            a,c=points[index]
            house.poly([(a,c,8.04),(cx,cy,10.52),(cx,cy,7.84)][::-sign],"clapboard",yellow)
        for p,q in zip(points,points[1:]):
            house.poly([(*p,8.04),(*q,8.04),(cx,cy,7.84)][::-1],"paint",ivory)
    bay([(1.56,-7.9),(2.57,-8.97),(4.78,-8.98),(6.24,-7.48)],3.76,-5.1)
    bay([(-7.69,3.32),(-9.46,1.81),(-9.46,-.81),(-7.51,-2.67)],-5.15,.22)
    house.box(-7.69,-7.51,3.2,3.32,-1.79,8.04,'clapboard',yellow)
    for z in (1.86,5.39):
        light(-5.19,-7.9,z,1.57,1.84,shutter=True)
        light(-7.51,-5.35,z,1.21,1.74,-math.pi/2,True)
        light(6.24,-5.59,z,1.23,1.79,math.pi/2,True)
        for x in (-4.32,-1.5,1.71):
            light(x,10.45 if z<3 else 9.15,z,1.17,1.64,math.pi)
        for y in (5.05,7.61):
            light(-6.1,y,z,1.09,1.69,-math.pi/2)
        light(4.18,7.22,z,1.13,1.69,math.pi/2)
    light(-.84,-7.9,5.29,1.54,1.84)
    for j in range(6 if lod else 12):
        def crown(k):
            a=math.pi*k/(6 if lod else 12)
            return (-.84+.89*math.cos(a),-8.03,7.19+.58*math.sin(a))
        house.tube(crown(j),crown(j+1),.065,n=4,color=ivory)
    for x in (-7.53,6.08):
        trim(x,x+.18,-7.96,-7.86,1.23,7.72)
    # The west porch has its own approach facing the road
    for x,X,y,Y,z in [(-3.02,1.36,-10.79,-7.9,1.28),(6.24,10.54,-3.63,.97,1.21)]:
        house.box(x,X,y,Y,z-.21,z,'wood','#887667')
        trim(x-.1,X+.1,y-.1,Y,4.46,4.74)
        house.box(x-.16,X+.16,y-.16,Y,4.74,4.85,'roof_membrane',slate)
        for a in (x+.19,X-.19):
            for c in (y+.18,Y-.21):
                house.box(a-.21,a+.21,c-.21,c+.21,-1.32,z-.21,'brick','#805948')
                house.tube((a,c,z+.09),(a,c,4.48),.118,.099,n=4 if lod else 12,color=ivory)
                for h in (z+.004,4.28):
                    trim(a-.15,a+.15,c-.15,c+.15,h,h+.16)
        if x<0:
            for a in (x+.07,X-.07):
                for c in (y+.065,Y-.09):
                    trim(a-.087,a+.087,c-.087,c+.087,4.82,5.83)
                    if not lod:
                        trim(a-.11,a+.11,c-.11,c+.11,5.83,5.91)
            for h in (4.95,5.67):
                trim(x,X,y,y+.12,h,h+.086)
                for a in (x+.07,X-.07):
                    trim(a-.06,a+.06,y+.12,Y,h,h+.08)
            if not lod:
                for a in (x+.07,X-.07):
                    for j in range(17):
                        c=y+.23+j*.15
                        trim(a-.026,a+.026,c-.026,c+.026,5.02,5.68)
                for i in range(29):
                    a=x+.13+i*.147
                    house.lathe([(.04,5.02),(.062,5.17),(.032,5.51),(.05,5.68)],6,(a,y+.06),color=ivory)
        else:
            for h in (1.31,2.15):
                trim(X-.21,X-.1,y+.26,Y-.28,h,h+.08)
            if not lod:
                for j in range(26):
                    c=y+.4+j*.142
                    trim(X-.18,X-.13,c-.025,c+.025,1.39,2.15)
        n=6 if x<0 else 7
        rise=.162 if x<0 else .169
        # Crossfall diminishes continuously toward the level threshold.
        def tread(a,j):
            fall=.025 if x<0 else .033
            return z-rise*j-fall*(a-mid)/1.07*j/(n-1)
        mid=(x+X)/2
        for i in range(1,n):
            slab=Mesh()
            left,right=mid-1.07,mid+1.07
            slab.box(left,right,y-.32*i,y-.32*(i-1),-.51,0,'concrete','#a59e93')
            slab.v=[(u,v,tread(u,i) if h==0 else h) for u,v,h in slab.v]
            house.add(slab)
        for a in (mid-1.04,mid+1.04):
            for j in (0,n-1):
                t=y-.32*j+.09
                house.tube((a,t,tread(a,j)-.03),(a,t,tread(a,j)+.9),.028,n=4 if lod else 5,slot='metal',color='#434242')
            house.tube((a,y+.09,z+.9),(a,y-.32*(n-1)+.09,tread(a,n-1)+.9),.032,n=4 if lod else 5,slot='metal',color='#434242')
    for x,y,z,r in [(-.83,-7.9,1.28,0),(6.24,-1.89,1.21,math.pi/2)]:
        entry=Mesh()
        entry.box(-.78,.78,-.081,.01,0,2.74,'paint',ivory)
        entry.box(-.56,.56,-.12,-.07,.06,2.37,'wood','#354135')
        entry.box(-.43,.43,-.14,-.11,.95,2.22,'glass','#344448')
        entry.box(-.58,.58,-.11,-.07,2.46,2.65,'glass','#3d4743')
        entry.box(-.81,.81,-.23,0,-.015,.061,'stone','#b4aa95')
        if not lod:
            for a in (-.24,.24):
                entry.box(a-.19,a+.19,-.15,-.11,.18,.78,'wood','#465342')
            entry.tube((.46,-.1,.9),(.46,-.24,.9),.052,slot='metal',color='#c3955c')
            entry.box(.89,1.06,-.24,0,1.87,2.2,'metal','#3f3a34')
            entry.box(.91,1.04,-.25,-.2,1.92,2.13,'lit_glass','#eddbb5')
        house.add(entry,(x,y,z),r)
    m.add(house,yaw=-2.627642)
