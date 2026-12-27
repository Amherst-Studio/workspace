"""Free Classic house. Along Sunset the north bay is at the left of the entry pediment."""
from mesh import Mesh
from math import radians, atan2, cos, sin, pi, dist

NAME='cloud_toa_9526'
IDS=['toa-9526']
STRAW='#f3dbba'
CREAM='#f3ead8'
WARM='#ffe3c6'
DARK='#524435'
GLASS='#2e373a'
SLATE='#887e6d'


def build(b,lod,m,pieces):
    house=Mesh()
    box=house.box
    def window(f,x,z,w=.95,h=1.64):
        l=x-w/2
        r=x+w/2
        f.box(l-.085,r+.085,-.055,.012,z-.06,z+h+.07,'paint',CREAM,'b')
        f.poly([(l,-.07,z),(r,-.07,z),(r,-.07,z+h),(l,-.07,z+h)],'glass',GLASS)
        if lod:return
        for a in (l-.072,r):f.box(a,a+.072,-.137,-.055,z,z+h,'wood',CREAM)
        f.box(l,r,-.108,-.064,z+h*.45,z+h*.45+.058,'wood',CREAM)
        f.box(l-.13,r+.13,-.18,-.047,z-.12,z-.035,'wood',CREAM)
        for a in (l+w/3,l+2*w/3):f.box(a-.012,a+.012,-.089,-.07,z+h*.46,z+h,'wood',WARM)
    def elevation(a,c,lights,base=-.88,top=7.38):
        f=Mesh()
        L=dist(a,c)
        f.poly([(0,0,base),(L,0,base),(L,0,top),(0,0,top)],'wall_shingle',STRAW)
        for u,z in lights:window(f,u,z)
        house.add(f,at=(*a,0),yaw=atan2(c[1]-a[1],c[0]-a[0]))
    # The porch turns south at the corner. A lower cap covers the rear gallery.
    elevation((-5.36,-5.10),(4.06,-5.10),[(.85,1.39),(6.13,1.38),(8.22,1.38)],top=4.48)
    elevation((-.78,-5.10),(4.06,-5.10),[(1.33,5.02),(3.49,5.02)],4.48)
    elevation((-5.36,-3.87),(-.78,-3.87),[(1.85,4.98),(3.02,4.98)],4.46)
    elevation((-.78,-3.87),(-.78,-5.1),[],4.46)

    elevation((4.06,-5.10),(4.06,6.83),[(u,z) for u in (1.21,4.47,8.36,10.45) for z in (1.44,5.04)])
    elevation((4.06,6.83),(-5.36,6.83),[(u,z) for u in (1.18,3.27,6.12,8.15) for z in (1.41,5.07)])
    elevation((-5.36,6.83),(-5.36,-5.10),[(u,z) for u in (1.14,3.42,6.25,9.26) for z in (1.42,5.06)])
    # Carry both gallery returns into the sloping soffit by 12 mm.
    def gallery_top(y):
        return 4.4 - .44*(y-6.75)/2.01 + .012
    house.extrude([(6.82,-.6),(8.54,-.6),(8.54,gallery_top(8.54)),
                   (6.82,gallery_top(6.82))],-5.35,4.07,'wall_shingle',WARM)
    house.extrude([(6.75,4.4),(8.76,3.96),(8.76,4.1),(6.75,4.54)],-5.5,4.21,'roof_asphalt',SLATE)
    f=Mesh()
    for x in (1.33,2.68,5.03,7.39):window(f,x,1.28)
    house.add(f,at=(4.07,8.54,0),yaw=pi)
    # Deep front gable with broad, bracketed returns.
    def ridge(f,a,c,l,r,peak,ends):
        x=(l+r)/2
        for y,z,Y,Z in [(l-.32,7.09,x,peak),(x,peak,r+.32,7.09)]:
            f.extrude([(y,z-.145),(Y,Z-.145),(Y,Z),(y,z)],a-.36,c+.31,'roof_asphalt',SLATE)
            for u in (a-.4,c+.31):
                f.extrude([(y,z-.19),(Y,Z-.19),(Y,Z-.02),(y,z-.02)],u,u+.04,'paint',CREAM)
        for u,d in ends:
            f.poly([(u,l,7.26),(u,r,7.26),(u,x,peak-.1)][::d],'wall_shingle',WARM)
    f=Mesh()
    ridge(f,-5.58,6.94,-4.06,5.36,11.98,[(-5.10,-1),(6.83,1)])
    house.add(f,yaw=pi/2)
    ridge(house,-5.42,-.55,-1.96,3.32,11.51,[(-5.42,-1)])
    ridge(house,1.17,4.61,.18,4.95,11.42,[(4.61,1)])
    for a,c in [((4.06,.19),(4.61,.94)),((4.61,.94),(4.61,4.24)),((4.61,4.24),(4.06,4.94))]:
        lights=[(u,z) for u in (.89,2.34) for z in (1.39,5.04)] if dist(a,c)>2 else []
        elevation(a,c,lights)
    box(4.05,4.59,.98,4.21,-.82,.18,'stone','#918675')
    box(-5.55,4.26,-5.49,-5.06,7.11,7.34,'wood',CREAM)
    if not lod:
        for j in range(19):
            x=-5.24+j*.51
            box(x,x+.133,-5.46,-5.034,6.88,7.11,'wood',CREAM)
            box(x-.016,x+.15,-5.31,-5.04,6.79,6.9,'wood',WARM)
    f=Mesh()
    for u,w in [(-1.46,.38),(-.65,.78),(.16,.38)]:window(f,u,8.28,w,.99)
    house.add(f,at=(0,-5.1,0))
    # Elliptical balcony opening. Its deep soffit connects the recessed wall.
    for j in range(20):
        a,c=[pi*k/20 for k in (j,j+1)]
        l,z=-3.02-2.04*cos(a),5.32+1.32*sin(a)
        r,t=-3.02-2.04*cos(c),5.32+1.32*sin(c)
        house.poly([(l,-5.1,z),(r,-5.1,t),(r,-5.1,7.31),(l,-5.1,7.31)],'wall_shingle',STRAW)
        house.poly([(l,-5.1,z),(l,-3.87,z),(r,-3.87,t),(r,-5.1,t)],'paint',WARM)
    for x,X in [(-5.35,-5.06),(-.98,-.79)]:box(x,X,-5.1,-3.88,4.48,5.32,'wall_shingle',STRAW)
    box(-5.34,-.80,-5.11,-4.88,4.47,5.33,'wall_shingle',STRAW)
    box(-5.32,-.81,-5.12,-3.87,4.34,4.56,'wood',DARK)
    # Octagonal survey projection with a continuous clerestory strip.
    path=[(-5.35,-.52),(-6.71,-.93),(-7.26,-2.09),(-6.82,-3.30),(-5.36,-3.82)]
    for a,c in zip(path,path[1:]):
        L=dist(a,c)
        f=Mesh()
        f.box(0,L,0,.12,-.7,4.39,'wall_shingle',STRAW,'lr')
        for x in [L*.25,L*.75]:window(f,x,3.03,L*.5-.13,.64)
        f.box(-.054,L+.054,-.12,.03,4.18,4.39,'wood',CREAM)
        house.add(f,at=(*a,0),yaw=atan2(c[1]-a[1],c[0]-a[0]))
        house.poly([(*a,4.39),(*c,4.39),(-5.3,-2.15,4.65)],'roof_membrane',SLATE)
    # Shingled piers and slatted skirts support the wraparound porch.
    box(-5.38,7.14,-7.26,-5.09,.45,.65,'wood','#9d8c75')
    box(4.05,7.14,-5.09,.06,.451,.65,'wood','#9d8c75')
    # Miter returns on the diagonal hip over the south porch.
    for plane in [[(-5.55,-7.52,4.07),(7.39,-7.52,4.07),(3.94,-4.91,4.75),(-5.55,-4.91,4.75)],
                  [(7.39,-7.52,4.07),(7.39,.24,4.07),(3.94,.24,4.75),(3.94,-4.91,4.75)]]:
        underside=[(x,y,z-.13) for x,y,z in plane]
        house.poly(plane,'roof_asphalt',SLATE)
        house.poly(underside[::-1],'wood',WARM)
        for i in range(4):
            if plane[i][:2] in [(7.39,-7.52),(3.94,-4.91)] and plane[i-1][:2] in [(7.39,-7.52),(3.94,-4.91)]:continue
            house.poly([underside[i-1],underside[i],plane[i],plane[i-1]],'wood',CREAM)
    # Split the continuous beam at the roof hip. Its sloping top enters
    # the 130 mm roof by 25 mm, while the level base seats on the capitals.
    def hip_x(y):
        return 7.39 - (y+7.52)*3.45/2.61

    outline=[(-5.43,-7.38),(hip_x(-7.38),-7.38),(7.28,-7.38),
             (7.28,-6.90),(7.22,-6.90),(7.22,.04),(6.81,.04),
             (6.81,-6.90),(hip_x(-6.90),-6.90),(-5.43,-6.90)]
    base=[(x,y,3.73) for x,y in outline]
    cap=[(x,y,3.965+.68*min((y+7.52)/2.61,(7.39-x)/3.45)) for x,y in outline]
    # Front plane, hip corner fan, then side return. Share the seam vertices.
    for indices in [(0,1,8,9),(1,2,3),(1,3,4),(1,4,7),(1,7,8),(4,5,6,7)]:
        house.poly([cap[i] for i in indices],'wood',CREAM)
        house.poly([base[i] for i in reversed(indices)],'wood',CREAM)
    for i in range(len(outline)):
        house.poly([base[i-1],base[i],cap[i],cap[i-1]],'wood',CREAM)
    for x,X in [(-5.39,-3.26),(-1.11,.11),(2.79,3.91),(6.15,7.15)]:
        box(x,X,-7.27,-6.89,-.93,1.53,'wall_shingle',STRAW)
        box(x-.035,X+.035,-7.33,-6.86,1.53,1.6,'wood',CREAM)
    for a,c in [(.11,2.79),(3.91,6.15)]:
        box(a,c,-7.24,-7.04,1.47,1.55,'wood',CREAM)
        box(a,c,-7.25,-7.04,.54,.77,'wood',WARM)
        for k in range(1,16 if not lod else 6):
            x=a+(c-a)*k/(16 if not lod else 6)
            box(x-.027,x+.027,-7.18,-7.10,.77,1.47,'wood',CREAM)
        for k in range(6):
            x=a+(c-a)*k/6
            box(x,x+.25,-7.17,-7.03,-.86,.46,'wood',STRAW)
    for x,y in [(-5.21,-7.04),(-4.73,-7.04),(-1,-7.04),(-.12,-7.04),(2.95,-7.04),(3.71,-7.04),(6.31,-7.04),(6.97,-7.04),(6.97,-4.18),(6.97,-.21)]:
        if y>-7:
            box(x-.19,x+.19,y-.2,y+.2,-.89,1.6,'wall_shingle',STRAW)
        if lod:
            box(x-.11,x+.11,y-.11,y+.11,1.6,3.74,'wood',CREAM)
        else:
            house.tube((x,y,1.65),(x,y,3.58),.114,.089,12,'paint',CREAM)
            for z,h,w in [(1.59,.14,.15),(3.54,.1,.135),(3.64,.1,.17)]:
                box(x-w,x+w,y-w,y+w,z,z+h,'wood',CREAM)
    # Projecting portico, relief and handrails.
    house.poly([(-5.49,-7.58,4.05),(.03,-7.58,4.05),(-2.73,-7.58,4.96)],'paint',WARM)
    f=Mesh()
    f.extrude([(-.03,4.04),(2.73,4.94),(5.49,4.04),(5.49,4.15),(2.73,5.06),(-.03,4.15)],-7.64,-5.1,'roof_asphalt',SLATE)
    house.add(f,yaw=pi/2)
    if not lod:
        for k in range(-6,7):
            x=-2.73+k*.23;z=4.22+.23*cos(k*.62)
            house.tube((x,-7.59,max(4.14,z)),(x+.12,-7.6,max(4.25,z+.11)),.039,.02,6,'paint',CREAM)
    box(-2.83,-1.54,-5.17,-5.086,.65,3.11,'wood',CREAM)
    box(-2.73,-1.64,-5.18,-5.17,.67,3.01,'wood',DARK)
    box(-2.61,-1.76,-5.19,-5.18,1.52,2.83,'glass',GLASS)
    box(-1.76,-1.70,-5.27,-5.18,1.57,1.72,'metal','#ae9259')
    box(-2.88,-1.49,-5.36,-5.13,.654,.689,'stone','#aba090')
    for k in range(7):
        y=-7.26-k*.285
        box(-3.24,-1.13,y-.285,y,-.92,.65-(k+1)*.166,'wood','#c7b8a1','bd')
    for x in [-3.23,-1.14]:
        box(x-.08,x+.08,-9.26,-9.09,-.89,.42,'wood',CREAM)
        house.tube((x,-9.2,.39),(x,-7.13,1.59),.057,n=6,color=CREAM)
    for x in (-3.23,-1.14):
        box(x-.074,x+.074,-7.34,-7.16,-.86,1.64,'wood',CREAM)
    box(4.09,7.13,-.22,.05,-.67,1.48,'wall_shingle',WARM)
    box(6.95,7.12,-6.92,-.41,.49,1.46,'wall_shingle',WARM)
    m.add(house,yaw=radians(-75.26))
