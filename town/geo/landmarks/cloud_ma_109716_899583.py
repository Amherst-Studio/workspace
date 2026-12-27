"""Primo's Pizzeria and adjacent storefront on Russell Street.
MEASURED  USGS spring 2024 tiles 18TXM697689 and 18TXM697690. Membrane
falls away from a red sloping brow. Two high clusters on the rear half.
FOUND  Restaurantji public exterior views and 2025 MassGIS aerial. Buff brick,
red guard rail and timber knee brace, recessed lights, aluminum storefront.
INFERRED  Continuation beyond the paired entry. No adjacent business signage.
MADE UP  Blind side elevations, rear door and service layout, fittings.
"""
from math import atan2
from mesh import Mesh
from letters import sign

NAME = 'cloud_ma_109716_899583'
IDS = ['ma-109716_899583']
BUFF, SAND, WHITE = '#f8ecc6', '#ad9069', '#ece9e2'
RED, CAP, DARK = '#c9513c', '#b24e45', '#45383a'
PANE, AL, TAR = '#304048', '#c1c2bb', '#454649'


def build(b, lod, m, pieces):
    q = Mesh()
    box = q.box
    # Looking south from Russell. x increases towards the west.
    box(-9.23,9.23,-11.45,13.41,-.52,.18,'concrete','#948c7e')
    box(-9.23,9.23,-11.45,13.41,.18,4.08,'brick',BUFF,skip='d')
    q.extrude([(-11.39,4.01),(13.43,4.01),(13.43,4.20),(-11.39,4.39)],
              -9.25,9.25,'roof_membrane',TAR)
    for x in (-9.24,9.24):
        q.extrude([(-11.36,4),(13.46,3.91),(13.46,4.24),(-11.36,4.425)],
                  x-.065,x+.065,'metal',WHITE)
        box(x-.066,x+.066,13.28,13.52,.04,4.15,'metal',AL)
    box(-9.26,9.26,13.39,13.52,4.08,4.24,'metal',WHITE)
    # The metal brow covers a walkway inside the surveyed roofprint.
    q.extrude([(-13.41,3.32),(-11.06,3.32),(-11.06,4.41),(-13.41,3.55)],
              -9.26,9.26,'metal_panel',CAP)
    box(-9.27,9.27,-13.42,-11.43,3.03,3.34,'paint',WHITE)
    box(-9.29,9.29,-13.48,-13.39,3.39,3.51,'metal',AL)
    box(-9.27,9.27,-11.15,-11.02,4.39,4.47,'metal',WHITE)
    box(-9.21,9.21,-11.57,-11.44,2.82,3.025,'board_batten','#673732')
    if not lod:
        for j in range(45):
            x=-9.16+j*.416
            q.tube((x,-13.4,3.56),(x,-11.11,4.399),.017,n=5,slot='metal',color=RED)
        for x in (-8.3,-6.8,-5.3,-3.8,-2.3,-.8,.7,2.2,3.7,5.2,6.7,8.2):
            box(x-.13,x+.13,-12.62,-12.36,2.988,3.04,'metal',DARK)
            box(x-.091,x+.091,-12.58,-12.4,2.977,2.995,'lit_glass','#e8dab3')

    def face(a,c,z,t,d,slot,col):
        if lod:
            q.poly([(a,-d,z),(c,-d,z),(c,-d,t),(a,-d,t)],slot,col)
        else:
            box(a,c,-d,-11.44,z,t,slot,col,skip='b')
    # Three broad lights, two glazed leaves and a continuation of the strip.
    edges=[-8.91,-7.1,-5.29,-3.48,-2.41,-1.34,.46,2.26,4.06,5.15,6.92,8.89]
    for j,(a,c) in enumerate(zip(edges,edges[1:])):
        door=j in (3,4,8)
        x=(a+c)/2
        low=.21 if door else .55
        face(a+.02,c-.02,low,2.78,11.497,'glass',[PANE,'#364447','#2c3a3e'][j%3])
        if not door:
            face(a+.012,c-.012,.493,.543,11.63,'metal',AL)
        else:
            face(a+.04,c-.04,2.27,2.35,11.67,'metal',AL)
            face(a+.047,c-.047,.19,.304,11.64,'metal',AL)
            if not lod:
                face(a+.05,c-.05,1.15,1.19,11.65,'metal',AL)
                face(x-.22,x+.22,2.175,2.245,11.565,'metal',DARK)
                u=x+(.32 if j==3 else -.32)
                q.tube((u,-11.755,.96),(u,-11.755,1.44),.023,n=8,slot='metal',color=AL)
                for z in (1,1.4):
                    q.tube((u,-11.49,z),(u,-11.76,z),.022,n=8,slot='metal',color=AL)
            box(a+.01,c-.01,-11.79,-11.46,.155,.2,'metal',AL)
    for x in edges:
        face(x-.037,x+.037,.18,2.81,11.696,'metal',AL)
    face(-8.99,8.97,2.77,2.829,11.72,'metal',AL)
    # Red display surround in the center pane, plain without promotional art.
    for x in (-7,-5.39):
        face(x-.05,x+.05,.58,2.7,11.54,'paint','#a8212b')
    face(-7.029,-5.36,2.686,2.76,11.556,'paint','#a8212b')
    box(-9.2,9.2,-13.405,-11.455,-.19,.158,'concrete','#a7a198')
    for x in (-9.04,-3.65,-1.17,4.19,8.98):
        box(x-.104,x+.104,-13.22,-13.01,.185,3.12,'wood',RED)
        box(x-.14,x+.14,-13.26,-12.97,.151,.2,'metal',AL)
        if not lod:
            for s in (-1,1):
                if -9.1<x+s<9.1 and not (x==-3.65 and s==1 or x==-1.17 and s==-1):
                    q.tube((x,-13.15,2.12),(x+s*.98,-13.15,3.12),.136,n=4,slot='wood',color=RED)
            q.tube((x,-13.21,2.21),(x,-13.284,2.21),.028,n=8,slot='metal',color=AL)
    for a,c,n in [(-8.99,-3.78,4),(-1.04,4.08,3),(5.4,8.87,2)]:
        box(a,c,-13.27,-13.07,.82,1.08,'wood',RED)
        for j in range(n):
            x=a+(c-a)*(j+.5)/n
            box(x-.087,x+.087,-13.21,-13.03,.175,.83,'wood',RED)
            if not lod:
                box(x-.125,x+.125,-13.24,-12.99,.148,.181,'metal',AL)
    box(-5.88,-3.67,-13.22,-13.07,3.62,4.53,'metal','#dc4056')
    box(-5.874,-3.676,-13.25,-13.21,3.625,3.825,'metal',DARK)
    sign(q,"PRIMO'S",-4.775,-13.226,4.135,.299,color=WHITE,style='serif',depth=.018,lod=lod)
    sign(q,'P I Z Z E R I A',-4.775,-13.23,3.90,.144,color=WHITE,depth=.017,lod=lod)
    for x in (-5.64,-3.93):
        box(x-.035,x+.035,-13.15,-13.04,3.35,3.76,'metal',DARK)

    # Independent fan and exhaust positions in the two-tile cloud.
    box(2.47,3.69,4.32,5.49,4.16,4.48,'metal',DARK)
    box(2.57,3.59,4.4,5.4,4.48,5.13,'metal_panel',AL)
    q.tube((3.08,4.9,5.13),(3.08,4.9,5.174),.37,n=12,slot='metal',color=DARK)
    for x,y,z,r in [(-3.32,7.1,5.13,.28),(1.65,-7.8,5.49,.127),(-8.62,1.8,5.05,.15)]:
        q.tube((x,y,4.16),(x,y,z-.1),r,n=10,slot='metal',color=AL)
        q.tube((x,y,z-.1),(x,y,z),r*1.45,n=10,slot='metal',color=DARK)
    box(-6.22,-4.89,13.4,13.52,.15,2.43,'metal',AL)
    box(-6.14,-4.97,13.49,13.56,.16,2.35,'metal_panel','#645e58')
    if not lod:
        box(-6.03,-5.84,13.55,13.66,1.1,1.15,'metal',DARK)
        box(-5.74,-5.37,13.4,13.71,2.55,2.77,'metal',DARK)
        box(-5.7,-5.4,13.44,13.68,2.51,2.57,'lit_glass','#efe4cf')
        for x in (2.1,3.05):
            box(x-.37,x+.37,13.39,13.62,1.15,1.93,'metal',AL)
            for j in range(8):
                z=1.2+j*.086
                box(x-.33,x+.33,13.6,13.68,z,z+.042,'metal',DARK)
        for x in (-9.3,9.3):
            for y in (-7.6,1,9.6):
                box(x-.085,x+.085,y-.17,y+.17,2.99,3.28,'metal',DARK)
                box(x-.08,x+.08,y-.15,y+.15,2.95,3,'lit_glass','#e4dcc6')
    a,c=b['ring'][:2]
    m.add(q,yaw=atan2(c[1]-a[1],c[0]-a[0]))
