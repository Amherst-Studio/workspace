"""Draws what view.py gathered (out/cache/view.npz). Called by view.py."""
import bpy, sys, math, json, os, numpy as np, mathutils
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../geo'; sys.path[:0] = [G + '/lib', D, D + '/../campus']
from mesh import load, SLOTS, SMOOTH
CA = sys.argv[sys.argv.index('--') + 1]; Z = np.load(CA + '/view.npz'); V = json.loads(str(Z['view'])); L_ = V['level']; J = lambda k: json.loads(str(Z[k]))
lin = lambda h: [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]; ROLE = {}; SCH = json.load(open(G + '/lib/schemes.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mats = {}
def mat(slot):
    if slot in mats: return mats[slot]
    m = bpy.data.materials.new(slot); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'c'; b.inputs['Roughness'].default_value = min(.95, 1.05 - SMOOTH[slot]); b.inputs['Metallic'].default_value = .25 if slot in ('metal', 'roof_seam') else 0; p = f'{G}/tex/{slot}.png'; src = c.outputs['Color']
    if os.path.exists(p):
        t = N.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); u = N.nodes.new('ShaderNodeUVMap'); u.uv_map = 'm'; s = N.nodes.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs['Scale'].default_value = 1 / json.load(open(G + '/tex/scale.json')).get(slot, 2.); N.links.new(u.outputs[0], s.inputs[0]); N.links.new(s.outputs[0], t.inputs[0])
        x = N.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'OVERLAY'; x.inputs[0].default_value = .85; N.links.new(src, x.inputs[6]); N.links.new(t.outputs[0], x.inputs[7]); src = x.outputs[2]; q = N.nodes.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .02; q.inputs['Strength'].default_value = .5; N.links.new(t.outputs[0], q.inputs['Height']); N.links.new(q.outputs[0], b.inputs['Normal'])
    N.links.new(src, b.inputs['Base Color']); g = N.nodes.new('ShaderNodeNewGeometry'); tr = N.nodes.new('ShaderNodeBsdfTransparent'); mx = N.nodes.new('ShaderNodeMixShader'); o = N.nodes['Material Output']; N.links.new(g.outputs['Backfacing'], mx.inputs[0]); N.links.new(b.outputs[0], mx.inputs[1]); N.links.new(tr.outputs[0], mx.inputs[2]); N.links.new(mx.outputs[0], o.inputs[0]); mats[slot] = m; return m
def mesh(d, name):
    n = len(d['pos']) // 3; me = bpy.data.meshes.new(name); me.vertices.add(n * 3); me.vertices.foreach_set('co', d['pos'].astype(np.float32).ravel()); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', np.arange(n * 3)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 3); me.polygons.foreach_set('loop_total', np.full(n, 3)); me.uv_layers.new(name='m').data.foreach_set('uv', d['uv'].astype(np.float32).ravel())
    C = [lin(ROLE.get(c, c)) for c in d['colors'].tolist()]; col = np.ones((n * 3, 4), np.float32); col[:, :3] = np.array(C, np.float32)[d['color']]; me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.ravel()); u = np.unique(d['slot'])
    for s in u: me.materials.append(mat(SLOTS[s]))
    me.polygons.foreach_set('material_index', np.searchsorted(u, d['slot'][::3]).astype(np.int32)); me.update(); me.normals_split_custom_set(d['nrm'].tolist()); return me

ex, ey, ez = V['eye']; w3 = lambda x, y, z: (x - ex, -(y - ey), z - L_)                                     # Blender: x east, y north, zero at the eye and at the water
put = lambda me, M: (lambda o: (setattr(o, 'matrix_world', M), sc.collection.objects.link(o)))(bpy.data.objects.new('o', me)); at = lambda x, y, z, turn, s=1, up=None: mathutils.Matrix.Translation(w3(x, y, z)) @ (mathutils.Vector((0, 0, 1)).rotation_difference(mathutils.Vector(up)).to_matrix().to_4x4() if up else mathutils.Matrix()) @ mathutils.Matrix.Rotation(turn, 4, 'Z') @ mathutils.Matrix.Scale(s, 4)
def ground(P, F, U, img):
    me = bpy.data.meshes.new('g'); Q = np.c_[P[:, 0] - ex, -(P[:, 1] - ey), P[:, 2] - L_]; F = F[:, ::1]; a = Q[F[0]]; F = F if np.cross(a[1] - a[0], a[2] - a[0])[2] > 0 else F[:, ::-1]; me.from_pydata(Q.tolist(), [], F.tolist()); u = me.uv_layers.new(name='u'); ix = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', ix); q = U[ix].astype(np.float32); u.data.foreach_set('uv', np.c_[q[:, 0], q[:, 1]].ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); m = bpy.data.materials.new('g'); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .15; t = N.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); t.extension = 'EXTEND'; N.links.new(t.outputs[0], b.inputs['Base Color']); q = N.nodes.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .03; q.inputs['Strength'].default_value = .6; N.links.new(t.outputs[0], q.inputs['Height']); N.links.new(q.outputs[0], b.inputs['Normal']); me.materials.append(m); put(me, mathutils.Matrix())
