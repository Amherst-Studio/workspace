"""Checks the finished rooms (out/*.json, *.npz).  From town/geo: ./run.sh py ../interiors/check.py [room ...]      ends with 'all good' or a list of faults."""
import sys,os,json,math,glob,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from lib import OUT,GEO,NAMES,SLOTS,building,samples
from shapely.geometry import Polygon,Point,LineString,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
from PIL import Image
import hashlib, zlib
from functools import lru_cache
from pathlib import Path
from shapely import contains_xy
from shapely.ops import polygonize
LIMIT=dict(triangles=40000,groups=60,megabytes=24,lights=8,shadows=2)
SEATS=('oak_chair','hall_chair','chair','plain_chair','stool','bench','armchair');TABLES=('table','hall_table','round_table','counter','desk','reading_table')
kind=lambda b:b['of'].split('~')[0].split('@')[0]
def texture_mb(names):
    """As the build machine would pack them: grey BC4 (half a byte a pixel), detail and coloured sheets BC7 (one byte), a third more for the mip chain."""
    n=0
    for t in names:
        f=next(p for p in(f'{H}/tex/{t}.png',f'{GEO}/tex/{t}.png') if os.path.exists(p));w,h=Image.open(f).size;n+=w*h*4/3*(1.5 if os.path.exists(f[:-4]+'_detail.png') else 1)
    return n/1e6
def outer_door(d):
    """Shoots at the outer model from the street at 1.2 m height; returns the recessed stretch around the door and the depth of the wall plane, in the room's frame."""
    f=f"{GEO}/out/landmarks/{d['record']}.npz"
    if not os.path.exists(f):return None
    z=np.load(f);P=z['pos0'].reshape(-1,3,3).astype(float);b=building(d['record']);p=d['place'];a=math.radians(p['heading']);c,s=math.cos(a),math.sin(a);e=P[...,0]+b['origin'][0]-p['x'];n=P[...,1]-(b['origin'][1]-p['y']);T=np.stack((e*c-n*s,e*s+n*c,P[...,2]-p['floor']),-1)
    X=np.arange(-2.5,2.5,.02);near=np.full(len(X),9.)
    A,B,C=T[:,0],T[:,1],T[:,2];N=np.cross(B-A,C-A);k=(abs(N[:,1])>1e-9)&(N[:,1]<0)&(T[:,:,1].min(1)>-.6)
    for a_,b_,c_,n_ in zip(A[k],B[k],C[k],N[k]):
        y=a_[1]-((X-a_[0])*n_[0]+(1.2-a_[2])*n_[2])/n_[1];Q=np.c_[X,y,np.full(len(X),1.2)];i=lambda p,q:np.einsum('ij,j->i',np.cross(q-p,Q-p),n_)>=-1e-9;m=i(a_,b_)&i(b_,c_)&i(c_,a_)&(y>-.6);near[m]=np.minimum(near[m],y[m])
    wall=np.median(near[near<.06]) if (near<.06).any() else 9;deep=near>wall+.03;m=len(X)//2
    if not deep[m]:deep=near<wall-.03                                      # a door that stands proud of the wall
    if not deep[m]:return wall,0,0
    i=j=m
    while i>0 and deep[i-1]:i-=1
    while j<len(X)-1 and deep[j+1]:j+=1
    return float(wall),float(X[i]),float(X[j])
def hit(d,e,z=1.2):
    """Depth of the first face of the outer model seen from outside, over the width of a street door or window, relative to the point e (map x,y,heading in,floor,width)."""
    q=np.load(f"{GEO}/out/landmarks/{d['record']}.npz")['pos0'].reshape(-1,3,3).astype(float);b=building(d['record']);a=math.radians(e['heading']);c,s=math.cos(a),math.sin(a);E=q[...,0]+b['origin'][0]-e['x'];n=q[...,1]-(b['origin'][1]-e['y']);A,B,C=np.moveaxis(np.stack((E*c-n*s,E*s+n*c,q[...,2]-e.get('floor',0)),-1),1,0);o=[]
    N=np.cross(B-A,C-A);k=abs(N[:,1])>1e-9;A,B,C,N=A[k],B[k],C[k],N[k]
    for x in np.linspace(-.35,.35,9)*e['width']:
        y=A[:,1]-((x-A[:,0])*N[:,0]+(z-A[:,2])*N[:,2])/N[:,1];Q=np.c_[np.full(len(y),x),y,np.full(len(y),z)];i=lambda p,r:(np.cross(r-p,Q-p)*N).sum(1)>=-1e-9;m=i(A,B)&i(B,C)&i(C,A)&(y>-.7);o.append(y[m].min() if m.any() else 9)
    return o
