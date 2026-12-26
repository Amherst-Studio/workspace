"""Amherst Farmers Supply, beside the Norwottuck Rail Trail.

MEASURED: three gabled roof sections and descending yard grade from lidar.
FOUND: red hipped end and gray standing-seam warehouse roofs with
       translucent strips in MassGIS 2025. Business's exterior photo gives
       context for the complex, but its paired gables aren't on this roof.
INFERRED: yard is south, trail is north, from the aerial and parking approach.
MADE UP: wall materials, openings, porch fittings and service hardware.
"""
import math
import os
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, lamp, turned, uv, wall

NAME = 'cloud_survey_13_toa_16789'
IDS = ['toa-16789']
ANGLE = -math.degrees(math.atan(.118))
TRIM = '#d6d1c8'
CLAPBOARD = '#74736d'
TIMBER = '#493a2e'
STEEL = '#777c7d'
ROOFS = (
    (-40, -12.2, .9, 7.18, .65, .64, '#ad6b5b', '#ad6b5b'),
    (-12.2, 17, -.05, 7.83, .444, .44, '#a9b0b1', '#798287'),
    (17, 40, -1.03, 7.38, .44, .44, '#a4abad', '#798287'),
)


def elevation(section, y):
    _, _, ridge, peak, south, north, _, _ = section
    return peak - (ridge-y)*south if y < ridge else peak - (y-ridge)*north


def grade(x, y):
    front = -.18 - .023*(x+35)
    return front + (.02*(y+2) if x < -12 else .026*(y+5))


def roof_height(section, x, y):
    height = elevation(section, y)
    return min(height, 4.96 + .73*(x+35.35)) if section == ROOFS[0] else height


def facade(m, a, b, section, lod):
    i = ROOFS.index(section)
    length = math.dist(a, b)
    h0, h1 = [roof_height(section, *p) for p in (a, b)]
    g0, g1 = [grade(*p) for p in (a, b)]
    south = b[0]-a[0] > length*.8
    north = a[0]-b[0] > length*.8
    slot = 'clapboard' if i == 0 else 'metal_panel'
    color = CLAPBOARD if i == 0 else STEEL
    ceiling = min(h0, h1)-.012

    def draw(f, length):
        if i == 0 and south and length > 12:
            # The eave covers a recessed loading porch. The low concrete
            # platform, timber structure and recessed glazing face the yard.
            depth = 1.9
            porch_height = 3.33
            f.poly([(0,0,porch_height), (length,0,porch_height),
                    (length,depth,porch_height), (0,depth,porch_height)][::-1],
                   'wood', TRIM)
            for x, scale in ((.18, .21), (.36, .17), (.61, .21), (.84, .17)):
                if lod:
                    break
                u = x*length
                bx(f, u-scale/2, u+scale/2, -.22, -.02, grade(a[0]+u,a[1])+.48, porch_height, TIMBER, 'wood', '')
            for t in (0,1):
                z = (g0,g1)[t]
                x = (0,length)[t]
                pts = [(x,0,z), (x,depth,z), (x,depth,porch_height), (x,0,porch_height)]
                f.poly(pts if not t else pts[::-1], 'clapboard', color)
            f.poly([(0,0,g0), (length,0,g1), (length,0,g1+.49), (0,0,g0+.49)], 'concrete','#a39b8e')
            f.poly([(0,0,g0+.49), (length,0,g1+.49), (length,depth,g1+.49), (0,depth,g0+.49)], 'concrete','#aaa194')
            def inset(w, _):
                g=(g0+g1)/2+.50
                openings=[W(length*.23,1.32,g,g+2.1,door=True,head=None,frame=TRIM,depth=.13)]
                openings += [W(length*t,.74,g+.83,g+1.96,frame=TRIM,head=None,depth=.12)
                             for t in (.38,.49,.60,.71)]
                wall(w,length,min(g0,g1)+.40,porch_height,color,openings,lod,slot)
                if not lod:
                    for t in (.32,.66):
                        lamp(w,length*t,g+2.28)
            face(f,(0,depth),(length,depth),inset)
            bottom=porch_height
        else:
            bottom=min(g0,g1)-.12
            openings=[]
            if south and i > 0 and length > 9:
                for position,width,height in ((.19,2.8,2.9),(.54,1.05,2.1),(.82,3.2,3.2)):
                    g=(1-position)*g0+position*g1
                    openings.append(W(length*position,width,g+.03,g+.03+height,
                                      leaf='#5d6260',glass='#434647',door=True,frame='#a0a19c',
                                      head=None,depth=.14))
            elif north and length > 12:
                for position in (.29,.75):
                    g=(1-position)*g0+position*g1
                    openings.append(W(length*position,.85,g+1.6,g+2.45,
                                      frame=TRIM,head=None,depth=.12))
            wall(f,length,bottom,ceiling,color,openings,lod,slot)
        f.poly([(0,0,ceiling),(length,0,ceiling),(length,0,h1),(0,0,h0)],slot,color)
        if not lod and abs(h1-h0)<.07:
            bx(f,0,length,-.045,.045,ceiling-.12,ceiling+.01,TRIM,'paint','b')
    face(m,a,b,draw)


