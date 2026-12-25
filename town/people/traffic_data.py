"""python3 traffic_data.py: the streets, signs and signals around each area for the shared test scenes: test/scene-<area>.bin.
From src/map.json (road lines) and src/road-survey.json (OpenStreetMap, ODbL). The first 5506 lines of the map are the survey's ways, in order."""
import json,re,struct
import numpy as np
from ground import HERE,Ground,AREAS
from sim import Yard
T=HERE.rsplit('/',2)[0]
def main():
    R=json.load(open(T+'/src/map.json'))['roads'];S=json.load(open(T+'/src/road-survey.json'));tags=S['tags'];W=S['wayIds'];SIDE=700
    for a in AREAS:
        g=Ground(a);b=bytearray(b'P13S');n=0;body=bytearray();names={};ways=[]
        for k,w in enumerate(W):
            nm,ty,xy=R[k];p=np.reshape(xy,(-1,2))
            if not ((p[:,0]>g.x0-SIDE)&(p[:,0]<g.x1+SIDE)&(p[:,1]>g.y0-SIDE)&(p[:,1]<g.y1+SIDE)).any():continue
            t=tags.get(str(w)) or {};one=t.get('oneway');d=1 if one in('yes','1','true') or t.get('junction') in('roundabout','circular') else -1 if one=='-1' else 0
            m=re.match(r'(\d+)',t.get('maxspeed',''));mph=int(m[1]) if m else 0;l=re.match(r'(\d+)',t.get('lanes',''));lanes=int(l[1]) if l else 0;hw=t.get('highway','')
            body+=struct.pack('<iiibbbbi',k,names.setdefault(nm,len(names)) if nm else -1,ty,d,lanes,t.get('junction') is not None,hw=='service',mph);body+=struct.pack('<i',len(p))+p.astype('<f4').tobytes();n+=1;ways.append(k)
        b+=struct.pack('<i',n)+body;P=[]
        for i,x,y,t in S['points']:
            h=t.get('highway');c=dict(traffic_signals=0,stop=1,give_way=2,crossing=3).get(h)
            if c is None or not (g.x0-SIDE<x<g.x1+SIDE and g.y0-SIDE<y<g.y1+SIDE):continue
            d=t.get('direction',t.get('traffic_signals:direction',''));e=dict(forward=1,backward=-1).get(d,0);marks=t.get('crossing:markings');q=0
            if c==1:q=1 if t.get('stop')=='all' else 0
            if c==3:q=(1 if marks not in(None,'no') or t.get('crossing')=='marked' else 0)|(2 if t.get('crossing')=='traffic_signals' else 0)
            P.append(struct.pack('<iffii',c,x,y,e,q))
        b+=struct.pack('<i',len(P))+b''.join(P);y=Yard(a);b+=struct.pack('<i',len(y.posts))+np.array(y.posts,'<f4').tobytes();z=y.t.zebra;b+=struct.pack('<i',len(z))+z.reshape(-1,4).astype('<f4').tobytes()
        open(f'{HERE}/test/scene-{a}.bin','wb').write(b);print(a,n,'ways',len(P),'signs',len(y.posts),'posts',len(b),'bytes')
main()
