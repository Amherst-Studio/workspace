"""Card 550, west and south. Front gable over enclosed porch and
deep-set north garage. East porch and north windows inferred."""
from mesh import Mesh
from math import pi
NAME='solar_gable'
IDS=['toa-8959']


def build(b,lod,m,pieces):
    a=Mesh()
    white='#f4f2ed'
    wall='#f2f1f0'
    roof='#858284'
    def box(x,X,y,Y,z,Z,c=white,s='paint'):
        a.box(x,X,y,Y,z,Z,s,c)
    def ridge(x,X,p,base,turn=True):
        q=Mesh()
        q.extrude([(p[0][0],base),*p,(p[-1][0],base)],x,X,'clapboard',wall)
        for (u,h),(v,k) in zip(p,p[1:]):
            q.extrude([(u,h-.02),(v,k-.02),(v,k+.13),(u,h+.13)],x-.16,X+.16,'wood',white)
            q.extrude([(u,h+.13),(v,k+.13),(v,k+.2),(u,h+.2)],x-.18,X+.18,'roof_asphalt',roof)
        a.add(q,yaw=-pi/2 if turn else 0)
    ridge(-2.66,6.52,[(-3.54,6.19),(1.07,9.76),(4.8,6.67)],-1.75)
    ridge(-7.36,-2.45,[(-1.68,5.71),(1.31,8.10),(4.87,5.28)],-1.76)
    ridge(-12.1,-7.16,[(-1.67,2.42),(.48,4.25),(2.74,2.55)],-1.78)
    ridge(1.03,6.63,[(-2.87,6.46),(-.06,8.58),(2.86,6.22)],-1.84,False)
    ridge(4.69,7.7,[(1.91,4.21),(7.23,3.27)],-1.88,False)
    ridge(0.6,8.68,[(-7.64,3.05),(-3.38,4.25)],-2.05)
    ridge(-3.39,4.79,[(-8.67,3.07),(-6.49,3.90)],-1.83,False)
    for j in range(4):
        for i in range(2):
            x=1.45+i*1.43
            y=-6.32+j*.81
            z=9.99-(x-1.07)*.828
            a.poly([(x,y,z),(x+1.39,y,z-1.15),(x+1.39,y+.78,z-1.15),(x,y+.78,z)],"metal_panel","#414951")
            box(x+.54,x+.59,y+.14,y+.65,z-.53,z-.46,'#414951','metal')
    # Rear and transverse arrays
    for j in range(4):
        for i in range(2):
            x=1.56+i*1.28
            y=3.27+j*.92
            z=8.335-(x-1.31)*.792
            a.poly([(x,y,z),(x+1.25,y,z-.99),(x+1.25,y+.89,z-.99),(x,y+.89,z)],'metal_panel','#434a52')
            box(x+.31,x+.37,y+.12,y+.67,z-.31,z-.26,'#434a52','metal')
    for j in range(3):
        for i in range(2):
            x=3.79+j*.9
            y=-2.65+i*1.21
            z=6.70+(y+2.87)*.754
            a.poly([(x,y,z),(x+.87,y,z),(x+.87,y+1.17,z+.88),(x,y+1.17,z+.88)],'metal_panel','#39404b')
            box(x+.15,x+.63,y+.56,y+.61,z+.35,z+.43,'#434a52','metal')
    box(-3.43,-2.69,-3.98,-3.03,5.94,9.79,'#947b6b','brick')
    box(-3.51,-2.61,-4.05,-2.96,9.79,9.96,'#aaa297','stone')

    def sash(x,y,z,angle=0,w=.85,h=1.48,shutters=False):
        q=Mesh()
        d=w/2
        q.box(-d,d,-.027,.012,0,h,'glass','#344149')
        for k in (-d,d):
            q.box(k-.046,k+.046,-.139,.018,-.05,h+.07,'paint',white,skip="b" if lod else "")
            if shutters:
                u=k+(.26 if k>0 else -.26)
                q.box(u-.18,u+.18,-.09,.011,-.02,h+.03,'wood','#302f2d')
                if not lod:
                    for j in range(18):
                        t=.05+j*(h-.08)/18
                        q.box(u-.16,u+.16,-.114,-.088,t,t+.021,'paint','#494540')
        for t in ((0,h) if lod else (0,h*.61,h)):
            q.box(-d,d,-.108,-.024,t-.036,t+.036,'paint',white,skip="blr" if lod else "")
        if not lod:
            q.box(-d-.09,d+.09,-.20,.04,-.084,-.031,'wood',white)
            for u in (-w/6,w/6):
                q.box(u-.014,u+.014,-.062,-.02,h*.62,h-.015,'paint',white)
        a.add(q,(x,y,z),angle)

    for x in (-1.72,1.11,3.68):
        sash(x,-6.52,4.43,w=1.06,shutters=True)
    sash(1.08,-6.52,7.37,w=.82,h=1.16,shutters=True)
    for x in (-6.77,-5.68,-4.59,-1.71,-.59,.53):
        sash(x,-8.68 if x< -3 else -8.67,1.28,w=.97,h=1.46)
    for x in (-7.37,-3.95,-2.38,1.19):
        box(x-.127,x+.127,-8.78,-8.65,1.27,2.79,'#363331','wood')
    for y in (-5.41,-3.94):
        sash(4.8,y,4.53,pi/2,w=.77)
    for z in (1.47,4.51):
        sash(6.63,-.11,z,pi/2,1.04)
        sash(-3.54,-1.28,z,-pi/2)
        sash(-1.68,4.89,z,-pi/2)
    for y in (3.44,5.83):
        sash(7.7,y,1.25,pi/2,w=1.25,h=1.59)
    for x in (-.92,.49,1.89):
        sash(x,12.1,1.38,pi,w=1.12,h=.93)
    sash(1.15,7.36,5.13,pi)
    for y in (-5.87,-2.87):
        sash(-7.64,y,1.19,-pi/2,h=1.33)

    # Low garage floor, separate from the uphill porch.
    box(-7.28,-4.66,-8.73,-8.635,-1.16,1.04,'#cecac0','metal_panel')
    for x in (-7.33,-4.61):
        box(x-.078,x+.078,-8.85,-8.66,-1.86,1.15)
    box(-7.46,-4.5,-8.86,-8.64,1.04,1.19)
    if not lod:
        for j in range(4):
            t=-.72+j*.44
            box(-7.27,-4.67,-8.76,-8.71,t,t+.028,'#898682')
    p=[(-7.28,-10.18,-1.454),(-5.97,-10.18,-1.432),(-4.66,-10.18,-1.133),(-4.66,-8.68,-1.16),(-7.28,-8.68,-1.16)]
    for j in (0,1,2):
        a.poly([p[4],p[j],p[j+1]],'concrete','#87847d')
    for u,v in zip(p,p[1:]+p[:1]):
        a.poly([(*u[:2],-2.13),(*v[:2],-2.13),v,u],'concrete','#726d65')

    # Landing and handrail outside the door clearance.
    box(2.54,4.46,-9.94,-8.622,-.93,.396,'#918276','stone')

    def stone(top,base,colour):
        # CCW perimeter from the left toe. Fan the top from the back left.
        for i in range(len(top)-2):
            a.poly([top[-1],top[i],top[i+1]],'stone',colour)
        for u,v in zip(top,top[1:]+top[:1]):
            a.poly([(*u[:2],base),(*v[:2],base),v,u],'stone',colour)
        a.poly([(*v[:2],base) for v in reversed(top)],'stone',colour)

    # Ease the crossfall to zero at the landing. Each stone runs 30 mm
    # under the next riser, with the low side toward the south rail.
    for j in (1,2,3):
        l,r=2.54-.015*j,4.46+.012*j
        y=-9.94-.32*j
        def tread(x):
            return .396-j*(.159+.01333*(x-2.495)/2.001)
        stone([(l,y,tread(l)),(r,y,tread(r)),(r,y+.35,tread(r)),
               (l,y+.35,tread(l))],-.93-.01*j,'#918276')

    # A single 600 mm stone approach meets the interpolated edge 11
    # profile at both edges, both jambs, centre and the grade break.
    toe=[(2.495,-.3083),(2.87,-.3172),(3.034,-.3211),
         (3.5,-.3419),(4.13,-.3698),(4.496,-.3860)]
    stone([(x,-11.50,z) for x,z in toe]+
          [(4.496,-10.90,-.296),(2.495,-10.90,-.240)],-.72,'#867969')
    box(2.93,4.07,-8.72,-8.63,.396,2.56,'#36352e','wood')
    box(3.04,3.96,-8.76,-8.7,1.43,2.45,'#293638','glass')
    for x in (2.87,4.13):
        box(x-.063,x+.063,-8.85,-8.66,.33,2.6)
    box(2.72,4.28,-8.86,-8.64,2.56,2.72)
    box(3.89,3.98,-8.89,-8.71,1.25,1.38,'#ae9868','metal')
    box(2.43,2.57,-8.87,-8.65,1.99,2.26,'#4a403a','metal')
    box(2.45,2.55,-8.9,-8.84,2.04,2.22,'#ffedbc','lit_glass')
    for x in (2.61,4.39):
        for y,z in [(-8.94,1.32),(-9.86,1.32),(-10.81,.84)]:
            box(x-.03,x+.03,y-.03,y+.03,-.36,z,'#343739','metal')
        a.tube((x,-8.93,1.32),(x,-9.86,1.32),.035,n=6,color='#343739')
        a.tube((x,-9.86,1.32),(x,-10.81,.84),.035,n=6,color='#343739')
    m.add(a,yaw=-1.289)
