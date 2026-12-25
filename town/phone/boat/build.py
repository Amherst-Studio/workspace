"""run.sh py build.py : builds the boat (three levels) and the dock set (two levels), works out how the boat floats, writes out/boat.* and out/dock.* (npz, and bin + json in the Highlander's layout)."""
from gear import *
import dock as DK,struct,pickle
from meshlib import normals
OUT=H+'/out'
SLOTS={'alu':(.85,.52,0,1),'cast':(.55,.35,0,1),'steel':(.9,.55,0,0),'bench':(0,.42,0,1),'wood':(0,.48,.2,.6),'black':(0,.52,0,.6),'cowl':(0,.88,1.,0),'rubber':(0,.30,0,1),'plastic':(0,.58,0,1),'rope':(0,.12,0,1),'dock':(0,.36,0,1)}
SN=list(SLOTS);PARTS=['hull','motor_tilt','motor','propeller','tiller','tiller_grip','oar_right','oar_left','paddle','petrol_can']
def make(l):
    k=Kit(l);hull(k);fittings(k)
    if l==2:far(k)
    motor(k);oar(k,1);oar(k,-1);paddle(k) if l<2 else None;can(k);return k
def far(k):
    k.part='hull'
    for y0,y1,z in((-1.66,-1.36,.34),(-.14,.16,.355)):k.grid([[(s*.90*min(wid(y0,h),wid(y1,h)),y,h) for s,h in((1,z),(1,z-.20),(-1,z-.20),(-1,z))] for y in(y0,y1)],'bench','#8b9292',name='bench')
    w=wid(1.1,.42);k.grid([[(w,1.02,z),(0,1.66,z),(-w,1.02,z)] for z in(.40,.42)],'bench','#8b9292',name='bow seat')
    k.plate([(-.50,.30),(.50,.30),(.52,NOTCH+.06),(-.52,NOTCH+.06)],.018,.050,lambda a,b,h:V3(a,YA+(.53-b)*TILT+h,b),'wood','#8a6242',name='transom board')
def noise(V):
    r=np.random.default_rng(3);o=0
    for f,a in((7,.5),(19,.3),(47,.2)):D=r.normal(size=(3,3));o=o+a*np.prod([np.sin(V@d*f+i) for i,d in enumerate(D)],0)*2
    return np.clip(o,-1,1)
def arrays(k,PT,dusty=1.):
    A={n:[] for n in('pos','nrm','uv','slot','col','part','dust')};w0=np.array(TX.uv('white',.5,.5))
    for p in k.P:
        V=p['V'][p['F']];nn=normals(p).reshape(-1,3);C=p['C'][p['F']].reshape(-1,3);n=len(V);u=p['uv'] if p['uv'] is not None else np.tile(w0,(n,3,1));X=V.reshape(-1,3);q=noise(X)
        d=np.clip(nn[:,2],0,1)**2*(.07+.07*np.clip((.25-X[:,2])/.25,0,1))*(1+.8*q);d=np.clip(d,0,.5)*{'cowl':.5}.get(p['slot'],1.)*dusty;c=C*(1-d[:,None])+np.array([.42,.38,.30])*d[:,None]
        for a,b in zip(('pos','nrm','uv','slot','col','part','dust'),(X,nn,np.asarray(u).reshape(-1,2),np.full(n*3,SN.index(p['slot'])),c,np.full(n*3,PT.index(p['part'])),d)):A[a].append(b)
    c=np.round(np.clip(np.vstack(A['col']),0,1)*63)/63;q,i=np.unique(np.round(c*255).astype(np.uint8),axis=0,return_inverse=True);f=np.float32
    return dict(pos=np.vstack(A['pos']).astype(f),nrm=np.vstack(A['nrm']).astype(f),uv=np.vstack(A['uv']).astype(f),slot=np.concatenate(A['slot']).astype(np.uint8),color=i.reshape(-1).astype(np.uint16),colors=np.array(['#%02x%02x%02x'%tuple(x) for x in q]),part=np.concatenate(A['part']).astype(np.uint8),dust=np.uint8(np.concatenate(A['dust'])*255))
