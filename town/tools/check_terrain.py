"""Read the playable 3 m lattice, before hand-shaped sites. Report all tiles, not just roads."""
import argparse
import json
from pathlib import Path

import numpy as np

WEST, NORTH = -10368, -8496
NX, NY = 218, 150
COLS, ROWS = NX*48, NY*48


def massgis(cache):
    """Cache 24 GeoTIFFs. Put their pixel centres on the actual game survey."""
    from urllib.parse import urlencode
    from urllib.request import urlopen
    import rasterio

    service = ('https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/'
               'LiDAR/DEM_lidar_2013to2021_32bitFloat/ImageServer/exportImage')
    cache.mkdir(parents=True, exist_ok=True)

    def strip(i, j):
        x, y = WEST+i*5232-3, NORTH+j*5400-3
        bbox = [x/82350-72.515, 42.39-(y+5400)/111090,
                (x+5232)/82350-72.515, 42.39-y/111090]
        path = cache/f'dem{i}{j}.tif'
        if not path.exists():
            params = dict(bbox=','.join(map(str,bbox)), bboxSR=4326, imageSR=4326,
                          size='872,900', format='tiff', pixelType='F32',
                          interpolation='RSP_BilinearInterpolation',
                          adjustAspectRatio='false', f='image')
            with urlopen(service+'?'+urlencode(params), timeout=120) as response:
                path.write_bytes(response.read())
        with rasterio.open(path) as f:
            if (f.crs.to_epsg()!=4326 or f.shape!=(900,872) or
                not np.allclose(f.bounds,bbox,atol=1e-8,rtol=0) or
                f.transform.a<=0 or f.transform.e>=0 or f.transform.b or f.transform.d):
                raise ValueError(f'Misaligned LiDAR strip {path}')
            h = f.read(1,masked=True).filled(np.nan)
            if not np.isfinite(h).all():
                raise ValueError(f'Missing LiDAR data in {path}')
            return h

    return np.block([[strip(i,j) for i in range(6)] for j in range(4)])


def lattice(root):
    index = json.loads((root/'index.bin').read_text())
    if set(index) != {f'{x},{y}' for x in range(-72, 146) for y in range(-59, 91)}:
        raise ValueError("Unexpected streaming footprint")
    h = np.fromfile(root/'survey.bin', '<i2').reshape(3900, 5500)
    base = np.empty((ROWS+1, COLS+1), np.float32)
    base[::2, ::2] = h[134:3735, 72:5305] * .05
    base[1::2, ::2] = (base[:-2:2, ::2]+base[2::2, ::2])*.5
    base[:, 1::2] = (base[:, :-2:2]+base[:, 2::2])*.5
    delta = np.zeros(base.shape, np.int16)
    keys = set()
    with (root/'grading.bin').open('rb') as f:
        while head := f.read(4):
            key = int.from_bytes(head, 'little')
            if len(head) != 4 or key in keys or key >= 163*256:
                raise ValueError("Bad grading page")
            keys.add(key)
            x, y = key%256*48-144, key//256*48-268
            page = np.frombuffer(f.read(4608), '<i2').reshape(48,48)
            x0, y0 = max(0,x), max(0,y)
            if x+48 > x0 and y+48 > y0:
                view = delta[y0:y+48, x0:x+48]
                view[:] = page[y0-y:y0-y+len(view), x0-x:x0-x+view.shape[1]]
    return base, delta


def bridges(root, base, delta):
    # Overpasses replaces selected grades after rural.json loads, including
    # some vertices outside the bridge footprint. Model those fixed anchors
    # first and require every rural edit to be disjoint. As in WorldData.Survey,
    # interpolate raw 5 cm units, then subtract the game's 95 m local datum.
    rows = json.loads((root/'overpasses.bin').read_text())['vertices']
    key,mm = np.reshape(rows,(-1,2)).T
    x,y = key%11000-144,key//11000-268
    keep = (x>=0)&(x<=COLS)&(y>=0)&(y<=ROWS)
    x,y = x[keep],y[keep]
    survey = np.rint(base[y,x]*80)*np.float32(.0125)-95
    fixed = np.rint(mm[keep].astype(np.float32)-survey*1000)
    if not np.all((fixed>=-32768)&(fixed<=32767)):
        raise ValueError("Bridge grade outside the game range")
    delta[y,x] = fixed
    return y,x


