"""TownePlace Suites Hadley Amherst. Local x runs west, y south from NE.
Measured spring 2024 intersecting ridges, front gable, cupolas, patio cover.
Marriott gallery and MassGIS spring 2025 imagery in the research note.
Inferred room bays beyond the visible north and west walls, service fittings.
"""
from math import pi
from mesh import Mesh
from letters import sign

NAME = 'hadley_towneplace'
IDS = ['ma-111698_900108']
WHITE = '#eae9df'
BRICK = '#715f63'
BLUE = '#d2ddd5'
GOLD = '#e9dec2'
FRAME = '#26252b'
GLASS = '#6ca193'
ROOF = '#626961'


def build(b, lod, m, pieces):
    h = Mesh()
    # Each run starts at its left jamb when seen from outside.
    def wall(x, y, angle, widths, colors, lobby=(), exits=(), blank=()):
        w = Mesh()
        u = 0
        for i, (span, color) in enumerate(zip(widths, colors)):
            v = u + span
            c = (u + v) / 2
            masonry = color == BRICK
            for row, (base, top) in enumerate(((-1.2, 3.82), (3.82, 7.42), (7.42, 11.1))):
                lower = not row
                slot, col = ('brick', BRICK) if lower or masonry else ('clapboard', color)
                door = lower and i in exits
                wide = lower and i in lobby
                z = (.125 if door else .65) if lower else base + .52
                t = (2.95 if wide else 2.18 if door else 2.8) if lower else z + 2.16
                half = (1.42 if wide else .55 if door else .94 if masonry else 1.09)
                l, r = c-half, c+half
                if lod or (i, row) in blank:
                    w.poly([(u,0,base),(v,0,base),(v,0,top),(u,0,top)],slot,col)
                    if (i,row) not in blank:
                        w.poly([(l,-.03,z),(r,-.03,z),(r,-.03,t),(l,-.03,t)],'glass',GLASS)
                    continue
                for a,d,j,k in [(u,l,base,top),(r,v,base,top),(l,r,base,z),(l,r,t,top)]:
                    w.box(a,d,0,.24,j,k,slot,col,skip='b'+('l' if a==u else '')+('r' if d==v else ''))
                trim = FRAME if lower or masonry else WHITE
                w.poly([(l,.138,z),(r,.138,z),(r,.138,t),(l,.138,t)],'glass',GLASS if row!=2 else '#79ab99')
                for a in (l,r-.078):
                    w.box(a,a+.078,-.055,.138,z,t,'metal',trim)
                for j in (z,t-.08):
                    w.box(l+.078,r-.078,-.06,.135,j,j+.08,'metal',trim)
                if row:
                    w.box(l+.08,r-.08,.04,.13,z+.08,z+.56,'metal_panel',FRAME)
                    for j in range(4):
                        w.box(l+.16,c-.06,.013,.043,z+.14+j*.073,z+.17+j*.073,'metal','#151822',skip='bdu')
                bar = c if lower else c+(.32 if i%2 else -.32)
                w.box(bar-.032,bar+.032,.025,.136,z+(.56 if row else .08),t-.08,'metal',FRAME)
                if door:
                    w.box(l-.06,r+.06,-.27,0,-.65,z,'concrete','#aaa49b')
                    for a in ([c-.11,c+.11] if wide else [r-.16]):
                        w.tube((a,-.045,.9),(a,-.045,1.4),.022,slot='metal',color=WHITE)
                        for j in (.92,1.38):
                            w.box(a-.02,a+.02,-.05,.14,j,j+.04,'metal',WHITE)
                    if wide:
                        w.box(l+.08,r-.08,.01,.13,2.16,2.24,'metal',FRAME)
                if lower and wide and not door:
                    w.box(l+.08,r-.08,.01,.13,1.06,1.14,'metal',FRAME)
                if lower and (wide or door or i%2==0):
                    w.box(l-.32,l-.13,-.14,0,2.32,2.82,'metal',FRAME)
                    w.box(l-.29,l-.16,-.17,-.14,2.36,2.78,'paint','#f6e7c5')
            if not masonry:
                w.box(u,v,-.055,.01,3.71,3.96,'paint',WHITE)
                if not lod and (i==0 or colors[i-1]!=color):
                    w.box(u,u+.11,-.067,.012,3.97,11,'paint',WHITE)
            u = v
        h.add(w,(x,y,0),angle)

    # Forward brick stair and seven hotel bays over the lobby.
    wall(0,.3,0,[5.4]*2,[BRICK]*2,blank={(0,0),(1,0)})
    wall(10.8,2.65,0,[5.25]*7,[GOLD,BLUE,BLUE,GOLD,GOLD,BLUE,BLUE],
         lobby=range(6),exits=(2,))
    h.box(10.48,10.8,.54,2.65,3.63,11,'brick',BRICK)
    wall(47.55,2.65,pi/2,[5,3.15,3.36,3,2],[BLUE,BLUE,GOLD,GOLD,GOLD],
         exits=(2,),blank={(i,j) for i in (0,1,3,4) for j in (1,2)}|{(1,0),(3,0),(4,0)})
    wall(47.55,19.16,pi,[4.52]*6+[4.51],[BLUE,BLUE,GOLD,GOLD,BLUE,BLUE,GOLD],exits=(5,))
    wall(15.92,19.16,pi/2,[4.69]*8,[GOLD,GOLD,BLUE,BLUE,GOLD,GOLD,BLUE,BLUE],exits=(6,))
    wall(15.92,56.68,pi,[5.3,5.32,5.3],[BLUE,GOLD,BLUE],exits=(1,),
         blank={(0,1),(0,2),(2,1),(2,2)})
    wall(0,56.68,-pi/2,[4.63]*10+[5.04]*2,[BLUE,BLUE,GOLD,GOLD]*2+[BLUE,BLUE,BRICK,BRICK],
         blank={(2,0),(3,0)})
    # Gables and rake trim. Section coordinates are depth and height.
    def roof(at, yaw, length, ridge, half, height, slope, color):
        q = Mesh()
        low = height-half*slope
        q.extrude([(-half,low),(0,height),(half,low)],0,length,
                  'brick' if color==BRICK else 'clapboard',color)
        section = [(-half,low),(0,height),(half,low),(half,low+.14),
                   (0,height+.14),(-half,low+.14)]
        q.extrude(section,-.23,length+.23,'roof_asphalt',ROOF)
        for a in (-.27,length+.23):
            q.extrude(section,a,a+.04,'paint',WHITE)
        for j in (-half,half):
            q.box(-.26,length+.26,j-.07,j+.07,low-.12,low+.1,'metal',WHITE)
        h.add(q,(at,ridge,0) if not yaw else (ridge,at,0),yaw)
    roof(0,0,47.55,11.12,8.79,15.38,.5,GOLD)
    roof(11.12,pi/2,45.56,7.28,8.82,15.36,.5,BLUE)
    roof(.3,pi/2,7,5.4,5.54,13.69,.495,BRICK)
    for x,y in [(32.7,11.32),(4.38,10.68),(7.36,31.62),(6.84,49.9)]:
        h.box(x-1,x+1,y-1,y+1,14.55,16.58,'clapboard',GOLD)
        h.box(x-1.2,x+1.2,y-1.2,y+1.2,16.58,16.72,'metal',WHITE)
        h.box(x-1.24,x+1.24,y-1.24,y+1.24,16.72,16.87,'roof_seam',ROOF)
        if not lod:
            for a in range(4):
                v = Mesh()
                v.box(-.6,.6,-1.04,-1,15.62,16.46,'metal',FRAME)
                for j in range(9):
                    v.box(-.58,.58,-1.08,-1.04,15.65+j*.09,15.69+j*.09,'metal','#899097')
                h.add(v,(x,y,0),a*pi/2)
    # White beam over the accessible drop-off and lower patio pergola.
    h.box(11.45,20.25,-7.4,2.7,3.85,4.22,'metal_panel',WHITE)
    h.box(20.25,34,-.99,2.67,3.42,3.64,'metal',WHITE)
    h.box(.12,10.82,-1.98,.32,3.63,4.13,'brick',BRICK)
    # Glazed vestibule faces across the drop-off, perpendicular to room bays.
    for x in (.12,3.69,7.26):
        h.box(x,x+.86,-1.98,.29,-1.15,3.63,'brick',BRICK)
        h.box(x+.86,x+3.56,-1.98,.29,-1.15,.41,'brick',BRICK)
        h.box(x+.86,x+3.56,-1.98,.29,2.76,3.63,'brick',BRICK)
        h.box(x+.86,x+3.56,-1.85,.27,.41,2.76,'glass',GLASS)
        if not lod:
            for j in (x+.86,x+2.16,x+3.47):
                h.box(j,j+.09,-2,-1.85,.41,2.76,'metal',FRAME)
            h.box(x+.95,x+3.47,-2.02,-1.86,.86,.94,'metal',FRAME)
            h.box(x+.3,x+.51,-2.14,-1.98,2.45,2.88,'paint',WHITE)
    h.box(10.82,10.98,-1.97,-1.62,-1.1,3.62,'brick',BRICK)
    h.box(10.82,10.87,-1.62,.29,2.86,3.63,"brick",BRICK)
    h.box(10.57,10.8,.29,2.64,2.86,3.63,'brick',BRICK)
    h.box(10.5,10.64,-1.62,2.65,.13,2.86,'glass','#977c57')
    h.box(10.6,11.2,-1.62,2.65,-.45,.13,'concrete','#acaaa4')
    for j in (-1.62,-.58,.46,1.5,2.55):
        h.box(10.66,10.81,j,j+.09,.13,2.85,'metal',FRAME)
    for j in (.155,1.01,2.18,2.75):
        h.box(10.65,10.83,-1.53,2.55,j,j+.085,'metal',FRAME)
    if not lod:
        for j in range(29):
            x = 20.4+j*.48
            h.box(x,x+.055,-.96,2.58,3.26,3.43,'metal',WHITE)
        for x in (13.7,17.6):
            h.box(x-.07,x+.07,-.91,-.77,-.72,3.86,'metal',WHITE)
            h.box(x-.22,x+.22,-1.06,-.62,-.68,.16,'concrete',WHITE)
        for y in (-6.98,-3.8,-.8):
            h.box(11.55,20.15,y,y+.14,3.7,3.85,'metal',WHITE)
            h.box(11.7,20,y+.02,y+.12,3.674,3.7,'paint','#ffedcf')
        h.box(12.34,14.44,1.88,2.31,.44,.52,'wood','#604e40')
        for x in (12.47,14.23):
            h.box(x,x+.08,1.92,2.27,-.65,.44,'metal',FRAME)
    for x in (11.66,20.04):
        h.box(x-.13,x+.13,-7.18,-6.92,-.72,3.86,'metal',WHITE)
    for x in (21,25.2,29.4,33.6):
        h.box(x-.065,x+.065,-.91,-.78,-.68,3.44,'metal',WHITE)
    if not lod:
        # Vestibule rails, automatic door track and canopy fascia.
        h.box(10.8,10.98,-1.58,2.55,2.88,3.02,'metal',FRAME)
        h.box(11.43,20.27,-7.46,-7.4,4.22,4.35,'metal',WHITE)
        for y in (.32,.64):
            h.box(10.81,10.93,y,y+.04,.95,1.48,'metal',WHITE)
        for x in (11.66,20.04):
            h.box(x-.2,x+.2,-7.24,-6.86,-.68,.18,'concrete','#bab9ad')
            h.box(x-.18,x+.18,-7.22,-6.88,3.46,3.78,'metal',WHITE)
        # Utility bank in the rear return and rainwater leaders.
        for x in (16.6,30.4,44.9):
            h.tube((x,19.25,.14),(x,19.25,10.98),.069,slot='metal',color=WHITE)
            h.tube((x,19.25,.14),(x,19.52,.05),.069,slot='metal',color=WHITE)
        for j in range(3):
            y = 42.17+j*.57
            h.box(15.92,16.14,y,y+.44,1.08,1.69,'metal','#878787')
            h.tube((16.04,y+.22,.02),(16.04,y+.22,1.08),.04,slot='metal',color=FRAME)
        for j in range(9):
            h.box(-.07,0,40.13,41.34,1.5+j*.09,1.56+j*.09,'metal',FRAME)
        sign(h,'TOWNEPLACE SUITES',5.4,.28,11.22,.37,depth=.06,color=WHITE)
        sign(h,'BY MARRIOTT',5.4,.28,10.85,.22,depth=.06,color=WHITE)
        h.box(47.5,49,10.5,14.4,2.87,3.05,'metal',FRAME)
    m.add(h,(14.39,23.08,0),pi+.1424)
