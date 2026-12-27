"""Check the finished files: ../../../_worktrees/geo/run.sh py check.py [folder name]. Reads the .bin and .json as the game would and compares with the .npz."""
import sys, os, json, struct, numpy as np
D = sys.argv[1] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__)); name = sys.argv[-1] if len(sys.argv) > 1 else 'highlander'; bad = 0
def say(ok, what):
    global bad; bad += not ok; print('ok  ' if ok else 'FAIL', what)
J = json.load(open(f'{D}/{name}.json')); raw = open(f'{D}/{name}.bin', 'rb').read(); Z = np.load(f'{D}/{name}.npz'); S = J['spec']; parts = {p['name']: p for p in J['parts']}; two = set(J['doubleSided']); unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-20)
mg, ver, nl, st = struct.unpack_from('<4sIII', raw); say((mg, ver, nl, st, len(raw)) == (b'ACAR', 1, len(J['lods']), J['vertexStride'], J['bytes']), f'header {mg} version {ver}, {nl} levels, {len(raw)} bytes')
limits = J.get('limits', [60000, 6500, 750]); level = []
for i, L in enumerate(J['lods']):
    V = np.frombuffer(raw, '<f4', L['vertexCount'] * 12, L['vertexOffset']).reshape(-1, 12).astype(float); I = np.frombuffer(raw, '<u4', L['indexCount'], L['indexOffset']).reshape(-1, 3); W = V.copy(); own = np.empty(len(I), int); sl = np.empty(len(I), object); inside = 0; ok = True
    for k, s in enumerate(L['submeshes']):
        a, b, c, d = s['vertexStart'], s['vertexCount'], s['indexStart'] // 3, s['indexCount'] // 3; W[a:a + b, :3] += parts[s['part']]['pivot']; own[c:c + d] = k; sl[c:c + d] = s['slot']; ok &= I[c:c + d].min() >= a and I[c:c + d].max() < a + b; inside += d * (parts[s['part']]['group'] == 'interior')
    P = W[I][:, :, :3]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(fn, axis=1) / 2; N = W[:, 3:6]; ln = np.linalg.norm(N, axis=1); dot = (unit(fn)[:, None] * N[I]).sum(2)
    print(f'-- level {i}: {len(I)} triangles, {len(V)} points, {len(L["submeshes"])} pieces, inside {inside}'); say(len(I) <= limits[i], f'at most {limits[i]} triangles'); say(ok, 'indices stay within their piece'); say(np.isfinite(V).all(), 'all numbers finite'); say(abs(ln - 1).max() < 2e-3, f'normals have length 1 (worst {abs(ln - 1).max():.1e})')
    flat = ar < 1e-10; say(not flat.any(), f'triangles without area: {flat.sum()}'); say((dot.max(1) > 0).mean() > .9995, f'triangles facing against all their normals: {(dot.max(1) <= 0).sum()}')
    q = Z[f'pos{i}'].reshape(-1, 3, 3); say(len(q) == len(I) and abs(q - P).max() < 1e-4, 'npz holds the same triangles')
    # open edges: edges with only one triangle, by piece; sheets have them by design (panels, glass); report where a one-sided sheet is thin
    key = np.round(P / 2e-5).astype(np.int64).reshape(-1, 3); _, w = np.unique(key, axis=0, return_inverse=True); w = w.reshape(-1, 3); e = np.concatenate([np.c_[w[:, k], w[:, (k + 1) % 3], own] for k in range(3)]); e[:, :2].sort(1); _, n = np.unique(e, axis=0, return_counts=True); E = len(n); say((n > 2).mean() < .02, f'edges shared by more than two triangles: {(n > 2).sum()} of {E}'); print(f'     open edges (panel borders, glass, badges): {(n == 1).sum()} of {E}'); level.append((W, I, own, P, sl))
