"""Atkins Farms Country Market.
MEASURED: rotated gables, service court, shallow central span and roof levels.
FOUND: https://atkinsfarms.com/about-us/ timber entry and stone piers.
INFERRED: entry location and service sheds from aerial and parking.
MADE UP: hidden openings, siding, plant details and thresholds.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, face, turned, bx, bays, q
from letters import sign

NAME = 'codex_market'
IDS = ['toa-328']
WOOD, TRIM, STONE = '#995431', '#703b27', '#89796a'
TAN, DARK = '#af9570', '#535244'


def draw(m, b, lod, pieces):
    def block(a, c, d, e, ridge, slope=0, along=False, color=TAN,
              fronts='', service='', base=-1.15, porch=False, peak=None):
        # Roof cross-section sampled at both eaves and the ridge.
        lo, hi = (d, e) if along else (a, c)
        mid = peak if peak is not None else (lo+hi)/2
        def height(x, y):
            return ridge - slope*abs((y if along else x)-mid)
        def sheet(l, h):
            x, X, y, Y = (a-.14, c+.14, l, h) if along else (l, h, d-.14, e+.14)
            path = [(x,y), (X,y), (X,Y), (x,Y)]
            top = [(u,v,height(u,v)) for u,v in path]
            slot = 'roof_asphalt' if slope > .1 else 'roof_membrane'
            m.poly(top, slot, color)
            bottom = [(u,v,z-.14) for u,v,z in top]
            m.poly(bottom[::-1], 'wood', TRIM)
            for j in range(4):
                k = (j+1)%4
                if slope and (j in (0,2) if along else j in (1,3)) and abs(top[j][int(along)]-mid)<.001:
                    continue
                m.poly([bottom[j],bottom[k],top[k],top[j]],'wood',WOOD)
        if slope:
            sheet(lo-.24,mid)
            sheet(mid,hi+.24)
        else:
            sheet(lo-.12,hi+.12)
        if porch:
            return
        path = [(a,d),(c,d),(c,e),(a,e)]
        for j,side in enumerate('senw'):
            p, r = path[j], path[(j+1)%4]
            h, H = height(*p)-.1, height(*r)-.1
            z = min(h,H)
            def elevation(f,L):
                ops = []
                if side in fronts:
                    n = max(3, int(L/2.55))
                    for k,x in enumerate(bays(L,n,.32)):
                        door = k == (n-2 if a==3.65 else n//2) and side=='s' and z-base>2.45
                        ops.append(W(x,min(2.18,(L-.64)/n-.23),base+.19 if door else base+.83,
                                     min(z-.09,base+(2.29 if door else 2.55)),door=door,leaf=WOOD,frame=WOOD,
                                     head=None,bars=(1,1),sill=False))
                # High row above the lower shop roof in the town photograph.
                if side=='e' and a==-27.55:
                    for x in bays(L,10,1.3):
                        ops.append(W(x,1.45,3.51,4.24,head=None,sill=False,
                                     frame=TRIM,depth=.16,bars=(1,0)))
                if side in service:
                    ops.append(W(L*.38,1.18,base+.1,base+2.21,door=True,leaf=TRIM))
                wall(f,L,base-.15,z,'#9a593b' if j%2 else '#a96543',ops,lod,'board_batten')
                if slope and (j%2 == int(along)):
                    x = abs(p[int(along)]-mid)
                    f.poly([(0,0,z),(L,0,z),(x,0,ridge-.09)],'board_batten',WOOD)
                    if max(h,H)>z+.01:
                        f.poly([(0,0,z),(x,0,ridge-.09),(0,0,h)] if h>H else
                               [(x,0,ridge-.09),(L,0,z),(L,0,H)],'board_batten',WOOD)
                if not lod:
                    bx(f,0,L,0,.07,z-.14,z,TRIM,'wood')
                    bx(f,.03,.16,0,.06,base,z-.15,TRIM,'wood')

                    # Timber casings, exposed stops and projecting drip sills.
                    for o in ops:
                        l,r,bottom,top = (o[k] for k in ('x0','x1','z0','z1'))
                        if bottom>3: continue
                        for u in (l-.074,r-.012):
                            bx(f,u,u+.086,-.018,.055,bottom+.008,top-.008,WOOD,'wood')
                        bx(f,l-.096,r+.096,.006,.083,top+.005,top+.097,TRIM,'wood')
                        if not o.get('door'):
                            bx(f,l-.09,r+.09,.002,.128,bottom-.088,bottom-.006,TRIM,'wood')
                            center = (l+r)/2
                            bx(f,center-.025,center+.025,-.143,-.078,bottom+.08,top-.08,WOOD,'wood',skip='')
                            continue
                        bx(f,l+.01,r-.01,-.365,.098,bottom-.018,bottom+.035,'#938777','metal',skip='')
                        for u in bays(r-l,max(1,round((r-l)/1.1))):
                            u += l
                            bx(f,u-.18,u+.18,-.345,-.265,top-.16,top-.074,'#766959','metal',skip='')
                            bx(f,u-.37,u+.37,-.346,-.327,bottom+.08,bottom+.23,'#98784d','metal')
                            for v in (-.265,.265):
                                bx(f,u+v-.027,u+v+.027,-.349,-.301,bottom+.86,top-.19,WOOD,'wood',skip='')
                            bx(f,u-.236,u+.236,-.348,-.318,bottom+1.64,bottom+1.69,WOOD,'wood',skip='')
                        if side=='s' and a==3.65:
                            for u in (l-.16,r+.16):
                                bx(f,u-.072,u+.072,.01,.18,1.62,1.98,TRIM,'metal')
                                bx(f,u-.056,u+.056,.18,.21,1.68,1.92,'#f0d597','lit_glass')
                                bx(f,u-.098,u+.098,.015,.246,1.97,2.035,DARK,'metal')
                    if side in service:
                        for i in range(5):
                            bx(f,L-.94,L-.26,0,.09,z-.9+i*.1,z-.84+i*.1,DARK,'metal')
            face(m,p,r,elevation)

    block(-27.8,13,-2,19,2.83,.018,True,'#c0bc9c',service='n')
    block(-27.77,-2.2,18.95,21.4,1.91,color=DARK)
    block(-2.2,24,18.94,27.4,1.36,color=DARK,service='n')
    block(16.1,26,27.35,33.7,1.41,color=DARK)
    block(-14.8,25,-8.4,18.97,1.33,color=DARK)
    block(16.5,28,-2.7,17,2.94,.27,peak=22.7)
    block(20,27.6,16.98,31,2.24,.23)
    block(24.3,31,-10.7,2,4.19,.39,True,fronts='se',peak=-4.8)
    block(27.5,33.65,1.95,16.9,2.55,.25,fronts='e')
    block(26.8,30.2,16.81,28,1.72,fronts='e')
    block(-42.8,-27.3,-20.2,-7,3.65,.33,True,fronts='s',service='w',base=-.71)
    block(-27.55,-15.08,-25.1,-5.6,6.56,.33,fronts='s',service='w',base=-.25)
    block(-27.52,-15.1,-28.2,-25,4.29,porch=True,color='#dbd5c7')
    block(-15.13,-2.6,-33.5,-23.2,4.52,.32,True,fronts='se',base=-.23)
    block(-15.12,-9.8,-24,-17.9,3.56)
    block(-15.1,4,-18.1,-7.9,3.61,.34,True,fronts='s',peak=-11.3)
    block(3.65,24.42,-21.35,-8.1,6.18,.42,True,fronts='se',peak=-14.42,base=-.14)
    # Lower cross gable with a timber portico on masonry shoes.
    block(15.3,27.1,-25.5,-17.5,3.83,.205,porch=True)
    for x in (15.7,26.7):
        for y in (-25.08,-21.85,-18):
            m.box(x-.29,x+.29,y-.29,y+.29,-1.28,.77,'stone',STONE)
            m.box(x-.14,x+.14,y-.14,y+.14,.77,2.57,'wood','#c08a5f')
    m.box(15.48,26.92,-25.29,-24.98,2.32,2.64,'wood',WOOD)
    m.box(19.96,22.44,-25.36,-25.25,2.29,2.69,'wood',TRIM)
    sign(m,'ENTRANCE',21.2,-25.37,2.38,.21,lod=lod)
    for x in (16, 18.6, 21.2, 23.8, 26.4):
        z = 3.83 - .205*abs(x-21.2)
        m.box(x-.07,x+.07,-25.91,-25.4,z-.24,z-.1,"wood",TRIM)
    for x in (4, 24.1):
        m.box(x-.24,x+.24,-21.67,-21.29,-.65,2.96,"stone",STONE)
    m.box(15.25,27.08,-25.55,-21.34,-.41,.06,"concrete","#b5a997")
    if not lod:
        for x in (15.7,26.7):
            for y in (-25.08,-21.85,-18):
                m.box(x-.33,x+.33,y-.33,y+.33,.74,.84,'stone','#ab9681')
                m.box(x-.165,x+.165,y-.165,y+.165,.84,.98,'metal',TRIM)
                m.box(x-.19,x+.19,y-.19,y+.19,2.21,2.35,'wood',WOOD)
        # Low slatted display crates under the shop windows.
        for x in (16.48,22.07):
            m.box(x,x+1.35,-22.16,-21.61,.11,.48,'wood','#67412e')
            for k in range(4):
                m.box(x-.04,x+1.39,-22.2,-22.14,.14+k*.106,.224+k*.106,'wood','#b58052')
            for u in (x+.075,x+1.275):
                m.box(u-.05,u+.05,-22.23,-21.56,.06,.61,'wood',TRIM)
            m.box(x+.03,x+1.32,-22.13,-21.63,.48,.55,'wood','#493528')
        m.box(19.12,21.35,-22.35,-21.36,.063,.084,'paint','#423c36')
    for x in (-27,-21,-15.6):
        m.box(x-.12,x+.12,-28,-27.73,-.32,4.2,'wood',WOOD)
    for x,y,z in [(-9,8,2.8),(-6,-4,1.32),(2,-5,1.32),(11,-5,1.32),(6,22,1.35)]:
        m.box(x,x+1.3,y,y+1,z-.07,z+.54,'metal_panel','#a7a399')
        if not lod:
            m.tube((x+.6,y+.5,z+.53),(x+.6,y+.5,z+.62),.37,n=12,color=DARK)


draw.angle = -35.27
build = turned(draw)
