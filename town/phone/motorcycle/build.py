"""run.sh py build.py : builds the three levels and writes out/motorcycle.npz, motorcycle.json and the two pictures of the atlas."""
from machine import *
from meshlib import normals
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/out'
SLOTS={ # metal, smoothness, clear coat, normal strength
 'paint':(0,.90,1.,0),'chrome':(1,.93,0,1),'blued':(1,.88,0,0),'polish':(1,.86,0,0),'cast':(1,.55,0,.3),'steel':(1,.62,0,0),'black':(0,.68,.3,0),'blackcast':(0,.45,0,0),'blackmatt':(0,.34,0,1),
 'rubber':(0,.30,0,1),'seat':(0,.42,0,1),'glass':(0,.96,0,1),'amber':(0,.86,.6,1),'red_lens':(0,.88,.6,1),'mirror':(1,.98,0,0),'face':(0,.45,0,0),'plate':(0,.5,0,1)}
SN=list(SLOTS);PARTS=['body','fork','wheel_front','swingarm','wheel_rear','sidestand','crashbar','throttle','needle_speed','needle_rev']
DROP=set('''lower yoke|manifold|grab rail rear|filler cap2|clock bracket|crankcase2|clock case2|dash pot cap|mirror glass2|badge wing2|black|steel|backrest upright2|rear stay|front stay|clutch cable|bar end|foot peg|chain guard|shock body|backbone|filler ring|piping|seat pan|rear stay2|front stay2|foot peg2|spoke head|pad piping|balance pipe|rear reflector|gear lever|brake pedal|drain|headlamp glass2|clock bracket|bulb|horn face|fork tube|steering head|intake rubber|cam cover seam|dash pot cap2|axle end|needle boss|spare|oil cooler2|airbox2|fork cap2|reflector holder|side reflector2|rear stay2|needle|lock bracket|horn body|lamp ear|crash bar lower clamp|cam cover seam|rear reflector|seat rail|head brace|backbone|stand joint|caliper outer2|axle lug|lever perch|tail lamp shell2|bar end2|chain guard top|pivot bolt|header clamp|silencer sleeve|intake rubber|airbox rubber|preload ring|crash bar clamp|shock top stud|axle nut|lamp bolt|indicator stalk|reflector holder|reflector back|shock eye|axle end|bar clamp|peg bracket|peg joint|bulb|lever ball|steering nut|steering stem|cover joint|stand tang|fin face|horn face|caliper lug|caliper bridge|caliper inner|seat pan|plate board|plate arm|backrest upright2|pivot tube|arm cross tube|rear axle|shock lug|caliper hanger|head stay|battery box|lamp bracket|body link|manifold|dash pot|hub2|clock bracket|horn bracket|stay eye|fork cap|pivot plate|disc guard|rear caliper'''.split('|'))-{'fin face','lamp bracket'}
def make(l):
    k=Kit(l)
    if l<2:
        for f in(front_wheel,rear_wheel,tank,seat,front_guard,rear_guard,rear_lights,exhaust,engine,chassis,swingarm,shocks,chain,sidestand,crashbar,fork,headlamp,clocks,bars):f(k)
    else:far(k)
    if l==0:k.P=[p for p in k.P if p['name'] not in('cable tie','stay eye','cam cover seam','pad piping','tank seam')]
    if l==1:k.P=[p for p in k.P if p['name'] not in DROP]
    return k
