"""Three ranges off a common dairy hall.
MEASURED: ring, transverse ridge and three pitches from laser profiles.
FOUND: pale outer roofs with ridge slots, darker centre with vents,
west room and east bump on https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: stock ventilation, east approach. MADE UP: all elevations and fittings.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'codex_comb'
IDS = ['ma-113303_900670']
TRIM = '#dfdbcb'
DARK = '#373a37'


def build(b, lod, m, pieces):
    site = Mesh()

    def range_roof(x, y, width, length, eave, ridge, tone, yaw=0, middle=False):
        wing = Mesh()
        w = width / 2
        pitch = (ridge - eave) / w
        for side in (-1, 1):
            edge = side * (w + .23)
            low = eave - pitch * .23
            a, d = -.24, length + .24
            panel = [(0,a,ridge), (edge,a,low), (edge,d,low), (0,d,ridge)]
            wing.poly(panel[::side], 'metal_panel', tone)
            wing.box(min(edge, side*w), max(edge, side*w), a,d,low-.17,low,'metal',TRIM,'u')
            if not lod:
                for end in (a,d):
                    wing.tube((0,end,ridge-.06),(edge,end,low-.06),.085,n=6,color=TRIM)
                for j in range(1,int(length)):
                    wing.tube((0,j,ridge+.01),(edge,j,low+.01),.019,n=4,slot='metal',color='#949896',caps=False)
        wing.box(-.11,.11,-.26,length+.26,ridge-.04,ridge+.055,'metal',TRIM,'d')
        # Long curtain openings between the skirt and the eave beam.
        for side in (-1,1):
            f = Mesh()
            f.box(0,length,0,.23,-1.15,.6,'concrete','#98948a','lrd')
            f.box(0,length,.19,.24,.6,eave-.48,'metal_panel',DARK,'lrdu')
            f.box(0,length,0,.22,eave-.48,eave-.04,'board_batten','#987264','lru')
            if not lod:
                n = round(length/3.6)
                for j in range(n+1):
                    t = .09+(length-.18)*j/n
                    f.box(t-.08,t+.08,-.04,.17,.55,eave-.1,'wood',TRIM,'ud')
                    if yaw:
                        f.box(t-.105,t+.105,-.067,.16,.43,.76,'metal','#777772','b')
                        for z in (.55,.7,1.14,1.47):
                            f.tube((t,-.095,z),(t,-.035,z),.026,n=6,slot='metal',color=DARK)
                        if j % 3 == 1:
                            f.box(t-.05,t+.05,-.092,-.039,2.1,2.31,'metal','#716958','b')
                            f.tube((t,-.11,2.2),(t+.28,-.11,2.02),.024,n=6,slot='metal',color=TRIM)
                for z in (.86,1.18,1.49,eave-.67):
                    f.box(0,length,.04,.1,z,z+.055,'metal','#929188','lr')
                for t in (.3,length-.3):
                    f.tube((t,-.12,-.2),(t,-.12,eave-.16),.065,n=6,slot='metal',color=TRIM)
            wing.add(f,(side*w,0 if side>0 else length,0),side*pi/2)
        for end in (0,length):
            f = Mesh()
            f.poly([(-w,0,eave-.02),(w,0,eave-.02),(0,0,ridge)],'board_batten','#955348')
            for left,right in ((-w,-2),(2,w)):
                f.box(left,right,0,.18,-1.1,eave-.02,'board_batten','#995649','udlr')
            f.box(-2,2,0,.18,3.05,eave-.02,'board_batten','#925247','ulr')
            f.box(-2,2,.16,.21,-.3,3.05,'wood','#584d43','lrud')
            if not lod:
                for t in (-w+.1,-2,0,2,w-.1):
                    f.box(t-.075,t+.075,-.065,.135,-.1,3.1 if not t else eave-.06,'paint',TRIM,'ud')
                f.box(-2.3,2.3,-.14,.02,3.04,3.19,'paint',TRIM,'b')
                for t in (-1,1):
                    f.box(t-.65,t+.65,.088,.15,1.5,2.28,'metal',TRIM,'b')
                    f.box(t-.57,t+.57,.065,.075,1.58,2.2,'glass','#42545c','b')
                    for z in (1.52,2.24):
                        f.box(t-.66,t+.66,-.018,.08,z-.045,z+.045,'metal',TRIM,'b')
                    for dx in (-.61,0,.61):
                        f.box(t+dx-.036,t+dx+.036,.006,.074,1.56,2.21,'metal',TRIM,'bud')
                if yaw and not end:
                    # Recessed sliding leaves, runner brackets and pull bars.
                    f.box(-2.2,2.2,-.74,.17,-.27,.07,'concrete','#9f9889','bd')
                    for side in (-1,1):
                        t = .23*side
                        f.box(t-.06,t+.06,.09,.16,.81,1.38,'metal','#77746e','b')
                        for z in (.89,1.31):
                            f.tube((t,-.05,z),(t,.11,z),.024,n=8,slot='metal',color=TRIM)
                        f.tube((t,-.05,.89),(t,-.05,1.31),.03,n=8,slot='metal',color=TRIM)
                        for x0 in (.46,1.64):
                            u = side*x0
                            f.box(u-.065,u+.065,-.025,.16,2.76,3.06,'metal','#7c807b','b')
                            f.tube((u,-.07,2.85),(u,0,2.85),.037,n=6,slot='metal',color=DARK)
                        u = side*2.36
                        f.tube((u,-.51,-.3),(u,-.51,.91),.097,n=10,slot='metal',color='#ab8134')
                        f.tube((u,-.51,.68),(u,-.51,.8),.105,n=10,slot='paint',color=TRIM,caps=False)
                f.box(-.56,.56,-.06,.01,eave+.04,eave+.49,'metal',DARK,'b')
                for j in range(5):
                    z = eave+.06+j*.09
                    f.box(-.55,.55,-.12,-.055,z,z+.027,'metal',TRIM,'b')
            wing.add(f,(0,end,0),pi if end else 0)
        if not lod:
            for j in range(4):
                y0 = length*(.31+j*.18) if not yaw else length*(.2+j*.2)
                if middle or yaw:
                    wing.tube((0,y0,ridge-.17),(0,y0,ridge+.58),.32,n=10,slot='metal',color='#888981')
                    wing.tube((0,y0,ridge+.59),(0,y0,ridge+.78),.48,.23,n=10,slot='metal',color=TRIM)
                else:
                    for side in (-1,1):
                        wing.poly([(side*u,v,ridge-pitch*u+.045) for u,v in
                                   ((.14,y0-.4),(2.8,y0-.4),(2.8,y0+.4),(.14,y0+.4))][::side],
                                  'metal','#808987')
        if yaw and not lod:
            # Yard gate guide track and lamps at the east gable.
            wing.box(-3,3,-.42,-.05,3.23,3.34,'metal','#716e65','b')
            for t in (-2.6,2.6):
                wing.box(t-.13,t+.13,-.19,0,2.36,2.65,'lit_glass','#e7d5aa','b')
                wing.box(t-.18,t+.18,-.24,0,2.65,2.73,'metal',DARK,'b')
        site.add(wing,(x,y,0),yaw)

    range_roof(27.9,-13.1,16.55,53.8,3.22,5.96,'#ddd9cf',pi/2)
    range_roof(-20.25,-10.2,14.95,31.8,3.78,6.29,'#cfccc4')
    range_roof(.12,-7.4,14.2,35.2,3.85,4.72,'#ddd8cd',middle=True)
    range_roof(20.4,-10.1,14.75,31.8,3.77,6.28,'#c6c6bf')
    for x,y,w,l,h in [(-31,-12.2,5.3,3.5,3.35),(11.7,.1,1.5,9.8,3.54)]:
        site.box(x,x+w,y,y+l,-1,h,'board_batten','#94584d','udr')
        site.box(x-.12,x+w+.1,y-.1,y+l+.1,h,h+.14,'metal_panel','#e3e2db','d')
        if not lod:
            site.box(x-.035,x+.01,y+.45,y+1.53,.08,2.18,'metal',TRIM,'b')
            site.box(x-.14,x,y+1.8,y+2.25,1,1.65,'metal','#696964','b')
    m.add(site,yaw=radians(-4.92))
