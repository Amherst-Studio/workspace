"""Hadley bungalow. Tour p42 for battered piers, paired sash and dormer.
Measured broken roof pitches and back notch. Side and rear lights inferred."""
from math import pi
from mesh import Mesh

NAME = 'common_battered_piers'
IDS = ['ma-109580_899409']


def build(b, lod, m, pieces):
    a = Mesh()
    B = a.box
    blue, ivory, slate = '#829e9e', '#faf6e7', '#7b7974'
    for x, X, Y in [(-5.18, 2.69, 8.98), (2.69, 5.34, 7.55)]:
        B(x,X,-8.64,Y,-.77,.69,'brick','#814f41')
        B(x,X,-6.18,Y,.69,3.42,'clapboard',blue)
    # Separate gable infill from the shingles that sweep out over the porch.
    a.extrude([(-6.18,3.42),(-6.18,4.84),(-.26,8.48),(7.54,3.6),(7.54,3.42)],
              -5.18,5.34,'clapboard',blue)
    p = [(-9.22,3.49),(-6,4.81),(-.26,8.47),(7.88,3.42)]
    a.extrude(p+[(y,z+.16) for y,z in reversed(p)],-5.72,5.81,'roof_asphalt',slate)
    for x in (-5.7,5.64):
        a.extrude(p+[(y,z-.17) for y,z in reversed(p)],x,x+.14,'paint',ivory)
    B(-5.73,5.82,-9.24,-9.05,3.3,3.5,'paint',ivory)
    B(-5.18,2.69,7.5,8.98,3.42,3.56,'clapboard',blue)
    a.extrude([(7.4,3.5),(9.16,3.32),(9.16,3.5),(7.4,3.74)],-5.38,2.88,'roof_asphalt',slate)
    B(-1.44,-.83,-.54,.22,7.81,9.02,'brick','#845c4f')
    B(-1.52,-.75,-.6,.28,9,9.15,'brick','#765849')
    # Dormer cheeks and short hip
    a.extrude([(-5.83,4.85),(-2.36,6.81),(-5.83,6.58)],-1.83,1.59,'clapboard',blue)
    d = [(-2.11,-6.16,6.55),(1.88,-6.16,6.55),(1.88,-1.98,6.99),(-2.11,-1.98,6.99)]
    l,r = (-.12,-4.31,7.36),(-.12,-2.14,7.42)
    for face in [(d[0],d[1],l),(d[1],d[2],r,l),(d[3],d[0],l,r),(d[2],d[3],r)]:
        a.poly(face,'roof_asphalt',slate)
    B(-2.12,1.89,-6.18,-5.72,6.43,6.56,'paint',ivory)

    def sash(x,y,z,w,h,angle=0):
        s = Mesh()
        u = w/2
        s.box(-u,u,-.073,.02,0,h,'paint',ivory)
        s.box(-u+.074,u-.074,-.09,-.07,.08,h-.08,'glass','#344049')
        if not lod:
            for j in (-u,u-.07):
                s.box(j+.003,j+.068,-.16,-.06,.003,h-.003,'paint',ivory)
            for k in (0,h/2,h-.06):
                s.box(-u+.07,u-.07,-.15,-.08,k+.002,k+.058,'paint',ivory)
            s.box(-u-.05,u+.05,-.226,.01,-.062,0,'wood',ivory)
            s.box(-.017,.017,-.11,-.09,h/2+.06,h-.082,'paint',ivory)
        a.add(s,(x,y,z),angle)
    for x in (-.99,-.12,.75):
        sash(x,-5.83,5.16,.852,1.23)
    for x in (-3.34,-2.35,2.33,3.32):
        sash(x,-6.18,1.34,.98,1.7)
    for x,angle in [(-5.18,-pi/2),(5.34,pi/2)]:
        for y in (-4.58,-1.26,2.26,5.57):
            sash(x,y,1.37,.91,1.5,angle)
        for y in (-1.32,.51):
            sash(x,y,4.79,.97,1.5,angle)
    for x,y in [(-4,8.98),(-2.62,8.98),(1.61,8.98),(4,7.55)]:
        sash(x,y,1.31,.96,1.51,pi)
    B(-.65,.65,-6.32,-6.15,.69,3.04,'paint',ivory)
    B(-.49,.49,-6.35,-6.31,.72,2.91,'wood','#d8d6c9')
    B(-.26,.26,-6.37,-6.34,1.33,2.68,'glass','#253139')
    B(-.32,.32,-6.41,-6.36,1.9,1.94,'paint',ivory)
    B(-.45,-.39,-6.47,-6.35,1.59,1.83,'metal','#594a37')
    B(-5.19,5.19,-8.75,-6.17,.67,.74,'wood','#afa390')
    if not lod:
        B(-.84,-.71,-6.35,-6.17,1.93,2.22,'metal','#46382e')
        B(-.83,-.72,-6.39,-6.34,1.98,2.16,'lit_glass','#dbc895')
    for side in (-1,1):
        u,v = sorted((side*1.18,side*5.03))
        B(u,v,-8.63,-8.39,.68,1.55,'clapboard',blue)
        B(u,v,-8.7,-8.32,1.55,1.64,'wood',ivory)
        x = side*5
        B(x-.12,x+.12,-8.42,-6.17,.68,1.55,'clapboard',blue)
        B(x-.17,x+.17,-8.42,-6.17,1.55,1.64,'paint',ivory)
        for x in (side*1.28,side*4.97):
            B(x-.34,x+.34,-8.87,-8.155,-.75,.86,'brick','#894f3c')
            B(x-.32,x+.32,-8.85,-8.18,.86,1.71,'paint',ivory)
            B(x-.39,x+.39,-8.91,-8.1,1.71,1.8,'paint',ivory)
            def corners(w,z):
                return [(x+i*w,-8.5+j*w,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            bot,top = corners(.34,1.8),corners(.17,3.31)
            for j in range(4):
                a.poly([bot[j-1],bot[j],top[j],top[j-1]],'paint',ivory)
            B(x-.29,x+.29,-8.8,-8.2,3.25,3.38,'paint',ivory)
    a.extrude([(-8.73,3.28),(-8.28,3.28),(-8.28,3.91),(-8.73,3.72)],
              -5.21,5.21,'wood',ivory)
    for i in range(7):
        B(-.85,.85,-10.85+i*.3,-10.55+i*.3,-.72,-.373+.159*i,'concrete','#918779')
    B(-.92,.27,8.97,9.1,.68,2.88,'paint',ivory)
    B(-.82,.17,9.09,9.14,.7,2.79,'wood','#67797a')
    B(-.73,.08,9.13,9.18,1.81,2.66,'glass','#424c50')
    # Four equal rises at each sampled station, tapering to a level sill.
    grade = [.192,.216,.185,.149,.113]
    for i in range(4):
        y = 10.26-.32*i
        heights = [g+(.69-g)*(i+1)/4 for g in grade]
        for j in range(4):
            x = -1.16+.415*j
            X = x+.415
            z,Z = heights[j:j+2]
            a.poly([(x,y-.32,z),(X,y-.32,Z),(X,y,Z),(x,y,z)],'stone','#908879')
            a.poly([(X,y,-.42),(x,y,-.42),(x,y,z),(X,y,Z)],'stone','#847c71')
        for x,z,sign in [(-1.16,heights[0],-1),(.5,heights[-1],1)]:
            face = [(x,y-.32,-.42),(x,y,-.42),(x,y,z),(x,y-.32,z)]
            a.poly(face[::sign],'stone','#8a8178')
    m.add(a,yaw=pi/2+.031)
