"""Same-camera pictures of the exported GLBs, new beside today's.
usage: geo/run.sh blender flora/src/render3.py OUT3 PICDIR job [job ...]
job: vs:<tree>:<metres>:<front|back>[:<new|old|both>[:<lod>]]   one picture each, same height, sun and camera
     shrub:<name>:<metres>:<front|back>[:<lod>[:<turn>]]   one shrub, or three hedge sections end to end
     lods:<tree>:<front|back>   the three levels side by side      row:<name>:<front|back>:<tree>,<tree>...
FLORA_ENGINE=eevee uses Blender's raster engine (needs a display: xvfb-run; about 50 s a picture without a graphics card).
The default is Cycles set up to shade as a game does, a few seconds a picture. Plain Cycles must not be used for these
trees: it turns a leaf black when its stored (crown) normal points away from the card's own face.
Rule for leaves, the same for old and new: albedo x vertex colour x lerp(.28, 1, AO); sun = N.L with the stored normal
on both faces; backlight = .35 x translucency x max(-N.L, 0); sky light by the stored normal."""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, PIC, JOBS = argv[0], argv[1], argv[2:]
HERE = os.path.dirname(os.path.abspath(__file__)); FL = os.path.join(HERE, '..')
EEVEE = os.environ.get('FLORA_ENGINE') == 'eevee'
SCALE = float(os.environ.get('FLORA_SCALE', 1))
os.makedirs(PIC, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
if EEVEE:
    scene.render.engine = 'BLENDER_EEVEE'; scene.eevee.taa_render_samples = int(os.environ.get('FLORA_SAMPLES', 24))
    scene.eevee.use_shadows = True; scene.eevee.shadow_ray_count = 2
    scene.eevee.shadow_resolution_scale = float(os.environ.get('FLORA_SHADOW', 1))        # below 1 for close views: without a graphics card the fine shadow map takes minutes
else:
    scene.render.engine = 'CYCLES'; c = scene.cycles; c.device = 'CPU'; c.samples = int(os.environ.get('FLORA_SAMPLES', 32)); c.use_denoising = False
    c.use_adaptive_sampling = False; c.max_bounces = 0; c.transparent_max_bounces = 256
scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'; scene.view_settings.exposure = .25

# direction TO the sun; the camera stands at -y looking to +y. October mid-morning height.
SUNS = {k: Vector((math.sin(math.radians(a)) * math.cos(math.radians(e)), -math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))))
        for k, (a, e) in {'front': (38, 38), 'back': (155, 30)}.items()}
SUN_COL = (1.0, .93, .82); SUN_E = 5.0; FILL = Vector((-.9254, .1632, .3420)); FILL_COL = (.75, .82, 1.0); FILL_E = .6
SKY = [(0, (.55, .62, .70)), (.18, (.42, .58, .82)), (.7, (.16, .30, .62))]


def sky_fit():
    """sky light / pi for a surface facing height z: a + b z + c z^2, per channel."""
    g = np.random.default_rng(0).normal(size=(40000, 3)); g /= np.linalg.norm(g, axis=1)[:, None]
    L = np.stack([np.interp(g[:, 2], [p[0] for p in SKY], [p[1][i] for p in SKY]) for i in range(3)], 1)
    zs = np.linspace(-1, 1, 21); E = []
    for z in zs:
        n = np.array([math.sqrt(max(0, 1 - z * z)), 0, z]); w = np.maximum(g @ n, 0)
        E.append((L * w[:, None]).mean(0) * 4)
    return np.polyfit(zs, np.array(E), 2)[::-1]


AMB = sky_fit()
images = {}; mats = {}; trees = {}; sun_node = None


def image(name, data=False):
    if name not in images:
        path = next(q for q in [f'{OUT}/textures/{name}'] + [os.path.join(FL, d, 'textures', name) for d in ('today', 'out')] if os.path.exists(q))
        im = bpy.data.images.load(path)
        if data: im.colorspace_settings.name = 'Non-Color'
        images[name] = im
    return images[name]


