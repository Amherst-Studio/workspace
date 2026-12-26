"""Pictures of a room, and the baked shade. Run from town/geo:
  ./run.sh blender ../interiors/render.py bake lookout                    corner shade into out/<room>.npz and out/models (array ao0, 0..255)
  ./run.sh blender ../interiors/render.py view lookout OUT.jpg [view name] [width] [samples] [time: day|dusk|night]
Cycles with the lights of the JSON and daylight through the windows. The real neighbours stand outside (models of town/geo/out/landmarks, else plain blocks)."""
import bpy,sys,os,json,math,numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import lib
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[-3:]
def load(p):
    z=np.load(p);return {k[:-1]:z[k] for k in z.files if k.endswith('0')},json.loads(str(z['meta']))
def bake(room):
    d=json.load(open(f'{lib.OUT}/{room}.json'));R,_=load(f'{lib.OUT}/{room}.npz');M={i[0]:load(f'{lib.OUT}/models/{i[0]}.npz')[0] for i in d['instances']};bad={lib.NAMES.index(k) for k in('pane','decal','glow')}
    def solid(g):s=np.repeat(~np.isin(g['slot'][::3],list(bad)),3);return g['pos'][s]
    P=[solid(R)]
    for i,x,y,z,yaw,sc in d['instances']:a=math.radians(yaw);c,s=math.cos(a),math.sin(a);q=solid(M[i])*sc;P.append(np.c_[q[:,0]*c-q[:,1]*s+x,q[:,0]*s+q[:,1]*c+y,q[:,2]+z])
    P=np.concatenate(P)
    n=48;g=(np.arange(n)+.5)/n;ph=np.arange(n)*2.399963;r=np.sqrt(g);D=np.c_[r*np.cos(ph),r*np.sin(ph),np.sqrt(1-g)]
    def ao(g,tree,far):
        flat={lib.NAMES.index(k) for k in('plaster','tile','brick','tin','concrete')}                 # big faces start their rays above skirtings and frames
        K=np.round(np.c_[g['pos']*200,g['nrm']*8]).astype(int);_,first,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);cen=np.repeat(g['pos'].reshape(-1,3,3).mean(1),3,0);out=np.empty(len(first))
        for k,i in enumerate(first):
            N=g['nrm'][i];p=g['pos'][i]*.97+cen[i]*.03+N*(.05 if g['slot'][i] in flat and far>.5 else .006);u=np.cross(N,[0,0,1] if abs(N[2])<.9 else [1,0,0]);u/=np.linalg.norm(u);w=np.cross(N,u);o=Vector(p.tolist());h=0
            for q in(D[:,:1]*u+D[:,1:2]*w+D[:,2:]*N).tolist():
                t=tree.ray_cast(o,q,far)[3]
                if t is not None:h+=1-.75*t/far
            out[k]=1-h/n
        return np.uint8(np.clip(out,0,1)*255)[inv.ravel()]
    def put(p,g,a):z=dict(np.load(p));z['ao0']=a;np.savez_compressed(p,**z)
    T=lambda P:BVHTree.FromPolygons(P.tolist(),np.arange(len(P)).reshape(-1,3).tolist());a=ao(R,T(P),.8);put(f'{lib.OUT}/{room}.npz',R,a)
    for i,g in M.items():put(f'{lib.OUT}/models/{i}.npz',g,ao(g,T(solid(g)),.4))
    print('saved shade: room mean',round(float(a.mean()/255),2))
