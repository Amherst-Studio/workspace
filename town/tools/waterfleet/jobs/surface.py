"""Prototype Amherst surfaces from the fleet's clipped MassDEP hydrography.

Only ready records qualify. Missing decisions, protected/review features,
intermittent or undirected lines and inactive channels leave gaps. Invalid
geometry on an otherwise enabled feature raises with its ID. No terrain,
collision or crossing edits. The game survey can include road decks.

Flow is per vertex [east, north] m/s in Unity XZ, already signed by hydraulics.
edge_distance_m is unsigned cross-section distance from the waterline on
strips and planar distance to the nearest ring on areas. Banks are estimated
aprons. Area heights are provisional game survey transfers, never bathymetry.
All polygons require placement review before rendering, especially isolated
ponds. Wetland masks require terrain projection and never imply standing water.
Zero polygon velocity means unmodelled for rivers. Joins between IDs and
clearance against structures still require the integration pass.
"""

from heapq import nsmallest
from math import dist, hypot, isfinite
from statistics import median


def _cross(a, b, c):
    return (b[0]-a[0]) * (c[1]-a[1]) - (b[1]-a[1]) * (c[0]-a[0])


def _area2(ring):
    return sum(_cross(ring[0], a, b) for a, b in zip(ring, ring[1:]))


def _edges(ring):
    return zip(ring, ring[1:] + ring[:1])


def _on(a, b, p):
    return (abs(_cross(a, b, p)) < 1e-9
            and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def _intersects(a, b, c, d):
    if (max(a[0], b[0]) < min(c[0], d[0]) or max(c[0], d[0]) < min(a[0], b[0])
            or max(a[1], b[1]) < min(c[1], d[1]) or max(c[1], d[1]) < min(a[1], b[1])):
        return False
    return (_cross(a, b, c) * _cross(a, b, d) <= 0
            and _cross(c, d, a) * _cross(c, d, b) <= 0)


def _inside(p, ring):
    return sum((a[1] > p[1]) != (b[1] > p[1])
               and (_cross(a, b, p) > 0) == (b[1] > a[1])
               for a, b in _edges(ring)) % 2


def _rings(raw):
    rings = []
    segments = []
    for source in raw:
        ring = []
        for x, s in source:
            if not (isfinite(x) and isfinite(s)):
                raise ValueError("invalid ring coordinate")
            if not ring or ring[-1] != (x, s):
                ring.append((x, s))
        if ring and ring[0] == ring[-1]:
            ring.pop()
        if len(set(ring)) != len(ring) or len(ring) < 3 or abs(_area2(ring)) < 1e-8:
            raise ValueError("collapsed or repeated ring")
        if (_area2(ring) > 0) != (not rings):
            ring.reverse()
        for i, (a, b) in enumerate(_edges(ring)):
            if _on(ring[i-1], a, b) or _on(a, b, ring[i-1]):
                raise ValueError("backtracking ring")
            if any(_intersects(a, b, c, d) for c, d in segments):
                raise ValueError("rings touch or intersect")
        edges = list(_edges(ring))
        for i, (a, b) in enumerate(edges):
            for c, d in edges[i+2:]:
                if d != a and _intersects(a, b, c, d):
                    raise ValueError("self intersection")
        if rings and (not _inside(ring[0], rings[0]) or any(
                _inside(ring[0], hole) or _inside(hole[0], ring) for hole in rings[1:])):
            raise ValueError("invalid hole")
        segments.extend(edges)
        rings.append(ring)
    if not rings:
        raise ValueError("missing exterior")
    return rings, segments


def _mid(a, b):
    return ((a[0]+b[0])/2, (a[1]+b[1])/2)


def _bridge(rings, segments):
    """Cut each hole to a visible vertex, traversing the cut both ways."""
    contour = rings[0][:]
    barriers = segments[:]
    for hole in sorted(rings[1:], key=max, reverse=True):
        h = max(hole)
        j = hole.index(h)
        for i in sorted(range(len(contour)), key=lambda k: dist(contour[k], h)):
            p = contour[i]
            mid = _mid(p, h)
            if not _inside(mid, rings[0]) or any(_inside(mid, r) for r in rings[1:]):
                continue
            if any(_intersects(p, h, a, b) for a, b in barriers
                   if p not in (a, b) and h not in (a, b)):
                continue
            # At an existing cut, only one occurrence may face this hole.
            prev, nxt = contour[i-1], contour[(i+1) % len(contour)]
            left = _cross(prev, p, h) > 0
            right = _cross(p, nxt, h) > 0
            if not ((left and right) if _cross(prev, p, nxt) >= 0 else (left or right)):
                continue
            contour[i+1:i+1] = hole[j:] + hole[:j+1] + [p]
            barriers.append((p, h))
            break
        else:
            raise ValueError("no visible hole bridge")
    return contour


def _ears(contour):
    """Clip short diagonals first to avoid long fans across winding shores."""
    while len(contour) > 2:
        n = len(contour)
        for i in sorted(range(n), key=lambda k: dist(contour[k-1], contour[(k+1) % n])):
            a, b, c = contour[i-1], contour[i], contour[(i+1) % n]
            if _cross(a, b, c) <= 1e-8:
                continue
            if any(p not in (a, b, c) and _cross(a, b, p) >= -1e-9
                   and _cross(b, c, p) >= -1e-9 and _cross(c, a, p) >= -1e-9
                   for p in contour):
                continue
            yield a, b, c
            contour.pop(i)
            break
        else:
            raise ValueError("cannot triangulate contour safely")


def _distance(p, a, b):
    dx, ds = b[0]-a[0], b[1]-a[1]
    t = ((p[0]-a[0])*dx + (p[1]-a[1])*ds) / (dx*dx + ds*ds)
    t = max(0, min(1, t))
    return hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*ds)