# The world packet and the landmark archive use different coordinates. The
# former contains the original downtown and mall meshes, in map/world metres.
# The latter contains the record replacements in building-local coordinates.
WORKSPACE = Path(H).parents[1]
WORLD = 'Unity/Assets/StreamingAssets/Amherst'
CIVIC = {'toa-9484': -19, 'toa-9631': -6}   # walkable stone surfaces in the packet
DEPOT, WALMART, MALL = 'ma-113334_901587', 'ma-113143_900839', 'ma-113698_901191'


@lru_cache(None)
def locked_asset(name):
    path = Path(os.environ.get('AMHERST_WORLD_DIR', WORKSPACE / WORLD)) / name
    if not path.is_file():
        raise ValueError(f'missing {name}, stage the workspace assets or set AMHERST_WORLD_DIR')
    lock = json.loads((WORKSPACE / 'asset-lock.json').read_text())
    key = f'{WORLD}/{name}'
    expected = {item['files'][key] for item in lock.values() if key in item['files']}
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b''):
            sha.update(chunk)
    if sha.hexdigest() not in expected:
        raise ValueError(f'{name} does not match the workspace asset lock')
    return path


def world_faces(place):
    cell = f"{math.floor(place['x']/144)},{math.floor(place['y']/144)}"
    start, length = json.loads(locked_asset('index.bin').read_text())[cell][:2]
    with locked_asset('world.bin').open('rb') as stream:
        stream.seek(start)
        raw = zlib.decompress(stream.read(length))
    # Skip the metadata and the 288-square surface map, then read the near
    # mesh and its parallel material/UV stream (same layout as belfry.mjs).
    offset = 4 + int.from_bytes(raw[:4], 'little') + 288 * 288 * 4
    xyz, colors = np.frombuffer(raw, '<f4', offset=offset).reshape(2, -1, 3, 3)
    x, up, south = xyz.astype(float).transpose(2, 0, 1)
    a = math.radians(place['heading'])
    c, s = math.cos(a), math.sin(a)
    x, north = x - place['x'], place['y'] - south
    return np.stack((x*c-north*s, x*s+north*c, up), axis=2), colors[:, 0, 0]


def civic_entry(d):
    """Check the actual stone landing and the lower door panels over it."""
    faces, tags = world_faces(d['place'])
    faces[:, :, 2] -= d['place']['floor']
    half = d['door']['width'] / 2
    low, high = faces.min(axis=1), faces.max(axis=1)
    treads = faces[(tags == CIVIC[d['record']]) & (abs(faces[:, :, 2]).max(axis=1) < .02)]
    surface = unary_union([Polygon(t[:, :2]) for t in treads])
    if not surface.covers(box(-half, -.7, half, 0)):
        raise ValueError('threshold is not on the upper landing of the world mesh')
    # Capture only opposing, full-height front/back panel faces. The Town
    # Hall opens through the middle pair of a four-panel oak surround.
    panels = ((abs(low[:, 2]) < .03) & (high[:, 2] > 1.6) &
              (high[:, 1]-low[:, 1] < .01) & (abs(low[:, 1]) < .1) &
              (low[:, 0] >= -half-.1) & (high[:, 0] <= half+.1) &
              (high[:, 0]-low[:, 0] > .4))
    for sign in (-1, 1):
        strips = [LineString([(a, 0), (b, 0)]) for a, b in
                  zip(low[panels & (sign*low[:, 1] > 0), 0],
                      high[panels & (sign*low[:, 1] > 0), 0])]
        if not unary_union(strips).buffer(.01).covers(LineString([(-half, 0), (half, 0)])):
            raise ValueError('door does not span the original panels over the landing')
    return f"world landing {d['place']['floor']:.3f} m, panel edges {low[panels,0].min():.3f}..{high[panels,0].max():.3f} m"


