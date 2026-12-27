"""Pictures of the model with Blender: ../../../_worktrees/geo/run.sh blender view.py OUTDIR name[,name..] [--lod 0] [--size 1600x1000] [--open doors,tailgate] [--sun az,el] [--samples 48] [--npz file]
The model stands on asphalt under a clear sky, with a 1.8 m person-sized post when asked (--post 1)."""
import bpy, sys, math, os, json, numpy as np, mathutils
A = sys.argv[sys.argv.index('--') + 1:]; out, names = A[0], A[1].split(','); opt = dict(lod='0', size='1500x940', open='', sun='-52,38', samples='48', npz=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'highlander.npz'), post='0', back='0')
for i in range(2, len(A), 2): opt[A[i][2:]] = A[i + 1]
V = {  # eye, target, lens angle (degrees, wider side)
 'front': ((0, 11, 1.1), (0, 0, .80), 26), 'back': ((0, -11, 1.2), (0, 0, .82), 26), 'right': ((13, 0, 1.0), (0, -.05, .80), 25), 'left': ((-13, 0, 1.0), (0, -.05, .80), 25),
 'photo': ((3.35, 4.25, .88), (.50, .75, 1.02), 62), 'rear_left': ((-4.9, -6.2, 1.55), (0, -.3, .78), 40), 'three': ((-3.6, 6.0, 1.75), (0, .1, .72), 42), 'top': ((0, 4.5, 8), (0, .2, .8), 38),
 'nose': ((1.55, 3.55, .95), (.52, 2.0, .72), 36), 'side_close': ((3.4, .9, 1.25), (.8, .25, .85), 45), 'wheel': ((2.1, 1.9, .55), (.85, 1.3575, .38), 36), 'tail_close': ((-1.6, -4.0, 1.3), (-.3, -2.2, .95), 44), 'roof': ((-2.6, -3.2, 3.6), (0, -.6, 1.4), 45),
 'third': ((.01, -1.265, 1.465), (0, -1.89, 1.008), 95),
 'rows': ((0, -.32, 1.515), (0, -1.32, 1.028), 86),
 'bench': ((-.43, -1.255, 1.49), (.135, -1.845, .998), 85),
 'mid_back': ((.02, -.80, 1.21), (.02, 1.0, 1.21), 80), 'ride': ((.03, -.94, 1.32), (.06, 1.0, 1.02), 84), 'driver': ((-.37, -.10, 1.27), (-.33, 1.2, .98), 80), 'passenger': ((.37, -.10, 1.27), (.25, 1.2, .98), 80), 'back_right': ((.42, -.98, 1.28), (.1, 1.0, .95), 82), 'stack': ((.05, .0, 1.18), (.0, .75, .82), 58), 'rearward': ((0, .55, 1.30), (0, -1.6, .85), 86), 'wheel_dials': ((-.37, .02, 1.24), (-.37, .8, .97), 50), 'boot': ((-.9, -4.1, 1.45), (0, -1.6, .95), 44), 'door_in': ((-.05, -.15, 1.2), (.95, .45, .85), 70),
}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
z = np.load(opt['npz']); L = opt['lod']; meta = json.loads(str(z['meta'])); P, N, C = z['pos' + L].astype(float), z['nrm' + L], z['colors' + L]; sl, ci, pt, dirt = z['slot' + L], z['color' + L], z['part' + L], z['dirt' + L]; parts = [str(p) for p in z['parts']]; slots = [str(s) for s in z['slots']]; info = {p['name']: p for p in meta['parts']}
lin = lambda h: [(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
K = dict(paint=(.0, .30, 1), plastic=(0, .48, 0), frame=(0, .48, 0), rubber=(0, .75, 0), chrome=(1, .06, 0), alloy=(.85, .30, 0), steel=(.9, .35, 0), tyre=(0, .82, 0), leather=(0, .36, .12), fabric=(0, .95, 0), soft=(0, .62, 0), satin=(.45, .34, 0), wood=(0, .16, 1), gloss=(0, .10, .3), mirror=(1, .01, 0), plate=(0, .4, 0), under=(0, .9, 0), reflector=(1, .10, 0))
mats = {}
def mat(s):
    if s in mats: return mats[s]
    m = bpy.data.materials.new(s); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'c'; nt.links.new(c.outputs[0], b.inputs['Base Color']); I = b.inputs
    if s in K:
        me, ro, co = K[s]; I['Metallic'].default_value = me; I['Roughness'].default_value = ro; I['Coat Weight'].default_value = co; I['Coat Roughness'].default_value = .03
        if s == 'paint':                                                # metallic flakes: brighter red where the eye looks straight on, nearly black at the edge
            I['Metallic'].default_value = .72; I['Roughness'].default_value = .36
        if s == 'wood':                                                 # burl figure from noise, as the game's shader should do
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 26; t.inputs['Detail'].default_value = 7; t.inputs['Distortion'].default_value = 2.2; g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], t.inputs['Vector']); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .36; e[0].color = (.028, .004, .002, 1); e[1].position = .66; e[1].color = (.33, .075, .022, 1); nt.links.new(t.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], I['Base Color'])
        if s in ('leather', 'soft', 'fabric'):
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = dict(leather=260, soft=420, fabric=500)[s]; q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .18; q.inputs['Distance'].default_value = .002; g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs[0], q.inputs['Height']); nt.links.new(q.outputs[0], I['Normal'])
    elif s in ('glass', 'glass_dark', 'glass_band', 'lens', 'lens_red', 'lens_amber', 'clear'):     # thin glass: light passes, reflection by angle
        nt.nodes.remove(b); T = nt.nodes.new('ShaderNodeBsdfTransparent'); G = nt.nodes.new('ShaderNodeBsdfGlossy'); G.inputs['Roughness'].default_value = .02 if s[:5] == 'glass' else .05; F = nt.nodes.new('ShaderNodeFresnel'); gg = nt.nodes.new('ShaderNodeNewGeometry'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 1.5; mr.inputs[4].default_value = 1 / 1.5; nt.links.new(gg.outputs['Backfacing'], mr.inputs[0]); nt.links.new(mr.outputs[0], F.inputs[0]); x = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(c.outputs[0], T.inputs[0]); nt.links.new(F.outputs[0], x.inputs[0]); nt.links.new(T.outputs[0], x.inputs[1]); nt.links.new(G.outputs[0], x.inputs[2])
        if s in ('lens', 'clear'):                                      # haze on old lamps
            d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.70, .72, .72, 1); y = nt.nodes.new('ShaderNodeMixShader'); y.inputs[0].default_value = .10 if s == 'lens' else .16; nt.links.new(x.outputs[0], y.inputs[1]); nt.links.new(d.outputs[0], y.inputs[2]); x = y
        nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs[0])
    else:                                                               # lamps and lit things
        on = s[:4] == 'glow'; nt.links.new(c.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = 1.6 if on else .15; I['Roughness'].default_value = .3
    if s not in ('glass', 'glass_dark', 'glass_band', 'lens', 'lens_red', 'lens_amber', 'clear') and s != 'paint_':
        pass
    if opt['back'] == '1':                                              # back faces in loud green: nothing green may show
        g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 1, 0, 1); e.inputs[1].default_value = 3; x = nt.nodes.new('ShaderNodeMixShader'); o = nt.nodes['Material Output']; src = o.inputs[0].links[0].from_socket; nt.links.new(g.outputs['Backfacing'], x.inputs[0]); nt.links.new(src, x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0])
    m.use_backface_culling = False; mats[s] = m; return m

