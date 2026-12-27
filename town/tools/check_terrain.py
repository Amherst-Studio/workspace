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


def steps(h):
    # Both outside borders included. Every other edge belongs to one cell.
    dx = np.abs(np.diff(h, axis=1))
    dy = np.abs(np.diff(h, axis=0))
    dx[-2] = np.maximum(dx[-2], dx[-1])
    dy[:, -2] = np.maximum(dy[:, -2], dy[:, -1])
    return np.maximum(dx[:-1], dy[:, :-1])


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
    before = base + grade.astype(np.float32)*.001
    after = before.copy()
    data = json.loads((args.rural or args.root/'rural.json').read_text())
    for x,y,mm in data['adjustments']:
        after[(y-NORTH)//3, (x-WEST)//3] += mm*.001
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
    np.savetxt(args.csv,np.column_stack([a.ravel() for a in fields]),delimiter=',',
               header=header,comments='',fmt=['%d','%d']+['%.4f']*(len(fields)-2))


if __name__ == '__main__':
    main()
