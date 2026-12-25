"""Render ONLY the exported GLBs (re-imported) with the shared textures.
usage: geo/run.sh blender flora/src/render.py OUTDIR PICDIR job [job ...]
job: views:<tree>  |  lods:<tree>  |  street:<name>:<tree>,<tree>...  |  imp:<tree>"""
import bpy, sys, math, os, random
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, PIC, JOBS = argv[0], argv[1], argv[2:]
os.makedirs(PIC, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
if os.environ.get('PREVIEW_CPU'):  # no graphics card: cloud sessions
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 24; scene.cycles.use_denoising = False
scene.eevee.taa_render_samples = 24
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = .25
try:
    scene.eevee.use_shadows = True
    scene.eevee.shadow_ray_count = 2
except Exception:
    pass


def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


images = {}


def image(name, data=False):
    if name not in images:
        path = f'{OUT}/textures/{name}'
        if not os.path.exists(path):
            here = os.path.dirname(os.path.abspath(__file__))
            path = next((q for q in (os.path.join(here, '..', d, 'textures', name) for d in ('today', 'out')) if os.path.exists(q)), path)
        im = bpy.data.images.load(path)
        if data:
            im.colorspace_settings.name = 'Non-Color'
        images[name] = im
    return images[name]


mats = {}


def material(mname, preset=1):
    """leaf rule used here (and asked of the engine):
    diffuse only, no specular; the stored crown normal on BOTH faces; backlight is a weak translucent
    term that takes energy FROM the diffuse (they never add up to more than the albedo); AO darkens albedo;
    cards seen nearly edge-on are faded out."""
    key = (mname, preset)
    if key in mats:
        return mats[key]
    leaf = mname.startswith('leaf_')
    base = mname[5:] if leaf else mname
    m = bpy.data.materials.new(f'R_{mname}{preset}')
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = N(nt, 'ShaderNodeOutputMaterial')
    uv = N(nt, 'ShaderNodeUVMap', uv_map='UVMap')
    tx = N(nt, 'ShaderNodeTexImage', image=image(base + '_albedo.png'))
    L(uv.outputs[0], tx.inputs[0])
    aux = N(nt, 'ShaderNodeUVMap', uv_map='UVMap.003')
    sx = N(nt, 'ShaderNodeSeparateXYZ'); L(aux.outputs[0], sx.inputs[0])
    ao = N(nt, 'ShaderNodeMapRange')
    ramped = leaf and os.path.exists(f'{OUT}/textures/{base}_ramp.png')
    ao.inputs['To Min'].default_value = .18 if ramped else .28
    L(sx.outputs[0], ao.inputs['Value'])
    if ramped:
        # ramp row = season preset, ramp column = the leaf's turn value (UV3.y, flipped by the importer)
        t = N(nt, 'ShaderNodeMath', operation='SUBTRACT'); t.inputs[0].default_value = 1; L(sx.outputs['Y'], t.inputs[1])
        cb = N(nt, 'ShaderNodeCombineXYZ'); L(t.outputs[0], cb.inputs['X']); cb.inputs['Y'].default_value = 1 - (preset + .5) / 3
        rp = N(nt, 'ShaderNodeTexImage', image=image(base + '_ramp.png'), extension='EXTEND'); L(cb.outputs[0], rp.inputs[0])
        colour = rp.outputs['Color']
    else:
        colour = N(nt, 'ShaderNodeVertexColor', layer_name='Color').outputs['Color']
    c1 = N(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); L(tx.outputs['Color'], c1.inputs[0]); L(colour, c1.inputs[1])
    info = N(nt, 'ShaderNodeObjectInfo')
    if ramped and 'hybrid' in OUT:
        boost = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); L(c1.outputs[0], boost.inputs[0]); boost.inputs['Scale'].default_value = 1.4
        c1 = boost
    c3 = N(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); L(c1.outputs[0], c3.inputs[0]); L(info.outputs['Color'], c3.inputs[1])
    c2 = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); L(c3.outputs[0], c2.inputs[0]); L(ao.outputs[0], c2.inputs['Scale'])
    nm = N(nt, 'ShaderNodeTexImage', image=image(base + '_normal.png', True)); L(uv.outputs[0], nm.inputs[0])
    nmap = N(nt, 'ShaderNodeNormalMap', uv_map='UVMap')
    nmap.inputs['Strength'].default_value = .35 if leaf else 1.0
    L(nm.outputs['Color'], nmap.inputs['Color'])
    if not leaf:
        b = N(nt, 'ShaderNodeBsdfPrincipled')
        b.inputs['Roughness'].default_value = .92
        b.inputs['Specular IOR Level'].default_value = .2
        L(c2.outputs[0], b.inputs['Base Color']); L(nmap.outputs[0], b.inputs['Normal'])
        L(b.outputs[0], out.inputs['Surface'])
    else:
        geo = N(nt, 'ShaderNodeNewGeometry')
        s = N(nt, 'ShaderNodeMapRange'); s.inputs['To Min'].default_value = 1; s.inputs['To Max'].default_value = -1
        L(geo.outputs['Backfacing'], s.inputs['Value'])
        fn = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); L(nmap.outputs[0], fn.inputs[0]); L(s.outputs[0], fn.inputs['Scale'])
        dif = N(nt, 'ShaderNodeBsdfDiffuse'); L(c2.outputs[0], dif.inputs['Color']); L(fn.outputs[0], dif.inputs['Normal'])
        tr = N(nt, 'ShaderNodeBsdfTranslucent'); L(c2.outputs[0], tr.inputs['Color'])
        neg = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); neg.inputs['Scale'].default_value = -1; L(fn.outputs[0], neg.inputs[0])
        L(neg.outputs[0], tr.inputs['Normal'])
        tmap = N(nt, 'ShaderNodeTexImage', image=image(base + '_translucency.png', True)); L(uv.outputs[0], tmap.inputs[0])
        k = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); k.inputs[1].default_value = .35; L(tmap.outputs['Color'], k.inputs[0])
        both = N(nt, 'ShaderNodeMixShader'); L(k.outputs[0], both.inputs[0]); L(dif.outputs[0], both.inputs[1]); L(tr.outputs[0], both.inputs[2])
        alpha = tx.outputs['Alpha']
        if ramped:
            dot = N(nt, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); L(geo.outputs['True Normal'], dot.inputs[0]); L(geo.outputs['Incoming'], dot.inputs[1])
            ab = N(nt, 'ShaderNodeMath', operation='ABSOLUTE'); L(dot.outputs['Value'], ab.inputs[0])
            fade = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); fade.inputs['From Min'].default_value = .06; fade.inputs['From Max'].default_value = .30
            fade.inputs['To Min'].default_value = .45; L(ab.outputs[0], fade.inputs['Value'])
            am = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(alpha, am.inputs[0]); L(fade.outputs[0], am.inputs[1])
            alpha = am.outputs[0]
        cut = N(nt, 'ShaderNodeMath', operation='GREATER_THAN'); cut.inputs[1].default_value = .24 if base == 'pine' else .4; L(alpha, cut.inputs[0])
        clear = N(nt, 'ShaderNodeBsdfTransparent')
        mix = N(nt, 'ShaderNodeMixShader'); L(cut.outputs[0], mix.inputs[0]); L(clear.outputs[0], mix.inputs[1]); L(both.outputs[0], mix.inputs[2])
        L(mix.outputs[0], out.inputs['Surface'])
        m.surface_render_method = 'DITHERED'
    m.use_backface_culling = False
    mats[key] = m
    return m


