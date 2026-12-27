"""Maple cross-gable ranch. See the site note for survey and photo provenance.
Measured intersecting roof ridges and porch. South details after MLS PIN
70649569. Invented rear bays, side lights and foundation exposure.
"""
from math import pi
from mesh import Mesh

NAME = 'maple_skylights'
IDS = ['ma-110541_899326']


def build(b,lod,m,pieces):
    h = Mesh(NAME)
    box = h.box
    ivory, grey, wine = '#eeeae1','#bbbaba','#351e28'
    slate, glass = '#968e87','#34414a'
    # Main range runs into the taller garage gable. Both roof solids
    # continue inside the valley, so the exposed junction follows both pitches.
    def pitch(dst,a,b,y,rise,slope,left,right):
        for e in (left,right):
            z = rise-abs(e-y)*slope
            dst.extrude([(e,z),(y,rise),(y,rise-.14),(e,z-.14)],a,b,'roof_asphalt',slate)
            dst.box(a-.01,b+.01,e-.05,e+.05,z-.19,z,'paint',ivory)
            for x in (a,b):
                dst.extrude([(e,z),(y,rise),(y,rise-.19),(e,z-.19)],
                            min(x,x+(.045 if x==b else -.045)),max(x,x+(.045 if x==b else -.045)),
                            'paint',ivory)
    pitch(h,-5.34,12.64,.06,5.01,.396,-4.36,4.66)
    garage = Mesh('garage')
    pitch(garage,-8.73,6.96,5.38,5.09,.441,1.42,9.77)
    # Wall returns at the inset gable planes.
    garage.extrude([(1.69,3.03),(9.37,3.03),(9.37,3.19),(5.38,4.95),(1.69,3.32)],
                   -7.915,6.695,'clapboard',grey)
    h.add(garage,yaw=pi/2)
    h.extrude([(-3.68,2.98),(4.52,2.98),(4.52,3.10),(.06,4.87),(-3.68,3.385)],
              -2.1,12.275,'clapboard',grey)
    box(-9.38,-1.68,-7.93,6.71,-1.46,.012,'concrete','#837d74')
    box(-1.67,12.29,-3.69,4.53,-1.28,.67,'concrete','#88847c')
    # Elevations assembled between actual recesses. Each tuple gives
    # centre, clear width, sill, head, number of lights and shutter pair.
    def elevation(at,yaw,w,base,top,holes):
        f = Mesh('elevation')
        def panel(x,u,z,t):
            if t-z>.001 and u-x>.001:
                f.box(x,u,0,.18,z,t,'clapboard',grey,skip='lrdb')
        cursor = 0
        for x,width,z,t,n,shutters in holes:
            a,c = x-width/2,x+width/2
            panel(cursor,a,base,top)
            panel(a,c,base,z)
            panel(a,c,t,top)
            cursor = c
            leaf = n==0
            f.box(a,c,.105,.19,z,t,'wood' if leaf else 'glass',wine if leaf else glass)
            for j in (a,c):
                f.box(j-.053,j+.053,-.058,.115,z-.016,t+.016,'paint',ivory)
            for j in (z,t):
                f.box(a-.078,c+.078,-.093,.107,j-.045,j+.045,'paint',ivory)
            for j in range(1,n):
                u = a+j*width/n
                f.box(u-.036,u+.036,-.026,.106,z,t,'paint',ivory)
            if shutters:
                for u in (a-.37,c+.08):
                    f.box(u,u+.29,-.065,.012,z-.05,t+.05,'wood',wine)
                    if not lod:
                        for j in range(19):
                            v = z+.07+j*(t-z-.14)/18
                            f.box(u+.03,u+.26,-.088,-.05,v,v+.026,'wood','#402832')
            if lod:
                continue
            if leaf:
                f.box(a+.14,c-.14,.072,.106,z+.98,t-.14,'glass','#342e2e')
                for j in (a+.13,c-.13):
                    f.box(j-.033,j+.033,.041,.102,z+.95,t-.11,'wood','#8e6553')
                for j in (a+.11,x+.035):
                    f.box(j,j+.32,.068,.11,z+.14,z+.79,'wood','#70433b')
                f.tube((c-.13,.08,z+.9),(c-.13,-.04,z+.9),.041,slot='metal',color='#b89452')
            else:
                for j in (a+.08,c-.08):
                    f.box(j-.016,j+.016,.063,.112,z,t,'paint','#ccc9c0')
        panel(cursor,w,base,top)
        h.add(f,at,yaw)
    elevation((-1.68,-3.69,0),0,13.97,.67,3.17,
              [(1.65,1.58,1.42,2.93,2,1),(5.18,2.09,1.4,2.93,3,1),
               (7.37,1.04,.77,2.87,0,0),(11.93,1.57,1.41,2.92,2,1)])
    elevation((12.29,4.53,0),pi,13.97,.67,3.09,
              [(1.95,1.5,1.4,2.84,2,0),(5.14,.88,1.8,2.8,1,0),
               (8.6,1.8,1.45,2.85,2,0),(12.1,1.66,1.39,2.85,2,0)])
    elevation((12.29,-3.69,0),pi/2,8.22,.67,3.12,
              [(2.04,1.21,1.44,2.82,2,0),(6.12,1.21,1.44,2.82,2,0)])
    elevation((-9.38,6.71,0),-pi/2,14.64,.012,3.13,
              [(4.54,1.38,1.36,2.48,2,0),(8.59,1.38,1.36,2.48,2,0)])
    box(-1.87,-1.68,-7.93,6.71,.012,3.135,'clapboard',grey,skip='fb')
    box(-9.38,-1.68,6.53,6.71,.012,3.14,'clapboard',grey,skip='lr')
    for x,y in [(-9.38,-7.93),(-1.68,-7.93),(-9.38,6.71),(-1.68,6.71),
                (12.29,-3.69),(12.29,4.53)]:
        box(x-.07,x+.07,y-.074,y+.074,.2,3.11,'paint',ivory)
    # Wide overhead leaf with four fans of dark glazing.
    for a,c in [(-9.38,-7.96),(-3.14,-1.68)]:
        box(a,c,-7.93,-7.73,.012,3.08,'clapboard',grey,skip='l' if a < -8 else 'r')
    box(-7.96,-3.14,-7.93,-7.73,2.48,3.08,'clapboard',grey)
    box(-7.96,-3.14,-7.8,-7.69,.012,2.48,'metal_panel','#dfded9')
    for x in (-7.96,-3.14):
        box(x-.09,x+.09,-8.03,-7.72,.005,2.49,'paint',ivory)
    box(-8.07,-3.03,-8.035,-7.72,2.49,2.62,'paint',ivory)
    for j in range(4):
        x = -7.25+j*1.14
        h.poly([(x-.51,-7.82,2.02),(x+.51,-7.82,2.02),(x+.36,-7.82,2.22),
                (x-.36,-7.82,2.22)],'glass','#333537')
        if not lod:
            for t in [-.35,0,.35]:
                h.tube((x,-7.84,2.02),(x+t,-7.84,2.22),.019,n=5,color=ivory)
            for k in range(4):
                z = .09+k*.445
                box(x-.5,x+.5,-7.818,-7.798,z,z+.373,'paint','#d3d1ca')
    # Grade profile along edge 3. Concrete dies into the drive.
    for a,c,z,t in [(-7.96,-5.55,-.097,-.057),(-5.55,-3.14,-.057,-.006)]:
        h.poly([(a,-9.13,z),(c,-9.13,t),(c,-7.77,.017),(a,-7.77,.017)],'concrete','#87847f')
    # Covered porch and open run at the left bay.
    porch = Mesh('portico')
    pitch(porch,-6.19,-2.07,-6.79,4.21,.371,-9.19,-4.39)
    porch.extrude([(-9.02,3.10),(-4.56,3.10),(-4.56,3.24),(-6.79,4.07),(-9.02,3.24)],
                  -5.76,-5.61,'clapboard',grey)
    h.add(porch,yaw=pi/2)
    box(4.55,9.03,-5.78,-5.57,2.99,3.23,'paint',ivory)
    for x in [4.66,6.65,8.91]:
        box(x-.078,x+.078,-5.74,-5.58,-.12,3.12,'wood',ivory)
        if not lod:
            for z in (.735,2.89):
                box(x-.113,x+.113,-5.77,-5.54,z,z+.125,'paint','#dedad0')
    box(4.56,9.02,-5.77,-3.68,.57,.737,'wood','#8c806f')
    for j in range(3):
        box(4.83,6.46,-6.73+j*.32,-6.41+j*.32,-.054,.305+j*.144,'concrete','#a5a098')
    box(6.7,9,-5.7,-5.58,.08,.57,'wood','#726959')
    if not lod:
        for j in range(21):
            for s in (-1,1):
                x = 6.72+j*.11
                if 6.7<=x+s*.38<=9:
                    h.tube((x,-5.715,.14),(x+s*.38,-5.715,.59),.022,n=4,color=ivory)
        for x in (4.79,6.51):
            for y,z in [(-6.64,.23),(-5.83,.56)]:
                box(x-.026,x+.026,y-.026,y+.026,-.04,z+.88,'metal','#605d56')
            h.tube((x,-6.69,1.09),(x,-5.67,1.49),.032,slot='metal',color='#5a5750')
        for x,y in [(-8.43,-7.93),(-2.65,-7.93),(6.59,-3.69)]:
            box(x-.086,x+.086,y-.18,y+.01,1.97,2.21,'lit_glass','#eedabb')
            box(x-.12,x+.12,y-.215,y+.025,2.21,2.28,'metal','#423932')
        for x,y in [(-9.21,-7.86),(12.14,4.5),(12.14,-3.7),(-9.24,6.68)]:
            box(x-.053,x+.053,y-.107,y+.11,.09,3.075,'metal','#c9c6bd')
    for x in (-.02,3.39,5.13):
        for a,c,z,col,slot in [(-.47,.47,.085,'#423e39','metal'),(-.408,.408,.114,'#677681','glass')]:
            h.extrude([(y,5.01+.396*(y-.06)+dz) for y,dz in
                       [(-2.64+z*.5,z-.053),(-1.42-z*.5,z-.053),(-1.42-z*.5,z),(-2.64+z*.5,z)]],x+a,x+c,slot,col)
    box(11.13,11.82,-.6,.14,4.58,5.68,'brick','#885846')
    box(11.06,11.89,-.67,.21,5.68,5.78,'concrete','#98958b')
    h.tube((5.02,1.2,4.46),(5.02,1.2,5.51),.126,slot='metal',color='#747477')
    m.add(h,yaw=-.025)