def far(k):
    """About 400 triangles: flat wheels, tank, seat, engine block, pipes, guards, lamp, bars."""
    k.lod=0
    for part,c,R,w,r in(('wheel_front',FA,RF,.045,.236),('wheel_rear',RA,RR,.058,.212)):
        k.part=part;k.ring([(R,0),(r+.03,w),(r+.03,-w)],c,(1,0,0),'rubber','#1c1c1d',n=8,a0=-np.pi/2,smooth=60,exact=True);k.lathe([(r,-.012),(0,0)],c,(1,0,0),'steel','#6d6e6f',n=6,closed=False)
    k.part='body';Y=[-.198,-.12,.07,.255,.345];O=[[(0,y,bot(y)),(wid(y),y,bot(y)+.01),(wid(y)*.93,y,bot(y)+(top(y)-bot(y))*.65),(0,y,top(y)),(-wid(y)*.93,y,bot(y)+(top(y)-bot(y))*.65),(-wid(y),y,bot(y)+.01)] for y in Y]
    q=TX.TANK;p=k.grid(O,'paint',WHITE,smooth=70,name='tank');setuv(p,'tank',lambda V:((V[:,1]-q[0])/(q[1]-q[0]),(V[:,2]-q[2])/(q[3]-q[2])))
    k.grid([[(w,y,z0),(w,y,z1),(-w,y,z1),(-w,y,z0)] for y,w,z0,z1 in((-.19,.08,.72,.785),(-.45,.13,.70,.775),(-.89,.11,.72,.80))],'seat','#1c1d1f',smooth=30);k.box((0,-.930,.938),(.28,.055,.11),'seat','#1c1d1f')
    k.box((0,.075,.575),(.30,.17,.25),'blackmatt','#2c2d2e');k.box((0,-.03,.325),(.40,.46,.24),'polish','#8f9091');k.box((0,-.275,.565),(.32,.18,.20),'paint',RED);k.box((0,-.52,.66),(.22,.60,.09),'blackmatt','#17181a')
    for s in(1,-1):
        l=k.lod;k.tube([(s*.09,.17,.573),(s*.13,.335,.55),(s*.155,.27,.22),(s*.166,-.30,.205),(s*.19,-.50,.268)],.020,'chrome',CHR,n=3);k.tube([(s*.183,-.52,.265),(s*.199,-1.07,.305)],[.04,.036],'chrome',CHR,n=3)
        k.part='swingarm';k.tube([(s*.10,-.30,.318),(s*.106,-.79,.32)],.022,'black',BLK,n=3)
        k.part='fork';k.tube([(s*.097,fy(.30),.30),(s*.097,fy(.96),.96)],.033,'black',BLK,n=3);k.tube([(0,.362,1.006),(s*.128,.346,1.082),(s*.37,.160,1.06)],.014,'chrome','#8a8b8c',n=3);k.box((s*.335,.30,1.232),(.10,.012,.10),'chrome',CHR);k.tube([(s*.222,.30,1.08),(s*.33,.34,1.21)],.006,'chrome',CHR,n=3);k.part='body'
    k.lathe([(0,0),(.08,.04),(.10,.11),(0,.135)],(0,.50,.936),(0,1,0),'chrome',CHR,n=8) if 0 else None
    k.part='fork';k.lathe([(0,0),(.09,.05),(.101,.12)],(0,.50,.936),(0,1,0),'chrome',CHR,n=6);0
    for ang,c,r,w,part in(((57,100,150,199),FA,.362,.055,'fork'),((58,112,166),RA,.415,.080,'body')):
        k.part=part;k.grid([[c+V3(x,q*np.cos(np.radians(a)),q*np.sin(np.radians(a))) for x,q in((w,r-.035),(0,r),(-w,r-.035))] for a in ang],'paint',RED,smooth=60)
    k.part='body';k.box((0,-1.05,.742),(.08,.12,.08),'red_lens','#a01818')
def noise(V):
    """Smooth noise -1..1 from a few waves."""
    r=np.random.default_rng(3);o=0
    for f,a in((9,.5),(23,.3),(61,.2)):D=r.normal(size=(3,3));o=o+a*np.prod([np.sin(V@d*f+i) for i,d in enumerate(D)],0)*2
    return np.clip(o,-1,1)
