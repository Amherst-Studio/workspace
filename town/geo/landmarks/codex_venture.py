"""Venture Way warehouse.
MEASURED USGS 18TYM700692, three roof pitches and east canopy. Plan shifted south from record.
FOUND white and grey roofs in MassGIS 2019 and 2025 (links in research).
INFERRED east public entrance, south dock. MADE UP finishes, windows, hardware, service fittings.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import *

NAME = 'codex_venture'
IDS = ['ma-113723_902272']
WHITE, GREY, TRIM = '#deded9', '#aca69a', '#414949'


def draw(m,b,lod,pieces):
    def hall(x0,x1,y0,y1,height,color,omit,office=False):
        corners = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for i,(a,c) in enumerate(zip(corners,corners[1:]+corners[:1])):
            if i in omit:
                continue
            h,k = height(*a),height(*c)
            def side(f,L):
                base = min(h,k)-.18
                ops = []
                entry = office and i==1
                dock = y0<-30 and i==0
                if entry:
                    for x in (3.7,8,11.7,19.7,23.4,27.7):
                        ops.append(W(x,2.55,.96,2.95,bars=(2,0)))
                    ops.append(W(15.7,2.28,.32,2.88,bars=(1,0)))
                elif office:
                    ops = [W(x,2.3,1.02,2.82,bars=(1,0)) for x in (5,10,15)]
                elif (i==2 or (i==3 and y0>-30) or dock):
                    ops = [W(4,1.12,.22,2.32,bars=(0,0))]
                for o in ops:
                    o.update(frame=TRIM,head=None,sill=False,depth=.18)
                wall(f,L,-1.3,base,'#99624d' if office else '#b7b6ac',ops,lod,
                     'brick' if office else 'metal_panel')
                f.poly([(0,0,base),(L,0,base),(L,0,k),(0,0,h)],'metal',TRIM)
                if entry:
                    bx(f,12.44,18.96,0,2.63,3.79,4.15,TRIM,'metal_panel')
                if dock:
                    bx(f,11,14.7,0,.085,.12,4.1,METAL,'metal_panel')
                if lod:
                    return
                if not office and not dock:
                    for x in bays(L,round(L/1.3)):
                        bx(f,x-.032,x+.032,0,.052,.47,base,'#a9a99f','metal')
                finish(f,L,ops,entry,dock,office,base)
            face(m,a,c,side)
        for l,r in ([(y0,-5.3),(-5.3,y1)] if office else [(y0,y1)]):
            m.poly([(x,y,height(x,y)) for x,y in ((x0,l),(x1,l),(x1,r),(x0,r))],
                   'roof_membrane' if not office else 'metal_panel',color)
        if office:
            m.poly([(x1,y0,4.1),(x1,y1,4.1),(x1,-5.3,6.1)],'brick','#925c49')

    high = lambda x,y: 10.8+.023*x
    hall(-19.25,9,-21,25.55,high,WHITE,())
    hall(-19.25,9,-36.2,-21,lambda x,y: 7.05+.04*(y+21),WHITE,(2,))
    hall(9,27.25,-21,10.4,lambda x,y: 6.1-.1274*abs(y+5.3),GREY,(3,),True)
    for x,y in [(-4,-6.8),(-4,3.4),(3.5,.9),(-9.6,19)]:
        plant(m,x,y,high(x,y)-.06,3.5,2.4,1.55,lod)
    plant(m,-14,-27,6.72,1.6,2,1,lod)


draw.angle = 24.7
build = turned(draw)
def joinery(f, o, door=False):
    a,b,z,t = (o[k] for k in ('x0','x1','z0','z1'))
    n = o['bars'][0]+1
    frame = '#54595b'
    for j in range(n+1):
        x = a+.04 if j==0 else b-.04 if j==n else a+(b-a)*j/n
        bx(f,x-.038,x+.038,-.138,-.035,z,t,frame,'metal','du')
    for h in (z+.05,z+.18,t-.05):
        bx(f,a+.02,b-.02,-.13,-.023,h-.045,h+.045,frame,'metal','')
    bx(f,a-.06,b+.06,0,.09,t,t+.09,'#beb4a5','concrete')
    if not door:
        bx(f,a-.07,b+.07,-.14,.14,z-.09,z,'#b5afa4','concrete','u')
        return
    bx(f,a,b,-.14,.23,z-.09,z+.014,METAL,'metal','')
    for j in range(n):
        l,r = a+(b-a)*j/n+.06,a+(b-a)*(j+1)/n-.06
        for lo,hi in ((.03,.24),(1,1.1),(2.01,2.1)):
            bx(f,l,r,-.115,-.01,z+lo,z+hi,frame,'metal','')
        x = l+.13 if j%2 else r-.13
        for h in (.85,1.37):
            bx(f,x-.025,x+.025,-.125,.062,z+h,z+h+.04,METAL,'metal','')
        f.tube((x,-.06,z+.83),(x,-.06,z+1.44),.024,n=8,slot='metal',color=FRAME)
        bx(f,l+.08,l+.36,-.01,.07,z+1.99,z+2.07,METAL,'metal','')


def finish(f,L,ops,entry,dock,office,base):
    for o in ops:
        joinery(f,o,o['z0']<.5)
    if entry:
        steps(f,12,19.4,.305,0,1.55,False)
        for x in (12.83,18.57):
            bx(f,x-.12,x+.12,1.98,2.22,.33,3.79,TRIM,'metal','')
            bx(f,x-.23,x+.23,1.86,2.34,.298,.69,STONE2,'concrete','')
            lamp(f,x,3.02)
            f.tube((x,-2.2,2.94),(x,-1.3,3.79),.07,slot='metal',color=TRIM)
        bx(f,14.46,16.94,0,.08,3.11,3.51,TRIM,'metal_panel')
        for x in (13.6,17.8):
            bx(f,x-.25,x+.25,1,1.27,3.73,3.79,FRAME,'lit_glass','')
        bikes(f,4,4,1.4,.1)
    elif ops and not office:
        lamp(f,5.1,2.53)
        steps(f,3.12,4.88,.205,0,.55)
        louvre(f,7,2,2.57,3.72)
    if dock:
        for x in (10.78,14.92):
            bx(f,x-.21,x+.21,0,.41,-.23,4.34,IRON,'metal')
            bx(f,x-.15,x+.15,.41,.55,-.06,.48,DARK,'metal')
            f.tube((x,-1.15,-1.18),(x,-1.15,.64),.11,slot='metal',color='#d99834')
            lamp(f,x+(-.62 if x<12 else .62),3.3)
        bx(f,10.56,15.14,0,.42,4.34,4.77,DARK,'metal')
        for j in range(9):
            h=.46+j*.4
            bx(f,11,14.7,.085,.12,h,h+.028,TRIM,'metal')
        for x in (11.7,12.85,14):
            bx(f,x-.39,x+.39,.125,.155,1.44,1.71,IRON,'metal')
            q(f,x-.34,x+.34,1.47,1.68,.16,GLASS,'glass')
        for x in (18,19,20):
            bx(f,x-.29,x+.29,0,.23,.7,1.64,'#8f9391','metal')
            f.tube((x,-.14,-.9),(x,-.14,.7),.04,slot='metal',color=DARK)
    for x in (.48,L-.48):
        bx(f,x-.08,x+.08,0,.18,-.22,base,TRIM,'metal')
        for h in (.4,2.4,3.7):
            bx(f,x-.11,x+.11,0,.2,h,h+.055,METAL,'metal')