def _mesh(key, role, material):
    return dict(id=key, role=role, material=material, vertices=[], triangles=[],
                flow=[], edge_distance_m=[], flags=[])


def _vertex(mesh, p, y, edge, flow=(0., 0.)):
    values = [p[0], y, -p[1]]
    if not all(map(isfinite, [*values, edge, *flow])):
        raise ValueError("nonfinite vertex")
    mesh["vertices"].append(values)
    mesh["flow"].append(list(flow))
    mesh["edge_distance_m"].append(edge)
    return len(mesh["vertices"]) - 1


def _polygon(area, kind, survey):
    rings, segments = _rings(area["rings"])
    contour = _bridge(rings, segments)
    faces = list(_ears(contour))
    if abs(sum(_cross(*f) for f in faces) - sum(map(_area2, rings))) > 1e-5:
        raise ValueError("triangulation changed footprint")

    mask = kind == "wetland"
    mesh = _mesh(area["id"], "wetland_mask" if mask else "area",
                 {"wetland": "wetland_mask", "open": "still_water", "river": "river_water"}[kind])
    mesh.update(treatment=kind, requires_review=True, mask_only=mask)
    mesh["flags"].append("verify shoreline level against terrain before use")
    if mask:
        mesh["flags"].append("project onto terrain, no water or collision")
    if kind == "river":
        mesh["flags"].append("river velocity unresolved")

    # Restrict nearest-neighbour work to the polygon box plus a margin.
    # Expand to all stations for isolated polygons.
    xs, ss = zip(*rings[0])
    x0, x1, s0, s1 = min(xs), max(xs), min(ss), max(ss)
    local = [q for q in survey if x0-100 <= q[0] <= x1+100 and s0-100 <= q[1] <= s1+100]
    if not survey:
        mesh["projection_only"] = True
        mesh["flags"].append("no survey, footprint only at datum, do not render")

    def nearest(p):
        gap, y = min(((dist(p, q[:2]), q[4]) for q in local), default=(float("inf"), 0))
        if gap > 100:
            gap, y = min((dist(p, q[:2]), q[4]) for q in survey)
        return gap, y

    anchors = [nearest(p) for p in rings[0]] if survey else [(0, 0.)]
    mesh["max_survey_gap_m"] = max(g for g, y in anchors) if survey else None
    if survey and mesh["max_survey_gap_m"] > 30:
        mesh["flags"].append("remote survey extrapolation, reproject before rendering")
    cutoff = min(g for g, y in anchors) + 12
    level = median(y for g, y in anchors if g <= cutoff)
    if not survey:
        mesh["height_source"] = "unplaced"
    elif not local:
        mesh["height_source"] = "remote survey median"
    elif kind == "open":
        mesh["height_source"] = "median near shore"
    else:
        mesh["height_source"] = "weighted survey centres"

    def height(p):
        if kind == "open" or not local:
            return level
        # Smooth changes across a wide channel or marsh. The 6 m floor
        # reflects the game survey resolution.
        # Taper to zero at the seventh station so a change of neighbours
        # does not introduce steps across the surface.
        nearby = nsmallest(7, ((dist(p, q[:2]), q[4]) for q in local))
        radius = nearby[-1][0] if len(nearby) == 7 else float("inf")
        if radius == nearby[0][0]:
            return median(y for _, y in nearby)
        weights = [((1-g/radius)**2/(36+g*g), y) for g, y in nearby]
        return sum(w*y for w, y in weights) / sum(w for w, y in weights)

    indices = {}
    boundary = {frozenset(pair) for pair in segments}

    def add(p, shore=False):
        if p not in indices:
            edge = 0. if shore else min(_distance(p, a, b) for a, b in segments)
            indices[p] = _vertex(mesh, p, height(p), edge)
        return indices[p]

    # Shared internal midpoints keep the edge attribute positive across
    # diagonals. A centroid also gives triangular islands of water an interior.
    for face in faces:
        centre = add(tuple(sum(v)/3 for v in zip(*face)))
        rim = []
        for a, b in _edges(face):
            rim.append(add(a, True))
            if frozenset((a, b)) not in boundary:
                rim.append(add(_mid(a, b)))
        mesh["triangles"].extend([a, b, centre] for a, b in _edges(rim))
    return mesh