trim = z['trimUV'] if L=='0' and 'trimUV' in z else None
if trim is not None:
    cabin = bpy.data.materials.new('Highlander • Leather and trim')
    cabin.use_nodes = True
    nt = cabin.node_tree
    bs = nt.nodes['Principled BSDF']
    for i,tag in enumerate(('colour','normal','finish')):
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.location = (-720,360-i*320)
        tex.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(opt['npz'])),f'cabin_{tag}.png'))
        if i:
            tex.image.colorspace_settings.name = 'Non-Color'
        if tag=='colour':
            nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
        elif tag=='normal':
            nm = nt.nodes.new('ShaderNodeNormalMap')
            nm.location = (-360,0)
            nt.links.new(tex.outputs[0],nm.inputs['Color'])
            nt.links.new(nm.outputs[0],bs.inputs['Normal'])
        else:
            tex.image.alpha_mode = 'CHANNEL_PACKED'
            inv = nt.nodes.new('ShaderNodeMath')
            inv.location = (-360,-300)
            inv.operation = 'SUBTRACT'
            inv.inputs[0].default_value = 1.
            nt.links.new(tex.outputs['Alpha'],inv.inputs[1])
            nt.links.new(inv.outputs[0],bs.inputs['Roughness'])
            rgb = nt.nodes.new('ShaderNodeSeparateColor')
            rgb.location = (-360,-480)
            nt.links.new(tex.outputs[0],rgb.inputs[0])
            nt.links.new(rgb.outputs[0],bs.inputs['Metallic'])
CL = np.array([lin(str(c)) for c in C]); ang = {}
for o in opt['open'].split(','):
    if o == 'doors': ang |= {k: info[k]['openAngle'] for k in info if k.startswith('door_') and 'axis' in info[k]}
    elif o == 'closed_roof': ang['sunroof_glass'] = 'close'; ang['sunroof_shade'] = 'close'
    elif o: ang[o] = info[o].get('openAngle', 0)
