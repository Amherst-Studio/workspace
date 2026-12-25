"""Two plain cream houses for the same stretch; the first with a red-brown roof and a deck. Made by the cottage generator with a few things held fixed."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shore import *
IDS = ['shore_cream', 'shore_cream2']; G_ = lambda x, y: min(0, (y - 5) * FALL)
REC = dict(shore_cream=dict(id='shore_cream', ring=[[-5.4, -3.9], [5.4, -3.9], [5.4, 3.9], [-5.4, 3.9]], area=84, lake=[25, 180], front=2, roof=dict(kind='gable', eave=3.1, rise=2.4, fit=.1, axis=[1, 0])), shore_cream2=dict(id='shore_cream2', ring=[[-3.7, -5.2], [3.7, -5.2], [3.7, 5.2], [-3.7, 5.2]], area=77, lake=[25, 180], front=2, roof=dict(kind='gable', eave=5.3, rise=2.7, fit=.1, axis=[0, 1])))
H = {i: House(r, G_, style='cottage', slot='clapboard', wall=w, rslot='roof_asphalt', rcol=c, scheme=s, win=v) for (i, r), w, c, s, v in zip(REC.items(), ('#eadfbf', '#ece4cd'), ('#6f3d31', '#5a5450'), (0, 6), (('win_dh_1x1', .92, 1.42), ('win_dh_6x1', .9, 1.4)))}
def build(b, lod, m, P): H[b['id']].draw(b, lod, m, P)