W, I, own, P, sl = level[0]; pn = np.array([s['part'] for s in J['lods'][0]['submeshes']])[own]; A = lambda m: P[m].reshape(-1, 3)
if len(J['lods']) and J.get('insideAtLeast'): n = sum(parts[p]['group'] == 'interior' for p in pn); say(n >= J['insideAtLeast'], f'inside at least {J["insideAtLeast"]}: {n}')
print('-- size against the published figures (m)'); mir = np.isin(pn, ['door_fl', 'door_fr']) & (abs(P[:, :, 0]).max(1) > S['width'] / 2 + .004); plate = np.isin(sl.astype(str), ['plate']); q = A(~mir & ~plate & ~np.char.startswith(pn.astype(str), 'wheel') & ~np.isin(pn, J.get('heightWithout', []))); body = np.isin(pn, ['body', 'hood', 'tailgate', 'door_fl', 'door_fr', 'door_rl', 'door_rr']) & ~mir & ~plate; b = A(body)
for what, got, want, tol in (('length', np.ptp(b[:, 1]), S['length'], .02), ('width without mirrors', np.ptp(b[:, 0]), S['width'], .02), ('height', q[:, 2].max(), S['height'], .01)): say(abs(got - want) < tol, f'{what} {got:.3f}, published {want}')
wh = {n: A(np.char.startswith(pn.astype(str), 'wheel_' + n)) for n in ('fl', 'fr', 'rl', 'rr')}; mid = {n: (w.min(0) + w.max(0)) / 2 for n, w in wh.items()}; piv = {n: np.array(parts['wheel_' + n]['pivot']) for n in wh}
say(abs(piv['fr'][1] - piv['rr'][1] - S['wheelbase']) < 1e-3, f'wheelbase {piv["fr"][1] - piv["rr"][1]:.3f}, published {S["wheelbase"]}')
for a, k in (('f', 'track_front'), ('r', 'track_rear')): say(abs(piv[a + 'r'][0] - piv[a + 'l'][0] - S[k]) < 1e-3, f'{k} {piv[a + "r"][0] - piv[a + "l"][0]:.3f}, published {S[k]}')
lowest = b[:, 2].min(); u = A((pn == 'body') & (abs(P[:, :, 0]).max(1) < .6)); say(u[:, 2].min() >= S['clearance'] - .003, f'lowest point of the body between the wheels {u[:, 2].min():.3f}, published clearance {S["clearance"]} (splash guards {lowest:.3f})')
print('-- wheels and pivots')
for n, w in wh.items(): say(abs(w[:, 2].min()) < .004, f'wheel {n} stands on the ground: lowest point {w[:, 2].min() * 1000:+.1f} mm'); say(abs(mid[n][1:] - piv[n][1:]).max() < .004, f'wheel {n} turns about its middle: off by {abs(mid[n][1:] - piv[n][1:]).max() * 1000:.1f} mm')
R = lambda ax, d: (lambda a, t, K: np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K)(np.array(ax, float), np.radians(d), np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]], float))
def with_children(n): return {n} | {k for p in parts.values() if p['parent'] == n for k in with_children(p['name'])}
for n, out in (('door_fl', 0), ('door_fr', 0), ('door_rl', 0), ('door_rr', 0), ('hood', 2), ('tailgate', 2)):
    if n not in parts: continue
    p = parts[n]; q = A(np.isin(pn, list(with_children(n)))); o = (q - p['pivot']) @ R(p['axis'], p['openAngle']).T + p['pivot']; grow = abs(o[:, 0]).max() - abs(q[:, 0]).max() if out == 0 else o[:, 2].max() - q[:, 2].max() if n == 'hood' else max(q[:, 1].min() - o[:, 1].min(), o[:, 2].max() - q[:, 2].max()); near = np.linalg.norm((q - p['pivot'])[:, :2] if out == 0 else (q - p['pivot'])[:, 1:], axis=1).min(); say(grow > .3, f'{n} opens outward by {grow:.2f} m; hinge {near * 1000:.0f} mm from its nearest point')
sw = A(pn == 'steering'); c = parts['steering']; d = sw - c['pivot']; ax = np.array(c['axis']); r = np.linalg.norm(d - np.outer(d @ ax, ax), axis=1); far = r > r.max() * .97; say(np.linalg.norm(d[far].mean(0) - (d[far].mean(0) @ ax) * ax) < .008, f'steering wheel turns about its middle, radius {r.max():.3f}')
print('-- metadata'); say(len(J['collisionBoxes']) <= 6, f'{len(J["collisionBoxes"])} collision boxes'); lo, hi = np.min([x['min'] for x in J['collisionBoxes']], 0), np.max([x['max'] for x in J['collisionBoxes']], 0); say((lo >= b.min(0) - .01).all() and (hi <= q0 + .02).all() if (q0 := A(~mir).max(0)) is not None else False, 'collision boxes lie within the car'); say(all(x['part'] in parts for x in J['lamps'] + J['handholds']), f'{len(J["lamps"])} lamp points and {len(J["handholds"])} handholds belong to existing parts'); say({x['kind'] for x in J['lamps']} >= {'low', 'turn', 'tail', 'brake', 'reverse'}, 'lamp kinds: ' + ', '.join(sorted({x['kind'] for x in J['lamps']}))); say(all(lo[k] < s['point'][k] < hi[k] for s in J['seats'] for k in range(3)), f'{len(J["seats"])} seats inside the car')
seats = J['seats']
names = 'driver front_right rear_left rear_middle rear_right third_left third_right'.split()
say(J['seatCount'] == len(seats) == 7 and J['passengers'] == 6 and
    [s['name'] for s in seats] == names and len({tuple(s['point']) for s in seats}) == 7,
    'seven distinct places including driver')
