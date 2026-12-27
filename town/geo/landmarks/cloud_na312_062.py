"""MEASURED double pitch, angled ends and projecting gables from USGS lidar.
FOUND pale grey roof, west arrival and south circular garden in MassGIS 2025 (see research).
INFERRED residential scale. MADE UP window rhythm, trim, hardware and entrances.
"""
import math
import os
import shapely as sh
from kit import module
from mesh import Mesh

joinery = module(os.path.join(os.path.dirname(__file__), "cloud_na312_066.py"))
gable, valley, half = joinery.gable, joinery.valley, joinery.half

NAME = "leverett_garden_wings"
IDS = ["na312-062"]


def build(b, lod, m, pieces):
    shift = (-1.665,-.967)
    p, mat = joinery.frame(b,-8.5,shift)
    # Central roof changes pitch on both sides of the ridge.
    core = p.intersection(sh.box(-7.9,-8.3,10.22,9.4))
    upper = gable(core,(.03,.973,8.435),(-.031,-.961,9.662))
    skirts = gable(core,(.016,.428,6.618),(-.015,-.486,7.574))
    faces = valley(upper,skirts)
    # West wing runs on the diagonal with a short return at the end.
    west = p.intersection(half(-1,0,-5.8)).intersection(half(0,-1,2.25))
    tip = sh.Polygon(list(p.exterior.coords)[7:11])
    west = west.difference(tip)
    wing = gable(west,(-.663,.699,4.877),(.69,-.68,11.91))
    wing = valley(wing,gable(west,(.35,-.365,10.28),(-.39,.39,5.36)))
    for a,c in ((16.73,-2.35),(19.76,-5.65)):
        cheeks = west.intersection(half(1,-1,4.64))
        wing = valley(wing,gable(cheeks,(.7,.65,a),(-.7,-.67,c)))
    wing += gable(tip,(.69,-.70,10.85),(-.67,.71,3.44))
    faces = valley(faces,wing)
    north = p.intersection(sh.box(-10,1,-2,11))
    faces = valley(faces,gable(north,(.98,-.03,11.54),(-.90,.03,1.15)))
    east = p.intersection(half(1,0,-8.65))
    toe = east.intersection(half(0,-1,.15))
    faces = valley(faces,gable(toe,(.70,.71,2.03),(-.70,-.71,12.85)))
    faces = valley(faces,gable(east.difference(toe),(-.689,.68,11.62),(.65,-.65,1.52)))
    side = east.intersection(sh.box(10,-4.3,18,2.2))
    faces = valley(faces,gable(side,(-.51,.49,14.94),(.46,-.49,.47)))
    for x, y, height, width in [(-2.25,4.29,7.39,1.45),(3.03,4.04,7.54,2.07),(2.4,-2.84,8.06,1.95)]:
        dormer = p.intersection(sh.box(x-width,y-1.93,x+width,y+1.93))
        faces = valley(faces,gable(dormer,(1,0,height-x),(-1,0,height+x)))
    remaining = p.difference(sh.union_all([q for q,_ in faces]))
    faces += gable(remaining,(.35,-.365,10.28),(-.39,.39,5.36))
    joinery.roof(m,faces,mat,shift,'roof_asphalt','#99968c','clapboard','#c6bc9d')
    def panes(*xs):
        return [(x,1.55,.55,1.54,'pair') for x in xs]
    bays = {1:panes(1.56,4.94),2:panes(2.15,5.4),3:[(1.1,.82,.86,1.18,'light')],
            5:panes(1.76,8.05)+[(4.9,1.86,0,2.1,'double')],
            7:panes(1.73),8:panes(1.55,4.55),9:panes(1.87),
            11:panes(1.5,4.1,6.7),12:panes(1.6,4.3,7,12.25,15)+[(9.64,1.62,0,2.1,'double')],
            13:panes(1.9),15:panes(1.42),16:panes(1.98),17:panes(1.37,3.65),
            18:panes(1.73,4.24),20:panes(1.55,4.32,7.1)+[(10.5,.98,0,2.1,'door')]}
    for i in range(21):
        joinery.elevation(m,b,i,lod,'clapboard','#c6bc9d' if i<12 else '#bcb395',
                          '#ece6d5','#475d54',bays.get(i,[]) if not lod or i not in (1,3,7,9,13,15,16,17,18) else [],floor=.16)
    if lod:
        return
    lights = Mesh()
    for x,y,h,side in ((-2.25,6.22,5.89,1),(3.03,5.97,6.01,1),(2.4,-4.77,6.12,-1)):
        u,v = x-shift[0],y-shift[1]
        lights.box(u-.53,u+.53,v,v+.07*side,h,h+1.05,'glass','#3c4f57')
        for dx in (-.55,0,.55):
            lights.box(u+dx-.035,u+dx+.035,v+.075*side,v+.17*side,h,h+1.05,'wood','#dedacd')
        for dz in (0,.53,1.05):
            lights.box(u-.61,u+.61,v+.075*side,v+.15*side,h+dz-.035,h+dz+.035,'wood','#dedacd')
    lights.box(7.7,8.36,4.12,4.76,5.4,7.15,"brick","#816252")
    lights.box(7.62,8.44,4.04,4.84,7.15,7.26,"stone","#969184")
    m.add(lights,yaw=math.radians(-8.5))
    entry = Mesh()
    entry.box(3.1,6.7,-1.26,-.045,-.25,.095,'stone','#a29a8a')
    for x in (3.35,6.45):
        entry.box(x-.15,x+.15,-1.14,-.84,.095,.72,'stone','#88816e')
        entry.box(x-.09,x+.09,-1.08,-.9,.72,2.66,'wood','#e2ddcb')
    entry.box(2.93,6.87,-1.38,.01,2.66,2.85,'roof_seam','#696e64')
    m.add(entry,(*b['ring'][5],0),math.atan2(-5.35,-8.19))
