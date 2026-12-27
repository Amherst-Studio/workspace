"""Pray corner. The white membrane rises gently towards the longitudinal seam."""
from math import radians,pi,sin,cos
from mesh import Mesh

NAME='cloud_toa_10088'
IDS=['toa-10088']
WHITE='#e7e5de'
RED='#835662'
FRAME='#adaeab'
WOOD='#271319'
CAP='#504e4a'
GLASS='#292e34'


def build(b,lod,m,pieces):
    q=Mesh()
    B=q.box
    # Stepped end returns. West storefront faces local -Y.
    for a,c,y,v,h in [(-15.47,14.86,-8.09,7.918,4.44),(-16.24,-15.46,-8.1,-2.27,4.46),(14.85,15.84,-8.1,5.29,4.45)]:
        B(a,c,y,v,-1.2,h,'brick',WHITE)
    for a,c,lo,hi in [(-15.47,14.86,-8.22,8.07),(-16.24,-15.47,-8.22,-2.27),(14.86,15.84,-8.22,5.29)]:
        for y,v in [(lo,min(hi,0)),(0,hi)]:
            if v<=y:
                continue
            z,h=5.22-abs(y)*.1,5.22-abs(v)*.1
            q.poly([(a,y,z),(c,y,z),(c,v,h),(a,v,h)],'roof_membrane','#dddcd5')
    # Masonry end parapets and low east coping.
    for x,y,v in [(-16.16,-8.09,-2.27),(-15.38,-2.28,7.94),(15.75,-8.08,5.29),(14.77,5.28,7.93)]:
        B(x-.086,x+.086,y,v,4.37,5.21,'brick',WHITE)
        B(x-.116,x+.116,y-.01,v+.01,5.19,5.28,'metal',CAP)
        B(x-.101,x+.101,y+.01,v-.01,3.18,3.35,'paint',RED)
    for a,c,y in [(-16.25,-15.35,-2.27),(14.69,15.84,5.29)]:
        B(a,c,y-.09,y+.09,4.35,5.26,'brick',WHITE)
    B(-15.48,14.9,7.78,7.95,4.36,4.71,'brick',WHITE)
    B(-15.53,14.96,7.75,8.01,4.69,4.78,'metal',CAP)
    B(-15.45,14.85,7.9,7.985,3.18,3.35,'paint',RED)
    B(-13.11,-12.39,3.43,4.06,4.59,7.36,'brick','#956349')
    B(-13.17,-12.33,3.37,4.12,7.34,7.51,'brick','#744936')
    for x,y,h in [(6,-.12,6.35),(12,1,5.66)]:
        B(x-.33,x+.33,y-.31,y+.31,4.96,h-.11,'metal','#93918a')
        B(x-.4,x+.4,y-.38,y+.38,h-.13,h,'metal',CAP)
    # Deep red fascia below the narrow shingled brow.
    B(-16.25,15.86,-8.395,-8.05,3.54,4.17,'metal_panel',RED)
    q.poly([(-16.3,-8.44,4.16),(15.91,-8.44,4.16),(15.91,-8.02,4.79),(-16.3,-8.02,4.79)],'roof_asphalt','#716358')
    B(-16.31,15.92,-8.11,-7.89,4.76,4.85,'metal',FRAME)
    B(-16.205,15.818,-8.067,-7.8,4.39,4.78,'brick',WHITE)
    if not lod:
        for i in range(4):
            y=-8.44+i*.094
            B(-16.28,15.89,y-.02,y+.035,4.17+i*.141,4.209+i*.141,'wood','#574c46')
    # Entrance positions inferred from the two clear breaks in the railing.
    def bay(a,c,door=None):
        low=.073 if door==0 else -.067 if door==1 else .23
        mid=a+1.16 if door==0 else c-1.16 if door==1 else (a+c)/2
        for i,(l,r) in enumerate([(a,mid),(mid,c)]):
            z=low if i==door else .23
            B(l+.006,r-.006,-8.148,-8.076,z,3.49,'glass',GLASS if i else '#31363e')
            B(l+.034,r-.034,-8.235,-8.13,z,z+(.18 if i==door else .075),'metal',FRAME)
            if i==door:
                B(l,r,-8.32,-8.09,-.32,z+.014,'concrete','#bcb7af')
                if not lod:
                    B(l+.12,r-.12,-8.262,-8.14,2.11,2.19,'metal','#68645c')
                    k=r-.12 if i==0 else l+.12
                    q.tube((k,-8.33,.84),(k,-8.33,1.22),.019,slot='metal',color=FRAME)
                    for h in (.84,1.22):
                        q.tube((k,-8.33,h),(k,-8.14,h),.019,slot='metal',color=FRAME)
            elif not lod:
                B(l+.05,r-.05,-8.176,-8.139,1.03,1.068,'metal','#393735')
        for x in (a,mid,c):
            B(x-.036,x+.036,-8.226,-8.139,low-.005,3.51,'metal',FRAME)
        B(a-.04,c+.04,-8.24,-8.144,2.22,2.28,'metal',FRAME)
    runs=[(-15.75,-12.54),(-12.2,-8.9),(-8.55,-5.38),(-5.04,-1.71),(-1.34,1.95),(2.32,5.7),(6.07,9.06),(9.42,12.5),(12.86,15.41)]
    for i,(a,c) in enumerate(runs):
        bay(a,c,{4:0,6:1}.get(i))
        if i in (4,5):
            q.poly([(a,-8.93,3.08),(c,-8.93,3.08),(c,-8.19,3.58),(a,-8.19,3.58)],'paint','#4e5145')
            B(a,c,-8.37,-8.15,3.465,3.563,"metal",CAP)
            B(a,c,-8.96,-8.9,2.96,3.1,'paint','#474b40')
            if not lod:
                for j in range(15):
                    x=a+(c-a)*(j+.5)/15
                    q.tube((x,-8.977,2.988),(x,-8.917,2.988),.112,n=10,color='#45483e')
                for x in (a+.59,c-.59):
                    B(x-.072,x+.072,-8.444,-8.32,4.025,4.204,"metal",CAP)
                    q.tube((x,-8.38,4.131),(x,-9.26,4.45),.032,slot='metal',color=CAP)
                    q.tube((x,-9.26,4.45),(x,-9.17,4.27),.074,.136,slot='metal',color=FRAME)
    if not lod:
        # Pale lattice behind the second awning.
        for i in range(17):
            x=4.08+.092*i
            for sign in (1,-1):
                v=min(.71, (5.63-x if sign>0 else x-4.04))
                if v>.03:
                    q.tube((x,-8.188,.32),(x+sign*v,-8.188,.32+v),.016,n=5,color=FRAME)
    # At the two breaks in the screen, taper to the 1.5 m ground profile.
    for x,z,heights in [(-.76,.087,(-.038,-.025,-.009)),(8.48,-.053,(-.135,-.128,-.123))]:
        toe=[(x+dx,-9.59,h+.004) for dx,h in zip((-.74,0,.74),heights)]
        sill=[(p[0],-8.32,z) for p in toe]
        for i in (0,1):
            q.poly([toe[i],toe[i+1],sill[i+1]],"concrete","#b5afa7")
            q.poly([toe[i],sill[i+1],sill[i]],"concrete","#b5afa7")
        for a,c in ((sill[0],toe[0]),(toe[0],toe[1]),(toe[1],toe[2]),(toe[2],sill[2])):
            q.poly([(*a[:2],-.34),(*c[:2],-.34),c,a],"concrete","#ada396")
    # Free standing board screens. Leave both paths to the pavement open.
    def screen(x,y,n,yaw):
        s=Mesh()
        for z in (.14,.87):
            s.box(0,n,-.052,.052,z,z+.088,'wood',WOOD)
        count=round(n/1.91)
        for i in range(1 if yaw else 0,count+1):
            u=i*n/count
            s.box(u-.067,u+.067,-.068,.068,-.45,1.06,'wood',WOOD)
            if not lod:
                s.box(u-.092,u+.092,-.092,.092,1.04,1.1,'wood','#624d43')
        if not lod:
            for i in range(int(n/.172)):
                u=.09+i*.172
                s.box(u-.076,u+.076,-.098,-.046,.026,.909,'wood',WOOD if i%3 else '#29151c')
        q.add(s,(x,y,0),yaw)
    for a,c in [(-12,-1.81),(.31,5.76),(9.67,15.34)]:
        screen(a,-11.03,c-a,0)
        for x in (a,c):
            screen(x,-11.03,2.6,pi/2)
    # Three shallow service projections on the parking side.
    for x,y in [(-9.76,9.32),(.45,9.31),(13.7,9.31)]:
        B(x-1.15,x+1.15,7.89,y,2.62,2.78,'metal_panel',FRAME)
        B(x-1.19,x+1.19,7.84,y+.042,2.77,2.84,'metal',CAP)
        sill = -.072 if x==.45 else -.112
        B(x-.62,x+.62,7.91,8.04,sill-.01,2.28,'metal','#777976')
        B(x-.69,x+.69,7.94,8.105,2.24,2.34,'metal',FRAME)
        B(x-.66,x+.66,7.904,8.22,-.41,sill,'concrete','#aaa296')
        if not lod:
            B(x+.4,x+.47,8.02,8.135,.76,1.06,'metal',CAP)
            B(x-.26,x+.26,8.14,8.48,2.566,2.63,'lit_glass','#deded1')
    m.add(q,yaw=radians(-97.55))
