"""The Lumber Yard. MEASURED 2024 L plan, deck and raised perimeter.
FOUND brick, awnings, vertical letters, courtyard siding and paired lights
https://www.valleycdc.org/affordable-housing/completed-projects/
INFERRED four floors around the turn. MADE UP unseen bays and equipment detail.
"""
import os
import sys
import math
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (uv, turned, face, wall, W, bays, bx, q, shade, flat_roof, plant)

NAME = 'street_boxes_08_ma_107211_896911'
IDS = ['ma-107211_896911']


from letters import sign


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], draw.angle)
    # Low service extension at the southeast end, below the apartments.
    end = [ring[9], (21.55, ring[9][1]), (21.55, ring[11][1]), ring[12]]
    annex = [end[1], ring[10], ring[11], end[2]]
    ring[9:13] = end
    flat_roof(m, annex, 3.74, 4.05, '#dfdbce', lod)
    for j in range(3):
        def service(f, L):
            ops = [W(L/2, 1.13, .1, 2.21, door=True)] if j == 1 else []
            wall(f, L, -1.2, 4.05, '#935a42', ops, lod)
        face(m, annex[j], annex[j+1], service)
    counts = [5, 11, 9, 0, 4, 0, 2, 3, 0, 2, 3, 0, 17, 15]
    for i, a in enumerate(ring):
        def facade(f, L):
            court = i in (2, 3, 4, 11, 12)
            color = '#948e8b' if court else '#aa613d'
            slot = 'clapboard' if court else 'brick'
            trim = '#e2ded6' if court else '#443d3d'
            ops = []
            for j, x in enumerate(bays(L, counts[i], .24) if counts[i] else []):
                w = min(1.78, L/counts[i]-.58)
                if not (i == 0 and j == 4):
                    for z in (4.32, 7.37, 10.42):
                        ops.append(W(x, w, z, z+1.68, bars=(1,1), frame=trim,
                                     depth=.16, head=None if court else 'flat'))
                entry = (i,j) in ((0,3),(1,2),(2,4),(7,1),(13,11))
                shop = i in (0,1,13)
                if entry:
                    ops.append(W(x,1.98,.1,2.94,door=True,leaf='#593c38'))
                    bx(f,x-1.14,x+1.14,0,.64,-.22,.1,'#aaa49a','concrete','')
                else:
                    ops.append(W(x,w+.38 if shop else w,.38 if shop else .91,
                                 2.98 if shop else 2.62,frame=trim,bars=(1,1),head=None))
                if shop or entry:
                    if shop and not entry and not lod:
                        q(f,x-w/2-.09,x+w/2+.09,.48,.88,-.165,'#543938','metal_panel')
                    span = L/counts[i]*.46
                    f.extrude([(-1,2.76),(-1,2.86),(0,3.26),(0,3.14)],
                              x-span,x+span,'roof_seam','#b7ccba')
                    if not lod:
                        q(f,x-span,x+span,3.28,3.59,.012,'#dbd7ca','metal_panel')
            wall(f,L,-1.2,13.69,shade(color,1-.012*(i%3)),ops,lod,slot)
            if i == 0 and not lod:
                for j, word in enumerate(['THE', *'LUMBER', *'YARD']):
                    sign(f,word,L*.884,0,11.72-j*.69,.38 if not j else .54,depth=.035)
            if court:
                bx(f,0,L,0,.14,9.82,9.98,'#5d3831','metal','')
        face(m,a,ring[(i+1)%len(ring)],facade)
    for j, (idx, slot, color, smooth) in enumerate(m.f):
        if slot == 'stone' and color == '#cbc4b2':
            m.f[j] = (idx, slot, '#b8b38e', smooth)
    flat_roof(m,ring,13.14,13.69,'#e4e1d6',lod,'#783c30')
    # Paired photovoltaic runs within the parapet, from the aerial.
    for x,y,nx,ny in [(-27,15,14,2),(-26,21,16,1),(13,-34,2,29)]:
        for j in range(ny):
            for k in range(nx):
                u,v = x+1.94*k,y+1.78*j
                if lod:
                    m.poly([(u,v,13.44),(u+1.9,v,13.44),(u+1.9,v+1.4,13.57),
                            (u,v+1.4,13.57)],'metal_panel','#343c40')
                else:
                    high = 14.39 if k == 0 and nx == 2 or y == 21 else 13.58
                    m.extrude([(v,13.27),(v,13.34),(v+1.4,high),(v+1.4,high-.07)],
                              u,u+1.89,'metal_panel','#343c40')
    plant(m,9,20,13.14,5.7,3.7,2.48,lod)
    plant(m,4.8,15.5,13.14,5.4,4.1,2.05,lod)


draw.angle = 23.58
build = turned(draw)
