"""East Street dormer house. East from archival photograph, other openings inferred."""
import math
from mesh import Mesh

NAME = 'east_twin_dormers'
IDS = ['ma-110812_899801']


def build(b, lod, m, pieces):
    a = Mesh()
    trim = ('paint', '#f4f1e8')
    wall = ('clapboard', '#ebeae5')
    roof = ('roof_asphalt', '#ac9080')
    red = ('wood', '#c59486')
    stone = ('concrete', '#918b81')
    glass = ('glass', '#394951')
    # Local x runs north along edge 6. Negative y faces East Street.
    for l,r,f,d,h in [(-6.72,6.13,-6.52,-.96,3.02),
                      (-4.12,6.13,-.96,2.11,3.02),
                      (-4.12,3.69,2.11,8.27,2.69)]:
        a.box(l,r,f,d,-.64,.46,*stone)
        a.box(l,r,f,d,.46,h,*wall)
        a.box(l-.025,r+.025,f-.025,d+.025,.42,.51,*trim)
        for x in (l,r-.13):
            a.box(x-.036,x+.16,f-.042,f+.11,.51,h-.04,*trim)
            a.box(x-.043,x+.17,d-.11,d+.047,.515,h-.065,*trim)
    a.extrude([(-6.52,3),(-1.89,6.59),(2.11,3.21),(2.11,3)],-4.12,6.13,*wall)
    a.box(-5.12,-4.12,-.96,-.925,3,5.78,*wall)
    a.extrude([(-6.52,3),(-1.89,6.59),(-.96,5.8),(-.96,3)],-5.12,-4.12,*wall)
    a.extrude([(-6.52,3),(-3.72,5.08),(-.96,3)],-6.72,-5.12,*wall)

    def plane(obj,l,r,y,z,v,w,mat):
        obj.extrude([(y,z),(v,w),(v,w-.13),(y,z-.13)],l,r,*mat)
        for x in (l,r-.075):
            obj.extrude([(y+.005*(v-y),z-.02),(v-.005*(v-y),w-.02),(v-.005*(v-y),w-.2),(y+.005*(v-y),z-.2)],x-.013,x+.089,*trim)
        obj.box(l+.03,r-.03,y-.052,y+.064,z-.24,z-.054,*trim)
    plane(a,-5.17,6.38,-6.78,2.98,-1.89,6.77,roof)
    plane(a,-4.31,6.38,2.45,3.03,-1.89,6.77,roof)
    plane(a,-5.17,-4.31,-.92,5.94,-1.89,6.77,roof)
    plane(a,-6.92,-5.16,-6.78,2.98,-3.72,5.34,roof)
    plane(a,-6.92,-5.16,-.8,2.95,-3.72,5.34,roof)
    a.box(-5.25,-5.09,-6.844,-6.69,2.746,2.92,*trim)
    a.box(-5.14,6.34,-1.99,-1.79,6.71,6.81,*roof)

    def cross(c,f,d,w,h,peak,mat):
        # Cross-gables run toward the rear. Each cheek dies into the parent roof.
        g=Mesh()
        g.extrude([(-w,h-.18),(0,peak-.13),(w,h-.18)],f,d,*wall)
        for sign in (-1,1):
            plane(g,f-.16,d,sign*(w+.12),h-.09,0,peak,mat)
        a.add(g,at=(c,0,0),yaw=math.pi/2)
    # Keep the measured west ridge off centre. Rotated profile coordinates
    # increase southward, so the north wall has the longer run.
    rear = Mesh()
    ridge = -.39
    north, south = ridge-3.69, ridge+4.12
    rear.extrude([(north,2.69),(0,5.19),(south,2.69)],.12,8.27,*wall)
    for run in (north,south):
        # The underside at the wall meets the gable at 2.69.
        edge = run + math.copysign(.22,run)
        eave = 5.32 - 2.5*edge/run
        plane(rear,.05,8.47,edge,eave,0,5.32,('roof_asphalt','#88817c'))
        # Return the fascia around the projecting end of each rake.
        rear.box(8.42,8.49,edge-.058,edge+.069,eave-.245,eave-.04,*trim)
    rear.extrude([(-.086,5.064),(0,5.025),(.086,5.064),
                  (.086,5.24),(0,5.306),(-.086,5.24)],8.368,8.498,*trim)
    a.add(rear,at=(ridge,0,0),yaw=math.pi/2)

    def sash(obj,x,y,z,w,h,shutter=False, pair=False):
        def panel(l,r,f,d,b,t,mat):
            obj.box(x+l,x+r,y-f,y-d,z+b,z+t,*mat)
        centres = (-.425,.425) if pair else (0,)
        q = w/2 + centres[-1]
        panel(-q-.08,q+.08,.055,-.01,-.07,h+.08,trim)
        for centre in centres:
            left,right = centre-w/2,centre+w/2
            panel(left,right,.067,.05,0,h,glass)
            panel(left+.006,right-.006,.084,.063,h*.49,h*.513,trim)
        panel(-q-.12,q+.12,.16,.02,-.09,-.025,trim)
        for sign in (-1,1):
            if shutter:
                k=sign*(q+.24)
                panel(k-.146,k+.146,.092,0,-.02,h+.04,red)
                if not lod:
                    for j in range(17):
                        t=.04+j*(h-.08)/17
                        panel(k-.122,k+.122,.114,.09,t,t+.03,('wood','#dfa99a'))
            if not lod:
                panel(sign*q-.025,sign*q+.025,.118,.057,-.015,h+.019,trim)
        if not lod:
            panel(-q-.115,q+.115,.14,.03,h+.06,h+.12,trim)

    sash(a,-1.55,-6.52,1.23,.76,1.26,True,pair=True)
    for x in (-5.0,4.28):
        sash(a,x,-6.52,1.23,.77,1.26,True)
    for x in (-2.02,3.15):
        cross(x,-5.24,-2.77,.71,5.63,6.11,roof)
        a.box(x-.71,x+.71,-5.24,-3.42,3.94,5.49,*wall)
        sash(a,x,-5.24,4.12,.71,1.2)
    # Narrow glazed storm door, side lamp and four rises including threshold.
    x=1.03
    a.box(x-.62,x+.62,-6.62,-6.51,.436,2.68,*trim)
    a.box(x-.5,x+.5,-6.65,-6.6,.45,2.56,*red)
    a.box(x-.39,x+.39,-6.67,-6.64,1.29,2.46,*glass)
    for j in (-.21,.21):
        a.box(x+j-.16,x+j+.16,-6.69,-6.65,.6,1.18,'wood','#a05f4c')
    a.box(x-.49,x+.49,-6.71,-6.66,1.26,1.32,*trim)
    a.box(x-.43,x-.38,-6.77,-6.67,1.33,1.54,'metal','#bd9855')
    for side in (-1,1):
        centre = x + side*.78
        a.box(centre-.145,centre+.145,-6.626,-6.514,.48,2.59,*red)
    a.box(-.215,-.045,-6.76,-6.508,1.94,2.24,'metal','#403834')
    a.box(-.195,-.065,-6.78,-6.75,1.98,2.19,'lit_glass','#eed9ac')
    for j in range(4):
        y=-7.38-.3*j
        z=.45-.17*j
        a.box(.22,1.84,y,-6.5 if not j else y+.3,-.45,z-.05,*stone)
        a.box(.19,1.87,y-.025,(-6.5 if not j else y+.296),z-.05,z,'stone','#b3a99b')
    # Unseen rear and end elevations.
    for angle,at,bays in [(math.pi,(-.3,8.27,0),[-2.13,1.9]),
                          (math.pi/2,(6.13,-2.1,0),[-2.65,2.36]),
                          (-math.pi/2,(-6.72,-3.72,0),[-.94,.94]),
                          (-math.pi/2,(-4.12,5,0),[-1.42,1.49]),
                          (math.pi/2,(3.69,5,0),[0])]:
        end=Mesh()
        for k in bays:
            sash(end,k,0,.99,.83,1.24)
        if at[0]==6.13:
            sash(end,0,0,3.66,.82,1.1)
        if angle==math.pi:
            sash(end,0,0,3,.62,.74)
        a.add(end,at=at,yaw=angle)
    m.add(a,yaw=math.pi/2+.0575)
