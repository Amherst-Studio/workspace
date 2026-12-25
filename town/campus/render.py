"""Eye-height pictures. town/geo/run.sh blender ../campus/render.py <view name>|sheet:<a,b,c> [--lod 1] [--size 1400x850] [--samples 40]
Reads out/scene/<view>.npz made by view.py (ground picture, buildings, wires) and out/campus.json (placements)."""
import bpy, sys, math, json, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../geo'; sys.path[:0] = [G + '/lib', D]
from mesh import load, SLOTS, SMOOTH
A = sys.argv[sys.argv.index('--') + 1:]; what = A.pop(0); opt = dict(lod='0', size='1400x850', samples='40', out='')
while A: k = A.pop(0); opt[k[2:]] = A.pop(0)
lin = lambda h: [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
ROLE = dict(trim='#e9e6da', accent='#5b6b5e', door='#4d5a5e', sash='#efeee6')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mats = {}
def mat(slot):
    if slot in mats: return mats[slot]
    m = bpy.data.materials.new(slot); m.use_nodes = True; m.use_backface_culling = True; N = m.node_tree; b = N.nodes['Principled BSDF']; c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'c'
    b.inputs['Roughness'].default_value = min(.95, 1.05 - SMOOTH[slot]); b.inputs['Metallic'].default_value = .25 if slot in ('metal', 'roof_seam') else 0; p = f'{G}/tex/{slot}.png'; src = c.outputs['Color']
    if os.path.exists(p):
        t = N.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); u = N.nodes.new('ShaderNodeUVMap'); u.uv_map = 'm'; s = N.nodes.new('ShaderNodeVectorMath'); s.operation = 'SCALE'
        meta = json.load(open(G + '/tex/scale.json')); s.inputs['Scale'].default_value = 1 / meta.get(slot, 2.); N.links.new(u.outputs[0], s.inputs[0]); N.links.new(s.outputs[0], t.inputs[0])
        x = N.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'OVERLAY'; x.inputs[0].default_value = .85; N.links.new(src, x.inputs[6]); N.links.new(t.outputs[0], x.inputs[7]); src = x.outputs[2]
    if slot in ('metal', 'metal_panel', 'paint', 'concrete', 'wood'):        # weathering, as the game's own shader has
        o = N.nodes.new('ShaderNodeTexCoord'); n = N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.1; n.inputs['Detail'].default_value = 6; r = N.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = .72; r.inputs[4].default_value = 1.08
        N.links.new(o.outputs['Object'], n.inputs['Vector']); N.links.new(n.outputs[0], r.inputs[0]); x = N.nodes.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; N.links.new(src, x.inputs[0]); N.links.new(r.outputs[0], x.inputs['Scale']); src = x.outputs[0]
    N.links.new(src, b.inputs['Base Color']); g = N.nodes.new('ShaderNodeNewGeometry'); tr = N.nodes.new('ShaderNodeBsdfTransparent'); mx = N.nodes.new('ShaderNodeMixShader'); out = N.nodes['Material Output']      # back faces are invisible, as in the game
    N.links.new(g.outputs['Backfacing'], mx.inputs[0]); N.links.new(b.outputs[0], mx.inputs[1]); N.links.new(tr.outputs[0], mx.inputs[2]); N.links.new(mx.outputs[0], out.inputs[0]); mats[slot] = m; return m
def mesh(d, name, tint=None):
    n = len(d['pos']) // 3; me = bpy.data.meshes.new(name); me.vertices.add(n * 3); me.vertices.foreach_set('co', (d['pos'] + d['nrm'] * .0006).astype(np.float32).ravel())
    me.loops.add(n * 3); me.loops.foreach_set('vertex_index', np.arange(n * 3)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 3); me.polygons.foreach_set('loop_total', np.full(n, 3)); me.uv_layers.new(name='m').data.foreach_set('uv', d['uv'].astype(np.float32).ravel())
    role = dict(ROLE, **(tint if isinstance(tint, dict) else {'accent': tint} if tint else {})); C = [lin(role.get(c, c)) for c in d['colors'].tolist()]; col = np.ones((n * 3, 4), np.float32); col[:, :3] = np.array(C, np.float32)[d['color']]
    me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.ravel()); u = np.unique(d['slot'])
    for s in u: me.materials.append(mat(SLOTS[s]))
    me.polygons.foreach_set('material_index', np.searchsorted(u, d['slot'][::3]).astype(np.int32)); me.update(); me.normals_split_custom_set(d['nrm'].tolist()); return me
cache = {}
DT = next(d for d in (D + '/../downtown', D + '/out/dt/town/downtown') if os.path.exists(d + '/out/models/index.json'))
def path(n): return next(p for p in (f'{D}/out/models/{n}.npz', f'{DT}/out/models/{n}.npz') if os.path.exists(p))
def model(n, tint):
    k = (n, str(tint))
    if k not in cache:
        if n[:5] == 'game/':
            from mesh import Mesh
            import stand_ins; m = Mesh(n); stand_ins.make(m, n[5:]); d = m.arrays()
        else: L = load(path(n))[1]; d = L[min(int(opt['lod']), len(L) - 1)]
        cache[k] = mesh(d, n, tint)
    return cache[k]
