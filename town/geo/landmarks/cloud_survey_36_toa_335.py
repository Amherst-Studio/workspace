"""Bay Road farm complex exterior. LOOKS UNPROVEN.

The lidar and 2025 aerial agree on two lower pale roof sections adjoining
a taller red-roofed structure. Exterior openings and cladding are inferred.
"""
from pathlib import Path
import sys

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_36_toa_335'
IDS = ['toa-335']
ANGLE = -26.7
WALL = '#b9b2a2'
BARN = '#867269'
TRIM = '#d0c9ba'
SASH = '#434646'
BASE_TOP = 2.72


def make_roof(mesh, ring):
    footprint = Polygon(ring)
    # West cross gable, lengthwise middle gable, and east cross gable.
    zones = (
        ((-21,-12,-14.20,10), (.445,0,12.94), '#a4a6a2', False),
        ((-14.20,-12,-11.96,10), (-.56,0,-1.33), '#a3a4a0', False),
        ((-11.96,-12,3.32,-4.92), (0,.10,4.63), '#a2a4a1', False),
        ((-11.96,-4.92,3.32,-.70), (0,.535,6.46), '#b3b6b2', False),
        ((-11.96,-.70,3.32,4.06), (0,-.60,5.66), '#a6aba9', False),
        ((-11.96,4.06,3.32,10), (0,-.14,4.08), '#9ea29f', False),
        ((3.32,-12,9.72,10), (.655,0,3.73), '#a76e68', True),
        ((9.72,-12,20,10), (-.642,0,16.34), '#ad746c', True),
    )
    fitted = []
    for bounds,(a,b,c),color,barn in zones:
        patch = footprint.intersection(box(*bounds))
        if patch.is_empty:
            continue
        parts = [patch] if patch.geom_type == 'Polygon' else [
            g for g in patch.geoms if g.geom_type == 'Polygon']
        for part in parts:
            part = orient(part)
            fitted.append((part, (a,b,c), barn))
            pts = list(part.exterior.coords)[:-1]
            top = [(x,y,a*x+b*y+c) for x,y in pts]
            mesh.poly(top,'roof_seam' if barn else 'roof_asphalt',color)
            for p,q in zip(top,top[1:]+top[:1]):
                line = LineString([p[:2],q[:2]])
                if line.difference(footprint.boundary.buffer(.002)).length > .002:
                    continue
                mesh.poly([(*p[:2],BASE_TOP),(*q[:2],BASE_TOP),q,p],
                          'board_batten' if barn else 'clapboard',
                          BARN if barn else WALL)
    for i,(left, zleft, barn) in enumerate(fitted):
        for right, zright, other_barn in fitted[i+1:]:
            contact = left.boundary.intersection(right.boundary)
            lines = [contact] if contact.geom_type == 'LineString' else [
                g for g in getattr(contact,'geoms',()) if g.geom_type == 'LineString']
            for line in lines:
                for a,b in zip(line.coords,list(line.coords)[1:]):
                    za,zb = [zleft[0]*x+zleft[1]*y+zleft[2] for x,y in (a,b)]
                    wa,wb = [zright[0]*x+zright[1]*y+zright[2] for x,y in (a,b)]
                    if abs(za-wa)+abs(zb-wb) < .016:
                        continue
                    # Find the shared-edge direction with the taller mass on its left.
                    high = left if za+zb > wa+wb else right
                    if high is right:
                        za,zb,wa,wb = wa,wb,za,zb
                    if (z0 := za-wa)*(z1 := zb-wb) < -.0001:
                        t = z0/(z0-z1)
                        cross = tuple(x+(y-x)*t for x,y in zip(a,b))
                        meet = za+(zb-za)*t
                        end = (a,za,wa) if z0>0 else (b,zb,wb)
                        wall_face = [(*end[0],end[2]),(*cross,meet),(*end[0],end[1])]
                        other = (b,wb,zb) if z0>0 else (a,wa,za)
                        opposite = [(*other[0],other[2]),(*cross,meet),(*other[0],other[1])]
                        mesh.poly(wall_face,'clapboard',WALL)
                        mesh.poly(opposite,'clapboard',WALL)
                        continue
                    cx,cy = high.representative_point().coords[0]
                    cross = (b[0]-a[0])*(cy-a[1])-(b[1]-a[1])*(cx-a[0])
                    if cross < 0:
                        a,b,za,zb,wa,wb = b,a,zb,za,wb,wa
                    panel = [(*a,wa),(*b,wb)]
                    if abs(zb-wb) > .003:
                        panel.append((*b,zb))
                    if abs(za-wa) > .003:
                        panel.append((*a,za))
                    if len(panel)>2:
                        mesh.poly(panel,'board_batten' if barn or other_barn else 'clapboard',
                                  BARN if barn or other_barn else WALL)


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    make_roof(mesh,ring)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            barn = i in (7,8,9)
            openings = []
            if i == 6:
                openings = [
                    W(2.15,1.05,-.05,2.09,door=True,frame=TRIM,depth=.19),
                    W(5.0,1.28,.80,2.12,frame=TRIM,glass=SASH,bars=(1,1)),
                    W(7.63,1.16,.84,2.12,frame=TRIM,glass=SASH,bars=(1,1)),
                ]
            elif i in (1,2,4,12):
                openings = [W(L*t,1.02,.70,2.12,frame=TRIM,glass=SASH,bars=(0,1))
                            for t in ((.27,.72) if L>7 else (.5,))]
            elif i == 8:
                openings = [W(L*.71,1.02,-.75,1.41,door=True,
                              glass=SASH,frame='#a3907e')]
            joint = L*(3.32-a[0])/(b[0]-a[0]) if i == 6 else L
            wall(f,joint,-1.43,BASE_TOP,BARN if barn else WALL,openings,lod,
                 'board_batten' if barn else 'clapboard')
            if i == 6:
                q(f,joint,L,-1.43,BASE_TOP,0,BARN,'board_batten')
            if i == 7:
                cx = L*.54
                bx(f,cx-1.55,cx+1.55,0,.09,-.61,2.7,'#695842','wood','b')
                q(f,cx-1.46,cx+1.46,-.61,2.62,.095,'#776755','board_batten')
                if lod == 0:
                    bx(f,cx-.024,cx+.024,.095,.126,-.58,2.56,'#534738','wood','b')
                    for z in (.09,2.26):
                        bx(f,cx-1.45,cx+1.45,.096,.141,z,z+.08,'#8a7761','wood','b')
            if lod == 0 and i == 6:
                bx(f,1.51,2.79,0,.46,-.18,-.055,'#938e83','stone','bd')
                bx(f,1.56,2.73,0,.26,-.055,.014,'#a39a89','stone','bd')
        face(mesh,a,b,facade)


draw.angle = ANGLE
build = turned(draw)