def steps(h):
    # Cardinal edges only. Include both outside borders.
    result = np.empty((h.shape[0]-1,h.shape[1]-1),dtype=h.dtype)
    for start in range(0,len(result),240):
        row = result[start:start+240]
        block = h[start:start+len(row)+1]
        dx = np.abs(np.diff(block[:-1],axis=1))
        dy = np.abs(np.diff(block,axis=0))
        np.maximum(dx,dy[:,:-1],out=row)
        row[:,-1] = np.maximum(row[:,-1],dy[:,-1])
    result[-1] = np.maximum(result[-1],abs(np.diff(h[-1])))
    return result


def diagonal_max(h):
    # Report the NE-SW triangle edges separately, in metres over 3√2 m.
    values = []
    for start in range(0,ROWS,48):
        block = h[start:start+49]
        rises = abs(block[1:,:-1]-block[:-1,1:])
        values.append(rises.reshape(48,NX,48).max(axis=(0,2)))
    return np.array(values)


def tile_max(a):
    return a.reshape(NY,48,NX,48).max(axis=(1,3))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path, help='Assets/StreamingAssets/Amherst')
    p.add_argument('--rural', type=Path, help='use a separate rural.json without changing the release pin')
    p.add_argument('--csv', type=Path, required=True)
    p.add_argument('--dem', type=Path, help='aligned MassGIS 6 m .npy in metres')
    p.add_argument('--download-dem', type=Path, metavar='CACHE',
                   help='fetch missing MassGIS GeoTIFFs here and write --dem')
    args = p.parse_args()
    if args.download_dem:
        if not args.dem or args.dem.suffix != '.npy':
            p.error('--download-dem requires --dem FILE.npy')
        np.save(args.dem, massgis(args.download_dem))
    base, grade = lattice(args.root)
    anchors = bridges(args.root,base,grade)
    before = base + grade.astype(np.float32)*.001
    data = json.loads((args.rural or args.root/'rural.json').read_text())
    fixed = set(zip(*anchors))
    for x,y,mm in data['adjustments']:
        if ((y-NORTH)//3,(x-WEST)//3) in fixed:
            continue
        grade[(y-NORTH)//3, (x-WEST)//3] += mm
    # The player adds integer millimetres before converting to metres.
    after = base + grade.astype(np.float32)*.001
    old, new = steps(before), steps(after)
    print('3m cells with >=2m rise, before and after:', (old>=2).sum(), (new>=2).sum())
    print('New >=2m cells:', ((old<2)&(new>=2)).sum())
    rows, cols = np.indices((NY,NX))
    fields = [cols-72, rows-59, tile_max(old), tile_max(new),
              tile_max(abs(after-before)[:-1,:-1])]
    header = 'x,y,max_step_before_m,max_step_after_m,max_change_m'
    if args.dem:
        dem = np.load(args.dem)
        if dem.shape != (ROWS//2,COLS//2) or not np.isfinite(dem).all():
            raise ValueError('Need one finite DEM reading per survey point')
        diff = abs(dem-base[:-1:2,:-1:2])
        fields.append(np.median(diff.reshape(NY,24,NX,24),axis=(1,3)))
        header += ',median_abs_survey_minus_dem_m'
        print('MassGIS absolute difference median, p95:',np.percentile(diff,[50,95]))
    # Flag steep transitions on low relief separately from natural hills.
    # The base may be gentle but a bridge or embankment can be intentional.
    fields.extend([diagonal_max(before),diagonal_max(after)])
    header += ',max_diagonal_before_m,max_diagonal_after_m'
    gentle = steps(base)<.9
    for label,rises in [('before',old),('after',new)]:
        count = (gentle & (rises>=2)).reshape(NY,48,NX,48).sum(axis=(1,3))
        fields.append(count)
        header += ',gentle_ground_2m_'+label
        print('Gentle-ground cells with >=2m rise',label,int(count.sum()))
    np.savetxt(args.csv,np.column_stack([a.ravel() for a in fields]),delimiter=',',
               header=header,comments='',fmt=['%d','%d']+['%.4f']*(len(fields)-4)+['%d','%d'])


if __name__ == '__main__':
    main()
