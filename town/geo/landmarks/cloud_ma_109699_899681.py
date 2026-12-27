"""Russell Street office court.
MEASURED  Ring, rear membrane and lower entry, three parallel ridges, returning
ridges on the wings, west canopy and stacks from the supplied scan.
FOUND  Hadley West Street walking tour p24 (2025), white west frontage,
multipane entry under patinated metal, shutters. Restaurantji Primo's photos
across Russell show brick setback. Sources and exceptions in the research note.
INFERRED  Continuation of sash type, white end walls, tan shingles from aerial.
MADE UP  Unseen bays, service doors, downpipes, lamps and equipment details.
"""
from math import atan2, hypot, pi
from mesh import Mesh

NAME = 'cloud_ma_109699_899681'
IDS = ['ma-109699_899681']
WHITE, TRIM, BASE = '#f4f4f1', '#e8e7e4', '#777570'
SASH, GREEN, GLASS = '#2f5754', '#c6d2c5', '#384950'
BRICK, TILE, TAR = '#9c5c49', '#bba58b', '#48494a'


def build(b, lod, m, pieces):
    h = Mesh()
    # Each wall is in the measured edge frame. Distances run CCW from its start.
    def elevation(i, height, lower, upper=(), doors=(), brick=False):
        a, end = b['ring'][i], b['ring'][(i+1) % 16]
        dx, dy = end[0]-a[0], end[1]-a[1]
        length = hypot(dx, dy)
        w = Mesh()
        def box(l,r,f,b,z,t,slot,color,skip=''):
            if lod and f < 0 and t-z > .01:
                w.poly([(l,f,z),(r,f,z),(r,f,t),(l,f,t)],slot,color)
            else:
                w.box(l,r,f,b,z,t,slot,color,skip=skip+('b' if f < 0 else 'ldru'))
        slot, body = ('brick', BRICK) if brick else ('clapboard', WHITE)
        box(0, length, 0, .21, -.72, .14, 'concrete', BASE)
        box(0, length, 0, .21, .14, height, slot, body, skip='d')
        box(0, length, -.065, 0, height-.18, height+.01, 'paint', TRIM)
        if not lod:
            for x in (.07, length-.07):
                box(x-.065, x+.065, -.045, .01, .13, height-.18, 'wood', TRIM)
        def sash(x, bottom, top, half, shutter):
            # Dark reveals with a raised casing and recessed, divided lights.
            box(x-half, x+half, -.042, -.01, bottom, top, 'glass', GLASS)
            if lod:
                if shutter:
                    for side in (-1,1):
                        cx = x+side*(half+.255)
                        box(cx-.18,cx+.18,-.078,0,bottom,top,'wood',SASH)
                return
            for u in (x-half, x+half):
                box(u-.047, u+.047, -.154, 0, bottom-.05, top+.055, 'wood', TRIM)
            for z in (bottom, top):
                box(x-half-.065, x+half+.065, -.18, 0, z-.047, z+.047, 'wood', TRIM)
            if shutter:
                for side in (-1, 1):
                    cx = x+side*(half+.255)
                    box(cx-.18, cx+.18, -.078, 0, bottom, top, 'wood', SASH)
                    if not lod:
                        for z in (bottom+.05, (bottom+top)/2, top-.05):
                            box(cx-.165, cx+.165, -.097, -.075, z-.026, z+.026, 'paint', '#35544b')
            if lod:
                return
            for u in (x-half/3, x+half/3):
                box(u-.013, u+.013, -.074, -.04, bottom, top, 'wood', TRIM)
            for j in range(1, 4):
                z = bottom+j*(top-bottom)/4
                r = .035 if j == 2 else .014
                box(x-half, x+half, -.087, -.04, z-r, z+r, 'wood', TRIM)
        for x in lower:
            sash(x, .71, 2.27, .46, False)
        for x in upper:
            sash(x, 3.69, 5.23, .45, True)
        for x, service in doors:
            # Game grade sampled 0.72 m out on each survey edge, in both LODs.
            grade = {(5,2.15):-.334, (5,10.32):-.244, (7,7.6):.081,
                     (9,4.97):-.253, (9,14.36):-.297, (10,13.16):-.270,
                     (11,8):-.086, (15,2.5):-.235, (1,12):-.310}[i,x]
            if service:
                z = grade+.048
                w.extrude([(-.72,grade-.28),(0,grade-.28),(0,z),(-.72,grade)],
                          x-.74,x+.74,'concrete',BASE)
            else:
                z = grade+.30
                w.box(x-.72,x+.72,-.405,0,grade-.25,z,'concrete',BASE)
                w.box(x-.81,x+.81,-.72,-.401,grade-.21,grade+.15,'brick',BRICK)
            box(x-.57, x+.57, -.06, 0, z, z+2.12, 'metal' if service else 'wood', '#777c77' if service else WHITE)
            for u in (x-.57, x+.57):
                box(u-.06, u+.06, -.21, .01, z, z+2.18, 'paint', TRIM)
            box(x-.65, x+.65, -.22, 0, z+2.09, z+2.2, 'paint', TRIM)
            if lod:
                continue
            if not service:
                box(x-.29, x+.29, -.078, -.055, z+.97, z+1.91, 'glass', GLASS)
                for j in range(4):
                    u = x-.29+j*.58/3
                    box(u-.015, u+.015, -.104, -.07, z+.96, z+1.92, 'paint', TRIM)
                    v = z+.97+j*.94/3
                    box(x-.3, x+.3, -.116, -.07, v-.014, v+.014, 'paint', TRIM)
                for u in (x-.19, x+.19):
                    box(u-.16, u+.16, -.082, -.055, z+.13, z+.79, 'wood', TRIM)
            box(x+.38, x+.45, -.13, -.06, z+.89, z+1.15, 'metal', SASH)
            box(x+.26, x+.44, -.174, -.12, z+.98, z+1.02, 'metal', '#a98e5e')
            box(x+.67, x+.80, -.19, 0, 1.94, 2.25, 'metal', SASH)
            box(x+.68, x+.79, -.205, -.18, 2, 2.2, 'lit_glass', '#eadfbe')
        if i == 5:
            w.extrude([(-.87,2.66), (0,2.97), (0,3.07), (-.87,2.77)], .1, 7.5, 'roof_seam', GREEN)
            box(.1, 7.5, -.89, -.8, 2.57, 2.69, 'paint', TRIM)
            if not lod:
                for j in range(18):
                    x = .14+j*.43
                    w.tube((x,-.86,2.768), (x,0,3.068), .014, n=5, slot='metal', color=SASH)
                for z, width in ((3.22,1.68), (3.49,2.16)):
                    box(2.15-width/2, 2.15+width/2, -.128, 0, z-.105, z+.105, 'wood', '#42362f')
        if not lod and length>5:
            w.tube((length-.19,-.078,.15), (length-.19,-.078,height-.1), .054, n=8, color=WHITE)
        m.add(w, (a[0],a[1],0), atan2(dy,dx))

    # West entrance viewed past the memorial, recessed brick court, east offices.
    elevation(5,5.89,[.79,3.55,5.04,6.52,8.92,11.62],[1.12,3.36,5.62,8.49,11.47],[(2.15,False),(10.32,False)])
    elevation(6,5.89,[1.4,3.9],[1.4,3.9])
    elevation(7,6.35,[1.36,3.65,5.7,9.55,11.96],[1.4,3.7,6,8.3,10.6,12.75],[(7.6,False)],True)
    elevation(8,5.89,[1.45,3.95],[1.45,3.95])
    elevation(9,5.89,[1.4,3.4,6.52,8.56,10.66,12.78,16,17.55],[1.4,3.65,5.9,8.15,10.4,12.65,14.9,17.15],[(4.97,False),(14.36,False)])
    elevation(10,5.89,[2.3,5.1,10.8,15.4],[2.3,5.1,8,10.8,15.4],[(13.16,True)])
    elevation(11,6.05,[2,5.4,10.4],[2,5.4,8,10.4],[(8,True)])
    elevation(12,3.7,[2.1,4.62])
    elevation(13,3.7,[1.6,3.25,5])
    elevation(14,2.77,[])
    elevation(15,2.77,[1,4],doors=[(2.5,True)])
    elevation(0,2.77,[])
    elevation(1,3.7,[1.9,4,6.1,8.2,10.3],doors=[(12,True)])
    elevation(2,3.7,[2.1,4.35,6.6])
    elevation(3,5.89,[1.47,5.28],[1.47,3.38,5.28])
    elevation(4,5.89,[3.8,8.3,12.5],[3.8,8.3,12.5])

    # Roof profiles in the common survey frame, including the near-flat tails.
    def roof(x0,x1,points,base,finish,turn=False,wall=WHITE):
        q = Mesh()
        q.extrude([(points[0][0],base), (points[-1][0],base)]+[(v,z-.11) for v,z in reversed(points)],
                  x0+.02,x1-.02,'brick' if wall==BRICK else 'clapboard',wall)
        for (u,z),(v,t) in zip(points,points[1:]):
            material = 'roof_membrane' if abs(t-z)<.14*(v-u) else 'roof_asphalt'
            q.extrude([(u,z-.13),(v,t-.13),(v,t),(u,z)],x0-.05,x1+.05,material,TAR if material=='roof_membrane' else finish)
            for x in (x0-.086,x1+.086):
                q.extrude([(u,z-.2),(v,t-.2),(v,t+.025),(u,z+.025)],x-.036,x+.036,'paint',TRIM)
        h.add(q,yaw=-pi/2 if turn else 0)
    roof(-22.48,-9.53,[(-12.77,5.9),(-7.5,7.93),(-4.45,6.69),(4.4,6.12)],5.62,TILE)
    roof(4.11,22.48,[(-12.72,6.01),(-7.48,8.11),(-4.05,6.72),(6.91,6.23)],5.67,TILE)
    roof(-9.53,4.11,[(-8.04,6.32),(-1.88,8.85),(3.67,6.6)],6.08,'#bda78f',wall=BRICK)
    roof(-3.63,7.47,[(-15.16,6.11),(-10.68,7.98),(-8.53,7.1)],5.85,TILE,True)
    roof(-6.88,7.47,[(14.08,6.32),(18.51,8.18),(22.48,6.39)],5.93,TILE,True)
    # The upper storeys enclose the setback above the single-storey rear range.
    h.box(-15.55,-9.49,3.65,4.31,3.89,6.02,'clapboard',WHITE)
    h.box(4.13,4.32,3.45,6.73,3.84,6.15,'clapboard',WHITE)
    h.box(4.14,9.96,6.46,6.72,3.86,6.11,'clapboard',WHITE)
    h.box(-9.47,4.05,3.42,3.63,3.87,6.15,'brick',BRICK)
    roof(-15.58,4.11,[(3.50,4.02),(13.61,3.83)],3.46,TAR)
    roof(4.2,9.93,[(6.68,3.96),(13.59,3.83)],3.45,TAR)
    roof(-2.27,2.77,[(13.44,3.17),(15,2.88)],2.66,TILE)
    for x,y,z in [(-15,-2.7,8.37),(14.58,-2.5,8.53),(-8,-1.85,9.43)]:
        h.box(x-.32,x+.32,y-.54,y+.54,z-2.32,z,'brick',BRICK)
        h.box(x-.39,x+.39,y-.61,y+.61,z,z+.1,'stone',BASE)
    if not lod:
        for x,y,z in [(-20.9,-1.1,6.5),(-20.8,-3.3,6.69),(1.9,6.1,3.96),(8.4,-3.3,6.68),(9.6,2.38,6.42),(12.5,2.4,6.42)]:
            h.box(x-.52,x+.52,y-.68,y+.68,z-.19,z+.12,'metal',BASE)
            h.box(x-.46,x+.46,y-.61,y+.61,z+.12,z+.78,'metal_panel','#aaa9a0')
            h.tube((x,y,z+.78),(x,y,z+.817),.33,n=12,slot='metal',color=TAR)
            for j in range(6):
                h.box(x-.37,x+.37,y-.64,y-.6,z+.2+j*.079,z+.23+j*.079,'metal',TAR)
    m.add(h,yaw=atan2(.81,12.91))
