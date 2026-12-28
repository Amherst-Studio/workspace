"""Makes the narrow ways between buildings read as alleys: one worn surface wall to wall with a drain line, stains
and gritty edges; broken tar seams; things on bare walls (only standing things in front of hand-made ones); warm
lamps; lettering kept inside the way. Works on the layout dict before ground13.py packs it."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,math,random,numpy as np,shapely as s
from scipy import ndimage as nd
R=places.REPO+'/'
REPLACED={'asphalt','asphalt_new','asphalt_old','gravel','concrete','concrete_new','dirt','grass_worn','mulch'}
def pts(f):return np.array(f['p'],float).reshape(-1,2)
def flat(m,h,p,w=None,**k):
    f=dict(m=m,h=h,p=[round(float(v),3) for q in p for v in q],**k)
    if w:f['w']=w
    return f

def find(z,box,widest=9.5):
    k=z['kind'];x0,y0,st=float(z['x0']),float(z['y0']),float(z['step'])
    ys,xs=np.mgrid[0:k.shape[0],0:k.shape[1]];cx=x0+(xs+.5)*st;cy=y0+(ys+.5)*st
    inside=(cx>=box[0])&(cx<=box[2])&(cy>=box[1])&(cy<=box[3])
    bld=k==1;open_=((k==0)|(k==3))&inside
    width=np.full(k.shape,1e9)
    reach=int(widest/st)+1
    def march(dj,di):
        d=np.full(k.shape,1e9);hit=np.zeros(k.shape,bool)
        for n in range(1,reach+1):
            oj,oi=int(round(dj*n)),int(round(di*n))
            found=np.roll(bld,(-oj,-oi),(0,1))&~hit
            d[found]=math.hypot(oj,oi)*st;hit|=found
        return d
    for a in range(0,180,20):
        dj,di=math.sin(math.radians(a)),math.cos(math.radians(a))
        width=np.minimum(width,march(dj,di)+march(-dj,-di))
    cand=open_&(width<=widest)
    cand=nd.binary_opening(cand,np.ones((2,2)))
    lab,n=nd.label(cand,np.ones((3,3)))
    out=[]
    for c in range(1,n+1):
        j,i=np.nonzero(lab==c)
        if len(j)*st*st<30:continue
        p=np.stack([x0+(i+.5)*st,y0+(j+.5)*st],1);mid=p.mean(0)
        val,vec=np.linalg.eigh(np.cov((p-mid).T));u=vec[:,np.argmax(val)];v=np.array((-u[1],u[0]))
        a=(p-mid)@u;b=(p-mid)@v
        length=a.max()-a.min()
        if length<10 or np.median(width[j,i])>widest:continue
        # slices along the way: centre and width, where it is one corridor
        line=[]
        for t in np.arange(a.min()+.5,a.max(),1.0):
            m=np.abs(a-t)<.6
            if m.sum()<3:continue
            lo,hi=b[m].min()-st/2,b[m].max()+st/2
            line.append((mid+u*t+v*(lo+hi)/2,hi-lo+.7))
        if len(line)<8:continue
        widths=np.array([w for _,w in line])
        if length<1.8*np.median(widths) or np.median(widths)>widest:continue
        g=s.union_all(s.box(p[:,0]-st/2-.3,p[:,1]-st/2-.3,p[:,0]+st/2+.3,p[:,1]+st/2+.3)).buffer(.6,join_style="mitre").simplify(.3)
        out.append(dict(g=g,u=u,v=v,line=line,length=float(length),width=float(np.median(widths))))
    return out

def seams(flats,rng):
    """Tar seals: thin, uneven, in pieces, and one long one to a 20 m square."""
    keep=[];long={}
    for f in flats:
        if f['m']!='tar_seal' or 'w' not in f:keep.append(f);continue
        p=pts(f);L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
        if L<1.5:keep.append(dict(f,w=rng.uniform(.02,.03)));continue
        key=tuple((p.mean(0)//20).astype(int))
        if key not in long or L>long[key][0]:long[key]=(L,f,p)
    for L,f,p in long.values():
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        t=np.arange(0,min(L,14),.3)
        q=np.stack([np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])],1)
        if len(q)<6:continue
        q=np.stack([np.convolve(np.r_[[q[0,k]]*3,q[:,k],[q[-1,k]]*3],np.ones(7)/7,'valid') for k in(0,1)],1)
        q+=np.array([[rng.uniform(-.025,.025),rng.uniform(-.025,.025)] for _ in q])
        i=0
        while i<len(q)-1:
            n=rng.randint(2,8)
            for k in range(i,min(i+n,len(q)-1)):keep.append(flat('tar_seal',f['h'],q[k:k+2],w=round(rng.uniform(.02,.04),3)))
            i+=n+rng.randint(1,2)
    return keep

def letters(flats,alleys,walls=None):
    """Painted words that run past the walls of their alley are shrunk to 70% of its width and centred."""
    idx=[i for i,f in enumerate(flats) if f['m']=='paint_yellow' and 'w' not in f]
    if not idx:return 0
    polys=[s.Polygon(pts(flats[i])).buffer(.3) for i in idx]
    words=s.get_parts(s.union_all(polys));done=0
    tree=s.STRtree(polys)
    for word in words:
        own=[idx[k] for k in tree.query(word,'intersects') if word.intersects(polys[k].representative_point())]
        if len(own)<8:continue
        c=np.array(word.centroid.coords[0])
        best=None
        for a in alleys:
            near=min(a['line'],key=lambda l:np.linalg.norm(l[0]-c))
            if np.linalg.norm(near[0]-c)<max(near[1],4):best=(a,near);break
        if not best:continue
        a,(mid,w)=best;v=a['v'];u=a['u']
        if walls is not None:   # the true width where the word is: a ray each way to the nearest wall
            sides=[]
            for sign in(-1,1):
                hit=next((t for t in np.arange(.1,12,.1) if walls.contains(s.Point(c+v*sign*t))),None)
                sides.append(hit if hit else w/2)
            mid=c+v*(sides[1]-sides[0])/2;w=sides[0]+sides[1]
        allp=np.vstack([pts(flats[i]) for i in own]);across=(allp-c)@v
        extent=across.max()-across.min()
        if extent<=.7*w:continue
        k=.7*w/extent
        centre=c+v*(((mid-c)@v))
        for i in own:
            q=centre+(pts(flats[i])-c)*k
            flats[i]=dict(flats[i],p=[round(float(x),3) for r in q for x in r])
        done+=1
    return done

def repairs(d):
    """Asphalt repairs are saw cut: square-cornered, small and close to the colour round them."""
    flats=d.get('flats',[])
    holes=[s.Polygon(pts(f)).buffer(0) for f in flats if f['m']=='dirt' and f.get('b')=='wear' and 'w' not in f]
    holes=s.union_all(holes) if holes else s.Polygon();out=[]
    for f in flats:
        if f.get('b')=='wear' and 'w' not in f and f['m'] in('dirt','puddle','asphalt_patch','asphalt_new','asphalt_old'):
            g=s.Polygon(pts(f)).buffer(0)
            if f['m']=='puddle' and g.intersects(holes):continue
            if f['m']!='puddle':
                r=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]
                c=r.mean(0);a,b=r[1]-r[0],r[2]-r[1]
                a=a*min(.65,1.8/max(np.linalg.norm(a),1e-6));b=b*min(.65,1.1/max(np.linalg.norm(b),1e-6))
                f=flat('patch',f['h'],[c-a/2-b/2,c+a/2-b/2,c+a/2+b/2,c-a/2+b/2])
        out.append(f)
    d['flats']=out

def propped(d,records,notes):
    """A leaning pallet needs something to lean on: it goes against an open wall, or out."""
    walls=[s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0) for r in records]
    tree=s.STRtree(walls);keep=[]
    for p in d.get('placements',[]):
        if p[0]!='pallets_lean':keep.append(p);continue
        a=math.radians(p[3]);back=np.array((-math.sin(a),math.cos(a)));at=np.array((p[1],p[2]))
        found=None
        for t in np.arange(.1,1.2,.05):
            hit=tree.query(s.Point(at+back*t),'within')
            if len(hit):found=(t,records[int(hit[0])]);break
        if not found or found[1]['protected']:notes['leaning pallet with no wall that may carry it']+=1;continue
        q=at+back*(found[0]-.3)
        keep.append([p[0],round(float(q[0]),3),round(float(q[1]),3)]+p[3:])
    d['placements']=keep

def lane(d,z,box):
    """The service lane north of the library: one surface with a straight edge instead of the ragged map."""
    if not(box[0]<-458<box[2]):return
    k=z['kind'];x0,y0,st=float(z['x0']),float(z['y0']),float(z['step'])
    near=s.LineString([(-458.9,1566),(-456.2,1500)]).buffer(7,cap_style='flat')
    a,b,c,e=near.bounds;j,i=np.mgrid[int((b-y0)/st):int((e-y0)/st)+1,int((a-x0)/st):int((c-x0)/st)+1]
    m=(k[j,i]==3)&s.contains_xy(near,x0+(i+.5)*st,y0+(j+.5)*st)
    if not m.any():return
    g=s.union_all(s.box(x0+i[m]*st,y0+j[m]*st,x0+(i[m]+1)*st,y0+(j[m]+1)*st)).buffer(.8).buffer(-.8).simplify(.7)
    for part in s.get_parts(g):
        if part.area<25:continue
        ring=np.array(part.exterior.coords)
        d['flats'].append(flat('asphalt',.0008,ring[:-1],b='lane'))
        d['flats'].append(flat('concrete_curb',.006,ring,w=.16,b='lane'))

def dress(name,d,z,box,records,notes):
    rng=random.Random(1319)
    repairs(d)
    lane(d,z,box)
    alleys=find(z,box)
    flats=d.get('flats',[]);P=d.setdefault('placements',[]);models=d.setdefault('models',{})
    everywhere=s.union_all([a['g'] for a in alleys]) if alleys else s.Polygon()
    s.prepare(everywhere)
    out=[]
    for f in flats:
        q=pts(f)
        if f['m'] in REPLACED and not f.get('curb') and not f.get('raised') and len(q)>1:
            g=s.LineString(q) if 'w' in f else s.Polygon(q).buffer(0)
            if not g.is_empty and everywhere.contains(g.representative_point()):continue
        if f['m']=='asphalt_patch' and everywhere.contains(s.Point(q.mean(0))):f=dict(f,m='alley_patch')
        out.append(f)
    out=seams(out,rng)
    models['alley_lamp']=dict(models.get('wall_lamp',{}),size=[.2,.24,1.22],solid=[],file=f'town/{name}/out/models/wall_lamp.npz')
    models['yard_lamp']=dict(models.get('lamp_path',{}),file=f'town/{name}/out/models/lamp_path.npz')
    mouths=s.union_all([s.Polygon(p) for p in d.get('mouths',[])])
    def put(m,x,y,heading,h,flags=None,standing=None):
        # Reserve the seed even if we skip a stack. Other alleys must not reroll.
        seed=rng.randrange(1<<20)
        x,y=round(float(x),3),round(float(y),3)
        if standing is not None and not mouths.is_empty:
            # Enclose every solid corner at any orientation, including off-centre piles.
            radius=max(math.hypot(u,v) for a,b,c,e in standing for u in (a,b) for v in (c,e))
            if mouths.distance(s.Point(x,y))<=radius:
                notes['standing clutter at a driveway']+=1
                return False
        P.append([m,x,y,round(float(heading),1)%360,h,1.0,seed,flags or {}])
        return True
    def compass(n):return math.degrees(math.atan2(n[0],-n[1]))     # heading whose front is the direction n (map, y south)
    # buildings as the game draws them
    shapes=[]
    for r in records:
        g=s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0)
        if r['protected'] and r.get('game'):g=g.union(s.MultiPoint(r['game']).convex_hull)
        shapes.append((r,g))
    tree=s.STRtree([g for _,g in shapes])
    walls=s.union_all([g for _,g in shapes if g.distance(everywhere)<3]);s.prepare(walls)
    shrunk=letters(out,alleys,walls)
    taken=[s.Point(p[1],p[2]) for p in P if models.get(p[0],{}).get('solid') or p[7].get('wall')]
    taken_tree=s.STRtree(taken) if taken else None
    def free(x,y,r):return taken_tree is None or not len(taken_tree.query(s.Point(x,y).buffer(r),'intersects'))
    total=dict(wall=0,standing=0,lamps=0)
    for a in alleys:
        g=a['g'];u=a['u'];v=a['v'];line=a['line']
        mat='alley_concrete' if a['width']<4.2 else 'alley_asphalt'
        for part in s.get_parts(g):out.append(flat(mat,-.0012,np.array(part.exterior.coords)[:-1]))
        mid=[l[0] for l in line]
        smooth=[mid[0]]+[(mid[k-1]+mid[k]*2+mid[k+1])/4 for k in range(1,len(mid)-1)]+[mid[-1]]
        out.append(flat('drain',.0016,smooth,w=.24))
        if mat=='alley_concrete':
            for k in range(2,len(line),3):
                c,w=line[k];out.append(flat('joint',.002,[c-v*w/2,c+v*w/2],w=.018))
        for side in(-1,1):
            edge=[c+v*side*(w/2-.2) for c,w in line]
            for k in range(len(edge)-1):
                if np.linalg.norm(edge[k+1]-edge[k])<1.8:out.append(flat('grit',.0006,edge[k:k+2],w=round(rng.uniform(.28,.5),2)))
            for k in range(1,len(line),2):
                c,w=line[k];q=c+v*side*(w/2-.35)+u*rng.uniform(-.8,.8)
                if rng.random()<.45 and free(q[0],q[1],.4):
                    n='leaves' if rng.random()<.75 else 'weeds'
                    if n in models:put(n,q[0],q[1],compass(-v*side),0,{})
        for k in range(1,len(line),4):
            c,w=line[min(k+rng.randrange(3),len(line)-1)]
            q=c+v*rng.uniform(-.3,.3)*w;r=rng.uniform(.1,.3)
            ring=[q+np.array((math.cos(t),math.sin(t)))*r*rng.uniform(.85,1.1) for t in np.linspace(0,2*math.pi,15)[:-1]]
            out.append(flat('stain_oil' if rng.random()<.6 else 'water',.0034+rng.random()*.0004,ring))
        # walls along the way
        runs=[]
        for side in(-1,1):
            run=[]
            for c,w in line:
                p=c+v*side*w/2;found=None
                for step in np.arange(-.6,2.2,.2):
                    q=p+v*side*step
                    hit=tree.query(s.Point(q),'within')
                    if len(hit):
                        rec,shape=shapes[int(hit[0])]
                        near=np.array(s.shortest_line(shape.exterior,s.Point(c)).coords[0]) if shape.geom_type=='Polygon' else q
                        n=c-near;L=np.linalg.norm(n)
                        if L>.2:found=(near,n/L,rec,w)
                        break
                if found and run and (found[2]['id']!=run[-1][2]['id'] or np.linalg.norm(found[0]-run[-1][0])>2.2):
                    runs.append(run);run=[]
                if found:run.append(found)
                elif run:runs.append(run);run=[]
            if run:runs.append(run)
        lamps=[];want=2 if a['length']<28 else 3
        for run in sorted(runs,key=len,reverse=True):
            if len(run)<5:continue
            made=rng.random()*1.5+1
            protected=bool(run[0][2]['protected'])
            seq=(['milk_crates','trash_bags','cardboard','grease_drum'] if protected else
                 ['kit/downspout_2st','kit/service_door','kit/electric_meter','conduit_run','exhaust_duct','kit/gas_meter','ac_bracket','kit/downspout_2st'])
            k=rng.randrange(len(seq))
            while made<len(run)-1:
                near,n,rec,w=run[int(made)]
                what=seq[k%len(seq)];k+=1
                if protected:
                    info=models.get(what,{})
                    solid=info.get('solid') or [[-.6,.6,-.3,.3]]
                    deep=max(b[3]-b[2] for b in solid)
                    off=1.15+deep/2
                    q=near+n*off
                    # leave the way for a car or two people
                    if w-off-deep/2>=(2.6 if w>5 else 1.3) and what in models and free(q[0],q[1],1.2):
                        if put(what,q[0],q[1],compass(n),0,standing=solid):total['standing']+=1
                    made+=rng.uniform(4,7)
                else:
                    q=near+n*.02
                    if free(q[0],q[1],.8):
                        h=dict(exhaust_duct=0,conduit_run=0,ac_bracket=2.7).get(what,1.3 if what=='kit/electric_meter' else 0)
                        put(what,q[0],q[1],compass(n),h,{'wall':rec['id']});total['wall']+=1
                        if what=='kit/service_door' and len(lamps)<want and all(np.linalg.norm(q-l)>8 for l in lamps):
                            put('alley_lamp',q[0],q[1],compass(n),2.75,{'wall':rec['id']});lamps.append(q)
                    made+=rng.uniform(2.4,4.6)
        # the rest of the lamps: on walls that may carry them, else on a post
        order=[x for run in sorted(runs,key=len,reverse=True) for x in run[len(run)//5::4]]
        for near,n,rec,w in order:
            if len(lamps)>=want:break
            if any(np.linalg.norm(near-l)<9 for l in lamps):continue
            if not rec['protected']:
                q=near+n*.02;put('alley_lamp',q[0],q[1],compass(n),2.75,{'wall':rec['id']});lamps.append(q)
            elif w>2.9 and 'lamp_path' in models:
                q=near+n*1.3
                if free(q[0],q[1],.5):put('yard_lamp',q[0],q[1],compass(n),0,{});lamps.append(q)
        total['lamps']+=len(lamps)
    d['flats']=out
    propped(d,records,notes)
    print(f"{name}: {len(alleys)} alleys ({sum(a['length'] for a in alleys):.0f} m), {total['wall']} things on open walls, {total['standing']} stood before hand-made ones, {total['lamps']} lamps, {shrunk} painted words shrunk")
    print('  '+'; '.join(f"{a['line'][len(a['line'])//2][0][0]:.0f},{a['line'][len(a['line'])//2][0][1]:.0f} {a['length']:.0f}x{a['width']:.1f}" for a in alleys))
    return everywhere