def mall_entry(d):
    """Match the new opening to the slanting wall of the packed mall."""
    faces, _ = world_faces(d['place'])
    half = d['door']['width']/2
    # The original mall's lower wall panels extend to -50 m. Intersect the
    # panel at the two jambs, not just the midpoint of its sloping edge.
    walls = faces[(faces[:, :, 2].min(1) == -50) & (faces[:, :, 2].max(1) > -43)]
    for wall in walls:
        x, y = np.unique(wall[:, :2], axis=0).T
        if len(x) == 2 and x[0] <= -half and x[1] >= half:
            depth = np.interp([-half, 0, half], x, y)
            if max(abs(depth)) <= .1:
                return 'world wall at jambs and center ' + ', '.join(f'{v:+.3f}' for v in depth) + ' m'
    raise ValueError('opening does not fit the exterior mall wall at both jambs')


def landmark(d):
    with np.load(f"{GEO}/out/landmarks/{d['record']}.npz") as z:
        return z['pos0'].reshape(-1, 3, 3).astype(float), z['slot0'][::3]


def foundation(faces):
    """Closed wall circuit below the glazing, independent of roof overhangs."""
    z = -.5
    cuts = faces[(faces[:, :, 2].min(1) < z) & (faces[:, :, 2].max(1) > z)]
    segments = []
    for tri in cuts:
        pair = [tuple(np.round((a+(b-a)*((z-a[2])/(b[2]-a[2])))[:2], 3))
                for a, b in zip(tri, np.roll(tri, -1, axis=0)) if (a[2] < z) != (b[2] < z)]
        if len(pair) == 2 and pair[0] != pair[1]:
            segments.append(LineString(pair))
    return max(polygonize(unary_union(segments)), key=lambda p: p.area)


def sliding_entry(d):
    # outer_door measures the entire glass bay including fixed sidelights.
    # Measure the moving opening against its metal overhead track instead.
    bay = outer_door(d)
    frames, slots = landmark(d)
    place = d['place']
    ox, oy = building(d['record'])['origin']
    a = math.radians(place['heading'])
    c, s = math.cos(a), math.sin(a)
    x, y, z = frames[slots == 14].transpose(2, 0, 1)  # geo/lib/mesh.py metal
    x, y = x + ox-place['x'], y + place['y']-oy
    x, y = x*c-y*s, x*s+y*c
    half = d['door']['width']/2
    h = place['floor'] + d['door']['height']
    track = (abs(z.min(1)-h) < .1) & (abs(y).max(1) < .15) & (x.min(1) < 0) & (x.max(1) > 0)
    if not track.any() or abs(bay[0]) > .1 or abs(bay[1]+bay[2]) > .1:
        raise ValueError('missing or off-center sliding bay/track on the facade')
    left, right = x[track].min(), x[track].max()
    if d['record'] == WALMART:
        # The two 1 m leaf frames share a header spanning the opening.
        if max(abs(left+half), abs(right-half)) > .1:
            raise ValueError('door edges disagree with the paired leaf frames')
    else:
        # Depot has a continuous header across the full glazed bay. Check
        # the centered opening is within it and both ends meet the bay.
        if max(abs(left-bay[1]), abs(right-bay[2])) > .1 or min(-left, right) < half:
            raise ValueError('sliding door does not fit under the glazing header')
    return f'glazing {bay[1]:.2f}..{bay[2]:.2f} m, header {left:.2f}..{right:.2f} m'


