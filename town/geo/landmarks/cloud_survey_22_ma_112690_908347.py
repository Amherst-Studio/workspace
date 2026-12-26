"""Western Bayberry Lane residence. LOOKS UNPROVEN.

MEASURED: broad hip, cross-gables, garage wing and polygonal rear bay.
FOUND: MassGIS shows gray roofing, northeast lawn and west-side driveway.
INFERRED: slate-blue clapboard, pale wood casings, entry and sash positions.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, pitched, q, turned, wall

NAME = 'cloud_survey_22_ma_112690_908347'
IDS = ['ma-112690_908347']
ANGLE = 4.52
CLAP = '#859ba8'
TRIM = '#eee5d3'
ROOF = '#565d61'
DOOR = '#626d65'


def finish(mesh, a, b, lod, eave, base, role):
    def elevation(f, length):
        openings = []
        if role == 'street':
            for x in (length * .20, length * .52, length * .79):
                openings.append(W(x, 1.03, 3.56, 5.04, bars=(0, 1), depth=.15,
                                  frame=TRIM, head=None, sill=False))
            openings.append(W(length * .52, 1.05, .28, 2.38, door=True,
                              leaf=DOOR, frame=TRIM, head=None, sill=False))
            for x in (length * .20, length * .79):
                openings.append(W(x, 1.03, .95, 2.41, bars=(0, 1), depth=.15,
                                  frame=TRIM, head=None, sill=False))
        elif role == 'garage':
            for fpos in (.25,.75):
                openings.append(W(length * fpos, 2.42, -.02, 2.20, depth=.15,
                                  glass='#b0afa5', frame=TRIM, head=None, sill=False))
        elif role == 'bay' and length > 1.50:
            openings.append(W(length / 2, min(.84, length - .40), 1.20, 2.65,
                              bars=(0, 1), depth=.11, frame=TRIM, head=None, sill=False))
        elif role == 'gable' and length > 3.2:
            openings.append(W(length / 2, .95, eave - .86, eave - .11,
                              bars=(0, 1), depth=.14, frame=TRIM, head=None, sill=False))
        elif role == 'room' and length > 3.4:
            for x in ([length*.5] if length < 6.8 else [length*.27,length*.73]):
                openings.append(W(x, 1.02, .91, 2.36, bars=(0, 1), frame=TRIM,
                                  head=None, sill=False))
                if eave > 6.0:
                    openings.append(W(x, 1.02, 3.57, 5.02, bars=(0, 1), frame=TRIM,
                                      head=None, sill=False))
        wall(f, length, base, eave, CLAP, openings, lod, 'clapboard')
        if lod:
            return
        for o in openings:
            left, right, bottom, top = (o[k] for k in ('x0','x1','z0','z1'))
            for x in (left - .065, right):
                bx(f, x, x + .065, 0, .037, bottom, top, TRIM, 'wood', 'bdu')
            bx(f, left - .065, right + .065, 0, .039, top, top+.065, TRIM, 'wood', 'bd')
            if role == 'garage':
                for j in range(1,5):
                    z = j*.43
                    q(f,left+.065,right-.065,z,z+.028,-.11,'#868982','metal_panel')
            elif not o.get('door'):
                bx(f, left - .065, right + .065, 0, .046, bottom-.068, bottom,
                   TRIM, 'wood', 'bu')
            else:
                x = (left + right) / 2
                bx(f,x-.92,x+.92,0,.85,-.17,.08,'#a39d90','concrete','b')
                bx(f,x-.81,x+.81,0,.55,.08,.18,'#ada799','concrete','b')
                bx(f,x-.70,x+.70,0,.29,.18,.28,'#b7af9f','concrete','b')
                for u in (x-1.04,x+1.04):
                    bx(f,u-.055,u+.055,0,.13,1.82,2.14,'#474d46','metal','b')
                local_hood(f, x)
    face(mesh, a, b, elevation)


def local_hood(mesh, x):
    left, right, eave, ridge = x-1.13,x+1.13,2.67,3.28
    for a,b,za,zb in ((left,x,eave,ridge),(x,right,ridge,eave)):
        mesh.poly([(a,-1.0,za),(b,-1.0,zb),(b,0,zb),(a,0,za)],'roof_asphalt',ROOF)
        mesh.poly([(a,-1.0,za-.12),(b,-1.0,zb-.12),
                   (b,-1.0,zb),(a,-1.0,za)],'wood',TRIM)
    mesh.poly([(left,-.99,eave-.115),(right,-.99,eave-.115),
               (x,-.99,ridge-.12)],'clapboard',CLAP)
    for a in (left+.14,right-.14):
        mesh.tube((a,-.07,2.02),(a,-.87,2.65),.054,n=4,slot='wood',color=TRIM)


def volume(mesh, lod, bounds, eave, pitch, forms, hip=False, axis='u', base=-.56):
    l,r,n,s = bounds
    ring = [(l,n),(r,n),(r,s),(l,s)]
    for a,b,role in zip(ring,ring[1:]+ring[:1],forms):
        finish(mesh,a,b,lod,eave,base,role)
    pitched(mesh,l,r,n,s,eave,pitch,axis=axis,hip=hip,over=.34,color=ROOF,
            gable=CLAP,lod=lod)


def polygon_bay(mesh, lod):
    points = [(9.12,3.52),(12.00,3.01),(13.63,4.02),(14.11,5.87),
              (13.25,7.59),(10.84,8.18),(9.10,6.52)]
    center = (11.65,5.72)
    eave = 3.98
    rim = [(center[0]+1.12*(u-center[0]),center[1]+1.12*(v-center[1]))
           for u,v in points]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        mesh.poly([(*a,eave-.10),(*b,eave-.10),(*center,5.50)],'roof_asphalt',ROOF)
        if not lod:
            mesh.poly([(*a,eave-.27),(*b,eave-.27),(*b,eave-.10),(*a,eave-.10)],
                      'wood',TRIM)
    if not lod:
        mesh.poly([(*p,eave-.27) for p in reversed(rim)],'wood',TRIM)
    for i,(a,b) in enumerate(zip(points, points[1:]+points[:1])):
        finish(mesh,a,b,lod,eave,-.52,'bay' if i in (1,2,3,4,5) else '')


def draw(mesh, record, lod, pieces):
    # Main hipped roof with the three projecting gables on the rear slope.
    volume(mesh,lod,(-8.98,9.86,-8.53,3.32),6.86,39.3,
           ('street','room','','room'),hip=True)
    volume(mesh,lod,(-9.01,-1.49,-12.09,-8.33),3.66,36.5,
           ('garage','','','room'),axis='v')
    volume(mesh,lod,(-8.97,-1.55,3.16,10.96),4.21,42.4,
           ('','','room','room'),axis='v')
    volume(mesh,lod,(-1.57,9.65,3.23,7.25),3.69,14,
           ('','','room',''),hip=True)
    for l,r,s,level,pitch in ((-5.48,-.74,4.02,7.61,44),
                               (-.66,4.75,4.06,7.71,46),
                               (4.85,8.67,4.01,7.77,44)):
        volume(mesh,lod,(l,r,-.83,s),level,pitch,('','','gable',''),
               axis='v',base=5.68)
    polygon_bay(mesh,lod)


draw.angle = ANGLE
build = turned(draw)
