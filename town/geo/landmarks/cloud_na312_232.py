"""Long roadside barn with a transverse north return.
MEASURED  USGS MA_Western_1_B24, south ridge 8.77, return 7.03.
FOUND  MassGIS orthos2023 and 2025, long white repair on south and dark north slope.
INFERRED  Agriculture, access via field at rear.
MADE UP  Red stain, sliding leaves, louvres and hardware.
"""
import sys
from pathlib import Path

import shapely as sh
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_na312_265 import plan, planes, gable, edge, opening

NAME = 'whately_field_return'
IDS = ['na312-232']


def build(b,lod,m,pieces):
    land,t = plan(b,8)
    q = Mesh()
    wall = ('board_batten','#904d41')
    trim = '#c8bdac'
    slate = ('roof_seam','#575956')
    # Valley meets the north slope where the two roof elevations coincide.
    def valley(x):
        return -4.1 + (8.77-7.03+.64*abs(x-24.97))/.651
    wing = sh.Polygon([(22.2,valley(22.2)),(24.97,valley(24.97)),
                       (32,valley(32)),(32,15),(22.2,15)])
    main = land - wing
    gable(q,land & wing,0,24.97,7.03,.64,.64,slate,wall,trim)
    planes(q,main & sh.box(-40,-4.1,40,15),lambda x,y:8.77-.651*(y+4.1),slate,wall,trim)
    for l,r,c in [(-40,8,'#cecfc8'),(8,40,'#686967')]:
        planes(q,main & sh.box(l,-15,r,-4.1),lambda x,y:8.77+.651*(y+4.1),
               ('roof_seam',c),wall,trim)
    street = Mesh()
    opening(street,lod,7.6,1.05,-.145,2.1,'entry',trim,'#5f4036')
    for x in (4,13,18,23,28,33,38,43,48,53,58):
        opening(street,lod,x,1.42,2.65,1.57,'vent','#ae7562','#412f29')
    if not lod:
        for x in (.22,19.5,39.2,59.9):
            street.tube((x,-.09,-.79),(x,-.09,5.31),.065,slot='metal',color=trim)
        street.box(6.62,8.58,-.58,.02,2.99,3.1,'metal','#594b44')
        street.box(6.78,8.42,-.98,-.7,-.74,-.31,'wood','#8f806e')
    edge(q,land,1,street)
    rear = Mesh()
    for x,sill in [(4.3,.22),(19.3,.28),(34.3,-.03),(49.3,-.19)]:
        opening(rear,lod,x,4.55,sill,4.0,'slide',trim,'#793e36')
    for x in (9,14,24,29,39,44):
        opening(rear,lod,x,1.6,2.3,1.25,'vent','#b36e56','#392d29')
    edge(q,land,5,rear)
    for i,x,z in [(0,5.85,-.4),(2,4.8,.04),(3,4.6,-.14)]:
        end = Mesh()
        opening(end,lod,x,4.5,z,4.05,'slide',trim,'#76352c')
        opening(end,lod,x,1.5,5 if i==3 else 6.15,.9,'vent',trim,'#4b342e')
        if i==2:
            opening(end,lod,13,1.6,1.84,1.22,'light',trim,'#45555a')
        edge(q,land,i,end)
    m.add(q,yaw=t)
