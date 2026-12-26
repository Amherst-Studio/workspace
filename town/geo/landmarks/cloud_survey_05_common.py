"""Eaves, flat wood window casings and sheltered entries for the survey houses."""

import math
from old_campus_common import bx, q


def overhang(mesh, inner, outer, height, roof, trim):
    """Continue the fitted plane to the mitred edge and close its soffit."""
    depth = .19
    p, t = ((*xy, height(xy)) for xy in inner)
    a, b = ((*xy, height(xy)) for xy in outer)

    def underside(point):
        x, y, z = point
        return x, y, z-depth

    mesh.poly([p, a, b, t], 'roof_seam', roof)
    mesh.poly([underside(p), underside(t), underside(b), underside(a)], 'wood', trim)
    mesh.poly([underside(a), underside(b), b, a], 'wood', trim)


def mitred_stations(line, cuts, outer_start, outer_end, heights):
    """Let each projected ridge intersect the outer rake on its own plane."""
    stops = [distance/line.length for distance in cuts]
    for i, distance in enumerate(cuts[1:-1], 1):
        before, after = heights[i-1], heights[i]
        inner = line.interpolate(distance).coords[0]
        if abs(before(inner)-after(inner)) > .025:
            continue
        d0 = before(outer_start)-after(outer_start)
        d1 = before(outer_end)-after(outer_end)
        if abs(d1-d0) < .001:
            continue
        t = -d0/(d1-d0)
        if stops[i-1] < t < stops[i+1] and abs(t-stops[i])*line.length < .60:
            stops[i] = t
    return [(outer_start[0]+(outer_end[0]-outer_start[0])*t,
             outer_start[1]+(outer_end[1]-outer_start[1])*t) for t in stops]



def casing(f, x0, x1, z0, z1, trim, door):
    """Flat head and jambs, with a slim painted sill on sash windows."""
    w = .095 if door else .085
    for a,b in ((x0-w,x0),(x1,x1+w)):
        q(f, a, b, z0, z1, .028, trim, 'wood')
    q(f, x0-w, x1+w, z1, z1+w, .028, trim, 'wood')
    if not door:
        bx(f, x0-w-.025, x1+w+.025, .006, .105, z0-.065, z0, trim, 'wood')
        # Meeting rail lies just forward of the lower and upper sash.
        z = (z0+z1)/2
        q(f, x0+.09, x1-.09, z-.031, z+.031, -.116, trim, 'wood')


def entrance(f, x0, x1, threshold, head, grade, trim, stone, *, hood=True):
    """A stone landing with risers to grade, and a compact bracketed hood."""
    rise = max(.14, threshold-grade)
    count = min(4, max(1, math.ceil(rise/.19)))
    step_width = .18
    for i in range(count):
        top = threshold-rise*i/count
        depth = .48+i*.27
        inner = .012 if i == 0 else depth-.27
        bx(f, x0-step_width, x1+step_width, inner, depth,
           threshold-rise-.10, top, stone, 'stone', 'bd')

    if not hood:
        return
    a, b = x0-.32, x1+.32
    far, near = head+.39, head+.21
    d = .79
    thick = .12
    top = [(a,0,far),(a,-d,near),(b,-d,near),(b,0,far)]
    bottom = [(x,y,z-thick) for x,y,z in top]
    f.poly(top,'roof_seam','#596565')
    f.poly(bottom[::-1],'wood',trim)
    for i in range(3):
        f.poly([bottom[i],bottom[i+1],top[i+1],top[i]],'wood',trim)
    for x in (x0-.17,x1+.17):
        f.tube((x,-.03,head-.19),(x,-.50,head+.15),.047,n=4,
               slot='wood',color=trim,caps=False)
