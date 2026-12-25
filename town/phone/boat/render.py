"""Blender (through run.sh blender): pictures of out/boat.npz and, with the view "dockset", of out/dock.npz.
Args: outdir level view[,view...] [w=1400] [s=24] [pose={json}] [water] [land] [nooars]. pose: part name to degrees."""
import bpy,sys,os,json,math
import numpy as np
from mathutils import Matrix,Vector
A=sys.argv[sys.argv.index('--')+1:];HERE=os.path.dirname(os.path.abspath(__file__));out,lvl,views=A[0],int(A[1]),A[2].split(',');stand='stand' in A;W=int(next((a[2:] for a in A if a.startswith('w=')),1500));spp=int(next((a[2:] for a in A if a.startswith('s=')),48))
dockv=views==['dockset'];z=np.load(HERE+('/out/dock.npz' if dockv else '/out/boat.npz'),allow_pickle=False);M=json.loads(str(z['meta']));g=lambda n:z[n+str(lvl)]
S=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.max_bounces=6;S.render.threads_mode='FIXED';S.render.threads=4;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
IM={n:bpy.data.images.load(HERE+'/out/'+M['textures'][n]) for n in('color','normal')};IM['normal'].colorspace_settings.name='Non-Color'
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def mat(s):
    m=bpy.data.materials.new(s['name']);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];L=n.links
    vc=n.nodes.new('ShaderNodeVertexColor');vc.layer_name='col';t=n.nodes.new('ShaderNodeTexImage');t.image=IM['color'];mx=n.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
    L.new(vc.outputs[0],mx.inputs[6]);L.new(t.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color'])
    b.inputs['Metallic'].default_value=s['metallic'];r=(1-s['smoothness'])**1.0;b.inputs['Coat Weight'].default_value=s['coat'];b.inputs['Coat Roughness'].default_value=.04
    at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='dust';ma=n.nodes.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.35;ma.inputs[2].default_value=r;L.new(at.outputs['Fac'],ma.inputs[0]);L.new(ma.outputs[0],b.inputs['Roughness'])
    if s['normal']>0:
        t2=n.nodes.new('ShaderNodeTexImage');t2.image=IM['normal'];nm=n.nodes.new('ShaderNodeNormalMap');nm.inputs[0].default_value=s['normal'];L.new(t2.outputs[0],nm.inputs[1]);L.new(nm.outputs[0],b.inputs['Normal'])
    if s['name']=='glass':b.inputs['Transmission Weight'].default_value=1;b.inputs['IOR'].default_value=1.1;b.inputs['Roughness'].default_value=0;[L.remove(l) for l in list(L) if l.to_socket==b.inputs['Roughness']]
    if s['name'] in('amber','red_lens'):b.inputs['Subsurface Weight'].default_value=.25;b.inputs['Subsurface Radius'].default_value=(.01,.004,.002)
    return m
mats=[mat(s) for s in M['slots']];root=bpy.data.objects.new('bike',None);S.collection.objects.link(root);cols=np.array([[int(h[i:i+2],16)/255 for i in(1,3,5)] for h in g('colors')]);obs={}
for pi,pn in enumerate(M['part_names']):
    k=np.flatnonzero(g('part')==pi)
    if not len(k):continue
    P=g('pos')[k];n=len(P);me=bpy.data.meshes.new(pn);me.from_pydata(P.tolist(),[],[(i,i+1,i+2) for i in range(0,n,3)]);[me.materials.append(m) for m in mats]
    me.polygons.foreach_set('material_index',g('slot')[k][::3].astype(np.int32));me.polygons.foreach_set('use_smooth',np.ones(n//3,bool));ul=me.uv_layers.new(name='uv');ul.data.foreach_set('uv',g('uv')[k].ravel())
    ca=me.color_attributes.new('col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',np.c_[lin(cols[g('color')[k]]),np.ones(n)].astype(np.float32).ravel());da=me.attributes.new('dust','FLOAT','POINT');da.data.foreach_set('value',(g('dust')[k]/255).astype(np.float32));me.normals_split_custom_set(g('nrm')[k].tolist());me.update()
    o=bpy.data.objects.new(pn,me);S.collection.objects.link(o);obs[pn]=o
meta={p['name']:p for p in M['parts']};pose=json.loads(next((a[5:] for a in A if a.startswith('pose=')),'{}'));
def world(n):
    p=meta[n];X=world(p['parent']) if p['parent'] else Matrix();a=pose.get(n,0)
    if a:c=Vector(p['pivot']);X=X@Matrix.Translation(c)@Matrix.Rotation(math.radians(a),4,Vector(p['axis']))@Matrix.Translation(-c)
    return X
fl=M['floating']['three' if 'three' in A else 'one'] if not dockv else None;afloat='water' in A
root_=(Matrix.Translation((0,0,-fl['waterline_z']))@Matrix.Rotation(math.radians(fl['trim_deg_bow_up']),4,'X')@Matrix.Rotation(math.radians(pose.get('heel',fl['heel_deg'])),4,'Y')) if afloat and not dockv else Matrix()
for n,o in obs.items():o.matrix_world=root_@world(n)
if 'nooars' in A:
    for n in('oar_right','oar_left'):obs[n].hide_render=True
if dockv:
    for n,q,r in(('straight',(0,0,0),0),('corner',(0,2.286,0),0),('end',(1.524,2.286,0),-90),('bench',(0,2.55,.3025),180),('post',(-.887,2.3,0),0)):
        obs[n].matrix_world=Matrix.Translation(q)@Matrix.Rotation(math.radians(r),4,'Z')
# ground, sky, sun
gm=bpy.data.materials.new('ground');gm.use_nodes=True;b=gm.node_tree.nodes['Principled BSDF'];nz=gm.node_tree.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=180;cr=gm.node_tree.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.075,.074,.072,1);cr.color_ramp.elements[1].color=(.21,.205,.2,1);tc=gm.node_tree.nodes.new('ShaderNodeTexCoord')
gm.node_tree.links.new(tc.outputs['Object'],nz.inputs[0]);gm.node_tree.links.new(nz.outputs[0],cr.inputs[0]);gm.node_tree.links.new(cr.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9
me=bpy.data.meshes.new('g');s=60;me.from_pydata([(-s,-s,0),(s,-s,0),(s,s,0),(-s,s,0)],[],[(0,1,2,3)]);me.materials.append(gm);go=bpy.data.objects.new('g',me);S.collection.objects.link(go)
if afloat or dockv:
    wm=bpy.data.materials.new('water');wm.use_nodes=True;wb=wm.node_tree.nodes['Principled BSDF'];wb.inputs['Base Color'].default_value=(.05,.045,.028,1);wb.inputs['Roughness'].default_value=.06;wn=wm.node_tree.nodes.new('ShaderNodeTexNoise');wn.inputs['Scale'].default_value=3.;tx=wm.node_tree.nodes.new('ShaderNodeTexCoord');bu=wm.node_tree.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.12;wm.node_tree.links.new(tx.outputs['Object'],wn.inputs[0]);wm.node_tree.links.new(wn.outputs[0],bu.inputs['Height']);wm.node_tree.links.new(bu.outputs[0],wb.inputs['Normal']);me.materials.clear();me.materials.append(wm)
    if afloat and not dockv:
        # no water inside the boat: cut the surface with the shape of the hull
        from mathutils import Vector as Ve
        hz=np.array(M['cut']);me.clear_geometry();N=len(hz);co=[(float(a),float(b),0) for a,b in hz]+[(60*math.cos(t),60*math.sin(t),0) for t in [math.atan2(b,a) for a,b in hz]];me.from_pydata(co,[],[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]);me.update()
else:go.location=(0,0,-.35 if not 'land' in A else -.012)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(tc.outputs['Generated'],sp.inputs[0]);mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.2;mr.inputs[2].default_value=1;nt.links.new(sp.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0])
e=cr.color_ramp.elements;e[0].position=0;e[0].color=(.13,.125,.12,1);e[1].position=1;e[1].color=(.62,.70,.82,1)
for p,c in((.165,(.16,.15,.14,1)),(.175,(.10,.10,.09,1)),(.25,(.17,.16,.14,1)),(.27,(.72,.75,.80,1)),(.5,(.80,.84,.90,1))):x=e.new(p);x.color=c
bg.inputs[1].default_value=1.05;sd=bpy.data.lights.new('sun','SUN');sd.energy=2.2;sd.angle=.06;so=bpy.data.objects.new('sun',sd);so.rotation_euler=(math.radians(42),math.radians(18),math.radians(-35));S.collection.objects.link(so)
if '--person' in A or 'person' in A:
    pm=bpy.data.materials.new('p');bpy.ops.mesh.primitive_cylinder_add(radius=.2,depth=1.55,location=(-.8,-.2,.775));bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,location=(-.8,-.2,1.68))
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);S.collection.objects.link(co);S.camera=co;S.render.image_settings.file_format='PNG'
V=dict(right=((8.2,0,1.2),(0,0,.32),58),left=((-8.2,0,1.2),(0,0,.32),58),front=((0,6.2,1.5),(0,.6,.32),50),back=((0,-6.2,1.5),(0,-.6,.36),50),threeq=((3.1,4.3,2.1),(0,.15,.22),40),rear3=((-2.9,-4.6,2.0),(0,-.4,.28),40),top=((.01,-.2,7.5),(0,-.1,0),55),picture=((2.05,3.95,2.05),(-.12,-.1,.12),32),
 inside=((.35,2.25,1.55),(0,-.5,.18),28),bow=((1.25,2.95,.95),(.08,1.75,.42),45),motor=((-1.35,-3.15,1.15),(0,-2.25,.42),45),motor_in=((1.0,-1.0,1.35),(0,-2.15,.50),40),can=((-.75,1.35,1.05),(.0,.25,.15),40),dockset=((5.2,-1.6,2.6),(.2,1.0,.15),38))
for v in views:
    if v.endswith('.json'):
        q=json.load(open(v));co.matrix_world=Matrix(q['matrix']);cd.sensor_width=36;cd.lens=q['focal']/q['w']*36;S.render.resolution_x=int(q['w']*q.get('scale',1));S.render.resolution_y=int(q['h']*q.get('scale',1));n=os.path.basename(v)[:-5]
        if 'crop' in q:x0,y0,x1,y1=q['crop'];S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0/q['w'],x1/q['w'],1-y1/q['h'],1-y0/q['h']
    else:
        S.render.use_border=False;p,t,f=V[v];co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cd.sensor_width=36;cd.lens=f;S.render.resolution_x=W;S.render.resolution_y=int(W*.72);n=v
    S.render.filepath=f'{out}/{n}.png';bpy.ops.render.render(write_still=True);print('wrote',S.render.filepath)
