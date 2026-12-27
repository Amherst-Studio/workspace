"""Amity double porch. See out/research/toa-9393.md for the evidence by side."""
from mesh import Mesh
from math import radians

NAME='cloud_toa_9393'
IDS=['toa-9393']


def build(b,lod,m,pieces):
    h=Mesh()
    trim,lap,roof,dark='#f2f2eb','#dce0e3','#625f5b','#24292a'

    def skin(q,col=roof,thick=.14):
        p=[(x,y,z-thick) for x,y,z in q]
        h.poly(q,'roof_asphalt',col)
        h.poly(p[::-1],'wood',trim)
        for j in range(len(q)):
            h.poly([p[j-1],p[j],q[j],q[j-1]],'paint',trim)

    # Main hip with four intersecting gables. Lower the wall on the
    # southwest to pick up the enclosed portion of the veranda.
    h.box(-4.37,6.02,-6.59,4.32,-1.73,.78,'stone','#878175')
    h.box(-4.37,6.02,-6.59,4.32,.78,6.98,'clapboard',lap)
    corners=[(-4.64,-6.76),(6.29,-6.76),(6.29,4.58),(-4.64,4.58)]
    for i,a in enumerate(corners):
        v=corners[(i+1)%4]
        skin([(*a,7.05),(*v,7.05),(.85,-.77,10.56)])
    def gable(l,r,y,Y,c,e,z):
        for v in (y,Y):
            q=[(l,v,e),(r,v,e),(c,v,z)]
            h.poly(q if v==y else q[::-1],'clapboard',lap)
        for x in (l,r):
            a=x+(-.23 if x<c else .23)
            toe=e-.23*(z-e)/abs(x-c)
            q=[(a,y-.27,toe+.12),(c,y-.27,z+.12),(c,Y+.21,z+.12),(a,Y+.21,toe+.12)]
            skin(q if x<c else q[::-1])
            h.tube((a,y-.29,toe+.055),(c,y-.29,z+.055),.11,n=6,color=trim)
    gable(-4.35,1.13,-6.69,-1.42,-1.51,6.94,9.24)
    h.box(-4.35,1.13,-6.69,-6.58,3.87,6.94,'clapboard',lap)
    # Transverse ridge through the attic.
    for v in (-3.99,1.81):
        a=[(-4.61,v,6.99),(6.28,v,6.99),(6.28,-.89,9.64),(-4.61,-.89,9.64)]
        skin(a if v<0 else a[::-1])
    for x in (-4.37,6.02):
        p=[(x,-3.94,6.93),(x,1.71,6.93),(x,-.89,9.54)]
        h.poly(p if x>0 else p[::-1],'clapboard',lap)
    h.box(1.32,1.91,.54,1.14,8.71,10.86,'brick','#9f6652')
    h.box(1.26,1.97,.48,1.2,10.86,11,'stone','#a89382')
    # Garden wing steps down over the bank.
    h.box(-6.2,.59,3.35,11.36,-2.92,.74,'stone','#807b72')
    h.box(-6.2,.59,3.35,11.36,.74,3.24,'clapboard','#d5d5ce')
    gable(-6.2,.59,3.35,11.36,-2.69,3.24,5.62)
    h.box(-4.38,-.65,-9.32,-6.59,-1,.79,'stone','#858177')
    # Meet each roof plane 15 mm inside its 140 mm skin.
    def west_head(y):
        return 3.77 + .46*(y+9.61)/3.20 - .125

    h.extrude([(-9.32,.79),(-6.59,.79),(-6.59,west_head(-6.59)),
               (-9.32,west_head(-9.32))],-4.38,-.65,'clapboard',lap)
    h.box(-.65,6.84,-9.31,-6.59,-.63,.73,'wood','#ada99f')
    h.box(-.65,6.84,-9.31,-6.59,.73,.795,'wood','#83786a')
    # Mitre the canopy at the return. The common diagonal splits the
    # east enclosure head into a small front triangle and a sloping quad.
    elbow = (6.01,-6.41,4.23)
    corner = (7.05,-9.61,3.77)
    skin([(-4.64,-9.61,3.77),corner,elbow,(-4.64,-6.41,4.23)])
    skin([elbow,corner,(7.05,-2.66,3.77),(6.01,-2.66,4.23)])

    def east_head(x):
        return 4.23 - .46*(x-6.01)/1.04 - .125

    seam_x = 6.01 + .18*1.04/3.20
    seam_y = -6.41 - .01*3.20/1.04
    head = [(6.02,-6.59,west_head(-6.59)),(seam_x,-6.59,east_head(seam_x)),
            (6.84,-6.59,east_head(6.84)),(6.84,-2.82,east_head(6.84)),
            (6.02,-2.82,east_head(6.02)),(6.02,seam_y,east_head(6.02))]
    for a,A in zip(head[-1:]+head[:-1],head):
        h.poly([(*a[:2],-.52),(*A[:2],-.52),A,a],'clapboard',lap)
    h.poly([head[5],head[0],head[1]],'wood',trim)
    h.poly(head[1:],'wood',trim)
    h.box(-4.55,6.96,-9.57,-9.13,3.43,3.64,'paint',trim)
    # Upper balcony, sheltered by the short return of the east gable.
    h.box(3.49,6.68,-7.67,-6.53,4.03,4.27,'wood',trim)
    h.box(3.52,6.66,-7.64,-6.55,3.89,4.05,'wood',trim)
    h.box(3.45,6.69,-7.65,-6.57,6.72,6.96,'wood',trim)
    gable(3.46,6.68,-7.36,-5.19,5.12,6.96,7.58)
    for x in (-.39,.97,3.14,4.94,6.54):
        h.tube((x,-9.11,.78),(x,-9.11,3.46),.097,.084,n=8,color=trim)
        h.box(x-.14,x+.14,-9.25,-8.97,.79,1.01,'paint',trim)
        if not lod:
            for dx in (-.4,.4):
                h.tube((x,-9.11,3.04),(x+dx,-9.11,3.47),.061,n=6,color=trim)
            for z,w in [(1.05,.12),(3.25,.128),(3.39,.16)]:
                h.tube((x,-9.11,z),(x,-9.11,z+.065),w,n=8,color=trim)
    for x in (3.64,6.51):
        h.box(x-.077,x+.077,-7.59,-7.43,4.26,6.73,'wood',trim)
    # The east corner extends past the wall. Wrap back to the siding.
    h.box(6.44,6.58,-6.72,-6.58,4.25,6.75,'wood',trim)
    for a,A,n in [((3.64,-7.51),(6.51,-7.51),14),
                  ((3.64,-7.51),(3.64,-6.55),5),
                  ((6.51,-7.51),(6.51,-6.65),5),
                  ((6.51,-6.65),(5.95,-6.55),3)]:
        for z in (4.38,5.24):
            h.tube((*a,z),(*A,z),.063,n=5,color=trim)
        if not lod:
            for j in range(1,n):
                x,y=[v+(V-v)*j/n for v,V in zip(a,A)]
                h.box(x-.031,x+.031,y-.031,y+.031,4.35,5.25,'paint',trim)
    # Projected toe spans the slight eastward rise in grade.
    def tread(x,station):
        return .795 - .171*station + .008*station*(x-2)

    def rail_foot(x,y):
        station = 0 if y >= -9.31 else 1 + int((-9.31-y)/.3875)
        return tread(x,station) - .012

    for j in range(1,5):
        top=tread(2,j)
        v=-9.31-.3875*j
        p=len(h.v)
        h.box(1.22,2.78,v,v+.3875,-.49,top,'stone','#989185')
        for k in range(p,len(h.v)):
            x,y,z=h.v[k]
            if z>0:
                h.v[k]=(x,y,tread(x,j))
    for x in (1.26,2.74):
        h.tube((x,-10.73,rail_foot(x,-10.73)),(x,-10.73,.98),.058,n=6,color=trim)
        h.tube((x,-10.73,.98),(x,-9.24,1.68),.063,n=6,color=trim)
        h.tube((x,-9.24,rail_foot(x,-9.24)),(x,-9.24,1.68),.057,n=6,color=trim)

    def sash(x,y,ang,z,w=.86,H=1.42,shutters=False,door=False):
        f=Mesh()
        a=w/2
        f.box(-a-.076,a+.076,-.06,.012,z-.06,z+H+.08,'paint',trim)
        f.box(-a,a,-.084,-.05,z,z+H,'wood' if door else 'glass','#47372d' if door else '#3b474e')
        if shutters:
            for u in (-a-.24,a+.24):
                f.box(u-.151,u+.151,-.079,.003,z,z+H,'wood',dark)
        if not lod:
            for u in (-a,a):
                f.box(u-.04,u+.04,-.147,-.038,z-.023,z+H+.024,'paint',trim)
            f.box(-a-.108,a+.108,-.195,-.04,z-.077,z+.016,'wood',trim)
            f.box(-a-.13,a+.13,-.172,-.04,z+H,z+H+.119,'paint',trim)
            if door:
                f.box(-a+.1,a-.1,-.11,-.08,z+.94,z+H-.14,'glass','#304049')
                f.tube((.39,-.09,z+.9),(.39,-.24,z+.9),.047,n=8,slot='metal',color='#c2a062')
            else:
                f.box(-a,a,-.13,-.08,z+.5*H,z+.5*H+.05,'paint',trim)
                if w>1.1:
                    for u in (-a+.18,a-.18):
                        f.box(u-.025,u+.025,-.135,-.09,z+.006,z+H-.006,'paint',trim)
                    for j in range(7):
                        u=-a+j*w/7
                        f.tube((u,-.11,z+H-.25),(u+w/7,-.11,z+H),.015,n=5,color=trim)
        h.add(f,(x,y,0),radians(ang))
    for x in (-3.61,-2.89,-2.17,-1.45):
        sash(x,-9.32,0,1.37,.49,1.38)
    for x in (-4.14,-.93):
        h.box(x-.13,x+.13,-9.41,-9.3,1.35,2.79,'wood',dark)
    sash(-1.59,-6.69,0,4.59,1.48,1.62,True)
    sash(-1.59,-6.69,0,7.35,.82,1.11,True)
    sash(2.29,-6.59,0,4.59,1.22,1.62,True)
    sash(2,-6.59,0,.80,1.08,2.19,door=True)
    sash(4.58,-6.59,0,1.37,1.31,1.61)
    sash(4.95,-6.59,0,4.28,.96,2.2,door=True)
    for z in (1.34,4.56):
        for y in (-5,-2,1.14,3.12):
            sash(-4.37,y,-90,z)
            sash(6.84 if y==-5 and z<2 else 6.02,y,90,z)
        for x in (1.82,4.58):
            sash(x,4.32,180,z)
    for x in (-4.94,-2.78,-.62):
        sash(x,11.36,180,1.17,.91,1.28)
        sash(x,11.36,180,-1.07,.82,.71)
    for y in (5.39,7.64,9.89):
        sash(-6.2,y,-90,1.21,.83,1.34)
        sash(.59,y,90,1.21,.83,1.34)
    if not lod:
        for x in (1.33,2.67):
            h.box(x-.063,x+.063,-6.82,-6.59,.81,3.13,"paint",trim)
        h.box(1.13,2.87,-6.84,-6.59,3.03,3.18,"wood",trim)
        h.box(2.93,3.13,-6.84,-6.59,2.31,2.66,"metal",dark)
        h.box(2.96,3.1,-6.92,-6.83,2.38,2.59,"lit_glass","#f7dba6")
        for x in (-4.25,5.92):
            h.tube((x,4.38,-1.43),(x,4.38,7.03),.054,n=7,color=trim)
        # Narrow cornice blocks and alternating porch skirting.
        for j in range(32):
            x=-4.29+j*.337
            h.box(x,x+.117,-6.92,-6.54,6.73,6.89,"wood",trim)
        for j in range(36):
            x=-.57+j*.202
            if x<1.19 or x>2.8:
                h.box(x,x+.083,-9.352,-9.3,.16,.694,"wood","#d3d0c8")
        for x in (1.28,2.72):
            for j in range(1,7):
                v=-9.24-j*.21
                h.tube((x,v,rail_foot(x,v)),(x,v,1.68-.70*(-9.24-v)/1.49),.024,n=5,color=trim)
        h.box(-5.17,-4.7,11.36,11.58,.1,.57,"metal","#858782")
        h.tube((-4.92,11.49,-1.99),(-4.92,11.49,.18),.039,n=7,color="#777979")
    m.add(h,yaw=radians(10.8))
