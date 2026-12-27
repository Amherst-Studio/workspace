"""East-facing Amity drive. Local X runs north along the two porch openings."""
from mesh import Mesh
from math import pi

NAME='amity_east_drive'
IDS=['toa-9467']
white='#e8e6de'
blue='#78807e'
dark='#42525c'
slate='#88857b'
stone='#9d9181'


def build(b,lod,m,pieces):
    h=Mesh()
    box=h.box
    def block(a,c,y,r,z,t,colour=blue,material='clapboard'):
        box(a,c,y,r,z,t,material,colour)
    def long(a,c,f,r,y,z):
        e=z-.75*(y-f)
        n=z-.75*(r-y)
        base=min(e,n)-.2
        block(a,c,f,r,-1.02,1.24,stone,'concrete')
        block(a,c,f,r,1.24,base)
        h.extrude([(f,base),(r,base),(r,n-.14),(y,z-.14),(f,e-.14)],a,c,'clapboard',blue)
        for d in (f-.2,r+.2):
            top=z-abs(y-d)*.75
            h.extrude([(y,z),(d,top),(d,top-.14),(y,z-.14)],a-.14,c+.14,'roof_asphalt',slate)
            block(a-.15,c+.15,d-.047,d+.047,top-.23,top-.08,white,'paint')
    long(-10.8,12.29,-2.89,4.54,-.27,9.8)
    long(-14.02,-10.8,-4.22,4.54,.06,6.53)
    long(12.29,15.49,-2.89,4.54,.69,5.19)
    def window(x,y,z,w,t,angle=0):
        f=Mesh()
        a=w/2
        f.box(-a-.05,a+.05,-.085,.018,z-.045,z+t+.05,'paint',white,skip='lrudb' if lod else '')
        f.box(-a,a,-.095,-.076,z,z+t,'glass',dark,skip='lrudb' if lod else '')
        if not lod:
            for u in (-a,a):
                f.box(u-.027,u+.027,-.145,-.066,z+.01,z+t-.01,'paint',white)
            f.box(-a-.063,a+.063,-.16,-.06,z-.07,z-.012,'paint',white)
            for j in (1,2,3):
                q=z+t*j/4
                d=.024 if j==2 else .008
                f.box(-a+.01,a-.01,-.117,-.09,q-d,q+d,'paint',white)
            for u in (-a/3,a/3):
                f.box(u-.009,u+.009,-.105,-.087,z+.015,z+t-.015,'paint',white)
        h.add(f,(x,y,0),angle)

    for x in (-5.03,-1.72,6.39,10.05):
        for j in (-1,0,1):
            window(x+j*.82,-2.89,5.52,.67,1.31)
            if j or x in (-1.72,10.05):
                window(x+j*.82,-2.89,2.55,.67,1.34)
            else:
                block(x-.4,x+.4,-3.01,-2.87,1.51,3.95,'#702621','wood')
                window(x,-3.01,1.72,.58,2.01)
        for j in (-.48,.48):
            window(x+j,4.54,1.62,.81,1.54,pi)
            window(x+j,4.54,4.29,.81,1.36,pi)
    for x,y in ((-12.38,-4.22),(13.83,-2.89)):
        end,top,mid=(-14.02,6.53,.06) if x<0 else (15.49,5.19,.69)
        d=-1 if x<0 else 1
        block(end,end+d*.09,mid-.24,mid+.24,top-1.31,top-.58,white,'paint')
        if not lod:
            for j in range(8):
                z=top-1.23+j*.075
                block(end+d*.09,end+d*.116,mid-.19,mid+.19,z,z+.04,dark,'metal')
            for a in (x-1.51,x+1.51):
                block(a-.064,a+.064,y-.065,y+.052,1.17,top-abs(y-mid)*.75-.18,white,'paint')
        window(x,4.54,.79 if x>0 else 1.47,1.16,.87,pi)
    for x,d in ((-10.8,-pi/2),(12.29,pi/2)):
        for y in ((-1.98,2.4) if x<0 else (-1.32,2.4)):
            window(x,y,5.64,.94,1.38,d)
    def cap(x,a,c,e,z):
        g=Mesh()
        g.extrude([(-2.08,e),(0,z),(2.08,e)],-c,-a,'clapboard',blue)
        for w in (-2.24,2.24):
            g.extrude([(0,z+.14),(w,e+.01),(w,e-.13),(0,z)],-c-.12,-a+.18,'roof_asphalt',slate)
            g.extrude([(0,z+.1),(w,e-.04),(w,e-.19),(0,z-.05)],-a+.18,-a+.24,'paint',white)
        h.add(g,(x,0,0),-pi/2)
        block(x-.21,x+.21,a-.1,a,z-.79,z-.27,white,'paint')
        if not lod:
            for j in range(6):
                t=z-.74+j*.077
                block(x-.18,x+.18,a-.131,a-.09,t,t+.04,dark,'metal')
    # Patio enclosure, including the sloping barrier alongside each flight.
    def screen(x,end,y,z,t,joined=False,foot=None):
        for a,bottom in ((x,z),(end,t)):
            if joined and a==x:continue
            low=bottom if foot is None else foot
            block(a-.05,a+.05,y-.051,y+.051,low-.19,bottom+1.11,white,'paint')
        for dz in (.05,1.04):
            flat=foot is not None and dz<1
            h.tube((x,y,foot+dz if flat else z+dz),(end,y,foot+dz if flat else t+dz),.054,n=4 if lod else 6,slot='paint',color=white)
        if lod:return
        length=end-x
        # Clip diagonal battens between a level kick rail and a falling handrail.
        base=z if foot is None else foot
        low_slope=(t-z)/length if foot is None else 0
        high_slope=(t-z)/length
        for sign in (-1,1):
            for j in range(-20,45):
                intercept=base+.14*j
                left,right=0,length
                for slope,height,side in ((low_slope,base+.06,1),(high_slope,z+1.03,-1)):
                    rate=side*(sign-slope)
                    crossing=side*(height-intercept)/rate
                    if rate>0:left=max(left,crossing)
                    else:right=min(right,crossing)
                if right-left>.015:
                    h.tube((x+left,y,intercept+sign*left),(x+right,y,intercept+sign*right),
                           .023,n=4,slot='wood',color='#c3bca4')
    for x,floor,toe in ((-8.76,1.48,-.074),(2.4,1.29,-.28)):
        block(x-2.08,x+2.08,-5.28,-2.89,-.96,floor,stone,'concrete')
        block(x-2.08,x+2.08,-5.35,-2.89,floor,7.58)
        block(x-2.08,x+2.08,-2.86,4.54,6.36,7.58)
        cap(x,-5.35,4.54,7.58,9.09)
        for j in (-1,0,1):
            window(x+j*1.04,-5.35,6.39,.86,1.59 if not j else 1.05)
            window(x+j*1.01,4.54,4.35,.83,1.39,pi)
            window(x+j*1.01,4.54,1.51,.83,1.61,pi)
        block(x-2.06,x+2.06,-6.88,-5.28,-.94,floor,stone,'concrete')
        block(x-2.06,x+2.06,-6.88,-6.72,floor,3.08)
        block(x-2.06,x-.64,-6.88,-6.72,3.08,4.42)
        block(x-2.06,x-1.92,-6.72,-5.35,floor,4.41)
        block(x-2.11,x+2.11,-6.91,-5.33,4.42,4.59,white,'paint')
        cap(x,-6.88,-5.35,4.59,5.91)
        for a in (-2,.0,2):
            u=x+(a if a else -.64)
            block(u-.076,u+.076,-6.964,-6.69,floor+.01 if a else 3.06,4.455,white,'paint')
        block(x-.72,x+2.1,-6.98,-6.68,3.04,3.15,white,'paint')
        for u in (x-.12,x+1.29):
            block(u-.53,u+.53,-5.44,-5.34,floor+.01,floor+2.33,white,'paint')
            block(u-.44,u+.44,-5.46,-5.42,floor+.05,floor+2.25,'#662523','wood')
            if not lod:
                block(u-.36,u+.36,-5.49,-5.45,floor+.98,floor+2.05,dark,'glass')
                block(u+.34,u+.41,-5.56,-5.44,floor+.91,floor+1.02,'#b49757','metal')
        if not lod:
            block(x+.49,x+.66,-5.58,-5.34,3.12,3.51,'#f5daa0','lit_glass')
            h.tube((x-2.15,-6.82,-.79),(x-2.15,-6.82,4.56),.057,n=8,slot='metal',color=white)
            for a in (-1.59,-.38):
                u=x+a
                block(u-.44,u+.44,-7.85,-6.94,-.41,.95,'#555957','metal_panel')
                for j in range(10):
                    block(u-.41,u+.41,-7.89,-7.84,.018+j*.087,.053+j*.087,dark,'metal')
        start=x+2.06
        finish=start+2.63
        rise=(floor-toe)/10
        # Keep both toes on the surveyed line. Four rises to a level break,
        # then six rises to grade. The top step of each run is the landing.
        upper=start+.72
        lower=upper+.71
        landing=floor-4*rise
        for j in range(3):
            block(start+.24*j,start+.24*(j+1),-6.7,-5.28,-.74,floor-(j+1)*rise,stone,'concrete')
        block(upper,lower,-6.7,-5.28,-.74,landing,stone,'concrete')
        for j in range(5):
            block(lower+.24*j,lower+.24*(j+1),-6.7,-5.28,-.74,landing-(j+1)*rise,stone,'concrete')
        for side in (-6.78,-5.31):
            foot=toe if side<-6 else None
            screen(start,upper,side,floor,landing,foot=foot)
            screen(upper,lower,side,landing,landing,joined=True,foot=foot)
            screen(lower,finish,side,landing,toe+rise,joined=True,foot=foot)
        block(start,start+6.82,-5.28,-2.89,-.81,.87,stone,'concrete')
        screen(finish+.06,start+6.8,-5.22,.87,.87)
        for j in range(4):
            block(start+.93,start+2.38,-3.18-j*.29,-2.89-j*.29,.87,1.51-j*.16,stone,'concrete')
        if not lod:
            for dz in (.06,.95):
                h.tube((start+2.35,-3.08,1.51+dz),(start+2.35,-4.17,.87+dz),.038,n=6,slot='paint',color=white)
            for a,z in ((-3.08,1.51),(-4.17,.87)):
                block(start+2.3,start+2.4,a-.045,a+.045,.86,z+.97,white,'paint')
    for x,z in ((-10.03,10.62),(1.16,10.01)):
        block(x-.39,x+.39,-.72,.13,8.79,z)
        block(x-.45,x+.45,-.78,.19,z,z+.15,dark,'metal')
    m.add(h,yaw=pi/2+.06)
