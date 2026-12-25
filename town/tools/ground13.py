"""Packs downtown-ground layouts (town/<area>/out/*.json + their models) into one binary for the game.
usage: geo/run.sh py tools/ground13.py <out.bin> <layout.json> [more.json ...]
Everything geometric is done here: flats and curbs become triangles (x, y, height above ground) cut small enough to
drape, model meshes get palette UVs. Unknown fields are skipped with a note. Nothing solid is kept within 1 m of a
protected record, and nothing whose centre is inside a building."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import sys,json,struct,math,os,collections,zlib,numpy as np,shapely as s
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import ground13_alleys
R=places.REPO+'/';W=places.TOWN+'/'
KNOWN={'about','models','placements','flats','bays','doors','areas','mouths','wires','fill','walks','paths','lawn','trees','shrubs'}
MAPS=dict(downtown='downtown',campus='umass-core',malls='malls')
BOXES={'downtown':(-620,1280,-120,1830)}
SLOTS=['paint','clapboard','wall_shingle','board_batten','brick','stone','stucco','concrete','block','metal_panel',
 'roof_asphalt','roof_slate','roof_seam','roof_membrane','metal','glass','wood','lit_glass']
ROLE=dict(trim='#e9e6da',accent='#5b6b5e',door='#4d5a5e',sash='#efeee6')
GAME={'wheeled_bin','meter','planter','bench','bike_rack','litter_bin','hydrant','crate','cafe_set','news_boxes','collection_box','a_frame','bollard'}
# Light things a car can knock over, with the push in N s that does it (as the kerbside props have).
LOOSE=dict(cone=40,milk_crates=60,chairs_stacked=90,cardboard=50,trash_bags=50,oddments=90,bread_trays=90,mop_bucket=40,hand_truck=80,
 kegs=250,snow_stake=20,tarp_heap=0,bicycle=120,bike_wreck=120,sign_tow=500,sign_deliveries=500,sign_permit=500,sign_access=500,tyres=200,barricade=120,gas_rack=0,pallets_lean=200)
TREES={'young_tree'}
# Flat materials: colour, then the game-side surface (0 paint, 1 asphalt, 2 concrete, 3 brick, 4 gravel, 5 soil, 6 grass, 7 granite, 8 gloss)
FLAT=dict(paint_white=('#c9c7bd',0),paint_yellow=('#c99f2a',0),paint_blue=('#2a5a9c',0),paint_green=('#3f7a4c',0),joint=('#5c5a55',0),tar_seal=('#3b3b3e',8),
 stain_oil=('#3a3a3b',1),stain_grease=('#3e3a33',1),stain_rust=('#6e4a34',0),gum=('#4a4744',0),puddle=('#3d3d3f',1),
 asphalt=('#45464a',1),asphalt_patch=('#404145',1),asphalt_old=('#5b5b5c',1),asphalt_new=('#2e2f33',1),concrete=('#a7a49b',2),concrete_new=('#bab7ad',2),
 concrete_curb=('#a9a59a',2),granite=('#9a9890',7),brick=('#8d4f3f',3),brick_dark=('#6d3d33',3),gravel=('#7f7a70',4),dirt=('#6c563f',5),mulch=('#4d3524',5),grass_worn=('#6c6f3c',6),
 alley_asphalt=('#4c4c4e',9),alley_concrete=('#8d8a82',2),alley_patch=('#444447',9),patch=('#505055',1),grit=('#4f4b44',4),drain=('#62605b',2),water=('#3d3d3f',1),lawn=('#66713a',6))
WEARS=('paint_white','paint_yellow','paint_blue','paint_green')
def rgb(h):return tuple(int(h[i:i+2],16) for i in (1,3,5))

# ---------------------------------------------------------------- records
REC=json.load(open(W+'geo/records/buildings.json'))
def poly(r):return s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0)
ALL=[poly(r) for r in REC];TREE=s.STRtree(ALL)
PROT={r['id'] for r in REC if r['protected']}
NEAR=s.STRtree([ALL[i].buffer(1.0) for i,r in enumerate(REC) if r['protected']])

palette=[];pid={}
def colour(c):
    if c not in pid:pid[c]=len(palette);palette.append(rgb(c))
    return pid[c]

def mesh(lod,z_i,tint,height):
    """Non-indexed triangles in Unity axes (x right, y up, z away), winding turned for Unity."""
    pos,nrm,slot,col,cols=(lod[k] for k in ('pos','nrm','slot','color','colors'))
    role=dict(ROLE);
    if tint:role['accent']=tint
    ids=np.array([colour(role.get(c,c)) for c in cols.tolist()])
    n=len(pos)//3*3;order=np.arange(n).reshape(-1,3)[:,[0,2,1]].ravel()
    p=pos[order][:,[0,2,1]].astype('<f4');q=nrm[order][:,[0,2,1]]
    pal=ids[col[order]].astype('<u2')
    metal=np.isin(slot[order],[SLOTS.index(k) for k in('metal','metal_panel','glass','lit_glass','roof_seam')]).astype(np.uint8)
    nb=np.zeros((n,4),np.int8);nb[:,:3]=np.round(q*127)
    # matte triangles first, then metal: two submeshes
    tri_m=metal[::3].astype(bool);idx=np.concatenate([np.nonzero(np.repeat(~tri_m,3))[0],np.nonzero(np.repeat(tri_m,3))[0]])
    return struct.pack('<II',n,int((~tri_m).sum())*3)+p[idx].tobytes()+nb[idx].tobytes()+pal[idx].tobytes()

def scatter(lod,seed):
    """A drift of leaves with half its leaves gone and the rest thrown about, so that it has no edge."""
    rng=np.random.default_rng(seed);n=len(lod['pos'])//3
    keep=rng.random(n)<.5
    pick=np.repeat(np.nonzero(keep)[0],3)*3+np.tile(np.arange(3),int(keep.sum()))
    out={k:(lod[k][pick] if len(lod[k])==len(lod['pos']) else lod[k]) for k in('pos','nrm','uv','slot','color','colors')}
    move=np.repeat(rng.normal(0,.22,(int(keep.sum()),2)),3,axis=0)
    out['pos']=out['pos'].copy();out['pos'][:,:2]+=move
    out['colors']=np.array(['#%02x%02x%02x'%tuple(int(int(c[i:i+2],16)*f) for i,f in((1,.74),(3,.76),(5,.82))) for c in out['colors']]) if out['colors'].size else out['colors']
    return out

def area(g,m,shade,lift,flats):
    """A filled shape, cut on the 1.6 m squares its texture repeats on."""
    if g.is_empty:return
    x0,y0,x1,y1=g.bounds
    for gx in np.arange(math.floor(x0/STEP),math.ceil(x1/STEP)):
        for gy in np.arange(math.floor(y0/STEP),math.ceil(y1/STEP)):
            cell=g.intersection(s.box(gx*STEP,gy*STEP,(gx+1)*STEP,(gy+1)*STEP))
            if cell.area<1e-5:continue
            for part in s.get_parts(cell):
                if part.geom_type!='Polygon':continue
                if len(part.interiors)==0 and abs(part.convex_hull.area-part.area)<1e-6:
                    q=list(part.exterior.coords)[:-1]
                    for k in range(1,len(q)-1):add(flats,m,shade,(*q[0],lift),(*q[k],lift),(*q[k+1],lift))
                else:
                    for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                        q=list(t.exterior.coords)[:3];add(flats,m,shade,*[(*c,lift) for c in q])

MASKS=[]
STAIRS=None
def stairs():
    """The strips of the campus flights the game already builds (campus10.bin): nothing of the layouts goes on them."""
    global STAIRS
    if STAIRS is None:
        path=places.GAME+'/Assets/StreamingAssets/Amherst/campus10.bin';runs=[]
        if os.path.exists(path):
            raw=open(path,'rb').read();ni,nj=struct.unpack_from('<ii',raw,16);o=24+ni*nj*2
            n=struct.unpack_from('<i',raw,o)[0];o+=4
            for _ in range(n):m=struct.unpack_from('<i',raw,o+4)[0];o+=8+m
            count=struct.unpack_from('<i',raw,o)[0];o+=4
            for _ in range(count):
                width,rise,points,parts=struct.unpack_from('<ffii',raw,o);o+=16
                q=np.array([struct.unpack_from('<2f',raw,o+12*i) for i in range(points)]);o+=12*points+parts*20
                runs.append(s.LineString(q).buffer(width/2+.35,cap_style='flat'))
            assert o==len(raw),(o,len(raw))
        STAIRS=s.union_all(runs) if runs else s.Polygon();s.prepare(STAIRS)
        print(f'campus10: {len(runs)} flights kept clear')
    return STAIRS

def campuswork(name,d,flats,mats,out):
    """Walks and lawn of the campus form; where the game's lot paint gives way; the ground it covers."""
    z=np.load(R+f'town/map/{MAPS[name]}.npz');k=z['kind'];x0,y0,st=float(z['x0']),float(z['y0']),float(z['step'])
    rings=[np.array(e['p'],float).reshape(-1,2) for e in d.get('walks',[])]
    lawn=[np.array(p,float).reshape(-1,2) for p in d.get('lawn',[])]
    cells=set()
    for p in rings+lawn+[np.array([[b['x'],b['y']]]) for b in d.get('bays',[])]:
        cells.update(map(tuple,(np.unique(np.floor(p/96).astype(int),axis=0))))
    boxes=[(i*96,j*96,i*96+96,j*96+96) for i,j in sorted(cells)]
    ys,xs=np.mgrid[0:k.shape[0],0:k.shape[1]];ci=np.floor((x0+(xs+.5)*st)/96).astype(int);cj=np.floor((y0+(ys+.5)*st)/96).astype(int)
    inside=np.zeros(k.shape,bool)
    for i,j in cells:inside|=(ci==i)&(cj==j)
    from scipy import ndimage as nd
    mask=inside&~nd.binary_dilation(k==2,np.ones((3,3)))
    j,i=np.nonzero(inside);MASKS.append((x0+i.min()*st,y0+j.min()*st,mask[j.min():j.max()+1,i.min():i.max()+1]))
    # never over a hand-made building, nor on the flights the game has built
    keep_off=s.union_all([ALL[n] for n,r in enumerate(REC) if r['protected']]+[stairs()]);s.prepare(keep_off)
    def put(p,mat,h):
        g=s.Polygon(p).buffer(0)
        if keep_off.intersects(g):g=g.difference(keep_off)
        area(g,mats.index(mat),0,h,flats)
    for p in lawn:put(p,'lawn',-.004)
    for e,p in zip(d.get('walks',[]),rings):
        mat=e.get('m','concrete');put(p,mat if mat in FLAT else 'concrete',e.get('h',.03)-.012)
    print(f'{name}: {len(rings)} walk outlines, {len(lawn)} lawns, {len(boxes)} covered squares')
    return boxes

