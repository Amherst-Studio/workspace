"""Measure repeated cultivation directions inside mapped fields on MassGIS 2025 CIR tiles."""
import argparse
import csv
from functools import lru_cache
from io import BytesIO
import json
import math
from pathlib import Path
import struct
from urllib.request import urlopen
import zlib

import numpy as np
import shapely as sh
from PIL import Image
from scipy.ndimage import gaussian_filter

from rural import ROOT, ROWS_CIR, project
from check_terrain import WEST, NORTH, COLS, ROWS


def pixels(x,z):
    lon,lat = x/82350-72.515,42.39-z/111090
    return ((lon+180)/360*2**25,
            (1-math.asinh(math.tan(math.radians(lat)))/math.pi)*2**24)


def farm_polygons(areas):
    extent = sh.box(WEST,NORTH,WEST+3*COLS,NORTH+3*ROWS)
    for kind,ring in areas:
        if kind=='farm':
            yield sh.Polygon(np.reshape(ring,(-1,2))).buffer(0).intersection(extent)


def cover_at(root,stream):
    index = json.loads((root/'index.bin').read_text())

    @lru_cache(maxsize=64)
    def page(i,j):
        offset,n,*_ = index[f'{i},{j}']
        stream.seek(offset)
        raw = zlib.decompress(stream.read(n))
        start = 4+struct.unpack_from('<i',raw)[0]
        return np.frombuffer(raw,'u1',288*288*4,start).reshape(288,288,4)

    def cover(x,z):
        return tuple(page(int(x//144),int(z//144))[int(z%144*2),int(x%144*2)])
    return cover


CIR = ('https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/'
       'Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17')


def aerial(tiles,i,j,download):
    path = tiles/f'detail-{i}-{j}.jpg'
    if download and not path.exists():
        with urlopen(f'{CIR}/{j}/{i}',timeout=30) as response:
            raw = response.read()
        with Image.open(BytesIO(raw)) as image:
            if image.size!=(256,256) or image.format!='JPEG':
                raise ValueError(f'Unexpected imagery at {i},{j}')
            image.load()
        tiles.mkdir(parents=True,exist_ok=True)
        path.write_bytes(raw)
    return path


def measure(root,tiles,download=False):
    # A ridge in image space has a perpendicular frequency vector.
    # In north-up imagery its spectral angle from +x is also the row
    # bearing clockwise from north. Double angles identify opposing axes.
    freq = np.fft.fftfreq(64)*64
    fx,fy = np.meshgrid(freq,freq)
    band = (np.hypot(fx,fy)>=5)&(np.hypot(fx,fy)<=22)
    directions = np.exp(2j*np.arctan2(fy[band],fx[band]))
    window = np.outer(np.hanning(64),np.hanning(64))
    areas = json.loads((ROOT/'src/map.json').read_text())['areas']
    prior = [(sh.Point(*project(i,j,u,v)),angle) for i,j,u,v,angle in ROWS_CIR]

    @lru_cache(maxsize=64)
    def image(i,j):
        with Image.open(aerial(tiles,i,j,download)) as src:
            assert src.size==(256,256)
            gray = np.asarray(src.convert('L'),float)
        return gray-gaussian_filter(gray,2)

    with (root/'world.bin').open('rb') as f:
        cover = cover_at(root,f)
        for key,p in enumerate(farm_polygons(areas)):
            c = sh.maximum_inscribed_circle(p,tolerance=1)
            x,z = c.coords[0]
            a,b = pixels(x,z)
            sample = [key,round(p.area),int(a//256),int(b//256),int(a%256),int(b%256)]
            image(sample[2],sample[3])
            old = next((angle for point,angle in prior if p.contains(point)),None)
            left,top,right,bottom = p.bounds
            i0,j0 = pixels(left,top)
            i1,j1 = pixels(right,bottom)
            observations = []
            interior = p.buffer(-18)
            sh.prepare(interior)
            for i in range(int(i0//256),int(i1//256)+1):
                for j in range(int(j0//256),int(j1//256)+1):
                    if not p.intersects(sh.box(*project(i,j,0,0),*project(i,j,256,256))):
                        continue
                    detail = image(i,j)
                    v,u = np.mgrid[32:225:32,32:225:32]
                    east = ((i+u/256)/131072*360-180+72.515)*82350
                    south = (42.39-np.degrees(np.arctan(np.sinh(np.pi*(1-2*(j+v/256)/131072)))))*111090
                    for y,t in zip(*np.nonzero(sh.contains_xy(interior,east,south))):
                        if cover(east[y,t],south[y,t])!=(184,162,80,6):
                            continue
                        U,V = int(u[y,t]),int(v[y,t])
                        patch = detail[V-32:V+32,U-32:U+32]
                        if np.std(patch)<1.8:
                            continue
                        power = abs(np.fft.fft2(patch*window)[band])**2
                        vector = (power*directions).sum()/power.sum()
                        if abs(vector)>.51:
                            observations.append(vector/abs(vector))
            vote = np.mean(observations) if observations else 0
            angle = round(np.degrees(np.angle(vote))*.5)%180
            # Keep hand-reviewed earlier bearings. Require agreement across
            # multiple patches, never a single fence, shadow or field edge.
            selected = len(observations)>=6 and abs(vote)>=.95 and old is None
            yield sample+[len(observations),round(abs(vote),4),angle if selected else '',
                          old if old is not None else '']


def select(row,kind,bearing):
    # A centre observation by itself does not establish the direction
    # across the parcel. Reject mixed or conflicting orientations.
    if kind!='R' or bearing=='' or row[8]=='' or row[9]!='':
        return ''
    if abs((int(bearing)-int(row[8])+90)%180-90)>12:
        return ''
    return row[8]


HEADER = 'parcel area_m2 tile_x tile_y pixel_x pixel_y votes agreement proposed prior visual bearing accepted'.split()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','tiles','output'):
        parser.add_argument(key,type=Path)
    parser.add_argument('--review',type=Path,default=Path(__file__).with_name('parcel_fields.csv'))
    parser.add_argument('--download-missing',action='store_true',
                        help='cache missing MassGIS aerial tiles in the tiles directory')
    args = parser.parse_args()
    with args.review.open() as f:
        reviews = list(csv.reader(f))
    if args.review.resolve()==args.output.resolve():
        parser.error('Choose a separate path for the comparison')
    header,*reviews = reviews
    if header!=HEADER:
        parser.error('Unknown parcel review format')
    with args.output.open('w',newline='') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(HEADER)
        for row,review in zip(measure(args.root,args.tiles,args.download_missing),reviews,strict=True):
            if row[:6]!=list(map(int,review[:6])):
                raise ValueError(f'Recheck farm polygon {row[0]}')
            kind,bearing = review[10:12]
            writer.writerow(row+[kind,bearing,select(row,kind,bearing)])
