"""Puffton Village, North Amherst: the block toa-4777, south of the southern drive near North Pleasant Street. Three pavilions, white walls.
MEASURED: angle and the three pavilions (kind, quarter turns, centre, knee height) fitted to scan/toa-4777.npz (92, 96 and 94 % of roof points
 within 25 cm, per pavilion); ground from scan/ground-south-village.txt.
FOUND https://pufftonvillage.com/ : community map for which block this is, a drone view of the whole complex for the white walls
 (fairly clear). Position against the public aerial (Esri World Imagery) agrees.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py, which draws the block. The shrubs of that file are switched off here, and its
 mirrored apartment front too.
"""
import os,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__))
_s=importlib.util.spec_from_file_location('cloud_south_village_puffton_a_family',os.path.join(HERE,'cloud_northwest_apartments_common.py'))
C=importlib.util.module_from_spec(_s);_s.loader.exec_module(C)      # a private copy: the changes below touch no other block
C.shrub=lambda *a:None
_h=C.hsh                                   # no mirrored front: there the lamp and mail box would cover the window casing
C.hsh=lambda *a:max(_h(*a),.22) if len(a)==3 and a[2]==1 else _h(*a)
def _ground(i):
    out={};on=False
    for l in open(os.path.join(HERE,'..','scan','ground-south-village.txt')):
        if l.startswith('## '):on=l.split()[1]==i
        elif on and l.startswith('edge '):out[int(l.split()[1])]=[float(x) for x in l.split(':')[1].split()]
    return out
C.ground_rows=_ground

NAME,IDS='cloud_south_village_puffton_a',['toa-4777']
build=C.block(dict(id='toa-4777',angle=8.59,wall='white',seed=15,
    pavs=[('P', 1, 9.85, 0.86, 6.93),
          ('P', 0, -6.18, 14.26, 6.92),
          ('P', 0, -3.92, -15.10, 6.62)]))