def mapwork(name,d,box,flats,mats,out):
    """From the street map: paving over thin slivers of map grass inside lots, brick up to the walls beside brick
    paving, and where the game's own lot paint must give way. Returns a test for the layout's grass flats."""
    path=R+f'town/map/{MAPS.get(name,name)}.npz'
    if not os.path.exists(path):return lambda f:False
    from scipy import ndimage as nd
    z=np.load(path);k=z['kind'];x0,y0,st=float(z['x0']),float(z['y0']),float(z['step'])
    ys,xs=np.mgrid[0:k.shape[0],0:k.shape[1]];cx=x0+(xs+.5)*st;cy=y0+(ys+.5)*st
    inside=(cx>=box[0])&(cx<=box[2])&(cy>=box[1])&(cy<=box[3])
    # Grass no wider than a metre between asphalt.
    sliver=nd.binary_closing(k==3,np.ones((3,3)))&(k==0)&inside
    # Open ground between brick paving and a wall.
    brick=np.zeros(k.shape,bool)
    for f in d.get('flats',[]):
        if f['m']!='brick' or 'w' in f:continue
        g=s.Polygon(np.array(f['p']).reshape(-1,2)).buffer(0)
        if g.area<20:continue
        a,b,c,e=g.bounds;i0,i1=int((a-x0)/st),int((c-x0)/st)+1;j0,j1=int((b-y0)/st),int((e-y0)/st)+1
        brick[j0:j1,i0:i1]|=s.contains_xy(g,cx[j0:j1,i0:i1],cy[j0:j1,i0:i1])
    near=nd.distance_transform_edt(~brick)*st;wall=nd.distance_transform_edt(k!=1)*st
    apron=(k==0)&inside&(near<=7)&(wall<=7)&(near+wall<=11)
    soil=np.zeros(k.shape,bool)
    for f in d.get('flats',[]):
        if f['m'] not in('mulch','dirt') and not f.get('raised') or 'w' in f:continue
        g=s.Polygon(np.array(f['p']).reshape(-1,2)).buffer(.2)
        a,b,c,e=g.bounds;i0,i1=max(0,int((a-x0)/st)),int((c-x0)/st)+1;j0,j1=max(0,int((b-y0)/st)),int((e-y0)/st)+1
        soil[j0:j1,i0:i1]|=s.contains_xy(g,cx[j0:j1,i0:i1],cy[j0:j1,i0:i1])
    apron&=~soil&~sliver
    for cells,mat,grow,lift in((sliver,'asphalt',.12,-.004),(apron,'brick',.26,-.006)):
        j,i=np.nonzero(cells)
        if not len(j):continue
        g=s.union_all(s.box(x0+i*st-grow,y0+j*st-grow,x0+(i+1)*st+grow,y0+(j+1)*st+grow)).simplify(.3)
        for part in s.get_parts(g):area(part,mats.index(mat),0,lift,flats)
    # The game's lot paint is masked on everything that is not street.
    mask=inside&~nd.binary_dilation(k==2,np.ones((3,3)))
    j,i=np.nonzero(inside);j0,j1,i0,i1=j.min(),j.max()+1,i.min(),i.max()+1
    MASKS.append((x0+i0*st,y0+j0*st,mask[j0:j1,i0:i1]))
    print(f'{name}: {sliver.sum()*st*st:.0f} m2 of grass slivers paved, {apron.sum()*st*st:.0f} m2 of ground by brick paved')
    wide=nd.binary_dilation(sliver,np.ones((3,3)))
    def gone(f):
        p=np.array(f['p']).reshape(-1,2).mean(0);i,j=int((p[0]-x0)/st),int((p[1]-y0)/st)
        return f['m']=='grass_worn' and 0<=j<k.shape[0] and 0<=i<k.shape[1] and bool(wide[j,i])
    return gone

