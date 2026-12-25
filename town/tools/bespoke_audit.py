import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,os,sys,collections
G=places.GEO
R=json.load(open(G+'/records/buildings.json'))
M={f[:-4] for f in os.listdir(G+'/out/landmarks') if f.endswith('.npz')}
S={'toa-10192','toa-10509','toa-10646'}
print('records',len(R),'keys',list(R[0]))
prot=[r for r in R if r['protected']]
print('protected',len(prot)); print(collections.Counter(r['protected'] for r in prot).most_common())
hit=[r for r in R if r['protected'] and (r['id'] in M or r['id'] in S)]
print('\nPROTECTED BUT REPLACED',len(hit), collections.Counter(r['protected'] for r in hit).most_common())
for r in hit: print(r['id'],'SCHOOL-RULE' if r['id'] in S and r['id'] not in M else 'one-off',r.get('name') or r.get('address') and '-', [round(q) for q in r['origin']],'|',r['protected'],'| game',str(r.get('game'))[:90])
un=[r for r in R if not r['protected'] and r['id'] in M]
print('\nunprotected with a one-off model',len(un))
for r in un: print(r['id'],r.get('name'),[round(q) for q in r['origin']],'game',str(r.get('game'))[:70])
