"""North agricultural range, Whately.
MEASURED  USGS 18TXN694701, two ridges and an asymmetric shallow western pitch.
FOUND  MassGIS orthos2023 and 2025 show dark east and pale west sheets.
INFERRED  Farm storage, sliding access from the gap.
MADE UP  Board colours, shutters, door locations and trim.
"""
import sys
from pathlib import Path

import shapely as sh
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_na312_265 import plan, planes, gable, edge, opening

NAME = 'whately_twin_pitch'
IDS = ['na312-266']


def build(b,lod,m,pieces):
    land,t = plan(b,7.4)
    q = Mesh()
    wall = ('board_batten','#826a53')
    ecru = '#cabc9f'
    west = land & sh.box(-40,-20,1.45,20)
    gable(q,west,1,-2.82,5.17,.26,.263,('roof_seam','#b7b9af'),wall,ecru)
    # The southern projection is lower than head height, outside the east roof.
    apron = sh.Polygon(list(land.exterior.coords)[2:6])
    east = land - west - apron
    gable(q,east,1,-.27,8.27,.65,.634,('roof_asphalt','#575658'),
          ('wood','#715141'),'#b8aa93')
    planes(q,apron,lambda x,y:1.82,('metal','#adaea3'),('wood','#827362'),'#7c7567')
    doors = Mesh()
    for x in (5,23.5):
        opening(doors,lod,x,3.6,.06,3.4,'slide',ecru,'#655240')
    opening(doors,lod,12,1,.11,2.1,'entry',ecru,'#545140')
    for x in (16,18.5,32,35):
        opening(doors,lod,x,1.3,2.25,1.05,'vent','#977d62','#3a3028')
    edge(q,land,9,doors)
    loader = Mesh()
    opening(loader,lod,2.95,4,-.16,3.85,'slide',ecru,'#59463e')
    edge(q,land,5,loader)
    for i,c,h in [(6,4.7,4.2),(8,8,3.6)]:
        p = Mesh()
        opening(p,lod,c,3.7,-.7 if i==6 else .07,h,'slide',ecru,'#604738')
        if i==6:
            opening(p,lod,c,1.6,5.55,1.3,'vent',ecru,'#403934')
        edge(q,land,i,p)
    north = Mesh()
    for x in (3,7,11,15,19,23):
        opening(north,lod,x,1.8,2.4,1.25,'vent','#856655','#403833')
    for x in (31,39,47,52):
        opening(north,lod,x,1.15,1.22,1.05,'light',ecru,'#41545b')
    if not lod:
        for x in (27,40,54):
            north.tube((x,-.08,-.88),(x,-.08,2.88),.06,slot='metal',color=ecru)
    edge(q,land,7,north)
    m.add(q,yaw=t)
