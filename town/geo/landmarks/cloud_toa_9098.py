"""Three bays facing WSW. Local x follows the facade toward the glazed return."""
from mesh import Mesh
from math import sin, cos, pi

NAME, IDS = 'cloud_toa_9098', ['toa-9098']


def build(b, lod, m, pieces):
    s = Mesh()
    white, siding, dark = '#eeeade', '#eee1ce', '#262a26'
    slate, pane = '#d4d3d3', '#384344'
    def block(x, X, y, Y, z, Z, color=white, mat='paint'):
        s.box(x, X, y, Y, z, Z, mat, color)

    def hip(x, X, y, Y, z, ridge):
        a = min(X-x, Y-y)/2
        corners = [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)]
        ends = [(x+a,y+a,ridge),(X-a,y+a,ridge),(X-a,Y-a,ridge),(x+a,Y-a,ridge)]
        block(x,X,y,Y,z-.19,z)
        for i in range(4):
            face = [corners[i-1],corners[i],ends[i]]
            if ends[i] != ends[i-1]:
                face.append(ends[i-1])
            s.poly(face,'roof_asphalt',slate)

    def body(x,X,y,Y,h):
        block(x,X,y,Y,-1.25,.08,'#948e81','concrete')
        block(x,X,y,Y,.08,h,siding,'clapboard')

    body(-4.42,6.13,-7.79,-.12,5.21)
    body(-4.41,2.44,-.12,8.06,5.20)
    hip(-4.77,6.47,-8.15,.27,5.32,7.61)
    hip(-4.76,2.79,-4.6,8.38,5.31,7.37)
    body(-3.64,2.43,8.06,9.69,2.84)
    body(2.44,6.1,-.12,4.43,2.83)
    body(6.1,8.71,-3.62,4.42,2.8)

    def shed(x,X,y,Y,z,Z):
        s.poly([(x,y,z),(X,y,z),(X,Y,Z),(x,Y,Z)],'roof_asphalt',slate)
        s.poly([(x,Y,2.68),(X,Y,2.68),(X,y,2.68),(x,y,2.68)],'paint',white)
        for u,v in [(x,X),(X,x)]:
            q=y if u==x else Y
            s.poly([(x,q,2.68),(X,q,2.68),(X,q,z if q==y else Z),(x,q,z if q==y else Z)][::1 if q==y else -1],"paint",white)
            s.poly([(u,y,2.68),(u,y,z),(u,Y,Z),(u,Y,2.68)][::1 if u==x else -1],'paint',white)
    shed(-3.94,2.76,8,10,3.33,2.78)
    shed(2.4,6.32,-.2,4.66,3.73,2.87)
    hip(5.97,9,-3.94,4.72,2.86,3.46)
    block(6.32,8.55,-3.66,-3.61,.42,2.53,'#808276','glass')
    for x in (6.33,6.69,8.24,8.55):
        block(x-.054,x+.054,-3.73,-3.60,.1,2.68)
    block(4.96,5.55,-4.8,-4.08,5.36,6.95,'#735044','brick')
    block(4.91,5.60,-4.85,-4.03,6.94,7.03,'#625147')

    # Garage slopes rise to the main wall. The walk sits beside the vehicle bay.
    body(-9.11,-4.42,-4.90,2.29,2.58)
    hip(-9.42,-1.86,-5.24,2.62,2.71,4.84)
    block(-8.72,-5.94,-4.96,-4.89,-.37,2.18,'#b7b8ad')
    block(-5.71,-4.62,-4.97,-4.89,-.23,2.19,pane,'glass')
    for x in [-8.77,-5.88,-4.56]:
        block(x-.07,x+.07,-5,-4.89,-.55,2.18)
    block(-8.84,-4.49,-5,-4.89,2.18,2.31)
    if not lod:
        for j in range(4):
            block(-8.69,-5.97,-4.98,-4.95,.23+j*.49,.25+j*.49,'#98998f')
    # Game survey and grading clipped to this apron in local coordinates.
    ground = [
        (-8.53096, -5.79, -0.33338),
        (-8.72, -5.43635, -0.32157),
        (-8.72, -5.79, -0.3396),
        (-6.46474, -5.15551, -0.20809),
        (-7.14229, -4.95, -0.22579),
        (-8.72, -4.95, -0.29407),
        (-6.6572, -5.79, -0.2523),
        (-6.12558, -5.79, -0.23353),
        (-5.94, -5.79, -0.22505),
        (-5.94, -5.31467, -0.19439),
        (-6.5746, -4.95, -0.20672),
        (-6.40241, -4.95, -0.20183),
        (-5.94, -4.95, -0.18685),
    ]
    apron = [(x,y,z+.009) for x,y,z in ground]
    boundary = set()
    for face in [
        [0, 1, 2],
        [3, 4, 5, 1, 0, 6],
        [3, 6, 7],
        [3, 7, 8, 9],
        [3, 10, 4],
        [3, 11, 10],
        [11, 3, 9, 12],
    ]:
        for j in range(1,len(face)-1):
            s.poly([apron[k] for k in (face[0],face[j],face[j+1])], 'concrete', '#80807d')
        for u,v in zip(face,face[1:]+face[:1]):
            if (v,u) in boundary:
                boundary.remove((v,u))
            else:
                boundary.add((u,v))
    for u,v in sorted(boundary):
        a,b1 = apron[u],apron[v]
        s.poly([(*a[:2],a[2]-.18),(*b1[:2],b1[2]-.18),b1,a], 'concrete', '#757472')

    for x in (-4.35,6.06):
        block(x-.08,x+.08,-7.86,-7.75,.05,5.15)
    for x,z in [(-2.35,1.06),(4.10,1.06),(-2.35,3.60),(.88,3.77),(4.10,3.60)]:
        h=1.42 if x!=.88 else 1.23
        block(x-.49,x+.49,-7.83,-7.78,z,z+h)
        block(x-.42,x+.42,-7.85,-7.82,z+.07,z+h-.07,pane,'glass')
        for d in (-.68,.68):
            block(x+d-.2,x+d+.2,-7.93,-7.78,z,z+h,dark)
            if not lod:
                for i in range(13):
                    block(x+d-.15,x+d+.15,-7.945,-7.92,z+.09+i*.089,z+.111+i*.089,'#33372e')
        block(x-.53,x+.53,-7.97,-7.78,z-.052,z+.02)
        block(x-.43,x+.43,-7.89,-7.835,z+h*.46,z+h*.46+.043)
    # Sidelights, storm sash and shallow segmental hood.
    block(-.02,1.78,-7.87,-7.75,.224,2.53)
    block(.53,1.23,-7.89,-7.86,.86,2.31,pane,'glass')
    block(.52,1.24,-7.92,-7.88,1.24,1.31)
    for x in (.20,1.56):
        block(x-.08,x+.08,-7.9,-7.86,1,2.37,pane,'glass')
        for z in (1.38,1.91):
            block(x-.09,x+.09,-7.93,-7.88,z,z+.025)
    for x in (-.39,2.15):
        block(x-.065,x+.065,-8,-7.78,2.03,2.25,dark,'metal')
        block(x-.05,x+.05,-8.02,-7.99,2.07,2.2,'#e6c893')
    block(-.12,1.88,-8.29,-7.77,2.48,2.58)
    for j in range(12):
        a=pi*j/12
        c=pi*(j+1)/12
        u,v=.88+.96*cos(c),.88+.96*cos(a)
        h,k=2.58+.44*sin(c),2.58+.44*sin(a)
        s.poly([(u,-8.24,h),(v,-8.24,k),(v,-7.78,k),(u,-7.78,h)],'metal','#82948e')
        s.poly([(.88,-8.24,2.58),(v,-8.24,k),(u,-8.24,h)],'paint',white)
    rise = (.227+.36)/4
    for i in range(4):
        block(-.15,1.91,-9.32+i*.26,-7.78,
              -1.2 if i==0 else -.36+i*rise,-.36+(i+1)*rise,'#71655c','stone')
    if not lod:
        for j in range(41):
            z=.157+j*.12
            block(-4.27,5.98,-7.8,-7.782,z,z+.011,'#c4b992')
    m.add(s,yaw=-1.2763)
