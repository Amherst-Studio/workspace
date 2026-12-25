"""run.sh py check.py : measures the built motorcycle (out/motorcycle.npz, .bin and the pieces) and prints OK or FAIL per line. Changes nothing."""
import numpy as np,json,os,pickle,struct
H=os.path.dirname(os.path.abspath(__file__))+'/out/';z=np.load(H+'motorcycle.npz',allow_pickle=False);M=json.loads(str(z['meta']));K=pickle.load(open(H+'.pieces.pkl','rb'));PT={p['name']:p for p in M['parts']};N=M['part_names'];bad=0
def say(ok,t):
    global bad;bad+=not ok;print('OK  ' if ok else 'FAIL',t)
def rot(ax,deg):
    a=np.array(ax,float);a/=np.linalg.norm(a);t=np.radians(deg);k=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*k+(1-np.cos(t))*k@k
print('-- triangles');
for l,want in enumerate((30000,4000,400)):n=len(z[f'pos{l}'])//3;say(n<=want*1.1,f'level {l}: {n} triangles, asked about {want} ({(n/want-1)*100:+.0f} %)')
print('-- normals and surface')
for l in range(3):
    P=z[f'pos{l}'].reshape(-1,3,3).astype(float);Q=z[f'nrm{l}'].reshape(-1,3,3).astype(float);f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(f,axis=1);u=f/np.maximum(A,1e-15)[:,None];d=np.einsum('ijk,ik->ij',Q,u)
    say(np.isfinite(P).all() and np.isfinite(Q).all() and np.abs(np.linalg.norm(Q,axis=2)-1).max()<1e-3,f'level {l}: all normals are finite and of length 1');big=A>2e-9;w=(d<=0)&big[:,None];say(w.sum()==0,f'level {l}: corner normals against their own face: {w.sum()} of {d.size}; {(~big).sum()} slivers under a thousandth of a square millimetre are not counted')
    op=nc=inv=ns=0;who={}
    for p in K[l]:
        _,ix=np.unique(np.round(p['V'],6),axis=0,return_inverse=True);F=ix.reshape(-1)[p['F']];E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);_,c=np.unique(np.sort(E,1),axis=0,return_counts=True)
        if not p['closed']:ns+=1;continue
        nc+=1;q=int((c==1).sum()+(c>2).sum())
        if q:op+=1;who[p['name']]=who.get(p['name'],0)+q
        o=p['V'].mean(0);a,b,e=(p['V'][p['F'][:,i]]-o for i in range(3));inv+=np.einsum('ij,ij->i',a,np.cross(b,e)).sum()<=0
    say(op==0,f'level {l}: closed pieces with open or triple edges: {op} of {nc} {who if who else ""}; {ns} more pieces are open on purpose (seated on another)');say(inv==0,f'level {l}: closed pieces turned inside out: {inv}')
print('-- pivots');P=z['pos0'].astype(float);part=z['part0'];slot=z['slot0'];SN=[s['name'] for s in M['slots']]
for w in M['wheels']:
    v=P[(part==N.index(w['part']))&(slot==SN.index('rubber'))];c=(v.min(0)+v.max(0))/2;e=np.linalg.norm(c-w['axle']);say(e<.0015 and np.allclose(PT[w['part']]['pivot'],w['axle'],atol=1e-4),f"{w['part']}: middle of the tyre is {e*1000:.1f} mm from its axle point")
    r=np.hypot(v[:,1]-c[1],v[:,2]-c[2]).max();say(abs(r-w['radius'])<.002,f"{w['part']}: radius {r*1000:.0f} mm");say(abs(v[:,2].min())<.001,f"{w['part']}: lowest point of the tyre at {v[:,2].min()*1000:+.1f} mm")
