"""Sunderland roadside barn with a streaked south roof.
MEASURED 18TXM699699 and 18TXN699701, slope .622 and apex 8.18.
FOUND mixed pale sheets opposite dark north pitch, MassGIS orthos in out/research/na312-052.md.
INFERRED ventilated drying shed facing road on west.
MADE UP hardware, boarding, vent positions and door sizes. LOOKS UNPROVEN.
"""
NAME = 'cloud_na312_052'
IDS = ['na312-052']
import math
from mesh import Mesh


def slider(f, c, w, h, paint, iron, lod):
    """Paired plank leaves hung on a metal track, viewed facing the wall."""
    box = f.box
    a, b = c-w/2, c+w/2
    box(a-.12,b+.12,-.046,.02,0,h+.15,'wood','#322f2b')
    for x in (a,c):
        box(x+.018,x+w/2-.018,-.123,-.05,.06,h,'board_batten',paint)
        if lod:
            continue
        for z in (.18,h-.22):
            box(x+.03,x+w/2-.03,-.165,-.12,z,z+.13,'wood',iron)
        for u in (x+.1,x+w/2-.17):
            box(u,u+.07,-.19,-.13,h-.34,h+.18,'metal','#413f39')
        for u in (x+.04,x+w/2-.12):
            box(u,u+.08,-.158,-.12,.08,h,'wood',iron)
    box(c-.87*w,c+.87*w,-.24,-.03,h+.13,h+.23,'metal',iron)
    if not lod:
        for x in (c-.16,c+.16):
            f.tube((x,-.23,.95),(x,-.23,1.23),.025,slot='metal',color='#333331')
            for z in (.95,1.23):
                box(x-.03,x+.03,-.24,-.12,z-.026,z+.026,'metal','#363632')
        box(a-.22,b+.22,-.65,.04,-.32,.035,'concrete','#89857c')


def vent(f, x, z, w, h, trim, lod):
    f.box(x-w/2,x+w/2,-.048,.01,z,z+h,'wood','#292929')
    if not lod:
        for u in (x-w/2,x+w/2):
            f.box(u-.04,u+.04,-.105,.02,z-.04,z+h+.04,'wood',trim)
        for i in range(8):
            t=z+h*i/8
            f.extrude([(-.14,t),(-.04,t+.05),(-.04,t+.08),(-.14,t+.03)],
                      x-w/2,x+w/2,'wood',trim)


def access(f, x, color, trim, lod):
    f.box(x-.54,x+.54,-.028,.01,0,2.21,'wood',color)
    if lod:
        return
    for u in (x-.56,x+.56):
        f.box(u-.06,u+.06,-.15,.03,0,2.25,'wood',trim)
    f.box(x-.64,x+.64,-.18,.02,2.14,2.27,'wood',trim)
    f.box(x-.56,x+.56,-.28,.02,-.12,.04,'metal','#99968e')
    f.box(x+.31,x+.38,-.11,-.02,.94,1.13,'metal','#383831')
    f.box(x+.19,x+.38,-.155,-.1,1,1.04,'metal','#aaa698')
    f.box(x-.15,x+.15,-.3,.01,2.53,2.65,'metal','#474b49')
    f.box(x-.1,x+.1,-.255,-.09,2.41,2.53,'glass','#e6dabc')


def skin(m, a, b, south, north, ridge, pitch, colors, trim, lod):
    """Closed folded sheet and rakes. Coordinates along and across the ridge."""
    for sign, span, col in zip((-1,1),(south,north),colors):
        v = sign*span
        e = ridge-pitch*span
        profile = [(0,ridge),(v,e),(v,e-.115),(0,ridge-.115)]
        m.extrude(profile,a,b,'roof_seam',col)
        if not lod:
            for x in (a-.035,b):
                m.extrude(profile,x,x+.035,'wood',trim)
            for i in range(1,round((b-a)/.9)):
                x = a+i*(b-a)/round((b-a)/.9)
                m.extrude([(0,ridge-.01),(v,e-.01),(v,e+.026),(0,ridge+.026)],
                          x-.014,x+.014,'metal',col)
    m.box(a,b,-.105,.105,ridge-.009,ridge+.066,'metal',colors[0])


def build(b, lod, m, pieces):
    frame = Mesh()
    board, post = '#756050', '#493c33'
    skin(frame,-18.67,18.67,5.06,5.06,8.18,.622,('#dedbd1','#535653'),post,lod)
    # Uneven replacement strips along the light pitch, only visible up close.
    if not lod:
        for x, w in [(-16,.73),(-13.4,1.32),(-9.1,.54),(-6,.77),(.3,1.7),(7.4,.61),(13,1.32)]:
            frame.extrude([(-5,5.07),(-.1,8.118),(-.1,8.132),(-5,5.084)],
                          x,x+w,'metal','#c8c6bc')
    for end in (-1,1):
        f = Mesh()
        f.box(-4.74,4.74,0,.15,-1.18,5.13,'wood',board)
        f.poly([(-4.74,0,5.13),(4.74,0,5.13),(0,0,8.07)],'board_batten',board)
        slider(f,0,4.1 if end<0 else 3.6,4.27,post,'#896f57',lod)
        vent(f,0,5.58,1.76,1.24,post,lod)
        f.box(-4.7,4.7,-.095,.04,4.87,5.05,'wood',post)
        if not lod:
            for x in (-3.68,3.68):
                vent(f,x,2.6,1.05,1.54,'#675345',lod)
                f.box(x-.31,x+.31,-.19,.02,-.7,.46,'stone','#80796d')
        frame.add(f,(18.35*end,0,0),end*math.pi/2)
    for side in (-1,1):
        f = Mesh()
        f.box(-18.2,18.2,0,.13,-1.2,5.13,'board_batten',board)
        for z in (.27,2.49,4.82):
            f.box(-18.21,18.21,-.076,.012,z,z+.14,'wood',post)
        for j in range(12):
            x = -16.67+j*3.03
            if not lod:
                for u in (x-.94,x,x+.94):
                    for z in (.48,2.74):
                        f.box(u-.19,u+.19,-.036,.02,z,z+1.94,'wood','#3e342e')
                        f.box(u-.16,u+.16,-.083,-.03,z+.04,z+1.9,'wood','#806c58')
                        f.box(u-.18,u+.18,-.115,-.08,z+1.68,z+1.74,'metal','#51493f')
            f.box(x-1.51,x-1.4,-.11,.02,.06,4.99,'wood',post)
        frame.add(f,(0,side*4.74,0),math.pi if side>0 else 0)
    m.add(frame,yaw=-.2422)
