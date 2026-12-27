"""Kamins office. USGS sections, operator north view and assessor west view.
South fenestration, east service arrangement and entrance hardware inferred.
"""
from math import pi, sin, cos
from mesh import Mesh

NAME = 'Kamins office'
IDS = ['toa-9206']
BRICK = '#ad6850'
EDGE = '#ece7dc'
FRAME = '#302e2c'


def build(b, lod, m, pieces):
    a = Mesh()
    def gable(x0, x1, y, width, top, cross=False):
        body = Mesh()
        e = top-width
        body.extrude([(y-width,-.52 if cross else -.46),(y+width,-.52 if cross else -.46),(y+width,e),(y,top),(y-width,e)],
                     x0,x1,'brick',BRICK)
        for side in (-1,1):
            p = (y+side*(width+.13),e-.13)
            body.extrude([p,(y,top),(y,top+.13),(p[0],p[1]+.13)],
                         x0-.12,x1+.12,'roof_asphalt','#565657')
            for x in (x0-.162,x1+.136):
                body.extrude([(p[0],p[1]-.04),(y,top-.04),(y,top+.15),(p[0],p[1]+.15)],
                             x,x+.02,'paint',EDGE)
            body.box(x0-.13,x1+.13,p[0]-.055,p[0]+.055,e-.22,e+.02,'metal',EDGE)
        a.add(body,yaw=pi/2 if cross else 0)

    gable(-13.06,10.8,-.29,5.38,11.89)
    gable(-16.32,-13.06,-2.25,3.35,9.82)
    gable(10.8,15.62,.5,4.41,11.10)
    gable(2.33,6.48,10.89,2.15,8.97,True)
    gable(2.23,6.78,-13.21,2.37,9.06,True)

    # Photovoltaic field parallel to the southern slope, in two strings.
    for l,r in [(-12.85,-1.55),(-1.26,9.8)]:
        def panel(x,X,y,Y,c,h):
            # Roof plane z = 12.31 + y. The tray embeds 1 cm in the roof,
            # and the module edges return into the tray.
            bottom = 12.30 if h == 0 else 12.385
            top = 12.39+h
            a.extrude([(y,y+bottom),(Y,Y+bottom),(Y,Y+top),(y,y+top)],
                      x,X,'metal_panel',c)
        panel(l,r,-5.56,-.68,'#b2b7b6',0)
        n = 1 if lod else 11
        for j in range(n):
            for y in (-5.52,-3.10):
                panel(l+(r-l)*j/n+.025,l+(r-l)*(j+1)/n-.025,y,y+2.36,'#344658',.018)

    def light(x,y,angle,z,w=1.04,h=1.41,door=False,arch=False):
        t = Mesh()
        def bar(u,v,s,e,d=.11,c=FRAME):
            t.box(u,v,-d,.042 if d==.125 else .009 if c==FRAME else .056,s,e,'metal',c)
        k = w/2
        t.box(-k,k,-.028,.02,0,h,'glass','#486071')
        if arch:
            for j in range(12):
                p,q = j*pi/12,(j+1)*pi/12
                def arc(r,u):
                    return (r*cos(u),-.033,h+r*sin(u))
                t.poly([(0,-.033,h),arc(k,p),arc(k,q)],'glass','#758188')
                t.tube(arc(k,p),arc(k,q),.051,n=5,slot='metal',color=FRAME)
        if not lod or door or arch:
            for u in (-k,0,k):
                bar(u-.033,u+.033,0,h+(k if arch and u==0 else 0))
            for s in (0,h*.74 if door else h*.55,h):
                bar(-k-.03,k+.03,s-.038,s+.038,.125)
            bar(-k-.07,k+.07,-.1,-.018,.16,'#724032')
            if door:
                for u in (-.12,.12):
                    t.box(u-.017,u+.017,-.18,-.1,.78,1.22,'metal',EDGE)
                for u in (-k-.48,k+.48):
                    bar(u-.10,u+.10,1.63,1.98,.19)
                    t.box(u-.063,u+.063,-.21,-.18,1.66,1.92,'lit_glass','#ffe5ae')
        a.add(t,(x,y,z),angle)

    for x in (-10.88,13.21):
        for z in (.36,3.82):
            light(x,6.48 if x<0 else 6.78,pi,z,1.75,2.53)
    for x in (-7.42,-5.15,-2.86,-.55,1.78,4.13,6.46,8.83):
        for z in (.91,4.19):
            light(x,5.09,pi,z)
    for j in range(11):
        for z in (.87,4.16):
            light(-15.02+j*2.43,-5.67 if j>=1 else -5.6,0,z,1.23)
    light(-16.32,-2.28,-pi/2,.04,2.0,2.78,True)
    light(-16.32,-2.28,-pi/2,4.07,2,1.66,arch=True)
    for y in (2.39,3.87):
        for z in (.86,4.6):
            light(-13.06,y,-pi/2,z,.84,1.28)
    for y in (-2.48,.11,2.68,5.53):
        for z in (.68,4.18):
            door = y==.11 and z<1
            light(15.62,y,pi/2,-.09 if door else z,1.23,2.24 if door else 1.57,door)
    if not lod:
        for x,y in [(-15.96,-5.665),(10.47,-5.735),(-8.27,5.155),(10.48,5.155)]:
            a.box(x-.063,x+.063,y-.07,y+.07,-.39,6.5,'metal','#684d44')
        for x,y,z in [(-13.06,-.21,10.24),(15.62,.5,9.47)]:
            for j in range(10):
                a.box(x-.061,x+.061,y-.21,y+.21,z+j*.069,z+j*.069+.046,'metal',FRAME)
    # West walk at -0.337. Two rises of about 17 cm and a 30 mm sill.
    a.box(-17.72,-16.32,-3.61,-.81,-.46,.01,'concrete','#aaa59b',skip='d')
    a.box(-18.07,-17.72,-3.61,-.81,-.44,-.163,'concrete','#a29f96')
    # The east walk falls away slightly from the service threshold.
    apron = Mesh()
    apron.extrude([(-16.62,-.32),(-15.62,-.32),(-15.62,-.114),(-16.62,-.155)],
                  -.81,1.03,'concrete','#a8a499')
    a.add(apron,yaw=pi/2)
    m.add(a,yaw=.109)