def main(out,files):
    boxes=[];mouths=[];models=[];mid={};places=[];steps=[];flats=collections.defaultdict(list);bays=[];wires=[];raised=[];notes=collections.Counter()
    mats=list(FLAT)
    for path in files:
        d=json.load(open(path));name=os.path.basename(path)[:-5]
        mp=R+f'town/map/{MAPS.get(name,name)}.npz'
        if os.path.exists(mp) and name=='downtown':ground13_alleys.dress(name,d,np.load(mp),BOXES[name],REC,notes)
        for f in d.get('flats',[]):
            if f['m']=='dirt' and f.get('b')=='wear':f['m']='grit'       # a pothole is broken black top, not garden soil
        for k in d:
            if k not in KNOWN:print(f'{name}: skipping unknown field "{k}" ({len(d[k]) if hasattr(d[k],"__len__") else d[k]} entries)')
        if name=='campus':boxes+=campuswork(name,d,flats,mats,out)
        elif name in BOXES:boxes.append(BOXES[name])
        else:
            xy=np.array([p[1:3] for p in d.get('placements',[])]+[[b['x'],b['y']] for b in d.get('bays',[])])
            if len(xy):boxes.append((*xy.min(0),*xy.max(0)))
        mouths+=d.get('mouths',[])
        meta=d.get('models',{})
        def model(mname,tint,variant=0):
            key=(mname,tint,variant)
            if key in mid:return mid[key]
            m=meta.get(mname,{})
            short=mname.split('/')[-1]
            kind=1 if mname.startswith('game/') else 2 if mname in TREES else 0
            solid=m.get('solid',[]);size=m.get('size',[1,1,1])
            head=struct.pack('<B',len(short))+short.encode()+struct.pack('<BBfffHB',kind,1 if m.get('lie') else 0,*size,LOOSE.get(mname,0),len(solid))
            for b in solid:head+=struct.pack('<ffff',*b)
            body=b''
            if kind==0:
                if mname.startswith('kit/'):f=W+f'geo/out/kit/{short}.npz'
                else:f=R+m.get('file',f'town/{name}/out/models/{mname}.npz')
                z=np.load(f);lods=[{k:z[f'{k}{i}'] for k in('pos','nrm','uv','slot','color','colors')} for i in range(json.loads(str(z['meta']))['lods'])]
                if variant:lods=[scatter(lods[0],variant),scatter(lods[-1],variant)]
                body=mesh(lods[0],0,tint,size[2])+mesh(lods[-1],1,tint,size[2])
            mid[key]=len(models);models.append((mname,solid,head+body));return mid[key]
        P=d.get('placements',[])
        inside=s.points(np.array([p[1:3] for p in P]).reshape(-1,2));i,j=TREE.query(inside,'within');inb=set(i.tolist())
        for n,(mname,x,y,hd,h,sc,seed,flags) in enumerate(P):
            if n in inb:notes[f'inside a building: {mname}']+=1;continue
            if flags.get('wall') in PROT:notes[f'on a protected wall: {mname}']+=1;continue
            solid=meta.get(mname,{}).get('solid',[])
            if solid:
                a=math.radians(hd);fx,fy=math.sin(a),-math.cos(a);rx,ry=math.cos(a),math.sin(a)   # front and the model's +X in map space
                rects=[s.Polygon([(x+rx*u*sc-fx*v*sc,y+ry*u*sc-fy*v*sc) for u,v in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]) for x0,x1,y0,y1 in solid]
                if any(len(NEAR.query(r,'intersects')) for r in rects):notes[f'solid within 1 m of a protected building: {mname}']+=1;continue
            tint=flags.get('accent')
            variant=0
            if mname=='leaves':                      # thin, broken up drifts, not stickers
                if seed%10<6:continue
                variant=1+seed%3;sc*=.55+.35*((seed//7)%100)/100;hd=(seed*37)%360
            m=model(mname,tint if isinstance(tint,str) else None,variant)
            fl=(1 if flags.get('front') else 0)|(2 if flags.get('tree') or mname in TREES else 0)|(4 if flags.get('lie') else 0)
            places.append(struct.pack('<HffffffB',m,x,y,hd,h,sc,(seed%65536)/65536,fl))
        gone=mapwork(name,d,boxes[-1],flats,mats,out) if boxes and name!='campus' else (lambda f:False)
        for key,default in(('fill','asphalt'),('walks','concrete')) if name!='campus' else ():
            for e in d.get(key,[]):
                try:
                    p=np.array(e['p'] if isinstance(e,dict) else e,float).reshape(-1,2)
                    mat=e.get('m',default) if isinstance(e,dict) else default
                    h=e.get('h',.002) if isinstance(e,dict) else .002
                    area(s.Polygon(p).buffer(0),mats.index(mat if mat in FLAT else default),0,h-.002,flats)
                except Exception as err:notes[f'unreadable {key} entry ({type(err).__name__})']+=1
        # plants: the game's own trees and brush, at the layout's height
        for key,flag in(('trees',2),('shrubs',10)):
            for mname,x,y,hd,high,seed in d.get(key,[]):
                entry=(mname,None,0)
                if entry not in mid:
                    head=struct.pack('<B',len(mname))+mname.encode()+struct.pack('<BBfffHB',2,0,1,1,1,0,0)
                    mid[entry]=len(models);models.append((mname,[],head))
                places.append(struct.pack('<HffffffB',mid[entry],x,y,hd,0,high,(seed%65536)/65536,flag))
        off=stairs() if name=='campus' else None
        for f in d.get('flats',[]):
            mat=f['m']
            if off is not None and off.intersects(s.Point(np.array(f['p'],float).reshape(-1,2).mean(0))):notes['flat on a flight the game has']+=1;continue
            if f.get('step') and len(f['p'])>=4:
                steps.append(struct.pack('<BffH',mats.index(mat if mat in FLAT else 'concrete'),f.get('w',.34),f['h'],len(f['p'])//2)+np.array(f['p'],'<f4').tobytes());continue
            if gone(f):notes['grass flat on a paved sliver']+=1;continue
            if mat not in FLAT:notes[f'unknown flat material {mat}']+=1;continue
            flat(f,mats.index(mat),flats,mat)
            if f.get('raised') and 'w' not in f:
                if len(NEAR.query(s.Polygon(np.array(f['p']).reshape(-1,2)).buffer(0).exterior.buffer(.06),'intersects')):notes['planted bed edge within 1 m of a protected building (left flat)']+=1
                else:raised.append(f['p'])
        for b in d.get('bays',[]):
            car=bool(b.get('car'))
            if car:
                a=math.radians(b['heading']);f=np.array((math.sin(a),-math.cos(a)));r=np.array((-f[1],f[0]));c=np.array((b['x'],b['y']))
                if len(NEAR.query(s.Polygon([c+f*u+r*v for u,v in((2.3,.95),(2.3,-.95),(-2.3,-.95),(-2.3,.95))]),'intersects')):car=False;notes['parked car within 1 m of a protected building']+=1
            bays.append(struct.pack('<fffBBH',b['x'],b['y'],b['heading'],1 if car else 0,1 if b.get('kind')=='parallel' else 0,b.get('seed',0)%65536))
        wires+=[struct.pack('<8f',*w) for w in d.get('wires',[])]
    treeless(out,flats,mats)
    # what the merged tile meshes come to, by model: for keeping the frame cost down
    if os.environ.get('GROUND13_TRIS'):
        tri={}
        for i,(mname,solid,blob) in enumerate(models):
            at=1+blob[0]+struct.calcsize('<BBfffHB')+16*len(solid)
            if len(blob)<=at:continue
            n=struct.unpack_from('<I',blob,at)[0]//3;far=struct.unpack_from('<I',blob,at+8+n*3*18)[0]//3
            tri[i]=(n,far,mname)
        total=collections.Counter();farsum=collections.Counter();count=collections.Counter()
        for p in places:
            i=struct.unpack_from('<H',p)[0]
            if i in tri:total[tri[i][2]]+=tri[i][0];farsum[tri[i][2]]+=tri[i][1];count[tri[i][2]]+=1
        print('near',sum(total.values()),'far',sum(farsum.values()))
        for k,v in farsum.most_common(16):print(f'  {k}: {count[k]} x far {v//count[k]} near {total[k]//count[k]}')
    o=bytearray(struct.pack('<II',0x33315247,1))
    o+=struct.pack('<I',len(boxes))+b''.join(struct.pack('<4f',*b) for b in boxes)
    o+=struct.pack('<I',len(mouths))
    for m in mouths:o+=struct.pack('<H',len(m))+np.array(m,'<f4').tobytes()
    o+=struct.pack('<I',len(raised))
    for p in raised:o+=struct.pack('<H',len(p)//2)+np.array(p,'<f4').tobytes()
    o+=struct.pack('<I',len(palette))+b''.join(struct.pack('<BBB',*c) for c in palette)
    o+=struct.pack('<I',len(mats))+b''.join(struct.pack('<BBBB',*rgb(FLAT[m][0]),FLAT[m][1]) for m in mats)
    o+=struct.pack('<I',len(models))+b''.join(m[2] for m in models)
    o+=struct.pack('<I',len(places))+b''.join(places)
    o+=struct.pack('<I',len(flats))
    for (i,j),tris in sorted(flats.items()):
        o+=struct.pack('<hhI',i,j,len(tris))
        for mat,shade,pts in tris:o+=struct.pack('<BB9f',mat,shade,*pts)
    o+=struct.pack('<I',len(bays))+b''.join(bays)
    o+=struct.pack('<I',len(wires))+b''.join(wires)
    o+=struct.pack('<I',len(steps))+b''.join(steps)
    o=struct.pack('<II',0x33315247,2)+zlib.compress(bytes(o[8:]),6)[2:-4]
    open(out,'wb').write(o)
    print(f'{out}: {len(o)/1e6:.2f} MB, {len(models)} models, {len(places)} placements, {sum(map(len,flats.values()))} flat triangles in {len(flats)} tiles, {len(bays)} bays, {len(wires)} wires, {len(mouths)} mouths, {len(raised)} raised beds, {len(palette)} colours')
    for k,v in sorted(notes.items()):print('  dropped',v,k)

PAVED={'asphalt','asphalt_patch','asphalt_old','asphalt_new','concrete','concrete_new','brick','brick_dark','gravel','granite','alley_asphalt','alley_concrete','alley_patch','drain','grit'}
def treeless(out,flats,mats):
    """One mask over all layouts: bit 1 the game's lot paint gives way, bit 2 paved (no game tree or tuft), bit 4 new lawn."""
    from PIL import Image,ImageDraw
    if not MASKS:return
    st=.5
    x0=min(m[0] for m in MASKS);y0=min(m[1] for m in MASKS)
    w=int(round(max(m[0]+m[2].shape[1]*st-x0 for m in MASKS)/st));h=int(round(max(m[1]+m[2].shape[0]*st-y0 for m in MASKS)/st))
    cells=np.zeros((h,w),np.uint8)
    for mx,my,m in MASKS:
        i,j=int(round((mx-x0)/st)),int(round((my-y0)/st));cells[j:j+m.shape[0],i:i+m.shape[1]]|=m.astype(np.uint8)
    def raster(want):
        img=Image.new('1',(w*2,h*2));draw=ImageDraw.Draw(img)
        for tris in flats.values():
            for mat,shade,p in tris:
                if shade!=9 and mats[mat] in want:draw.polygon([((p[k]-x0)/st*2,(p[k+1]-y0)/st*2) for k in(0,3,6)],fill=1,outline=1)
        return np.array(img).reshape(h,2,w,2).mean((1,3))>=.5
    paved=raster(PAVED);lawn=raster({'lawn'})&~paved
    cells|=paved.astype(np.uint8)*2|lawn.astype(np.uint8)*4
    open(os.path.join(os.path.dirname(out),'ground13mask.bin'),'wb').write(struct.pack('<IfffII',0x32333147,x0,y0,st,w,h)+zlib.compress(cells.tobytes(),9)[2:-4])
    print(f'mask: {w}x{h}, {paved.sum()*st*st:.0f} m2 paved, {lawn.sum()*st*st:.0f} m2 new lawn')

SPAN=48
def add(flats,mat,shade,a,b,c):
    """One triangle of (x,y,h); wound so that it faces up on the map (y south) after the game mirrors y."""
    if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0:b,c=c,b
    key=(math.floor((a[0]+b[0]+c[0])/3/SPAN),math.floor((a[1]+b[1]+c[1])/3/SPAN))
    flats[key].append((mat,shade,(*a,*b,*c)))
STEP=1.6
def flat(f,m,flats,mat):
    p=np.array(f['p'],float).reshape(-1,2);h=f['h'];wear=f.get('wear',0)
    shade=min(3,int(wear*4)) if mat in WEARS else 0
    lift=h+(list(FLAT).index(mat)%7)*.0004    # equal heights of different materials must not share a plane
    if 'w' not in f:
        area(s.Polygon(p).buffer(0),m,shade,lift,flats);return
    w=f['w'];curb=f.get('curb');h1=f.get('h1',h)
    seg=np.linalg.norm(np.diff(p,axis=0),axis=1);total=seg.sum()
    if total<1e-3:return
    run=0
    closed=len(p)>2 and np.linalg.norm(p[0]-p[-1])<.05
    for k in range(len(p)-1):
        a,b=p[k],p[k+1];L=seg[k]
        if L<1e-4:continue
        d=(b-a)/L;n=np.array([-d[1],d[0]])*w/2
        ext=d*(w/2 if curb and (k>0 or closed) else 0)
        parts=max(1,int(math.ceil(L/STEP)))
        for i in range(parts):
            u,v=a+(b-a)*i/parts,a+(b-a)*(i+1)/parts
            if i==0:u=u-ext
            za=h+(h1-h)*(run+L*i/parts)/total;zb=h+(h1-h)*(run+L*(i+1)/parts)/total
            if curb:ya,yb=za,zb
            else:ya=yb=lift
            A,B,C,D=(*(u+n),ya),(*(v+n),yb),(*(v-n),yb),(*(u-n),ya)
            add(flats,m,shade,A,B,C);add(flats,m,shade,A,C,D)
            if curb:
                # the two faces of the curb; their winding says which side is seen
                for q0,q1,z0,z1 in ((u+n,v+n,za,zb),(v-n,u-n,zb,za)):
                    P0,P1,P2,P3=(*q0,-.02),(*q1,-.02),(*q1,z1),(*q0,z0)
                    key=(math.floor(q0[0]/SPAN),math.floor(q0[1]/SPAN))
                    flats[key].append((m,9,(*P0,*P1,*P2)));flats[key].append((m,9,(*P0,*P2,*P3)))
        run+=L

if __name__=='__main__':main(sys.argv[1],sys.argv[2:])
