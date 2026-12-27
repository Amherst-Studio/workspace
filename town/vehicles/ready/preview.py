"""Pictures of a converted car.  blender -b -t 4 -P town/vehicles/ready/preview.py -- <out folder> <name> <picture without ending> [level near|middle|far] [door angle] [#paint] [small]"""
import bpy, sys, json, math
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; O, name, out = a[:3]; level = a[3] if len(a) > 3 else 'near'; angle = float(a[4]) if len(a) > 4 else 0; paint = a[5] if len(a) > 5 else '#76272a'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; z = np.load(f'{O}/{name}_{level}.npz'); info = json.loads(str(np.load(f'{O}/{name}_near.npz')['info'])); P, N, U, part, group = z['pos'], z['nrm'], z['uv'], z['part'], z['group']
def material(g):
    m = bpy.data.materials.new(g); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    if g == 'paint': c = [((int(paint[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = .42; b.inputs['Roughness'].default_value = .16; b.inputs['Coat Weight'].default_value = 1
    if g == 'glass': b.inputs['Base Color'].default_value = (.02, .025, .03, 1); b.inputs['Alpha'].default_value = .45; b.inputs['Roughness'].default_value = .03
    if g == 'trim':
        for f, k in (('color', 'Base Color'), ('surface', None)):
            i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{O}/{f}.png')
            if k: t.links.new(i.outputs[0], b.inputs[k])
            else:
                i.image.colorspace_settings.name = 'Non-Color'; s = t.nodes.new('ShaderNodeSeparateColor'); v = t.nodes.new('ShaderNodeMath'); v.operation = 'SUBTRACT'; v.inputs[0].default_value = 1; t.links.new(i.outputs[0], s.inputs[0]); t.links.new(s.outputs[0], b.inputs['Metallic']); t.links.new(s.outputs[2], v.inputs[1]); t.links.new(v.outputs[0], b.inputs['Roughness'])
    return m
M = [material(g) for g in ('paint', 'trim', 'glass')]
def add(i, at):
    me = bpy.data.meshes.new('m'); p = P[i].reshape(-1, 3); me.from_pydata(p.tolist(), [], np.arange(len(p)).reshape(-1, 3).tolist()); u = me.uv_layers.new(); w = U[i].reshape(-1, 2) * [1, -1] + [0, 1]; u.data.foreach_set('uv', w.astype(np.float32).ravel()); me.normals_split_custom_set(N[i].reshape(-1, 3).tolist())
    for m in M: me.materials.append(m)
    me.polygons.foreach_set('material_index', group[i].astype(np.int32)); o = bpy.data.objects.new('o', me); S.collection.objects.link(o); o.matrix_world = at
for k in range(4):
    T = Matrix.Identity(4)
    if k in (1, 2) and angle: s = -1 if k == 1 else 1; h = Vector((s * (info['half_width'] - .03), info['doors'][0]['outline'][2] - .02, 0)); T = Matrix.Translation(h) @ Matrix.Rotation(math.radians(angle * s), 4, 'Z') @ Matrix.Translation(-h)
    if (part == k).any(): add(part == k, T)
for x in (1, -1):
    for y in ('front', 'back'): add(part == 4, Matrix.Translation((x * info['track'], info[y], info['wheel_radius'])) @ Matrix.Rotation(0 if x > 0 else math.pi, 4, 'Z'))
me = bpy.data.meshes.new('g'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); S.collection.objects.link(g); k = bpy.data.materials.new('k'); k.use_nodes = True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .12, .12, 1); k.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(k)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; n = W.node_tree; tex = n.nodes.new('ShaderNodeTexGradient'); co = n.nodes.new('ShaderNodeTexCoord'); mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0); ramp = n.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (.18, .17, .15, 1); ramp.color_ramp.elements[0].position = .0; ramp.color_ramp.elements[1].color = (.55, .7, .95, 1); n.links.new(co.outputs['Generated'], mp.inputs[0]); n.links.new(mp.outputs[0], tex.inputs[0]); n.links.new(tex.outputs[0], ramp.inputs[0]); n.links.new(ramp.outputs[0], n.nodes['Background'].inputs[0])
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 3.5; sun.data.angle = .02; sun.rotation_euler = (math.radians(48), 0, math.radians(-35)); S.collection.objects.link(sun)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 60; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 10; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 800, 448
if len(a) > 6: S.render.resolution_x, S.render.resolution_y = 640, 400
k = max(1, (info['hi'][1] - info['lo'][1]) / 4.4, info['hi'][2] / 1.7)
for tag, at in (('front', (-4.6 * k, 5.8 * k, 1.7 * k)), ('back', (-4.9 * k, -5.6 * k, 1.9 * k))): cam.location = at; cam.rotation_euler = (Vector((0, 0, .72 * k)) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{out}_{tag}.png'; bpy.ops.render.render(write_still=True)
