"""MEASURED linked four-roof range in 3DEP. FOUND pale metal wings and
dark gables in MassGIS 2025 (link in research). INFERRED farmstead.
MADE UP functional openings, hardware, board siding and drains.
"""
import math
import os
import shapely as sh
from kit import module
from mesh import Mesh

joinery = module(os.path.join(os.path.dirname(__file__), "cloud_na312_066.py"))
gable, valley, half = joinery.gable, joinery.valley, joinery.half

NAME = "leverett_farm_range"
IDS = ["na312-069"]


def build(b, lod, m, pieces):
    shift = (-1.403,-.66)
    p,mat = joinery.frame(b,-31.88,shift)

    shed = p.intersection(half(-1,0,-9.18)).intersection(half(0,1,4.82))
    barn = p.intersection(half(-1,0,1.13)).intersection(half(0,-1,.005)).difference(shed)
    v = list(p.exterior.coords)
    house = sh.Polygon(v[6:11]+[v[11],(v[6][0],v[11][1])])
    link = p.difference(sh.union_all([shed,barn,house]))
    metal = gable(shed,(0,.24,3.92),(0,-.27,2.75))
    metal += gable(link.intersection(half(0,-1,5.08)).intersection(half(0,1,1)),(.03,.52,3.71),(0,-.54,6.35))
    metal += gable(link.intersection(half(0,1,-5.08)),(.01,-.10,4.15))
    metal += gable(link.intersection(half(0,-1,-1)),(.03,.52,3.71))
    timber = gable(barn,(-.023,-.752,4.90),(.013,.753,12.49))
    home = gable(house,(.66,-.02,-4.55),(-.68,.02,22.87))
    joinery.roof(m,metal,mat,shift,'roof_seam','#a3a8a5','board_batten','#908977')
    joinery.roof(m,timber,mat,shift,'roof_asphalt','#63514b','board_batten','#75483b')
    home = valley(home,gable(house,(.09,-.03,2.84)))
    joinery.roof(m,home,mat,shift,'roof_asphalt','#434445','clapboard','#ccc6b6',3.2)
    def lights(*xs):
        return [(x,1.1,1.12,.81,'light') for x in xs]
    def sash(*xs):
        return [(x,1.15,.62,1.45,'sash') for x in xs]
    bays = {0:lights(2.3),1:lights(3,7.5,17.5)+[(12.6,2.9,0,2.12,'slide')],
            2:lights(2.3),3:[(6,3.9,0,2.1,'slide')]+lights(1.75,10.2),
            4:lights(2.1,6.7),5:lights(1.8,4.1,10.8)+[(7.25,1,0,2.1,'door')],
            6:sash(1.63),7:sash(1.65,4.5,8.25,10.77),
            8:sash(1.65,4.05,8.92,11.29)+[(6.45,1.03,0,2.1,'door')],
            9:sash(2,5.23,8.65,12),11:lights(2),13:lights(2.6,7.3),
            15:lights(4.1,7.4,14.5,24.5)}
    for i in range(16):
        slot,paint = ('clapboard','#ccc6b6') if 6<=i<=10 else ('board_batten','#75483b' if 2<=i<=4 else '#908977')
        joinery.elevation(m,b,i,lod,slot,paint,'#e1d6c3','#573b31',
                          [] if lod and i in (2,4,6,11,13,15) else bays.get(i,[]),head=3.2 if 6<=i<=9 else 2.4,floor=.88 if 6<=i<=9 else .12)
    if lod:
        return
    detail = Mesh()
    for x in (-29.9,-19,-10.1):
        detail.tube((x,-4.87,0),(x,-4.87,2.57),.065,n=8,slot='metal',color='#88857e')
    detail.box(-32.34,-11,-4.94,-4.79,2.56,2.69,'metal','#857f71')
    detail.box(25.83,26.98,1.27,4.26,3.33,3.49,'roof_seam','#505355')
    for y in (1.43,4.1):
        detail.box(26.68,26.81,y-.075,y+.075,-.1,3.33,'wood','#dbd2bd')
    m.add(detail,(-shift[0]*mat[0,0]-shift[1]*mat[0,1],-shift[0]*mat[1,0]-shift[1]*mat[1,1],0),math.radians(-31.88))