class G:
    """a few lines of help for writing node graphs."""
    def __init__(s, m): m.use_nodes = True; s.nt = m.node_tree; s.nt.nodes.clear()
    def n(s, kind, ins=(), **kw):
        x = s.nt.nodes.new(kind)
        for k, v in kw.items(): setattr(x, k, v)
        for i, v in (ins.items() if isinstance(ins, dict) else enumerate(ins)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x
    def m(s, op, *a): return s.n('ShaderNodeMath', a, operation=op).outputs[0]
    def v(s, op, *a):
        x = s.n('ShaderNodeVectorMath', a, operation=op); return x.outputs['Value'] if op == 'DOT_PRODUCT' else x.outputs[0]
    def mul(s, v, k): return s.n('ShaderNodeVectorMath', {0: v, 'Scale': k}, operation='SCALE').outputs[0]


def material(mname, sun):
    key = (mname, tuple(sun))
    if key in mats: return mats[key]
    leaf = mname.startswith('leaf_'); base = mname[5:] if leaf else mname
    m = bpy.data.materials.new(f'R_{mname}'); g = G(m)
    out = g.n('ShaderNodeOutputMaterial')
    uv = g.n('ShaderNodeUVMap', uv_map='UVMap').outputs[0]
    tx = g.n('ShaderNodeTexImage', [uv], image=image(base + '_albedo.png'))
    aux = g.n('ShaderNodeSeparateXYZ', [g.n('ShaderNodeUVMap', uv_map='UVMap.003').outputs[0]])
    ao = g.m('MULTIPLY_ADD', aux.outputs[0], .72, .28)
    alb = g.v('MULTIPLY', tx.outputs['Color'], g.n('ShaderNodeVertexColor', layer_name='Color').outputs['Color'])
    alb = g.mul(alb, ao)
    nm = g.n('ShaderNodeTexImage', [uv], image=image(base + '_normal.png', True)).outputs['Color']
    N = g.n('ShaderNodeNormalMap', {'Strength': .45 if leaf else 1.0, 'Color': nm}, uv_map='UVMap').outputs[0]
    geo = g.n('ShaderNodeNewGeometry')
    if leaf:      # Blender flips the normal on back faces: undo it, the stored normal holds on both
        N = g.mul(N, g.m('MULTIPLY_ADD', geo.outputs['Backfacing'], -2.0, 1.0))
    k = g.m('MULTIPLY', g.n('ShaderNodeTexImage', [uv], image=image(base + '_translucency.png', True)).outputs['Color'], .35) if leaf else None
    if EEVEE:
        surf = g.n('ShaderNodeBsdfDiffuse', {'Color': alb, 'Normal': N}).outputs[0]
        if leaf:
            tr = g.n('ShaderNodeBsdfTranslucent', {'Color': alb, 'Normal': g.mul(N, -1.0)}).outputs[0]
            surf = g.n('ShaderNodeMixShader', [k, surf, tr]).outputs[0]
    else:
        def light(L, col, e):
            nl = g.v('DOT_PRODUCT', N, tuple(L)); lit = g.m('MAXIMUM', nl, 0.0)
            if leaf:
                back = g.m('MULTIPLY', g.m('MAXIMUM', g.m('MULTIPLY', nl, -1.0), 0.0), k)
                lit = g.m('ADD', g.m('MULTIPLY', lit, g.m('SUBTRACT', 1.0, k)), back)
            return g.mul(tuple(c * e / math.pi for c in col), lit)
        # shadowed sun: geometric closures carry the shadow ray, their own cosine is divided out again
        gl = g.m('MAXIMUM', g.m('ABSOLUTE', g.v('DOT_PRODUCT', geo.outputs['True Normal'], tuple(sun))), .02)
        inc = g.v('DOT_PRODUCT', geo.outputs['True Normal'], geo.outputs['Incoming'])
        flatn = g.mul(geo.outputs['True Normal'], g.m('SIGN', inc))
        sunlit = g.mul(g.v('MULTIPLY', alb, light(sun, SUN_COL, math.pi)), g.m('DIVIDE', 1.0, gl))
        front = g.n('ShaderNodeBsdfDiffuse', {'Color': sunlit, 'Normal': flatn}).outputs[0]
        through = g.n('ShaderNodeBsdfTranslucent', {'Color': sunlit, 'Normal': flatn}).outputs[0]
        z = g.n('ShaderNodeSeparateXYZ', [N]).outputs[2]
        amb = g.v('ADD', g.v('ADD', tuple(AMB[0]), g.mul(tuple(AMB[1]), z)), g.mul(tuple(AMB[2]), g.m('MULTIPLY', z, z)))
        amb = g.v('ADD', amb, light(FILL, FILL_COL, FILL_E))
        # camera rays only, or Cycles lets the leaves light each other with it
        glow = g.n('ShaderNodeEmission', {'Color': g.v('MULTIPLY', alb, amb), 'Strength': g.n('ShaderNodeLightPath').outputs['Is Camera Ray']}).outputs[0]
        surf = g.n('ShaderNodeAddShader', [front, glow]).outputs[0]
        if leaf: surf = g.n('ShaderNodeAddShader', [surf, through]).outputs[0]
    if leaf:
        cut = g.m('GREATER_THAN', tx.outputs['Alpha'], .5 if base != 'today' else .4)
        surf = g.n('ShaderNodeMixShader', [cut, g.n('ShaderNodeBsdfTransparent').outputs[0], surf]).outputs[0]
        m.surface_render_method = 'DITHERED'
    g.nt.links.new(surf, out.inputs['Surface']); m.use_backface_culling = False
    m.cycles.emission_sampling = 'NONE'
    mats[key] = m
    return m


def load(tree, lod, sun):
    key = (tree, lod, tuple(sun))
    if key not in trees:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f'{OUT}/{tree}/lod{lod}.glb' if '/' not in tree else f'{tree}/lod{lod}.glb')
        o, = [o for o in set(bpy.data.objects) - before if o.type == 'MESH']
        for slot in o.material_slots: slot.material = material(slot.material.name.split('.')[0], sun)
        me = o.data; bpy.data.objects.remove(o); trees[key] = me
    return trees[key]