def scanned_height(d, footprint):
    """Use local roof evidence when the parcel record has no height."""
    if d['record'] == MALL:
        # The mall wing survey has absolute elevations. Convert with the
        # entrance ground grid from the same packet (6 m, 5 cm units).
        p = d['place']
        grid = np.memmap(locked_asset('survey.bin'), mode='r', dtype='<i2', shape=(3900, 5500))
        u, v = (p['x']+10800)/6, (p['y']+9300)/6
        ground = .05 * (np.array([1-v%1, v%1]) @ grid[int(v):int(v)+2, int(u):int(u)+2]
                        @ np.array([1-u%1, u%1]))
        data = json.loads((WORKSPACE/'src/hadley.json').read_text())
        x, y, a = data['frame']
        ox, oy = building(d['record'])['origin']
        c, s = math.cos(a), math.sin(a)
        heights = []
        for wing in data['wings'].values():
            shape = Polygon([(x-ox+c*i-s*j, oy-y-s*i-c*j) for i, j in wing['p']])
            if wing['n'] and shape.intersection(footprint).area > .05:
                heights.append(wing['roof'] - ground)
        return min(heights)
    with np.load(f"{GEO}/scan/{d['record']}.npz") as z:
        points = z['p'].astype(float) / 100
    points = points[contains_xy(footprint, points[:, 0], points[:, 1])]
    # Lowest median 4 m roof patch. Require 16 returns to keep isolated
    # ground or edge hits out. The separate mesh test covers the entire area.
    _, ids, counts = np.unique(np.floor(points[:, :2]/4), axis=0,
                               return_inverse=True, return_counts=True)
    groups = np.split(points[ids.ravel().argsort(), 2], counts.cumsum()[:-1])
    return min(np.median(group) for group in groups if len(group) >= 16)


def modeled_cover(d, footprint):
    """Area outside the projection of exterior surfaces above the ceiling.

    A projecting vestibule can be missing from the cadastral polygon. This
    cross-check is independent of the survey and cannot certify wall fit.
    """
    path = f"{GEO}/out/landmarks/{d['record']}.npz"
    if not os.path.isfile(path):
        return None
    faces, slots = landmark(d)
    # Only roofs and their metal caps can provide overhead coverage.
    faces = faces[(slots >= 10) & (slots <= 14)]
    ceiling = d['place']['floor'] + d['height']
    faces = faces[faces[:, :, 2].min(axis=1) >= ceiling]
    projected = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])[:, 2]
    cover = unary_union([Polygon(t[:, :2]) for t in faces[abs(projected) > .01]])
    return footprint.difference(cover.buffer(.05)).area

