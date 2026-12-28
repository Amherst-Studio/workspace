"""Field outbuilding. Low north doors, bank-side clerestories, dipped sheet roof."""
from math import pi
from mesh import Mesh

NAME = 'maple_field_store'
IDS = ['ma-110598_899371']


def build(b, lod, m, pieces):
    h = Mesh()
    pine, zinc, dark = '#697060', '#b3ae98', '#393c34'
    # Transverse sections from high bank to field, including local settlement.
    stations = [(-10,3.6,3.01,2.54),(-5,3.65,2.88,2.26),(-3,3.59,2.69,2.16),
                (-1.5,3.57,2.32,2.12),(0,3.57,2.85,2.53),(2,3.03,3,2.57),
                (4,3.65,2.96,2.53),(10,3.78,3.13,2.57)]
    def panel(a,b,c,d,slot,col):
        h.poly([a,b,c],slot,col)
        h.poly([a,c,d],slot,col)
    for j,((x,a,c,e),(u,r,s,t)) in enumerate(zip(stations,stations[1:])):
        for y,v,l,k,p,q in [(-4.7,0,a,r,c,s),(0,4.7,c,s,e,t)]:
            panel((x,y,l),(u,y,k),(u,v,q),(x,v,p),'roof_seam',
                  ['#777775','#777775','#797875','#585954','#545552','#585954','#555657'][j])
            if not lod:
                for n in range(round((u-x)*2)):
                    f = n/round((u-x)*2)
                    # Raised ribs follow the same diagonal subdivision as the sheet.
                    mid = (x+f*(u-x),y+f*(v-y),l+f*(q-l))
                    for end in [(mid[0],y,l+f*(k-l)),(mid[0],v,p+f*(q-p))]:
                        if end != mid:
                            h.tube(mid,end,.018,n=5,slot='paint',color='#575652')
            for end,z,w in [(x,l,p),(u,k,q)]:
                if abs(end)==10:
                    strip = [(end,y,z),(end,y,z-.14),(end,v,w-.14),(end,v,w)]
                    h.poly(strip if end>0 else strip[::-1],'metal',zinc)
        for y,l,k in [(-4.7,a,r),(4.7,e,t)]:
            strip = [(x,y,l),(x,y,l-.13),(u,y,k-.13),(u,y,k)]
            h.poly(strip if y<0 else strip[::-1],'metal',zinc)
            X,U=max(-9.7,x),min(9.7,u)
            Y = 4.42 if y>0 else -4.42
            face = [(X,Y,l-.02),(X,Y,-.95),(U,Y,-.95),(U,Y,k-.02)]
            h.poly(face if y<0 else face[::-1],'board_batten',pine)
    for side,a,c,e in [(-1,3.54,2.96,2.53),(1,3.7,3.1,2.55)]:
        f = Mesh()
        pts = [(-4.42,-.95),(4.42,-.95),(4.42,e),(0,c),(-4.42,a)]
        f.poly([(side*x,0,z) for x,z in pts][::side],'board_batten',pine)
        for x in (-2.6,1.8,2.95):
            f.box(x-.49,x+.49,-.09,0,1.72,2.31,'wood',dark)
            for n in range(6):
                f.box(x-.445,x+.445,-.13,-.09,1.76+n*.088,1.8+n*.088,'wood',zinc)
        h.add(f,(side*9.7,0,0),yaw=side*pi/2)
    box = h.box
    box(-9.72,9.72,-4.44,4.44,-2.25,.01,'block','#80786a')
    box(-9.73,9.73,-4.48,-4.42,0,1.63,'concrete','#877e70')
    for x in (-8,-5.5,-3,.2,4.4,6.5,8.6):
        box(x-.84,x+.84,-4.51,-4.42,2.25,2.82,'wood',zinc)
        for dx in (-.38,.38):
            box(x+dx-.35,x+dx+.35,-4.53,-4.51,2.32,2.75,'glass','#37454a')
    for x in (-9.6,-6.2,-2.8,.1,3.3,6.5,9.6):
        box(x-.08,x+.08,4.42,4.55,-1.61,2.08 if -6.5<x<0 else 2.43,'wood',zinc)
    for x,w,z in [(-7.9,2.96,-1.21),(-4.5,3.05,-1.10),(1.7,2.8,-.89),(4.9,2.8,-.74),(8,1.13,-.57)]:
        # Sill heights follow the descending bank in the Buildings 2 survey.
        box(x-w/2,x+w/2,4.42,4.53,z,2.03 if x<0 else 2.35,'metal_panel','#945b38')
        box(x-w/2,x+w/2,4.45,4.81,z-.48,z,'concrete','#817869')
        if not lod:
            for dx in (-.11,.11):
                box(x+dx-.04,x+dx+.04,4.53,4.61,z+.85,z+1.13,'metal',dark)
            for dx in (-.46,0,.46):
                box(x+dx*w-.035,x+dx*w+.035,4.53,4.57,z+.03,2 if x<0 else 2.33,'wood','#63462f')
                for level in (z+.24,1.82):
                    box(x+dx*w-.13,x+dx*w+.13,4.57,4.6,level,level+.06,'metal',dark)
    for z in (.3,.87,1.44):
        box(-2.44,-.25,4.42,4.5,z,z+.35,'wood',dark)
        for n in range(3):
            box(-2.38,-.32,4.5,4.55,z+.03+n*.1,z+.09+n*.1,'wood',zinc)
    m.add(h,yaw=.013)