def write(name,K,m,PT,dusty=1.):
    """name.npz (triangle soup, model space) and name.bin + name.json: 'ACAR', 1, levels, 48; vertices relative to the pivot of their part."""
    d={}
    for i,k in enumerate(K):
        for n,a in arrays(k,PT,dusty).items():d[n+str(i)]=a
    m.update(slots=[dict(name=n,metallic=v[0],smoothness=v[1],coat=v[2],normal=v[3]) for n,v in SLOTS.items()],part_names=PT,textures=dict(color='boat_color.png',normal='boat_normal.png'),lods=len(K),layout='triangle soup, 3 corners each: pos nrm uv slot color(index into colors, multiplies the atlas) part dust(0-255), one set per level')
    d['meta']=np.array(json.dumps(m));np.savez_compressed(f'{OUT}/{name}.npz',**d);blob=struct.pack('<4sIII',b'ACAR',1,len(K),48);lods=[];piv=np.array([p['pivot'] for p in m['parts']],float)
    for l in range(len(K)):
        g=lambda k:d[k+str(l)];s=np.array([[int(h[i:i+2],16)/255 for i in(1,3,5)] for h in g('colors')]);Lc=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)[g('color')];A=np.c_[g('pos')-piv[g('part')],g('nrm'),g('uv'),Lc,g('dust')/255.].astype('<f4');V=[];I=[];sub=[];nv=ni=0
        for p in range(len(PT)):
            for q in range(len(SN)):
                k=np.flatnonzero((g('part')==p)&(g('slot')==q))
                if not len(k):continue
                a=A[k];key=np.round(a*np.array([2e4]*3+[400]*3+[8192]*2+[400]*4)).astype(np.int64);_,f,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);o=np.argsort(f);r=np.empty(len(o),int);r[o]=np.arange(len(o));t=r[inv.reshape(-1)].reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
                V.append(a[f[o]]);I.append(t+nv);sub.append(dict(part=PT[p],slot=SN[q],vertexStart=nv,vertexCount=len(o),indexStart=ni,indexCount=int(t.size)));nv+=len(o);ni+=t.size
        V=np.concatenate(V);I=np.concatenate(I);vo=len(blob);blob+=V.tobytes();io=len(blob);blob+=I.astype('<u4').tobytes();lods.append(dict(vertexOffset=vo,vertexCount=nv,indexOffset=io,indexCount=int(I.size),triangles=len(I),submeshes=sub))
    j=dict(m,file=name+'.bin',bytes=len(blob),vertexStride=48,vertexLayout=[['position',3],['normal',3],['uv',2],['colorLinear',3],['dirt',1]],slots=SN,slot_values=m['slots'],lods=lods);open(f'{OUT}/{name}.bin','wb').write(blob);json.dump(j,open(f'{OUT}/{name}.json','w'),indent=1)
    pickle.dump([[{q:p[q] for q in('V','F','slot','part','name','closed','smooth')} for p in k.P] for k in K],open(f'{OUT}/.{name}.pkl','wb'))
# ---------------------------------------------------------------- floating
RHO=1000.;GR=9.81
MASS=[('hull',66.7,[0,-.08,.24]),('motor',26.3,[0,-2.33,.55]),('petrol can, three quarters full',8.0,[.03,.42,.18]),('oars, paddle, line',6.0,[0,-.3,.25])]
PEOPLE=dict(one=[[.24,-1.50,.63]],three=[[.24,-1.50,.63],[0,.0,.64],[0,1.12,.69]]);PM=80.
def skin(ny=80,ns=60):
    S,T=np.meshgrid(np.linspace(0,1,ns),np.linspace(0,1,ny));P=surf(S,T);F=[]
    q=lambda i,j:i*ns+j;V=np.vstack([P.reshape(-1,3),P.reshape(-1,3)*[-1,1,1]]);n=ny*ns
    for i in range(ny-1):
        for j in range(ns-1):a,b,c,d=q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1);F+=[(a,b,c),(a,c,d),(n+a,n+c,n+b),(n+a,n+d,n+c)]
    for j in range(ns-1):F+=[(j,j+1,n+j+1),(j,n+j+1,n+j)]                          # transom
    return V,np.array(F)
def hullpoints():
    """About forty places on the wetted skin with their area and outward direction, both sides alike."""
    V,F=skin(160,100);a,b,c=(V[F[:,i]] for i in range(3));N=np.cross(b-a,c-a)/2;M=(a+b+c)/3
    if (N*M).sum(1).mean()<0 and N[M[:,2]<.05][:,2].mean()>0:N=-N
    y0=M[:,1];o=[]
    ye=np.array([YA+.075,-1.45,-.75,-.05,.65,1.25,2.2]);tr=(np.abs(N[:,1])/np.maximum(np.linalg.norm(N,axis=1),1e-12)>.9)&(y0<YA+.13);x=np.abs(M[:,0]);z=M[:,2]
    for s in(1,-1):
        h=M[:,0]*s>=0
        for z0,z1 in((-.1,.22),(.22,.6)):g=h&tr&(z>=z0)&(z<z1);o.append((M[g],N[g]))
        for i in range(len(ye)-1):
            b=h&~tr&(y0>=(-9 if i==0 else ye[i]))&(y0<ye[i+1])
            for q in((z<.12)&(x<.33),(z<.12)&(x>=.33),(z>=.12)&(z<.28),z>=.28) if i<5 else (z<.16,(z>=.16)&(z<.36),z>=.36):
                g=b&q
                if g.sum()>3:o.append((M[g],N[g]))
    R=[]
    for m,n in o:A=np.linalg.norm(n,axis=1);v=n.sum(0);c=(m*A[:,None]).sum(0)/A.sum();c[0]=np.sign(c[0])*np.sqrt((m[:,0]**2*A).sum()/A.sum());R.append(dict(point=c,area=float(np.linalg.norm(v)),normal=v/np.linalg.norm(v)))
    return R