def arrays(k):
    pos=[];nrm=[];uv=[];slot=[];col=[];part=[];dust=[];w0=np.array(TX.uv('white',.5,.5))
    for p in k.P:
        V=p['V'][p['F']];N=normals(p);C=p['C'][p['F']].copy();n=len(V);u=p['uv'] if p['uv'] is not None else np.tile(w0,(n,3,1))
        if p['uv'] is None and p['slot'] in('cast','blackcast'):                 # grain by the main direction of the face
            m=np.abs(N.mean(1)).argmax(1);a=np.where(m==0,1,0);b=np.where(m==2,1,2);q=np.stack([np.take_along_axis(V,a[:,None,None].repeat(3,1),2)[...,0],np.take_along_axis(V,b[:,None,None].repeat(3,1),2)[...,0]],-1)*8
            q=q-np.floor(q.min(1,keepdims=True));f=q.max(1).max(1)<1;reg='cast' if p['slot']=='cast' else 'crinkle';g=np.stack(TX.uv(reg,q[...,0],q[...,1]),-1);u=np.where(f[:,None,None],g,u)
        X=V.reshape(-1,3);nn=N.reshape(-1,3);z=X[:,2];ns=noise(X)
        d=np.clip((.50-z)/.50,0,1)**1.6*.34+np.clip(nn[:,2],0,1)**2*.07+np.clip(-nn[:,2],0,1)*np.clip((.6-z)/.6,0,1)*.10
        d=np.clip(d*(1+.55*ns),0,.6)*{'glass':0,'mirror':.05,'face':0,'amber':.4,'red_lens':.4,'paint':.55,'chrome':.55,'blued':.45,'polish':.5,'seat':.8,'rubber':1.05}.get(p['slot'],1.)
        if 'wheel' in p['part'] and p['slot'] in('chrome','steel'):d*=.45
        c=C.reshape(-1,3);c=c*(1-d[:,None])+np.array([.47,.42,.36])*d[:,None]*(1.0 if p['uv'] is None else 1.)
        if p['slot'] in('chrome','polish','steel','cast'):c=c*(1-.035*(ns[:,None]+1))                                         # chrome a little dull in patches
        col.append(c);pos.append(X);nrm.append(nn);uv.append(np.asarray(u).reshape(-1,2));slot.append(np.full(n*3,SN.index(p['slot'])));part.append(np.full(n*3,PARTS.index(p['part'])));dust.append(d)
    c=np.round(np.clip(np.vstack(col),0,1)*63)/63;q,i=np.unique(np.round(c*255).astype(np.uint8),axis=0,return_inverse=True)
    return dict(pos=np.vstack(pos).astype(np.float32),nrm=np.vstack(nrm).astype(np.float32),uv=np.vstack(uv).astype(np.float32),slot=np.concatenate(slot).astype(np.uint8),color=i.reshape(-1).astype(np.uint16),colors=np.array(['#%02x%02x%02x'%tuple(x) for x in q]),part=np.concatenate(part).astype(np.uint8),dust=np.uint8(np.concatenate(dust)*255))