say(J['playerCamera']['seat'] == 'rear_middle' and all(s['door'] in parts for s in seats),
    'camera and access doors')
cargo = A(pn == 'cargo_box')
say(cargo[:,1].min() > -2.255 and cargo[:,1].max() < -2.02 and
    abs(cargo[:,2].min() - .705) < .001, 'bin on deck behind row three')

def hit(mesh, origin, direction, reach):
    # Backface-culled ray against a local patch of upholstery or carpet.
    a,b,c = mesh.transpose(1,0,2)
    e,f = b-a,c-a
    p = np.cross(direction,f)
    det = (p*e).sum(1)
    t = origin-a
    q = np.cross(t,e)
    u,v,r = (p*t).sum(1), q @ direction, (q*f).sum(1)
    return np.any((det>0) & (u>=0) & (v>=0) & (u+v<=det) & (r>=0) & (r<=reach*det))

for i, (_,_,_,mesh,slots) in enumerate(level[:2]):
    owners = np.array([sub['part'] for sub in J['lods'][i]['submeshes']])[level[i][2]]
    hide = mesh[(slots == 'leather') & (owners == 'interior')]
    _, ids = np.unique(np.round(hide.reshape(-1,3)/2e-5), axis=0, return_inverse=True)
    ids = ids.reshape(-1,3)
    edges = np.stack([ids,np.roll(ids,1,1)],2).reshape(-1,2)
    _, counts = np.unique(np.sort(edges), axis=0, return_counts=True)
    say(np.all(counts == 2), f'LOD {i} closed seat upholstery')
    for seat in seats:
        x,y,z = seat['point']
        back,head = (-.30,1.26) if y > -.5 else (-1.24,1.14) if y > -1.5 else (-1.92,1.19)
        say(hit(hide,[x,y+.055,z+.13],[0,0,-1],.23) and
            all(hit(hide,[x,back+s*.30,h],[0,-s,0],.5)
                for s in (-1,1) for h in (.92,head)), f"LOD {i} cushion, back and restraint {seat['name']}")
    for seat in seats[5:]:
        say(all(hit(mesh[slots=='fabric'],[x,y,z+.04],[0,0,-1],.045)
                for x,y,z in seat['footPoints']), f"LOD {i} footwell {seat['name']}")

if 'trimOffset' in J:
    from io import BytesIO
    from PIL import Image
    at = J['trimOffset']
    last = J['lods'][-1]
    say(at==last['indexOffset']+4*last['indexCount'], 'cabin starts after final LOD')
    count = J['lods'][0]['indexCount']
    uv = np.frombuffer(raw,'<u2',count*2,at).reshape(-1,3,2)
    at += 4*count
    say(np.allclose(uv.reshape(-1,2)/65535,Z['trimUV']), 'render and game UVs match')
    mapped = uv[:,0,0]>0
    say(np.all(uv[~mapped]==0) and np.all(uv[mapped]>0), 'each triangle uses a single material')
    say(set(pn[mapped]) <= {'interior','tailgate_in','door_fl_in','door_fr_in','door_rl_in','door_rr_in'},
        'texture stays off steering, exterior, lights and glass')
    tiles = uv[mapped].astype('i4')*4//65536
    tile_id = tiles[:,:,0]+4*tiles[:,:,1]
    say((tile_id==tile_id[:,0:1]).all() and len(np.unique(tile_id))==16,
        f'{mapped.sum()} faces on 16 tiles without crossing tile edges')
    say(set(tile_id[:,0][sl[mapped]=='leather']) >= set(range(8)), 'all eight upholstery patterns used')
    for tag,mode in [('colour','RGB'),('normal','RGB'),('finish','RGBA')]:
        size, = struct.unpack_from('<I',raw,at)
        at += 4
        img = raw[at:at+size]
        at += size
        with Image.open(BytesIO(img)) as t:
            t.load()
            say(t.mode==mode and t.width==t.height and t.width>=1024 and
                img==open(f'{D}/cabin_{tag}.png','rb').read(), f'{tag} PNG matches game ({t.width}px)')
    say(at==len(raw),'complete cabin texture block')
print('all checks passed' if not bad else f'{bad} checks FAILED'); sys.exit(bad > 0)
