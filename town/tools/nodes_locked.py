import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places;os.makedirs(places.SCRATCH,exist_ok=True)
import sys,json;sys.path.insert(0,places.TOWN+'/tools/lidar')
from fit import nodes_for
from common import *
B=[b for b in json.load(open(G+'/records/buildings.json')) if b['protected']]
w=sorted({k for b in B for k in nodes_for([bbox3857(b)])});json.dump(w,open(places.SCRATCH+'/nodes_locked.json','w'));print(len(w))
