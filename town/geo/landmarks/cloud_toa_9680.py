"""Prospect Queen Anne. Local front is east-southeast, record edge 11."""
from math import radians, cos, sin, pi
from mesh import Mesh

NAME = 'cloud_toa_9680'
IDS = ['toa-9680']
W = '#f0eee5'
Y = '#fff9ed'
R = '#79837e'
F = '#30403a'
G = '#29323a'


def build(b,lod,m,pieces):
    t = Mesh()
    B = t.box
    def roof(*p):
        t.poly(p,'roof_asphalt',R)
    def wall(a,c,y,v,top):
        B(a,c,y,v,-1.2,.83,'brick','#703d33',skip='u')
        B(a,c,y,v,.83,top,'clapboard',Y)
    wall(-6.85,6.52,-5.72,4.69,7.22)
    wall(-6.09,1.1,-7.57,-5.71,3.7)
    wall(1.11,6.51,-7.56,-5.7,7.21)
    wall(-7.79,-6.84,-1,4.45,7.19)
    wall(-1.76,4.77,4.68,9.34,3.83)
    wall(-3.07,-1.75,4.67,6.29,4.17)
    # Hipped cap with a short ridge parallel to the porch.
    a,c,d,e=(-7.18,-6.04,7.13),(6.91,-6.04,7.13),(6.91,5.04,7.13),(-7.18,5.04,7.13)
    u,v=(-1.96,-.48,11.99),(1.94,-.48,11.99)
    roof(a,c,v,u)
    roof(c,d,v)
    roof(d,e,u,v)
    roof(e,a,u)
    B(-6.98,6.73,-5.97,4.9,6.94,7.16,'paint',W)
    B(-3.68,-2.94,.13,.87,9.26,11.74,'brick','#904b39')
    B(-3.75,-2.87,.06,.94,11.7,11.91,'brick','#73382e')
    # South bay and shallow north attic cross roof.
    for x,end,mid,low,h,half in [(-8.11,-2,1.94,7.11,9.78,3.13),(6.87,2,1.96,7.19,9.74,2.96)]:
        cheek = x+.29 if x<0 else x-.34
        pts=[(cheek,mid-half,low),(cheek,mid+half,low),(cheek,mid,h)]
        t.poly(pts if x>0 else pts[::-1],'clapboard',Y)
        for side in (-1,1):
            y=mid+side*half
            p=[(x,y,low),(end,y,low),(end,mid,h),(x,mid,h)]
            roof(*(p if (end-x)*side<0 else p[::-1]))
            t.tube((x,y,low),(x,mid,h),.11,n=6,color=W)
    # Front gable, rear kitchen gable and shallow side lean-to.
    for x,y,end,half,base,peak in [(3.98,-7.94,-1,3.02,7.13,10.12),(1.45,9.62,4.2,3.58,3.69,6.95)]:
        face=y+.39 if y<0 else y-.27
        p=[(x-half,face,base),(x+half,face,base),(x,face,peak)]
        t.poly(p if y<0 else p[::-1],'clapboard',Y)
        for side in (-1,1):
            l=x+half*side
            p=[(l,y,base),(x,y,peak),(x,end,peak),(l,end,base)]
            roof(*(p if side*(end-y)<0 else p[::-1]))
            t.tube((l,y,base),(x,y,peak),.118,n=6,color=W)
        B(x-half,x+half,y-.035,y+.035,base-.2,base,'paint',W)
    # Box in the kitchen overhang under both rakes, including the rear corners.
    for x in (-2.13,5.03):
        B(x-.047,x+.047,4.62,9.64,3.53,3.71,'paint',W)
        inside = -1.68 if x<0 else 4.7
        B(x,inside,4.64,9.6,3.54,3.61,'paint',W)
        # Close the short vertical return from the soffit to the sloped deck.
        edge = -1.76 if x<0 else 4.77
        top = 3.69 + (3.58-abs(edge-1.45))*3.26/3.58
        B(edge-.012,edge+.012,4.65,9.345,3.59,top,"paint",W)
    B(-2.1,5.0,9.31,9.62,3.535,3.65,"paint",W)
    roof((-3.35,4.42,4.12),(-1.42,4.42,4.62),(-1.42,6.52,4.62),(-3.35,6.52,4.12))
    roof((-6.42,-7.91,3.6),(1.35,-7.91,3.6),(1.35,-5.58,4.67),(-6.42,-5.58,4.67))
    B(-6.44,1.36,-7.94,-7.85,3.45,3.63,'paint',W)

    def sash(o,x,y,z,w,h):
        a,c=x-w/2,x+w/2
        o.box(a,c,y-.065,y+.008,z+.012,z+h-.012,'glass',G)
        if lod:return
        for k in (a,c):
            o.box(k-.06,k+.06,y-.15,y-.02,z+.006,z+h-.006,'paint',W)
        for k in (z+.04,z+h-.04,z+h*.51):
            o.box(a+.06,c-.06,y-.14,y-.042,k-.04,k+.04,'paint',F)
        o.box(a-.12,c+.12,y-.21,y-.012,z-.11,z,'wood',W,skip='u')
        o.box(a-.11,c+.11,y-.18,y-.009,z+h,z+h+.1,'wood',W,skip='d')
        for k in (a+.13,c-.13):
            o.box(k-.012,k+.012,y-.106,y-.06,z+h*.56,z+h-.09,'wood',W)
        for k in (z+h-.18,z+h*.51+.15):
            o.box(a+.08,c-.08,y-.123,y-.11,k-.012,k+.012,'wood',W)

    for x in (-4.33,-3.29,-.38):
        sash(t,x,-5.72,4.78,.87,1.8)
    for x in (2.23,5.52):
        sash(t,x,-7.56,4.58,1.01,1.91)
    for x in (3.26,4.55):
        sash(t,x,-7.56,1.29,1.17,2.18)
    B(2.36,5.48,-7.94,-7.5,3.62,3.79,'wood',W)
    roof((2.27,-8.06,3.78),(5.58,-8.06,3.78),(5.58,-7.51,4.07),(2.27,-7.51,4.07))
    for x in (1.21,6.42):
        B(x-.078,x+.078,-7.68,-7.53,.8,7.09,'paint',W)
    for z in (1,4.21,6.49):
        B(1.1,6.52,-7.72,-7.55,z,z+.089,'paint',W)
    # Divided lunette and raking stick trim.
    def light(o,x,y,z,r):
        pts=[(x+r*cos(i*pi/16),y-.055,z+.82*r*sin(i*pi/16)) for i in range(17)]
        o.poly(pts,'glass',G)
        for a,c in zip(pts,pts[1:]):
            o.tube(a,c,.063,n=5,color=W,caps=False)
        o.box(x-r-.12,x+r+.12,y-.19,y-.03,z-.11,z,'wood',W)
        if lod:return
        for i in range(-4,5):
            dx=r*i/5
            o.box(x+dx-.022,x+dx+.022,y-.102,y-.06,z+.01,z+.82*(r*r-dx*dx)**.5,'paint',W)
        for i in range(1,4):
            h=.2*r*i
            w=(r*r-(h/.82)**2)**.5
            o.box(x-w,x+w,y-.13,y-.104,z+h-.018,z+h+.018,'paint',W)
    light(t,3.96,-7.55,7.62,1.03)
    for side in (-1,1):
        x=3.96+side*1.35
        B(x-.049,x+.049,-7.7,-7.54,7.24,8.66,'paint',W)
        if not lod:
            for i in range(6):
                t.tube((x,-7.68,7.37),(x+side*.72*cos(i*.27),-7.68,7.37+.72*sin(i*.27)),.028,n=5,color=W)
    for side in (-1,1):
        o=Mesh()
        if side<0:
            light(o,-1.94,0,7.57,.92)
        for x in (-3.35,1.58):
            for z in (1.46,4.75):
                sash(o,x*side,.94 if side<0 and x<0 else 0,z,1,1.69)
        t.add(o,(-7.79 if side<0 else 6.52,0,0),side*pi/2)
    # North cheek at 6.53, glass at 6.56, muntins extend to 6.64.
    t.poly([(6.56,.85,7.52),(6.56,3.06,7.52),(6.56,1.96,8.69)],"glass",G)
    if not lod:
        for j in range(-4,5):
            y=1.96+j*.233
            B(6.55,6.61,y-.021,y+.021,7.575,8.69-abs(j)*.245,"wood",W)
        for j in range(4):
            w=1.08-j*.24
            B(6.58,6.64,1.96-w,1.96+w,7.53+j*.254,7.57+j*.254,"paint",W)
    back=Mesh()
    for x in (-3.21,.5):
        sash(back,x,0,1.14,.94,1.66)
    sash(back,-1.45,0,4.24,.9,1.26)
    for x in (-4.91,2.87,5.3):
        sash(back,x,4.65,4.89,.92,1.61)
    sash(back,4.83,4.65,1.54,1.03,1.65)
    B(-3.12,-1.72,4.64,6.34,4.11,4.25,"wood",W)
    for x in (-6.75,6.39):
        B(x-.074,x+.074,4.64,4.8,.74,7.05,"paint",W)
    t.add(back,(0,9.34,0),pi)
    # Three enclosed porch bays, the right one contains the entrance.
    for x in (-5.54,-4.41,-3.22,-2.1):
        sash(t,x,-7.57,1.41,.9,1.78)
    for x in (-6.01,-3.87,-1.55,1):
        B(x-.083,x+.083,-7.82,-7.535,.84,3.53,'wood',W)
    B(-6.12,1.11,-7.77,-7.51,3.32,3.47,'wood',W)
    B(-6.13,-1.5,-7.81,-7.56,1.17,1.285,'wood',W)
    B(-.87,.34,-7.648,-7.54,.89,3.16,'wood',F)
    B(-.73,.2,-7.69,-7.63,1.32,2.98,'glass','#162328')
    for x in (-1.19,.67):
        sash(t,x,-7.57,1.41,.43,1.65)
    B(-.93,.41,-7.84,-7.56,.876,.909,'wood',W)
    # Five rises above the toe including the top landing.
    for i in range(5):
        B(-1.37,.89,-9.53+i*.295,-9.235+i*.295 if i<4 else -7.57,-.39+.013*i,.19+i*.173,'wood',F,skip='b' if i<4 else '')
    for x in (-1.31,.83):
        for y,z in ((-9.36,1.04),(-8.18,1.76)):
            B(x-.055,x+.055,y-.055,y+.055,-.28,z,'wood',F)
        t.tube((x,-9.43,1.05),(x,-8.16,1.81),.056,n=8,color=F)
        t.tube((x,-8.16,1.81),(x,-7.63,1.81),.056,n=8,color=F)
    if not lod:
        B(.16,.27,-7.774,-7.65,1.65,1.94,"metal","#9d8559")
        t.tube((.22,-7.76,1.8),(.22,-7.86,1.8),.043,slot="metal",color="#ad985f")
        for x in (-4.91,-2.71,-.24):
            for k in range(9):
                a=k*pi/8
                t.tube((x,-7.79,3.25),(x+.94*cos(a),-7.79,3.25+.214*sin(a)),.019,n=5,color=W)
        for x in (-5.78,-4.78,-3.48,-2.48):
            B(x,x+.79,-7.62,-7.56,.12,.74,"wood",F)
            for j in range(6):
                B(x,x+.79,-7.695,-7.62,.15+j*.104,.19+j*.104,"wood","#47564a")
        for x in (2.56,5.28):
            t.tube((x,-7.68,3.29),(x,-7.98,3.68),.061,n=6,color=W)
    m.add(t,yaw=radians(103.3))
