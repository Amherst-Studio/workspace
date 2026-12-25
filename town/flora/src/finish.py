"""Collect out/manifest.json. usage: geo/run.sh py flora/src/finish.py OUTDIR"""
import sys, json, glob, os

OUT = sys.argv[1]
atlas = json.load(open(f'{OUT}/textures/atlas.json'))
trees = []
for p in sorted(glob.glob(f'{OUT}/*/tree.json')):
    t = json.load(open(p)); d = os.path.basename(os.path.dirname(p))
    t['files'] = {f'lod{i}': f'{d}/lod{i}.glb' for i in range(3)}
    t['impostor'] = dict(json.load(open(f'{OUT}/{d}/impostor.json')), albedo=f'{d}/impostor_albedo.png', normal=f'{d}/impostor_normal.png')
    trees.append(t)
manifest = {
    'units': 'metres', 'axes': 'glTF: Y up, right handed; trunk base at origin, foot slightly below y=0',
    'mesh': 'two primitives per GLB, in order: [0] bark, [1] leaves (alpha mask, two sided)',
    'vertex_channels': {
        'POSITION': 'float3', 'NORMAL': 'float3; on leaves a crown-shaped shading normal, do NOT flip it for back faces',
        'TANGENT': 'float4, w = bitangent sign', 'TEXCOORD_0': 'texture UV, glTF origin top left; bark tiles, 1 unit = 1 m up and about 0.9 m round',
        'TEXCOORD_1': 'x = trunk sway weight 0..1 ((height/tree height)^2), y = branch sway weight 0..1 (0 on the bole, grows along each limb)',
        'TEXCOORD_2': 'x = flutter phase 0..1 (random per spray / per limb), y = flutter weight (0 at the foot of a spray, 1 at its tip; 0 on bark)',
        'TEXCOORD_3': 'x = ambient occlusion 0..1 (1 = open), y = 0 on bark, 1 on leaves',
        'COLOR_0': 'float4 linear; rgb = autumn leaf tint (multiply with albedo), white on bark; a = 1, unused',
        'note': 'values above are as stored. A glTF loader that flips V for Unity will also flip the y of TEXCOORD_1..3: use 1-y or read them raw.'},
    'shading': {'alpha_cutoff': 0.5, 'leaf_albedo': 'atlas.rgb (sRGB) * COLOR_0.rgb * per instance tint', 'ambient_occlusion': 'albedo *= lerp(0.28, 1, TEXCOORD_3.x)',
                'leaf_roughness': 0.62, 'leaf_specular': 'low', 'normal_maps': 'OpenGL (+Y); leaf strength 0.5', 'translucency': 'mask PNG, colour = leaf albedo * mask * 0.85',
                'instance_tint_range': 'multiply rgb by 0.85..1.1 per instance, small hue shift only'},
    'lod_distances_m': [0, 25, 60, 140],
    'impostor': '8 views, 4 columns x 2 rows, view k (row major) seen from azimuth k*45 deg measured from +Z towards +X. Square frame frame_m wide and high, bottom edge at y=bottom_m, centred on the trunk. Normal sheet is object space, glTF axes, n*0.5+0.5, linear. Albedo already has occlusion baked in.',
    'textures': {
        'bark': {n: {'albedo': f'textures/bark_{n}_albedo.png', 'normal': f'textures/bark_{n}_normal.png', 'size': 1024} for n in sorted({t['bark'][5:] for t in trees})},
        'leaf_atlas': {a: {'albedo_alpha': f'textures/{a}_albedo.png', 'normal': f'textures/{a}_normal.png', 'translucency': f'textures/{a}_translucency.png', 'size': 2048, 'tiles': {k: v['cell'] for k, v in atlas[a].items()}} for a in atlas}},
    'trees': trees}
json.dump(manifest, open(f'{OUT}/manifest.json', 'w'), indent=1)
print(len(trees), 'trees in manifest')
