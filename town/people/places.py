"""Where people go. Used by build.py. What a building is comes from its public record; doors, opening hours, pull, bus stops,
benches and parking spots are invented (see INTEGRATE.md)."""
import json,math,collections,zlib,struct
import numpy as np
from ground import *
from build import Web,LINK,ways
# open: hours (from, to; past 24 = after midnight). pull: how strongly it draws people at 0,3,6,..,21 h. stay: minutes inside.
TYPES=dict(
 home  =dict(open=[0,24],pull=[.6,.3,.2,.3,.4,.5,.9,1.],stay=[25,240]),
 dorm  =dict(open=[0,24],pull=[.8,.3,.2,.4,.6,.7,1.,1.],stay=[15,150]),
 hall  =dict(open=[7,22],pull=[0,0,.3,1.,1.,.9,.35,.1],stay=[20,95]),
 library=dict(open=[8,24],pull=[.2,0,.1,.7,.9,1.,1.,.6],stay=[20,150]),
 cafe  =dict(open=[7,23],pull=[0,0,.3,.7,1.,.6,1.,.6],stay=[8,45]),
 dining=dict(open=[7,21],pull=[0,0,.4,.6,1.,.5,1.,.1],stay=[15,45]),
 shop  =dict(open=[9,20],pull=[0,0,0,.6,1.,1.,.7,.1],stay=[4,25]),
 office=dict(open=[8,18],pull=[0,0,.4,1.,.7,.5,.1,0],stay=[30,200]),
 bank  =dict(open=[9,17],pull=[0,0,0,.8,1.,.6,0,0],stay=[4,12]),
 hotel =dict(open=[0,24],pull=[.3,.1,.2,.4,.3,.6,.8,.7],stay=[20,200]),
 civic =dict(open=[8,17],pull=[0,0,.1,.8,.9,.5,0,0],stay=[8,60]),
 church=dict(open=[8,20],pull=[0,0,.1,.4,.3,.2,.4,0],stay=[15,70]),
 gym   =dict(open=[6,23],pull=[0,0,.5,.6,.6,1.,1.,.5],stay=[30,80]),
 health=dict(open=[8,18],pull=[0,0,.1,.8,.8,.6,.1,0],stay=[15,60]),
 bus   =dict(open=[6,24],pull=[.1,0,.6,1.,.8,1.,.8,.4],stay=[1,7]),
 bench =dict(open=[6,22],pull=[0,0,.1,.5,1.,1.,.6,.1],stay=[1.5,9]),
 car   =dict(open=[0,24],pull=[.2,.1,.6,.9,.9,1.,.8,.4],stay=[1,1]),
 edge  =dict(open=[0,24],pull=[.4,.2,.6,1.,1.,1.,1.,.6],stay=[5,60]))

def kind(b,umass):
    n=(b['name'] or '').lower();u=(b['use'] or '').lower();A=b['area'] or 0
    if umass:
        if not n:return ('hall' if b['kind']=='large' and A>500 else 'office' if A>250 else None)
        if any(w in n for w in ('greenhouse','trailer','storage','barn','plant building','physical plant','power','garage','animal','abattoir','shop','range','flamable','chilled','sm mach','telcom')):return 'office' if A>900 and 'garage' not in n else None
        if 'dining' in n:return 'dining'
        if 'library' in n:return 'library'
        if 'student union' in n or 'campus center' in n:return 'cafe'
        if 'gymnasium' in n or 'mullins' in n or 'curry' in n:return 'gym'
        if 'health' in n:return 'health'
        if 'chapel' in n or 'newman' in n:return 'church'
        if 'house' in n and not any(w in n for w in ('hills','blaisdell')):return 'dorm'
        return 'office' if any(w in n for w in ('whitmore','goodell','munson','hills','blaisdell','memorial')) else 'hall'
    if b['kind']=='outbuilding' and A<60:return None
    if 'town hall' in n:return 'civic'
    if n:return None
    for k,ws in dict(shop=('discount','retail','comm bldg'),cafe=('eating',),bank=('bank',),hotel=('hotel','inn -'),office=('office','telephone','repair','comm','us govt','tanks'),church=('church','religious'),
        civic=('municp','municip','char c','vacant, sel'),home=('residential','houses','condomin','rooming','apartments','hsg','char r')).items():
        if any(w in u for w in ws):return None if k=='home' and b['kind']=='outbuilding' else k
    if 'pri schl c' in u:return 'hall' if A>400 else 'office' if A>150 else None
    if 'pri schl r' in u:return 'dorm'
    return 'office' if A>300 else 'home' if A>90 and b['kind']=='house' else None

