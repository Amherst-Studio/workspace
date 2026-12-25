"""The model decides where the wheels are: wheelbase, track and wheel radius of "physics" against "shape", at most 3 cm apart.
python3 test_shape.py [specs.json]   (without a file: ../specs.json; the models may still be on a branch of their own, then name theirs)"""
import json,sys,os
own=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','specs.json');P=json.load(open(own))['vehicles'];M=json.load(open(sys.argv[1] if len(sys.argv)>1 else own))['vehicles'];bad=seen=0;MOST=.03
def model(s):
    """front and rear axle: along, half the track, radius. From the wheels themselves where the model names them"""
    w={k:p['pivot'] for k,p in s.get('parts',{}).items() if k.startswith('wheel_')};f=[p for k,p in w.items() if k[6]=='f'];r=[p for k,p in w.items() if k[6]=='r'];R=s['wheel_radius'],s.get('wheel_radius_front',s['wheel_radius'])
    if not f or not r:return s['wheelbase']/2,-s['wheelbase']/2,s['track']/2,s['track']/2,R[1],R[0]
    return f[0][1],r[0][1],max(p[0] for p in f),max(p[0] for p in r),R[1],R[0]
def physics(p):
    if 'sockets' in p:S=p['sockets'];return S[0][2],S[2][2],max(abs(S[0][0]),abs(S[1][0])),max(abs(S[2][0]),abs(S[3][0])),*p['radius']
    return p['wheelbase']/2,-p['wheelbase']/2,0.,0.,*p['radius']
for n in sorted(set(P)|set(M)):
    p=P.get(n,{}).get('physics');s=M.get(n,{}).get('shape')
    if not s:continue
    seen+=1
    if not p:print(f'{n}: has a model but no physics');bad+=1;continue
    a,b=model(s),physics(p);D=dict(wheelbase=(b[0]-b[1])-(a[0]-a[1]),front_axle=b[0]-a[0],rear_axle=b[1]-a[1],front_track=2*(b[2]-a[2]),rear_track=2*(b[3]-a[3]),front_radius=b[4]-a[4],rear_radius=b[5]-a[5]);far={k:v for k,v in D.items() if abs(v)>MOST};bad+=bool(far)
    print(f"{n:14}most {max(map(abs,D.values()))*100:.1f} cm apart  {'ok' if not far else 'NO: '+', '.join(f'{k} {v*100:+.1f} cm' for k,v in far.items())}")
print(f"{seen} compared; no model: {', '.join(n for n in P if not M.get(n,{}).get('shape')) or 'none'}");print('all ok' if seen and not bad else 'nothing to compare: no vehicle has a shape in this file' if not seen else f'{bad} not ok');sys.exit(bad>0)
