"""Hadley research offices.
MEASURED outline, 2024 USGS 18TYM702692 deck, entrance and screened plant.
FOUND https://www.umass.edu/donahue/contact-us and https://www.openstreetmap.org/way/213384500
INFERRED approach from the roundabout. MADE UP brick piers, glazing, doors and fixtures.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import *

NAME = 'codex_institute'
IDS = ['ma-113814_901992']
BRICK, TRIM, WHITE = '#905343', '#464d50', '#dddcd7'


def draw(m,b,lod,pieces):
    ring = uv(b['ring'], draw.angle)
    # Extend the short central chord across the paired doors.
    ring[11:13] = uv([(-2.18,-14.39),(.46,-13.78)], draw.angle)
    flat_roof(m,ring,12.23,12.51,WHITE,lod,'#c4c3bf')
    for x,y,w,d in [(-14.2,12.7,11.8,10.1),(.5,1,11.9,9),(12.4,-14,10,11.8)]:
        for s in (-1,1):
            a,bay = x+s*w/2,y+s*d/2
            m.box(a-.16,a+.16,y-d/2,y+d/2,12.21,13.58,'metal_panel',METAL,'d')
            m.box(x-w/2,x+w/2,bay-.16,bay+.16,12.2,13.57,'metal_panel',METAL,'d')
    # Individual air handlers and the taller ducts between them.
    for x,y,w,d,h in [(-17.25,13,2.4,6,1.75),(-10.9,12.3,2.1,6.3,1.72),
                       (-14.1,14.8,3,3.25,2.41),(-14.4,10.55,3.1,2.4,1.74),
                       (-.56,.1,2.77,3.6,2.13),(3.6,2.8,2.65,1.7,1.64),
                       (3.6,.04,2.63,1.7,1.64),(12.5,-11,6.5,2.05,1.76),
                       (10.5,-14,2.4,3.2,1.73),(14.35,-14.25,3.1,3,2.41),
                       (12,-17.65,7.5,2.6,2.2)]:
        plant(m,x,y,12.22,w,d,h,lod)
    m.tube((-9,-9,11.9),(-9,-9,14.78),2.24,n=12,slot='metal_panel',color='#a29989')
    m.tube((-9,-9,14.78),(-9,-9,14.92),2.35,n=12,slot='roof_membrane',color=WHITE)

    for i,a in enumerate(ring):
        def side(f,L):
            entry = i==11
            service = i==18
            ops = []
            if L>5:
                n = max(1,round((L-1)/3.48))
                w = (L-1)/n
                for floor in range(3):
                    z = 1.12+floor*3.77
                    for j,x in enumerate(bays(L,n,.5)):
                        if service and j==0 and floor==0:
                            ops.append(W(x,1.28,.18,2.28,bars=(0,0)))
                        else:
                            ops.append(W(x,w-.69,z,z+1.91,bars=(2,0),glass=GLASS2 if j%4==1 else GLASS))
            if entry:
                ops.append(W(L/2,2.08,.39,3.23,bars=(1,0)))
            if i in (8,10,12) or entry:
                for j in range(1 if entry else 0,3):
                    ops.append(W(L/2,L-.42,1+j*3.77,3.26+j*3.77,bars=(1,0)))
            for o in ops:
                o.update(depth=.18,frame=TRIM,head=None,sill=False)
            wall(f,L,-1.22,12.51,BRICK if i%2 else '#895141',ops,lod)
            if entry:
                bx(f,-.71,L+.71,0,3.15,4.128,4.432,WHITE,'metal_panel','f')
                m_end = L/2
                f.tube((m_end,-3.15,4.12),(m_end,-3.15,4.44),m_end+.71,n=16,slot="roof_membrane",color=WHITE)
            if lod:
                return
            for z in (3.58,7.35,11.12):
                bx(f,0,L,0,.08,z,z+.16,STONE2,'concrete','blr')
            finish(f,L,ops,entry,service,i)
        face(m,a,ring[(i+1)%len(ring)],side)


draw.angle = 38.54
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


def finish(f,L,ops,entry,service,i):
    for o in ops:
        if o['z0']<4:
            joinery(f,o,o['z0']<.5)
    if entry:
        mid = L/2
        # Broad covered landing and a pair of stone-edged steps.
        for j,h in enumerate((.37,.246,.123)):
            bx(f,-.76,L+.76,3.85+j*.34 if j else 0,4.19+j*.34,-.46,h,STONE2,'concrete','b')
        for x in (mid-1.52,mid+1.52):
            f.tube((x,-3,.36),(x,-3,4.14),.128,n=12,slot='metal',color=TRIM)
            bx(f,x-.24,x+.24,2.76,3.24,.362,.82,'#aea79a','concrete','')
            for d,h in ((3.57,.37),(4.67,.08)):
                f.tube((x,-d,h-.08),(x,-d,h+.93),.032,n=8,slot='metal',color=METAL)
            f.tube((x,-3.57,1.3),(x,-4.67,1.01),.036,n=8,slot='metal',color=METAL)
        for x in (mid-.78,mid+.78):
            f.tube((x,-1.9,4.06),(x,-1.9,4.14),.17,slot='lit_glass',color='#f5eac8')
        bx(f,.12,L-.12,0,.1,3.35,3.51,TRIM,'metal_panel')
        bx(f,L-.28,L-.1,0,.08,1.38,1.73,TRIM,'metal')
        q(f,L-.25,L-.13,1.55,1.68,.09,METAL,'metal')
    if service:
        steps(f,.88,3.38,.16,0,1)
        lamp(f,3.36,2.36)
        louvre(f,4.8,1.68,3.08,3.56)
        for x in (4.1,4.8):
            bx(f,x-.21,x+.21,0,.19,.43,.89,TRIM,'metal')
            f.tube((x,-.12,-.35),(x,-.12,.43),.041,slot='metal',color=METAL)
    if i in (5,14):
        bikes(f,2,3,1.4,.27)
        bench(f,L-5,1.1,.32)
        for x in (.44,L-.47):
            lamp(f,x,2.62)
    if i in (0,15,16,21):
        for x in (.32,L-.32):
            bx(f,x-.075,x+.075,.085,.22,-.16,12.28,TRIM,'metal','')
            for z in (.4,2.4,3.6,7.37,11.15):
                bx(f,x-.11,x+.11,0,.25,z,z+.058,METAL,'metal')
