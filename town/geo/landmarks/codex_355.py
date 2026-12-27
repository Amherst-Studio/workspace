"""Applewood.
MEASURED: wing spans, hips and lower central projections from 2015 returns.
FOUND: courtyard porches, pale siding, glazed gables and extension framing
https://www.loomiscommunities.org/the-loomis-communities-expands-2-locations/
INFERRED: completed low addition and porte cochere geometry.
MADE UP: outer elevations, exact bay spacing, utility fittings and thresholds.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME = 'codex_applewood'
IDS = ['toa-355']
WHITE = '#eeeae1'
ROOF = '#9f9b93'


def finish_bay(f,o,main):
    """Cased openings with the outer stop standing proud of the siding."""
    a,b,z,h=(o[k] for k in ('x0','x1','z0','z1'))
    for edge in (a-.082,b):
        bx(f,edge,edge+.082,0,.057,z,h,WHITE,'wood','bd')
    bx(f,a-.103,b+.103,0,.077,h,h+.088,WHITE,'wood')
    if not o.get('door'):
        bx(f,a-.098,b+.098,0,.135,z-.085,z,WHITE,'wood')
        bx(f,a,b,.083,.137,z-.106,z-.085,'#b4b4a7','metal','u')
        n=o['bars'][0]+1
        for i in range(1,n):
            u=a+(b-a)*i/n
            bx(f,u-.032,u+.032,-.179,-.092,z+.064,h-.064,WHITE,'wood')
        return

    x=(a+b)/2
    bx(f,a-.02,b+.02,-.32,.11,z+.006,z+.032,'#a39d90','metal','d')
    for side in (-1,1):
        u=x+side*.5
        bx(f,u-.4,u+.4,-.34,-.323,z+.07,z+.27,'#9d9b91','metal')
        bx(f,u-.36,u+.36,-.339,-.25,h-.151,h-.055,'#8c8e88','metal')
        bx(f,u-.026,u+.026,-.24,-.15,h-.09,h+.011,'#646864','metal')
        bx(f,u-.032,u+.032,-.32,-.14,h-.055,h-.022,'#83847c','metal')
        if main:
            u=x+side*.135
            for level in (.86,1.48):
                bx(f,u-.018,u+.018,-.33,-.204,z+level-.014,z+level+.014,METAL,'metal')
            f.tube((u,.203,z+.82),(u,.203,z+1.52),.022,n=8,slot='metal',color='#c9b894')
    if main:
        # Flush mat, canopy light, push plate and a shallow approach ramp.
        bx(f,x-.92,x+.92,.15,1.05,z+.006,z+.018,'#494942','paint','d')
        bx(f,a-.42,a-.21,0,.089,1.28,1.57,IRON,'metal')
        bx(f,a-.388,a-.242,.09,.105,1.32,1.51,METAL,'metal')
        bx(f,x-.78,x+.78,0,.57,h+.32,h+.41,WHITE,'metal','')
        bx(f,x-.66,x+.66,.16,.53,h+.27,h+.32,'#ffe6ae','lit_glass','u')
        f.extrude([(-1.6,.35),(-5.5,.03),(-5.5,-.28),(-1.6,-.28)],
                  a+.04,b-.04,'concrete','#bbb6ac')
        for u in (x-.92,x+.92):
            for d in (1.9,5.2):
                top=1.27-(d-1.6)*.082
                f.tube((u,-d,top-.99),(u,-d,top),.029,n=8,slot='metal',color=IRON)
            f.tube((u,-1.75,1.26),(u,-5.35,.963),.038,n=8,slot='metal',color=IRON)


def draw(m, b, lod, pieces):
    def wing(a, c, d, e, z, axis='u'):
        pitched(m, a, c, d, e, z, 20.5, axis, True, .42, ROOF, lod=lod)

    # Ridge jogs at the transitions between groups of apartments.
    wing(-62.8, -23, 25.95, 45.2, 6.28)
    wing(-42, 16.2, 27.55, 46.9, 6.2)
    wing(-62.7, -43.9, -10.6, 45.7, 6.21, 'v')
    wing(-76.5, -44, -10.5, 8.5, 6.4)
    wing(-2.55, 16.45, -21.8, 25.5, 6.24, 'v')
    wing(-3.95, 15.2, 7, 46.5, 6.33, 'v')
    wing(3, 43, -23.25, -4.15, 6.41)
    wing(23, 66, -24.85, -5.85, 6.2)
    wing(46.9, 65.8, -68.4, -5, 6.19, 'v')
    pitched(m, -.9, 15.9, -41, -12, 4.06, 26, 'v', True, .45, ROOF, lod=lod)
    wing(-20.4, 4, -19.9, -3.7, 4.9)
    wing(-33, -19.8, -25, -6, 4.25, 'v')

    def elevation(p, end, count, porch=(), door=-1, height=6.15, big=False, turn=False):
        # turn: p and end run the other way round the outline; bays keep their places
        def facade(f, length):
            ops = []
            for i, x in enumerate(bays(length, count, .42) if length>2 else []):
                i = count-1-i if turn else i
                w = min((length-.84)/count-.72, 4.6 if big else (2.6 if i%3==0 else 1.85))
                if i == door:
                    ops.append(W(x, 2, .35, 2.45, door=True, leaf=WHITE))
                    bx(f,x-1.55,x+1.55,0,1.6,-.48,.35,STONE,'concrete')
                    if not lod:
                        lamp(f,x+1.28,2.23)
                else:
                    ops.append(W(x,w,.54 if big else 1,2.65,bars=(2 if w>2 else 1,0),
                                 head=None,sill=False,frame=WHITE))
                if height>5.5:
                    ops.append(W(x,w,3.52 if big else 4,5.65,bars=(2 if w>2 else 1,0),
                                 head=None,sill=False,frame=WHITE))
                if i in porch:
                    pitched(f,x-3,x+3,-1.7,3.8,height,25,'v',False,.2,ROOF,WHITE,lod)
                    for u in (x-2.8,x+2.8):
                        bx(f,u-.1,u+.1,1.35,1.55,-.3,height,WHITE,'wood','')
                    bx(f,x-3,x+3,0,1.65,3.05,3.28,WHITE,'wood')
                    bx(f,x-3,x+3,1.52,1.63,4.1,4.2,WHITE,'wood','')
                    if not lod:
                        for k in range(25):
                            u=x-2.7+k*.225
                            q(f,u-.025,u+.025,3.28,4.1,1.58,WHITE,'wood')
            wall(f,length,-1.2,height,'#ded6ca' if count%2 else '#e0dbd0',ops,lod,'clapboard')
            if not lod:
                if p == (-19.8,-20.8):
                    # Replace the stock brass handles with full-length pulls.
                    f.f=[face for face in f.f if face[2] != "#b09a5e"]
                for o in ops:
                    if o['z0'] < 3:
                        finish_bay(f,o,p==(-19.8,-20.8))
                bx(f,.09,length-.09,0,.07,2.97,3.06,WHITE,'wood')
                if length > 2:
                    downpipe(f,length-.19 if turn else .19,height-.15)
        face(m,p,end,facade)

    elevation((-33,45.2),(-62.7,45.2),7,(3,),turn=True)
    elevation((-33,46),(-33,45.2),1,turn=True)
    elevation((16,46),(-33,46),10,(3,7),turn=True)
    elevation((-43.9,27.65),(-3,27.65),9,(3,7))
    elevation((-43.9,-10.5),(-43.9,27.65),8,(1,5),1)
    elevation((-3,27.65),(-3,16),3,(1,))
    elevation((-3,16),(-2.55,16),1)
    elevation((-2.55,16),(-2.55,-5.7),5)
    elevation((-62.7,45.2),(-62.7,8.5),8,(4,),turn=True)
    elevation((-62.7,8.5),(-76.5,8.5),3)
    elevation((-76.5,8.5),(-76.5,-10.5),4,door=2)
    elevation((-76.5,-10.5),(-43.9,-10.5),7,(2,))
    elevation((16,-5.85),(16,46),11,(2,8))
    elevation((66,-5.85),(16,-5.85),11,(3,8))
    elevation((66,-67),(66,-5.85),14,(3,8,11))
    elevation((46.9,-67),(66,-67),4)
    elevation((46.9,-24.85),(46.9,-67),9,(2,7),2)
    elevation((14.6,-23.25),(33,-23.25),4)
    elevation((33,-23.25),(33,-24.85),1)
    elevation((33,-24.85),(46.9,-24.85),3,(1,))
    elevation((14.6,-39.5),(14.6,-23.25),3,height=4.14)
    elevation((-1,-39.5),(14.6,-39.5),3,door=1,big=True,height=4.14)
    elevation((-1,-20.8),(-1,-39.5),4,big=True,height=4.14)
    elevation((-19.8,-20.8),(-1,-20.8),4,door=2,height=4.93)
    elevation((-2.55,-5.7),(-19.8,-5.7),3,height=4.93,big=True)
    elevation((-19.8,-6),(-33,-6),3,height=4.25,big=True)
    elevation((-33,-6),(-33,-25),4,height=4.25)
    elevation((-33,-25),(-19.8,-25),3,height=4.25)
    elevation((-19.8,-25),(-19.8,-20.8),1,height=4.25)
    # Faceted lobby at the junction with the covered drive.
    m.tube((-.3,-20.8,-.7),(-.3,-20.8,7.8),3.72,n=10,slot='clapboard',color=WHITE)
    m.tube((-.3,-20.8,7.8),(-.3,-20.8,9.27),4,0,n=10,slot='roof_asphalt',color=ROOF)
    for k in range(5,10):
        ang=(k+.5)*math.pi/5
        pane=Mesh()
        q(pane,-.92,.92,4.75,7.36,3.56,GLASS,'glass')
        q(pane,-.9,.9,.55,3.95,3.56,GLASS,'glass')
        bx(pane,-.045,.045,3.56,3.64,.55,7.36,WHITE,'wood')
        m.add(pane,at=(-.3,-20.8,0),yaw=ang+math.pi/2)
    wing(-19.4,-2,-26,-20.4,3.48)
    for x in (-18.8,-13,-7,-2.6):
        m.box(x-.16,x+.16,-25.6,-25.28,-.32,3.62,'wood',WHITE)
        if not lod:
            m.box(x-.23,x+.23,-25.67,-25.21,-.37,.58,'concrete','#afa89c')
            m.box(x-.26,x+.26,-25.7,-25.18,.58,.67,'stone',STONE)
            m.box(x-.24,x+.24,-25.68,-25.2,3.04,3.25,'wood',WHITE)
    if not lod:
        m.box(-19.18,-2.18,-25.62,-25.23,3.25,3.48,'wood',WHITE)
        for x in (-16,-10,-5):
            m.box(x-.28,x+.28,-23.45,-22.88,3.19,3.31,'metal',METAL)
            m.box(x-.24,x+.24,-23.41,-22.92,3.15,3.19,'lit_glass','#f6e5bc','u')
    # Corner rooms turn diagonally out of the main roof.
    for x,y,angle in [(-53,35.5,135),(5.8,37,45),(56,-15,45)]:
        room=Mesh()
        pitched(room,0,16,-4,4,6.36,22,'u',True,.32,ROOF,lod=lod)
        room.box(5,16,-4,4,-1.2,6.36,'clapboard','#d4cfc6')
        for z in (1,4):
            for v in (-2.45,0,2.45):
                room.box(16,16.08,v-.9,v+.9,z,z+1.6,'glass',GLASS,'l')
                room.box(16.08,16.13,v-.04,v+.04,z,z+1.6,'wood',WHITE,'l')
        m.add(room,at=(x,y,0),yaw=math.radians(angle))
    for x,y in [(-53,36),(6,36),(56,-15)]:
        m.box(x-2,x+2,y-2,y+2,8.5,10.4,'wood',WHITE)
        wing(x-2.1,x+2.1,y-2.1,y+2.1,10.42)
        if not lod:
            for k in range(4):
                m.box(x-1.85+k,x-1.1+k,y-2.03,y+2.03,9.5,10.25,'glass',GLASS)
    if not lod:
        for x,y in [(-54,16),(-35,37),(-16,36),(6,10),(29,-14),(56,-48)]:
            m.tube((x,y,9),(x,y,10.24),.18,slot='metal',color=DARK)

draw.angle = -4.13
build = turned(draw)