def draw(m, record, lod, pieces):
    outline = Polygon(uv(record['ring'], ANGLE))
    for i, section in enumerate(ROOFS):
        lo, hi, ridge, _, _, _, south_color, north_color = section
        for ymin,ymax,color in ((-30,ridge,south_color),(ridge,30,north_color)):
            plane=orient(outline.intersection(box(lo,ymin,hi,ymax)), sign=1)
            ring=list(plane.exterior.coords)
            if i == 0:
                # The end plane meets each main pitch on a diagonal hip.
                def split(y):
                    return (elevation(section,y)-4.96)/.73-35.35
                mask = Polygon([(-80,ymin),(split(ymin),ymin),
                                (split(ymax),ymax),(-80,ymax)])
                for part in (plane.intersection(mask),plane.difference(mask)):
                    if part.area > .001:
                        points=orient(part,sign=1).exterior.coords[:-1]
                        m.poly([(x,y,roof_height(section,x,y)) for x,y in points],
                               'roof_seam',color)
                ring = list(orient(plane.intersection(mask),sign=1).exterior.coords)
                remainder = list(orient(plane.difference(mask),sign=1).exterior.coords)
                edges=list(zip(ring,ring[1:]))+list(zip(remainder,remainder[1:]))
                edges=[(a,b) for a,b in edges
                       if not (abs(a[0]-split(a[1]))<1e-5 and abs(b[0]-split(b[1]))<1e-5)]
            else:
                m.poly([(x,y,elevation(section,y)) for x,y in ring[:-1]],'roof_seam',color)
                edges=list(zip(ring,ring[1:]))
                strips=(-6.5,-.5,4,9.5) if i==1 else (18.5,25)
                for x in strips:
                    y0,y1=(ridge-4.6,ridge-2.6) if ymin<ridge else (ridge+1.7,ridge+3.7)
                    pane=box(x-.24,y0,x+.24,y1)
                    if plane.covers(pane):
                        m.poly([(a,b,elevation(section,b)+.022) for a,b in orient(pane).exterior.coords[:-1]],
                               'roof_seam','#a1a6a6' if ymin<ridge else '#434d55')
            for a,b in edges:
                if abs(a[1]-ridge)<1e-5 and abs(b[1]-ridge)<1e-5:
                    continue
                if abs(a[0]-b[0])<1e-5 and abs(a[0]-lo)<1e-5 and i:
                    other=ROOFS[i-1]
                elif abs(a[0]-b[0])<1e-5 and abs(a[0]-hi)<1e-5 and i<2:
                    other=ROOFS[i+1]
                else:
                    facade(m,a,b,section,lod)
                    continue
                # Shared end: seal the step above the adjacent roof, with a
                # matching end profile on the other side.
                at=[elevation(section,y) for _,y in (a,b)]
                below=[elevation(other,y) for _,y in (a,b)]
                if max(at[0]-below[0],at[1]-below[1])>.06:
                    m.poly([(*a,min(at[0],below[0])),(*b,min(at[1],below[1])),
                            (*b,at[1]),(*a,at[0])],'metal_panel',STEEL)


draw.angle=ANGLE
build=turned(draw)
