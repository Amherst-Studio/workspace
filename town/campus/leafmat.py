"""The leaf and bark shader of the review pictures, copied from town/flora/src/render3.py, for use inside render.py."""
import bpy, os, math
import numpy as np
from mathutils import Vector
FL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flora')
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


AMB = sky_fit(); EEVEE = False
images = {}; mats = {}


def image(name, data=False):
    if name not in images:
        im = bpy.data.images.load(f'{FL}/out3/textures/{name}')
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


meshes = {}
def tree(name, lod, sun):
    """Mesh of a tree or shrub at a level, with its materials."""
    if (name, lod) not in meshes:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{FL}/out3/{name}/lod{lod}.glb'); new = [o for o in set(bpy.data.objects) - before]; o = [o for o in new if o.type == 'MESH'][0]
        for s in o.material_slots: s.material = material(s.material.name.split('.')[0], sun)
        meshes[(name, lod)] = o.data; [bpy.data.objects.remove(q) for q in new]
    return meshes[(name, lod)]
