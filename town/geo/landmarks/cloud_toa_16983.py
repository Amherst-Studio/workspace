"""White house at bend. Gable, porch and shutter pattern from lawn view.
Cross wings from lidar. Unseen windows and undercroft inferred."""
from mesh import Mesh
from math import atan2, pi

NAME = 'bend_sunburst'
IDS = ['toa-16983']


def build(b, lod, m, pieces):
    q = Mesh()
    B = q.box
    white, wall, slate = '#e0dedf', '#ffffff', '#615e48'
    def bead(a,c,y,Y,z,Z):
        B(a,c,y,Y,z,Z,'paint',white)

    # Ridge parallel to the long axis, with unequal returns at the crossing.
    B(-5.95,6.15,-6.58,9.19,-.92,.87,'block','#827971')
    B(-5.95,6.15,-6.58,9.19,.87,7.98,'clapboard',wall)
    def gable(x,y,Y,left,right,h,H,finish):
        t=Mesh()
        t.extrude([(left,h),(right,h),(0,H-.14)],0,Y-y,'wall_shingle',wall)
        for end in (left-.36,right+.36):
            t.extrude([(end,h-.26),(0,H),(0,H-.16),(end,h-.42)],-.38,Y-y+.38,'roof_asphalt',finish)
            for u in (-.43,Y-y+.34):
                t.extrude([(end*1.009,h-.27),(.015 if end<0 else -.015,H-.01),(.015 if end<0 else -.015,H-.24),(end*1.009,h-.5)],u,u+.09,'paint',white)
        q.add(t,(x,Y,0),-pi/2)

    gable(.24,-7.04,9.19,-6.19,5.91,7.98,12.52,slate)
    for l,r,h,H in [(-7.4,-2.9,7.48,10.13),(3.31,7.9,7.51,10.36)]:
        B(l,r,-2.96,3.01,-.78,h,'clapboard',wall)
        q.extrude([(-2.96,h),(3.01,h),(.22,H-.18)],l,r,'wall_shingle',wall)
        for y in (-3.31,3.38):
            q.extrude([(y,h-.23),(.22,H),(.22,H-.2),(y,h-.43)],l-.29,r+.29,'roof_asphalt',slate)
    # Shallow side galleries, folding down toward the lawn.
    for l,r,f,k,z in [(-7.37,-5.93,-6.59,5.78,3.94),(6.1,7.86,2.99,4.29,3.61)]:
        B(l+.012,r-.012,f,k,-.63,z,'clapboard',wall)
        t=Mesh()
        a,c=(z,5.23) if l<0 else (5.14,z)
        t.extrude([(l,a),(r,c),(r,c-.18),(l,a-.18)],0,k-f,'roof_asphalt',slate)
        # Vertical closures under the sloping returns.
        t.extrude([(l+.018,z-.15),(r-.018,z-.15),(r-.018,c-.09),
                   (l+.018,a-.09)],.013,k-f-.013,'clapboard',wall)
        q.add(t,(0,k,0),-pi/2)
    bead(-5.98,6.18,-6.77,-6.56,7.45,7.61)
    def light(x,y,z,w,side,shutter):
        a,c=x-w/2,x+w/2
        B(a,c,y,y+side*.036,z,z+1.78,'glass','#273238')
        for u in (a,c):
            bead(u-.05,u+.05,y+.01*side,y+.133*side,z,z+1.78)
            if shutter:
                v=u+(-.28 if u<x else .28)
                B(v-.21,v+.21,y+.02*side,y+.09*side,z-.04,z+1.83,'wood','#343735')
        for h in (z-.085,z+1.78):
            bead(a-.1,c+.1,y,y+side*.18,h,h+.085)
        if not lod:
            bead(a,c,y+.04*side,y+.07*side,z+.82,z+.88)
            for u in (x-w*.17,x+w*.17):
                bead(u-.013,u+.013,y+.038*side,y+.06*side,z+.88,z+1.78)
            bead(a,c,y+.062*side,y+.073*side,z+1.31,z+1.34)
    for x in (-2.55,3.31):
        light(x,-6.58,5.57,1.14,-1,True)
    for x in (-2.61,4.67):
        light(x,-6.58,1.69,1.12,-1,True)
    for x in (-3,0,3.65):
        for z in (1.57,5.07):
            light(x,9.19,z,1.17,1,False)
    for x in (-.66,.59,1.84):
        light(x,-7.04,8.62,.98,-1,False)
    bead(-1.62,2.8,-7.4,-6.55,8.32,8.51)
    if not lod:
        for x in (-1.24,.02,1.21,2.49):
            bead(x-.075,x+.075,-7.32,-6.56,8.02,8.32)
        for i in range(-8,9):
            q.tube((.59,-7.058,10.57),(.59+i*.195,-7.058,11.86-abs(i)*.15),.027,color=white)
        for x in (-7.4,7.9):
            for y in (-1.35,1.42):
                for z in (1.61,5.13):
                    B(x-.046,x+.046,y-.56,y+.56,z,z+1.63,'glass','#333939')
                    for u in (y-.59,y+.59):
                        bead(x-.083,x+.083,u-.052,u+.052,z-.07,z+1.69)
                    for h in (z-.05,z+.81,z+1.63):
                        bead(x-.086,x+.086,y-.53,y+.53,h,h+.054)
    q.extrude([(-6.72,3.86),(-6.43,3.86),(-6.43,4.03),(-6.72,4.03)],-7.35,-4.55,'paint',white)
    # Return beneath the shed at the left side of the porch.
    bead(-7.38,-4.46,-6.76,-6.58,3.73,3.94)
    bead(5.86,6.09,-8.61,-8.38,-.4,4.41)
    bead(4.36,6.11,-8.71,-8.57,.99,1.09)
    bead(4.36,6.11,-8.71,-8.57,1.79,1.88)
    # Porch, entrance pediment and off-centre flight.
    B(-5.52,-4.5,-7.42,-6.53,.64,.87,'wood','#aa9b89')
    bead(-4.62,-4.38,-7.39,-7.15,-.46,5.02)
    B(-4.5,4.5,-9.5,-6.58,.63,.88,'wood','#aa9b89')
    B(4.5,6.17,-8.7,-6.58,.65,.87,'wood','#a99986')
    q.extrude([(-9.86,3.94),(-6.53,5.43),(-6.53,5.24),(-9.86,3.75)],-4.78,6.23,'roof_asphalt',slate)
    bead(-4.79,6.24,-9.91,-9.8,3.69,3.91)
    def header(l,r,f,k,base):
        def top(y):
            return 3.94 + (y+9.86)*1.49/3.33 - .055
        q.extrude([(f,base),(k,base),(k,top(k)),(f,top(f))],l,r,'paint',white)
    header(-4.59,4.59,-9.57,-9.14,3.67)
    header(.46,3.72,-9.85,-9.48,3.81)
    header(4.23,6.1,-8.67,-8.28,4.09)
    header(4.24,4.48,-9.36,-8.48,3.62)
    bead(.48,3.7,-9.81,-9.46,3.9,4.06)
    gable(2.09,-9.85,-7.26,-1.64,1.64,4.04,5.23,slate)
    B(.95,2.21,-6.64,-6.55,.88,3.24,'wood','#483733')
    for x in (.91,2.25):
        bead(x-.065,x+.065,-6.78,-6.58,.89,3.32)
    bead(.8,2.36,-6.81,-6.56,3.32,3.44)
    B(1.13,2.01,-6.66,-6.64,1.96,3.07,'glass','#222c30')
    B(1.97,2.11,-6.75,-6.64,1.85,1.9,'metal','#bb9c54')
    for x in (-4.34,-1.71,.77,3.41,4.37):
        bead(x-.13,x+.13,-9.48,-9.22,-.32,3.68)
        bead(x-.19,x+.19,-9.54,-9.16,3.54,3.705)
    for z in (.99,1.79):
        bead(4.31,4.42,-9.24,-8.62,z+.01,z+.083)
        bead(-4.42,-4.29,-9.26,-6.56,z+.01,z+.083)
    for l,r in [(-4.22,.65),(3.53,4.25)]:
        for h in (.99,1.79):
            bead(l,r,-9.45,-9.26,h,h+.094)
        if not lod:
            for k in range(int((r-l)/.15)):
                x=l+.045+k*.15
                bead(x,x+.052,-9.4,-9.32,1.08,1.79)
    if not lod:
        for x in (-3.28,-.47,2.48):
            B(x-.21,x+.21,-9.46,-9.1,-.48,.63,"brick","#92725d")
    for k in range(4):
        y=-9.5-k*.32
        B(.86,3.32,y-.32,y,-.26,.73-k*.155,'concrete','#c1bcb0')
    for x in (.83,3.35):
        bead(x-.073,x+.073,-10.81,-10.65,-.31,1.15)
        q.tube((x,-10.74,1.13),(x,-9.39,1.86),.062,color=white)
    a,c=b['ring'][7:9]
    m.add(q,yaw=atan2(c[1]-a[1],c[0]-a[0]))
