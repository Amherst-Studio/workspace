"""Sunderland, connected farmstead around the yard.
MEASURED USGS 18TXN699701. Three ridges in line, a cross barn and two apron slopes.
FOUND grey west roofs, bright sheet-metal east wing, brown yard skirt.
See out/research/na312-055.md for MassGIS imagery and interpretation.
INFERRED domestic west range, taller barn to east, south-facing yard entries.
MADE UP all openings, wall finishes, chimney detailing and drainage. LOOKS UNPROVEN.
"""
NAME = 'cloud_na312_055'
IDS = ['na312-055']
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
    yard = Mesh()
    trim, wall, stone = '#dad4bf','#b1ad98','#797669'
    grey, dark = '#98988e','#65665f'

    def sash(f,x,z):
        f.box(x-.49,x+.49,-.035,.01,z,z+1.43,'glass','#384749')
        if lod:
            return
        for u in (x-.51,x+.51):
            f.box(u-.058,u+.058,-.146,.014,z-.05,z+1.49,'wood',trim)
        for t in (z-.07,z+1.43):
            f.box(x-.59,x+.59,-.17,.01,t,t+.09,'wood',trim)
        f.box(x-.48,x+.48,-.1,-.031,z+.67,z+.75,'wood',trim)
        f.box(x-.02,x+.02,-.075,-.029,z,z+1.43,'wood',trim)

    # Street gable, lower connecting ell and taller kitchen block.
    for j,(a,c,s,n,y,h,p) in enumerate([
            (-21.83,-11.18,7.24,15.46,11.17,8.74,.96),
            (-11.18,-5.66,7.24,15.46,12.19,6.72,.31),
            (-5.66,2.26,8.56,19.15,13.79,8.82,.575)]):
        wing=Mesh()
        skin(wing,a-.09,c+.09,y-s,n-y,h,p,(grey,dark),trim,lod)
        for sign,d in [(-1,y-s),(1,n-y)]:
            z=h-(d-.2)*p-.09
            f=Mesh()
            f.box(a,c,0,.16,-1.18+j*.02,z,'clapboard',wall,skip='lr')
            f.box(a,c,-.04,.015,-1,.26,'stone',stone,skip='lr')
            f.box(a,c,-.21,.03,z-.2,z-.055,'wood',trim,skip='lr')
            if j==0:
                for x in (-20.57,-18.55,-14.48,-12.47):
                    sash(f,x if sign<0 else -33.01-x,.96)
                if sign<0:
                    access(f,-16.51,'#414e49',trim,lod)
                    f.box(-17.34,-15.68,-1.13,-.06,-.6,.035,'stone',stone)
            elif j==1:
                sash(f,-9.74,1.09)
                if sign<0:
                    access(f,-7.5,'#635949',trim,lod)
            else:
                for x in (-4.5,-1.77,.78):
                    sash(f,x,3.56)
                    if sign>0 or x!=-1.77:
                        sash(f,x,.85)
                if sign<0:
                    access(f,-1.77,'#45504b',trim,lod)
            if not lod:
                f.box(a+.08,a+.19,-.146,-.026,.18,z-.13,'metal',trim)
            wing.add(f,(0 if sign<0 else a+c,sign*(d-.2),0),math.pi if sign>0 else 0)
        for end in (-1,1):
            f=Mesh()
            u,v=((s-y+.2,n-y-.2) if end>0 else (y-n+.2,y-s-.2))
            f.poly([(u,0,-1.2),(v,0,-1.2),(v,0,h-p*v-.09),(0,0,h-.09),
                    (u,0,h+p*u-.09)],'clapboard',wall)
            if (end<0 and j==0) or (end>0 and j==2):
                for x in (-1.87,1.87):
                    sash(f,x,3.35)
                    if j==0:
                        sash(f,x,1.02)
                vent(f,0,6.42,.76,.82,trim,lod)
            wing.add(f,(a if end<0 else c,0,0),end*math.pi/2)
        yard.add(wing,(0,y,0))
    yard.box(-17,-16.36,11.38,12,7.84,9.48,'brick','#785448')
    yard.box(-17.09,-16.27,11.3,12.08,9.48,9.58,'stone',stone)
    # Barn ridge runs up the yard. Across the ridge positive v points west.
    barn=Mesh()
    wood='#786554'
    skin(barn,-13.59,12.71,4.16,4.55,7.92,.79,('#dbdbce','#aaaba3'),wood,lod)
    for sign,d in [(-1,4.16),(1,4.55)]:
        f=Mesh()
        f.box(-13.39,12.49,0,.18,-1.16,7.83-(d-.18)*.79,'board_batten',wood,skip='lr')
        if sign>0:
            slider(f,-3.7,3.9,3.47,'#594539','#90745b',lod)
            access(f,10.25,'#453c33',trim,lod)
        barn.add(f,(0 if sign<0 else -.90,sign*(d-.18),0),math.pi if sign>0 else 0)
    for x in (-13.39,12.49):
        barn.poly([(x,-3.98,-1.12),(x,4.37,-1.12),(x,4.37,4.39),(x,0,7.83),
                   (x,-3.98,4.65)][::1 if x>0 else -1],'board_batten',wood)
    g=Mesh()
    vent(g,0,5.27,1.23,1.24,wood,lod)
    slider(g,0,3.64,3.92,'#514235','#998368',lod)
    barn.add(g,(12.49,0,0),math.pi/2)
    # East lean-to, south apron and low red-brown canopy along the yard.
    barn.extrude([(-11.07,3.25),(-4,4.64),(-4,4.5),(-11.07,3.11)],
                 -13.59,12.71,'roof_seam','#c5c6b9')
    barn.box(-13.37,12.48,-10.88,-4.02,-1.13,3.16,'wood','#887465')
    for x in (-13.37,12.48):
        barn.poly([(x,-10.88,3.16),(x,-4.02,3.16),(x,-4.02,4.56)][::1 if x>0 else -1],
                  'wood',wood)
    barn.extrude([(4.29,3.52),(6.34,2.71),(6.34,2.58),(4.29,3.39)],
                 -12.67,-.15,'roof_seam','#714a42')
    for x in (-12.43,-8.92,-5.31,-.37):
        barn.box(x-.09,x+.09,6,6.18,-.58,2.74,'wood',wood)
    yard.add(barn,(6.22,0,0),math.pi/2)
    yard.extrude([(-18.08,2.82),(-13.35,4.66),(-13.35,4.53),(-18.08,2.69)],
                 1.67,10.36,'roof_seam','#8f9085')
    yard.box(1.87,10.18,-17.88,-13.4,-1.15,2.78,'wood',wood)
    for x in (1.87,10.18):
        yard.poly([(x,-17.88,2.78),(x,-13.39,2.78),(x,-13.39,4.6)][::1 if x>2 else -1],
                  'wood',wood)
    apron=Mesh()
    slider(apron,6,3.1,2.37,'#685041','#aa9782',lod)
    yard.add(apron,(0,-17.88,0))
    m.add(yard,yaw=-.22316)
