"""Atkins Reservoir. Run via town/geo/run.sh py town/geo/landmarks/atkins_gatehouse.py.

No town building record here. The shore, dam direction and water height are from
the game map. The placement along the dam and dimensions are estimates. The
waterside view and the town inspection (photo 17, January 2025) show the hip,
concrete wet well, recessed brick infills and projecting sills. The road door
and roof seams are inferred. https://www.amherstma.gov/DocumentCenter/View/83034
"""
import math
from pathlib import Path

from mesh import Mesh, save

NAME = 'atkins-gatehouse'
ORIGIN = [2295., -3974.55]
ANGLE = math.atan2(24.8, 83.1)
HALF = 1.88
BRICK = '#974e41'
SILL = '#b59e84'


def face(road, near):
    # The wall at the lake edge faces local south. Model the reveals as
    # actual openings in the outer wythe, with no coplanar covering panels.
    m = Mesh()
    a = HALF
    w, bottom, top = (.53, 0., 2.20) if road else (.47, 1.06, 2.56)
    for x, y in ((-a, -w), (w, a)):
        m.box(x, y, -a, -a+.17, 0., 2.91, 'brick', BRICK, 'ldu' if x == -a else 'rdu')
    m.box(-w, w, -a, -a+.17, top, 2.91, 'brick', BRICK, 'lru')
    if road:
        m.box(-w, w, -a+.09, -a+.16, 0., top, 'metal_panel', '#454b46')
        if near:
            for x in (-w, w):
                m.box(x-.045, x+.045, -a-.028, -a+.12, .01, top, 'metal', '#46433c')
            m.box(.27, .42, -a+.008, -a+.095, .98, 1.02, 'metal', '#aca497')
    else:
        m.box(-w, w, -a, -a+.17, 0., bottom, 'brick', BRICK, 'lrdu')
        m.box(-w, w, -a+.11, -a+.16, bottom, top, 'brick', '#713c35', 'lrdu')
        m.box(-.54, .54, -a-.115, -a+.13, bottom-.11, bottom+.03, 'stone', SILL)
        if near:
            for i in range(10):
                x = -.54 + .108*i
                m.box(x, x+.103, -a-.014, -a, top, top+.184, 'brick',
                      ('#8e4537','#a05746','#86473b')[i % 3], 'b')
    # A shadowed eave with a closed soffit, fascia and four hipped planes.
    radius = 2.24
    m.poly([(-radius,-radius,3.06),(radius,-radius,3.06),(0,0,4.10)],
           'roof_asphalt', '#635748')
    m.poly([(-radius,-radius,2.91),(radius,-radius,2.91),
            (radius,-radius,3.06),(-radius,-radius,3.06)], 'wood', '#493c33')
    m.poly([(-radius,-radius,2.91),(-a,-a,2.91),(a,-a,2.91),
            (radius,-radius,2.91)], 'wood', '#49372e')
    if near:
        m.tube((-radius,-radius,3.06),(0,0,4.10),.045,n=6,slot='roof_asphalt',color='#675e53')
        m.box(-radius,radius,-radius-.018,-radius,3.015,3.068,'metal','#504a40','blru')
    return m


def model(near):
    m = Mesh(NAME)
    m.box(-1.93,1.93,-1.93,1.93,-2.45,-.08,'concrete','#8a796a','du')
    m.box(-1.95,1.95,-1.95,1.95,-.08,0.,'concrete','#bcaa93','d')
    if near:
        m.box(-1.94,1.94,-1.94,1.94,-1.53,-1.24,'concrete','#635348','d')
    for i in range(4):
        m.add(face(i == 2, near), yaw=i*math.pi/2)
    rotated = Mesh(NAME)
    rotated.add(m, yaw=ANGLE)
    return rotated


if __name__ == '__main__':
    c, s = math.cos(ANGLE), math.sin(ANGLE)
    ring = [[round(x*c-y*s,4),round(x*s+y*c,4)] for x,y in
            [(-1.93,-1.93),(1.93,-1.93),(1.93,1.93),(-1.93,1.93)]]
    # Unity's reservoir cut seats this ring 0.84 m above the 38.70 m pool.
    target = Path(__file__).resolve().parents[1]/'out'/'landmarks'/(NAME+'.npz')
    save(str(target), [model(True), model(False)],
         dict(id=NAME, name=NAME, style='atkins_gatehouse', kind='landmark',
              origin=ORIGIN, ring=ring, seat=.50, scheme=0, ground=0, pieces=[]))
