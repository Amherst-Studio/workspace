"""Whately rail-side industrial range.
MEASURED  USGS 18TXN696701, three parallel ridge lines displaced laterally.
FOUND  MassGIS aerials 2023/25, red sheets, west equipment, southeast trailers.
INFERRED  Eastern staff access, loading toward south.
MADE UP  Siding, window and door counts, trim, plant details.
"""
import sys
from pathlib import Path

import shapely as sh
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_na312_265 import plan, planes, gable, edge, opening

NAME = 'whately_rail_sheds'
IDS = ['na312-224']


def build(b,lod,m,pieces):
    land,t = plan(b,-6.4)
    q = Mesh()
    wall = ('metal_panel','#c2b49d')
    red = '#844642'
    cream = '#d7cfbc'
    # The northern ridge runs past the northwest corner of the middle range.
    a = list(land.exterior.coords)
    neck = sh.Polygon([a[0],(-3.1,a[0][1]),(-3.1,a[6][1]),a[6],a[7],a[8],a[9]])
    gable(q,land & neck,0,-7.42,7.19,.57,.577,('roof_seam','#945954'),wall,red)
    gable(q,(land-neck) & sh.box(-20,-28.14,20,40),0,.45,7.38,.417,.415,
          ('roof_seam','#984e49'),wall,red)
    gable(q,land & sh.box(-20,-45,20,-28.14),0,-2.61,6.07,.414,.422,
          ('roof_seam','#864440'),('block','#a79b85'),red)
    yard = Mesh()
    for x,sill in [(4.25,-.22),(13.25,-.13),(22.25,-.25)]:
        opening(yard,lod,x,4.05,sill,3.25,'overhead',red,'#afa898')
    for x in (29,33,37,43):
        opening(yard,lod,x,2.32,1.17,1.28,'light',red,'#485a64')
    opening(yard,lod,40,1.18,-.09,2.1,'entry',red,'#713631')
    if not lod:
        yard.box(38.5,41.5,-1.37,.03,2.83,3.01,'metal',red)
        for x in (38.68,41.32):
            yard.box(x-.06,x+.06,-1.24,-1.12,-.68,2.83,'metal',cream)
        for x in (.2,17.75,35.65,45.7):
            yard.tube((x,-.09,-.66),(x,-.09,3.49),.065,slot='metal',color=red)
    edge(q,land,4,yard)
    rail = Mesh()
    for x in (6,16,26,36,46):
        opening(rail,lod,x,2.4,2.48,.88,'vent','#876959','#524741')
    if not lod:
        for x in (13,25,33):
            rail.box(x-1,x+1,-1.6,.04,-.93,.23,'concrete','#84827a')
            rail.box(x-.8,x+.8,-1.4,-.07,.23,1.55,'metal','#a4a59d')
            for z in (.52,.72,.92,1.12,1.32):
                rail.box(x-.7,x+.7,-1.45,-1.4,z,z+.07,'metal','#505659')
    edge(q,land,0,rail)
    for i,c in [(3,3),(2,5),(1,4.4)]:
        dock = Mesh()
        opening(dock,lod,c,3.4,.15 if i!=1 else -.04,3.32,'overhead',red,'#b1a895')
        if i!=1:
            for x in (c-1.88,c+1.88):
                dock.box(x-.13,x+.13,-.26,.03,-.86,.02,'metal','#313435')
        edge(q,land,i,dock)
    for i in (6,8):
        side = Mesh()
        for x in (3,7,11,15):
            opening(side,lod,x,1.8,1.14,1.04,'light',red,'#455c65')
        opening(side,lod,17.55,1,-.015 if i==6 else .16,2.1,'entry',red,'#803b32')
        edge(q,land,i,side)
    for i,c in [(7,7.8),(5,7.25),(9,4)]:
        end = Mesh()
        opening(end,lod,c,1.5,4.4,1.18,'vent',cream,'#494039')
        edge(q,land,i,end)
    m.add(q,yaw=t)
