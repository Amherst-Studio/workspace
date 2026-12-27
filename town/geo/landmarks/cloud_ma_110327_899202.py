"""Measured offset ridge above the western yard. No wall finish or apertures verified."""
NAME = 'offset_yard_gable'
IDS = ['ma-110327_899202']


def build(b, lod, m, pieces):
    # Intersection of the two B24 planes, with greater run down to the south.
    def crest(x):
        return (1.683 - .045*x) / 1.319

    def height(x, y):
        return min(7.992 + .014*x + .662*y, 9.675 - .031*x - .657*y)

    def point(x, y, dz=0):
        return (x, y, height(x, y) + dz)

    # Split each gable at its own intersection with the skew ridge.
    ring = b['ring']
    outline = []
    for i, (a, d) in enumerate(zip(ring, ring[1:] + ring[:1])):
        path = [a, d]
        if i in (0, 2):
            t = (crest(a[0])-a[1]) / (d[1]-a[1]+.045/1.319*(d[0]-a[0]))
            x = a[0]+t*(d[0]-a[0])
            path.insert(1, (x, crest(x)))
        for u, v in zip(path, path[1:]):
            outline.append(u)
            m.poly([(*u,-.34), (*v,-.46), point(*v,0 if lod else -.13), point(*u,0 if lod else -.13)],
                   'paint', '#a19d94')

    if lod:
        for indices in ((1,2,3,4), (4,5,0,1)):
            m.poly([point(*outline[k]) for k in indices], 'paint', '#cbc9c4')
        return

    west, east = -6.68, 7.08
    for south in (True, False):
        def span(x):
            return (-8.5, crest(x)) if south else (crest(x), 8.48)
        a, d = span(west)
        e, f = span(east)
        corners = [(west,a), (east,e), (east,f), (west,d)]
        m.poly([point(*p) for p in corners], 'paint', '#c1bfba' if south else '#cdceca')
        m.poly([point(*p,-.13) for p in reversed(corners)], 'paint', '#a19d94')
        for j in ([0,1,3] if south else [1,2,3]):
            u,v = corners[j], corners[(j+1)%4]
            m.poly([point(*u,-.13), point(*v,-.13), point(*v), point(*u)],
                   'paint', '#bab7af')
