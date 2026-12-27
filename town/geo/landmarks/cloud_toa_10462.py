"""Nutting Avenue T-plan, Amherst. No occupant or affiliation assumed.
Measured crossing gables, vent boxes and gallery from MA_Western_1_B24.
Partial south elevation and roof from the November 2025 Commons campus aerial.
Other bay counts, doors, gallery supports and trim inferred. See research note.
"""
import os
import sys
import shapely as sh
from mesh import Mesh
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import W, bx, face, lamp, louvre, turned, uv, wall

NAME = 'nutting_gallery'
IDS = ['toa-10462']
CLAY = '#70534b'
SASH = '#eee9df'
ROOF = '#898680'
EDGE = '#d4d0c5'
GLASS = '#364450'
STEEL = '#474446'
RIDGE = 7.73
EAVE = 6.09
CORE = 4.36


def roof(m, ring, lod):
    # Divide the two intersecting gables along the four measured valleys.
    footprint = sh.Polygon(ring)
    lines = [sh.LineString([(-22,0),(15,0)]),sh.LineString([(CORE,-20),(CORE,20)])]
    for s in (-1,1):
        lines.append(sh.LineString([(CORE-12,-12*s),(CORE+12,12*s)]))
    regions = [footprint]
    from shapely.ops import split
    for line in lines:
        regions = [part for r in regions for part in split(r,line).geoms]
    for r in regions:
        P = list(sh.orient_polygons(r).exterior.coords)[:-1]
        m.poly([(x,y,RIDGE-.25*min(abs(x-CORE),abs(y))) for x,y in P],
               'roof_asphalt',ROOF)
    for x in (-7.82,-5.42,-3.02):
        m.box(x-.43,x+.43,2.42,3.48,6.84,7.39,'metal_panel','#7a7974')
        m.box(x-.51,x+.51,2.36,3.54,7.39,7.53,'metal_panel','#deddd5','d')
        if not lod:
            for z in (7.18,7.26,7.34):
                m.box(x-.38,x+.38,3.48,3.51,z,z+.035,'metal',STEEL,'f')
    m.tube((.42,.27,7.60),(.42,.27,8.17),.115,n=8,slot='metal',color=STEEL)
    if not lod:
        m.tube((.42,.27,8.15),(.42,.27,8.21),.16,n=8,slot='metal',color=EDGE)


def gallery(f,L,lod):
    # Deck is part of the recorded projection. The ground entrance is behind it.
    bx(f,0,L,0,2.24,3.55,3.79,'#aaa49a','concrete','')
    bx(f,0,L,0,2.23,3.79,3.84,EDGE,'concrete','')
    for x in (.19,3.17,9.85,L-.19):
        bx(f,x-.105,x+.105,1.43,1.64,-.47,3.55,SASH,'paint','u')
        if not lod:
            bx(f,x-.16,x+.16,1.38,1.69,-.48,.25,'#999389','concrete','')
            bx(f,x-.16,x+.16,1.38,1.69,3.37,3.55,EDGE,'paint','')
    bx(f,0,L,2.09,2.2,4.78,4.87,STEEL,'metal','')
    bx(f,0,L,2.11,2.18,3.94,4,STEEL,'metal','')
    for x in (.1,2.26,4.4,6.52,8.65,10.79,L-.1):
        bx(f,x-.045,x+.045,2.1,2.19,3.84,4.78,STEEL,'metal','')
    for x in (.1,L-.1):
        bx(f,x-.05,x+.05,0,2.09,4.78,4.87,STEEL,'metal','')
        for i in range(1,3 if lod else 14):
            y = 2.09*i/(3 if lod else 14)
            bx(f,x-.022,x+.022,y-.022,y+.022,3.84,4.78,STEEL,'metal','')
    if not lod:
        for n in range(1,90):
            if n%15:
                x=.1+(L-.2)*n/90
                bx(f,x-.017,x+.017,2.13,2.165,4,4.78,STEEL,'metal','')
    # Thin flush walk from the threshold out to the path, falling towards the lawn.
    bx(f,5.23,7.8,0,1.34,-.39,.005,'#a49b90','concrete','')
    f.extrude([(-2.45,-.39),(-1.34,-.39),(-1.34,.005),(-2.45,-.095)],
              5.23,7.8,'concrete','#a49b90')
    if lod:
        return
    for x in (5.16,7.86):
        lamp(f,x,2.05)
    for x in (5.53,7.5):
        bx(f,x-.03,x+.03,-.31,-.18,0,2.36,EDGE,'metal','')
    bx(f,5.49,7.54,-.30,-.17,2.11,2.18,EDGE,'metal','')
    for x in (6.39,6.64):
        bx(f,x-.022,x+.022,-.20,-.10,.87,1.28,'#c1af88','metal','')
    # Kick rails, closer housings, and recessed lock plates on the two leaves.
    for x in (6.015,7.015):
        bx(f,x-.43,x+.43,-.302,-.247,.10,.25,'#968c79','metal','')
        bx(f,x-.18,x+.18,-.273,-.19,2.015,2.107,STEEL,'metal','')
        for z in (.9,1.25):
            pin=x+(.375 if x<6.5 else -.375)
            bx(f,pin-.036,pin+.036,-.30,-.17,z-.024,z+.024,'#ad9970','metal','')
    bx(f,5.47,7.56,-.31,-.014,.01,.032,'#a99f8f','metal','')
    for x in (3.96,9.03):
        bx(f,x-.13,x+.13,1.13,1.44,3.49,3.55,'#ffe3b5','lit_glass','')


