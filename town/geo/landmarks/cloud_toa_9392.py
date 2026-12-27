"""Offset saltbox garage court and short west store, see research/toa-9392."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import turned, face, q, bx, W, wall, lamp, louvre

NAME = 'cloud_toa_9392'
IDS = ['toa-9392']
BOARD, TRIM, DOOR = '#60757b', '#dddcd0', '#b5b9ad'


def draw(m, b, lod, pieces):
    # Long low apron to the south. The rear slope stops one storey higher.
    def cap(a, b, profile):
        for (y, z), (v, h) in zip(profile, profile[1:]):
            path = [(a,y,z), (b,y,z), (b,v,h), (a,v,h)]
            m.poly(path, 'roof_asphalt', '#797873')
            for i in range(4):
                p, r = path[i-1], path[i]
                m.poly([p, (*p[:2],p[2]-.12), (*r[:2],r[2]-.12), r], 'wood', TRIM)
        for x, sign in [(a+.14,-1), (b-.14,1)]:
            end = [(x,profile[0][0],-.65)] + [(x,y,z-.04) for y,z in profile] + [(x,profile[-1][0],-.65)]
            m.poly(end[::-sign], 'clapboard', BOARD)

    cap(-9.18,9.94,[(-3.68,2.24), (.99,5.62), (3.64,3.78)])
    cap(-10.54,-8.77,[(-1,2.55),(1,3.85),(3.22,2.48)])

    def court(f, length):
        q(f,0,length,-.65,2.19,0,BOARD,'clapboard')
        for i in range(6):
            x = (i+.5)*length/6
            bx(f,x-1.36,x+1.36,.01,.47,-.3,.025,'#a7a39a','concrete')
            bx(f,x-1.34,x+1.34,0,.055,-.14,2.08,TRIM,'wood')
            q(f,x-1.25,x+1.25,-.08,2,.058,DOOR,'metal_panel')
            if lod:
                continue
            for row in range(4):
                z = .04+.49*row
                for j in range(4):
                    u = x-1.19+.61*j
                    bx(f,u,u+.54,.06,.087,z,z+.408,'#959e94','metal')
                    pane = row == 3 and i in (0,1,4,5)
                    q(f,u+.033,u+.507,z+.035,z+.373,.09,
                      '#354851' if pane else DOOR,'glass' if pane else 'metal_panel')
            bx(f,x-.12,x+.12,.09,.15,.61,.65,'#393b38','metal')
            if i%2 == 0:
                lamp(f,x+length/12,1.56)
        bx(f,-.05,length+.05,0,.14,2.1,2.23,TRIM,'wood')
    face(m,(-9.04,-3.62),(9.8,-3.62),court)

    def rear(f, length):
        ops = [W(x,1.45,2.33,3.21,bars=(2,0)) for x in (2,5,8.1,11.3,14.4,17.4)]
        wall(f,length,-.65,3.74,BOARD,ops,lod,'clapboard')
        if lod:
            for o in ops:
                q(f,o['x0'],o['x1'],2.33,3.21,.03,'#354851','glass')
        for x in (.12,9.4,length-.12):
            bx(f,x-.05,x+.05,0,.1,-.3,3.72,TRIM,'metal')
    face(m,(9.8,3.58),(-9.04,3.58),rear)
    face(m,(-10.4,-.97),(-9.04,-.97),lambda f,L: wall(f,L,-.65,2.51,BOARD,
         [W(.67,1,.04,2.17,door=True,leaf='#754733',depth=.16)],lod,'clapboard'))
    face(m,(-9.04,3.17),(-10.4,3.17),lambda f,L:q(f,0,L,-.65,2.47,0,BOARD,'clapboard'))
    if not lod:
        face(m,(9.8,-3.6),(9.8,3.6),lambda f,L:louvre(f,4.55,.86,3.62,4.53))
        face(m,(-10.4,3.2),(-10.4,-1),lambda f,L:louvre(f,2.2,.68,2.33,2.9))
        for x in (-9,9.76):
            m.box(x-.05,x+.05,-3.77,-3.62,-.25,2.16,'metal',TRIM)


draw.angle = 4
build = turned(draw)