trees = {}


def load(tree, lod=0, preset=1):
    key = (tree, lod, preset)
    if key not in trees:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f'{OUT}/{tree}/lod{lod}.glb' if '/' not in tree else f'{tree}/lod{lod}.glb')
        obs = [o for o in set(bpy.data.objects) - before if o.type == 'MESH']
        assert len(obs) == 1, obs
        o = obs[0]
        for slot in o.material_slots:
            slot.material = material(slot.material.name.split('.')[0], preset)
        me = o.data
        me['rot'] = list(o.rotation_quaternion) if o.rotation_mode == 'QUATERNION' else list(o.rotation_euler)
        bpy.data.objects.remove(o)
        trees[key] = me
    return trees[key]


def place(tree, pos=(0, 0, 0), yaw=0, scale=1, lod=0, tint=(1, 1, 1), preset=1):
    o = bpy.data.objects.new(tree, load(tree, lod, preset))
    o.location = pos; o.rotation_euler = (0, 0, yaw); o.scale = (scale,) * 3
    o.color = (*tint, 1)
    scene.collection.objects.link(o)
    return o


def flat(name, colour, rough=.95):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value = rough
    return m


def box(x0, x1, y0, y1, z0, z1, mat):
    v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    me = bpy.data.meshes.new('b'); me.from_pydata(v, [], f); me.materials.append(mat)
    o = bpy.data.objects.new('b', me); scene.collection.objects.link(o)
    return o


