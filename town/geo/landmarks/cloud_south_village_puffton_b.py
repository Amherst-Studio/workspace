"""Puffton Village, North Amherst: the block toa-4828, north of the southern drive, second block from North Pleasant Street. Three pavilions, white walls.
MEASURED: angle and the three pavilions (kind, quarter turns, centre, knee height) fitted to scan/toa-4828.npz (92, 88 and 88 % of roof points
 within 25 cm, per pavilion); ground from scan/ground-south-village.txt.
FOUND https://pufftonvillage.com/ : community map for which block this is, a drone view of the whole complex for the white walls
 (less sure: trees hide most of this block). Position against the public aerial (Esri World Imagery) agrees.
INFERRED, MADE UP: see cloud_northwest_apartments_common.py, which draws the block. The shrubs of that file are switched off here, and its
 mirrored apartment front too.
"""
import os,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__))
_s=importlib.util.spec_from_file_location('cloud_south_village_puffton_b_family',os.path.join(HERE,'cloud_northwest_apartments_common.py'))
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

NAME,IDS='cloud_south_village_puffton_b',['toa-4828']
build=C.block(dict(id='toa-4828',angle=7.92,wall='white',seed=16,
    pavs=[('P', 0, 5.99, -14.24, 6.73),
          ('P', 0, 3.81, 15.11, 6.95),
          ('P', 1, -9.90, -0.80, 6.95)]))
