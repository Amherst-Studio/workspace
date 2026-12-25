"""Four pictures of a vehicle on one sheet: front, back, side and seat, with a 1.8 m person.   town/geo/run.sh blender ../vehicles/render.py <name> [--color 0] [--lod 0] [--samples 40] [--age 0..3] [--turn part=deg,part=deg] [--views front,back,side,seat] [--out file]"""
import bpy, sys, math, json, os, numpy as np, mathutils
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/models', D + '/../geo/lib']
from _kit import *
D = os.path.dirname(os.path.abspath(__file__))                                                                          # the kit has a D of its own
A = sys.argv[sys.argv.index('--') + 1:]; name = A.pop(0); opt = dict(color='0', lod='0', samples='40', turn='', views='front,back,side,seat', out='', size='1000x700', age='')
while A: k = A.pop(0); opt[k[2:]] = A.pop(0)
z = np.load(f'{D}/out/{name}.npz', allow_pickle=False); META = json.loads(str(z['meta'])); L = opt['lod']; tint = META['colors'][int(opt['color']) % len(META['colors'])]; ROLE = dict(accent=tint['accent'], trim=tint['trim'], door='#333333', sash='#333333')
lin = lambda h: [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mats = {}; METAL = dict(metal=.7, chrome=1., carpaint=.25)
def mat(slot):
    if slot in mats: return mats[slot]
    m = bpy.data.materials.new(slot); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'c'; N.links.new(c.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = max(.06, 1 - mesh.SMOOTH[slot]); b.inputs['Metallic'].default_value = METAL.get(slot, 0)
    if slot == 'carpaint': b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .05; b.inputs['Roughness'].default_value = .4
    if slot == 'lamp': N.links.new(c.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .35
    g = N.nodes.new('ShaderNodeNewGeometry'); tr = N.nodes.new('ShaderNodeBsdfTransparent'); mx = N.nodes.new('ShaderNodeMixShader'); o = N.nodes['Material Output']; last = b.outputs[0]
    if slot == 'glass': gl = N.nodes.new('ShaderNodeMixShader'); t2 = N.nodes.new('ShaderNodeBsdfTransparent'); t2.inputs[0].default_value = (.62, .7, .68, 1); fr = N.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; ad = N.nodes.new('ShaderNodeMath'); ad.inputs[1].default_value = .06; N.links.new(fr.outputs[0], ad.inputs[0]); N.links.new(ad.outputs[0], gl.inputs[0]); N.links.new(t2.outputs[0], gl.inputs[1]); gs = N.nodes.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value = .03; N.links.new(gs.outputs[0], gl.inputs[2]); last = gl.outputs[0]
    N.links.new(g.outputs['Backfacing'], mx.inputs[0]); N.links.new(last, mx.inputs[1]); N.links.new(tr.outputs[0], mx.inputs[2]); N.links.new(mx.outputs[0], o.inputs[0]); mats[slot] = m; return m        # back faces are invisible, as in the game
AGE = META['ages'][int(opt['age'])] if opt['age'] else META['ages'][tint['age']]
def obj(pos, nrm, slot, color, colors, name, age=None):
    n = len(pos) // 3; me = bpy.data.meshes.new(name); me.vertices.add(n * 3); me.vertices.foreach_set('co', (pos + nrm * .0003).astype(np.float32).ravel()); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', np.arange(n * 3)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 3); me.polygons.foreach_set('loop_total', np.full(n, 3))
    C = np.array([lin(ROLE.get(c, c)) for c in colors], np.float32); col = np.ones((n * 3, 4), np.float32); col[:, :3] = C[color]
    if age is not None:                                                                                               # as the game's shader should: paint fades, then rust, then dirt
        a = age / 255.; k = (slot == mesh.SLOTS.index('carpaint'))[:, None] * AGE['fade']; g = col[:, :3].mean(1, keepdims=True) * .75 + .12; c3 = col[:, :3] * (1 - k) + g * k; q = np.clip(a[:, 1:] * AGE['rust'] * 1.2, 0, 1); c3 = c3 * (1 - q) + np.array(lin(META['rust_color'])) * q; q = np.clip(a[:, :1] * AGE['dirt'], 0, .9); col[:, :3] = c3 * (1 - q) + np.array(lin(META['dirt_color'])) * q
    me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.ravel()); u = np.unique(slot)
    for s in u: me.materials.append(mat(mesh.SLOTS[s]))
    me.polygons.foreach_set('material_index', np.searchsorted(u, slot[::3]).astype(np.int32)); me.update(); me.normals_split_custom_set(nrm.tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
# ---- the vehicle, with parts turned if asked
P, N_, W = z['pos' + L].astype(float), z['nrm' + L].astype(float), z['part' + L]; names = list(META['parts']); turn = {a.split('=')[0]: float(a.split('=')[1]) for a in opt['turn'].split(',') if a}
def chain(n): out = []; [out.append(n)]; p = META['parts'][n]['parent']; return out + (chain(p) if p else [])
for i, n in enumerate(names):
    q = W == i
    for c in chain(n):
        if c in turn:
            p = META['parts'][c]
            if p['kind'] == 'slide': P[q] += np.array(p['axis']) * turn[c] + np.array(p.get('out', [0, 0, 0])) * min(1, turn[c] * 20)
            else: P[q] = rot(P[q], np.array(p['pivot']), p['axis'], turn[c]); N_[q] = rot(N_[q], np.zeros(3), p['axis'], turn[c])
obj(P, N_, z['slot' + L], z['color' + L], z['colors' + L].tolist(), name, z['age' + L].astype(np.float32))
def moved(p, part):
    p = np.array(p, float)
    for c in chain(part or 'body'):
        if c in turn: q = META['parts'][c]; p = p + np.array(q['axis']) * turn[c] if q['kind'] == 'slide' else rot(p, np.array(q['pivot']), q['axis'], turn[c])
    return p
# ---- a person of 1.8 m, standing or on the seat
def knee(a, b, l0, l1, bend):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L_ = min(np.linalg.norm(d), (l0 + l1) * .999); d = unit(d); b = a + d * L_; x = (l0 ** 2 - l1 ** 2 + L_ ** 2) / (2 * L_); h = math.sqrt(max(0, l0 ** 2 - x ** 2)); n = np.asarray(bend, float); n = unit(n - d * (n @ d)); return a + d * x + n * h, b
def person(hip, chest_dir, hands, feet, look=(0, 1, 0), toes=(0, 1, 0), cloth=('#4b5a68', '#33373c'), knees=(0, 1, .4), elbows=(.6, -.6, -1)):
    m = Mesh('person'); hip = np.asarray(hip, float); up = unit(chest_dir); f = unit(look); s = unit(np.cross(f, Z)); skin, (top, leg) = '#b98d6e', cloth; neck = hip + up * .50; head = neck + unit(up + Z * .8) * .2; reach = {}
    loft(m, [[hip + up * t + s * w * math.cos(a) + unit(np.cross(s, up)) * d * math.sin(a) for a in np.arange(12) * math.pi / 6] for t, w, d in ((-.08, .13, .09), (0, .165, .115), (.18, .145, .10), (.36, .18, .115), (.45, .175, .10), (.52, .07, .06))], 'fabric', top); rod(m, neck - up * .02, head - Z * .04, .052, 10, 'paint', skin)
    loft(m, [[head + Z * h + s * w * math.cos(a) + f * (d * math.sin(a) + .01) for a in np.arange(12) * math.pi / 6] for h, w, d in ((-.11, .035, .045), (-.07, .06, .075), (0, .075, .095), (.06, .074, .095), (.10, .05, .07), (.118, .01, .01))], 'paint', skin)
    for x, side in ((1, 'right'), (-1, 'left')):
        sh = neck - up * .06 + s * x * .185; g_ = np.asarray(hands[side], float); g_ = g_ - unit(g_ - sh) * .08; e, h = knee(sh, g_, .31, .27, s * x * elbows[0] + np.array([0, elbows[1], elbows[2]])); pipe(m, [sh, e, h], [.05, .04, .03], 8, 'fabric', top); rod(m, h, h + unit(h - e) * .08, .032, 7, 'paint', skin); reach[side + ' hand'] = np.linalg.norm(g_ - h)
        a = np.asarray(feet[side], float); t = unit(toes); an = a - t * .10 + Z * .085; H = hip + s * x * .09 - Z * .02 * 1; k, an2 = knee(H, an, .44, .43, np.array(knees) + s * x * .12); pipe(m, [H, k, an2], [.082, .058, .042], 9, 'fabric', leg); reach[side + ' foot'] = np.linalg.norm(an - an2); w = np.cross(t, Z); an2 = an2 - Z * .085
        loft(m, [[an2 + t * y + w * q * .04 + Z * h for q, h in ((1, 0), (1, hh), (-1, hh), (-1, 0))] for y, hh in ((-.07, .08), (.05, .09), (.13, .05), (.19, .03))], 'plastic', '#26221f')
    d = m.arrays(); o = obj(d['pos'], d['nrm'], d['slot'], d['color'], d['colors'].tolist(), 'person'); return o, reach
def standing(at, heading=0):
    c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading)); R = lambda x, y, q: np.array([at[0] + x * c - y * s, at[1] + x * s + y * c, q]); return person(R(0, 0, .95), (0, 0, 1), dict(right=R(.27, .04, .80), left=R(-.27, .04, .80)), dict(right=R(.1, .06, 0), left=R(-.1, .06, 0)), look=R(0, 1, 0) - R(0, 0, 0), toes=R(0, 1, 0) - R(0, 0, 0), knees=R(0, 1, 0) - R(0, 0, 0), cloth=('#7a4438', '#35414d'))[0]
LEAN = dict(upright=8, bent=28, low=50, chair=-14, truck=-6, stand=0, ride=10, sport=22)
def seated(s):
    p = moved(s['point'], s.get('part')); f = np.array(s['facing'], float); a = math.radians(LEAN[s['pose']]); hip = p + Z * .085; hands = {}; feet = {}; w = np.cross(f, Z)
    for h in META['handholds']:
        if h.get('seat', 'rider' if s.get('driver') else '') in (s['name'], 'rider' if s.get('driver') else s['name']): hands[h['name'].split('_')[-1]] = moved(h['point'], h.get('part'))
    for h in META['footpoints']:
        if h.get('seat', 'rider' if s.get('driver') else '') in (s['name'], 'rider' if s.get('driver') else s['name']): feet[h['name'].split('_')[-1]] = moved(h['point'], h.get('part'))
    for k, x in (('right', 1), ('left', -1)): hands.setdefault(k, hip + f * .34 + w * x * .13 + Z * .06); feet.setdefault(k, np.array([*(p + f * .52 + w * x * .12)[:2], max(p[2] - .42, .02)]))
    up = f * math.sin(a) + Z * math.cos(a)
    if s.get('driver') and s['pose'] in ('upright', 'bent', 'low', 'ride', 'sport'): hip = hip - f * .03
    o, r = person(hip, up, hands, feet, look=f, toes=f, knees=f + Z * (.5 if s['pose'] in ('chair', 'truck') else .15)); print('saved', name, s['name'], 'cannot reach by', {k: round(float(q), 3) for k, q in r.items() if q > .02}); return o
# ---- studio
W_ = sc.world = bpy.data.worlds.new('w'); W_.use_nodes = True; W_.node_tree.nodes['Background'].inputs[0].default_value = (.72, .80, .92, 1); W_.node_tree.nodes['Background'].inputs[1].default_value = .85
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.6; sun.data.angle = .05; sun.rotation_euler = (math.radians(48), 0, math.radians(35)); sc.collection.objects.link(sun); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.clip_start = .02; sc.collection.objects.link(cam); sc.camera = cam
g = Mesh('g'); g.poly([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], 'concrete', '#8d8f8c'); d = g.arrays(); obj(d['pos'] - [0, 0, .001], d['nrm'], d['slot'], d['color'], d['colors'].tolist(), 'ground')
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(opt['samples']); sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'AgX'; w, h = map(int, opt['size'].split('x')); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.image_settings.file_format = 'PNG'
def look(p, t, fov): p, t = mathutils.Vector(p), mathutils.Vector(t); cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov)
lo, hi = np.array(META['lo']), np.array(META['hi']); S = hi - lo; small = META['kind'] in ('bicycle', 'motorcycle', 'scooter'); R = max(S[1], 1.9); tmp = f'{D}/out/shots/_{name}_{os.getpid()}'; os.makedirs(D + '/out/shots', exist_ok=True); files = []
ppl = standing((hi[0] + .55, .15 if small else S[1] * .22), 90)
for q in opt['views'].split(','):
    ppl.hide_render = False; ppl.location = (0, 0, 0); rid = []; mid = np.array([.25, 0, min(S[2] * .5, 1.5) if not small else .88])
    if q == 'front': look((-R * .72 - .3, R * 1.12 + .6, 1.55), mid if not small else mid - [0, 0, .12], 40 if not small else 56)
    elif q == 'back': look((-R * .72 - .3, -R * 1.12 - .6, 1.6), mid if not small else mid - [0, 0, .12], (46 if S[1] > 9 else 40) if not small else 56)
    elif q == 'side': ppl.location = (lo[0] - hi[0] - 1.1 - (.6 if small else 0), S[1] * .1 if small else 0, 0); look((R * 1.42 + S[0], 0, 1.0), (0, 0, max(.86, S[2] * .48)), 46 if not small else 52)
    elif q == 'seat':
        ppl.hide_render = True
        if small: rid = [seated(s) for s in META['seats']]; look((R * .85 + .3, R * .85, 1.45), (0, .05, .9), 54)
        else: s = next(s for s in META['seats'] if s.get('driver')); p = moved(s['point'], s.get('part')); look(p + [0, -.12, .70], p + [.12 * (-1 if p[0] > 0 else 1), 1.2, .36], 86)
    elif q == 'cabin': ppl.hide_render = True; rid = [seated(s) for s in META['seats']]; s = META['seats'][0]['point']; look((-R * .9, R * .45, 1.6), (0, s[1], s[2] + .3), 34)
    elif q == 'open': ppl.hide_render = True; look((-R * .62, R * .30, 1.5), (0, -.1, .7), 50)
    elif q == 'post': ppl.hide_render = True; s = next(s for s in META['seats'] if s.get('driver')); p = moved(s['point'], s.get('part')); look(p + [.1, -.12, .62], p + [-.42, .7, .1], 60)
    elif q == 'rail': ppl.hide_render = True; s = next(s for s in META['seats'] if s.get('driver')); p = moved(s['point'], s.get('part')); look(p + [0, -.12, .60], p + [1.0, .35, .85], 60)
    elif q == 'top': ppl.hide_render = True; look((.01, 0, R * 1.6), (0, 0, 0), 44)
    elif q == 'drive': p = np.array(META['wheels'][-1]['centre']); look(p + [.75, .5, .35], p + [0, .22, -.02], 50)
    elif q == 'load': ppl.hide_render = True; look((-.25, lo[1] - 1.6, 1.75), (0, lo[1] + 2, 1.35), 62)
    elif q == 'rear': ppl.hide_render = True; s = next(s for s in META['seats'] if s.get('driver')); p = np.array(s['point']); look(p + [.3, .55, .62], p + [.35, -1.6, .25], 80)
    elif q == 'nose': look((.9, hi[1] + 1.1, 1.2), (0, hi[1] - .3, .75), 50)
    lamp_ = None
    if not small and q in ('seat', 'post', 'rail', 'rear', 'load'): lamp_ = bpy.data.objects.new('in', bpy.data.lights.new('in', 'POINT')); lamp_.data.energy = 9; lamp_.data.shadow_soft_size = .25; lamp_.visible_glossy = False; s = next(s for s in META['seats'] if s.get('driver')); lamp_.location = (0, s['point'][1] - .1, s['point'][2] + .62) if q != 'load' else (0, lo[1] + 1.6, 2.2); sc.collection.objects.link(lamp_)
    sc.render.filepath = f'{tmp}_{q}.png'; files.append(sc.render.filepath); bpy.ops.render.render(write_still=True)
    if lamp_: bpy.data.objects.remove(lamp_)
    for o in rid: bpy.data.objects.remove(o)
I = []
for f in files: im = bpy.data.images.load(f); a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); I.append(a.reshape(h, w, 4)[::-1])
c = 1 if len(I) == 1 else 2; sheet = np.ones((h * ((len(I) + c - 1) // c), w * c, 4), np.float32)
for i, a in enumerate(I): sheet[h * (i // c):h * (i // c + 1), w * (i % c):w * (i % c + 1)] = a
out = opt['out'] or f'{D}/out/shots/{name}.jpg'; im = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet[::-1].ravel()); im.filepath_raw = out; im.file_format = 'JPEG'; im.save(quality=88); [os.remove(f) for f in files]; print('saved', out)
