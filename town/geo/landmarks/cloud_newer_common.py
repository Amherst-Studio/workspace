"""Shared by the buildings of the batches newer and newer-2 (not a landmark itself). The roof and wall tools are the ones of the batches
before this one. New here:
 finish()   what lib/landmark.py does for a building with a record, for one without: build, check, save the model and its outline file,
            and compare its roof with scan/<name>.npz when there is one;
 curtain()  a glass wall with real mullions; panels() a wall skin of upright metal or timber panels; canopy(), unit(), railing().
The scan files of these two batches come from the public laser scan of the U.S. Geological Survey of 2024 (3DEP project MA_Western_B24,
public domain), which shows most of what was built after the 2015 scan. Same format: x east, y north, z above the model's floor, centimetres."""
import os,sys,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
from cloud_downtown_3_common import *

NAME,IDS='cloud_newer_common',[]
REVIEW=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','review')

def ground_of(ring,Z):
    """Ground height g(x, y) in record axes from one height per corner of the outline."""
    E=list(zip(ring,ring[1:]+ring[:1],Z,Z[1:]+Z[:1]))
    def g(x,y):
        best=(1e9,0)
        for a,b,p,q_ in E:
            L2=(b[0]-a[0])**2+(b[1]-a[1])**2;t=max(0,min(1,((x-a[0])*(b[0]-a[0])+(y-a[1])*(b[1]-a[1]))/L2));d=math.hypot(x-a[0]-(b[0]-a[0])*t,y-a[1]-(b[1]-a[1])*t)
            if d<best[0]:best=(d,p+(q_-p)*t)
        return best[1]
    return g

def turned_ground(ring,Z,A):
    """The same in the building frame that is turned by A degrees."""
    g=ground_of(ring,Z);a=math.radians(A);c,s=math.cos(a),math.sin(a);return lambda u,v:g(u*c-v*s,u*s+v*c)

