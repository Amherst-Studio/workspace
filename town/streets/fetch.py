"""Public records -> data/*.json.gz, in game map metres (x east, y SOUTH). Run once; the results are in the repository.
   cd town/geo; uv run --no-project --with numpy --with shapely --with pyproj --with pyogrio --with pillow python ../streets/fetch.py <cache folder>
Never asked for: owners, addresses, sales, mailing fields. Street names come with the road lines of the game.
 survey   Town of Amherst landbase 2009, (c) Town of Amherst, University of Massachusetts Amherst and Infotech Enterprises Ltd., CC BY 4.0
 roads    MassDOT road inventory: sidewalk width on each side, curb, surface, both towns
 lots     MassGIS property tax parcels: outlines only
 osm      sidewalk lines and tags, driveways, (c) OpenStreetMap contributors, ODbL 1.0
 ground   USGS 3DEP elevation, 5 m"""
import gzip, json, os, sys, urllib.parse, urllib.request, warnings, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, shapely
D = os.path.dirname(os.path.abspath(__file__)); warnings.filterwarnings('ignore')
BOX = (-72.620, 42.285, -72.460, 42.440)
def to_map(lon, lat): return (np.asarray(lon) + 72.515) * 82350, (42.39 - np.asarray(lat)) * 111090
def conv(a): return np.column_stack(to_map(a[:, 0], a[:, 1]))
def get(url, q=None, to=None):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, urllib.parse.urlencode(q).encode() if q else None, {'User-Agent': 'map-extract/1'}), timeout=110) as r: b = r.read()
            if to: open(to, 'wb').write(b)
            return b
        except Exception as e: err = e
    raise err
