"""run.sh py check.py : tests out/boat.* and out/dock.*; prints OK or FAIL for every line."""
from build import *
import collections
bad=0
def say(ok,t):
    global bad;bad+=not ok;print('OK  ' if ok else 'FAIL',t)
def edges(F):
    c=collections.Counter()
    for a,b,d in F:
        for e in((a,b),(b,d),(d,a)):c[e]+=1
    return sum(1 for (a,b),n in c.items() if c.get((b,a),0)!=n)
def weld(V,F):
    _,i=np.unique(np.round(V*2e4).astype(np.int64),axis=0,return_inverse=True);F=i.reshape(-1)[F];return F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
def vol(V,F):V=V-V.mean(0);a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];return float((a*np.cross(b,c)).sum()/6)
for nm,want in(('boat',(15000,2500,300)),('dock',None)):
    z=np.load(f'{OUT}/{nm}.npz');M=json.loads(str(z['meta']));K=pickle.load(open(f'{OUT}/.{nm}.pkl','rb'));B=open(f'{OUT}/{nm}.bin','rb').read();J=json.load(open(f'{OUT}/{nm}.json'))
    for l,PS in enumerate(K):
        n=len(z[f'pos{l}'])//3
        if want:say(abs(n/want[l]-1)<=.15,f'{nm} level {l}: {n} triangles, asked about {want[l]} ({100*(n/want[l]-1):+.0f} %)')
        else:print('    ',nm,'level',l,n,'triangles:',', '.join(f'{p} {int((z[f"part{l}"]==i).sum())//3}' for i,p in enumerate(M['part_names'])))
        N=z[f'nrm{l}'];P=z[f'pos{l}'].astype(float);f=np.cross(P[1::3]-P[::3],P[2::3]-P[::3]);ar=np.linalg.norm(f,axis=1)/2;s=(f[:,None]*N.reshape(-1,3,3)).sum(-1).min(1);w=(s<0)&(ar>1e-8)
        say(np.isfinite(P).all() and abs(np.linalg.norm(N,axis=1)-1).max()<1e-3 and not w.any(),f'{nm} level {l}: normals are unit length and on the side of their triangle ({int(w.sum())} wrong)')
        U=z[f'uv{l}'];say(U.min()>=0 and U.max()<=1,f'{nm} level {l}: texture places inside the atlas')
        o=[];v=[]
        for p in PS:
            if not p['closed']:continue
            F=weld(p['V'],p['F']);e=edges(F)
            if e:o.append((p['name'],e))
            elif vol(p['V'],p['F'])<=0:v.append(p['name'])
        say(not o and not v,f'{nm} level {l}: closed pieces are closed and right way out, of {sum(p["closed"] for p in PS)}; open: {o[:6]}, inside out: {v[:6]}')
        t=J['lods'][l];A=np.frombuffer(B,'<f4',t['vertexCount']*12,t['vertexOffset']).reshape(-1,12);I=np.frombuffer(B,'<u4',t['indexCount'],t['indexOffset']);c=0;pv={p['name']:np.array(p['pivot']) for p in J['parts']};mx=0
        for q in t['submeshes']:
            i=I[q['indexStart']:q['indexStart']+q['indexCount']];mx=max(mx,int(i.max()));X=A[i,:3]+pv[q['part']];k=(z[f'part{l}']==M['part_names'].index(q['part']))&(z[f'slot{l}']==SN.index(q['slot']));c=max(c,abs(X.min(0)-P[k].min(0)).max(),abs(X.max(0)-P[k].max(0)).max())
        say(c<1e-4 and mx<t['vertexCount'] and t['triangles']>=.985*n and len(B)==J['bytes'],f'{nm} level {l}: .bin read back, largest shift {c*1000:.2f} mm, {t["triangles"]} of {n} triangles (slivers dropped)')
    if nm=='dock':
        for p,d in M['pieces'].items():
            if 'joins' in d:
                k=z['part0']==M['part_names'].index(p);X=z['pos0'][k].astype(float);s=np.array([max(abs(j['point'][i]) for j in d['joins']) for i in(0,1)]);w=d['size'];g=[X[:,0].max()-w[0]/2,X[:,1].max()-w[1]/2];say(max(g)<.02,f'dock {p}: size {np.ptp(X[:,0]):.3f} x {np.ptp(X[:,1]):.3f} m, couplers stand out {max(g)*1000:.0f} mm; deck {TOPZ(X):.3f} m above the water') if 0 else say(max(g)<.02,f'dock {p}: {np.ptp(X[:,0]):.3f} x {np.ptp(X[:,1]):.3f} m, couplers stand out {max(g)*1000:.0f} mm beyond the joint')
        continue
    P=z['pos0'].astype(float);pt=z['part0'];H0=[p for p in K[0] if p['name']=='hull skin'][0];V=H0['V']
    for l in range(3):
        p=[p for p in K[l] if p['name']=='hull skin'][0];F=weld(p['V'],p['F']);say(edges(F)==0 and vol(p['V'],p['F'])>0,f'hull skin level {l}: one closed sheet, {edges(F)} open edges, metal {vol(p["V"],p["F"])*1000:.1f} litres = {vol(p["V"],p["F"])*2700:.0f} kg of aluminium')
    L=np.ptp(V[:,1]);b=np.ptp(P[pt==0][:,0]);say(4.27<=L<=4.38,f'length of the hull {L:.3f} m, published 4.29 (Lowe V1457) to 4.37 (V1458)');say(1.44<=b<=1.50,f'beam over the gunwales {b:.3f} m, published 1.448 to 1.473')
    say(abs(NOTCH-.381)<.01,f'transom at the motor {NOTCH:.3f} m, published 0.381');bw=surf(1.,.98)[2]-surf(0.,0.)[2];print('     bow height above the keel %.3f m, side amidships %.3f m'%(surf(1.,1.)[2],surf(1.,.5)[2]))
    # nothing pokes through the skin
    from scipy.interpolate import LinearNDInterpolator as I2
    sg,tg=np.meshgrid(np.linspace(0,1,120),np.linspace(0,.985,160));Q=surf(sg,tg).reshape(-1,3);k=sg.ravel()>.25;f=I2(Q[k][:,1:],Q[k][:,0]);out=0;who=set()
    for p in K[0]:
        if p['part']=='hull' and p['slot'] in('bench','wood') or p['name'] in('rib','petrol hose','hose bulb') or p['part'] in('petrol_can','paddle'):
            w=f(p['V'][:,1:]);d=np.nanmax(np.r_[-1,abs(p['V'][:,0])-w]);
            if d>-.0005:out+=1;who.add((p['name'],round(float(d)*1000,1)))
    say(not out,f'benches, ribs, can, hose and paddle stay inside the skin; through it (mm): {who}')
    rl=rail_t(np.linspace(0,1,400));rl=np.vstack([rl,rl*(-1,1,1)])
    for l in range(3):                                                                   # against the skin and the edge of the same level
        h=[p for p in K[l] if p['name']=='hull skin'][0];T=h['V'][h['F']];a,b,c=T[:,0],T[:,1],T[:,2];D=(b[:,1]-a[:,1])*(c[:,2]-a[:,2])-(c[:,1]-a[:,1])*(b[:,2]-a[:,2]);k=abs(D)>1e-9;a,b,c,D=a[k],b[k],c[k],D[k];o={};g=0
        for p in K[l]:
            if p['slot'] in('bench','wood') and p['part']=='hull' and p['name']!='dry leaf':
                for v in np.unique(np.round(p['V'],4),axis=0):
                    u=((v[1]-a[:,1])*(c[:,2]-a[:,2])-(c[:,1]-a[:,1])*(v[2]-a[:,2]))/D;w=((b[:,1]-a[:,1])*(v[2]-a[:,2])-(v[1]-a[:,1])*(b[:,2]-a[:,2]))/D;q=(u>=0)&(w>=0)&(u+w<=1)
                    if q.any():
                        x=abs(a+u[:,None]*(b-a)+w[:,None]*(c-a))[q,0].max();d=abs(v[0])-x
                        if d>0:o[p['name']]=max(o.get(p['name'],0),round(d*1000,1))
            if p['slot'] in('bench','wood') and p['part']=='hull' and p['name']!='dry leaf' or p['part']=='petrol_can':
                E=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1]);j=abs(E)>1e-9;A_,B_,C_,E=T[j,0],T[j,1],T[j,2],E[j]
                for v in np.unique(np.round(p['V'],4),axis=0):
                    u=((v[0]-A_[:,0])*(C_[:,1]-A_[:,1])-(C_[:,0]-A_[:,0])*(v[1]-A_[:,1]))/E;w=((B_[:,0]-A_[:,0])*(v[1]-A_[:,1])-(v[0]-A_[:,0])*(B_[:,1]-A_[:,1]))/E;q=(u>=0)&(w>=0)&(u+w<=1)
                    if q.any():
                        d=(A_+u[:,None]*(B_-A_)+w[:,None]*(C_-A_))[q,2].min()-v[2]
                        if d>0:o['bottom, '+p['name']]=round(float(d)*1000,1)
            if p['name']=='gunwale':g=max(g,max(np.linalg.norm(rl-m,axis=1).min() for m in p['V'][p['F']].mean(1)))
        say(not o,f'level {l}: benches and can inside the skin of that level, sides and bottom; through it (mm): {o}');say(g<(.03 if l<2 else .09),f'level {l}: gunwale follows the edge, furthest {g*1000:.0f} mm from it')
    pv={p['name']:p for p in M['parts']};k=pt==PARTS.index('propeller');X=P[k]-pv['propeller']['pivot'];r=np.hypot(X[:,0],X[:,2]).max();say(abs(r*2-M['propeller']['diameter'])<.01 and np.hypot(*X[:,[0,2]].mean(0))<.004,f'propeller turns about its hub: {r*2*1000:.0f} mm across')
    say(max(np.array(HUB)[2],0)<=0,f'propeller {(-HUB[2])*1000:.0f} mm below the keel line, plate {-(-.020)*1000:.0f} mm')
    a=np.radians(-68);X=P[(pt==PARTS.index('motor'))|k]-TILTP;Y=X@rotm((1,0,0),a).T+TILTP;w=M['floating']['one'];say(Y[:,2].min()>w['waterline_z']-.02,f'motor tilted 68 degrees: lowest point {Y[:,2].min():.3f} m, water at {w["waterline_z"]:.3f} (one person, level)')
    X=P[pt==PARTS.index('motor')];q=[p for p in K[0] if p['name']=='transom board'][0]['V'];n=X[(X[:,2]<.50)&(X[:,2]>0)];say((n[:,1]<YA+(.53-n[:,2])*TILT-.004).all(),f'motor leg stands clear behind the transom, {1000*((YA+(.53-n[:,2])*TILT)-n[:,1]).min():.0f} mm')
    HPm=M['hull_points'];s=sum(np.array(h['normal'])*h['area'] for h in HPm);say(30<=len(HPm)<=50 and abs(s[0])<1e-3,f'{len(HPm)} hull points, {sum(h["area"] for h in HPm):.2f} m2, sideways sum {s[0]:.4f}')
    sym=[(a,b,[0,c[1],c[2]]) for a,b,c in MASS]
    for t,L_ in(('empty, load on the centre line',sym),('three people on the centre line',sym+[('p',PM,[0,p[1],p[2]]) for p in PEOPLE['three']])):
        a,b=settle(f_mesh,L_),settle(f_points,L_);say(a['ok'] and b['ok'] and abs(b['heel'])<.3 and abs(b['trim'])<3,f'{t}: by its hull points heel {b["heel"]:.2f}, trim {b["trim"]:.2f} degrees, water at {-b["z"]:.3f} m (full skin: {a["heel"]:.2f}, {a["trim"]:.2f}, {-a["z"]:.3f})')
    for n,w in M['floating'].items():
        q=w['from_hull_points'];say(abs(q['waterline_z']-w['waterline_z'])<.02 and abs(q['heel_deg']-w['heel_deg'])<2 and abs(q['trim_deg_bow_up']-w['trim_deg_bow_up'])<1,f'{n} ({w["mass"]:.0f} kg): water at {w["waterline_z"]:.3f} m, bow up {w["trim_deg_bow_up"]:.1f}, heel {w["heel_deg"]:.1f} degrees, {w["freeboard"]:.2f} m of side left; hull points say {q["waterline_z"]:.3f}, {q["trim_deg_bow_up"]:.1f}, {q["heel_deg"]:.1f}')
print(bad,'lines failed')