# ---------------------------------------------------------------- pictures
def srgb(c):return tuple(int(c[i:i+2],16)/255 for i in(1,3,5))
def material(slot,room,boost):
    tex,sm,me,*al=lib.SLOTS[slot];al=al[0] if al else 1;m=bpy.data.materials.new(slot);m.use_nodes=True;n,l=m.node_tree.nodes,m.node_tree.links;b=n['Principled BSDF'];at=n.new('ShaderNodeVertexColor');at.layer_name='col';ga=n.new('ShaderNodeGamma');ga.inputs[1].default_value=2.2
    def img(f,raw=True):t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f,check_existing=True);t.image.colorspace_settings.name='Non-Color' if raw else 'sRGB';t.image.alpha_mode='CHANNEL_PACKED';return t
    rough=1-sm;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=me;src=at.outputs[0]
    if slot in('print','sign','decal'):
        t=img(f"{H}/tex/{'sign_'+room if slot=='sign' else slot}.png");x=n.new('ShaderNodeMixRGB');x.blend_type='MULTIPLY';x.inputs[0].default_value=1;l.new(at.outputs[0],x.inputs[1]);l.new(t.outputs[0],x.inputs[2]);src=x.outputs[0]
        if slot=='decal':l.new(t.outputs[1],b.inputs['Alpha'])
    elif tex:
        base=f'{H}/tex/{tex}' if os.path.exists(f'{H}/tex/{tex}.png') else f'{lib.GEO}/tex/{tex}';t=img(base+'.png');x=n.new('ShaderNodeMixRGB');x.blend_type='OVERLAY';x.inputs[0].default_value=al;l.new(at.outputs[0],x.inputs[1]);l.new(t.outputs[0],x.inputs[2]);src=x.outputs[0]
        d=img(base+'_detail.png');se=n.new('ShaderNodeSeparateColor');l.new(d.outputs[0],se.inputs[0]);co=n.new('ShaderNodeCombineColor');l.new(d.outputs[1],co.inputs[0]);l.new(se.outputs[1],co.inputs[1]);co.inputs[2].default_value=1;nm=n.new('ShaderNodeNormalMap');nm.uv_map='uv';nm.inputs[0].default_value=.8*al;l.new(co.outputs[0],nm.inputs[1]);l.new(nm.outputs[0],b.inputs['Normal'])
        k=n.new('ShaderNodeMath');k.operation='MULTIPLY_ADD';l.new(se.outputs[2],k.inputs[0]);k.inputs[1].default_value=-2*sm;k.inputs[2].default_value=1;k.use_clamp=True;l.new(k.outputs[0],b.inputs['Roughness'])
    l.new(src,ga.inputs[0]);l.new(ga.outputs[0],b.inputs['Base Color'])
    if slot=='glow':l.new(ga.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=boost
    if slot=='pane':
        o=n['Material Output'];tr=n.new('ShaderNodeBsdfTransparent');gl=n.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.02;fr=n.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.45;mx=n.new('ShaderNodeMixShader');lp=n.new('ShaderNodeLightPath');q=n.new('ShaderNodeMath');q.operation='MULTIPLY';l.new(fr.outputs[0],q.inputs[0]);l.new(lp.outputs['Is Camera Ray'],q.inputs[1]);l.new(q.outputs[0],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(gl.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0]);tr.inputs[0].default_value=(.93,.95,.94,1)
    return m
def mesh(name,g,mats,slots):
    P=g['pos'];me=bpy.data.meshes.new(name);k=len(P)//3;me.vertices.add(len(P));me.vertices.foreach_set('co',P.ravel());me.loops.add(len(P));me.loops.foreach_set('vertex_index',np.arange(len(P)));me.polygons.add(k);me.polygons.foreach_set('loop_start',np.arange(k)*3)
    uv=me.uv_layers.new(name='uv');uv.data.foreach_set('uv',g['uv'].ravel());c=me.color_attributes.new('col','FLOAT_COLOR','CORNER');T=np.array([srgb(str(x)) for x in g['colors']]) if 'colors' in g else None;C=T[g['color']]
    if 'ao' in g:C=C*(.45+.55*(g['ao'][:,None]/255))**.7
    c.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel());s=g['slot'][::3];u=sorted(set(s.tolist()))
    for q in u:me.materials.append(mats[slots[q]])
    me.polygons.foreach_set('material_index',np.searchsorted(u,s).astype(np.int32));me.update();me.normals_split_custom_set(g['nrm'].tolist());return me