f=PT['fork'];a=np.array(f['axis']);p=np.array(f['pivot']);g=p-a*p[2]/a[2];FA=np.array(M['wheels'][0]['axle']);rk=np.degrees(np.arctan2(-a[1],a[2]));say(abs(rk-28)<.1,f'steering axis: rake {rk:.1f} degrees (published 28)');tr=g[1]-FA[1];say(abs(tr-.110)<.002,f'steering axis: trail {tr*1000:.0f} mm (published 110)')
R=rot(a,30);say(abs((R@(FA-p)+p-FA)[2])<.06,f'front axle moves {np.linalg.norm(R@(FA-p)+p-FA)*1000:.0f} mm when the bars turn 30 degrees')
sw=PT['swingarm'];ch=np.linalg.norm(np.array(sw['pivot'])-M['wheels'][1]['axle']);say(.40<ch<.55,f'swinging arm length {ch*1000:.0f} mm')
th=PT['throttle'];v=P[part==N.index('throttle')];q=v-np.array(th['pivot']);ax=np.array(th['axis']);rr=np.linalg.norm(q-np.outer(q@ax,ax),axis=1).max();say(rr<.022,f'throttle grip: farthest point {rr*1000:.0f} mm from its axis')
print('-- side stand');s=PT['sidestand'];v=P[part==N.index('sidestand')];v=(v-s['pivot'])@rot(s['axis'],s['down_deg']).T+s['pivot'];t=np.radians(-M['stand']['lean_deg']);L=np.array([[np.cos(t),0,np.sin(t)],[0,1,0],[-np.sin(t),0,np.cos(t)]]);h=(v@L.T)[:,2].min();say(abs(h)<.006,f"stand down, leaning {M['stand']['lean_deg']} degrees to the left: foot at {h*1000:+.1f} mm above the ground")
ty=[(P[(part==N.index(w['part']))]@L.T)[:,2].min() for w in M['wheels']];say(max(map(abs,ty))<.02,f'both tyres when leaning: {ty[0]*1000:+.1f} and {ty[1]*1000:+.1f} mm (turning about the line between the contacts)')
print('-- size against published figures (2012 model)');lo,hi=P.min(0),P.max(0);mir=slot==SN.index('mirror');bars=P[P[:,2]<1.12]
say(abs(hi[1]-lo[1]-2.25)<.03,f'length {hi[1]-lo[1]:.3f} m, published 2.250');say(abs(hi[0]-lo[0]-.86)<.03,f'width {hi[0]-lo[0]:.3f} m, published 0.860 (0.740 and 0.840 elsewhere)')
w=PT['wheel_front']['pivot'][1]-PT['wheel_rear']['pivot'][1];say(abs(w-1.493)<.003,f'wheelbase {w:.3f} m, published 1.493 (1.500 elsewhere)')
nm=P[~mir];mz=[p for p in K[0] if p['part']=='fork' and not p['name'].startswith('mirror')];h=max(p['V'][:,2].max() for p in mz);say(abs(h-1.105)<.04,f'height without mirrors {h:.3f} m, published 1.105; with mirrors {hi[2]:.3f}')
st=[p for p in K[0] if p['name']=='seat'][0]['V'];y=st[:,1];h=st[(y<-.36)&(y>-.50),2].max();say(abs(h-.775)<.01,f'seat height at its lowest dip {h:.3f} m, published 0.775')
print('-- binary');b=open(H+'motorcycle.bin','rb').read();J=json.load(open(H+'motorcycle.json'));say(struct.unpack('<4sIII',b[:16])==(b'ACAR',1,3,48) and len(b)==J['bytes'],'header and length')
for l,o in enumerate(J['lods']):
    V=np.frombuffer(b,'<f4',o['vertexCount']*12,o['vertexOffset']).reshape(-1,12);I=np.frombuffer(b,'<u4',o['indexCount'],o['indexOffset']);T=0;hi_=-9*np.ones(3);lo_=9*np.ones(3)
    for s in o['submeshes']:
        i=I[s['indexStart']:s['indexStart']+s['indexCount']];T+=(i.min()<s['vertexStart'])or(i.max()>=s['vertexStart']+s['vertexCount']);x=V[i,:3]+PT[s['part']]['pivot'];hi_=np.maximum(hi_,x.max(0));lo_=np.minimum(lo_,x.min(0))
    q=z[f'pos{l}'];say(T==0 and np.abs(hi_-q.max(0)).max()<1e-4 and np.abs(lo_-q.min(0)).max()<1e-4,f'level {l}: read back, {o["triangles"]} triangles, same outer size as the npz')
print(f'{bad} lines failed')
