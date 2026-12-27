"""Sunderland diagonal field barn.
MEASURED USGS 18TYN700701 ridge 8.18, gradient .643.
FOUND bright metal-like roof and west track in MassGIS orthos, see out/research/na312-034.md.
INFERRED farm storage with full-height doors facing the track.
MADE UP siding, doors, vent leaves and lamps. LOOKS UNPROVEN.
"""
NAME = 'cloud_na312_034'
IDS = ['na312-034']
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
    barn = Mesh()
    oak, batten = '#756759', '#4c443d'
    skin(barn,-23.36,23.36,5.15,5.15,8.18,.643,('#e6e6dd','#cdd1cc'),oak,lod)
    # Tall machinery openings in the gable ends, field track to SW.
    for sign in (-1,1):
        g = Mesh()
        g.box(-4.92,4.92,0,.12,-1.2,4.92,'board_batten',oak)
        g.poly([(-4.92,0,4.92),(4.92,0,4.92),(0,0,8.075)],'wood',oak)
        slider(g,0,4.36 if sign<0 else 3.85,4.15,batten,'#807263',lod)
        for x in (-1.04,1.04):
            vent(g,x,5.12,1.15,1.04,batten,lod)
        if not lod:
            for x in (-4.76,-2.48,2.48,4.76):
                g.box(x-.093,x+.093,-.105,.03,.03,7.96-abs(x)*.643,'wood',batten)
            g.box(-.28,.28,-.46,.01,4.63,4.76,'metal','#393b36')
            g.box(-.21,.21,-.37,-.13,4.52,4.63,'glass','#e6d9b0')
        barn.add(g,(23.09*sign,0,0),sign*math.pi/2)
    for side in (-1,1):
        f = Mesh()
        f.box(-22.97,22.97,0,.13,-1.2,4.92,'board_batten',oak)
        f.box(-23,23,-.065,.015,.07,.34,'wood',batten)
        f.box(-23.34,23.34,-.24,.03,4.68,4.79,'wood','#aea596')
        if side<0:
            access(f,-20.9,batten,'#aea596',lod)
        if not lod:
            for j in range(1,31):
                x = -23+j*1.53
                if side<0 and j==1:
                    continue
                f.box(x-.14,x+.14,-.023,.04,.47,4.55,'wood','#393531')
                f.box(x-.114,x+.114,-.069,-.02,.5,4.52,'wood','#685c50')
                for z in (1.04,3.98):
                    f.box(x-.18,x+.03,-.089,-.061,z,z+.055,'metal',batten)
        barn.add(f,(0,side*4.92,0),math.pi if side>0 else 0)
    m.add(barn,yaw=.52744)