def stage(street=False):
    for o in list(scene.collection.objects):
        bpy.data.objects.remove(o)
    w = bpy.data.worlds.new('sky'); scene.world = w; w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N(nt, 'ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position = 0; e[0].color = (.55, .62, .70, 1)
    e[1].position = .7; e[1].color = (.16, .30, .62, 1)
    mid = ramp.color_ramp.elements.new(.18); mid.color = (.42, .58, .82, 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 5.0; sun.color = (1.0, .93, .82); sun.angle = math.radians(.6)
    so = bpy.data.objects.new('sun', sun); scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(52), 0, math.radians(38))
    fill = bpy.data.lights.new('fill', 'SUN'); fill.energy = .6; fill.color = (.75, .82, 1.0); fill.use_shadow = False
    fo = bpy.data.objects.new('fill', fill); scene.collection.objects.link(fo)
    fo.rotation_euler = (math.radians(70), 0, math.radians(-100))
    g = flat('ground', (.085, .10, .030))
    box(-400, 400, -400, 400, -1, 0, g)
    if street:
        box(-200, 200, -9.5, -2.5, 0, .02, flat('road', (.045, .045, .05), .8))
        box(-200, 200, -1.9, -.4, 0, .03, flat('walk', (.3, .29, .27), .8))


def camera(pos, target, hfov=65, res=(900, 1000)):
    cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'HORIZONTAL'
    cam.angle = math.radians(hfov)
    o = bpy.data.objects.new('cam', cam); scene.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = o
    scene.render.resolution_x, scene.render.resolution_y = res
    return o


def shot(name):
    scene.render.filepath = f'{PIC}/{name}.png'
    bpy.ops.render.render(write_still=True)


def height(tree):
    me = load(tree)
    # glTF Y-up becomes Blender Z-up on import
    return max(v.co.z for v in me.vertices)


def unlit(mname, mode):
    """flat materials for impostor baking: mode 'alb' or 'nrm'."""
    leaf = mname.startswith('leaf_')
    base = mname[5:] if leaf else mname
    m = bpy.data.materials.new(mode + mname)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = N(nt, 'ShaderNodeOutputMaterial')
    uv = N(nt, 'ShaderNodeUVMap', uv_map='UVMap')
    tx = N(nt, 'ShaderNodeTexImage', image=image(base + '_albedo.png')); L(uv.outputs[0], tx.inputs[0])
    em = N(nt, 'ShaderNodeEmission')
    if mode == 'alb':
        col = N(nt, 'ShaderNodeVertexColor', layer_name='Color')
        c1 = N(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); L(tx.outputs['Color'], c1.inputs[0]); L(col.outputs['Color'], c1.inputs[1])
        aux = N(nt, 'ShaderNodeUVMap', uv_map='UVMap.003')
        sx = N(nt, 'ShaderNodeSeparateXYZ'); L(aux.outputs[0], sx.inputs[0])
        ao = N(nt, 'ShaderNodeMapRange'); ao.inputs['To Min'].default_value = .45; L(sx.outputs[0], ao.inputs['Value'])
        c2 = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); L(c1.outputs[0], c2.inputs[0]); L(ao.outputs[0], c2.inputs['Scale'])
        L(c2.outputs[0], em.inputs['Color'])
    else:
        geo = N(nt, 'ShaderNodeNewGeometry')
        nn = geo.outputs['Normal']
        if leaf:
            s = N(nt, 'ShaderNodeMapRange'); s.inputs['To Min'].default_value = 1; s.inputs['To Max'].default_value = -1
            L(geo.outputs['Backfacing'], s.inputs['Value'])
            fn = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); L(nn, fn.inputs[0]); L(s.outputs[0], fn.inputs['Scale'])
            nn = fn.outputs[0]
        sp = N(nt, 'ShaderNodeSeparateXYZ'); L(nn, sp.inputs[0])
        ny = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); ny.inputs[1].default_value = -1; L(sp.outputs['Y'], ny.inputs[0])
        cb = N(nt, 'ShaderNodeCombineXYZ'); L(sp.outputs['X'], cb.inputs['X']); L(sp.outputs['Z'], cb.inputs['Y']); L(ny.outputs[0], cb.inputs['Z'])
        h = N(nt, 'ShaderNodeVectorMath', operation='MULTIPLY_ADD'); h.inputs[1].default_value = (.5, .5, .5); h.inputs[2].default_value = (.5, .5, .5)
        L(cb.outputs[0], h.inputs[0]); L(h.outputs[0], em.inputs['Color'])
    if leaf:
        cut = N(nt, 'ShaderNodeMath', operation='GREATER_THAN'); cut.inputs[1].default_value = .5; L(tx.outputs['Alpha'], cut.inputs[0])
        clear = N(nt, 'ShaderNodeBsdfTransparent')
        mix = N(nt, 'ShaderNodeMixShader'); L(cut.outputs[0], mix.inputs[0]); L(clear.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2])
        L(mix.outputs[0], out.inputs['Surface'])
        m.surface_render_method = 'DITHERED'
    else:
        L(em.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = False
    return m


def impostor(tree):
    import json
    for o in list(scene.collection.objects):
        bpy.data.objects.remove(o)
    scene.world = None
    me = load(tree).copy()
    o = bpy.data.objects.new(tree, me); scene.collection.objects.link(o)
    names = [m.name[2:] for m in me.materials]
    xs = max(math.hypot(v.co.x, v.co.y) for v in me.vertices)
    top = max(v.co.z for v in me.vertices); bot = -.05
    size = max(top - bot, 2 * xs) * 1.02
    cam = bpy.data.cameras.new('o'); cam.type = 'ORTHO'; cam.ortho_scale = size
    co = bpy.data.objects.new('o', cam); scene.collection.objects.link(co); scene.camera = co
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.dither_intensity = 0
    scene.eevee.taa_render_samples = 16
    scene.view_settings.look = 'None'; scene.view_settings.exposure = 0
    tmp = f'{PIC}/imp_tmp'; os.makedirs(tmp, exist_ok=True)
    for mode in ('alb', 'nrm'):
        scene.view_settings.view_transform = 'Standard' if mode == 'alb' else 'Raw'
        for i, mn in enumerate(names):
            me.materials[i] = unlit(mn, mode)
        for k in range(8):
            a = k * math.pi / 4
            d = Vector((math.sin(a), -math.cos(a), 0))
            co.location = d * 80 + Vector((0, 0, bot + size / 2))
            co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = f'{tmp}/{tree}_{mode}_{k}.png'
            bpy.ops.render.render(write_still=True)
    json.dump({'frame_m': round(size, 3), 'bottom_m': bot, 'columns': 4, 'rows': 2, 'cell_px': 512},
              open(f'{OUT}/{tree}/impostor.json', 'w'))


def billboard(tree, pos, k=0):
    """view k of the baked impostor as a camera-facing card, lit through its normal sheet."""
    import json
    info = json.load(open(f'{OUT}/{tree}/impostor.json'))
    S = info['frame_m']; b = info['bottom_m']
    me = bpy.data.meshes.new('imp')
    me.from_pydata([(-S / 2, 0, b), (S / 2, 0, b), (S / 2, 0, b + S), (-S / 2, 0, b + S)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    u0, v0 = (k % 4) / 4, 1 - (k // 4 + 1) / 2
    for i, (u, v) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = (u0 + u / 4, v0 + v / 2)
    m = bpy.data.materials.new('imp'); m.use_nodes = True
    nt = m.node_tree; L = nt.links.new
    bsdf = nt.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value = .7
    bsdf.inputs['Specular IOR Level'].default_value = .1
    a = N(nt, 'ShaderNodeTexImage', image=bpy.data.images.load(f'{OUT}/{tree}/impostor_albedo.png'))
    nim = bpy.data.images.load(f'{OUT}/{tree}/impostor_normal.png'); nim.colorspace_settings.name = 'Non-Color'
    n = N(nt, 'ShaderNodeTexImage', image=nim)
    L(a.outputs['Color'], bsdf.inputs['Base Color'])
    cut = N(nt, 'ShaderNodeMath', operation='GREATER_THAN'); cut.inputs[1].default_value = .5; L(a.outputs['Alpha'], cut.inputs[0])
    L(cut.outputs[0], bsdf.inputs['Alpha'])
    dec = N(nt, 'ShaderNodeVectorMath', operation='MULTIPLY_ADD'); dec.inputs[1].default_value = (2, 2, 2); dec.inputs[2].default_value = (-1, -1, -1)
    L(n.outputs['Color'], dec.inputs[0])
    sp = N(nt, 'ShaderNodeSeparateXYZ'); L(dec.outputs[0], sp.inputs[0])
    neg = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); neg.inputs[1].default_value = -1; L(sp.outputs['Z'], neg.inputs[0])
    cb = N(nt, 'ShaderNodeCombineXYZ'); L(sp.outputs['X'], cb.inputs['X']); L(neg.outputs[0], cb.inputs['Y']); L(sp.outputs['Y'], cb.inputs['Z'])
    L(cb.outputs[0], bsdf.inputs['Normal'])
    m.surface_render_method = 'DITHERED'
    me.materials.append(m)
    o = bpy.data.objects.new('imp', me); o.location = pos; scene.collection.objects.link(o)
    return o


for job in JOBS:
    kind, _, rest = job.partition(':')
    if kind == 'views':
        stage()
        place(rest)
        H = height(rest)
        camera((0, -5, 1.7), (0, 0, min(H * .46, 6.5)), 74, (800, 1000)); shot(f'{rest}_05m')
        camera((0, -15, 1.7), (0, 0, H * .46), 2 * math.degrees(math.atan(max(H * .62, 6) / 15 * .8)), (800, 1000)); shot(f'{rest}_15m')
        # 60 m at the game's field of view, then a crop around the tree
        camera((0, -60, 1.7), (0, 0, H * .5), 2 * math.degrees(math.atan(max(H * .62, 5) / 60 * .8)), (480, 600)); shot(f'{rest}_60m')
    elif kind == 'far':
        stage()
        lst = rest.split(',')
        for i, t in enumerate(lst):
            x = (i - (len(lst) - 1) / 2) * 42
            place(t, (x - 13, 0, 0)); place(t, (x, 0, 0), lod=2); billboard(t, (x + 13, 0, 0))
        d = 42 * len(lst) * .95
        camera((0, -d, 1.7), (0, 0, 8), 2 * math.degrees(math.atan(21.5 * len(lst) / d)), (1600, 520)); shot('far_lod0_lod2_impostor')
    elif kind == 'vs':
        # vs:<new tree>,<today dir>,<today height scale>,<metres>: same height, sun and camera
        new, old, k, dist = rest.split(',')
        dist = float(dist); k = float(k)
        for label, tree, sc in (('old', old, k), ('new', new, 1.0)):
            stage()
            place(tree, scale=sc)
            H = height(new)
            camera((0, -dist, 1.7), (0, 0, H * .50), 2 * math.degrees(math.atan(H * .62 / 15 * .9)), (800, 1000))
            shot(f'vs_{new}_{int(dist)}m_{label}')
    elif kind == 'presets':
        stage()
        H = height(rest); gap = max(H * .85, 9)
        for p in range(3):
            place(rest, ((p - 1) * gap, 0, 0), preset=p)
        d = gap * 2.4
        camera((0, -d, 1.7), (0, 0, H * .48), 2 * math.degrees(math.atan(gap * 1.55 / d)), (1600, 800)); shot(f'{rest}_presets')
    elif kind == 'imp':
        impostor(rest)
    elif kind == 'lods':
        stage()
        H = height(rest)
        gap = max(H * .8, 8)
        for l in range(3):
            place(rest, ((l - 1) * gap, 0, 0), lod=l)
        d = gap * 2.4
        camera((0, -d, 1.7), (0, 0, H * .48), 2 * math.degrees(math.atan(gap * 1.55 / d)), (1600, 800)); shot(f'{rest}_lods')
    elif kind == 'street':
        name, _, lst = rest.partition(':')
        lst = lst.split(',')
        stage(True)
        rng = random.Random(4)
        x = 0
        for i, t in enumerate(lst):
            place(t, (-15 + i * 8.6, 1.6 + rng.uniform(-.8, 1.4), 0), rng.uniform(0, 6.28), rng.uniform(.92, 1.05))
        camera((-25, -7.5, 1.7), (-2, 1.0, 5.4), 70, (1600, 900)); shot(f'{name}_street')
        camera((4, -30, 1.7), (4, 0, 6.5), 74, (1600, 800)); shot(f'{name}_front')