ground(Z['V1'], Z['F1'], Z['U1'], CA + '/near.png'); ground(Z['V2'], Z['F2'], Z['U2'], CA + '/far.png')
# water: sees the bed near by, mirrors the far shore, small ripples
m = bpy.data.materials.new('w'); m.use_nodes = True; N = m.node_tree; N.nodes.clear(); o = N.nodes.new('ShaderNodeOutputMaterial'); gl = N.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .03; tr = N.nodes.new('ShaderNodeBsdfTransparent'); fr = N.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.33; mx = N.nodes.new('ShaderNodeMixShader'); no = N.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.1; no.inputs['Detail'].default_value = 3; tc = N.nodes.new('ShaderNodeTexCoord'); bu = N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .16; bu.inputs['Distance'].default_value = .1; mp = N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, .55, 1)
for a, b in ((tc.outputs['Object'], mp.inputs[0]), (mp.outputs[0], no.inputs['Vector']), (no.outputs[0], bu.inputs['Height']), (bu.outputs[0], gl.inputs['Normal']), (bu.outputs[0], fr.inputs['Normal']), (fr.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (gl.outputs[0], mx.inputs[2]), (mx.outputs[0], o.inputs[0])): N.links.new(a, b)
def water(p, z):
    r = p if not isinstance(p, dict) else p['o']; H_ = [] if not isinstance(p, dict) else p['holes']; me = bpy.data.meshes.new('w'); import bmesh; bm = bmesh.new(); L2 = [[bm.verts.new((q[i] - ex, -(q[i + 1] - ey), z - L_)) for i in range(0, len(q), 2)] for q in [r] + H_]; E_ = [bm.edges.new((a, b)) for q in L2 for a, b in zip(q, q[1:] + q[:1])]; bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=E_, normal=(0, 0, 1)); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; bm.to_mesh(me); me.materials.append(m); put(me, mathutils.Matrix())
