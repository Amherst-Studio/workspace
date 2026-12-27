"""South agricultural range, Whately.
MEASURED  Spring 2024 USGS 18TXN694701, ridge 8.89 m parallel to the lane.
FOUND  MassGIS orthos2023 and 2025, bright continuous roof and southern track.
INFERRED  Metal covering and vented agricultural siding.
MADE UP  Board colour, door and shutter locations, hardware. See research.
"""
import math
import numpy as np
import shapely as sh
from mesh import Mesh

NAME = 'whately_south_drying_barn'
IDS = ['na312-265']


# Local drawing primitives also used by the adjacent Whately surveys.
def plan(b, angle):
    t = math.radians(angle)
    c, s = math.cos(t), math.sin(t)
    return sh.Polygon(np.array(b['ring']) @ [[c, -s], [s, c]]), t


def planes(m, land, height, roof, wall, trim, fascia=.16):
    """Finish a planar roof patch and its edges in survey axes."""
    for poly in sh.get_parts(land):
        if poly.area < .00001:
            continue
        p = list(sh.orient_polygons(poly).exterior.coords)
        m.poly([(x,y,height(x,y)) for x,y in p[:-1]], *roof)
        for a,b in zip(p,p[1:]):
            h,k = height(*a),height(*b)
            m.poly([(*a,-1.82),(*b,-1.82),(*b,k-fascia),(*a,h-fascia)], *wall)
            m.poly([(*a,h-fascia),(*b,k-fascia),(*b,k),(*a,h)], 'metal',trim)


def gable(m, land, axis, line, peak, rise, fall, roof, wall, trim):
    """Cut two pitched planes at a measured ridge. axis identifies the cross section."""
    half = sh.box(-200,-200,line,200) if axis == 0 else sh.box(-200,-200,200,line)
    for patch,slope in [(land & half,rise),(land - half,-fall)]:
        planes(m, patch, lambda x,y: peak + slope*((x,y)[axis]-line), roof, wall, trim)


def edge(m, land, i, panel):
    a,b = list(land.exterior.coords)[i:i+2]
    m.add(panel, (*a,0), math.atan2(b[1]-a[1], b[0]-a[0]))


def opening(p, lod, center, width, z, h, kind, frame, fill):
    """A framed recess with sill, hardware and optional divided lights."""
    a,b = center-width/2,center+width/2
    top = z+h
    glass = '#334d58'
    def face(l,r,y,u,v,slot,color):
        p.poly([(l,y,u),(r,y,u),(r,y,v),(l,y,v)],slot,color)
    face(a,b,-.016,z,top,'glass' if kind=='light' else 'wood',fill)
    if lod:
        return
    for x in (a,b):
        p.box(x-.055,x+.055,-.188,-.012,z,top,'paint',frame)
    p.box(a-.09,b+.09,-.205,-.01,top,top+.115,'metal',frame)
    p.box(a-.08,b+.08,-.23,.015,z-.085,z,'concrete','#999789')
    if kind=='light':
        p.box(center-.025,center+.025,-.10,-.025,z,top,'paint',frame)
        p.box(a+.06,b-.06,-.115,-.022,z+h*.5,z+h*.5+.04,'paint',frame)
    elif kind=='entry':
        face(a+.16,b-.16,-.04,z+1.15,top-.17,'glass',glass)
        p.box(b-.19,b-.14,-.14,-.015,z+.88,z+1.14,'metal','#ccbf98')
        p.box(a+.09,b-.09,-.042,-.018,z+.06,z+.22,'metal','#777975')
        p.box(a-.15,b+.15,-.72,.02,z-.39,z-.09,'concrete','#aaa699')
        p.box(center-.15,center+.15,-.25,0,top+.2,top+.33,'metal','#404645')
    elif kind=='slide':
        p.box(center-.04,center+.04,-.092,-.02,z,top,'wood',frame)
        for x in (a+.16,center+.16):
            for zz in (z+.22,top-.27):
                p.box(x,x+width/2-.32,-.081,-.02,zz,zz+.1,'wood',frame)
            p.box(x+.08,x+.13,-.14,-.02,z+.95,z+1.26,'metal','#353736')
    elif kind=='vent':
        for u in np.arange(z+.1,top-.05,.14):
            p.box(a+.06,b-.06,-.107,-.02,u,u+.055,'wood',frame)
    else:
        for u in np.arange(z+.43,top-.1,.45):
            face(a+.06,b-.06,-.034,u,u+.026,'metal','#545558')
        for x in np.arange(a+.45,b-.2,.82):
            face(x-.3,x+.3,-.044,z+h*.64,z+h*.64+.28,'glass',glass)


def build(b,lod,m,pieces):
    barn,t = plan(b,8.54)
    q = Mesh()
    boards,cream = '#806050','#c1b6a0'
    gable(q,barn,1,-.58,8.89,.694,.688,('roof_seam','#d9d9d0'),
          ('board_batten',boards),cream)
    for i in (0,2):
        end = Mesh()
        c = 6.6 if i==0 else 5.5
        opening(end,lod,c,4.4,.09 if i==0 else -.13,4.05,'slide',cream,'#65483e')
        opening(end,lod,c,1.45,5.5,1.36,'vent',boards,'#302f29')
        edge(q,barn,i,end)
    for i in (1,3):
        side = Mesh()
        for x,sill in ([(5,.1),(31,-.01),(57,0)] if i==1 else [(14,-.10),(47,-.06)]):
            opening(side,lod,x,3.65,sill,3.68,'slide','#a18b74','#60463a')
        if i==1:
            opening(side,lod,9,1.05,.22,2.1,'entry',cream,'#54483f')
        if not lod:
            for x in np.arange(1,62,1.48):
                if all(abs(x-u)>2.2 for u in ([5,9,31,57] if i==1 else [14,47])):
                    side.box(x,x+.14,-.065,0,.45,3.94,'wood','#533f34')
                    side.box(x+.14,x+.21,-.105,0,.4,4.0,'wood','#98705b')
            for x in (.22,61.7):
                side.tube((x,-.09,.18),(x,-.09,4.1),.068,slot='metal',color=cream)
        edge(q,barn,i,side)
    m.add(q,yaw=t)
