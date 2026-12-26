"""Many pictures from one Blender: ./run.sh blender cloud/houses_render.py <merged dir> <out dir> [--size 480x320] [--views street,three]
[--samples 12] [--threads 1] ids..   Materials, light and lens are those of lib/preview.py; the ground is the game's (cloud/houses.py merge).
A landmark and a kit house are drawn alike. street: eye 1.65 m over the ground, at least 14 m off the front. road: the same eye, far enough back
to see all of a long building. three: from above the
left front corner. back: the same from behind."""
import bpy, sys, math, json, os, warnings, numpy as np
import mathutils
warnings.filterwarnings('ignore')
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, G + '/lib')
from mesh import SLOTS, SMOOTH
A = sys.argv[sys.argv.index('--') + 1:]
src, out = A.pop(0), A.pop(0)
opt = dict(size='480x320', views='street,three', samples='12', threads='1')
ids = []
while A:
    a = A.pop(0)
    if a[:2] == '--':
        opt[a[2:]] = A.pop(0)
    else:
        ids.append(a)
os.makedirs(out, exist_ok=True)
lin = lambda h: [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
scale = json.load(open(G + '/tex/scale.json'))
mats = {}


def mat(slot):
    if slot in mats:
        return mats[slot]
    m = bpy.data.materials.new(slot)
    m.use_nodes = True
    m.use_backface_culling = True
    N = m.node_tree
    b = N.nodes['Principled BSDF']
    c = N.nodes.new('ShaderNodeVertexColor')
    c.layer_name = 'c'
    b.inputs['Roughness'].default_value = 1 - SMOOTH.get(slot, .1)
    b.inputs['Metallic'].default_value = .7 if slot in ('metal', 'roof_seam') else 0
    p, col = f'{G}/tex/{slot}.png', c.outputs['Color']
    if os.path.exists(p):
        t = N.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(p)
        t.image.colorspace_settings.name = 'Non-Color'      # mean .5 = neutral, as the game's detail maps are
        u = N.nodes.new('ShaderNodeUVMap')
        u.uv_map = 'm'
        s = N.nodes.new('ShaderNodeVectorMath')
        s.operation = 'SCALE'
        s.inputs['Scale'].default_value = 1 / scale.get(slot, 2.)
        N.links.new(u.outputs[0], s.inputs[0])
        N.links.new(s.outputs[0], t.inputs[0])
        x = N.nodes.new('ShaderNodeMix')
        x.data_type, x.blend_type = 'RGBA', 'OVERLAY'
        x.inputs[0].default_value = .85
        N.links.new(col, x.inputs[6])
        N.links.new(t.outputs[0], x.inputs[7])
        col = x.outputs[2]
        q = N.nodes.new('ShaderNodeBump')
        q.inputs['Distance'].default_value, q.inputs['Strength'].default_value = .02, .6
        N.links.new(t.outputs[0], q.inputs['Height'])
        N.links.new(q.outputs[0], b.inputs['Normal'])
    N.links.new(col, b.inputs['Base Color'])
    mats[slot] = m
    return m


def soup(name, pos, nrm=None, uv=None, slot=None, color=None):
    n = len(pos) // 3
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * 3)
    me.vertices.foreach_set('co', pos.ravel())
    me.loops.add(n * 3)
    me.loops.foreach_set('vertex_index', np.arange(n * 3))
    me.polygons.add(n)
    me.polygons.foreach_set('loop_start', np.arange(n) * 3)
    me.polygons.foreach_set('loop_total', np.full(n, 3))
    col = np.ones((n * 3, 4), np.float32)
    if uv is not None:
        me.uv_layers.new(name='m').data.foreach_set('uv', uv.ravel())
        names, ix = np.unique(color, return_inverse=True)
        col[:, :3] = np.array([lin(c) for c in names.tolist()], np.float32)[ix]
        u = np.unique(slot)
        for s in u:
            me.materials.append(mat(SLOTS[s]))
        me.polygons.foreach_set('material_index', np.searchsorted(u, slot[::3]).astype(np.int32))
    else:
        col[:, :3] = lin('#5c6b38')
        me.materials.append(mat('grass'))
    me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.ravel())
    me.update()
    if nrm is not None:
        me.normals_split_custom_set(nrm.tolist())
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


W = sc.world = bpy.data.worlds.new('w')
W.use_nodes = True
W.node_tree.nodes['Background'].inputs[0].default_value = (.52, .66, .9, 1)
W.node_tree.nodes['Background'].inputs[1].default_value = .75
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy, sun.data.angle = 4.2, .01
sun.rotation_euler = (math.pi / 2 - math.radians(38), 0, math.pi - math.radians(215))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.angle, cam.data.clip_end = math.radians(38), 2000
w, h = map(int, opt['size'].split('x'))
sc.render.engine = 'CYCLES'
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 'CPU', int(opt['samples']), True, 3
sc.render.threads_mode, sc.render.threads = 'FIXED', int(opt['threads'])
sc.view_settings.view_transform, sc.view_settings.exposure = 'Standard', -.35
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.image_settings.file_format, sc.render.image_settings.quality = 'JPEG', 90
for i in ids:
    d = np.load(f'{src}/{i}.npz')
    pos, ground = d['pos'], d['ground']
    made = [soup(i, pos, d['nrm'], d['uv'], d['slot'], d['color']), soup('ground', ground)]
    up = pos[pos[:, 2] > .3]
    lo, hi = up.min(0), up.max(0)
    lo[2] = min(0, float(np.median(ground[:, 2])))
    c = mathutils.Vector((lo + hi) / 2)
    r = float(np.linalg.norm(hi - lo)) / 2
    for v in opt['views'].split(','):
        dist = r / math.tan(math.radians(19)) * (1.16 if v != 'close' else .5)
        k = mathutils.Vector(dict(street=(-.35, -1, 0), three=(-.62, -.8, .36), back=(.62, .8, .36), close=(-.45, -.85, .05), road=(-.6, -1, 0))[v]).normalized()
        p = c + k * (max(dist * .75, 14) if v == 'street' else dist)
        if v in ('street', 'road'):
            near = np.argmin(((ground[:, :2] - np.array(p[:2])) ** 2).sum(1))
            p.z = float(ground[near, 2]) + 1.65
        cam.location = p
        cam.rotation_euler = (c - p).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{os.path.abspath(out)}/{i}-{v}.jpg'
        bpy.ops.render.render(write_still=True)
    for o in made:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
print('saved', len(ids), 'houses')
