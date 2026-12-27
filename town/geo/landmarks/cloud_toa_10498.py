"""Sigma Delta Tau. Twin hips measured in 2024, west entrance from UMass.
The unseen residential bays and service door are inferred.
"""
from mesh import Mesh
from math import pi

NAME = 'butterfield_hips'
IDS = ['toa-10498']
white, siding, brick = '#eeeadd', '#d5c9c1', '#b04501'
shingle, pane, blue = '#595657', '#465566', '#7e91ae'


def build(b, lod, m, pieces):
    t = Mesh()
    block = t.box
    # The cross wing stands over a recessed brick base at the south corner.
    block(-13.14,.73,-10.04,11.36,.43,2.83,'brick',brick)
    block(-13.14,.73,-11.08,11.36,2.83,5.71,'clapboard',siding)
    block(.73,17.34,-6.56,6.07,.43,2.82,'brick','#b04501')
    block(.73,17.34,-6.56,6.07,2.82,5.71,'clapboard',siding)
    block(17.34,18.13,-1.46,.9,-.17,5.7,'clapboard',siding)
    block(17.3,18.25,-1.58,1.02,5.7,5.87,'metal',white)
    for a,c,z in [(-13.14,-8,-1.56),(-8,.73,-1.23)]:
        block(a,c,-10.04,11.36,z,.43,'concrete','#918e86')
    for a,c,z in [(.73,5,-.79),(5,13,-.52),(13,17.34,-.38)]:
        block(a,c,-6.56,6.07,z,.43,'concrete','#99958a')
    for x in [-12.84,-8.6,-4.3,.41]:
        block(x-.2,x+.2,-11.01,-10.58,-1.53,2.83,'brick',brick)

    def hip(a,c,d,e,p,q):
        # Walk the eaves CCW. Connect each edge to its ridge endpoint(s).
        rim=[(a,d,5.85),(c,d,5.85),(c,e,5.85),(a,e,5.85)]
        for j,(u,v) in enumerate(zip(rim,rim[1:]+rim[:1])):
            def nearest(pt):
                return min([p,q],key=lambda r:(pt[0]-r[0])**2+(pt[1]-r[1])**2)
            h,k=nearest(u),nearest(v)
            t.poly([u,v,k]+([h] if k!=h else []),'roof_asphalt',shingle)
            block(min(u[0],v[0])-(.035 if u[0]==v[0] else -.035),max(u[0],v[0])+(.035 if u[0]==v[0] else -.035),
                  min(u[1],v[1])-.035,max(u[1],v[1])+.035,5.64,5.85,'wood',white)
        block(a,c,d,e,5.60 if a>-13 else 5.625,5.62 if a>-13 else 5.64,'paint','#dcd7ca')

    hip(-13.58,1.23,-11.57,11.86,(-6.18,-4.86,8.14),(-6.18,5.11,8.14))
    hip(-12.73,17.83,-7.01,6.53,(-6.18,-.24,8.14),(11.21,-.24,8.14))

    def lights(w,x,y,z,n=2,h=1.41):
        a=x-.41*n
        w.box(a,x+.41*n,y-.055,y+.01,z,z+h,'glass',pane)
        if lod:
            w.box(a-.07,x+.41*n+.07,y-.03,y,z-.08,z+h+.08,'paint',white)
            return
        for j in range(n+1):
            u=a+j*.82
            w.box(u-.044,u+.044,y-.15,y,z-.022,z+h+.022,'wood',white)
        for v in [z,z+.69*h,z+h]:
            w.box(a-.064,x+.41*n+.064,y-.145,y-.04,v-.04,v+.04,'paint',white)
        w.box(a-.1,x+.41*n+.1,y-.21,y+.01,z-.12,z-.045,'metal','#cec7b8')

    for x in [-10.7,-6.6]:
        lights(t,x,-10.04,.82,3,1.53)
    lights(t,-2.88,-10.04,.92,1,1.31)
    reveal = Mesh()
    lights(reveal,-8.38,0,3.6,1,1.61)
    t.add(reveal,at=(.73,0,0),yaw=pi/2)
    for x in [-11,-7.8,-4.63]:
        lights(t,x,-11.08,3.41,2,2.02 if x==-4.63 else 1.49)
    lights(t,2.84,-6.56,3.58,3,1.75)
    for x in [6.42,9.49,12.57,15.53]:
        lights(t,x,-6.56,3.59)
        lights(t,x,-6.56,.94)
    for yaw,at,centres in [
        (pi,(-6,11.36,0),[-4.6,-1.5,1.5,4.6]),
        (pi,(9,6.07,0),[-6,-3,0,3,6]),
        (-pi/2,(-13.14,0,0),[-9,-5.6,-2,1.6,5.1,8.42]),
        (pi/2,(17.34,0,0),[-4.25,3.67])]:
        w=Mesh()
        for x in centres:
            for z in [.9,3.64]:
                lights(w,x,0,z)
        t.add(w,at=at,yaw=yaw)
    block(18.12,18.24,-.85,.32,.34,2.46,'metal',blue)
    block(18.1,18.54,-1,.46,-.14,.34,'concrete','#969385')
    block(18.54,18.86,-1,.46,-.14,.22,'concrete','#969385')
    # Landing and balcony railings in the photographed corner.
    def rail(a,c,y,z):
        for v in [z+.09,z+1.03]:
            block(a,c,y-.058,y+.058,v,v+.075,'wood',white)
        if not lod:
            for j in range(int((c-a)/.13)):
                u=a+.07+j*.13
                block(u-.021,u+.021,y-.024,y+.024,z+.162,z+1.032,'paint',white)
            for u in [a,(a+c)/2,c]:
                block(u-.067,u+.067,y-.07,y+.07,z,z+1.17,'wood',white)
                block(u-.093,u+.093,y-.092,y+.092,z+1.17,z+1.21,'wood',white)

    block(-6.21,-3.12,-12.17,-11.05,3.16,3.33,'wood','#d8d1c5')
    rail(-6.15,-3.18,-12.1,3.33)
    block(-3.95,3.97,-11.36,-10,-1.39,.35,'concrete','#a49b8b')
    block(.74,3.96,-10,-6.54,-1.19,.35,'concrete','#a49b8b')
    rail(-3.86,1.77,-11.25,.35)
    # Eight treads and a final rise onto the porch.
    rise = (.19 + .945) / 7
    for j in range(8):
        block(1.84,3.87,-13.76+.3*j,-13.46+.3*j,-1.36,-.945+rise*j,'concrete','#99958c')
    for u in [1.88,3.82]:
        t.tube((u,-13.69,.015),(u,-11.29,.015+8*rise),.044,n=6,color=white)
        for j in ([0,4,8] if lod else range(9)):
            y = -13.69+.3*j
            t.tube((u,y,-.98+rise*j),(u,y,.015+rise*j),.026,n=6,color=white)
    block(.75,4.3,-8.29,-6.48,2.56,2.81,'paint',white)
    block(1.14,4.12,-6.64,-6.55,.35,2.51,'wood','#d6cfb8')
    block(2.15,3.27,-6.72,-6.63,.35,2.47,'metal',blue)
    if not lod:
        for j in range(33):
            y=-11.25+j*.14
            block(3.88,3.93,y-.022,y+.022,.35,1.39,'wood',white)
        block(3.85,3.96,-11.3,-6.63,1.38,1.46,'paint',white)
        block(2.07,3.34,-6.94,-6.62,.337,.39,'metal','#afaa98')
        for u in [1.62,3.69]:
            lights(t,u,-6.65,.51,1,1.76)
        for u in [2.1,3.32]:
            block(u-.045,u+.045,-6.823,-6.628,.35,2.5,'metal',white)
        block(2.24,2.31,-6.86,-6.7,1.18,1.52,'metal','#484747')
        block(2.4,2.97,-6.98,-6.63,2.51,2.57,'lit_glass','#ffe6b6')
        for u in [-6.15,-3.18]:
            for j in range(7):
                y=-11.19-.127*j
                block(u-.018,u+.018,y-.02,y+.02,3.33,4.41,'wood',white)
            for z in [3.49,4.4]:
                block(u-.047,u+.047,-12.1,-11.06,z,z+.06,'paint',white)
        for u in [-12.92,.5]:
            t.tube((u,-11.16,-1.54),(u,-11.16,5.76),.056,slot='metal',color=white)
        for u in [7,8]:
            block(u,u+.45,6.05,6.23,.88,1.49,'metal','#77746b')
    # Plain dimensional chapter letters.
    for path in [[(0,.68),(-.55,.68),(-.27,.35),(-.55,0),(0,0)],
                 [(.21,0),(.55,.68),(.88,0),(.21,0)],
                 [(1.03,.68),(1.63,.68)],[(1.33,.68),(1.33,0)]]:
        z = 4.26 if path[0][0] == 0 else 4.14 if path[0][0] < 1 else 4.02
        for a,c in zip(path,path[1:]):
            t.tube((a[0]-2.37,-11.17,z+a[1]),(c[0]-2.37,-11.17,z+c[1]),.052,n=6 if lod else 10,slot='metal',color='#364d5c')
    m.add(t,yaw=-1.200465)
