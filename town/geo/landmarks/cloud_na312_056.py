"""Long silver field barn, Sunderland.
MEASURED USGS 18TXN699701 ridge 8.03 m and slope .538.
FOUND smooth light roof on isolated field strip (MassGIS, out/research/na312-056.md).
INFERRED enclosed equipment barn.
MADE UP metal panels, light slots, access bays, runoff and colours. LOOKS UNPROVEN.
"""
NAME = 'cloud_na312_056'
IDS = ['na312-056']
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
    shell=Mesh()
    metal,trim,leaf='#9c9e91','#555c54','#69746b'
    skin(shell,-23.33,23.33,5.22,5.22,8.03,.538,('#d9dfda','#c6ccc9'),trim,lod)
    for side in (-1,1):
        face=Mesh()
        face.box(-4.93,4.93,0,.19,-1.2,5.27,'metal_panel',metal)
        face.poly([(-4.93,0,5.27),(4.93,0,5.27),(0,0,7.93)],'metal_panel',metal)
        if side<0:
            slider(face,0,5.32,4.58,leaf,trim,lod)
            access(face,-3.71,leaf,trim,lod)
        else:
            slider(face,0,4.62,4.07,leaf,trim,lod)
        vent(face,0,5.72,2.21,.93,trim,lod)
        if not lod:
            for v in (-4.83,4.83):
                face.box(v-.077,v+.077,-.09,.03,.02,5.26,'metal',trim)
            face.box(-4.89,4.89,-.14,.02,5.06,5.23,'metal',trim)
        shell.add(face,(23.07*side,0,0),side*math.pi/2)
    # Break the side cladding at a continuous high strip of translucent panels.
    for sign in (-1,1):
        f=Mesh()
        for a,c,slot,color in [(-1.2,.38,'block','#7e7b71'),(.38,4.17,'metal_panel',metal),
                               (4.17,4.89,'glass','#68767a'),(4.89,5.27,'metal_panel',metal)]:
            f.box(-22.88,22.88,.09 if slot=='glass' else 0,.16,a,c,slot,color)
        f.box(-23.29,23.29,-.32,.04,5.01,5.18,'metal',trim)
        f.box(-22.91,22.91,-.064,.065,4.1,4.19,'metal',trim)
        for i in range(16):
            x=-22.79+i*45.58/15
            f.box(x-.08,x+.08,-.072,.12,.32,5,'metal',leaf)
            if not lod and i<15:
                for u in (x+1,x+2):
                    f.box(u-.025,u+.025,-.02,.13,4.18,4.92,'metal','#b9b9ad')
        if not lod:
            for x in (-21.95,21.95):
                f.box(x-.07,x+.07,-.24,-.09,.38,5.02,'metal',trim)
                f.tube((x,-.16,.41),(x,-.5,.21),.083,n=8,slot='metal',color=trim)
            if sign>0:
                f.box(-19.5,-18.94,-.26,.04,1.18,1.86,'metal',trim)
                f.tube((-19.22,-.11,.08),(-19.22,-.11,1.27),.052,slot='metal',color=trim)
        shell.add(f,(0,sign*4.93,0),math.pi if sign>0 else 0)
    m.add(shell,yaw=-.2284)