def write(area):
    g=Ground(area);W,lot=ways(g);um=area.startswith('umass');R={r['id']:r for r in json.load(open(TOWN+'/geo/records/buildings.json'))};out=[];rnd=np.random.default_rng(zlib.crc32(area.encode()))
    clear=lambda p,r=.6:all(g.at(p[0]+a,p[1]+b)!=BUILDING for a in(-r,0,r) for b in(-r,0,r))
    miss=0;nd=0;base=None
    for i in g.ids:
        b=R[i];k=kind(b,um)
        if not k:continue
        o=np.array(b['origin']);ring=np.array(b['ring'])*[1,-1]+o;n=len(ring);A=b['area'] or 100;want=1;opts=[]
        if k in('hall','library','gym','dining','office') and A>900 or k in('cafe','dorm') and A>700:want=3 if A<3000 else 4
        for e in range(n):
            p,q=ring[e],ring[(e+1)%n];L=float(np.hypot(*(q-p)))
            if L<1.6:continue
            u=(q-p)/L;nrm=np.array([-u[1],u[0]])                       # counter-clockwise with y north -> this side is outside with y south
            front=e==b['front'];T=[.5]
            if k in('shop','cafe') and front and not um and L>14:T=[(j+.5)/round(L/8.5) for j in range(round(L/8.5))]
            elif want>1 and L>24:T=[.25,.75]
            if i=='toa-9591' and front:T=[1-.905/L]  # south jamb offset + half the opening
            for t in T:
                for sg in (1,-1):
                    w=p+u*L*t
                    if g.at(*(w+nrm*sg*1.6))==BUILDING or g.at(*(w-nrm*sg*1.2))!=BUILDING:continue
                    d=w+nrm*sg*1.0
                    if clear(d,.5) and g.at(*d)!=STREET and g.inside(*d,2):opts.append((front,d,nrm*sg,L));break
        if not opts:miss+=1;continue
        if base is None or nd%12==0:base=W.table((0,1,2,5))
        nd+=1;K,a,bb=base;dd=bb-a
        def off(d):t=np.clip(((d-a)*dd).sum(1)/np.maximum((dd*dd).sum(1),1e-9),0,1);return float(np.hypot(*(a+dd*t[:,None]-d).T).min())
        many=k in('shop','cafe') and not um
        opts.sort(key=lambda z:off(z[1])-(14 if z[0] else 0)-min(z[3],20)*.15);got=[]
        for f,d,nr,L in opts:
            if len(got)>=(12 if many and f else want) or many and got and not f:break
            if any(np.hypot(*(d-x))<(6 if many else 18) for x in got):continue
            r=None
            for ex in (0,2,5):                                      # step out from the wall first if a corner is in the way
                s=d+nr*ex
                if (g.line(d,s)==BUILDING).any():break
                r=W.join(s,(0,1,2,5),45,(OPEN,ASPHALT,WALK),LINK['door'],.6)
                if r:break
            if not r:continue
            if ex:e=W.node(d);W.link(e,r[0],LINK['door'],half=.6);r=(e,r[1])
            got.append(d);kk=k
            if many:kk='cafe' if rnd.random()<(.75 if k=='cafe' else .3) else 'shop'
            out.append([kk,d,r[0],math.atan2(nr[1],nr[0]),A*(b['stories'] or (3 if um and A>600 else 1.5)),i,None])
        if not got:miss+=1
        for z in out:
            if z[5]==i:z[4]=z[4]/len(got)
    c=W.comps();main=collections.Counter(c.values()).most_common(1)[0][0]
    # bus stops: by the kerb, a little after a crossing on the larger streets
    stops=[]
    for name,t,p in sorted(g.roads,key=lambda r:-r[1]):
        if t<2:continue
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        for at in np.arange(15,s[-1]-8,12):
            q=np.array([np.interp(at,s,p[:,0]),np.interp(at,s,p[:,1])]);d=np.array([np.interp(at+1,s,p[:,0]),np.interp(at+1,s,p[:,1])])-q;d/=max(np.hypot(*d),1e-6)
            z=min((np.hypot(*((a+b)/2-q)) for a,b in W.zebra),default=99)
            if not 9<z<22:continue
            for sg in (-1,1):
                nr=np.array([-d[1],d[0]])*sg;e=q+nr*(HALF[t]+1.6)
                if not g.inside(*e,12) or g.at(*e) in(STREET,BUILDING) or any(np.hypot(*(e-x))<(170 if sg==y else 25) for x,y in stops):continue
                r=W.join(e,(0,1),7,(OPEN,ASPHALT,WALK),LINK['door'],.8)
                if r:stops.append((e,sg));out.append(['bus',e,r[0],math.atan2(-nr[1],-nr[0]),60,None,None])
    # benches beside walks, facing them
    bn=[];ks=[k for k,l in W.L.items() if l['kind']==0 and l['len']>14]
    for k in rnd.permutation(ks):
        if len(bn)>=(90 if um else 60):break
        if k not in W.L:continue
        l=W.L[k];j=int(np.argmax(np.hypot(*np.diff(l['pts'],axis=0).T)));a,b=l['pts'][j],l['pts'][j+1];u=(b-a)/np.hypot(*(b-a));m=a+(b-a)*rnd.uniform(.3,.7);sg=1 if rnd.random()<.5 else -1;nr=np.array([-u[1],u[0]])*sg;e=m+nr*(l['half']+.7)
        near=min((np.hypot(*(z[1]-e)) for z in out if z[0] in('shop','cafe','hall','library','dining','dorm','civic')),default=999)
        if near>55 or near<4 or not clear(e,1) or g.at(*e)==STREET or g.at(*(e+nr*1))==STREET or any(np.hypot(*(e-x))<28 for x in bn):continue
        r=W.join(e,(0,),6,(OPEN,ASPHALT,WALK),LINK['door'],.5)
        if r:bn.append(e);out.append(['bench',e,r[0],math.atan2(-nr[1],-nr[0]),40,None,None])
    # parked cars
    tab=None;rr,cc=np.nonzero(lot|(g.kind==ASPHALT)&(reach(g.kind==STREET,4)<2.6)&(reach(g.kind==STREET,4)>1.2)&(reach(g.kind==WALK,4)<4));pc=[]
    for z in rnd.permutation(len(rr))[:9000]:
        e=np.array([(cc[z]+.5)*STEP+g.x0,(rr[z]+.5)*STEP+g.y0])
        if len(pc)>=110:break
        if not g.inside(*e,6) or not clear(e,1.2) or any(np.hypot(*(e-x))<11 for x in pc):continue
        if tab is None or len(pc)%15==0:tab=W.table((0,2))
        dd=tab[2]-tab[1];t=np.clip(((e-tab[1])*dd).sum(1)/np.maximum((dd*dd).sum(1),1e-9),0,1)
        if np.hypot(*(tab[1]+dd*t[:,None]-e).T).min()<(6 if um else 2.5):continue             # a promenade, not a parking spot
        r=W.join(e,(0,1,2,5),30,(OPEN,ASPHALT,WALK),LINK['door'],.8,tries=8)
        if r:pc.append(e);out.append(['car',e,r[0],float(rnd.uniform(-3.1,3.1)),25,None,None])
    # the ways out of the area
    ed=[]
    for n in range(len(W.P)):
        if c.get(n)==main and not g.inside(*W.P[n],4):
            k=max(W.L[k]['half']*(1.5 if W.L[k]['kind']==0 else .5) for k in W.A[n].values());big=min((np.hypot(*(p-W.P[n]).T).min()+30*(t<2) for _,t,p in g.roads))
            if any(np.hypot(*(np.array(W.P[n])-x))<14 for x in ed):continue
            ed.append(np.array(W.P[n]));cx,cy=(g.x0+g.x1)/2,(g.y0+g.y1)/2;out.append(['edge',np.array(W.P[n]),n,math.atan2(cy-W.P[n][1],cx-W.P[n][0]),(300 if big<16 else 60)*k,None,None])
    for k in list(W.L):                                             # the rounded coordinates decide: nothing through a wall, no street outside a crossing
        l=W.L[k];q=np.round(l['pts'],2);m=np.concatenate([g.line(u,v) for u,v in zip(q,q[1:])])
        if (m==BUILDING).any() or l['kind']!=3 and (m==STREET).sum()>3:W.cut(k)
    c=W.comps();main=collections.Counter(c.values()).most_common(1)[0][0];out=[z for z in out if c.get(z[2])==main]
    # write, with the nodes renumbered
    keep=sorted(n for n in c if c[n]==main);new={n:i for i,n in enumerate(keep)};f=lambda v:round(float(v),2)
    links=[[new[l['a']],new[l['b']],l['kind'],f(l['half']),[f(v) for p in l['pts'][1:-1] for v in p]] for l in W.L.values() if c[l['a']]==main]
    dump=lambda o,p:open(p,'w').write(json.dumps(o,separators=(',',':')))
    dump(dict(area=area,kinds=list(LINK),cost=__import__('build').COST,nodes=[[f(v) for v in W.P[n]] for n in keep],links=links),f'{HERE}/out/ways-{area}.json')
    dump(dict(area=area,types=TYPES,columns=['type','x','y','node','facing','size','building'],places=[[z[0],f(z[1][0]),f(z[1][1]),new[z[2]],round(z[3],2),round(z[4]),z[5]] for z in out]),f'{HERE}/out/places-{area}.json')
    import life,re;src=open(HERE+'/sim.py').read();dump(dict(kinds=life.WHO,mix=life.MIX,group=life.GROUP,again=life.AGAIN,rules=eval(re.search(r'^RULE=(dict\(.*?\))',src,re.M).group(1)),look=eval(re.search(r'^LOOK=(dict\(.*?\))',src,re.M).group(1))),f'{HERE}/out/life.json')      # habits and the numbers of the simple rules
    walk,_=surfaces(g);z=zlib.compressobj(9,zlib.DEFLATED,-15);raw=(g.kind|(walk.astype(np.uint8)<<3)).tobytes()      # the half-metre ground for the game
    open(f'{HERE}/out/ground-{area}.bin','wb').write(struct.pack('<4siifff',b'GRN1',g.w,g.h,g.x0,g.y0,STEP)+z.compress(raw)+z.flush())
    print(area,'places',dict(collections.Counter(z[0] for z in out)),'buildings without a door',miss,'nodes',len(keep),'links',len(links))