def check(name):
    d=json.load(open(f'{OUT}/{name}.json'));bad=[];notes=[];say=lambda *a:bad.append(' '.join(map(str,a)));out=Polygon(d['outline']);B=d['budget'];mb=texture_mb(B['textures'])
    tri=len(np.load(f'{OUT}/{name}.npz')['pos0'])//3+sum(len(np.load(f'{OUT}/models/{i[0]}.npz')['pos0'])//3 for i in d['instances'])
    for k,v in(('triangles',tri),('groups',B['groups']),('megabytes',mb),('lights',len(d['lights'])),('shadows',sum(l['shadow'] for l in d['lights']))):
        if v>LIMIT[k]:say(k,round(v,1),'over',LIMIT[k])
    F=[(b,translate(rotate(box(-b['hx'],-b['hy'],b['hx'],b['hy']),b['yaw'],origin=(0,0)),b['x'],b['y'])) for b in d['boxes']]
    for i,(b,p) in enumerate(F):
        o=p.difference(out.buffer(.02)).area
        if o>.004:say(kind(b),'at',b['x'],b['y'],'stands',round(o,3),'m2 outside the walls')
        for c,q in F[i+1:]:
            if min(b['z1'],c['z1'])-max(b['z0'],c['z0'])<.015 or not p.intersects(q):continue
            g=p.intersection(q);r=g.minimum_rotated_rectangle
            if g.area<.0015:continue
            e=list(r.exterior.coords);t=min(math.dist(e[0],e[1]),math.dist(e[1],e[2]));k={kind(b),kind(c)};tuck=k&set(SEATS) and k&set(TABLES)
            if t>(.3 if tuck else .015):say(kind(b),'and',kind(c),'overlap by',round(t,3),'m at',round(g.centroid.x,2),round(g.centroid.y,2))
    w=Polygon(d['walk']['outer'],d['walk']['holes']);far=lambda x,y:w.distance(Point(x,y))
    sit=[s for s in d['spots'] if s['kind']=='sit'];ok=[s for s in sit if far(s['x'],s['y'])<=.75]
    for _ in range(4):ok+=[s for s in sit if s not in ok and any(math.hypot(s['x']-o['x'],s['y']-o['y'])<.75 and s['yaw']==o['yaw'] for o in ok)]      # slide along the bench
    for s in d['spots']:
        t=far(s['x'],s['y'])
        if s['kind']=='sit':
            if s not in ok:say('seat at',s['x'],s['y'],'cannot be reached, nearest floor',round(t,2),'m')
        elif t>.03:say(s['kind'],'spot at',s['x'],s['y'],'cannot be reached, nearest floor',round(t,2),'m')
    for a in d['actions']:
        if far(a['x'],a['y'])>.03:say('action',a['do'],a['label'],'stands',round(far(a['x'],a['y']),2),'m off the floor')
    look=lambda s:(math.sin(math.radians(s['yaw'])),-math.cos(math.radians(s['yaw'])))
    for s in [q for q in d['spots'] if q['kind']=='stand' and q.get('does')!='queue']+d['actions']:                         # something to look at in front
        q=LineString([(s['x'],s['y']),(s['x']+1.9*look(s)[0],s['y']+1.9*look(s)[1])])
        if out.contains(q) and not any(p.intersects(q) for b,p in F):say(s.get('does') or s.get('label'),'at',s['x'],s['y'],'looks at nothing')
    A=[s for s in d['spots'] if s.get('does') in('till','desk') and s['who']=='staff'];C=[s for s in d['spots'] if s.get('does') in('order','desk') and s['who']!='staff']+[a for a in d['actions'] if a['do'] in('buy','return')]
    for s in A:
        for c in C:
            v=np.array([c['x']-s['x'],c['y']-s['y']]);v=v/np.hypot(*v)
            if v@look(s)<.4 or v@look(c)>-.4:say('staff at',s['x'],s['y'],'and customer at',c['x'],c['y'],'do not face each other')
    for b,p in F:
        if kind(b) in('shelf','bookcase','book_table','counter','pastry_case') and w.distance(p)>.75:say(kind(b),'at',b['x'],b['y'],'cannot be reached')
    if far(d['spawn']['x'],d['spawn']['y'])>.01:say('spawn point is blocked')
    # ---- the door against the building
    b=building(d['record']);pl=d['place'];a=math.radians(pl['heading']);R=[np.array(p,float) for p in b['ring']];q=np.array([pl['x']-b['origin'][0],b['origin'][1]-pl['y']]);f=np.array([math.sin(a),math.cos(a)]);wd=d['door']['width'];note=''
    od=outer_door(d) if d['access'].get('measured') and not d.get('entry') else None
    if d.get('entry'):                                                                               # a room high up, reached by lift: its street doors are checked instead
        for e in d['entry']:
            y=hit(d,e);t=float(np.median(y));note+=f"entry {e['name']} glass {t:+.2f} m; "
            if abs(t)>.1:say('entry',e['name'],'is not on the glass of the outer model:',round(t,2))
        for w_ in d['outer_windows']:
            y=hit(d,dict(d['place'],x=pl['x']+w_['x']*math.cos(a),y=pl['y']+w_['x']*math.sin(a),width=w_['width']),(w_['z0']+w_['z1'])/2);t=float(np.median(y))
            if abs(t-w_['glass'])>.1:say('window at',w_['x'],'is not where the outer model has its glass:',round(t,2))
        note+=f"{len(d['outer_windows'])} windows on the outer glass"
    elif d['access']['way'] == 'walk' and d['record'] in (*CIVIC, MALL, DEPOT, WALMART):
        try:
            if d['record'] in CIVIC:
                note = civic_entry(d)
            elif d['record'] == MALL:
                note = mall_entry(d)
            else:
                note = sliding_entry(d)
        except (OSError, ValueError, KeyError, zlib.error) as error:
            say('cannot verify exterior door:', error)
    elif od:
        note=f"outer door {od[1]:.2f}..{od[2]:.2f} m, wall plane {od[0]:+.2f} m"
        if abs(od[0])>.1 or max(abs(od[1]+wd/2),abs(od[2]-wd/2))>.1:say('door does not match the outer model:',note,'room',-wd/2,wd/2)
    else:
        t=[]
        for u,v in zip(R,R[1:]+R[:1]):
            e=(v-u)/np.hypot(*(v-u));m=np.array([-e[1],e[0]]);s=(q-u)@e
            if abs(m@f)>.985 and wd/2<=s<=np.hypot(*(v-u))-wd/2:t.append(abs((q-u)@m))
        note=f"on the surveyed outline, off by {min(t):.2f} m" if t else 'no outline wall here'
        if not t or min(t)>.1:say('door',note)
    c,s=math.cos(a),math.sin(a);W=Polygon([(q[0]+x*c+y*s,q[1]-x*s+y*c) for x,y in d['outline']])
    if d.get('porch'):                                                                               # a glazed porch the survey does not hold: allowed where the outer model has its glass
        e=d['porch'];t=[y for z_ in(1.0,2.6) for y in hit(d,dict(pl,width=2*e['half']),z_)];note+=f", porch glass {np.median(t):+.2f} m"
        if max(abs(y) for y in t)>.2:say('the outer model has no glass porch here:',np.round(t,2).tolist())
        W=W.difference(Polygon([(q[0]+x*c+y*s,q[1]-x*s+y*c) for x,y in((-e['half'],-.1),(e['half'],-.1),(e['half'],e['depth']),(-e['half'],e['depth']))]))
    boundary = unary_union([Polygon(q) for q in [b['ring']]+(b.get('porches') or [])])
    if d['record'] == DEPOT:
        try:
            boundary = foundation(landmark(d)[0])
            notes.append(f'{W.difference(boundary).area:.2f} m2 beyond the detailed foundation')
        except (OSError, ValueError, KeyError) as error:
            say('cannot verify detailed foundation:', error)
    o=W.difference(boundary.buffer(.05)).area
    if o>.05:say('room reaches',round(o,2),'m2 outside the building outline')
    for f in glob.glob(GEO+'/out/landmarks/*.npz'):                                                  # neighbours whose stairs or signs reach into the room
        i=os.path.basename(f)[:-4];n=building(i) if i!=d['record'] else None
        if not n or math.dist(n['origin'],(pl['x'],pl['y']))>60:continue
        t=samples(np.load(f)['pos0'].reshape(-1,3,3));X=t[...,0]+n['origin'][0]-pl['x'];Y=t[...,1]-(n['origin'][1]-pl['y']);x,y,z_=X*c-Y*s,X*s+Y*c,t[...,2]-pl['floor'];O=np.array(d['outline']);k,h=np.where((z_>.05)&(z_<d['height']-.02)&(x>O[:,0].min()+.02)&(x<O[:,0].max()-.02)&(y>.05)&(y<O[:,1].max()-.02))
        j=np.array([out.contains(Point(x[a],y[a])) for a in zip(k,h)],bool)
        if j.any():notes.append(f"{len(set(k[j]))} faces of the neighbour {i} reach into the room around x {x[k,h][j].mean():.1f}, y {y[k,h][j].mean():.1f}, z {z_[k,h][j].mean():.1f}: hide them while the player is inside")
    if b.get('height') is None:
        try:
            height = scanned_height(d, W)
            notes.append(f'surveyed roof {height:.2f} m, room top {pl["floor"] + d["height"]:.2f} m')
            if not np.isfinite(height) or pl['floor'] + d['height'] > height:
                say('ceiling rises above the local roof survey')
        except (OSError, ValueError, KeyError) as error:
            say('cannot verify surveyed height:', error)
        uncovered = modeled_cover(d, W)
        if uncovered is None:
            say('missing exterior model for overhead cover check')
        else:
            notes.append(f'{uncovered:.2f} m2 without modeled overhead cover at ceiling height')
            if uncovered > .05:say('ceiling extends beyond the modeled roof')
    elif d['place']['floor']+d['height']>b['height']:say('room is higher than the building')
    if len(d['stories'])<3:say('fewer than three story things')
    if len(d['views'])!=4:say('not four pictures')
    for k in('hours','sound','spawn','kind','title'):
        if not d.get(k):say('missing',k)
    z=np.load(f'{OUT}/{name}.npz')
    if 'ao0' not in z.files:say('shade is not baked')
    print(f"{name:10s} {tri:6d} triangles  {B['groups']:2d} groups  {mb:4.1f} MB  {len(d['lights'])} lights  {sum(s['kind']=='sit' for s in d['spots']):2d} seats  {w.area:5.1f} m2 to walk  door {d['access']['way']}, {note}")
    for x in notes:print('   note ',x)
    for x in bad:print('   FAULT',x)
    return bad
if __name__=='__main__':
    R=sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(OUT+'/*.json'));n=sum(len(check(r)) for r in R);print('all good' if not n else f'{n} faults');sys.exit(bool(n))