def top(me): return max(v.co.z for v in me.vertices)


def place(me, pos=(0, 0, 0), yaw=0, scale=1):
    o = bpy.data.objects.new('t', me); o.location = pos; o.rotation_euler = (0, 0, yaw); o.scale = (scale,) * 3
    scene.collection.objects.link(o)


def stage(sun):
    for o in list(scene.collection.objects): bpy.data.objects.remove(o)
    w = bpy.data.worlds.new('sky'); scene.world = w; g = G(w)
    r = g.n('ShaderNodeValToRGB', [g.n('ShaderNodeSeparateXYZ', [g.n('ShaderNodeTexCoord').outputs['Generated']]).outputs[2]])
    e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*SKY[0][1], 1); e[1].position = .7; e[1].color = (*SKY[2][1], 1)
    e.new(.18).color = (*SKY[1][1], 1)
    g.nt.links.new(g.n('ShaderNodeBackground', [r.outputs[0]]).outputs[0], g.n('ShaderNodeOutputWorld').inputs[0])
    if not EEVEE:
        for k in ('diffuse', 'glossy', 'transmission', 'scatter'): setattr(w.cycles_visibility, k, False)
    for vec, col, en, sh in ((sun, SUN_COL, SUN_E, True),) + (((FILL, FILL_COL, FILL_E, False),) if EEVEE else ()):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = en; l.color = col if EEVEE else (1, 1, 1); l.angle = math.radians(.6); l.use_shadow = sh
        if not EEVEE: l.energy = SUN_E
        o = bpy.data.objects.new('sun', l); o.rotation_euler = vec.to_track_quat('Z', 'Y').to_euler(); scene.collection.objects.link(o)
    me = bpy.data.meshes.new('g'); me.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new('ground'); g = G(m); col = (.085, .10, .030, 1)
    d = g.n('ShaderNodeBsdfDiffuse', [col]).outputs[0]
    if not EEVEE:
        d.node.inputs[0].default_value = tuple(a * b for a, b in zip(col, SUN_COL)) + (1,)
        a = AMB.sum(0); glow = g.n('ShaderNodeEmission', [(*(col[i] * a[i] for i in range(3)), 1), g.n('ShaderNodeLightPath').outputs['Is Camera Ray']]).outputs[0]
        d = g.n('ShaderNodeAddShader', [d, glow]).outputs[0]
    g.nt.links.new(d, g.n('ShaderNodeOutputMaterial').inputs[0]); me.materials.append(m); m.cycles.emission_sampling = 'NONE'
    scene.collection.objects.link(bpy.data.objects.new('g', me))


