"""East garden front and low pool wing."""
from mesh import Mesh
from math import radians,pi
NAME='cloud_toa_9679'
IDS=['toa-9679']

def build(b,lod,m,pieces):
    t=Mesh()
    B=t.box
    white='#eeebe3'
    grey='#c1bfbd'
    dark='#656368'
    stone='#76635b'
    def trim(x,X,y,Y,z,Z,c=white):
        B(x,X,y,Y,z,Z,'paint',c)
    for x,X,y,Y,h in [(-8.27,7.45,-7.34,2.92,7.45),(-4.56,6.65,2.92,8.5,4.86)]:
        B(x,X,y,Y,-2.85,.58,'stone',stone)
        B(x,X,y,Y,.58,h-.24,'clapboard' if y<0 else 'stucco',grey)
        trim(x-.07,X+.07,y-.07,Y+.07,h-.24,h)
    # Four hip faces and the nearly level crown.
    lower=[(-8.68,-7.85,7.54),(7.86,-7.85,7.54),(7.86,3.04,7.54),(-8.68,3.04,7.54)]
    upper=[(-3,-2.85,10.34),(2.18,-2.85,10.34),(2.18,-1.52,10.34),(-3,-1.52,10.34)]
    trim(-8.68,7.86,-7.85,3.04,7.45,7.54)
    for j in range(4):
        t.poly([lower[j-1],lower[j],upper[j],upper[j-1]],'roof_asphalt',dark)
    t.poly(upper,'roof_asphalt',dark)
    # Long shallow rear dormer and perimeter coping.
    B(-3.95,2.18,-2.2,2.03,7.55,9.88,"clapboard",grey)
    t.extrude([(-2.24,10.27),(2.12,9.82),(2.12,9.97),(-2.24,10.39)],-4.05,2.28,"roof_asphalt",dark)
    B(-4.61,6.68,7.36,7.78,5.02,5.98,"stucco",grey)
    B(6.12,6.55,3,7.36,5.02,5.98,"stucco",grey)
    B(-6.91,-6.15,-3.2,-2.35,8,10.83,"brick",stone)
    B(-4.7,6.8,2.92,8.65,4.85,5.03,'roof_membrane','#c8c3b5')
    B(.3,1.68,4.1,5.36,5,5.55,'metal','#aca897')
    B(.21,1.78,4,5.46,5.54,5.67,'glass','#687478')
    def sash(x,y,z,w=1.16,h=1.55,a=0,shutters=False):
        q=Mesh()
        def strip(l,r,d,u,v,c=white,mat='paint'):
            q.box(l,r,-d,.01,u,v,mat,c,skip="b")
        r=w/2
        strip(-r+.045,r-.045,.066,0,h,'#303944','glass')
        for k in [-r,r]:
            strip(k-.058,k+.058,.14,-.015,h+.015)
            if shutters:
                s=k*1.39
                strip(s-.16,s+.16,.09,-.02,h+.04,'#676370')
                if not lod:
                    for j in range(15):
                        strip(s-.15,s+.15,.116,.055+j*.102,.084+j*.102,'#77747c')
        if not lod: strip(-r-.1,r+.1,.19,-.09,-.015)
        if not lod: strip(-r-.09,r+.09,.15,h+.015,h+.10)
        if not lod:
            for f in [.25,.5,.75]:
                strip(-r+.05,r-.05,.098,h*f-.019,h*f+.019)
            for j in [-1,1]:
                strip(j*w/6-.016,j*w/6+.016,.105,.01,h-.01)
        t.add(q,(x,y,z),a)
    for x in [-2.92,-.95,1.02]:
        sash(x,2.03,8.57,1.25,.85,pi)
    for x in [-5.46,4.64]:
        sash(x,-7.34,4.91,1.25,1.73,shutters=True)
        for k in [-1,0,1]:
            sash(x+k*.94,-7.34,1.98,.8 if not k else .73,1.45)
    for x in [-2.14,1.32]:
        sash(x,-7.34,4.98,.88,1.44)
        sash(x,-7.34,2,.43,1.47)
    sash(-.41,-7.34,4.25,1.27,2.26)
    for side,angle in [(-8.27,-pi/2),(7.45,pi/2)]:
        for y in [-5.22,-2.1,1]:
            for z in [1.87,4.96]:
                sash(side,y,z,1.05,1.51,angle)
    for x in [-6.51,-3.49,-.52,2.54,5.44]:
        sash(x,2.92,5.38,1.12,1.24,pi)
        sash(x,8.5 if x>-4.56 else 2.92,1.68,1.56,1.86,pi)
    for x,a in [(-4.56,-pi/2),(6.65,pi/2)]:
        for y in [4.32,7.05]:
            sash(x,y,1.58,1.6,1.81,a)
    # Raised entrance, two clear stair widths between the piers.
    trim(-1.12,.3,-7.48,-7.33,.7,3.66,'#88868a')
    trim(-1,.18,-7.53,-7.45,.74,3.52)
    for z in [1.02,1.99,2.88]:
        trim(-.86,.04,-7.56,-7.52,z,z+.53,'#d1ced0')
    B(-.015,.057,-7.63,-7.55,1.76,1.92,'metal','#564538')
    for x in [-1.37,.55]:
        trim(x-.12,x+.12,-8.82,-8.56,.7,3.99)
        trim(x-.2,x+.2,-8.9,-8.49,3.71,4)
        B(x-.08,x+.08,-7.56,-7.31,2.7,3,'lit_glass','#f2d897')
    B(-2.47,1.65,-9.33,-7.31,-.4,.74,'stone',stone)
    for i in range(2):
        B(-1.52,.7,-9.99+i*.33,-9.66+i*.33,-.35,.38+.18*i,'stone',stone)
    trim(-2.76,1.94,-9.08,-7.31,3.93,4.17)
    for z in [4.17,4.88]:
        trim(-2.7,1.88,-9.05,-8.93,z,z+.075)
        for x in [-2.67,1.85]:
            trim(x-.04,x+.04,-8.93,-7.33,z,z+.075)
    for j in range(9):
        x=-2.67+j*.565
        trim(x-.036,x+.036,-9.03,-8.95,4.245,4.88)
        if j<8 and not lod:
            for z,Z in [(4.22,4.9),(4.9,4.22)]:
                t.tube((x,-9,z),(x+.565,-9,Z),.028,n=5,color=white)
    if not lod:
        trim(-8.3,7.48,-7.42,-7.33,4.02,4.11,'#68626a')
        for j in range(24):
            x=-8.2+j*.68
            trim(x,x+.095,-7.8,-7.31,7.17,7.45)
    m.add(t,yaw=radians(102.67))