def chain(n): return ([] if info[n].get('parent') is None else chain(info[n]['parent'])) + [n]
for k, n in enumerate(parts):
    m = np.nonzero(pt == k)[0]
    if not len(m): continue
    p = P[m].copy(); nn = N[m].copy()
    for a in chain(n)[::-1]:
        if a in ang and ang[a] == 'close': p += np.array(info[a]['closedOffset'])
        elif a in ang:
            R = np.array(mathutils.Matrix.Rotation(math.radians(ang[a]), 3, mathutils.Vector(info[a]['axis']))); c = np.array(info[a]['pivot']); p = (p - c) @ R.T + c; nn = nn @ R.T
    me = bpy.data.meshes.new(n); q = len(m); me.vertices.add(q); me.vertices.foreach_set('co', p.astype('f4').ravel()); me.loops.add(q); me.loops.foreach_set('vertex_index', np.arange(q)); me.polygons.add(q // 3); me.polygons.foreach_set('loop_start', np.arange(q // 3) * 3); me.polygons.foreach_set('loop_total', np.full(q // 3, 3))
    d = dirt[m][:, None]; col = np.ones((q, 4), 'f4'); col[:, :3] = CL[ci[m]] * (1 - d) + np.array([.30, .24, .17]) * d; me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.ravel())
    s = sl[m][::3]; u = np.unique(s)
    for a in u: me.materials.append(mat(slots[a]))
    indices = np.searchsorted(u,s).astype(np.int32)
    if trim is not None and trim[m,0].any():
        me.materials.append(cabin)
        me.uv_layers.new(name='Cabin').data.foreach_set('uv',trim[m].astype('f4').ravel())
        indices[trim[m[::3],0]>0] = len(u)
    me.polygons.foreach_set('material_index', indices); me.update(); me.normals_split_custom_set(nn.tolist()); sc.collection.objects.link(bpy.data.objects.new(n, me))
def flat(name, col, rough, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; me.materials.append(m); return m
m = flat('ground', '#77736c', .9, [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)]); nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 90; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.10, .095, .085, 1); r.color_ramp.elements[1].color = (.24, .23, .21, 1); g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
rng = np.random.default_rng(3); vs, fs = [], []                        # a ragged ring of trees for the reflections
for i in range(150):
    a = i / 150 * 2 * math.pi; R = 38 + rng.uniform(-6, 6); h = rng.uniform(5, 12); w = rng.uniform(1.2, 2.4); c = np.array([math.cos(a) * R, math.sin(a) * R, 0]); n0 = len(vs)
    for k in range(7):
        b = k / 7 * 2 * math.pi
        for q, e in ((.7, .08), (1, .4), (.75, .75)): vs.append(tuple(c + [w * q * math.cos(b), w * q * math.sin(b), h * e]))
    vs.append(tuple(c + [0, 0, h]))
    for k in range(7):
        l = (k + 1) % 7
        for q in range(2): fs.append((n0 + k * 3 + q, n0 + l * 3 + q, n0 + l * 3 + q + 1, n0 + k * 3 + q + 1))
        fs.append((n0 + k * 3 + 2, n0 + l * 3 + 2, n0 + 21))
flat('trees', '#46602c', .95, vs, fs)
if opt['post'] == '1': flat('post', '#d2691e', .8, [(1.6 + x, 1.2 + y, zz) for zz in (0, 1.8) for x, y in ((-.2, -.12), (.2, -.12), (.2, .12), (-.2, .12))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
az, el = (math.radians(float(q)) for q in opt['sun'].split(',')); W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; nt = W.node_tree; bg = nt.nodes['Background']                  # sky: blue gradient with soft clouds
co = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Generated'], sp.inputs[0]); rp = nt.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.62, .74, .88, 1); e[1].position = .7; e[1].color = (.085, .22, .60, 1); nt.links.new(sp.outputs[2], rp.inputs[0])
cl = nt.nodes.new('ShaderNodeTexNoise'); cl.inputs['Scale'].default_value = 3.1; cl.inputs['Detail'].default_value = 6; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); nt.links.new(co.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], cl.inputs['Vector']); cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .54; cr.color_ramp.elements[1].position = .66; nt.links.new(cl.outputs[0], cr.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(cr.outputs[0], mx.inputs[0]); nt.links.new(rp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (1.15, 1.13, 1.1, 1); nt.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .95
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4.6; sun.data.color = (1, .95, .87); sun.data.angle = .009; d = mathutils.Vector((-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .03; cam.data.clip_end = 300
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(opt['samples']); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 7; sc.cycles.transparent_max_bounces = 24; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in pr.devices]; sc.cycles.device = 'GPU'
except Exception as x: print('no GPU', x)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x, sc.render.resolution_y = map(int, opt['size'].split('x')); sc.render.image_settings.file_format = 'JPEG' if opt['samples'] != '1' else 'PNG'; sc.render.image_settings.quality = 90
for n in names:
    v = n.split(':')[0]; eye, tgt, fov = V[v]; e, t = mathutils.Vector(eye), mathutils.Vector(tgt); cam.location = e; cam.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov); inside = v in ('rows', 'third', 'bench', 'mid_back', 'ride', 'driver', 'passenger', 'back_right', 'stack', 'rearward', 'wheel_dials', 'door_in'); sc.view_settings.exposure = float(opt.get('exp', 1.35 if inside else -.15))
    sc.render.filepath = os.path.abspath(f'{out}/{v}{opt.get("tag", "")}' + ('.jpg' if opt['samples'] != '1' else '.png')); bpy.ops.render.render(write_still=True); print('saved', sc.render.filepath)