def write(name, v):
    with gzip.GzipFile(f'{D}/data/{name}.json.gz', 'wb', 9, mtime=0) as f: f.write(json.dumps(v, separators=(',', ':')).encode())
    print(name, os.path.getsize(f'{D}/data/{name}.json.gz') // 1024, 'KB')
flat = lambda c: [round(float(v), 2) for p in c for v in p[:2]]
def survey(C):
    import pyogrio, pyproj
    f = C + '/basemap.lpk'; g = C + '/TOA.gdb'
    if not os.path.exists(f): get('https://www.arcgis.com/sharing/rest/content/items/8ac63f8b93674729b2c7c0a3bb53ac39/data', to=f)
    if not os.path.exists(g):
        os.makedirs(g)
        for n in (z := zipfile.ZipFile(f)).namelist():
            if '.gdb' in n: open(g + '/' + n.replace('\\', '/').split('/')[-1], 'wb').write(z.read(n))
    p = pyproj.Transformer.from_crs(2249, 4326, always_xy=True); t = lambda a: conv(np.column_stack(p.transform(a[:, 0], a[:, 1]))); out = {}
    def layer(n):
        _, _, geo, c = pyogrio.raw.read(g, layer=n, columns=['TYPE'], force_2d=True); return shapely.transform(shapely.from_wkb(geo), t), c[0]
    for n, key, tol in (('ROAD', 'road', .04), ('DRIVEWAY', 'drive', .05), ('SWALK', 'walk', .05), ('PARKING', 'parking', .1), ('HYDRO', 'water', .3)):
        G, K = layer('TOA09_' + n); out[key] = [[str(k), flat(q.exterior.coords[:-1]), [flat(r.coords[:-1]) for r in q.interiors if n in ('ROAD', 'PARKING')]] for h, k in zip(G, K) for q in shapely.get_parts(shapely.simplify(h, tol)) if q.area > .5]
    for n, key, keep in (('SWALK_CL', 'walkline', None), ('FENCE', 'fence', None), ('WALL', 'wall', None), ('HYDRO_LINES', 'stream', ('STREAM', 'RIVER'))):
        G, K = layer('TOA09_' + n); out[key] = [[str(k), flat(q.coords)] for h, k in zip(G, K) if not keep or k in keep for q in shapely.get_parts(shapely.simplify(h, .06)) if q.length > .6]
    G, _ = layer('TOA09_TREE'); out['tree'] = flat([(q.x, q.y) for q in G]); G, K = layer('TOA09_PAVE_MARK'); out['bayline'] = [flat(q.coords) for h, k in zip(G, K) if k == 'PARKING' for q in shapely.get_parts(shapely.simplify(h, .1)) if q.length > 1.5]
    write('survey', out)
def roads(C):
    u = 'https://gis.massdot.state.ma.us/arcgis/rest/services/Roads/RoadInventory/MapServer/0/query'; F = []
    for o in range(0, 6000, 1000): F += json.loads(get(u, dict(where='City IN (8,117)', outFields='St_Name,F_F_Class,Surface_Tp,Surface_Wd,Curb,Lt_Sidewlk,Rt_Sidewlk,Speed_Lim', outSR=4326, orderByFields='OBJECTID', resultOffset=o, resultRecordCount=1000, f='geojson')))['features']
    out = []
    for f in F:
        if not f['geometry']: continue
        q = f['properties']; c = f['geometry']; L = [c['coordinates']] if c['type'] == 'LineString' else c['coordinates']
        for l in L: out.append([q['F_F_Class'], q['Surface_Tp'], q['Surface_Wd'], q['Curb'], q['Lt_Sidewlk'], q['Rt_Sidewlk'], q['Speed_Lim'], flat(conv(np.array(l)[:, :2]))])
    write('massdot', out)
def lots(C):
    u = 'https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query'
    I = [i for t in (8, 117) for i in sorted(json.loads(get(u, dict(where=f'TOWN_ID={t}', returnIdsOnly='true', f='json')))['objectIds'])]; P = [I[i:i + 500] for i in range(0, len(I), 500)]
    one = lambda p: json.loads(get(u, dict(objectIds=','.join(map(str, p)), outFields='TOWN_ID', outSR=4326, geometryPrecision=7, f='geojson')))['features']; out = []
    with ThreadPoolExecutor(6) as X:
        for fs in X.map(one, P):
            for f in fs:
                if f['geometry']:
                    for q in shapely.get_parts(shapely.simplify(shapely.transform(shapely.make_valid(shapely.from_geojson(json.dumps(f['geometry']))), conv), .1)):
                        if q.geom_type == 'Polygon' and q.area > 60: out.append([f['properties']['TOWN_ID'], flat(q.exterior.coords[:-1])])
    write('lots', out)
def osm(C):
    f = C + '/osm_hw.json'; b = BOX
    if not os.path.exists(f): get('https://overpass.kumi.systems/api/interpreter', dict(data=f'[out:json][timeout:90];way["highway"]({b[1]},{b[0]},{b[3]},{b[2]});out tags geom;'), f)
    out = []
    for e in json.load(open(f))['elements']:
        t = e['tags']; k = {a: v for a, v in t.items() if a.startswith('sidewalk')}
        if t.get('footway') == 'sidewalk' or t.get('service') == 'driveway' or k:
            x, y = to_map([q['lon'] for q in e['geometry']], [q['lat'] for q in e['geometry']]); out.append(['walk' if t.get('footway') == 'sidewalk' else 'drive' if t.get('service') == 'driveway' else 'tag', t.get('surface'), k, flat(zip(x, y))])
    write('osm', out)
def ground(C):
    from PIL import Image
    x = np.arange(-8700, 4500, 5.); y = np.arange(-5600, 11700, 5.); lon = x / 82350 - 72.515; lat = 42.39 - y / 111090; Z = np.full((len(y), len(x)), np.nan, np.float32); n = 1100; jobs = [(i, j) for i in range(0, len(y), n) for j in range(0, len(x), n)]
    def one(a):
        i, j = a; r, c = min(n, len(y) - i), min(n, len(x) - j); f = f'{C}/g_{i}_{j}.tif'; hx, hy = 2.5 / 82350, 2.5 / 111090
        if not os.path.exists(f): get('https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage', dict(bbox=f'{lon[j] - hx},{lat[i + r - 1] - hy},{lon[j + c - 1] + hx},{lat[i] + hy}', bboxSR=4326, size=f'{c},{r}', imageSR=4326, format='tiff', pixelType='F32', interpolation='RSP_BilinearInterpolation', f='image'), f)
        Z[i:i + r, j:j + c] = np.asarray(Image.open(f), np.float32)[:r, :c]
    with ThreadPoolExecutor(4) as X: list(X.map(one, jobs))
    print('ground', np.nanmin(Z), np.nanmax(Z), np.isnan(Z).sum()); q = np.rint(np.nan_to_num(Z, nan=0) * 20).astype(np.int32); d = np.diff(np.diff(q, axis=1, prepend=0), axis=0, prepend=0).astype(np.int16)
    np.savez_compressed(D + '/data/ground.npz', d=d, x0=x[0], y0=y[0], step=5., unit=.05); print('ground', os.path.getsize(D + '/data/ground.npz') // 1024, 'KB')
if __name__ == '__main__':
    C = sys.argv[1]; os.makedirs(C, exist_ok=True); os.makedirs(D + '/data', exist_ok=True); todo = sys.argv[2:] or ['survey', 'roads', 'lots', 'osm', 'ground']
    for t in todo: globals()[t](C)
