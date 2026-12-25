"""Public data for the lake -> $LAKE_RAW (default out/raw, not in git).   town/geo/run.sh py ../lake/fetch.py
MassGIS and MassDOT layers through their public services, USGS 3DEP elevation at 1 m, MassWildlife depth contours. No owner, address or assessor layer is opened:
of the land cover only the cover class is kept, of the building outlines only outline, date and id."""
import concurrent.futures as cf, io, json, os, pickle, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, lk
from PIL import Image
S = 'https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/'; A = 'https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/'; E = 'https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?'
BOX = '-72.52,42.44,-72.38,42.53'
LAYERS = dict(bathy=(A + 'MassWildlife_Inland_Bathymetry/MapServer/0', "NAME='Lake Wyola'", 'DEPTH,SHORE'), cover=(A + 'LandCoverLandUse2016/MapServer/0', '1=1', 'COVERNAME,COVERCODE'), build=(S + 'Building_Structures/FeatureServer/0', '1=1', 'STRUCT_ID,SOURCEDATE,AREA_SQ_FT'),
    roads=(S + 'MassDOTRoads_gdb/FeatureServer/0', '1=1', 'STREETNAME,CLASS,F_CLASS,SURFACE_WD,SURFACE_TP,NUM_LANES,SHLDR_RT_W'), hydl=(S + '1_25_000_USGS_MassDEP_Hydrography/FeatureServer/0', '1=1', 'NAME,ARC_CODE'), hydp=(S + '1_25_000_USGS_MassDEP_Hydrography/FeatureServer/1', '1=1', 'NAME,POLY_CODE'),
    wetp=(S + 'DEP_Wetlands/FeatureServer/1', '1=1', 'WETCODE,IT_VALC,IT_VALDESC'), trails=(S + 'DCR_Roads_and_Trails/FeatureServer/5', '1=1', 'TYPE,SURFACE,WIDTH'), parking=(S + 'DCR_Roads_and_Trails/FeatureServer/2', '1=1', 'TYPE,PRKNGSURF,PRKNGCAPAC,PRKNGESIZE'), rest=(S + 'DCR_Roads_and_Trails/FeatureServer/1', '1=1', 'TYPE'))
X0, X1, Y0, Y1 = 5000, 9900, -14600, -6800
def get(u, p=None, raw=False):
    for k in range(4):
        try: r = urllib.request.urlopen(urllib.request.Request(u, urllib.parse.urlencode(p).encode() if p else None, headers={'User-Agent': 'map-data-script'}), timeout=120).read(); return r if raw else json.loads(r)
        except Exception as e: err = e; time.sleep(2)
    raise err
def layer(l, where, fields):
    out = []
    while 1:
        r = get(l + '/query', dict(where=where, geometry=BOX, geometryType='esriGeometryEnvelope', inSR=4326, outSR=4326, spatialRel='esriSpatialRelIntersects', outFields=fields, f='geojson', resultOffset=len(out), resultRecordCount=1000)); out += r['features']
        if not r['features'] or not (r.get('exceededTransferLimit') or r.get('properties', {}).get('exceededTransferLimit')): return out
def tile(a):
    x, y = a; w, h = min(1225, X1 - x), min(1300, Y1 - y); d = get(E + urllib.parse.urlencode(dict(bbox=f'{lk.lon(x)},{lk.lat(y + h)},{lk.lon(x + w)},{lk.lat(y)}', bboxSR=4326, imageSR=4326, size=f'{w},{h}', format='tiff', pixelType='F32', interpolation='RSP_BilinearInterpolation', adjustAspectRatio='false', f='image')), raw=True); return x, y, np.array(Image.open(io.BytesIO(d)))
if __name__ == '__main__':
    os.makedirs(lk.RAW, exist_ok=True)
    for n, a in LAYERS.items():
        if not os.path.exists(f'{lk.RAW}/{n}.pkl'): f = layer(*a); pickle.dump(f, open(f'{lk.RAW}/{n}.pkl', 'wb')); print(n, len(f), flush=True)
    if not os.path.exists(lk.RAW + '/dem.npy'):
        H = np.full((Y1 - Y0, X1 - X0), np.nan, np.float32)
        with cf.ThreadPoolExecutor(4) as p:
            for x, y, a in p.map(tile, [(x, y) for x in range(X0, X1, 1225) for y in range(Y0, Y1, 1300)]): H[y - Y0:y - Y0 + a.shape[0], x - X0:x - X0 + a.shape[1]] = a
        assert not np.isnan(H).any(); np.save(lk.RAW + '/dem.npy', H); print('dem', H.shape, H.min(), H.max())