def meta():
    r=lambda v:[round(float(x),4) for x in v];n=lambda v:r(unit(v));ax=np.cross(FOLD,DOWN)
    g=lambda s:(GA+GD*.110)*(s,1,1)
    return dict(name='motorcycle',kind='motorcycle',like='Triumph Bonneville T100, 865 cc, 2012, Cranberry Red and New England White',units='m',axes='x right, y forward, z up; origin on the ground midway between the axles',
     size=dict(length=2.25,width=.86,height=1.105,wheelbase=WB,seat_height=.775,rake_deg=28,trail=.110,dry_kg=205,wet_kg=226),mass=226,centre_of_mass=[0,-.03,.50],
     wheels=[dict(part='wheel_front',radius=RF,width=.100,tyre='100/90-19',axle=r(FA)),dict(part='wheel_rear',radius=RR,width=.130,tyre='130/80-17',axle=r(RA),driven=True)],
     parts=[dict(name='body',parent=None,pivot=[0,0,0]),dict(name='fork',parent='body',pivot=r(V3(0,SP[1]-.86*np.tan(RAKE),.86)),axis=r(SAX),limits_deg=[-32,32],note='bars, clocks, lamp, front mudguard; positive turns to the left'),
      dict(name='wheel_front',parent='fork',pivot=r(FA),axis=[1,0,0],note='rolls forward with a negative turn about +x'),dict(name='swingarm',parent='body',pivot=r(PIV),axis=[1,0,0],limits_deg=[-6,8]),dict(name='wheel_rear',parent='swingarm',pivot=r(RA),axis=[1,0,0]),
      dict(name='sidestand',parent='body',pivot=r(SPIV),axis=n(ax),down_deg=round(float(np.degrees(ANG)),2),note='drawn folded'),dict(name='crashbar',parent='body',pivot=[0,0,0],optional=True,on=True),
      dict(name='throttle',parent='fork',pivot=r(GA),axis=r(GD),limits_deg=[0,75]),
      dict(name='needle_speed',parent='fork',pivot=r(V3(-.053,.4930,1.0330)+CN*.0665),axis=r(-CN),range=dict(per_unit_deg=270/140,unit='mph',max=140)),dict(name='needle_rev',parent='fork',pivot=r(V3(.053,.4930,1.0330)+CN*.0665),axis=r(-CN),range=dict(per_unit_deg=27,unit='1000 rpm',max=10))],
     seats=[dict(role='rider',point=[0,-.43,.775],facing=[0,1,0],pose='motorcycle'),dict(role='passenger',point=[0,-.74,.802],facing=[0,1,0],pose='motorcycle_pillion')],
     hands=[dict(role='rider',side='left',part='fork',point=r(g(-1)),axis=r(GD*(-1,1,1))),dict(role='rider',side='right',part='fork',point=r(g(1)),axis=r(GD)),dict(role='passenger',side='left',part='body',point=[-.146,-.78,.690]),dict(role='passenger',side='right',part='body',point=[.146,-.78,.690])],
     feet=[dict(role='rider',side='left',point=[-.205,-.232,.288]),dict(role='rider',side='right',point=[.205,-.232,.288]),dict(role='passenger',side='left',point=[-.205,-.505,.372],note='peg is drawn folded up'),dict(role='passenger',side='right',point=[.205,-.505,.372],note='peg is drawn folded up')],
     lamps=[dict(kind='head',part='fork',point=[0,.622,.936],facing=[0,1,0],radius=.09),dict(kind='tail',part='body',point=[0,-1.111,.744],facing=[0,-1,0],radius=.04),dict(kind='brake',part='body',point=[0,-1.111,.744],facing=[0,-1,0],radius=.04),
      *[dict(kind='indicator_'+sd,part='fork',point=[s*.200,round(fy(.92)+.105,4),.936],facing=[0,1,0],radius=.033) for s,sd in((-1,'left'),(1,'right'))],*[dict(kind='indicator_'+sd,part='body',point=[s*.158,-1.109,.640],facing=[0,-1,0],radius=.033) for s,sd in((-1,'left'),(1,'right'))],dict(kind='plate',part='body',point=[0,-1.075,.655],facing=[0,-.4,-1],radius=.02)],
     plate=dict(point=[0,-1.094,.596],facing=n(V3(0,-1,.42)),text='QX 00Z',note='made up'),exhausts=[dict(point=[s*.2005,-1.076,.3055],facing=[0,-1,.07],radius=.018) for s in(-1,1)],horn=[.03,.392,.66],engine=[0,.05,.45],
     stand=dict(lean_deg=round(float(np.degrees(LEAN)),2),lean_to='left',about='the line between the tyre contacts (y axis)',foot=r(STFOOT)),
     collision=[dict(name='front wheel and fork',centre=[0,.72,.40],size=[.22,.70,.80]),dict(name='engine and tank',centre=[0,.03,.58],size=[.42,.62,.80]),dict(name='seat and rear wheel',centre=[0,-.70,.50],size=[.36,.84,1.00]),dict(name='bars',centre=[0,.27,1.05],size=[.78,.34,.16])],
     slots=[dict(name=n_,metallic=v[0],smoothness=v[1],coat=v[2],normal=v[3]) for n_,v in SLOTS.items()],part_names=[p for p in PARTS],textures=dict(color='motorcycle_color.png',normal='motorcycle_normal.png'),transparent=['glass'],layout='triangle soup, 3 corners each: pos nrm uv slot color(index into colors, multiplies the atlas) part dust(0-255), one set per level',lods=3)