def shoot(name, pos, target, hfov, res):
    cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'HORIZONTAL'; cam.angle = math.radians(hfov)
    o = bpy.data.objects.new('cam', cam); scene.collection.objects.link(o); o.location = pos
    o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); scene.camera = o
    scene.render.resolution_x, scene.render.resolution_y = (int(r * SCALE) for r in res)
    scene.render.filepath = f'{PIC}/{name}.png'; bpy.ops.render.render(write_still=True)


def today_of(tree):
    return f'{FL}/today/today_' + ('3' if json.load(open(f'{OUT}/{tree}/tree.json'))['leaf_atlas'].startswith('conifer') else '4')


for job in JOBS:
    kind, *a = job.split(':')
    if kind == 'vs':
        tree, dist, side = a[0], float(a[1]), a[2]; who = a[3] if len(a) > 3 else 'both'; sun = SUNS[side]
        H = json.load(open(f'{OUT}/{tree}/tree.json'))['height']
        for label in ('old', 'new'):
            if who not in ('both', label): continue
            stage(sun)
            if label == 'old':
                me = load(today_of(tree), 0, sun); place(me, scale=H / top(me))
            else:
                me = load(tree, int(a[4]) if len(a) > 4 else 2 if dist >= 50 else 1 if dist >= 25 else 0, sun); place(me)
            if dist <= 6: view = ((0, -dist, 1.7), (0, 0, min(H * .42, 6)), 74, (800, 1000))
            elif dist < 25: view = ((0, -dist, 1.7), (0, 0, H * .47), 2 * math.degrees(math.atan(H * .62 / dist * .8)), (800, 1000))
            else: view = ((0, -dist, 1.7), (0, 0, H * .5), 2 * math.degrees(math.atan(H * .62 / dist * .8)), (480, 600))
            shoot(f'{tree}_{int(dist):02d}m_{side}_{label}', *view)
    elif kind == 'shrub':        # near level at 2 m, middle at 10, far at 40; 1.5 times the pixels a 1080 line, 60 degree game view gives it
        name, dist, side = a[0], float(a[1]), a[2]; info = json.load(open(f'{OUT}/{name}/tree.json')); sun = SUNS[side]; stage(sun); H = info['height']; step = info.get('repeat_along_x_m')
        turn = math.radians(float(a[4])) if len(a) > 4 else 0; tag = f'_{a[4]}' if turn else ''
        me = load(name, int(a[3]) if len(a) > 3 and a[3] else 2 if dist >= 25 else 1 if dist >= 8 else 0, sun)
        for x in ((-1, 0, 1) if step else (0,)): place(me, (x * (step or 0) * math.cos(turn), x * (step or 0) * math.sin(turn), 0), yaw=turn)
        front = max(-info['bounds']['min'][2], info['bounds']['max'][2]) if not (step and turn) else step * 1.5 * abs(math.sin(turn)) + .4; d = dist + front; wide = 3.3 if not step else 5.4
        if dist < 5: shoot(f'{name}_{int(dist):02d}m_{side}{tag}', (0, -d, 1.65), (0, 0, H * .48), 62, (900, 720))
        else: px = wide * 935 / d * 1.5; shoot(f'{name}_{int(dist):02d}m_{side}{tag}', (0, -d, 1.65), (0, 0, H * .48), 2 * math.degrees(math.atan(wide / 2 / d)), (px, px * .8))
    elif kind in ('lods', 'row'):
        name, side = a[0], a[1]; sun = SUNS[side]; stage(sun)
        items = [(name, l) for l in range(3)] if kind == 'lods' else [(t, 0) for t in a[2].split(',')]
        H = max(json.load(open(f'{OUT}/{t}/tree.json'))['height'] for t, _ in items); gap = H * .85 if kind == 'lods' else 12.5
        for i, (t, l) in enumerate(items): place(load(t, l, sun), ((i - (len(items) - 1) / 2) * gap, 0, 0))
        half = gap * len(items) / 2; d = half * 1.9
        shoot(f'{name}_{kind}_{side}', (0, -d, 1.7), (0, 0, H * .42), 2 * math.degrees(math.atan(half / d)), (1600, int(1600 * H * 1.25 / (2 * half))))
