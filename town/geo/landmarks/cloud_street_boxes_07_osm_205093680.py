"""The Felt Building.
MEASURED 2024 flat decks, roof enclosures and footprint.
FOUND Industrial brick and shallow segmental heads in the Flickr detail
https://www.flickr.com/photo.gne?id=10896224906
INFERRED Three floors, service court and annex functions.
MADE UP Elevations, hardware and colours. No claimed retail occupants.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bx, face, q, shade, turned, uv, wall

from letters import sign

IDS = ['osm-205093680']
NAME = 'felt_building'
RED = '#904c37'
SASH = '#433e39'

TIN = '#697579'


def entrance(f, c, w, frame, leaf, double=True):
    """Framed leaves in a deep reveal with pulls and overhead closers."""
    a, b = c-w/2, c+w/2
    bx(f, a-.12, b+.12, 0, .44, -.22, .08, '#aaa79e', 'concrete')
    for x in (a+.045, b-.045):
        bx(f, x-.045, x+.045, -.36, -.07, .08, 2.26, frame, 'metal')
    bx(f, a+.09, b-.09, -.36, -.07, 2.18, 2.26, frame, 'metal')
    for side in ((-1, 1) if double else (1,)):
        x = c+side*(w*.25-.045) if double else c
        h = (w-.18)/(4 if double else 2)
        for off in (-h+.04, h-.04):
            bx(f, x+off-.04, x+off+.04, -.32, -.245, .08, 2.18, leaf, 'metal')
        bx(f, x-h+.08, x+h-.08, -.32, -.245, .08, .36, leaf, 'metal')
        bx(f, x-h+.08, x+h-.08, -.32, -.245, 2.03, 2.18, leaf, 'metal')
        bx(f, x-.13, x+.13, -.245, -.18, 2.06, 2.14, '#656769', 'metal')
        u = x-side*(h-.05)
        bx(f, u-.02, u+.02, -.17, -.13, .88, 1.34, '#c3b592', 'metal', '')
        for z in (.92, 1.3):
            bx(f, u-.02, u+.02, -.245, -.17, z-.02, z+.02, '#948d7c', 'metal')


def mill(f, L, key, height, lod):
    rows = 3 if height > 10 else 2 if height > 7 else 1
    count = max(1, round(L/3.18))
    entry = {'street':10, 'annex':2, 'end':1, 'yard':2}.get(key)
    ops = []
    for j in range(rows):
        z = j*3.55
        for k,c in enumerate(bays(L,count)):
            if L < 2.65 or key == 'party' or (key == 'rear' and k == 0 and height > 10 and j==0):
                continue
            if key == 'court' and not j:
                continue
            if key == 'yard' and not j and k in (4,5):
                ops.append(W(c,2.7,.08,3.18,sill=False,head=None,depth=.24,bars=(0,0)))
                continue
            if j == 0 and k == entry:
                door = c
                ops.append(W(c,2.2,.08,2.78,head=None,sill=False,depth=.36,
                             bars=(1,0),frame=SASH,glass='#2f3c3c'))
                continue
            if key == 'annex':
                ops.append(W(c,2.49,.55,3.66,head=None,frame=TIN,bars=(2,2)))
                continue
            w = min(L/count-.62,1.54 if j else 1.68)
            ops.append(W(c,w,z+.78,z+3.03,head=None,bars=(1,2),
                         glass=['#354047','#405053','#394648'][(k+j)%3],frame=SASH))
    tone = '#764336' if key in ('party','end') else RED
    wall(f,L,-1.2,height,tone,ops,lod)
    if key != 'party':
        bx(f,0,L,-.2,.13,height-.16,height+.045,TIN,'metal','')
    if lod:
        return
    for op in ops:
        x, y, z = op['x0'], op['x1'], op['z1']
        if op['z0'] < .3 or key == 'annex':
            continue
        # A shallow arch of soldier bricks within the window head.
        for k in range(8):
            a, b = k/8, (k+1)/8
            def point(t,h):
                return (x+(y-x)*t,.027,z+h-.12*(2*t-1)**2)
            f.poly([point(a,-.06),point(b,-.06),point(b,.0),point(a,.0)],
                   'brick',shade(tone,.83+.1*(k%2)))
    if entry is not None:
        entrance(f,door,2.2,SASH,'#27544f')
        bx(f,door-1.63,door+1.63,0,1.26,2.86,3.25,'#324e49','metal')
        for x in (door-.95,door+.95):
            bx(f,x-.22,x+.22,.61,.82,2.81,2.86,'#f7dcaa','lit_glass','')
        if key == 'street':
            sign(f,'FELT BUILDING',door,-1.27,2.93,.25,0,.01,'metal','#e7dfc8',lod=lod)
            for x in (door-1.45,door+1.45):
                f.tube((x,-.04,3.84),(x,-1.18,3.25),.031,n=8,slot='metal',color=SASH)
            for x in (door-.87,door+.87):
                bx(f,x-.085,x+.085,-.21,-.115,2.36,2.62,'#f8e0ab','lit_glass','')
    if key == 'yard' and count >= 6:
        for k in (4,5):
            x = (k+.5)*L/count
            for j in range(16):
                q(f,x-1.35,x+1.35,.08+j*.19,.265+j*.19,-.125,'#6e736d','metal')


def enclosure(m,x,y,w,d,z,lod):
    m.box(x-w,x+w,y-d,y+d,11.07,z,'metal_panel',TIN,'d')
    m.box(x-w-.12,x+w+.12,y-d-.12,y+d+.12,z,z+.12,'metal','#a3a59e','d')
    if not lod:
        for k in range(9):
            h = 11.43+k*.15
            m.box(x-w+.3,x+w-.3,y-d-.06,y-d,h,h+.07,'metal','#45494a','b')


def draw(m,b,lod,pieces):
    r = uv(b['ring'],draw.angle)
    # Intersections of surveyed changes of height with the outer ring.
    def at(i,y):
        (x0,y0),(x1,y1) = r[i],r[(i+1)%12]
        return (x0+(y-y0)*(x1-x0)/(y1-y0),y)
    north = (21.2,r[9][1])
    west = at(11,-6.9)
    south = (-6.45,r[2][1]+(r[3][1]-r[2][1])*(-6.45-r[2][0])/(r[3][0]-r[2][0]))
    notch = (-6.45,-6.65)
    def deck(ring,top,keys,color):
        m.poly([(*p,top) for p in ring],'roof_membrane',color)
        for i,key in enumerate(keys):
            if key:
                face(m,ring[i],ring[(i+1)%len(ring)],lambda f,L:mill(f,L,key,top,lod))
    deck([west,notch]+r[4:8]+[north,r[10],r[11]],11.16,
         ['court','party','rear','rear','end','end','street','party','party'],'#dbd9cb')
    deck([r[7],r[8],r[9],north],5.25,['yard','rear','annex',None],'#c7c7bf')
    deck([south,r[3],r[4],notch],4.29,['yard','rear',None,'rear'],'#c1c1b5')
    deck([west,r[0],r[1],r[2],south,notch],3.09,
         ['party','party','party','rear',None,None],'#65625f')
    enclosure(m,-31.25,9.15,1.3,2.27,13.4,lod)
    enclosure(m,-12.4,-4.74,1.7,1.67,13.72,lod)
    if not lod:
        m.box(-17.1,-14.9,-15.1,-12.9,4.61,4.75,'metal',TIN)
        # Extractor on the low roof, set well inside the service yard.
        m.lathe([(.2,3.08),(.82,4.66),(.82,5.49),(.46,5.64),
                 (.46,5.84),(.94,5.89),(0,6.01)],12,(-16,-14),slot='metal',color='#8f9390')
        for x in (-17,-15):
            for y in (-15,-13):
                m.box(x-.045,x+.045,y-.045,y+.045,3.07,4.96,'metal',SASH)
        for x in (-15.34,-13.5):
            m.tube((x,-14,4.96),(x,-14,7.6),.23,n=10,slot='metal',color='#a2a7a9')
            m.tube((x,-14,7.6),(x,-6.5,7.6),.23,n=10,slot='metal',color='#a2a7a9')
        for x,y in [(-25,4),(-8,8),(-8,11),(5,7),(6,9),(7,11)]:
            m.box(x-.52,x+.52,y-.72,y+.72,11.14,11.78,'metal_panel','#a6a8a6','d')
            m.tube((x,y,11.78),(x,y,11.86),.38,n=10,slot='metal',color='#525757')


draw.angle = 17.48
build = turned(draw)
