"""Hadley East Pride fuel canopy. Evidence links in out/research/ma-114431_901965.md.
Measured rectangle and low deck. Photos show paired posts, suspended
suppression gear and blue dispensers. Spacing and reverse faces inferred.
"""
import math
from mesh import Mesh
from letters import sign

NAME = 'cloud_ma_114431_901965'
IDS = ['ma-114431_901965']
WHITE, STEEL, BLUE = '#e5e4df', '#a8a9a7', '#005ba2'
BLACK, GREEN = '#403b42', '#70b043'


def build(b, lod, m, pieces):
    # Local +x runs southwest, edge 2 faces the road.
    deck = Mesh()
    box = deck.box
    box(-15.26, 15.26, -3.415, 3.415, 4.12, 4.85, 'metal_panel', WHITE)
    for s in [-1, 1]:
        box(-15.24, 15.24, s*3.29, s*3.43, 4.14, 5.34, 'metal', WHITE)
        box(s*15.14, s*15.27, -3.31, 3.31, 4.15, 5.34, 'metal', WHITE)
        box(-15.25,15.25,s*3.27,s*3.45,5.32,5.38,'metal',STEEL)
    for j in range(-2,3):
        box(j*7.4-.065,j*7.4+.065,-3.3,3.3,4.83,4.94,'metal',STEEL)
    if not lod:
        for j in range(-23,24):
            t=j*.64
            box(t-.018,t+.018,-3.28,3.28,4.84,4.89,'metal','#b2b3af')
        for y in [-1.8,1.8]:
            box(-15.15,15.15,y-.09,y+.09,4.84,4.97,'metal','#a29d97')
    box(-1.4, 1.4, -3.57, -3.4, 4.28, 5.21, 'metal', BLACK)
    box(-1.32, 1.32, -3.6, -3.56, 4.35, 5.14, 'paint', WHITE)
    sign(deck, 'Pride', 0, -3.61, 4.46, .54, color=BLUE, lod=lod)
    for x, grade in zip((-11.43, -3.81, 3.81, 11.43), (-.014, -.072, -.085, -.118)):
        z = grade + .14
        box(x-.62, x+.62, -2.47, 2.47, -.34, z, 'concrete', '#aca598')
        for s in (-1, 1):
            y = 1.78*s
            box(x-.16, x+.16, y-.16, y+.16, z-.02, 4.13, 'metal', WHITE)
            box(x-.21, x+.21, y-.21, y+.21, 3.93, 4.11, 'metal', WHITE)
            if not lod:
                deck.tube((x-.29,y,2.85),(x-.29,y,3.59),.15,slot='metal',color='#a52620')
                for h in [2.98,3.4]:
                    deck.tube((x-.29,y,h),(x-.29,y,h+.034),.16,slot='metal',color=STEEL)
                deck.tube((x-.29,y,3.58),(x-.29,y,4.14),.033,slot='metal',color=BLACK)
                box(x-.28,x-.12,y-.085,y+.085,3.12,3.24,'metal',STEEL)
        # Dispensers face the two adjacent lanes.
        box(x-.29,x+.29,-.69,.69,z-.01,z+2.02,'metal',STEEL)
        box(x-.32,x+.32,-.63,.63,z+.04,z+.83,'metal_panel',BLUE)
        box(x-.33,x+.33,-.64,.64,z+.84,z+1.98,'metal',BLACK)
        for s in [-1,1]:
            box(x-.26,x+.26,s*.57,s*.69,z+2.01,z+2.6,'metal',STEEL)
        box(x-.44,x+.44,-.8,.8,z+2.51,z+2.59,'metal',BLACK)
        box(x-.45,x+.45,-.82,.82,z+2.57,z+2.86,'metal',GREEN)
        if not lod:
            for s in [-1,1]:
                box(x+s*.32,x+s*.35,-.23,.23,z+1.35,z+1.65,'glass','#536e89')
                for y in [-.21,-.07,.07,.21]:
                    box(x+s*.32,x+s*.36,y-.05,y+.05,z+.92,z+1,'paint','#e7c757')
                box(x+s*.335,x+s*.36,-.61,.61,z+1.78,z+1.94,'glass','#7b2925')
                for j in range(-2,3):
                    box(x+s*.33,x+s*.36,j*.083-.03,j*.083+.03,z+1.08,z+1.11,'metal',STEEL)
                for yy in (-.49,.49):
                    box(x+s*.32,x+s*.4,yy-.075,yy+.075,z+1.1,z+1.61,'metal','#333337')
                # Hose curving from the side coupling back to its cradle.
                path=[(x+.24*s,.68,z+1.68),(x+.33*s,.86,z+1.34),
                      (x+.35*s,.92,z+.43),(x+.36*s,.84,z+.25),
                      (x+.37*s,.64,z+.24),(x+.39*s,.49,z+.48),
                      (x+.41*s,.49,z+1.27)]
                for a,bend in zip(path,path[1:]):
                    deck.tube(a,bend,.025,n=8,slot='metal',color=BLACK)
                y=s*2.61
                for dx in [-.53,.53]:
                    deck.tube((x+dx,y,-.33),(x+dx,y,grade+.66),.05,slot='metal',color=WHITE)
                deck.tube((x-.58,y,grade+.65),(x+.58,y,grade+.65),.051,slot='metal',color=WHITE)
                box(x-.48,x+.48,y-.03,y+.03,grade+.66,grade+.9,'metal',WHITE)
                y=s*1.78
                box(x-1.85,x+1.85,y-.04,y+.04,2.8,2.87,'metal',STEEL)
                for dx in [-1.55,1.55]:
                    deck.tube((x+dx,y,2.85),(x+dx,y,4.13),.021,slot='metal',color=STEEL)
                    for j in range(-2,3):
                        xx=x+dx+j*.115
                        deck.tube((xx,y,2.83),(xx,y+.11*s,2.68),.024,slot='metal',color=STEEL)
                for dx in [-1.95,1.95]:
                    box(x+dx-.25,x+dx+.25,y-.25,y+.25,4.075,4.13,'metal',STEEL)
                    box(x+dx-.19,x+dx+.19,y-.19,y+.19,4.06,4.08,'lit_glass','#fffbea')
    m.add(deck, yaw=math.atan2(-16.78,-25.52))
