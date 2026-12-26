"""Stanley Street red-roofed outbuilding (toa-16542).

MEASURED: three gables and their approach grade, from lidar and outline.
FOUND: north roadside, red and dark roof pitches and four gridded panels and two pale patches in MassGIS.
INFERRED: small daylight panel function; outbuilding identity and use unconfirmed.
INVENTED: wall finishes, façade openings, thresholds, and service hardware.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, wall
from mesh import Mesh

NAME = 'cloud_survey_37_toa_16542'
IDS = ['toa-16542']
SIDING = '#827566'
BASE = '#928d81'
TRIM = '#4e4640'
DARK = '#7d7c70'
RED = '#aa8e7d'
WING_RED = '#cb8677'
WEST_RED = '#a87865'


def elevation(m, a, b, height, lod, opening_specs=()):
    def draw(f, length):
        wall(f,length,-1.04,height,SIDING,opening_specs,lod,slot='board_batten')
        bx(f,.03,length-.03,-.014,.023,-1.06,.12,BASE,'concrete')
        bx(f,.03,length-.03,-.014,.030,height-.12,height+.015,TRIM,'wood')
        if not lod:
            for x in (.11,length-.11):
                bx(f,x-.036,x+.036,.016,.09,.12,height-.14,TRIM,'metal')
    face(m,a,b,draw)


def span(m, box, ridge, peak, lod, north, south, openings=((),()), axis='u'):
    x0,x1,y0,y1 = box
    shell = Mesh()
    pitch = .493
    def h(y):
        return peak-pitch*abs(y-ridge)
    elevation(shell,(x0,y0),(x1,y0),h(y0),lod,openings[0])
    elevation(shell,(x1,y1),(x0,y1),h(y1),lod,openings[1])
    for x, high in ((x0,False),(x1,True)):
        p = [(x,y0,-1.04),(x,y1,-1.04),(x,y1,h(y1)),
             (x,ridge,peak),(x,y0,h(y0))]
        shell.poly(p if high else p[::-1],'board_batten',SIDING)
    for a,b,parts in ((y0-.22,ridge,south),(ridge,y1+.22,north)):
        for lo,hi,col,slot in parts:
            shell.poly([(lo,a,h(a)),(hi,a,h(a)),(hi,b,h(b)),(lo,b,h(b))],slot,col)
        eave = a if a<ridge else b
        shell.box(x0-.23,x1+.23,eave-.03,eave+.03,h(eave)-.125,h(eave),'wood',TRIM)
    if axis == 'v':
        m.add(shell, yaw=math.pi/2)
    else:
        m.add(shell)


def door(x,z,width=1.02):
    return W(x,width,z,z+2.10,door=True,depth=.19,leaf='#5e564c',head=None)


def window(x,z,width=1.13):
    return W(x,width,z,z+.78,depth=.15,frame=TRIM,bars=(0,1),head=None)


def build(b,lod,m,pieces):
    s = Mesh()
    span(s,(-31.04,18.96,-1.55,10.28),4.50,6.03,lod,
         [(-31.27,7.25,DARK,'roof_asphalt'),(7.25,19.19,RED,'roof_seam')],
         [(-31.27,7.25,WEST_RED,'roof_seam'),(7.25,19.19,RED,'roof_seam')],
         openings=([window(x,1.20) for x in (7,15,23,31,37)] + [door(40,-.05)],
                   [door(6,-.28,2.2),door(41,.11)] +
                   [window(x,1.38) for x in (11.5,18.6,24.8,31.3,45)]))
    span(s,(9.84,25.14,-19.52,-7.39),-13.45,6.64,lod,
         [(9.61,25.37,WING_RED,'roof_seam')],[(9.61,25.37,WING_RED,'roof_seam')],
         openings=([window(4,1.08),window(11.3,1.08)],[door(4,-.48), window(10,1.15)]))
    span(s,(-7.41,-1.53,-14.28,-9.84),-12.07,4.19,lod,
         [(-7.63,-1.31,RED,'roof_seam')],[(-7.63,-1.31,RED,'roof_seam')],
         axis='v')
    for x in (-24.3,-15.8,-7.65,.8):
        a,c=.05,2.33
        lo,hi=x-1.8,x+1.8
        height=lambda y:6.03-.493*(4.5-y)+.047
        s.poly([(lo,a,height(a)),(hi,a,height(a)),(hi,c,height(c)),(lo,c,height(c))],
               'glass','#485351')
        if not lod:
            for j in range(5):
                u=lo+(hi-lo)*j/4
                s.poly([(u-.028,a,height(a)+.012),(u+.028,a,height(a)+.012),
                        (u+.028,c,height(c)+.012),(u-.028,c,height(c)+.012)],
                       'metal','#77756a')
    for x in (6.55,15.3):
        a,c=-1.08,.39
        za,zc=(6.03-.493*(4.5-y)+.027 for y in (a,c))
        s.poly([(x-1.22,a,za),(x+1.22,a,za),(x+1.22,c,zc),(x-1.22,c,zc)],
               'metal_panel','#d5d2c6')
    for x in (-25.4,-13.9,-2.5,9.9):
        s.tube((x,4.17,5.82),(x,4.17,6.44),.12,n=8,slot='metal',color='#a9a5a0')
    if not lod:
        s.box(-22.71,-21.4,10.29,10.70,-.13,.11,'concrete',BASE)
    m.add(s,yaw=math.radians(-11.42))