def tf(z,p,r):
    """Boat to world: heel r about y, then trim p about x (bow up positive), then lift."""
    return rotm((1,0,0),p)@rotm((0,1,0),r),V3(0,0,z)
def f_mesh(q):
    V,F=SK;R,t=tf(*q);W=V@R.T+t;a,b,c=(W[F[:,i]] for i in range(3));N=np.cross(b-a,c-a)/2;m=(a+b+c)/3;d=np.maximum(-m[:,2],0);f=-RHO*GR*d[:,None]*N;return f.sum(0),np.cross(m,f).sum(0)
def f_points(q):
    R,t=tf(*q);o=0;mo=0
    for h in HP:x=R@h['point']+t;n=R@h['normal'];f=-RHO*GR*max(-x[2],0)*h['area']*n;o=o+f;mo=mo+np.cross(x,f)
    return o,mo
def settle(fn,load):
    from scipy.optimize import least_squares
    m=np.array([a[1] for a in load]);c=np.array([a[2] for a in load],float)
    def e(q):
        q=q*[.1,.02,.02];f,mo=fn(q);R,t=tf(*q);x=c@R.T+t;w=np.zeros((len(m),3));w[:,2]=-m*GR;f=f+w.sum(0);mo=mo+np.cross(x,w).sum(0);return [f[2]/500,mo[0]/200,mo[1]/200]
    s=least_squares(e,[-1.5,0,0],x_scale=[1,1,1]);z,p,r=s.x*[.1,.02,.02];return dict(z=z,trim=np.degrees(p),heel=np.degrees(r),ok=bool(np.abs(s.fun).max()<.01),mass=float(m.sum()))
SK=skin();a_=SK[0][SK[1]];_n=np.cross(a_[:,1]-a_[:,0],a_[:,2]-a_[:,0])
if (_n[:,2][a_[:,:,2].max(1)<.09]).mean()>0:SK=(SK[0],SK[1][:,::-1])
HP=hullpoints()
if np.mean([h['normal'][2] for h in HP if h['point'][2]<.1])>0:
    for h in HP:h['normal']=-h['normal']
def cutline(z):
    t=np.linspace(0,.999,60);s=np.linspace(0,1,400);P=surf(s[None],t[:,None]);o=[]
    for r in P:j=int(np.argmax(r[:,2]>=z));o.append((float(r[j,0]),float(r[j,1])))
    o=[q for q in o if q[1]>-9];return [[round(a,4),round(b,4)] for a,b in o]+[[round(-a,4),round(b,4)] for a,b in o[::-1]]
