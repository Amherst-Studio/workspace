"""Prepares eye-height pictures of the malls: town/geo/run.sh py ../malls/view.py [name ...]     (views.json). The work is done by town/campus/view.py, given this map."""
import os, sys, json; os.environ['SITE'] = 'malls'; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/../downtown', D + '/../campus']
import dt; import cm
for k in ('KIND', 'BLD', 'IDS', 'HGT', 'X0', 'Y0', 'ROADS'): setattr(cm, k, getattr(dt, k))
cm.BUILD = {i: cm.Building(dt.REC[i]) for i in dt.IDS if i in dt.REC}; cm.ALL = list(cm.BUILD.values()); cm.BTREE = dt.shapely.STRtree([b.poly for b in cm.ALL]); cm.D = D; cm.HUB = None; cm.STREETS = dt.SURF['street']
_p = [f for f in json.load(open(D + '/out/malls.json'))['flats'] if f.get('pond')]; cm.POND = dt.Polygon(list(zip(_p[0]['p'][::2], _p[0]['p'][1::2]))) if _p else dt.Polygon([(0, 0), (1, 0), (1, 1)])
exec(compile(open(D + '/../campus/view.py').read().replace('campus.json', 'malls.json').replace('MAT = dict(', "MAT = dict(mud='#5a4a38', ", 1).replace("import json, sys, os, math", "import json, sys, os, math, multiprocessing; multiprocessing.set_start_method('fork')"), D + '/view.py', 'exec'))
