"""Hadley glasshouse range and packing shed.
MEASURED: plan and USGS 2024 returns, including the larger south block.
FOUND: https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
Three glass ranges, roof vents, central links and photovoltaic fields.
INFERRED: loading on west from trailer alignment in Esri imagery.
MADE UP: cladding, door types, hardware and service fittings.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import Mesh, face, bx, q, wall, W, downpipe, lamp, louvre

NAME = 'codex_glasshouses'
IDS = ['ma-112238_906188']
FRAME = '#c2c6bd'
PANEL = '#acb5ad'
GLASS = '#9eaead'
DARK = '#454943'


def build(b, lod, m, pieces):

    def range_house(x0, x1, y, width, eave, ridge, roof, glass=False):
        half = width / 2
        length = x1 - x0
        for side in (-1, 1):
            edge = y + side*half
            a, c = (x0, x1) if side < 0 else (x1, x0)
            def pane(l, r, low, high, dz, colour, slot):
                def p(x, t):
                    return x, edge-side*t*half, eave+t*(ridge-eave)+dz
                m.poly([p(l,low),p(r,low),p(r,high),p(l,high)],slot,colour)
            pane(a,c,0,1,0,roof,'glass' if glass else 'roof_seam')
            if glass and not lod:
                for j in range(42):
                    x = a-side*length*j/42
                    pane(x,x-side*.09,0,1,.025,FRAME,'metal')
                    if side < 0:
                        pane(x-side*.15,x-side*1.23,.11,.78,.012,'#748482','glass')
                for t in (.05,.47,.92):
                    pane(a,c,t,t+.018,.04,FRAME,'metal')
            m.box(x0-.12,x1+.12,edge-.09,edge+.09,eave-.14,eave+.03,'metal',FRAME)
            def long(f,L):
                q(f,0,L,-1,.42,0,'#88877f','concrete')
                q(f,0,L,.42,eave,0,GLASS if glass else PANEL,'glass' if glass else 'metal_panel')
                if glass:
                    for j in range(42 if not lod else 14):
                        u=.015+j*L/(42 if not lod else 14)
                        bx(f,u,u+.075,0,.067,.42,eave-.14,FRAME,'metal')
                    bx(f,0,L,0,.09,.36,.47,FRAME,'metal')
            face(m,(a,edge),(c,edge),long)
            def end(f,L):
                if 26 < a < 28:
                    q(f,0,L,-1,eave,0,PANEL,"metal_panel")
                    f.poly([(0,0,eave),(L,0,eave),(half,0,ridge)],"metal_panel",PANEL)
                    return
                colour = GLASS if glass else PANEL
                slot = 'glass' if glass else 'metal_panel'
                f.poly([(0,0,eave),(L,0,eave),(half,0,ridge)],slot,colour)
                door = W(half,2.2,.08,2.18,door=True,depth=.16,head=None,sill=False,leaf=DARK)
                wall(f,L,-1,eave,colour,[door],lod,slot)
                if not lod:
                    for j in range(9):
                        u=.015+j*L/8
                        top=eave+(ridge-eave)*(1-abs(u-half)/half)
                        if j!=4:
                            bx(f,u-.045,u+.045,0,.08,.02,top,FRAME,'metal')
                    bx(f,half-1.18,half+1.18,0,.31,0,.08,'#898683','concrete')
                    bx(f,half-1.3,half+1.3,0,.15,2.21,2.34,FRAME,'metal')
                    for j in (-1,1):
                        u=half+j*1.15
                        bx(f,u-.04,u+.04,0,.11,.32,2.21,FRAME,'metal')
                        bx(f,u-.09,u+.09,0,.18,.08,.32,DARK,'metal')
                    lamp(f,half+1.58,2)
                    if not glass:
                        louvre(f,half,1.6,3,3.7)
            face(m,(a,edge),(a,2*y-edge),end)

    for i,y in enumerate((-8.2,7.35,22.9)):
        range_house(-78.6+i*.4,76.3,y,11.4,2.7,5.85,'#897f73',True)
    range_house(-2.7,27,41.6,15.9,3.9,6.55,'#bfc3bb')
    range_house(27.01,41.5,41.6,15.9,5.1,7.75,'#d2c4a0')
    for a,c in ((-21,-13.9),(-2.5,1.65),(13.05,17.2),(28.6,33.65)):
        m.box(-.6,3.5,a,c,-.9,3.5,'glass',GLASS,'dfb')

    # Packing hall
    x0,x1=-39.6,28
    y0,y1=-57.8,-21
    h=4.436
    m.box(x0,x1,y0,y1,-1,h,'metal_panel',PANEL,'ldu')
    roof = Mesh()
    for a,c in ((y0-.13,-43),(-43,y1+.13)):
        roof.box(x0-.1,x1+.1,a,c,h-.13,h+.02,'roof_membrane','#d5d6cf','d')
    for x,sign in ((x0,-1),(x1,1)):
        pts=[(x,y0,h),(x,y1,h),(x,-43,6.24),(x,y0,5.0264)]
        m.poly(pts[::sign],'metal_panel',PANEL)
    def height(y):
        return 6.24-abs(y+43)*.082
    # Four distinct banks
    for a,c in ((x0+3.6,-9),(-7,x1-.4)):
        for d,e in ((y0+.6,-43-1),(-43+1,y1-.6)):
            roof.box(a,c,d,e,h+.03,h+.16,'metal_panel','#323c41','d')
            if not lod:
                for j in range(1,24):
                    x=a+(c-a)*j/24
                    roof.box(x,x+.052,d,e,h+.16,h+.19,'metal',FRAME,'d')
                for j in range(1,11):
                    y=d+(e-d)*j/11
                    roof.box(a,c,y,y+.08,h+.16,h+.2,'metal',FRAME,'d')
    roof.v = [(x,y,z+height(y)-h) for x,y,z in roof.v]
    m.add(roof)
    q_south = lambda f,L: q(f,0,L,h,height(y0),0,PANEL,'metal_panel')
    face(m,(x0,y0),(x1,y0),q_south)
    def loading(f,L):
        wall(f,L,-1,h,PANEL,[W(4,1.1,.08,2.18,door=True,depth=.2,sill=False,head=None,leaf=DARK)],lod,'metal_panel')
        for u in (L-15,L-10.5,L-6,L-1.8):
            bx(f,u-1.65,u+1.65,0,.06,.87,4.45,DARK,'metal')
            bx(f,u-1.45,u+1.45,.06,.09,1,4.27,'#a2a6a0','metal_panel')
        bx(f,2.5,5.6,0,1.2,2.55,2.71,DARK,'roof_seam')
        if lod:
            return
        bx(f,3.26,4.74,0,.48,.005,.08,'#9b978d','concrete')
        for u in (3.39,4.61):
            bx(f,u-.055,u+.055,0,.105,.08,2.28,FRAME,'metal')
            bx(f,u-.04,u+.04,.89,1,.03,2.55,DARK,'metal','')
            bx(f,u-.09,u+.09,.85,1.05,0,.14,'#96978a','concrete','')
        bx(f,3.32,4.68,0,.12,2.2,2.33,FRAME,'metal')
        bx(f,3.61,3.96,-.17,-.08,1.93,2.03,FRAME,'metal','')
        lamp(f,5.95,2.19)
        downpipe(f,1.65,4.23)
        for u in (L-15,L-10.5,L-6,L-1.8):
            for j in range(1,8):
                bx(f,u-1.44,u+1.44,.09,.11,1+.4*j,1.024+.4*j,'#73776f','metal')
            for s in (-1,1):
                x=u+s*1.55
                bx(f,x-.11,x+.11,.06,.29,.99,4.31,'#30322f','metal','')
                bx(f,x-.15,x+.15,0,.33,.58,.82,'#272a28','metal')
            bx(f,u-1.47,u+1.47,0,.44,.84,.99,'#8c877d','concrete')
            bx(f,u-1.69,u+1.69,.06,.32,4.31,4.49,DARK,'metal','')
            lamp(f,u-1.85,2.6)
        louvre(f,9,1.3,1.7,2.65)
        bx(f,7.6,8.45,0,.26,.69,1.5,FRAME,'metal')
    face(m,(x0,y1),(x0,y0),loading)
    if not lod:
        def utility(f,L):
            for u in (1.1,L-1.1):
                downpipe(f,u,4.15)
            for u in (6,9):
                louvre(f,u,1.65,2.6,3.6)
            bx(f,12,13,0,.25,.8,1.65,FRAME,'metal')
            lamp(f,14,2.7)
            for j in range(1,int(L/6)):
                u=j*6+.34
                bx(f,u-.05,u+.05,0,.06,0,4.28,'#919c96','metal')
        face(m,(x0,y0),(x1,y0),utility)
        face(m,(x1,y0),(x1,y1),utility)
        face(m,(x1,y1),(x0,y1),utility)
