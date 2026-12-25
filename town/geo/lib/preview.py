"""./run.sh blender lib/preview.py OUT.png [--view front|three|street|top|close] [--lod 0] [--scheme N] [--sun az,el] a.npz [b.npz ...]
Pieces are lined up on a wall; a shell or landmark stands on grass with a 1.75 m person for scale."""
import bpy,sys,math,json,os,warnings,numpy as np
warnings.filterwarnings("ignore")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import load,SLOTS,SMOOTH
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:]
opt=dict(view='three',lod='0',scheme='0',sun='215,38',size='1200x800');files=[];out=A.pop(0)
while A:
    a=A.pop(0)
    if a[:2]=='--':opt[a[2:]]=A.pop(0)
    else:files.append(a)
S=json.load(open(G+'/lib/schemes.json'));sch=S[int(opt['scheme'])%len(S)]
lin=lambda h:[((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(1,3,5))]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
mats={}
def mat(slot):
    if slot in mats:return mats[slot]
    m=bpy.data.materials.new(slot);m.use_nodes=True;m.use_backface_culling=True;N=m.node_tree;b=N.nodes['Principled BSDF'];c=N.nodes.new('ShaderNodeVertexColor');c.layer_name='c'
    b.inputs['Roughness'].default_value=1-SMOOTH[slot];b.inputs['Metallic'].default_value=.7 if slot in('metal','roof_seam') else 0
    p=f'{G}/tex/{slot}.png';src=c.outputs['Color']
    if os.path.exists(p):
        t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);u=N.nodes.new('ShaderNodeUVMap');u.uv_map='m';s=N.nodes.new('ShaderNodeVectorMath');s.operation='SCALE'
        meta=json.load(open(G+'/tex/scale.json'));s.inputs['Scale'].default_value=1/meta.get(slot,2.);N.links.new(u.outputs[0],s.inputs[0]);N.links.new(s.outputs[0],t.inputs[0])
        x=N.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='OVERLAY';x.inputs[0].default_value=.85;N.links.new(src,x.inputs[6]);N.links.new(t.outputs[0],x.inputs[7]);src=x.outputs[2]
        q=N.nodes.new('ShaderNodeBump');q.inputs['Distance'].default_value=.02;q.inputs['Strength'].default_value=.6;N.links.new(t.outputs[0],q.inputs['Height']);N.links.new(q.outputs[0],b.inputs['Normal'])
    N.links.new(src,b.inputs['Base Color']);mats[slot]=m;return m
def obj(d,name,at=(0,0,0)):
    n=len(d['pos'])//3;me=bpy.data.meshes.new(name);me.vertices.add(n*3);me.vertices.foreach_set('co',(d['pos']+np.array(at,np.float32)).ravel())
    me.loops.add(n*3);me.loops.foreach_set('vertex_index',np.arange(n*3));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n)*3);me.polygons.foreach_set('loop_total',np.full(n,3))
    me.uv_layers.new(name='m').data.foreach_set('uv',d['uv'].ravel())
    C=[lin(sch.get(c,c)) for c in d['colors'].tolist()];col=np.ones((n*3,4),np.float32);col[:,:3]=np.array(C,np.float32)[d['color']];me.color_attributes.new('c','FLOAT_COLOR','CORNER').data.foreach_set('color',col.ravel())
    u=np.unique(d['slot']);ix=np.searchsorted(u,d['slot'][::3])
    for s in u:me.materials.append(mat(SLOTS[s]))
    me.polygons.foreach_set('material_index',ix.astype(np.int32));me.update();me.normals_split_custom_set(d['nrm'].tolist());o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
def plain(name,co,size,scale=(1,1,1)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=size);o=bpy.context.object;o.scale=scale;m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(co),1);b.inputs['Roughness'].default_value=.9;o.data.materials.append(m)
D=[load(f) for f in files];house=D[0][0]['kind'] in('shell','landmark');lod=int(opt['lod']);lo=np.full(3,1e9);hi=-lo;x=0
for m,L in D:
    d=L[min(lod,len(L)-1)];a,b=d['pos'].min(0),d['pos'].max(0);at=(0,0,0) if len(D)==1 or house else (x-a[0],0,0)
    obj(d,m['name'],at);x+=b[0]-a[0]+.5;lo=np.minimum(lo,a+at);hi=np.maximum(hi,b+at)
c=(lo+hi)/2;r=float(np.linalg.norm(hi-lo))/2
if house:
    g=m.get('ground',0);plain('grass','#5c6b38',(c[0],c[1],g-.5),(r*30,r*30,1));plain('person','#d2691e',(lo[0]-1.2,lo[1]-1.2,g+.875),(.45,.3,1.75))
else:plain('wall',sch.get('wall','#c9cdc6'),(c[0],.55,c[2]),(hi[0]-lo[0]+3,1,hi[2]-lo[2]+3)) if D[0][0]['kind'] in('window','door','bay','trim') else plain('floor','#8b8b86',(c[0],c[1],lo[2]-.05),(r*8,r*8,.1))
W=sc.world=bpy.data.worlds.new('w');W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.52,.66,.9,1);W.node_tree.nodes['Background'].inputs[1].default_value=.75
az,el=(math.radians(float(q)) for q in opt['sun'].split(','));sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));sun.data.energy=4.2;sun.data.angle=.01;sun.rotation_euler=(math.pi/2-el,0,math.pi-az);sc.collection.objects.link(sun)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam;v=opt['view'];cam.data.angle=math.radians(38);w,h=map(int,opt['size'].split('x'))
dist=r/math.tan(math.radians(19))*(1.05 if w/h>1.3 else 1.4);dirs=dict(front=(0,-1,.05),three=(-.62,-.8,.32),back=(.6,.8,.35),street=(-.35,-1,0),top=(-.3,-.5,1.2),close=(-.5,-.85,.12))
import mathutils;k=mathutils.Vector(dirs[v]).normalized();t=mathutils.Vector(c)
if v=='close':dist*=.45
p=t+k*dist
if v=='street':p.z=m.get('ground',lo[2])+1.65
cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.clip_end=5000
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in sc.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
if os.environ.get('PREVIEW_CPU'):sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3
else:sc.eevee.taa_render_samples=16
sc.view_settings.view_transform='AgX' if False else 'Standard';sc.view_settings.exposure=-.35;sc.render.resolution_x,sc.render.resolution_y=w,h;sc.render.filepath=os.path.abspath(out);sc.render.image_settings.file_format='PNG' if out.endswith('png') else 'JPEG'
bpy.ops.render.render(write_still=True);print('saved',os.path.abspath(out))
