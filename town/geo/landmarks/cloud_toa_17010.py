"""White stepped gable beside north drive. Winter photo establishes shutters,
red entrance and two porch levels. Bay, garden windows and rear trim inferred."""
from mesh import Mesh
from math import atan2, pi

NAME = 'orchard_double_gallery'
IDS = ['toa-17010']


def build(b,lod,m,pieces):
    q=Mesh()
    B=q.box
    trim='#f4f2e8'
    siding='#edede5'
    charcoal='#474b49'
    def white(x,X,y,Y,z,Z):
        B(x,X,y,Y,z,Z,'paint',trim)

    # Main front gable and cross ridge. The lower rear wing steps back on
    # both sides and carries a low extension at the garden end.
    for x,X,y,Y,h in [(-6.29,2.04,-9,-3.59,8.14),(-5.8,6.48,-3.59,3.89,8.29),
                      (-5.76,3.87,3.89,8.93,5.53),(-5.78,3.89,8.93,11.12,4.71)]:
        B(x,X,y,Y,-1.41,1.06,'brick','#76504a')
        B(x,X,y,Y,1.06,h,'clapboard',siding)
    def pitch(l,r,f,k,h,x,H):
        a=Mesh()
        a.extrude([(l,h),(r,h),(x,H-.18)],0,k-f,'wall_shingle',siding)
        for u in (l-.34,r+.34):
            a.extrude([(u,h-.24),(x,H),(x,H-.17),(u,h-.41)],-.42,k-f+.42,'roof_asphalt',charcoal)
            for d in ((-.53,) if f>0 else (k-f+.425,)):
                a.extrude([(u,h-.25),(x,H-.014),(x,H-.26),(u,h-.49)],d,d+.103,'wood',trim)
        q.add(a,(0,k,0),-pi/2)
    pitch(-6.29,2.04,-9,-2.1,8.14,-1.84,12.03)
    pitch(-5.76,3.01,2.39,8.87,5.53,-1.95,9.62)
    q.extrude([(8.88,5.81),(11.44,4.85),(11.44,4.68),(8.88,4.68)],-6.02,4.08,'roof_asphalt',charcoal)
    # Hip descending toward the north drive.
    q.extrude([(-3.59,8.27),(3.89,8.27),(3.89,8.54),(-3.59,8.54)],-5.79,1.72,'wall_shingle',siding)
    # Projecting three-sided bay beneath a smaller hip.
    bay=[(6.47,-2.1),(8,-.8),(8,2.5),(6.47,3.89)]
    for i in range(3):
        a,c=bay[i:i+2]
        q.poly([(*a,-.72),(*c,-.72),(*c,8.52),(*a,8.52)],'clapboard',siding)
    # Offset hip over the south projection. The front plane continues the
    # pitch of the upper porch, then turns along the short garden ridge.
    def field(*corners):
        q.poly(corners,'roof_asphalt',charcoal)
    a,c=(1.64,-1.63,12.31),(6.86,-7.5,8.36)
    d=(6.86,4.33,8.36)
    ridge=(2.63,3.43,11.77)
    left=(-1.72,-1.55,12.07)
    north=(-6.21,4.42,8.37)
    drive=(-6.21,-5.47,8.37)
    field(drive,left,north)
    field(drive,(-1.76,-7.5,8.36),left)
    field((-1.76,-7.5,8.36),c,a,left)
    field(left,a,(1.81,4.42,8.37),north)
    field((1.81,4.42,8.37),a,ridge)

    field(c,d,ridge)
    field(c,ridge,a)
    field(d,(.74,4.47,8.36),ridge)
    field((.74,4.47,8.36),(.74,-1.63,11.98),ridge)
    field((.74,-1.63,11.98),a,ridge)
    # Eave returns and soffits tie the hips to the rectangular wall plates.
    white(-6.21,6.86,-3.64,4.42,8.18,8.355)
    white(1.96,6.85,-7.49,-3.61,8.15,8.34)
    B(2.045,6.47,-7.03,-3.57,7.92,8.21,'clapboard',siding)
    white(6.44,8.31,-2.42,4.21,8.26,8.34)
    nose=(8.31,1,8.63)
    valley=(4.43,1,10.78)
    field((4.43,-2.42,8.34),(8.31,-2.42,8.34),nose,valley)
    field(valley,nose,(8.31,4.21,8.34),(4.43,4.21,8.34))
    for f,k in ((-2.42,1),(1,4.21)):
        q.poly([(8.31,f,8.34),(8.31,k,8.34),nose],'wood',trim)
    # Fascia under the exposed side of the garden extension.
    B(3.02,4.02,3.88,9.18,5.42,5.61,'roof_asphalt',charcoal)
    if not lod:
        for x,y in [(3.87,6.45),(6.48,-2.92)]:
            B(x,x+.052,y-.55,y+.55,1.76,3.67,'glass','#333d41')
            for t in (1.66,2.64,3.67):
                white(x+.006,x+.15,y-.65,y+.65,t,t+.09)
            for u in (y-.58,y+.58):
                white(x+.01,x+.13,u-.042,u+.042,1.75,3.67)
    B(.44,1.91,-2.23,-.62,10.85,12.52,'brick','#85504a')
    B(.38,1.97,-2.3,-.56,12.52,12.72,'stone','#7c7167')
    # White belt course and timber king post against the little pediment.
    white(-6.31,2.06,-9.16,-8.98,7.88,8.03)
    white(-.27,-.15,-10.735,-10.65,4.53,5.35)
    for x in (-.87,.45):
        q.tube((-.21,-10.69,4.57),(x,-10.69,4.86),.044,color=trim)
    # Stacked galleries: lower roof pitches toward the walk and upper
    # porch sits back, leaving the left shuttered bay unobstructed.
    B(-1.91,5.61,-10.4,-6.94,.77,1.07,'wood','#786858')
    B(2.04,6.5,-6.99,-3.59,.71,1.05,'brick','#6d4d45')
    B(2.04,6.49,-7.04,-3.59,1.05,7.93,'clapboard',siding)
    q.extrude([(-10.67,4.47),(-6.98,5.1),(-6.98,4.92),(-10.67,4.29)],-2.08,5.88,'roof_asphalt',charcoal)
    white(-2.09,1.53,-10.72,-10.62,4.21,4.32)
    white(1.53,5.89,-10.72,-10.62,4.21,4.46)
    white(-1.98,5.71,-10.39,-10.02,4.06,4.38)
    pitch(-1.72,1.17,-10.67,-8.88,4.54,-.21,5.69)
    white(-1.59,1.03,-10.71,-10.34,4.27,4.55)
    B(2.03,6.52,-8.62,-6.99,4.68,4.91,'wood','#837768')
    q.extrude([(-8.93,7.66),(-5.4,9.81),(-5.4,9.63),(-8.93,7.43)],1.79,6.74,'roof_asphalt',charcoal)
    white(1.84,6.68,-8.78,-8.43,7.32,7.69)
    for x in (-1.68,1.13,3.41,5.41):
        white(x-.128,x+.128,-10.36,-10.1,-.56,4.13)
        white(x-.19,x+.19,-10.43,-10.03,3.91,4.07)
    for x in (2.19,4.29,6.31):
        white(x-.09,x+.09,-8.62,-8.42,4.9,7.37)
    for l,r,y,z in [(1.22,5.32,-10.23,1.11),(2.24,6.24,-8.51,4.9)]:
        for h in (.08,.71,1):
            white(l,r,y-.08,y+.08,z+h,z+h+.074)
        if not lod:
            for j in range(21):
                x=l+.11+j*.19
                white(x,x+.056,y-.04,y+.04,z+.14,z+1.01)
    # Open side balcony along the driveway.
    for z in (1,4.72):
        white(-7.31,-6.22,-7.79,-3.98,z-.21,z)
    for y in (-7.6,-4.17):
        white(-7.24,-7.05,y-.1,y+.1,-.37,7.48)
    white(-7.35,-7.08,-7.76,-3.99,7.31,7.54)
    B(-7.46,-6.21,-7.92,-3.88,7.5,7.65,'roof_asphalt',charcoal)
    for z in (4.82,5.64):
        white(-7.23,-7.07,-7.55,-4.25,z,z+.08)
    if not lod:
        for i in range(16):
            y=-7.43+i*.198
            white(-7.18,-7.12,y,y+.054,4.89,5.64)
    def sash(x,y,z,w,h,d,sh):
        l,r=x-w/2,x+w/2
        B(l,r,y,y+d*.053,z,z+h,'glass','#303838')
        for u in (l,r):
            white(u-.059,u+.059,y+.014*d,y+.151*d,z,z+h)
            if sh:
                a=u+(-.31 if u<x else .31)
                B(a-.225,a+.225,y+.02*d,y+.098*d,z-.04,z+h+.04,'wood','#28302c')
        for t in (z-.09,z+h):
            white(l-.094,r+.094,y,y+.18*d,t,t+.09)
        if not lod:
            white(l,r,y+.06*d,y+.106*d,z+h*.48,z+h*.48+.059)
            for j in (1,2,3):
                a=l+w*j/4
                white(a-.015,a+.015,y+.063*d,y+.081*d,z+h*.51,z+h)
    for x in (-3.67,-.19):
        sash(x,-9,5.55,1.45,1.94,-1,True)
    sash(-3.67,-9,1.86,1.46,2.08,-1,True)
    for x in (-2.93,-1.84,-.75):
        sash(x,-9,8.56,.89,1.31,-1,False)
    for x in (3.24,5.21):
        for z in (1.78,5.33):
            sash(x,-7.04,z,1.14,1.76,-1,False)
    for x in (-4.41,-1.7,1.87):
        sash(x,11.12,1.72,1.2,1.69,1,False)
    for x,y in [(8,.88),(-5.8,.87),(-6.29,-5.69)]:
        for z in (1.91,5.29):
            B(x-.052,x+.052,y-.71,y+.71,z,z+1.86,'glass','#35414a')
            if not lod:
                for u in (y-.72,y+.72):
                    white(x-.11,x+.11,u-.05,u+.05,z-.08,z+1.94)
                for t in (z-.08,z+.86,z+1.86):
                    white(x-.14,x+.14,y-.68,y+.68,t,t+.08)
    white(5.34,5.49,-10.21,-7.01,1.19,1.28)
    white(5.34,5.49,-10.21,-7.01,2.11,2.2)
    if not lod:
        for j in range(15):
            y=-10.01+j*.192
            white(5.39,5.445,y,y+.055,1.27,2.11)
    B(-.93,.42,-9.11,-8.98,1.07,3.8,'wood','#832533')
    for x in (-.97,.46):
        white(x-.083,x+.083,-9.25,-8.99,1.06,3.84)
    white(-1.1,.58,-9.28,-8.99,3.84,3.99)
    if not lod:
        for x in (-.73,-.17):
            for z in (1.29,2.48):
                B(x,x+.43,-9.149,-9.1,z,z+.96,'paint','#9c3340')
        B(.19,.37,-9.25,-9.11,2.21,2.26,'metal','#b79a63')
    # Spread the toe crossfall over seven risers below the level threshold.
    stair=Mesh()
    for i in range(7):
        u=10.4+i*.32
        low=1.07-(i+1)*.158
        high=1.07-(i+1)*.174
        stair.extrude([(-1.52,-.66),(.99,-.66),(.99,high),(-1.52,low)],
                      u,u+.32,'stone','#978e83')
    q.add(stair,yaw=-pi/2)
    for x in (-1.57,1.04):
        white(x-.069,x+.069,-12.64,-12.5,-.52,1.01)
        q.tube((x,-12.58,.88),(x,-10.22,2.08),.057,color=trim)
    a,c=b['ring'][9:11]
    m.add(q,yaw=atan2(c[1]-a[1],c[0]-a[0]))