def finish(k,folder,source,limit=(24000,2500)):
    """k: globals() of the building's file, with NAME, ORIGIN (map x, y), ZERO (height of the game's ground where the model has z=0),
    RING, GROUND (heights at its corners, above z=0), GONE, build; FOOT, FGROUND: the footprint in the scan where the map's outline is far off."""
    from kit import G
    from mesh import Mesh,save,load
    import check,numpy as np
    n=k['NAME'];ring=[list(map(float,p)) for p in k['RING']];out=[];O=k['ORIGIN']
    for lod in (0,1):m=Mesh(n);k['build'](dict(ring=ring),lod,m,[]);out.append(m)
    f=f'{G}/out/landmarks/{n}.npz';save(f,out,dict(name=n,kind='landmark',style=n,ground=round(sorted(k['GROUND'])[len(ring)//2],2),id=n,origin=list(O),scheme=0,pieces=[],zero=k['ZERO'],ring=ring))
    _,bad,note,T=check.check(f);P=load(f)[1][0]['pos'];lo,hi=P.min(0),P.max(0)
    if T[0]>limit[0] or T[1]>limit[1]:bad.append('too many triangles')
    xs,ys=[p[0] for p in ring],[p[1] for p in ring]
    if lo[0]<min(xs)-6 or hi[0]>max(xs)+6 or lo[1]<min(ys)-6 or hi[1]>max(ys)+6:bad.append('reaches more than 6 m outside its outline')
    print('FAIL' if bad else 'ok  ',n,'triangles',T,'size',*(f'{a:.1f}..{c:.1f}' for a,c in zip(lo,hi)),*['| '+s for s in bad],*['| note: '+s for s in note])
    foot=[list(map(float,p)) for p in k.get('FOOT',ring)];own=Polygon(foot)
    for r in json.load(open(G+'/records/buildings.json')):
        d=(r['origin'][0]-O[0],O[1]-r['origin'][1])
        if abs(d[0])>220 or abs(d[1])>220:continue
        q_=Polygon([(x+d[0],y+d[1]) for x,y in r['ring']]).buffer(0);a=q_.intersection(own).area
        if a>.5 or q_.distance(own)<6:
            print('  ',r['id'],f'overlap {a:.1f} of {q_.area:.0f} m2, distance {q_.distance(own):.1f} m','GONE' if r['id'] in k.get('GONE',()) else '','HAND-MADE' if r.get('protected') else '')
            if r.get('protected') and a>.5:bad.append('touches a hand-made building')
    s=f'{G}/scan/{n}.npz'
    if os.path.exists(s):
        import scan
        D=np.load(s)['p'].astype(np.float32)/100;e,*g=scan.compare(dict(ring=foot),D,load(f)[1][0]['pos'].reshape(-1,3,3));scan.picture(f'{G}/out/shots/{n}-scan.png',n,e,*g);print('  scan of 2024',e)
    os.makedirs(f'{REVIEW}/{folder}',exist_ok=True)
    json.dump(dict(model=n,**({"gone_why":k["GONE_WHY"]} if k.get("GONE_WHY") else {}),origin=list(O),zero=k['ZERO'],ground=[round(z,2) for z in k['GROUND']],outline=ring,outline_source=source,gone=list(k.get('GONE',())),**({'inside':list(k['INSIDE'])} if k.get('INSIDE') else {}),**({'footprint_in_scan':[[round(a,2) for a in p] for p in foot],'footprint_ground':[round(z,2) for z in k['FGROUND']]} if k.get('FOOT') else {})),open(f'{REVIEW}/{folder}/{n}-outline.json','w'),indent=1)
    return bool(bad)

def curtain(f,x0,x1,z0,z1,nx,Z,frame='#3b3f41',glass=('#33474f','#3c525a','#2d4048','#455d64'),y=0.,depth=.12,w=.07,lod=0,seed=0,slot='metal'):
    """Glass wall between x0 and x1 on the plane y (negative = out): nx panes wide, rails at the heights Z."""
    Q=[z0,*[z for z in Z if z0+.2<z<z1-.2],z1]
    if lod:
        f.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],'glass',glass[seed%len(glass)])
        for z in Q[1:-1]:f.poly([(x0,y-.02,z-.1),(x1,y-.02,z-.1),(x1,y-.02,z+.1),(x0,y-.02,z+.1)],slot,frame)
        return
    X=[x0+(x1-x0)*i/nx for i in range(nx+1)]
    for j,(a,b) in enumerate(zip(Q,Q[1:])):
        for i,(p,r) in enumerate(zip(X,X[1:])):f.poly([(p,y,a),(r,y,a),(r,y,b),(p,y,b)],'glass',glass[(i*7+j*3+seed+(i//3)*2)%len(glass)])
    for i,x in enumerate(X):a=min(max(x-w/2,x0),x1-w);f.box(a,a+w,y-depth,max(y,0),z0,z1,slot,frame,'bdu')
    for z in Q:a=min(max(z-w/2,z0),z1-w);f.box(x0+.002,x1-.002,y-depth*.7,max(y,0),a,a+w,slot,frame,'blr')

def panels(f,o,x0,x1,z0,z1,colors,step=.6,slot='metal_panel',d=.05,gap=.012,joints=(),seed=0,floor_=None):
    """Upright panels that stand d out from the wall and stop at the openings o; neighbours differ a little in colour.
    z0, z1: numbers or functions of x. joints: heights where every panel is cut."""
    n=max(1,round((x1-x0)/step));z0_=z0 if callable(z0) else lambda x:z0;z1_=z1 if callable(z1) else lambda x:z1
    X=[x0+(x1-x0)*i/n for i in range(n+1)];cut=[c for q_ in o for c in (q_['x0']-.03,q_['x1']+.03) if x0<c<x1]
    X=sorted([x for x in X if all(abs(x-c)>.13 for c in cut) or x in (X[0],X[-1])]+cut)            # panels end at the openings
    for i,(a,b) in enumerate(zip(X,X[1:])):
        if b-a<.06:continue
        a,b=a+(gap if a not in cut else 0),b-(gap if b not in cut else 0);S_=[(max(z0_(a),z0_(b)),min(z1_(a),z1_(b)))]
        for q_ in o:
            if q_['x0']<b and q_['x1']>a:S_=[t for p,r in S_ for t in ((p,min(r,q_['z0']-.02)),(max(p,q_['z1']+.02),r))]
        for j in joints:S_=[t for p,r in S_ for t in (((p,j-.01),(j+.01,r)) if p+.1<j<r-.1 else ((p,r),))]
        for k,(p,r) in enumerate(S_):
            if r-p>.06:f.box(a,b,-d,0,p,r,slot,colors[(i*7+k*3+seed+(i//4))%len(colors)],'bdu' if r-p>1 else 'b')
        za,zb=z1_(a),z1_(b);top=min(za,zb)                             # a sloping top is closed with a wedge
        if abs(za-zb)>.02 and S_ and S_[-1][1]>top-.01:f.poly([(a,-d,top),(b,-d,top),(b,-d,zb)] if zb>za else [(a,-d,top),(b,-d,top),(a,-d,za)],slot,colors[(i*7+(len(S_)-1)*3+seed+(i//4))%len(colors)])

def canopy(f,x0,x1,d,z,color='#3b3f41',t=.22,slot='metal_panel',rods=False,post=None):
    f.box(x0,x1,-d,0,z,z+t,slot,color,'b')
    if rods:
        for x in (x0+.3,x1-.3):f.tube((x,-d+.2,z+t),(x,-.02,z+t+d*.6),.022,n=5,slot='metal',color=color,caps=False)
    if post is not None:
        for x in (x0+.2,x1-.2):f.box(x-.08,x+.08,-d+.12,-d+.28,post,z,'metal',color,'du')

def unit(m,u0,u1,v0,v1,z0,z1,color='#a4a8a6',lod=0,fans=0,louvre=True):
    """Air handling unit on a roof: a kerb, a casing with louvres, round fans on top."""
    m.box(u0,u1,v0,v1,z0,z1,'metal_panel',color,'d')
    if lod:return
    m.box(u0-.06,u1+.06,v0-.06,v1+.06,z0,z0+.25,'metal','#6f7374','d')
    if louvre:
        n=max(2,int((z1-z0-.7)/.22))
        for i in range(n):
            z=z0+.42+i*.22
            for v,s in ((v0,-1),(v1,1)):m.box(u0+.25,u1-.25,min(v,v+s*.05),max(v,v+s*.05),z,z+.1,'metal','#7d8283','')
    for i in range(fans):u=u0+(u1-u0)*(i+.5)/fans;m.tube((u,(v0+v1)/2,z1),(u,(v0+v1)/2,z1+.22),min(.55,(v1-v0)*.36),n=12,slot='metal',color='#6a6f70')

def railing(m,a,b,z,h=1.05,color='#4a4e50',step=1.5,glass=None,wires=4):
    """Metal rail between two points at one height, with posts and thin rails or a glass pane."""
    L=math.dist(a,b)
    if L<.15:return
    f=Mesh();n=max(1,round(L/step));f.box(0,L,-.025,.025,z+h-.05,z+h,'metal',color,'')
    for i in range(n+1):x=min(max(L*i/n,.025),L-.025);f.box(x-.022,x+.022,-.022,.022,z,z+h-.05,'metal',color,'du')
    if glass:
        for s_ in (1,-1):T=[(.05,-.008*s_,z+.1),(L-.05,-.008*s_,z+.1),(L-.05,-.008*s_,z+h-.1),(.05,-.008*s_,z+h-.1)];f.poly(T if s_>0 else T[::-1],'glass',glass)
    else:
        for i in range(wires):q_=z+.12+(h-.25)*i/max(1,wires-1);f.box(0,L,-.01,.01,q_,q_+.02,'metal',color,'lr')
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def seat_of(corners,zero):
    """SEAT for a building with a record: the game puts z=0 of a model on its own datum (engine/terrain.py: corners and middles of the
    outline), so this is what has to be added to stand the model's z=0 at the height zero. corners: ground heights at the corners."""
    h=list(corners)+[(a+b)/2 for a,b in zip(corners,corners[1:]+corners[:1])];mean=sum(h)/len(h);return round(zero-min(mean+(max(h)-mean)*.6,min(h)+1.35),2)

def flat_window(f,x0,x1,z0,z1,frame='#2f3437',glass='#3d5158',n=2,rail=None,hood=.0,side=0,color=None,slot='metal_panel',lod=0):
    """Cheap window for long walls with hundreds of them: it stands on the wall instead of being cut into it. Dark plate, n panes, and
    a thin metal frame that stands out on top and on one side (side -1 left, 1 right, 2 both)."""
    q(f,x0,x1,z0,z1,.016,frame,'metal')
    if lod:return
    w=(x1-x0-.06)/n
    for i in range(n):
        a,b=x0+.06+i*w,x0+(i+1)*w
        for c,d in ([(z0+.06,z1-.06)] if rail is None else [(z0+.06,z0+rail-.03),(z0+rail+.03,z1-.06)]):q(f,a,b,c,d,.03,glass,'glass')
    if hood:
        c=color or frame;f.box(x0-.05,x1+.05,-hood,0,z1,z1+.06,slot,c,'b')
        for s,x in ((-1,x0-.05),(1,x1)):
            if side in(s,2):f.box(x,x+.05,-hood,0,z0,z1,slot,c,'bdu')

def outline(key,origin):
    """Outline of a building in the map, in metres round origin (map x, y), and the game's ground at its corners (scan/ground-newer-2.json)."""
    C=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scan','ground-newer-2.json')))[key]['corners_x_y_ground']
    return [(round(x-origin[0],2),round(origin[1]-y,2)) for x,y,_ in C],[z for *_,z in C]

def doors(f,x,z0,w=1.9,h=2.45,frame='#2c3033',glass='#4e656d',d=.05):
    """Glass double door in front of a glass wall."""
    f.box(x-w/2,x+w/2,-d-.2,-d,z0,z0+h,'metal',frame,'bd')
    for a,b in ((x-w/2+.08,x-.05),(x+.05,x+w/2-.08)):f.poly([(a,-d-.21,z0+.1),(b,-d-.21,z0+.1),(b,-d-.21,z0+h-.1),(a,-d-.21,z0+h-.1)],'glass',glass)
