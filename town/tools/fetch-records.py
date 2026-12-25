# Building facts only. Owner, sale and mailing fields are never requested.
import json,sys,urllib.request,urllib.parse,concurrent.futures as cf,os
B='https://services1.arcgis.com/hGdibHYSPO59RG1h/ArcGIS/rest/services/'
out=sys.argv[1]
KEEP='LOC_ID,TOWN_ID,PROP_ID,USE_CODE,USE_DESC,SITE_ADDR,YEAR_BUILT,BLD_AREA,RES_AREA,UNITS,STYLE,NUM_ROOMS,STORIES,LOT_SIZE,FY'
def post(url,q):
    for k in range(3):
        try:
            with urllib.request.urlopen(url,urllib.parse.urlencode(q).encode(),timeout=50) as r:d=json.load(r)
            if 'error' in d:raise RuntimeError(d['error'])
            return d
        except Exception as e:
            err=e
    raise err
def grab(job):
    layer,where,fields,name=job
    u=B+layer+'/FeatureServer/0/query'
    ids=sorted(post(u,dict(where=where,returnIdsOnly='true',f='json'))['objectIds'] or [])
    parts=[ids[i:i+500] for i in range(0,len(ids),500)]
    def one(p):return post(u,dict(objectIds=','.join(map(str,p)),outFields=fields,outSR=4326,geometryPrecision=7,f='geojson'))['features']
    with cf.ThreadPoolExecutor(4) as ex:fs=[f for x in ex.map(one,parts) for f in x]
    json.dump({'type':'FeatureCollection','features':fs},open(os.path.join(out,name),'w'))
    return name,len(ids),len(fs)
jobs=[('Massachusetts_Property_Tax_Parcels',f'TOWN_ID={t}',KEEP,f'parcels-{n}.geojson') for t,n in((8,'amherst'),(117,'hadley'))]
jobs+=[('Building_Structures',f'TOWN_ID={t}','STRUCT_ID,SOURCEDATE,AREA_SQ_FT,TOWN_ID,LOCAL_ID',f'structures-{n}.geojson') for t,n in((8,'amherst'),(117,'hadley'))]
with cf.ThreadPoolExecutor(2) as ex:
    fut={ex.submit(grab,j):j for j in jobs}
    for f in cf.as_completed(fut):
        try:print(*f.result(),flush=True)
        except Exception as e:print('FAILED',fut[f][3],e,flush=True)
