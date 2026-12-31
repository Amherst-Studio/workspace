"""Cut a service opening in copies of the two authored LODs. Source landmarks stay intact."""
import json
import math
from pathlib import Path

import numpy as np
from mesh import Mesh, load
from kit import module

HERE = Path(__file__).resolve().parent
PILOT = 'toa-9001'
DEALER = 'toa-16675'
WORKSHOP = module(str(HERE.parent / 'landmarks/codex_reliance_service.py'))


def layouts():
    return json.loads((HERE / 'mechanics.json').read_text())['bays']


def frame(meta, row):
    """Use the source survey, not a second copy of the direction or door center."""
    p = np.asarray(meta['ring'])
    i = row['edge']
    side = p[(i+1) % len(p)] - p[i]
    length = np.linalg.norm(side)
    right = side / length
    at = p[i] + right * row['offset']
    if min(row['offset'], length-row['offset']) <= row['width']/2:
        raise ValueError('A jamb crosses a corner: '+row['id'])
    return at, np.array([right, [-right[1], right[0]]])


def directory(folder):
    result = []
    for row in layouts():
        if row['edge'] >= 0:
            meta, _ = load(str(folder / (row['id']+'.npz')))
            at, axes = frame(meta, row)
            x, y = meta['origin']
            row.update(x=round(x+at[0], 5), y=round(y-at[1], 5),
                       dx=round(axes[0, 0], 8), dy=round(-axes[0, 1], 8))
        result.append(row)
    return json.dumps(dict(bays=result), indent=2, ensure_ascii=False)+'\n'


def outside(triangle, low, high):
    """Clip a polygon against a box, emitting only the outside pieces, interpolating UVs and normals."""
    poly = list(triangle)
    for i in range(3):
        for limit, sign in [(low[i], 1), (high[i], -1)]:
            inside, out = [], []
            a = poly[-1]
            da = (a[i]-limit)*sign
            for b in poly:
                db = (b[i]-limit)*sign
                if (da < 0) != (db < 0):
                    point = a+(b-a)*(da/(da-db))
                    inside.append(point)
                    out.append(point)
                (out if db < 0 else inside).append(b)
                a, da = b, db
            for j in range(1, len(out)-1):
                yield (out[0], out[j], out[j+1])
            if len(inside) < 3:
                return
            poly = inside


def carve(lod, at, axes, width, depth, height, interior=None):
    data = np.column_stack([lod[k] for k in ('pos', 'nrm', 'uv', 'slot', 'color')]).astype(float)
    data[:, :2] = (data[:, :2]-at) @ axes.T
    # Remove the shutter, backing wall, protruding trim and any raised slab across the lane.
    low = np.array([-width/2, -1.25, -2.5])
    high = np.array([width/2, depth, height])
    if interior:
        low[:2], high[:2] = (interior[0], interior[2]), (interior[1], depth+.84)
    triangles = data.reshape((-1, 3, 10))
    pos = triangles[:, :, :3]
    touch = ((pos.max(1) > low) & (pos.min(1) < high)).all(1)
    cut = [t for tri in triangles[touch] for t in outside(tri, low, high)]
    if cut:
        cut = np.array(cut)
        a, b, c = cut[:, 0, :3], cut[:, 1, :3], cut[:, 2, :3]
        cut = cut[np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-7]
        data = np.concatenate([triangles[~touch], cut]).reshape(-1, 10)
    else:
        data = triangles[~touch].reshape(-1, 10)
    data[:, :2] = at+data[:, :2] @ axes
    data[:, 3:6] /= np.maximum(1e-9, np.linalg.norm(data[:, 3:6], axis=1, keepdims=True))
    for key, values in [('pos', data[:, :3]), ('nrm', data[:, 3:6]), ('uv', data[:, 6:8]),
                        ('slot', data[:, 8]), ('color', np.rint(data[:, 9]))]:
        lod[key] = values.astype(lod[key].dtype)


def fit(source, target, row):
    meta, lods = load(str(source))
    at, axes = frame(meta, row)
    width, depth, height = (row[k] for k in ('width', 'depth', 'height'))
    for i, lod in enumerate(lods):
        carve(lod, at, axes, width, depth, height)
        # Stay inside recessed facades and stepped returns. Keep the lift and entry full size.
        left, right = {'ma-108849_899467': (-2.41, 3.4), 'toa-9132': (-2.29, 3.58),
                       'ma-110660_901998': (-4.4, 3.08)}.get(row['id'], (-4.39, 3.98))
        # Keep the adjacent recessed bay leaves and their returns. Only the narrow
        # doorway cut reaches the exterior on these three service fronts.
        recess = {'ma-109969_899785': 1.45, 'ma-111262_899991': 2.1,
                  'ma-114461_902076': 1.45}.get(row['id'], .65)
        carve(lod, at, axes, width, depth, height, (left+.02, right-.02, recess))
        room, mesh = Mesh(), Mesh()
        WORKSHOP.workshop(room, i)
        # The pilot workshop origin is 4.85 m to the left of its working lane.
        scale = np.array([width/3.84, (depth+1)/10.62, height/3.54])
        def fit_wall(x, y, z):
            u = (x-4.85)*scale[0]
            if recess > .65 and abs(u) > 2.1 and y >= 0:
                y = max(y, recess-.35)
            limit = left if u<0 else right
            end = (-4.39 if u<0 else 3.97)*scale[0]
            if abs(end)>abs(limit) and abs(u)>2.07:
                u = math.copysign(2.07+(abs(u)-2.07)*(abs(limit)-2.07)/(abs(end)-2.07),u)
            return u/scale[0], y, z
        room.v = [fit_wall(*v) for v in room.v]
        origin = at
        mesh.add(room, (*origin, 0), math.atan2(*axes[0, ::-1]), scale)
        # Recess liner hides exposed section edges in thick walls.
        jambs = Mesh()
        for x in (-width/2, width/2):
            jambs.box(x-.046, x+.046, -.18, recess-.19, -1.25, height, 'metal', '#435464')
        jambs.box(-width/2, width/2, -.18, recess-.19, height-.035, height+.07, 'metal', '#435464')
        mesh.add(jambs, (*at, 0), math.atan2(*axes[0, ::-1]))
        extra = mesh.arrays()
        extra['color'] += len(lod['colors'])
        for k in lod:
            lod[k] = np.concatenate([lod[k], extra[k]])
    np.savez_compressed(target, meta=np.array(json.dumps(meta)),
                        **{k+str(i): v for i, lod in enumerate(lods) for k, v in lod.items()})