def draw(m,b,lod,pieces):
    R=uv(b['ring'],draw.angle)
    roof(m,R,lod)
    # Centres vary by elevation. The long south-facing return has paired lights.
    bays = {0:[1.41,4.22,7.17,10.05],4:[1.51,4.46,7.38,10.18],
            5:[2.43,5.31,7.82,10.68],6:[1.55,4.55,7.4,10.03],
            7:[1.45,4.09,6.68,10.04,12.67,15.24],8:[2.35,5.16,7.93,10.61],
            9:[1.39,4.19,6.94,9.71,12.46,15.25],10:[1.48,4.31,7.13,9.99],
            11:[2.36,5.18,7.93,10.63]}
    feet = [-.34,-.33,-.45,-.52,-1.27,-1.31,-1.19,-.97,-.86,-.47,-.32,-.38]
    for i,A in enumerate(R):
        if i in (1,3):
            continue
        B=R[(i+1)%len(R)]
        if i==2:
            A,B=R[1],R[4]
        def elevation(f,L):
            windows=[]
            def pair(x,z,w=1.76,h=1.43):
                windows.append(W(x,w,z,z+h,bars=(1,0),frame=SASH,glass=GLASS,
                                 depth=.16,head=None,sill=False))
            if i==2:
                for x in (1.62,3.88,9.15,11.41):
                    pair(x,.88,1.56)
                    pair(x,4.2,1.52,1.28)
                windows.extend([W(6.515,2.04,.006,2.39,bars=(1,0),depth=.32,
                                  glass='#25353e',frame=EDGE,sill=False,head=None),
                                W(6.515,1.06,3.84,5.95,door=True,frame=SASH,leaf=STEEL)])
            else:
                for j,x in enumerate(bays[i]):
                    if i==7 and j==3:
                        windows.append(W(x,1.04,-.56,1.55,door=True,frame=EDGE,leaf=STEEL))
                    elif i!=8 or j in (0,3):
                        pair(x,.86 if i not in (5,6,7) else .61)
                    pair(x,3.99,2.02 if i==9 else 1.74)
            wall(f,L,feet[i],EAVE,CLAY if i not in (5,8) else '#695047',windows,lod)
            if i==2:
                # The gable projects over the balcony rather than ending at the doors.
                f.poly([(0,-1.65,EAVE),(L,-1.65,EAVE),(L/2,-1.65,RIDGE)],'clapboard',SASH)
                bx(f,0,L,0,1.65,5.98,EAVE,EDGE,'paint','u')
                for x in (.19,3.17,9.85,L-.19):
                    bx(f,x-.075,x+.075,1.44,1.59,3.84,5.98,SASH,'paint','du')
                for x,z,a,h in [(0,EAVE,L/2,RIDGE),(L/2,RIDGE,L,EAVE)]:
                    f.poly([(x,-1.67,z-.14),(a,-1.67,h-.14),(a,-1.67,h),(x,-1.67,z)],'paint',EDGE)
                if not lod:
                    vent=Mesh()
                    louvre(vent,L/2,1.6,6.47,7.03)
                    f.add(vent,(0,-1.65,0))
            elif i in (5,8,11):
                f.poly([(0,0,EAVE),(L,0,EAVE),(L/2,0,RIDGE)],'clapboard',EDGE)
                for a,z,c,h in [(0,EAVE,L/2,RIDGE),(L/2,RIDGE,L,EAVE)]:
                    f.poly([(a,-.046,z-.14),(c,-.046,h-.14),(c,-.046,h),(a,-.046,z)],'paint',SASH)
                if not lod:
                    louvre(f,L/2,1.35,6.47,6.98)
            else:
                bx(f,0,L,-.05,.13,5.93,6.075,EDGE,'metal','')
            if i==2:
                gallery(f,L,lod)
            if i==7:
                bx(f,9.4,10.72,-.38,.63,-.94,-.57,'#958f85','concrete','')
                if not lod:
                    lamp(f,10.94,1.67)
                    bx(f,8.13,8.66,0,.21,.39,1.18,'#787b75','metal')
                    f.tube((8.41,-.12,-.83),(8.41,-.12,.4),.045,n=6,slot='metal',color=STEEL)
            if lod:
                return
            if i==8:
                louvre(f,6.53,2.1,1.01,1.83)
            if i in (0,4,6,7,9,10):
                f.tube((.2,-.085,feet[i]),(.2,-.085,5.94),.057,n=8,slot='metal',color=EDGE)
            for o in windows:
                if o['z0']<.5 or o.get('door'):
                    continue
                x,y,z=o['x0'],o['x1'],o['z0']
                bx(f,x-.055,y+.055,-.02,.088,z-.105,z,SASH,'concrete','')
                bx(f,x+.06,y-.06,-.125,-.074,z+.52,z+.565,SASH,'paint','')
        face(m,A,B,elevation)


draw.angle=23.38
build=turned(draw)
