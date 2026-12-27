"""Midas, Hadley. Surveyed shallow deck and lower southwest lean-to.
Photographed split block, showroom and six service openings. Rear inferred.
See out/research/ma-113900_901599.md for the survey and photo references.
"""
import math
from mesh import Mesh
from letters import sign

NAME = 'hadley_service'
IDS = ['ma-113900_901599']


def build(b, lod, m, pieces):
    shop = Mesh()
    box = shop.box
    red, grey, frame = '#d53c50', '#c7cbce', '#dedfdf'
    black, glass, yellow = '#303134', '#273644', '#efbc40'
    # Front to back fall across the black membrane. Opposite fall on the lean-to.
    shop.extrude([(0,5.42),(13.31,5.19),(13.31,5.34),(0,5.59)],
                 -.015,26.735,'roof_membrane','#49494a')
    shop.extrude([(.17,3.42),(13.28,3.69),(13.28,3.83),(.17,3.56)],
                 26.70,29.12,'roof_membrane','#d0caba')
    shop.extrude([(.24,-.74),(13.28,-.74),(13.28,3.73),(.24,3.47)],26.72,29.1,'block',grey)
    box(0,26.72,12.98,13.29,-.74,5.27,'block',grey)
    shop.extrude([(0,-.66),(12.98,-.66),(12.98,5.25),(0,5.48)],26.4,26.72,'block',grey)
    # Reception return and side light.
    for a,c,z,h in [(0,1,-.7,3.85),(1,3.25,-.7,.77),(1,3.25,3.74,3.85),
                    (3.25,12.98,-.7,3.85)]:
        box(0,.28,a,c,z,h,'block',grey)
    box(.14,.22,1,3.25,.77,3.74,'glass',glass)
    shop.extrude([(0,3.85),(12.98,3.85),(12.98,5.25),(0,5.48)],0,.29,'block',red)
    box(.28,.84,0,.3,-.55,3.85,'block',grey)
    box(.84,26.4,-.004,.34,3.85,5.52,'metal_panel',red)
    box(.29,.84,-.015,.31,3.85,5.51,'block','#942e39')
    box(.01,26.71,-.07,.2,5.48,5.62,'paint',red)
    # The apron grade changes under each bay.
    # Front and door-track heights in mm, left / middle / right.
    apron = [(89,88,56),(50,16,-1),(-2,-7,-8),(-8,-6,12),(15,30,17),(12,-14,-49)]
    track = [(91,79,51),(46,15,0),(-1,-6,-8),(-8,-3,13),(16,35,26),(21,-5,-37)]
    for i,(toe,seat) in enumerate(zip(apron,track)):
        x=4.66+3.57*i
        box(x,x+.29,0,.35,-.57,1.17,'paint',black)
        box(x,x+.29,0,.35,1.17,3.85,'paint',frame)
        a,c=x+.29,x+3.57
        z=min(seat)/1000
        # Two triangulated strips follow the crossfall and meet the door seal.
        for j in range(2):
            l,r=a+j*1.64,a+(j+1)*1.64
            u,v=[.009+h/1000 for h in toe[j:j+2]]
            g,h=[.014+t/1000 for t in seat[j:j+2]]
            A,B,C,D=(l,-.23,u),(r,-.23,v),(r,.21,h),(l,.21,g)
            for tri in [(A,B,C),(A,C,D),(A,(l,-.23,-.31),(r,-.23,-.31),B)]:
                shop.poly(tri,'concrete','#b9afa0')
            shop.poly([D,C,(r,.21,.31),(l,.21,.31)],'metal_panel','#89898a')
            shop.poly([(l,.21,g),(r,.21,h),(r,.29,h),(l,.29,g)][::-1],'paint',black)
            for x0,t0,t1 in [(l,u,g),(r,v,h)]:
                if x0==a or x0==c:
                    side=[(x0,-.23,-.31),(x0,.21,-.31),(x0,.21,t1),(x0,-.23,t0)]
                    shop.poly(side if x0==c else side[::-1],'concrete','#adada5')
        box(a,c,.21,.29,.31,3.85,'metal_panel','#89898a')
        box(a+.01,c-.01,.12,.20,2.45,3.06,'glass',glass)
        if lod:
            continue
        for t in [a+.06,a+.83,a+1.64,a+2.45,c-.06]:
            box(t-.035,t+.035,.08,.22,2.43,3.08,'metal',frame)
        for h in [.58,1.18,1.78,2.39,3.09,3.65]:
            box(a+.01,c-.01,.17,.23,h,h+.035,'metal','#515154')
        for t in [a+.1,c-.1]:
            shop.tube((t,-.12,z-.25),(t,-.12,1.04),.057,n=8,color=black)
        box(x+.04,x+.25,-.032,0,1.27,1.44,'paint','#664c32')
    box(26.08,26.40,0,.42,-.59,3.85,'block',grey)
    box(.84,4.66,.15,.24,.12,3.85,'glass',glass)
    for a,c in [(.84,1.92),(2.98,3.8)]:
        box(a,c,0,.15,-.63,.82,'block',grey)
    for x in [.87,1.92,2.98,3.8,4.62]:
        box(x-.035,x+.035,.055,.16,.11,3.84,'paint',frame)
    for x,w in [(1.92,1.06),(3.8,.82)]:
        box(x,x+w,.048,.155,2.18,2.26,'paint',frame)
        box(x,x+w,.045,.152,.113,.23,'metal',frame)
    box(1.9,4.65,-.12,.21,-.29,.104,'concrete','#b6b0a4')
    shop.extrude([(-.58,-.12),(-.12,-.12),(-.12,.104),(-.58,.094)],1.9,4.65,"concrete","#b6b0a4")
    # Raised plain type with a forward rake and dark backing.
    def title(text,x,z,height,color,width):
        for shadow in ([False] if lod else [True,False]):
            letters=Mesh()
            length=sign(letters,text,0,0,0,height,depth=.076 if shadow else .081,
                        color=black if shadow else color,lod=lod)
            letters.v=[(u*width/length+.19*(w-height/2),v,w) for u,v,w in letters.v]
            shop.add(letters,(x-(.038 if shadow else 0),-.042 if shadow else -.119,z-(.036 if shadow else 0)))
    title('MIDAS',2.72,4.43,.59,yellow,2.92)
    title('AUTO SERVICE EXPERTS',16.26,4.61,.41,frame,6.79)
    shop.tube((2.05,-.04,5.21),(2.05,-.22,5.21),.105,n=12,color='#a42029')
    medal=Mesh()
    for y,y1,r,col in [(0,-.16,.53,black),(-.16,-.2,.49,yellow)]:
        medal.tube((0,y,0),(0,y1,0),r,n=24,color=col)
    shop.add(medal,(11.87,-.03,4.79),scale=(1.46,1,1))
    if not lod:
        sign(shop,'MIDAS',11.87,-.232,4.66,.254,depth=.034,color=black)
    # Convex front edge, low at the inner point, full depth at the end pier.
    def brow(t):
        x=21.96+4.76*t
        y=-.075-1.03*math.sin(t*2.04)
        return [(x,y,3.81),(x,-.03,3.81),(x,-.03,3.89+.79*math.sin(t*1.64)),
                (x,y,3.89+.79*math.sin(t*1.64))]
    n=6 if lod else 18
    for j in range(n):
        p,q=brow(j/n),brow((j+1)/n)
        for a in range(4):
            k=(a+1)%4
            for tri in [(p[a],p[k],q[k]),(p[a],q[k],q[a])]:
                shop.poly(tri,'paint',yellow if a else '#7a766a')
    shop.poly(brow(0)[::-1],'paint',yellow)
    shop.poly(brow(1),'paint',yellow)
    for x,y,z,h in [(25.3,2.6,5.48,7.2),(1.43,4.6,5.44,5.92)]:
        shop.tube((x,y,z),(x,y,h),.13,n=10,slot='metal',color='#858585')
        shop.tube((x,y,h),(x,y,h+.1),.19,n=10,color=black)
    if not lod:
        for x in [2.45,4.21]:
            box(x-.13,x+.13,-.135,0,2.115,2.169,"metal",black)
            box(x-.1,x+.1,-.14,-.09,2.09,2.12,"paint",frame)
        box(4.56,4.76,-.11,.01,1.07,1.36,"metal",black)
        for j in range(1,9):
            z=3.86+j*.18
            box(.85,26.38,-.023,.012,z,z+.021,'paint','#7e2931')
        for x in [2.8,4.44]:
            box(x-.02,x+.02,-.075,.07,.94,1.35,'metal',frame)
            box(x-.6,x+.08,.032,.063,1,1.06,'paint',frame)
        for y in [1.05,3.19]:
            box(.05,.17,y-.035,y+.035,.787,3.725,'paint',black)
        for z in [.762,3.678]:
            box(.032,.18,1.005,3.245,z,z+.07,'paint',black)
        for x in [2,12,25]:
            box(x,x+.14,13.25,13.42,-.57,5.3,'metal',grey)
        for x in [4,14,22]:
            box(x,x+1,13.25,13.36,3,3.69,'metal',black)
            for j in range(7):
                box(x+.02,x+.98,13.34,13.4,3.03+j*.09,3.07+j*.09,'metal',grey)
    m.add(shop,(*b['ring'][0],0),-2.537960366)
