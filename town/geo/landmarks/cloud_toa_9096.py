"""East-facing shuttered cape with lower south wing and north garage."""
from mesh import Mesh
NAME='cloud_toa_9096'
IDS=['toa-9096']

def build(b,lod,m,pieces):
    a=Mesh()
    trim='#e9e8df'
    wall='#dedfd9'
    grey='#999991'
    def box(x,X,y,Y,z,Z,c=trim,s='paint'):
        a.box(x,X,y,Y,z,Z,s,c)
    def block(x,X,y,Y,z,h):
        box(x,X,y,Y,-1.75,z,'#827e76','concrete')
        box(x,X,y,Y,z,h,wall,'clapboard')
    def slope(x,X,y,Y,z,Z,c=grey):
        q=[(x,y,z),(X,y,Z),(X,Y,Z),(x,Y,z)]
        p=[(u,v,h-.12) for u,v,h in q]
        a.poly(q,'roof_asphalt',c)
        a.poly(p[::-1],'paint',trim)
        for j in range(4):
            if p[j-1][0]==p[j][0]==2.97: continue
            a.poly([p[j-1],p[j],q[j],q[j-1]],'paint',trim)
    def end(y,x,h,r,H,X,k,base,front):
        p=[(x,y,base),(X,y,base),(X,y,k),(r,y,H),(x,y,h)]
        a.poly(p if front else p[::-1],'clapboard',wall)
    # Main block. Rear shed rises to the longitudinal ridge.
    block(-.82,6.84,-6.33,3.46,.43,3.18)
    slope(2.97,7.1,-6.53,3.67,7.05,3.23)
    slope(-1.05,2.97,-6.53,3.67,3.3,7.05)
    for y in [-6.33,3.46]:
        end(y,-.82,3.395,2.97,6.93,6.84,3.35,3.18,y<0)
    box(.05,2.97,-5.99,3.11,4.1,5.93,wall,"clapboard")
    slope(-.11,2.97,-6.12,3.24,6,7.05)
    for y in [-5.99,3.11]:
        p=[(.05,y,5.93),(2.97,y,5.93),(2.97,y,6.93)]
        a.poly(p if y<0 else p[::-1],'clapboard',wall)
    box(2.88,3.56,-2.98,-2.22,6.09,8.05,'#8f665a','brick')
    box(2.82,3.62,-3.04,-2.16,8.03,8.18,'#77655d','stone')
    # Low return with a broad nearly level rear roof
    block(-7.84,-.82,-9.36,-2,.15,3.41)
    slope(-8.02,-.74,-9.54,-1.89,3.61,3.83,'#c6c5be')
    for y in [-9.36,-2]:
        p=[(-7.84,y,3.41),(-.82,y,3.41),(-.82,y,3.71),(-7.84,y,3.495)]
        a.poly(p if y<0 else p[::-1],'clapboard',wall)
    box(-7.84,-7.72,-9.35,-2.01,3.41,3.5,wall)
    box(-.95,-.82,-9.35,-2.01,3.41,3.71,wall)
    block(-.82,3.52,-9.35,-6.33,.26,3.27)
    slope(-.98,1.58,-9.53,-6.31,3.61,5.25)
    slope(1.58,3.78,-9.53,-6.31,5.25,3.34)
    end(-9.35,-.82,3.59,1.58,5.13,3.52,3.45,3.27,True)
    # Covered link ends inside the transverse garage gable.
    block(-.83,2.51,3.46,6.96,-.11,2.33)
    slope(-.99,.8,3.42,9.47,2.52,4.16)
    slope(.8,2.51,3.42,9.47,4.16,2.57)
    block(-4.09,2.52,6.96,13.39,-.57,2.38)
    a.extrude([(6.96,2.38),(13.39,2.38),(10.14,4.63)],-4.09,2.52,'clapboard',wall)
    a.extrude([(6.74,2.23),(10.14,4.63),(13.61,2.23),(13.61,2.38),(10.14,4.78),(6.74,2.38)],-4.29,2.73,'roof_asphalt',grey)
    # Game terrain clipped to the apron after yaw .247, in local metres.
    ground = [
        (2.52, 11.97334, -.52111), (3.48552, 12.55, -.57744),
        (2.52, 12.55, -.58697), (2.52, 11.30704, -.47534),
        (4.04, 10.92377, -.47534), (4.04, 12.55, -.58704),
        (2.52, 9.50247, -.63574), (4.04, 10.4103, -.52098),
        (3.91102, 7.86239, -.43784), (4.04, 8.3739, -.44444),
        (2.52, 8.21314, -.58728), (2.52, 7.74, -.61728),
        (3.7061, 7.74, -.4709), (3.88016, 7.74, -.43626),
        (4.04, 7.93942, -.43917), (4.04, 7.82987, -.42399),
        (4.04, 7.74, -.42061),
    ]
    patches = [
        [0, 1, 2], [1, 0, 3, 4, 5], [4, 3, 6, 7], [8, 9, 7, 6, 10],
        [8, 10, 11, 12], [8, 12, 13], [8, 14, 9], [8, 15, 14], [15, 8, 13, 16],
    ]
    top = [(x, y, z + .009) for x, y, z in ground]
    base = [(x, y, -1.02) for x, y, z in ground]
    rim = set()
    def slab(face):
        a.poly(face, 'concrete', '#99958b')
    for patch in patches:
        for u, v in zip(patch, patch[1:] + patch[:1]):
            if (v, u) in rim:
                rim.remove((v, u))
            else:
                rim.add((u, v))
        for u, v in zip(patch[1:], patch[2:]):
            slab([top[patch[0]], top[u], top[v]])
            slab([base[v], base[u], base[patch[0]]])
    for u, v in sorted(rim):
        slab([base[u], base[v], top[v], top[u]])

    def sash(x,y,w,z,h):
        l,r=y-w/2,y+w/2
        box(x,x+.04,l,r,z,z+h,'#303539','glass')
        for j in [l,r]:
            box(x-.01,x+.12,j-.046,j+.046,z-.03,z+h+.04)
        for v in [z,z+h/2,z+h]:
            box(x+.03,x+.105,l,r,v-.035,v+.035)
        box(x-.02,x+.18,l-.08,r+.08,z-.08,z)
        if not lod:
            for t in [1/3,2/3]:
                box(x+.04,x+.07,l+w*t-.012,l+w*t+.012,z,z+h)
            for t in [1,2,4,5]:
                box(x+.044,x+.076,l,r,z+h*t/6,z+h*t/6+.019)
    for y in [-5.06,-3.36,.42,2.07]:
        sash(6.84,y,.74,1.12,1.5)
        for side in [-1,1]:
            u=y+side*.63
            box(6.845,6.96,u-.19,u+.19,1.08,2.68,'#191a1c')
            if not lod:
                for j in range(19):
                    box(6.95,6.98,u-.15,u+.15,1.15+j*.078,1.18+j*.078,'#232426')
    box(6.83,6.91,-2.01,-.98,.57,2.66,'#855a34','wood')
    for y in [-2.06,-.93]:
        box(6.83,7,y-.063,y+.063,.56,2.76)
    box(6.82,7.06,-2.2,-.79,2.68,2.84)
    box(6.825,7.08,-2.13,-.86,.58,.63)
    box(6.83,8.06,-2.23,-.76,-.21,.60,'#a49e92','concrete')
    box(8.06,8.39,-2.23,-.76,-.23,.44,'#9c978f','concrete')
    box(8.39,8.72,-2.23,-.76,-.25,.28,'#99968c','concrete')
    if not lod:
        a.tube((6.9,-1.85,1.54),(7.02,-1.85,1.54),.055,color='#bb996d')
    for y in [-8.86,-6.83]:
        sash(3.52,y,.63,1.02,1.58)
    box(3.52,3.6,-8.35,-7.34,.52,2.63,'#bbbdb5')
    box(3.51,3.71,-8.46,-7.23,2.63,2.77)
    box(3.52,4.56,-8.51,-7.18,-.12,.55,'#97958d','concrete')
    box(4.56,4.88,-8.51,-7.18,-.18,.39,'#928f86','concrete')
    m.add(a,yaw=.247)
