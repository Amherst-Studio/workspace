"""Wendy's, Hadley. Edge 6 and the glazed east corner from the local photo.
Measured sloping membrane, east blade and kitchen equipment. Drive-through
openings and north return door checked against the walk view. See out/research/ma-113599_901507.md.
"""
import math
from mesh import Mesh
from letters import sign

NAME = 'hadley_corner_dining'
IDS = ['ma-113599_901507']


def build(b, lod, m, pieces):
    brick, charcoal, white = '#ca7213', '#080501', '#dadbd8'
    glass, steel, silver = '#242f30', '#36383b', '#acaeaa'
    ring = b['ring']
    # White roof drains to the drive. The west service enclosure is lower.
    roof = [ring[0],(-8.33,6.17),(-8.69,1.47),(-12.35,1.75),*ring[4:]]
    def deck(x,y):
        return 4.23+.0181*((x+12.89)*.07559+(y+5.38)*.99714)
    m.poly([(x,y,deck(x,y)) for x,y in roof],'roof_membrane','#e2dfd9')
    for i,(a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        wall = Mesh()
        def box(x0,x1,y0,y1,z0,z1,slot,color):
            # Ends abut the perpendicular wall, with its end cap concealed.
            hide = ''
            if x0 == 0 and y0 == 0:
                hide += 'l'
            if x1 == length and y0 == 0 and i not in (0,2,3):
                hide += 'r'
            if z0 < -.4:
                hide += 'd'
            if z1 == top-.09:
                hide += 'u'
            wall.box(x0,x1,y0,y1,z0,z1,slot,color,skip=hide)
        length = math.dist(a,c)
        angle = math.atan2(c[1]-a[1],c[0]-a[0])
        top = 4.85 if i in [0,3,4,5,12,13] else 4.98
        # The gap between the two stepped north runs stays open.
        if i in [1,2]:
            box(0,length,0,.16,-.41,2.68,'block','#876854')
            box(-.015,length+.015,-.02,.18,2.68,2.74,'paint',steel)
            m.add(wall,(*a,0),angle)
            continue
        start = 0
        if i==10:
            top=5.01
        if i==0:
            box(7.04,10.72,0,.18,-.44,3.51,'block','#9e765f')
            box(10.72,length,0,.18,-.44,2.68,'block','#876854')
            length=7.04
        openings=[]
        if i==6:
            openings=[(.48,1.8,.42,2.81,False),(2.49,5.73,-.162,2.81,True)]
        if i==7:
            openings=[(.58,9.67,.27,4.46,False)]
        if i==8:
            openings=[(1.12,2.83,.79,2.98,False),(3.33,5.11,.79,2.98,False),
                      (5.58,7.31,.79,2.98,False)]
        if i==11:
            openings=[(.28,2.08,.025,2.88,True)]
        if i==12:
            openings=[(.89,2.33,.85,2.82,False)]
        if i==4:
            openings=[(3.5,5.03,1.01,2.42,False),(11.8,14.3,1,2.42,False)]
        if i==0:
            openings=[(2.1,3.58,.84,2.77,False)]
        for left,right,sill,head,door in openings:
            box(start,left,0,.32,-.47,top-.09,'brick',brick)
            box(left,right,0,.32,-.47,sill-.045 if door else sill,'brick',brick)
            box(left,right,0,.32,head,top-.09,'brick',brick)
            start=right
            box(left+.01,right-.01,.165,.21,sill+.009,head-.01,'glass',glass)
            count = 8 if i==7 else (4 if i==6 and door else 2)
            for k in range(count+1):
                x=left+.045+(right-left-.09)*k/count
                box(x-.039,x+.039,.061,.17,sill,head,'metal',charcoal)
            for z in [sill,head-.08]+([sill+2.08] if door else [3.23] if i==7 else []):
                box(left+.013,right-.013,.04,.16,z+.007,z+.075,'paint',charcoal)
            if door:
                mid=(left+right)/2
                # Approaches slope across each opening and back to the door.
                # Interpolate toe and track independently, in local wall coordinates.
                if i==6:
                    toe=(-.174,-.205)
                    track=(-.166,-.195)
                else:
                    toe=(-.020,.007)
                    track=(-.005,.023)
                A,B=(left+.01,-.65,toe[0]),(right-.01,-.65,toe[1])
                C,D=(right-.01,.155,track[1]),(left+.01,.155,track[0])
                for face in [(A,B,C),(A,C,D),(A,(left+.01,-.65,-.37),(right-.01,-.65,-.37),B),
                             (A,D,(left+.01,.155,-.37),(left+.01,-.65,-.37)),
                             (B,(right-.01,-.65,-.37),(right-.01,.155,-.37),C)]:
                    wall.poly(face,'concrete','#b4ab9b')
                wall.poly([D,C,(right-.01,.155,sill+.02),(left+.01,.155,sill+.02)],'metal',steel)
                if not lod:
                    for x in [mid-.11,mid+.11]:
                        box(x-.021,x+.021,-.065,.16,sill+.8,sill+1.34,'metal',silver)
                        box(x-.1,x+.1,.003,.074,sill+1.95,sill+2.075,'metal',steel)
                    box(left+.03,right-.03,.018,.141,sill+.09,sill+.19,'metal',steel)
            elif i==4:
                box(left-.13,right+.13,-.63,.08,2.64,2.82,'metal_panel',steel)
                box(left-.07,right+.07,-.24,.09,.94,1,'metal',silver)
                if not lod:
                    for x in [left+.09,right-.09]:
                        box(x-.037,x+.037,-.14,0,2.45,2.65,'metal',charcoal)
        box(start,length,0,.32,-.47,top-.09,'brick',brick)
        wall.box(0,length,-.055,.35,top-.09,top,'metal',steel,skip='d')

        if i in [6,7]:
            box(-.08,length+.08,-.58,.34,top-.32,top+.02,'metal_panel',charcoal)
            box(.03,length-.03,-.12,.025,2.81 if i==6 else 3.75,top-.32,'metal_panel',charcoal)
            if not lod:
                for j in range(10 if i==6 else 4):
                    z=(2.9 if i==6 else 3.84)+j*.155
                    box(.05,length-.05,-.225,-.1,z,z+.08,'paint','#060401')
            text=Mesh()
            h=.72 if i==6 else .65
            width=sign(text,"Wendy's",0,0,0,h,depth=.155,color=white,lod=lod)
            text.v=[(x+.21*z,y,z) for x,y,z in text.v]
            cx=2.94 if i==6 else 6.06
            cz=3.43 if i==6 else 3.93
            wall.add(text,(cx,-.23,cz))
            wall.tube((cx+width/2+.52,-.23,cz+.31),(cx+width/2+.52,-.39,cz+.31),
                      .323,n=16,color='#bf2732')
        if i==6 and not lod:
            # Short guard beside the recessed entrance, clear of both leaves.
            for j in range(15):
                x=.16+j*.145
                r=.029 if j%7==0 else .014
                low=-.36 if j%7==0 else -.06
                wall.tube((x,-.57,low),(x,-.57,.83),r,n=6,color=charcoal)
            for z in [-.055,.8]:
                box(.13,2.23,-.596,-.544,z,z+.043,'metal',charcoal)
            box(5.96,6.16,-.11,.03,2.46,2.68,'paint','#842721')
        if i==4 and not lod:
            for x in [2.58,10.58]:
                box(x,x+.41,-.08,.07,.59,1.05,'metal_panel',steel)
                wall.tube((x+.2,-.063,1.03),(x+.2,-.063,2.82),.026,color=silver)
            for x in [1.6,18.72]:
                box(x,x+.14,-.12,.015,-.4,4.73,'metal','#5b382c')
            box(.1,length-.1,-.021,.016,3.89,4.03,'brick','#9d5029')
        if i==7:
            for z,h in [(.16,.74),(2.8,3.39)]:
                box(.04,3.98,-.23,.06,z,h,'metal_panel',white)
            for x in [.04,3.42]:
                box(x,x+.56,-.23,.06,.74,2.8,'metal_panel',white)
            if not lod:
                for x in [1.25,2.52]:
                    box(x,x+.017,-.237,-.226,2.81,3.38,'paint','#999a96')
        if i==8:
            box(1,10.54,-.19,.06,3.04,4.83,'metal_panel',charcoal)
            box(7.61,10.55,-.21,.09,.31,3.04,'metal_panel',white)
            if not lod:
                for j in range(7):
                    z=3.62+j*.149
                    box(1.02,10.53,-.25,-.18,z,z+.067,'metal',steel)
                for z in [1.21,2.11]:
                    box(7.63,10.54,-.219,-.205,z,z+.02,'paint',silver)
            sign(wall,'QUALITY IS OUR RECIPE.',5.8,-.2,3.14,.297,color=silver,lod=lod)
        if i in (9,10):
            box(.22 if i==9 else 0,length,-.15,.012,.32,3.03,'metal_panel',white)
        if i in (9,10,11):
            box(.24 if i==9 else 0,length,-.18,.025,3.04,4.79,'metal_panel',charcoal)
            if not lod:
                for j in range(7):
                    z=3.62+j*.149
                    box(.28 if i==9 else .012,length-.012,-.238,-.167,z,z+.067,'metal',steel)
        if not lod and i in [0,3,4,6,8]:
            for x in ([1.24,7.59,16.4] if i==4 else [.28]):
                box(x,x+.24,-.14,.015,2.78,3.07,'metal',steel)
                box(x+.021,x+.22,-.128,-.043,2.73,2.78,'paint',white)
        m.add(wall,(*a,0),angle)
    kitchen=Mesh()
    box=kitchen.box
    box(3.51,3.77,7.14,11.84,-.45,4.84,'brick',brick)
    box(.01,3.74,7.04,7.28,-.45,4.84,'brick',brick)
    box(-2.66,3.58,7.16,11.83,2.56,2.71,'roof_membrane','#aba69d')
    box(-.1,.14,7.17,11.82,2.63,3.48,'block','#8c7360')
    # High thin blade over the eastern dining room.
    box(22.23,23.47,6.85,12.42,4.29,5.9,'metal_panel',white)
    box(22.18,23.52,6.8,12.47,5.9,5.99,'metal',silver)
    for x,y,w,d,h in [(8.65,7.68,3.04,2.17,5.81),(11.53,6.8,1.92,1.57,5.52),
                      (19.24,6.45,3.2,2.54,5.76),(9.16,1.6,1.12,1.2,5.55)]:
        box(x-w/2,x+w/2,y-d/2,y+d/2,4.24,h-.09,'metal_panel','#a7a59b')
        box(x-w/2-.045,x+w/2+.045,y-d/2-.045,y+d/2+.045,h-.09,h,'metal','#cacbc1')
        if not lod:
            for s in [-.22,.22]:
                kitchen.tube((x+s*w,y,h),(x+s*w,y,h+.05),w*.174,n=12,color=steel)
            for j in range(6):
                z=h-.83+j*.102
                box(x-w*.43,x+w*.43,y-d*.5-.034,y-d*.5+.01,z,z+.05,'paint',steel)
    for x,y in [(2.95,2.1),(7.86,3.41),(10.63,5.54),(11.72,2.37)]:
        kitchen.tube((x,y,4.23),(x,y,5.08),.24,n=10,slot='metal',color=silver)
        kitchen.tube((x,y,5.08),(x,y,5.18),.36,n=10,color=charcoal)
    if not lod:
        for y in [1.5,5]:
            box(-.14,.06,y,y+.13,-.4,4.69,'metal','#594538')
        box(-.18,.02,3.68,4.68,.64,1.68,'metal_panel',silver)
        for j in range(8):
            box(-.21,-.17,3.71,4.65,.75+j*.1,.79+j*.1,'metal',steel)
    m.add(kitchen,(*ring[4],0),-.07565852)
