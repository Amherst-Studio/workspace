"""Shared: records, projections, EPT tile index. Public USGS lidar only."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../geo/lib'));import places
import json, os, math, time, threading, http.client
from urllib.parse import urlsplit
import numpy as np
from pyproj import Transformer
G = places.GEO
W = G + '/out/tmp/lidar'
EXT = places.LIDAR
PROJECT = 'USGS_LPC_MA_ME_MA_QL1_UTM18_L1_2015_LAS_2018'
HOST = 'https://usgs-lidar-public.s3.amazonaws.com/' + PROJECT + '/'
TO3857 = Transformer.from_crs(4326, 3857, always_xy=True)
FROM3857 = Transformer.from_crs(3857, 4326, always_xy=True)
PAD = 7.0

def records():
    B = json.load(open(G + '/records/buildings.json'))
    return [b for b in B if not b['protected'] and b['kind'] in ('house', 'large') and b['area'] >= 40]

def too_new(b):
    return (b.get('year') or 0) >= 2015

def bbox3857(b):
    ox, oy = b['origin']
    P = np.array(b['ring'])
    x0, x1 = ox + P[:, 0].min() - PAD, ox + P[:, 0].max() + PAD
    s0, s1 = oy - P[:, 1].max() - PAD, oy - P[:, 1].min() + PAD
    X0, Y0 = TO3857.transform(x0 / 82350 - 72.515, 42.39 - s1 / 111090)
    X1, Y1 = TO3857.transform(x1 / 82350 - 72.515, 42.39 - s0 / 111090)
    return X0, Y0, X1, Y1

def fetch(name, dest=None):
    dest = dest or f'{EXT}/{PROJECT}/{name}'
    if os.path.exists(dest):
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    u = urlsplit(HOST + name)
    for k in range(4):
        try:
            c = getattr(_tl, 'c', None)
            if c is None:
                c = _tl.c = http.client.HTTPSConnection(u.netloc, timeout=40)
            c.request('GET', u.path, headers={'User-Agent': 'python-client'})
            r = c.getresponse()
            data = r.read()
            if r.status != 200:
                raise IOError(f'{r.status} {name}')
            open(dest + '.part', 'wb').write(data)
            os.replace(dest + '.part', dest)
            return dest
        except Exception:
            _tl.c = None
            if k == 3:
                raise
            time.sleep(1 + k)

_tl = threading.local()

def ept():
    return json.load(open(fetch('ept.json')))

def node_box(e, k):
    x0, y0, z0, x1, y1, z1 = e['bounds']
    level, ix, iy, iz = map(int, k.split('-'))
    w = (x1 - x0) / 2 ** level
    return x0 + ix * w, y0 + iy * w, z0 + iz * w, w