def write_bin(path,name,d,m,n):
    """The Highlander's file layout: 'ACAR', 1, levels, 48; vertices relative to the pivot of their part, shared where equal; 32-bit indices."""
    import struct
    blob=struct.pack('<4sIII',b'ACAR',1,n,48);lods=[];piv=np.array([p['pivot'] for p in m['parts']],float)
    for l in range(n):
        g=lambda k:d[k+str(l)];s=np.array([[int(h[i:i+2],16)/255 for i in(1,3,5)] for h in g('colors')]);L=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)[g('color')]
        A=np.c_[g('pos')-piv[g('part')],g('nrm'),g('uv'),L,g('dust')/255.].astype('<f4');V=[];I=[];sub=[];nv=ni=0
        for p in range(len(m['parts'])):
            for q in range(len(SN)):
                k=np.flatnonzero((g('part')==p)&(g('slot')==q))
                if not len(k):continue
                a=A[k];key=np.round(a*np.array([2e4]*3+[400]*3+[8192]*2+[400]*4)).astype(np.int64);_,f,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);o=np.argsort(f);r=np.empty(len(o),int);r[o]=np.arange(len(o));t=r[inv.reshape(-1)].reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
                V.append(a[f[o]]);I.append(t+nv);sub.append(dict(part=m['parts'][p]['name'],slot=SN[q],vertexStart=nv,vertexCount=len(o),indexStart=ni,indexCount=int(t.size)));nv+=len(o);ni+=t.size
        V=np.concatenate(V);I=np.concatenate(I);vo=len(blob);blob+=V.tobytes();io=len(blob);blob+=I.astype('<u4').tobytes();lods.append(dict(vertexOffset=vo,vertexCount=nv,indexOffset=io,indexCount=int(I.size),triangles=len(I),submeshes=sub))
    j=dict(m,file=name+'.bin',bytes=len(blob),vertexStride=48,vertexLayout=[['position',3],['normal',3],['uv',2],['colorLinear',3],['dirt',1]],slots=SN,slot_values=m['slots'],lods=lods)
    open(path+'/'+name+'.bin','wb').write(blob);json.dump(j,open(path+'/'+name+'.json','w'),indent=1);return j
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    if '--fast' not in sys.argv or not os.path.exists(OUT+'/motorcycle_color.png'):TX.atlas(OUT)
    d={};K=[make(i) for i in range(3)]
    for i,k in enumerate(K):
        for n,a in arrays(k).items():d[n+str(i)]=a
        by={}
        for p in k.P:by[p['name']]=by.get(p['name'],0)+len(p['F'])
        print('level',i,k.tris,'triangles',len(d['colors%d'%i]),'colours');print('  ',', '.join(f'{a} {b}' for a,b in sorted(by.items(),key=lambda t:-t[1])[:200 if i<2 else 14]))
    m=meta();d['meta']=np.array(json.dumps(m));np.savez_compressed(OUT+'/motorcycle.npz',**d);j=write_bin(OUT,'motorcycle',d,m,3);print('bin',j['bytes'],[l['vertexCount'] for l in j['lods']])
    import pickle;pickle.dump([[{q:p[q] for q in('V','F','slot','part','name','closed','smooth')}|{'group':p.get('group')} for p in k.P] for k in K],open(OUT+'/.pieces.pkl','wb'))
