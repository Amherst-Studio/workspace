"""Morrow Hall, Amherst College.

MEASURED: outline and ground from the town record, main eaves and roof
planes from laser cross sections, west portico at 5.6 m.
FOUND: the Wikimedia exterior shows the west brick and sash facade,
white columned portico, a stone belt and the slate-gray hipped roof.
MassGIS 2025 shows the drive to the west and the east walk and steps.
INFERRED: east and end elevations continued in the same material.
MADE UP: doors and hardware on unseen sides, remaining sash positions.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import Body, E_, N_, S_, W_, roof
from old_campus_common import W, bays, bx, face, turned, uv, wall

NAME = 'cloud_survey_44_toa_9054'
IDS = ['toa-9054']
BRICK = '#dfba60'
STONE = '#d7cfb9'
WHITE = '#e6dfcd'
ROOF = '#77746e'
GLASS = '#414744'
PAINT = '#665548'


def draw(m, record, lod, pieces):
    outline = uv(record['ring'], draw.angle)
    ring = [outline[i] for i in (4, 5, 10, 11)]
    west = sum(ring[i][0] for i in (0, 3)) / 2
    east = sum(ring[i][0] for i in (1, 2)) / 2
    south = sum(ring[i][1] for i in (0, 1)) / 2
    north = sum(ring[i][1] for i in (2, 3)) / 2
    ring = [(west,south),(east,south),(east,north),(west,north)]
    main = Body(ring, [W_(west,13.58,.55), E_(east,13.72,.55),
                      S_(south,13.92,.51), N_(north,14.03,.52), (0,0,17.10)],
                slot='roof_slate',color=ROOF,trim=WHITE,thick=0)
    roof(m,[main],lod)
    for x,y in ((.3,-11.1),(.4,11.2)):
        m.box(x-.72,x+.72,y-.72,y+.72,16.75,19.35,'brick',BRICK,'d')
        m.box(x-.78,x+.78,y-.78,y+.78,19.26,19.46,'stone',STONE,'d')

    for i,p in enumerate(ring):
        end = ring[(i+1)%4]

        def facade(f,length):
            end_heights = (main.z(*p), main.z(*end))
            z = min(end_heights)
            entry_grade = ( -.24, -.80, -.85, .07)[i]
            center = length/2
            count = 12 if i in (1,3) else 4
            centers = bays(length,count,.45)
            openings = []
            for x in centers:
                for floor, sill in enumerate((1.10,5.88,8.38,11.02)):
                    if floor == 0 and abs(x-center) < 2.25:
                        continue
                    openings.append(W(x,1.16,sill,sill+(1.86 if floor<3 else 1.48),
                                      bars=(2,2),frame=WHITE,glass=GLASS,depth=.23,
                                      head='flat',sill=True))
            openings.append(W(center,1.95,entry_grade+.19,entry_grade+2.65,door=True,
                              bars=(0,0),leaf=PAINT,glass=GLASS,frame=WHITE,depth=.31))
            wall(f,length,-1.46,z,BRICK,openings,lod,'brick')
            # Split at changes of the active hip plane so the cornice
            # follows the roof edge even where the end eave is higher.
            endpoints = [(a*p[0]+b*p[1]+c, a*end[0]+b*end[1]+c) for a,b,c in main.planes]
            breaks = {0.,1.}
            for j,(a0,a1) in enumerate(endpoints):
                for b0,b1 in endpoints[j+1:]:
                    d0,d1 = a0-b0,a1-b1
                    if d0*d1 < 0:
                        t = d0/(d0-d1)
                        value = a0+(a1-a0)*t
                        if value <= min(a+(b-a)*t for a,b in endpoints)+1e-6:
                            breaks.add(round(t,6))
            for t0,t1 in zip(sorted(breaks), sorted(breaks)[1:]):
                x0,x1 = t0*length,t1*length
                z0,z1 = (min(a+(b-a)*t for a,b in endpoints) for t in (t0,t1))
                f.poly([(x0,-.12,z0-.32),(x1,-.12,z1-.32),
                        (x1,-.12,z1),(x0,-.12,z0)],'wood',WHITE)
                if max(z0,z1) - z > .005:
                    corners = [(x0,0,z),(x1,0,z),(x1,0,max(z,z1)),(x0,0,max(z,z0))]
                    f.poly(list(dict.fromkeys(corners)),'brick',BRICK)
            bx(f,0,length,0,.105,10.63,10.82,'#d5bf82','stone','b')
            if not lod:
                for x0,x1 in [(0,center-1.02),(center+1.02,length)]:
                    bx(f,x0,x1,0,.055,-1.46,.57,STONE,'stone','b')
            if i == 3:
                # The roof of the open west colonnade is visible in the lidar.
                left,right = center-11.18,center+11.18
                bx(f,left,right,0,1.84,5.21,5.60,WHITE,'wood','')
                bx(f,left,right,0,1.78,.06,.26,STONE,'stone','')
                for x in bays(right-left,8,.10):
                    x += left
                    bx(f,x-.19,x+.19,1.39,1.74,.26,5.24,WHITE,'wood','')
                    if not lod:
                        bx(f,x-.23,x+.23,1.34,1.79,.25,.49,STONE,'stone','')
                        bx(f,x-.23,x+.23,1.34,1.79,5.03,5.23,WHITE,'wood','')
                for k in range(2):
                    bx(f,center-1.45,center+1.45,2.22-(k+1)*.22,2.22-k*.22,.02,.12+k*.08,STONE,'stone','b')
                if not lod:
                    for a,b in ((left+.25,center-1.49),(center+1.49,right-.25)):
                        for rail_z in (.42,1.21):
                            bx(f,a,b,1.66,1.72,rail_z,rail_z+.06,PAINT,'metal','')
                        for x in (a+v for v in bays(b-a, max(2, round((b-a)/.30)))):
                            bx(f,x-.016,x+.016,1.675,1.705,.48,1.21,PAINT,'metal','')
                    for x in (center-1.36,center+1.36):
                        bx(f,x-.095,x+.095,0,.22,2.23,2.51,PAINT,'metal','')
            else:
                for k in range(3):
                    bx(f,center-1.23,center+1.23,(.90-(k+1)*.29),(.90-k*.29),entry_grade-.1,
                       entry_grade+.07+k*.06,STONE,'stone','b')

        face(m,p,end,facade)


draw.angle = -1.0
build = turned(draw)
