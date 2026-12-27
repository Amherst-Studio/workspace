"""Verify parcel provenance, bearing decisions and every baked field sample."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import shapely as sh

from check_terrain import WEST, NORTH, COLS, ROWS
from parcel_fields import farm_polygons, select
from rural import ROOT, ROWS_CIR, project


def check(path,previous=None):
    with Path(__file__).with_name('parcel_fields.csv').open() as f:
        table = list(csv.DictReader(f))
    areas = json.loads((ROOT/'src/map.json').read_text())['areas']
    data = json.loads(path.read_text())
    if previous:
        old = json.loads(previous.read_text())
        assert data['adjustments']==old['adjustments'] and data['dirt']==old['dirt']
        assert data['tracks'][:len(old['tracks'])]==old['tracks']
    prior = [(sh.Point(*project(x,y,u,v)),a) for x,y,u,v,a in ROWS_CIR]
    mask = np.zeros((ROWS//2,COLS//2),'u1')
    selected = known = 0
    for key,(poly,r) in enumerate(zip(farm_polygons(areas),table,strict=True)):
        assert int(r['parcel'])==key and round(poly.area)==int(r['area_m2'])
        sample = project(*(int(r[k]) for k in ('tile_x','tile_y','pixel_x','pixel_y')))
        assert poly.distance(sh.Point(sample))<1.4,key
        assert r['visual'] in ('R','O','T','B','G','U')
        if r['bearing']:
            assert r['visual']=='R' and 0<=int(r['bearing'])<180
        if r['proposed']:
            assert int(r['votes'])>=6 and .95<=float(r['agreement'])<=1
        check_row = [None]*8+[r['proposed'],r['prior']]
        assert r['accepted']==select(check_row,r['visual'],r['bearing'])
        angle = next((str(a) for pt,a in prior if poly.contains(pt)),'')
        assert angle==r['prior']
        known += bool(angle)
        selected += bool(r['accepted'])
        a,b,c,d = poly.bounds
        x0,x1 = int((a-WEST)//6),int((c-WEST)//6)+1
        z0,z1 = int((b-NORTH)//6),int((d-NORTH)//6)+1
        view = mask[z0:z1,x0:x1]
        z,x = np.ogrid[:view.shape[0],:view.shape[1]]
        inside = sh.contains_xy(poly,WEST+6*(x+x0)+3,NORTH+6*(z+z0)+3)
        # Overlapping farms use source order. A sentinel marks a geometric
        # fallback whose specific bearing is independent of the survey.
        verified = angle or r['accepted']
        view[inside] = int(verified)+1 if verified else 255
    packed = np.zeros_like(mask)
    for x,z,n,code in data['fields']:
        assert 0<=x<x+n<=packed.shape[1] and 0<=z<packed.shape[0] and 1<=code<=180
        assert not packed[z,x:x+n].any()
        packed[z,x:x+n] = code
    assert np.array_equal(mask>0,packed>0)
    assert np.array_equal(mask[mask!=255],packed[mask!=255])
    assert len(table)==591 and known==64 and selected>0
    assert select([None]*8+[179,''],'R',2)==179
    assert select([None]*8+[1,''],'R',90)==''
    print('Farms',len(table),'prior',known,'added',selected,'covered 6 m cells',np.count_nonzero(packed))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',type=Path)
    parser.add_argument('--previous',type=Path)
    args = parser.parse_args()
    check(args.path,args.previous)
