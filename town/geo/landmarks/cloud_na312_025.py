"""Sunderland field building.
MEASURED 2024 3DEP tile 18TYM700699, 5.55 m ridge with 1:4 fall.
FOUND pale ribbed roof in both MassGIS orthos. Sources and patches in out/research/na312-025.md.
INFERRED enclosed work shed, south access across grass.
MADE UP every opening, muted panel colours, rain goods and hardware. LOOKS UNPROVEN.
"""
NAME = 'cloud_na312_025'
IDS = ['na312-025']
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
    shell = Mesh()
    trim, panel = '#d4d1bc', '#92988b'
    # Broad, shallow metal roof. The ridge drifts south relative to the old survey.
    skin(shell,-15.61,15.61,7.7,7.7,5.55,.25,('#e0dfd3','#cfcec2'),trim,lod)
    for side in (-1,1):
        end = Mesh()
        end.poly([(-7.45,0,3.59),(7.45,0,3.59),(0,0,5.435)],"metal_panel",panel)
        end.box(-7.45,7.45,0,.14,-1.17,3.59,'metal_panel',panel)
        vent(end,0,3.78,1.4,.64,trim,lod)
        if side == -1:
            slider(end,0,5.1,3.18,'#717e75',trim,lod)
        else:
            access(end,3.8,'#51675d',trim,lod)
        shell.add(end,(side*15.15,0,0),side*math.pi/2)
    for side in (-1,1):
        wall = Mesh()
        wall.box(-15.01,15.01,0,.18,-1.2,.31,'concrete','#827f76')
        wall.box(-15.01,15.01,0,.18,.31,3.59,'metal_panel',panel)
        wall.box(-15.41,15.41,-.32,.1,3.41,3.55,'metal',trim)
        if side < 0:
            access(wall,-3.9,'#425d52',trim,lod)
            slider(wall,3.15,4.8,3.07,'#667468',trim,lod)
        for x in ([-12,-8,9,13] if side < 0 else [-12,-6,0,6,12]):
            wall.box(x-1.14,x+1.14,-.035,.01,2.34,3.12,'glass','#48585b')
            if not lod:
                for u in (x-1.14,x-.38,x+.38,x+1.14):
                    wall.box(u-.035,u+.035,-.115,-.02,2.3,3.17,'metal',trim)
                for z in (2.29,3.12):
                    wall.box(x-1.2,x+1.2,-.13,.01,z,z+.06,'metal',trim)
        if not lod:
            for x in (-14.9,-9.9,6.7,14.9) if side<0 else (-14.9,-9,-3,3,9,14.9):
                wall.box(x-.073,x+.073,-.086,.01,.31,3.4,'metal',trim)
            for x in (-14.61,14.61):
                wall.box(x-.06,x+.06,-.18,-.04,.13,3.42,'metal',trim)
        shell.add(wall,(0,side*7.45,0),math.pi if side>0 else 0)
    m.add(shell,yaw=-.0606)
