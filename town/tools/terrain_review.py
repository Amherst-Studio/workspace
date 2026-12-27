"""Check the surveyed road cuts and soften verified non-structural edges."""
import csv
from pathlib import Path

import numpy as np

from check_terrain import WEST, NORTH, COLS, ROWS

REPORT = Path(__file__).with_suffix('.csv')
NEIGHBOURS = ((0,-1),(0,1),(-1,0),(1,0),(-1,1),(1,-1))


def sites():
    """Game grid indices at both ends of the previously flagged cardinal edges."""
    with REPORT.open() as f:
        rows = list(csv.DictReader(f))
    def pair(a,b):
        return np.array([[int(r[a]),int(r[b])] for r in rows])
    x,z = pair('x','end_x'),pair('z','end_z')
    if ([int(r['id']) for r in rows]!=list(range(1,1228))
            or len(set(zip(x[:,0],z[:,0])))!=len(rows)
            or any(r[k] not in set('BPCSDR') for r in rows for k in ('start_guard','end_guard'))
            or np.any((x<=WEST)|(x>=WEST+3*COLS)|(z<=NORTH)|(z>=NORTH+3*ROWS))
            or np.any(np.diff(x)<0) or np.any(np.diff(z)<0)
            or np.any((x-WEST)%3) or np.any((z-NORTH)%3)
            or np.any(abs(np.diff(x))+abs(np.diff(z))!=3)):
        raise ValueError('Invalid terrain review edge')
    return rows,(z-NORTH)//3,(x-WEST)//3


def candidates(base):
    # A point near a sharp cut may be several metres from its former
    # northwest 6 m comparison sample. Use registered 1 m DEM values here.
    rows,j,i = sites()
    def values(key):
        return np.array([[int(r[p+key]) for p in ('start_','end_')] for r in rows])*.001
    dem = values('dem_mm')
    median = values('median_mm')
    allow = np.array([[r[p+'guard'] in ('D','R') for p in ('start_','end_')] for r in rows])
    # Both a point and its 5x5 m neighbourhood must support gentle ground.
    allow &= (abs(dem-base[j,i])<.8)&(abs(median-base[j,i])<.8)
    allow &= (abs(np.diff(dem))<.9)&(abs(np.diff(median))<.9)
    return np.unique(np.column_stack((j[allow],i[allow])),axis=0).T


def refine(base,grade,h,anchors,edits,blocked):
    import shapely as sh

    j,i = candidates(base)
    fixed = set(zip(*anchors))
    x,z = WEST+3*i,NORTH+3*j
    valid = ~blocked(sh.points(x,z))
    valid &= np.array([p not in fixed for p in zip(j,i)])
    valid &= ~(((x>-2200)&(x<800)&(z>-3400)&(z<2000))|((x>12800)&(z>9000)))
    j,i = j[valid],i[valid]
    changes = {(x,z):mm for x,z,mm in edits}
    # Recompute from the integer stream so the bounds match the player.
    def height(a,b):
        return base[a,b]+np.float32(grade[a,b]+changes.get((WEST+3*b,NORTH+3*a),0)) * np.float32(.001)
    for _ in range(6):
        moved = False
        for a,b in zip(j,i):
            if max(abs(h[a,b]-h[a+u,b+v]) for u,v in NEIGHBOURS[:4])<1.5:
                continue
            near = np.array([height(a+u,b+v) for u,v in NEIGHBOURS],dtype=float)
            center = float(height(a,b))
            # Aim for the midpoint of the highest and lowest cardinal neighbours.
            # Bound the step with all six mesh edges, including both diagonals.
            limits = np.maximum(1.49,abs(near-center))
            target = (near[:4].min()+near[:4].max())*.5
            target = np.clip(target,(near-limits).max(),(near+limits).min())
            key = (int(WEST+3*b),int(NORTH+3*a))
            old = changes.get(key,0)
            new = int(np.clip(old+int((target-center)*1000),-750,750))
            if abs(new)>=25 and abs(new-old)>=2:
                changes[key] = new
                h[a,b] = height(a,b)
                moved = True
        if not moved:
            break
    return [[x,z,d] for (x,z),d in sorted(changes.items(),key=lambda item:item[0][::-1])]


def verify(cache):
    """Replay the public 1 m comparison independently of the Unity checkout."""
    from collections import defaultdict
    from urllib.parse import urlencode
    from urllib.request import urlopen
    import rasterio

    service = ('https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/'
               'LiDAR/DEM_lidar_2013to2021_32bitFloat/ImageServer/exportImage')
    cache.mkdir(parents=True,exist_ok=True)
    windows = defaultdict(list)
    rows,_,_ = sites()
    for r in rows:
        windows[int(r['x'])//1000,int(r['z'])//1000].append(r)
    for (i,j),edges in windows.items():
        # Twelve extra samples on each side keep both 5x5 windows inside.
        x,z = i*1000-12.5,j*1000-12.5
        bbox = [x/82350-72.515,42.39-(z+1025)/111090,
                (x+1025)/82350-72.515,42.39-z/111090]
        path = cache/f'{i}_{j}.tif'
        if not path.exists():
            params = dict(bbox=','.join(map(str,bbox)),bboxSR=4326,imageSR=4326,
                          size='1025,1025',format='tiff',pixelType='F32',
                          interpolation='RSP_BilinearInterpolation',
                          adjustAspectRatio='false',f='image')
            with urlopen(service+'?'+urlencode(params),timeout=120) as response:
                path.write_bytes(response.read())
        with rasterio.open(path) as f:
            if (f.crs.to_epsg()!=4326 or f.shape!=(1025,1025) or
                not np.allclose(f.bounds,bbox,atol=1e-8,rtol=0) or
                f.transform.a<=0 or f.transform.e>=0 or f.transform.b or f.transform.d):
                raise ValueError(f'Misaligned LiDAR window {path}')
            data = f.read(1,masked=True).filled(np.nan)
        for r in edges:
            for coord,side in [('', 'start_'),('end_', 'end_')]:
                a,b = int(r[coord+'x'])-1000*i+12,int(r[coord+'z'])-1000*j+12
                patch = data[b-2:b+3,a-2:a+3]
                if not np.isfinite(patch).all() or patch.min()<=0:
                    raise ValueError(f'Invalid LiDAR sample at {r["id"]}')
                for key,val in [('dem_mm',patch[2,2]),('median_mm',np.median(patch))]:
                    if abs(float(val)*1000-int(r[side+key]))>.55:
                        raise ValueError(f'LiDAR mismatch at {r["id"]} {side+key}')
    print(f'Checked {len(rows)} edges against {len(windows)} MassGIS windows')


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=verify.__doc__)
    parser.add_argument('cache',type=Path)
    verify(parser.parse_args().cache)
