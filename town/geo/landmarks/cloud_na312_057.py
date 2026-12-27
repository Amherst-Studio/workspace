"""Red-roofed field barn west of the road, Sunderland.
MEASURED 18TXN699701 gradient .675, ridge 8.07.
FOUND dark oxidised-looking pitches in MassGIS orthos, see out/research/na312-057.md.
INFERRED road-facing doors to east, drying barn form.
MADE UP framing, vents, sliding hardware and entry lights. LOOKS UNPROVEN.
"""
NAME = 'cloud_na312_057'
IDS = ['na312-057']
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
    body=Mesh()
    wood,trim,rail='#654e40','#927764','#493c35'
    skin(body,-18.75,18.75,5.08,5.08,8.07,.675,('#96766d','#715e55'),rail,lod)
    for end in (-1,1):
        f=Mesh()
        f.box(-4.81,4.81,0,.15,-1.2,4.72,'board_batten',wood)
        f.poly([(-4.81,0,4.72),(4.81,0,4.72),(0,0,7.97)],'wood',wood)
        if end>0:
            slider(f,-.54,4.51,4.03,'#594236',trim,lod)
            access(f,3.2,rail,trim,lod)
            vent(f,0,5.18,2.06,1.45,trim,lod)
        else:
            slider(f,0,3.4,3.67,wood,trim,lod)
            for x in (-1.34,0,1.34):
                vent(f,x,4.97,.81,1.13,rail,lod)
        if not lod:
            for x in (-4.7,4.7):
                f.box(x-.094,x+.094,-.105,.015,.11,4.72,'wood',trim)
            f.box(-4.81,4.81,-.13,.05,4.51,4.68,'wood',rail)
        body.add(f,(end*18.46,0,0),end*math.pi/2)
    for side in (-1,1):
        f=Mesh()
        f.box(-18.31,18.31,0,.12,-1.2,4.72,'wood',rail)
        f.box(-18.45,18.45,-.14,.05,.11,.33,'wood',trim)
        f.box(-18.55,18.55,-.23,.04,4.42,4.55,'wood',rail)
        # Tall vertical shutters between the timber bents.
        for j in range(10):
            c=-16.44+3.655*j
            tone=('#735548','#6c5344','#695042')[j%3]
            if lod:
                f.box(c-1.75,c+1.75,-.076,.02,.36,4.39,'board_batten',tone)
                continue
            for k in range(6):
                u=c+.592*(k-2.5)
                f.box(u-.278,u+.278,-.086,.014,.37,4.41,'wood',tone)
                if k%2==0:
                    for z in (1.08,3.68):
                        f.box(u-.32,u+.08,-.126,-.065,z,z+.06,'metal','#403b35')
            f.box(c-1.81,c-1.72,-.12,.03,.29,4.48,'wood',trim)
            f.box(c-1.74,c+1.74,-.15,-.08,2.18,2.27,'wood',rail)
        body.add(f,(0,side*4.81,0),math.pi if side>0 else 0)
    m.add(body,yaw=-.2269)
