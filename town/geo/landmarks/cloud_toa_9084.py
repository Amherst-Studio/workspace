"""Kendrick stucco house. Measured twin ridge levels and long shed dormers.
Found east and north details on https://gis.amherstma.gov/images/cards/4042.pdf
and https://ssl.cdn-redfin.com/photo/52/bigphoto/993/72087993_0.jpg
Inferred rear porch from sketch. Invented south and rear fenestration.
"""
NAME = "kendrick_timbered_entry"
IDS = ["toa-9084"]
WALL, TRIM, ROOF = "#e6d4ad", "#624e42", "#74503b"
GLASS, DOOR, STONE = "#464445", "#624738", "#898173"
FOOT = -.65
from math import radians, hypot, atan2
from mesh import Mesh


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box

    def plane(vertices, color=ROOF, thickness=.14, slot="roof_asphalt"):
        # Closed sloped panel with painted returns
        if sum(a[0]*p[1]-a[1]*p[0] for a,p in zip(vertices,vertices[1:]+vertices[:1])) < 0:
            vertices = vertices[::-1]
        low = [(x,y,z-thickness) for x,y,z in vertices]
        h.poly(vertices,slot,color)
        h.poly(low[::-1],"wood",TRIM)
        for j in range(len(low)):
            h.poly([low[j-1],low[j],vertices[j],vertices[j-1]],"wood",TRIM)

    def wall(a, end, top, openings=(), base=.32, finish="clapboard", tint=WALL):
        # Work along each elevation, leaving real holes in the siding
        u,v = end[0]-a[0],end[1]-a[1]
        length = hypot(u,v)
        f = Mesh()
        def rect(l,r,z,t,y,slot,col):
            if r-l>.003 and t-z>.003:
                f.poly([(l,y,z),(r,y,z),(r,y,t),(l,y,t)],slot,col)
        def trim(l,r,z,t,y=-.075,col=TRIM):
            f.box(l,r,y,.018,z,t,"wood",col)
        rect(0,length,FOOT if base<3 else base-.18,base,0,"concrete",STONE)
        cuts = {0.,length}
        for x,z,w,H,*_ in openings:
            cuts.update([x-w/2,x+w/2])
        for l,r in zip(sorted(cuts),sorted(cuts)[1:]):
            bot=base
            for x,z,w,H,*_ in sorted(openings,key=lambda o:o[1]):
                if abs((l+r)/2-x)<w/2:
                    rect(l,r,bot,z,0,finish,tint)
                    bot=z+H
            rect(l,r,bot,top,0,finish,tint)
        for x,z,w,H,*kind in openings:
            l,r,t=x-w/2,x+w/2,z+H
            door=kind and kind[0]=="door"
            rect(l,r,z,t,.092,"wood" if door else "glass",DOOR if door else GLASS)
            for e,s in [(l,1),(r,-1)]:
                f.poly([(e,0,z),(e,.092,z),(e,.092,t),(e,0,t)][::s],"wood",TRIM)
            for e,s in [(z,1),(t,-1)]:
                f.poly([(l,0,e),(r,0,e),(r,.092,e),(l,.092,e)][::s],"wood",TRIM)
            if lod:
                rect(l-.07,r+.07,t,t+.085,-.03,"wood",TRIM)
                if not door: rect(l,r,z+H*.48,z+H*.52,.05,"wood",TRIM)
                continue
            trim(l-.084,l+.022,z,t)
            trim(r-.022,r+.084,z,t)
            trim(l-.11,r+.11,t,t+.105,-.098)
            trim(l-.094,r+.094,z-.065,z+.012,-.13)
            if door:
                rect(l+.12,r-.12,z+.87,t-.14,.065,"glass",GLASS)
                for e in (l+.11,r-.14):
                    f.box(e,e+.03,.025,.072,z+.86,t-.12,"wood",TRIM)
                for e in (z+.84,t-.15):
                    f.box(l+.098,r-.098,.022,.076,e,e+.036,"wood",TRIM)
                for e in (l+.1,x+.03):
                    f.box(e,e+w*.35,.054,.09,z+.14,z+.69,"wood",DOOR)
                f.tube((r-.083,.09,z+.97),(r-.083,-.064,z+.97),.029,.045,8,"metal","#9b8254")
            else:
                for e in (l+.02,r-.055):
                    f.box(e,e+.035,.024,.09,z,t,"wood",TRIM)
                f.box(l,r,.014,.084,z+.48*H,z+.52*H,"wood",TRIM)
                if kind:
                    f.box(x-.014,x+.014,.033,.068,z,t,"wood",TRIM)
                    for e in (.25,.75):
                        f.box(l,r,.04,.08,z+e*H-.014,z+e*H+.014,"wood",TRIM)
        h.add(f,(*a,0),atan2(v,u))

    # Side attics run below the raised middle ridge, with shed extensions both ways.
    def sheet(l,r,y,z,t,k):
        plane([(l,y,z),(r,y,z),(r,t,k),(l,t,k)])
    sheet(-7.89,8.92,-5.72,4.15,-1.81,7.99)
    sheet(-7.89,8.92,-1.81,7.99,1.95,4.28)
    sheet(-7.9,8.97,1.89,4.32,4.21,4.11)
    sheet(-7.9,-1.06,4.16,4.12,7.59,3.58)
    sheet(-5.21,5.27,-1.87,7.94,-.53,9.11)
    sheet(-5.21,5.27,-.53,9.11,.61,7.98)
    sheet(-5.17,5.22,-5.54,6.51,-1.85,7.93)
    sheet(-4.43,4.63,.6,7.98,4.24,6.5)
    def group(x,z,w=.91):
        return [(x+dx,z,w,1.48,"sash") for dx in (-w-.19,0,w+.19)]
    wall((-7.65,-5.36),(1.8,-5.36),4.36,group(2.15,1.65)+group(6.34,1.65),.38,"stucco")
    wall((5.22,-5.46),(8.67,-5.46),4.35,group(1.69,1.39,.82),.33,"stucco")
    wall((1.8,-6.52),(5.22,-6.52),4.43,[(1.69,.94,1.06,2.1,"door")],.82,"stucco")
    wall((1.8,-5.36),(1.8,-6.52),4.38,[],.28,"stucco")
    wall((5.22,-6.52),(5.22,-5.46),4.38,[],.28,"stucco")
    wall((-4.91,-5.2),(4.91,-5.2),6.505,[(x,4.71,.8,1.36,"sash") for x in (.78,1.78,5,6)],4.33,"stucco")
    wall((4.42,3.94),(-4.22,3.94),6.51,[(x,4.7,.83,1.3) for x in (1.6,2.67,5.61,6.68)],4.02,"stucco")
    for s in (-1,1):
        x=4.91*s
        h.poly([(x,-5.2,4.48),(x,-1.81,7.85),(x,-5.2,6.48)][::s],"stucco",WALL)
        h.poly([(x,-1.81,7.81),(x,.61,5.35),(x,.61,7.84),(x,-.53,8.99)][::s],"stucco",WALL)
        u=-4.22 if s<0 else 4.42
        h.poly([(u,.61,5.35),(u,1.95,4.1),(u,3.94,4.02),(u,3.94,6.51),(u,.61,7.84)][::s],"stucco",WALL)
        left,right=sorted((u,x))
        h.poly([(right,.61,5.35),(left,.61,5.35),(left,.61,7.84),(right,.61,7.84)],"stucco",WALL)
        x=8.67 if s>0 else -7.65
        l,r=(-5.46,1.62) if s>0 else (-5.36,1.49)
        wall((x,l if s>0 else r),(x,r if s>0 else l),4.25,[(3.65,1.45,1.4,1.42)],.17,"stucco")
        h.poly([(x,l,4.25),(x,r,4.25),(x,r,4.53),(x,-1.81,7.88)][::s],"stucco",WALL)
        box(x-.09,x+.09,-2.56,-1.08,5.24,6.82,"wood",TRIM)
        for y in (-2.14,-1.49):
            box(x-.11,x+.11,y-.279,y+.279,5.36,6.71,"glass",GLASS)
    wall((8.67,1.62),(6.96,1.62),4.48,[],.31,"stucco")
    wall((6.96,1.62),(6.96,3.95),4.16,[(1.28,.71,1,2.1,"door")],.38,"stucco")
    wall((6.96,3.95),(-5.06,3.95),4.11,[(x,1.51,.87,1.38) for x in (1.55,4.54,7.98,9.1)]+[(6.13,.77,1,2.1,"door")],.3,"stucco")
    wall((-5.06,3.95),(-5.06,1.49),4.15,[],.29,"stucco")
    wall((-5.06,1.49),(-7.65,1.49),4.16,[],.31,"stucco")
    # Screen porch, deck and recessed service landing
    for x in (-7.52,-5.14,-1.37):
        for y in (4.04,7.17):
            box(x-.085,x+.085,y-.085,y+.085,FOOT,3.54 if y>5 else 4.008,"wood",TRIM)
    box(-7.65,-1.22,4.08,4.17,3.8,4.035,"wood",TRIM)
    for u in (-7.52,-5.14,-1.37):
        box(u-.09,u+.09,4,7.25,3.39,3.525,"wood",TRIM)
    box(-7.64,4.43,3.96,7.34,.49,.74,"wood",TRIM)
    box(-7.64,-5.06,1.5,3.96,.49,.74,"wood",TRIM)
    box(6.97,8.66,1.63,3.94,FOOT,.7,"wood",STONE)
    box(8.41,8.58,3.68,3.85,.7,4.05,"wood",TRIM)
    # Projecting east entry
    for x in (1.8,5.22):
        box(x-.04,x+.04,-6.49,-5.19,4.35,4.51,"wood",TRIM)
    for x in (1.51,5.51):
        plane([(x,-6.76,4.36),(3.51,-6.76,6.25),(3.51,-4.41,6.25),(x,-4.41,4.36)])
    h.poly([(1.8,-6.52,4.43),(5.22,-6.52,4.43),(3.51,-6.52,6.09)],"stucco",WALL)
    for x in (2.38,4.64):
        box(x-.29,x+.29,-6.61,-6.51,2.04,3.16,"wood",TRIM)
        box(x-.076,x+.076,-6.73,-6.6,2.39,2.74,"metal","#372f29")
        box(x-.06,x+.06,-6.75,-6.71,2.45,2.63,"lit_glass","#efddb9")
    box(2.87,4.14,-6.62,-6.5,3.31,3.65,"wood",TRIM)
    box(1.72,5.3,-6.64,-6.5,4.28,4.45,"wood",TRIM)
    for x,t in ((2.57,5.19),(3.51,6.04),(4.45,5.19)):
        h.tube((3.51,-6.59,4.4),(x,-6.59,t),.095,n=5,slot="wood",color=TRIM)
    # Long fieldstone cheek under the left-hand group
    box(-.68,1.81,-7.335,-6.45,FOOT,.91,"stone",STONE)
    box(-.76,1.7,-7.414,-6.41,.91,1,"stone","#a79e8d")
    for x in (-4.11,-1.75):
        box(x-.41,x+.41,-5.441,-5.35,.15,.79,"wood",TRIM)
        box(x-.34,x+.34,-5.468,-5.43,.21,.71,"glass",GLASS)
        box(x-.026,x+.026,-5.49,-5.44,.19,.733,"wood",TRIM)
    if not lod:
        courses=((-0.63,-.19,.09,.62,1.06,1.49,1.83,2.22,2.55),
                 (-.63,-.32,.23,.54,.93,1.32,1.67,2.19,2.55),
                 (-.63,-.11,.34,.78,1.21,1.59,1.98,2.55),
                 (-.63,-.35,.05,.49,.86,1.28,1.81,2.07,2.55))
        for j,row in enumerate(courses):
            for k,(l,r) in enumerate(zip(row,row[1:])):
                z=.015+j*.218
                v=-7.349-.012*((j+2*k)%3)
                q=[(l+.052,z),(r-.064,z+.015),(r-.012,z+.091),
                   (r-.046,z+.191),(l+.085,z+.204),(l+.009,z+.139)]
                face=[(x,v,t) for x,t in q]
                h.poly(face,"stone",("#827966","#938970","#786f60","#8f826e")[(k+3*j)%4])
                for a,c in zip(face,face[1:]+face[:1]):
                    h.poly([a,(a[0],-7.32,a[2]),(c[0],-7.32,c[2]),c],"stone",STONE)
    box(1.81,5.19,-7.34,-6.53,FOOT,.92,"stone",STONE)
    for j in range(5):
        box(2.64,4.34,-7.64-.3*j,-7.34-.3*j,FOOT,.742-j*.178,"concrete","#a59e91")
    for x in (2.72,4.26):
        h.tube((x,-8.77,.99),(x,-7.3,1.82),.028,n=7,slot="metal",color=TRIM)
        for j in range(5):
            h.tube((x,-8.74+.31*j,.025+.178*j),(x,-8.74+.31*j,1.01+.175*j),.021,n=6,slot="metal",color=TRIM)
    for x in (-7.44,8.52):
        h.tube((x,-5.58,-.46),(x,-5.58,4.12),.056,n=8,slot="metal",color=TRIM)
    box(-2.62,-1.83,-1.44,-.72,7.96,9.59,"brick","#a47257")
    # Deep lintel across the north triple and diamond light in the entry leaf
    box(5.47,8.32,-5.55,-5.45,3.12,3.58,"wood",TRIM)
    box(2.99,3.99,-6.57,-6.49,1.02,3.01,"wood",DOOR)
    h.poly([(3.49,-6.584,2.31),(3.69,-6.584,2.54),(3.49,-6.584,2.77),(3.29,-6.584,2.54)],"glass","#202430")
    for x in (2.72,4.26):
        h.tube((x,-7.3,1.82),(x,-6.55,1.82),.032,n=8,slot="metal",color=TRIM)
        h.tube((x,-7.3,.91),(x,-7.3,1.82),.029,n=8,slot="metal",color=TRIM)
    for l,r in ((1.7,2.57),(4.4,5.28)):
        box(l,r,-7.42,-6.55,.92,1,"stone","#aca493")
    # Stairs down from the deck and covered side exit
    for j in range(4):
        x=4.43+j*.33
        l=.74-(j+1)*.175
        r=.74-(j+1)*.187
        tread=[(x,4.74,l),(x+.33,4.74,l),(x+.33,5.94,r),(x,5.94,r)]
        h.poly(tread,"wood",STONE)
        for a,c in zip(tread,tread[1:]+tread[:1]):
            h.poly([(*a[:2],FOOT),(*c[:2],FOOT),c,a],"wood",STONE)
        box(7.18,8.45,3.94+j*.31,4.25+j*.31,FOOT,.53-j*.17,"concrete",STONE)
    for x in (-.97,1.36,4.32):
        for y in (4.12,7.21):
            box(x-.072,x+.072,y-.072,y+.072,FOOT,1.68,"wood",TRIM)
    for z in (.89,1.62):
        box(-7.54,4.34,7.16,7.24,z,z+.075,"wood",TRIM)
        box(-7.56,-7.48,1.55,7.17,z,z+.075,"wood",TRIM)
    if not lod:
        for j in range(68):
            x=-7.4+j*.17
            box(x-.019,x+.019,7.18,7.22,.96,1.62,"wood",TRIM)
        for x in (5.76,6.19,7.52,7.97):
            h.tube((x,-5.55,3.35),(x,-5.58,3.35),.044,n=6,slot="metal",color="#362d23")
        for j in range(1,8):
            x=3+j*.122
            box(x-.006,x+.006,-6.58,-6.566,1.03,2.99,"wood","#503d31")
        h.tube((3.88,-6.54,1.9),(3.88,-6.69,1.9),.045,n=8,slot="metal",color="#877147")
    m.add(h,yaw=radians(102.35))