def meta():
    WL=None
    r=lambda v:[round(float(x),4) for x in v];cases=dict(empty=MASS,one=MASS+[('person',PM,p) for p in PEOPLE['one']],three=MASS+[('person',PM,p) for p in PEOPLE['three']]);wl={}
    for n,c in cases.items():
        a,b=settle(f_mesh,c),settle(f_points,c);fb=min((tf(a['z'],np.radians(a['trim']),np.radians(a['heel']))[0]@(rail_t(t)*(s,1,1)))[2]+a['z'] for t in np.linspace(0,1,40) for s in(1,-1))
        WL=cutline(-a['z']) if n=='one' else WL;wl[n]=dict(mass=round(a['mass'],1),waterline_z=round(-a['z'],4),trim_deg_bow_up=round(a['trim'],2),heel_deg=round(a['heel'],2),freeboard=round(fb,3),from_hull_points=dict(waterline_z=round(-b['z'],4),trim_deg_bow_up=round(b['trim'],2),heel_deg=round(b['heel'],2)))
    od=OARD;h=lambda s,x:r((OAR0+OARD*x)*(s,1,1));lk=lambda s:r(LK*(s,1,1))
    return dict(name='boat',cut=WL,kind='rowing and motor boat',like='riveted aluminium skiff of 14 feet, as Lowe V1457 in size',units='m',axes='x right, y forward, z up; origin on the centre line half way along, at the bottom of the keel',size=dict(length=LEN,beam=BEAM,hull_kg=66.7,motor_kg=26.3,transom_height=NOTCH,max_load_kg=333,max_hp=10),registration='MS 0000 ZZ (made up)',
     parts=[dict(name='hull',parent=None,pivot=[0,0,0]),dict(name='motor_tilt',parent='hull',pivot=r(TILTP),axis=[1,0,0],limits_deg=[-68,0],note='negative lifts the propeller out of the water'),dict(name='motor',parent='motor_tilt',pivot=r(SHAFT),axis=[0,0,1],limits_deg=[-45,45],note='positive (tiller to the left) turns the boat to the right'),dict(name='propeller',parent='motor',pivot=r(HUB),axis=[0,1,0],note='drives ahead with a negative turn about +y'),
      dict(name='tiller',parent='motor',pivot=r(TIL),axis=[1,0,0],limits_deg=[0,85],note='85 folds it up beside the cowl'),dict(name='tiller_grip',parent='tiller',pivot=r(GRIP),axis=r(TD),limits_deg=[0,120],note='throttle'),
      *[dict(name='oar_'+n,parent='hull',pivot=lk(s),axis=[0,0,1],axis2=[0,1,0],axis3=r(OARD*(s,1,1)),limits_deg=[-55,55],optional=True,on=True,note='sweep about axis, dip about axis2, feather about axis3') for n,s in(('right',1),('left',-1))],
      dict(name='paddle',parent='hull',pivot=r(PAD),loose=True),dict(name='petrol_can',parent='hull',pivot=r(CAN),loose=True)],
     seats=[dict(role='motor',point=[.24,-1.50,.347],facing=[-.25,1,0],pose='bench'),dict(role='rower',point=[0,.0,.380],facing=[0,-1,0],pose='bench'),dict(role='bow',point=[0,1.12,.427],facing=[0,-1,0],pose='bench_low'),dict(role='passenger',point=[-.26,-1.50,.347],facing=[0,1,0],pose='bench')],
     stand=[dict(role='paddler',point=[0,-.75,round(floor(0,-.75),3)],facing=[0,1,0])],hands=[dict(use='tiller',side='left',part='tiller_grip',point=r(GRIP+TD*.065),axis=r(TD)),*[dict(use='oar',side=n,part='oar_'+n,point=h(s,.05),axis=r(OARD*(s,1,1))) for n,s in(('right',1),('left',-1))],dict(use='paddle',side='top',part='paddle',point=r(PAD)),dict(use='paddle',side='low',part='paddle',point=r(PAD+unit(V3(-.02,1,.022))*.62)),dict(use='can',part='petrol_can',point=r(CAN+[-.01,0,.246])),dict(use='push off, climb in',part='hull',point=r(rail_t(.55))),dict(use='push off, climb in',part='hull',point=r(rail_t(.55)*(-1,1,1)))],
     propeller=dict(point=r(HUB),facing=[0,-1,0],diameter=.204),oar_blades=[dict(side=n,point=h(s,1.90),area=.055) for n,s in(('right',1),('left',-1))],bow_eye=r([0,*(stem(.62)+[.04,0])]),line=r([0,YB-.17,.75]),
     collision=[dict(name='middle',centre=[0,-.35,.28],size=[1.45,1.9,.56]),dict(name='stern',centre=[0,-1.72,.28],size=[1.34,.85,.56]),dict(name='fore part',centre=[0,1.02,.32],size=[1.16,.86,.60]),dict(name='bow',centre=[0,1.78,.44],size=[.56,.72,.62]),dict(name='motor',centre=[0,-2.36,.46],size=[.30,.44,1.05])],
     mass=[dict(name=a,kg=b,point=c) for a,b,c in MASS],person_kg=PM,floating=wl,hull_points=[dict(point=r(h['point']),area=round(h['area'],4),normal=r(h['normal'])) for h in HP],hull_points_note='force on each: density x 9.81 x depth x area, against the normal; the areas are the sums of the skin directions, so flat and bent places both count rightly')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    if '--fast' not in sys.argv or not os.path.exists(OUT+'/boat_color.png'):
        rv=rivet_rows();side=[(b if b<.985 else (stem(q_of(a))[0]-YA)/LEN-c/LEN,a) for a,b,c in rv['stem']]+[((surf(a,b)[...,1]-YA)/LEN,a) for n in('seam','rib','transom','chine') for a,b in rv[n]];TX.atlas(OUT,dict(side=side),SR)
    K=[make(i) for i in range(3)];D=[]
    for i in range(2):k=Kit(i);DK.dockset(k);D.append(k)
    for nm,Q in(('boat',K),('dock',D)):
        for i,k in enumerate(Q):
            by={}
            for p in k.P:by[p['name']]=by.get(p['name'],0)+len(p['F'])
            print(nm,'level',i,k.tris,'triangles');print('  ',', '.join(f'{a} {b}' for a,b in sorted(by.items(),key=lambda t:-t[1])[:30]))
    m=meta();write('boat',K,m,PARTS);write('dock',D,DK.dockmeta(),DK.DPARTS,.6);print(len(HP),'hull points');[print(n,v) for n,v in m['floating'].items()]