[water(p, L_) for p in J('lake')]; [water(p['p'], p['level']) for p in J('ponds')]
# far wood as one skin
F = Z['far']; st = Z['strip']; h, w = F.shape[:2]; n = []; ok = np.ones((h - 1, w - 1), bool)
for a in range(h - 1):
    for b in range(w - 1): x, y = F[a, b, 0] + 12, F[a, b, 1] + 12; q = V['box']; ok[a, b] = not (q[0] + 12 < x < q[2] - 12 and q[1] + 12 < y < q[3] - 12) or not st[min(int((y + 14544) // 144), st.shape[0] - 1), min(int((x - 5040) // 144), st.shape[1] - 1)]
P = [w3(*F[a, b]) for a in range(h) for b in range(w)]; Fa = [(a * w + b, (a + 1) * w + b, (a + 1) * w + b + 1, a * w + b + 1) for a in range(h - 1) for b in range(w - 1) if ok[a, b]]; me = bpy.data.meshes.new('far'); me.from_pydata(P, [], Fa); fm = bpy.data.materials.new('far'); fm.use_nodes = True; N = fm.node_tree; b = N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; no = N.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .09; no.inputs['Detail'].default_value = 6; tc = N.nodes.new('ShaderNodeTexCoord'); cr = N.nodes.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = .35; E[0].color = (*lin('#3c4a2c'), 1); E[1].position = .65; E[1].color = (*lin('#8a5a2c'), 1); k = E.new(.5); k.color = (*lin('#6f6a35'), 1); N.links.new(tc.outputs['Object'], no.inputs['Vector']); N.links.new(no.outputs[0], cr.inputs[0]); N.links.new(cr.outputs[0], b.inputs['Base Color']); me.materials.append(fm); put(me, mathutils.Matrix())
S = json.load(open(G + '/lib/schemes.json')); M_ = J('models'); kits = {}; got = {}; R = lambda t: -math.radians(t)
def role(s): ROLE.clear(); ROLE.update(S[int(s or 0) % 12])
for i, x, y, h, t, lod in J('houses'):
    m, L = load(f'{D}/out/houses/{i}.npz'); role(m.get('scheme')); A = at(x, y, h, R(t)); put(mesh(L[lod], i), A)
    for p in (m.get('pieces') or []) if lod == 0 else []:
        k = (p[0], m.get('scheme')); kits[k] = kits.get(k) or mesh(load(f'{G}/out/kit/{p[0]}.npz')[1][0], p[0]); put(kits[k], A @ mathutils.Matrix.Translation(p[1:4]) @ mathutils.Matrix.Rotation(p[4], 4, 'Z') @ mathutils.Matrix.Diagonal((p[5], 1, p[6], 1)))
fl = {}
def floater(n, lod):
    """Boat and floating dock: their own npz, +Y forward, one file with all the dock's pieces."""
    if (n, lod) not in fl:
        d = np.load(G + '/../../' + M_[n]['file']); g = {k: d[k + str(lod)] for k in ('pos', 'nrm', 'uv', 'slot', 'color', 'colors', 'part')}; p = M_[n].get('part')
        if p: k = [q['name'] for q in json.loads(str(d['meta']))['parts']].index(p); m = g['part'] == k; g.update({q: g[q][m] for q in ('pos', 'nrm', 'uv', 'slot', 'color')})
        fl[n, lod] = mesh(g, n)
    return fl[n, lod]
role(0); bad = set()
for n, x, y, z, h, sc_, lod, *up in J('items'):
    if n[:5] == 'boat/': put(floater(n, 0 if lod == 0 and math.hypot(x - ex, y - ey) < 25 else 1), at(x, y, z, R(h)) @ (mathutils.Matrix.Rotation(math.radians(up[0]), 4, 'X') @ mathutils.Matrix.Rotation(math.radians(up[1]), 4, 'Y') if up else mathutils.Matrix())); continue
    if (n, lod) not in got:
        f = G + '/../../' + (M_[n]['file'] or '') if n in M_ else ''
        try: L = load(f)[1]; got[n, lod] = mesh(L[min(lod, len(L) - 1)], n)
        except Exception as e: got[n, lod] = None; bad.add(n)
    if got[n, lod]: put(got[n, lod], at(x, y, z, R(h - 180), sc_, up[0] if up else None))
print('left out', bad)
import leafmat; az, el = map(math.radians, map(float, V['sun'].split(','))); SV = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)); HH = {}
for n, lod, x, y, z, a, h in J('trees'):
    me = leafmat.tree(n, lod, SV); HH.setdefault(n, json.load(open(f'{G}/../flora/out3/{n}/tree.json'))['height']); put(me, at(x, y, z, math.radians(180 - a), h / HH[n]))
cu = bpy.data.curves.new('wire', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .009; cu.bevel_resolution = 0
for x0, y0, z0, x1, y1, z1, sag, r in J('wires'):
    s = cu.splines.new('POLY'); s.points.add(12)
    for i in range(13): t = i / 12; p = w3(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4 * t * (1 - t)); s.points[i].co = (*p, 1)
wm = bpy.data.materials.new('wire'); wm.use_nodes = True; wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.01, .01, .01, 1); cu.materials.append(wm); put(cu, mathutils.Matrix())
cars = ['#7c8286', '#2c3e57', '#6d2420', '#d8d8d4', '#26292b', '#4c5a48', '#a7a9a6']; bx = {}                       # stand-ins for the game's own cars
for x, y, z, h, sd in J('bays'):
    c = cars[sd % 7]
    if c not in bx:
        me = bpy.data.meshes.new('car'); P = []; F = []
        for x0, x1, y0, y1, z0, z1, i in ((-.88, .88, -2.25, 2.25, .3, .85, 0), (-.78, .78, -1.1, 1.6, .85, 1.45, .25)): k = len(P); P += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0 + i * .5, y0 + i * 2, z1), (x1 - i * .5, y0 + i * 2, z1), (x1 - i * .5, y1 - i, z1), (x0 + i * .5, y1 - i, z1)]; F += [tuple(k + q for q in f) for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))]
        me.from_pydata(P, [], F); q = bpy.data.materials.new('car'); q.use_nodes = True; q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(c), 1); q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .3; me.materials.append(q); bx[c] = me
    put(bx[c], at(x, y, z, R(h - 180)))
W = sc.world = bpy.data.worlds.new('w'); W.use_nodes = True; N = W.node_tree; bg = N.nodes['Background']; tc = N.nodes.new('ShaderNodeTexCoord'); sp = N.nodes.new('ShaderNodeSeparateXYZ'); cr = N.nodes.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = 0; E[0].color = (.62, .70, .80, 1); E[1].position = .5; E[1].color = (.13, .27, .60, 1); N.links.new(tc.outputs['Generated'], sp.inputs[0]); N.links.new(sp.outputs[2], cr.inputs[0]); N.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.05
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4.4; sun.data.angle = .01; sun.data.color = (1, .9, .76); sun.rotation_euler = mathutils.Vector(SV).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(float(V['fov'])); cam.data.clip_end = 6000; cam.location = (0, 0, ez - L_); a, p = math.radians(V['heading']), math.radians(float(V['pitch'])); cam.rotation_euler = mathutils.Vector((math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p))).to_track_quat('-Z', 'Y').to_euler()
w, h = map(int, V['size'].split('x')); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(V['samples']); sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 60; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.12; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = V['out']; sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True); print('saved', V['out'])