def _sections(samples, survey):
    if len(samples) < 2 or len(samples) != len(survey):
        raise ValueError("channel and survey station counts disagree")
    for row, ground in zip(samples, survey):
        if (len(row) != 7 or len(ground) != 7 or not all(map(isfinite, row))
                or not all(map(isfinite, ground)) or dist(row[:2], ground[:2]) > .02):
            raise ValueError("invalid or misaligned channel station")
        if row[6] <= 0 or row[2] >= row[3]:
            raise ValueError("active channel has no wet section")

    legs = []
    for a, b in zip(samples, samples[1:]):
        length = dist(a[:2], b[:2])
        if length < .001:
            raise ValueError("coincident channel stations")
        legs.append(((a[0]-b[0])/length, (b[1]-a[1])/length, length))

    normals = []
    for i in range(len(samples)):
        # Left normal in a south-positive plane, then negate for right.
        u, v, before = legs[max(0, i-1)]
        w, z, after = legs[min(i, len(legs)-1)]
        cosine = hypot(u+w, v+z)/2
        if cosine < .05:
            raise ValueError("channel doubles back")
        nx, ns = (v+z)/(2*cosine), (u+w)/(2*cosine)
        # Limit the longitudinal reach of each miter to less than half
        # either adjacent leg so opposing inside corners cannot cross.
        sine = abs(u*z-v*w)/(2*cosine)
        normals.append((nx, ns, cosine, sine, min(before, after)))

    for i, (x, s, bed, water, vx, vs, width) in enumerate(samples):
        nx, ns, cosine, sine, shortest = normals[i]
        half = width/2
        apron = min(3., max(.6, half*.6))
        scale = min(1/cosine, 2., .45*shortest/(max(sine, 1e-12)*(half+apron)))

        # Also stay on our own side of both neighbouring section lines.
        # This matters for a broad apron next to a very sharp turn.
        for j in (i-1, i+1):
            if 0 <= j < len(normals):
                ax, az, adjacent_cos, _, _ = normals[j]
                separation = legs[min(i, j)][2] * adjacent_cos
                crossing = abs(ax*ns-az*nx)
                if crossing:
                    scale = min(scale, .9*separation/(crossing*(half+apron)))

        def offset(distance):
            return x+nx*scale*distance, s+ns*scale*distance

        def crest(near, far):
            # Interpolate toward the corresponding 6/12 m shoulder.
            # Cap deck spikes and keep the lip above the wet seam.
            t = min(1., max(0., (half+apron-6)/6))
            target = near + t*(far-near)
            return water + min(.65*apron, max(.08, target-water))

        _, _, l12, l6, _, r6, r12 = survey[i]
        yield (offset(half+apron), offset(half), (x, s), offset(-half),
               offset(-half-apron), crest(l6, l12), water, crest(r6, r12),
               (vx, -vs), scale*cosine)