def look(eye,aim):return Matrix.Translation(eye)@(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_matrix().to_4x4()
def valley(m,R,z):
    """What one sees from high up, for the pictures only: fields, woods and the hills to the west. In the game the real map stands there."""
    F=['#5a5c34','#6e6a3c','#4c5630','#7a7046','#48502c'];S=240
    for i in range(-14,14):
        for j in range(-26,1):
            k=min(1,-j*S/6500);m.poly([(i*S,j*S-S,z),(i*S+S,j*S-S,z),(i*S+S,j*S,z),(i*S,j*S,z)],'paint',lib.mix(R.choice(F),'#a9b8c4',k))
    for i in range(5200):
        y=-60-3600*R.random()**1.7;x=R.uniform(-1,1)*(80-y*.8);r=R.uniform(4,9)*(1-y/2600);h=r*R.uniform(1.2,1.9);c=lib.mix(lib.shade(R.choice(['#a85a28','#b8792a','#8a3f22','#6b6a34','#4a5a30','#4a5a30']),R.uniform(.5,.75)),'#7f93a6',min(.75,-y/4600));N=[(q,h*g,r*w) for q,(g,w) in enumerate(((.12,.55),(.4,1),(.72,.78)))];P=[[(x+w*math.cos(a*1.047+x+q),y+w*math.sin(a*1.047+x+q),z+g) for a in range(7)] for q,g,w in N]
        for a in range(6):[m.poly([P[q][a],P[q][a+1],P[q+1][a+1],P[q+1][a]],'paint',lib.shade(c,(.6,.95)[q]),True) for q in(0,1)];m.poly([P[2][a],P[2][a+1],(x,y,z+h)],'paint',lib.shade(c,1.12),True)
    for d,h0,c in((-6300,230,'#8d9db0'),(-5000,130,'#7f8f98')):                 # two lines of hills
        n=70;H=[h0*(.55+.3*math.sin(i*.31+d)+.18*math.sin(i*.83+d*.7)+.06*R.random()) for i in range(n+1)]
        for i in range(n):x0,x1=(-1+2*i/n)*5600,(-1+2*(i+1)/n)*5600;m.poly([(x1,d,z),(x0,d,z),(x0,d,z+H[i]+40),(x1,d,z+H[i+1]+40)],'glow' if 0 else 'paint',c)
def scene(room,when,own):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';d=json.load(open(f'{lib.OUT}/{room}.json'));night={'day':0,'dusk':1,'night':2}[when]
    mats={k:material(k,room,(3,5,6)[night]) for k in lib.NAMES};new=lambda n,m:(lambda o:(S.collection.objects.link(o),o)[1])(bpy.data.objects.new(n,m))
    g,me=load(f'{lib.OUT}/{room}.npz');z=np.load(f'{lib.OUT}/{room}.npz');g['colors']=z['colors0'];new(room,mesh(room,g,mats,me['slots']));K={}
    for i,x,y,zz,yaw,sc in d['instances']:
        if i not in K:g,me=load(f'{lib.OUT}/models/{i}.npz');K[i]=mesh(i,g,mats,me['slots'])
        o=new(i,K[i]);o.matrix_world=Matrix.Translation((x,y,zz))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Scale(sc,4)
    for q in d['lights']:
        L=bpy.data.lights.new('l','SPOT' if q['cone'] else 'POINT');L.energy=q['lumen']/13;L.color=[c**2.2 for c in q['color']];L.shadow_soft_size=q['size'];o=new('l',L);o.visible_glossy=q['size']<.15;o.location=(q['x'],q['y'],q['z'])
        if q['cone']:L.spot_size=math.radians(q['cone']);L.spot_blend=.6;o.matrix_world=look(o.location,q['aim'] or (q['x'],q['y'],0));L.energy*=2.2
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=[(.62,.74,.9,1),(.2,.27,.5,1),(.01,.014,.03,1)][night];W.node_tree.nodes['Background'].inputs[1].default_value=(4.5,1.1,.5)[night]
    wn=W.node_tree;lp=wn.nodes.new('ShaderNodeLightPath');mr=wn.nodes.new('ShaderNodeMapRange');k=wn.nodes['Background'].inputs[1];mr.inputs[3].default_value=k.default_value;mr.inputs[4].default_value=k.default_value*.4;wn.links.new(lp.outputs['Is Camera Ray'],mr.inputs[0]);wn.links.new(mr.outputs[0],k)
    pl=d['place'];h=math.radians(pl['heading']);c,s=math.cos(h),math.sin(h)                                    # map -> room
    to=lambda e,n:((e*c-n*s),(e*s+n*c));B=json.load(open(lib.GEO+'/records/buildings.json'));gm=bpy.data.materials.new('out');gm.use_nodes=True;gn=gm.node_tree;v=gn.nodes.new('ShaderNodeVertexColor');v.layer_name='col';y=gn.nodes.new('ShaderNodeGamma');y.inputs[1].default_value=2.2;gn.links.new(v.outputs[0],y.inputs[0]);gn.links.new(y.outputs[0],gn.nodes['Principled BSDF'].inputs['Base Color']);gn.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
    ev=gn.nodes.new('ShaderNodeMixRGB');ev.blend_type='MULTIPLY';ev.inputs[0].default_value=1;ev.inputs[2].default_value=(.42,.42,.42,1);gn.links.new(y.outputs[0],ev.inputs[1]);gn.links.new(ev.outputs[0],gn.nodes['Principled BSDF'].inputs['Base Color'])   # the eye adapts to the room: outside a good stop darker
    def clip(g,o):                                                                                 # pieces of the neighbours that reach into this room are left out, as check.py asks of the game
        t=lib.samples(g['pos'].reshape(-1,3,3));dx,dy=o[0]-pl['x'],pl['y']-o[1];x,y=to(t[...,0]+dx,t[...,1]+dy);z=t[...,2]-pl['floor'];O=np.array(d['outline']);k=(x>O[:,0].min()-.1)&(x<O[:,0].max()+.1)&(y>.1)&(y<O[:,1].max()+.1)&(z>-.1)&(z<d['height']+.1);k=np.repeat(~k.any(1),3)
        return {a:(v if a=='colors' else v[k]) for a,v in g.items()}
    class M(dict):
        def __missing__(s,k):return gm
    high=pl['floor']>20
    if high:gn.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
    fh=-pl['floor']-.02;blk={}
    for b in B:
        o=b['origin'];dx,dy=o[0]-pl['x'],-(o[1]-pl['y'])
        if math.hypot(dx,dy)>(1600 if high else 75) or (b['id']==d['record'] and not own):continue
        f=f"{lib.GEO}/out/landmarks/{b['id']}.npz"
        if high and (to(dx,dy)[1]>0 or (math.hypot(dx,dy)>75 and not b['area']>60)):continue
        if os.path.exists(f) and not (high and math.hypot(dx,dy)>400):
            z=np.load(f);g={k:z[k+'0'] for k in('pos','nrm','uv','slot','color','colors')};g=clip(g,o);ob=new(b['id'],mesh(b['id'],g,M(),{int(i):'x' for i in set(g['slot'])}))
        else:
            m=lib.Mesh();r=b['ring'];A=sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r)));m.prism(r if A>0 else r[::-1],0,b['height'] or 6,'paint',['#b9a88e','#8f5a45','#a8a498'][hash(b['origin'][0])%3],'d');ob=new(b['id'],mesh(b['id'],m.arrays(),M(),{8:'x'}))
        X,Y=to(dx,dy);ob.matrix_world=Matrix.Translation((X,Y,-pl['floor']+(d.get('seat',0) if b['id']==d['record'] else 0)))@Matrix.Rotation(h,4,'Z')
    m=lib.Mesh();import random;R=random.Random(1);high or m.box(-120,120,-120,-1.2,-1.2,fh,'paint','#6b6f5a');high and valley(m,R,fh)
    for i in range(0 if high else 34):
        x,y=R.uniform(-45,45),R.uniform(-62,-17);h_=R.uniform(5,10);m.tube((x,y,-.9),(x,y,h_*.7),.17,.06,6,'paint','#4a3a2c');c=R.choice(['#a85a28','#b8792a','#8a3f22','#6b6a34'])
        for k in range(150):a,q,z=R.uniform(0,6.3),h_*.3*math.sqrt(R.random()),R.uniform(.35,1);q*=1.25-abs(z-.6)*1.6;e=R.uniform(.25,.6);p=Vector((x+q*math.cos(a),y+q*math.sin(a),h_*z));u=Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1))).normalized();v=u.cross(Vector((.3,.5,.8))).normalized();m.poly([p-u*e,p-v*e*.7,p+u*e,p+v*e*.7],'paint',lib.shade(c,R.uniform(.7,1.25)))
    new('ground',mesh('ground',m.arrays(),M(),{8:'x'}))
    if night<2:L=bpy.data.lights.new('sun','SUN');L.energy=(9,1.6)[night];L.angle=.03;L.color=[(1,.86,.68),(1,.5,.25)][night];o=new('sun',L);az=math.radians(d.get('sun',215)-pl['heading']);e=math.radians((30,9)[night]);o.matrix_world=look((0,0,0),(-math.sin(az)*math.cos(e),-math.cos(az)*math.cos(e),-math.sin(e)))
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Base Contrast';S.view_settings.exposure=(.1,.35,.45)[night];return S,d
if A[0]=='bake':bake(A[1])
else:
    _,room,out,*o=A;view=o[0] if o else '-';w=int(o[1]) if len(o)>1 else 960;sp=int(o[2]) if len(o)>2 else 40;when=o[3] if len(o)>3 else 'day';S,d=scene(room,when,False)
    C=S.cycles;C.samples=sp;C.use_denoising=True;C.max_bounces=7;C.diffuse_bounces=4;C.transparent_max_bounces=12;C.sample_clamp_indirect=4;C.caustics_reflective=C.caustics_refractive=False;S.render.resolution_x=w;S.render.resolution_y=w*9//16;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=92;S.render.threads_mode='AUTO'
    ca=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',ca);S.collection.objects.link(co);S.camera=co;ca.clip_start=.03;ca.clip_end=9000
    for v in d['views']:
        if view in('-',v['name']):ca.angle=math.radians(v['fov']);co.matrix_world=look(v['eye'],v['aim']);S.render.filepath=out.replace('%',v['name']);bpy.ops.render.render(write_still=True);print('saved',S.render.filepath)
