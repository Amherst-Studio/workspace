"""Hadley freight depot. See out/research/ma-109886_899803.md.
MEASURED: two asymmetric ridge sections in the rail frame, stepped footprint.
FOUND: November 2024 Commons view from the trail, west gable and north dock.
INVENTED: road-facing openings, east finish, individual weathering marks.
"""
from mesh import Mesh

NAME = 'hadley_freight_depot'
IDS = ['ma-109886_899803']


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    timber = '#453b3c'
    old = '#776b62'
    red = '#693a3a'
    iron = '#383335'
    chalk = '#d6d4be'
    roof = '#403b51'
    west, step, east = -15.095, -5.45, 14.27

    # The high shed is on open piers. Original floor survives behind the dock.
    box(west, step, -4.19, 3.45, .58, 4.30, 'clapboard', old)
    box(step, east, -4.19, 4.51, -.77, 3.98, 'clapboard', red)
    for x in (west+.18, -12.1, -9, -5.75):
        for y in (-3.9, -.5, 3.12):
            box(x-.15, x+.15, y-.16, y+.16, -.56, .65, 'stone', '#766e61')
    box(west-.02, step-.03, -4.2, 3.46, .5, .72, 'wood', timber)
    box(west-.06, west+.04, -2, 1.57, -.32, .7, 'metal_panel', '#a35a41')

    # The taller ridge runs over the return in the north wall.
    for x0, x1, south, north, cy, peak, low, high, colour in (
        (step, east, -4.19, 4.51, -.22, 6.22, 4.21, 4.02, red),
        (west, -3.88, -4.19, 3.45, -.87, 7.29, 5.12, 4.31, old)):
        base = 3.98 if colour == red else 4.30
        a.extrude([(south, base), (south, low), (cy, peak-.10),
                   (north, high), (north, base)], x0, x1, 'clapboard', colour)
        x0 = step+.25 if colour == red else west
        for edge, z, lip in ((south, low, .84), (north, high, .29)):
            y = edge + (lip if edge > 0 else -lip)
            h = peak + (z-peak)*(y-cy)/(edge-cy)
            profile = [(cy, peak), (y, h), (y, h-.15), (cy, peak-.15)]
            a.extrude(profile, x0-.28, x1+.28, 'roof_asphalt', roof)
            for x in ([x1+.28] if colour == red else [x0-.313, x1+.28]):
                a.extrude(profile, x, x+.033, 'paint', '#dbc0a3')
            box(x0-.27, x1+.27, y-.045, y+.045, h-.17, h-.04, 'wood', timber)
        box(x0-.26, x1+.26, cy-.065, cy+.065, peak-.045, peak+.025, 'metal', timber)

    # Dock headers and battered deck, with open space under the boards.
    for y in (3.62, 4.79):
        box(west, step, y-.08, y+.08, .61, .8, 'wood', timber)
        for x in (-14.86, -12.45, -10.02, -7.8, -5.69):
            box(x-.09, x+.09, y-.09, y+.09, -.43, .74, 'wood', timber)
    for j in range(1 if lod else 53):
        dx = (step-west)/(1 if lod else 53)
        x = west+j*dx
        box(x, x+dx-.008, 3.42, 4.95, .78, .89, 'wood', [timber, old, '#655748'][j%3])

    # Disappearing whitewash. Keep each course on its own side of the corner.
    for j in range(43 if not lod else 0):
        z = .73+j*.145
        w = min(3.44, 3.45-max(0,z-4.10)*1.48)
        left = -4.18+max(0,z-4.93)*1.53
        for k in range(9):
            u = left+(w-left)*k/9
            v = left+(w-left)*(k+1)/9
            co = ['#d0c8bc', '#d7cfc4', '#c9c0b3', '#d0c6b8'][(j*7+k*3+j//4)%4]
            if j < [4,6,8,7,8,9,10,8,9][k]+(j*j+k*3)%3:
                co = ['#f2f9e7', '#eaeede', '#eff6e3'][(j*j+k*7+j*k)%3]
            box(west-.026, west+.012, u, v, z, z+.132, 'wood', co)
    for x, end, y, base, co in ((west, step, 3.45, .74, old),(step, east, 4.51, .05, red)):
        for t in (x+.06, end-.06):
            box(t-.07, t+.07, y-.01, y+.09, base-.035, 3.91, 'wood', timber)
        if not lod:
            for j in range(21 if x == west else 26):
                z = base + .145*j
                for k in range(11):
                    u = x+.01+(end-x-.02)*k/11
                    v = x+.01+(end-x-.02)*(k+1)/11
                    worn = j < (k*11+j//2)%7+6 and (j+k)%5
                    box(u, v, y-.012, y+.025, z, z+.131, 'wood',
                        '#a59886' if worn else (co if (j+k)%3 else ('#5f3437' if co==red else '#6d5f54')))

    # Recessed plank loading doors, boarded lights, exposed sliding gear.
    def freight(x, y, side, width, sill, head):
        def trim(l, r, d, e, bottom, top, col, slot='wood'):
            box(x+l, x+r, y+side*d, y+side*e, bottom, top, slot, col)
        w = width/2
        trim(-w,w,.03,.06,sill,head,iron)
        for u in (-w,w):
            trim(u-.07,u+.07,.025,.205,sill-.06,head+.12,old)
        trim(-w-.1,w+.1,.04,.21,head,head+.15,timber)
        trim(-w,w,.05,.20,sill-.075,sill+.02,timber)
        n = 2 if lod else 16
        for j in range(n):
            u = -w+j*width/n
            trim(u,u+width/n-.012,.055,.098,sill+.035,head-.06,
                 [timber,'#55494c','#433940'][j%3])
        if not lod:
            trim(-w-.2,w+.33,.14,.22,head+.14,head+.19,iron,'metal')
            for u in (-w+.18,w-.18):
                trim(u-.04,u+.04,.09,.17,head-.24,head+.17,iron,'metal')
            trim(-.23,.23,.10,.13,sill+.85,sill+.92,iron,'metal')
            trim(-.12,.12,.10,.125,head-.7,head-.46,chalk,'paint')
            trim(-.10,.10,.125,.13,head-.62,head-.55,red,'paint')
    freight(-10.8,3.45,1,2.75,.9,3.34)
    freight(3.9,4.51,1,2.32,.79,3.25)
    freight(-10.2,-4.19,-1,2.74,.74,3.35)
    freight(5.6,-4.19,-1,2.6,.55,3.24)
    for x in (-11.52,-10.08):
        box(x-.64,x+.64,3.49,3.57,3.54,4.03,'wood',iron)
    if not lod:
        for x,y in ((-14.94,3.78),(8.55,4.84),(13.98,-5.01)):
            wall = 3.55 if x<0 else (4.60 if y>0 else -4.27)
            a.tube((x,y,3.96),(x,wall,3.62),.055,slot='metal',color=chalk)
            a.tube((x,wall,3.62),(x,wall,.16),.055,slot='metal',color=timber)
        box(west-.2,west,-4.09,-3.76,1.58,2.08,'metal_panel',chalk)
        a.tube((west-.1,-3.88,.14),(west-.1,-3.88,1.62),.035,slot='metal',color=iron)
        for x in (east+.01,west-.04):
            for y in (-4.14,4.46 if x>0 else 3.40):
                box(x-.05,x+.05,y-.07,y+.07,.61,3.96,'wood',timber)
        for j in range(23):
            z = .2+j*.15
            box(east-.018,east+.025,-4.18,4.50,z,z+.13,'wood',red if j%4 else '#713d32')
        # The unphotographed road side continues the two siding types.
        for x, end, base, shades in (
            (west,step,.76,('#766a62','#756761','#685d57')),
            (step,east,.1,(red,'#713e3d','#653738'))):
            for j in range(24 if x==west else 26):
                z = base+j*.144
                box(x+.02,end-.02,-4.217,-4.16,z,z+.133,'wood',shades[j%3])
            for u in (x+.14,end-.14):
                box(u-.065,u+.065,-4.248,-4.19,base-.03,3.96,'wood',timber)
        box(step+.04,east-.03,-4.23,-4.18,-.78,.092,'stone','#75695f')
        # Sun-bleached placard on the gable and dock knee braces.
        box(west-.055, west-.028, 1.88, 2.36, 2.34, 2.64, 'paint', '#f4f2e9')
        box(west-.061, west-.055, 1.91, 2.33, 2.39, 2.46, 'paint', red)
        for x in (-14.86, -12.45, -10.02, -7.8):
            a.tube((x,4.77,.12), (x+.76,4.77,.66), .068, n=4,
                   slot='wood', color=timber)
        for x in (3.21,4.59):
            for z in (1.21,2.66):
                box(x-.31,x+.31,4.62,4.686,z,z+.072,'metal',iron)
        for x in (-11.9,-11.54,-11.18,-10.47,-10.11,-9.75):
            box(x-.029,x+.029,3.575,3.61,3.53,4.04,'wood',timber)
    m.add(a,yaw=.2897)