def _quad(mesh, a, b, c, d):
    def point(i):
        x, _, z = mesh["vertices"][i]
        return x, -z

    for pair in (((a, b, c), (a, c, d)), ((a, b, d), (b, c, d))):
        if all(_cross(*map(point, face)) > 1e-8 for face in pair):
            mesh["triangles"].extend(map(list, pair))
            return
    raise ValueError("folded strip")


def _ribbon(stream, channel):
    water = _mesh(stream["id"], "water", "flowing_water")
    bank = _mesh(stream["id"], "bank", "stream_bank")
    bank["flags"].append("estimated apron, check survey shoulders and road clearance")
    limited = False
    for i, section in enumerate(_sections(channel["samples"], stream["survey"])):
        outer_l, left, centre, right, outer_r, yl, y, yr, velocity, ratio = section
        limited |= ratio < .999
        _vertex(water, left, y, 0., velocity)
        _vertex(water, centre, y, dist(centre, left), velocity)
        _vertex(water, right, y, 0., velocity)
        _vertex(bank, outer_l, yl, dist(outer_l, left))
        _vertex(bank, left, y, 0.)
        _vertex(bank, right, y, 0.)
        _vertex(bank, outer_r, yr, dist(outer_r, right))
        if i:
            for mesh, stride, offsets in ((water, 3, (0, 1)), (bank, 4, (0, 2))):
                for offset in offsets:
                    j = i*stride + offset
                    _quad(mesh, j-stride, j, j+1, j-stride+1)
    for mesh in (water, bank):
        mesh["flags"].extend(channel.get("flags", []))
        if limited:
            mesh["flags"].append("width narrowed at tight bend")
    return water, bank


def build(atlas, records, channels):
    """Build only explicitly authorized surfaces. Never infer missing decisions."""
    decisions = {}
    for record in records:
        key = record["id"]
        if key in decisions:
            raise ValueError(f"{key}: duplicate decision")
        decisions[key] = record

    meshes = []
    survey = [q for line in atlas.get("streams", []) for q in line.get("survey", [])
              if len(q) == 7 and all(map(isfinite, q))]
    for feature in [*atlas.get("streams", []), *atlas.get("areas", [])]:
        key = feature["id"]
        record = decisions.get(key, {})
        if record.get("status") != "ready":
            continue
        try:
            if "arc" in feature:
                channel = channels.get(key, {})
                if (feature["arc"] == 4 and record.get("regime") == "flowing"
                        and record.get("direction") in (-1, 1) and channel.get("active") is True):
                    meshes.extend(_ribbon(feature, channel))
            else:
                kind = record.get("treatment")
                if kind == "wetland" or (kind in ("open", "river") and feature["code"] in (1, 6)):
                    meshes.append(_polygon(feature, kind, survey))
        except (KeyError, TypeError, ValueError, ArithmeticError) as exc:
            raise ValueError(f"{key}: {exc}") from exc
    return meshes