def put(n, tint, M):
    import mathutils
    o = bpy.data.objects.new(n, model(n, tint)); o.matrix_world = mathutils.Matrix(M); sc.collection.objects.link(o); return o
W = sc.world = bpy.data.worlds.new('w'); W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .9, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1.25
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4.2; sun.data.angle = .02; sc.collection.objects.link(sun); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 3000
import mathutils
def look(p, t, fov): p, t = mathutils.Vector(p), mathutils.Vector(t); cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov)
def aim(az, el): az, el = math.radians(az), math.radians(el); sun.rotation_euler = (math.pi / 2 - el, 0, math.pi - az)
if what[:6] == 'sheet:':
    names = what[6:].split(','); aim(215, 40); x = y = 0; row = 0; per = int(opt.get('per', 8)); xs = []
    for i, n in enumerate(names):
        L = model(n, '#4a6a52'); v = np.empty(len(L.vertices) * 3); L.vertices.foreach_get('co', v); v = v.reshape(-1, 3); a, b = v.min(0), v.max(0)
        if i % per == 0 and i: xs.append(x); x = 0; y += row + 1.0; row = 0
        put(n, '#4a6a52', [[1, 0, 0, x - a[0]], [0, 1, 0, y - a[1]], [0, 0, 1, 0], [0, 0, 0, 1]]); x += b[0] - a[0] + .5; row = max(row, b[1] - a[1])
    xs.append(x); X = max(xs); me = bpy.data.meshes.new('f'); me.from_pydata([(-50, -50, -.001), (80, -50, -.001), (80, 80, -.001), (-50, 80, -.001)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('f', me); m = bpy.data.materials.new('f'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .16, .16, 1); me.materials.append(m); sc.collection.objects.link(o)
    look((X / 2, -X * .8 - 1.5, X * .5 + 1.2), (X / 2, y * .45, .6), 52)
else:
    z = np.load(f'{D}/out/scene/{what}.npz', allow_pickle=True); V = json.loads(str(z['view'])); aim(*V['sun'])
    def ground(P, UV, F, img, name):
        me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); u = me.uv_layers.new(name='u'); ix = np.array([l.vertex_index for l in me.loops]); u.data.foreach_set('uv', UV[ix].astype(np.float32).ravel()); [setattr(p, 'use_smooth', True) for p in me.polygons]
        m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .92; t = N.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); t.extension = 'EXTEND'; N.links.new(t.outputs[0], b.inputs['Base Color']); me.materials.append(m)
        q = N.nodes.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .012; q.inputs['Strength'].default_value = .35; N.links.new(t.outputs[0], q.inputs['Height']); N.links.new(q.outputs[0], b.inputs['Normal'])
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    ground(z['P'], z['UV'], z['F'], f'{D}/out/scene/{what}.png', 'near'); ground(z['P2'], z['UV2'], z['F2'], f'{D}/out/scene/{what}_far.png', 'far')
    for i, s in enumerate(json.loads(str(z['solids']))): sc.collection.objects.link(bpy.data.objects.new('b', mesh({k: z[f's{i}_{k}'] for k in ('pos', 'nrm', 'uv', 'slot', 'color', 'colors')}, 'b')))
    for f, x, y, h in json.loads(str(z['landmarks'])): L = load(f'{G}/out/landmarks/{f}.npz')[1]; o = bpy.data.objects.new(f, mesh(L[0], f)); o.location = (x, y, h); sc.collection.objects.link(o)
    for n, tint, M in json.loads(str(z['items'])): put(n, tint, M)
    import leafmat; az, el = map(math.radians, V['sun']); S_ = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)); R_ = json.load(open(G + '/../flora/out3/heights.json')) if 0 else {}
    for n, lod, x, y, z_, h, H_, sd in json.loads(str(z['flora'])):
        me = leafmat.tree(n, lod, S_); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.location = (x, y, z_); o.rotation_euler = (0, 0, math.radians(180 - h)); R_.setdefault(n, json.load(open(f'{G}/../flora/out3/{n}/tree.json'))['height']); o.scale = (H_ / R_[n],) * 3
    look(V['eye'], V['at'], V.get('fov', 62))
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(opt['samples']); sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 80; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: sc.cycles.use_denoising = False
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.12; w, h = map(int, opt['size'].split('x')); sc.render.resolution_x, sc.render.resolution_y = w, h
out = os.path.abspath(opt['out'] or f'{D}/out/shots/{what.split(":")[0]}.jpg'); os.makedirs(os.path.dirname(out), exist_ok=True); sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG' if out.endswith('png') else 'JPEG'; bpy.ops.render.render(write_still=True); print('saved', out)
