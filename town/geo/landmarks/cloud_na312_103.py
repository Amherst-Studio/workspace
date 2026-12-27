"""Sunderland, cliffside_court_end.
MEASURED separate Cliffside ridges from 2024 lidar and perimeter corners.
FOUND red brick, blue doors, paired white sash in https://cliffsideapts.com/gallery/
INFERRED parking side and brick returns. MADE UP bay counts, vents, lighting.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (Mesh, face, wall, W, bx, q, lamp, downpipe,
                               louvre, pitched, FRAME, DARK, METAL, uv, turned)



def entry_steps(f, x, width, top, count, rise):
    """Fit the landing to the game terrain at the foot of this flight.

    Count includes the final riser from the ground. Keep the base below
    every tread so the packer's foundation adjustment leaves them level.
    """
    left, right = x - width / 2, x + width / 2
    landing, run = .90, .29
    for k in range(count):
        start = landing + (k - 1) * run if k else 0
        end = landing + k * run
        bx(f, left, right, start, end, -2.45, top - k * rise,
           '#aea698', 'concrete', 'bd')
    if count < 3:
        return
    for rail in (left + .06, right - .06):
        metal = '#454744'
        end = landing + (count - 1) * run
        for k in range(0, count, 3):
            depth = landing + k * run - .06
            level = top - k * rise
            bx(f, rail - .025, rail + .025, depth - .025, depth + .025,
               level, level + .92, metal, 'metal', 'd')
        if (count - 1) % 3:
            level = top - (count - 1) * rise
            bx(f, rail - .025, rail + .025, end - .085, end - .035,
               level, level + .92, metal, 'metal', 'd')
        bx(f, rail - .034, rail + .034, .05, landing - .06,
           top + .89, top + .95, metal, 'metal', '')
        for height in (.47, .92):
            z = top + height
            low = z - (count - 1) * rise
            a, b = .06 - landing, .06 - end
            f.extrude([(a,z-.025),(b,low-.025),(b,low+.025),(a,z+.025)],
                      rail-.034, rail+.034, 'metal', metal)


def gable(m, plan, ridge, height, slope, skin, colour, roof, decorate, lod):
    """Cut the actual perimeter at the ridge and carry the rake to each corner."""
    def z(p):
        return height - slope * abs(p[1] - ridge)

    path = []
    for p, t in zip(plan, plan[1:] + plan[:1]):
        path.append(p)
        if (p[1]-ridge)*(t[1]-ridge) < 0:
            path.append((p[0]+(t[0]-p[0])*(ridge-p[1])/(t[1]-p[1]), ridge))
    for sign in [-1, 1]:
        half = [p for p in path if sign*(p[1]-ridge) >= 0]
        m.poly([(*p,z(p)) for p in half], roof[0], roof[1])
    for p,t in zip(path, path[1:]+path[:1]):
        def draw(f,L):
            u,v = z(p),z(t)
            base = min(u,v)-.17
            decorate(f,L,p,t,base)
            f.poly([(0,0,base),(L,0,base),(L,0,v-.12),(0,0,u-.12)],skin,colour)
            f.poly([(0,0,u-.12),(L,0,v-.12),(L,0,v),(0,0,u)],'metal',FRAME)
        face(m,p,t,draw)


NAME = 'cliffside_court_end'
IDS = ['na312-103']
angle, south, ROOF = -45.25, True, '#a3a29f'
doors = [(1,), (1, 5), (2,)]
# Riser counts and heights by door, sampled against the terrain.
flights = [[(4, .17)], [(3, .165), (4, .15)], [(2, .13)]]
sections = [
    ([3,4,(-12.985, 6.0763),2], -0.01, 8.85, 4, None),
    ([5,6,(13.1079, 5.7361),(-12.985, 6.0763)], -0.904, 9.23, 7, None),
    ([7,0,1,(13.1079, 5.7361)], 0.0, 8.86, 4, None),
]


BRICK = '#cd7937'
BLUE = '#0d498c'


def draw(m,b,lod,pieces):
    ring = uv(b['ring'], draw.angle)
    for index,(corners,axis,peak,bays,entry) in enumerate(sections):
        plan = [ring[i] if isinstance(i,int) else i for i in corners]

        # Join the two inner corners at each jog. Keep the short
        # exposed return on the wider of the two adjoining sections.
        sw,se,ne,nw = plan
        if index:
            prev = sections[index-1][0]
            a,c = [ring[i] if isinstance(i,int) else i for i in (prev[1],prev[2])]
            if c[1] < nw[1]-.5:
                plan.append(c)
            if a[1] > sw[1]+.5:
                plan.append(a)
        if index+1 < len(sections):
            nxt = sections[index+1][0]
            a,c = [ring[i] if isinstance(i,int) else i for i in (nxt[0],nxt[3])]
            plan[2:2] = ([a] if a[1]>se[1]+.5 else []) + ([c] if c[1]<ne[1]-.5 else [])

        def elevation(f,L,p,t,h):
            if abs(p[0]-t[0]) < 2:
                q(f,0,L,-1.2,h,0,BRICK)
                if not lod and (index==0 and t[1]<p[1] or
                                index==len(sections)-1 and t[1]>p[1]):
                    louvre(f,L*.55,.76,4.65,5.35)
                return
            front = (t[0]>p[0]) == south
            windows = []
            for j in range(bays):
                pos = L*(j+.5)/bays
                for row in range(2):
                    if front and not row and j in doors[index]:
                        windows.append(W(pos,2.02,.1,2.22,door=True,leaf=BLUE,depth=.16))
                        if not lod:
                            entry_steps(f, pos, 2.5, .1, *flights[index][doors[index].index(j)])
                            lamp(f,pos+1.26,2.12)
                            bx(f,pos-1.27,pos+1.27,0,.36,2.28,2.44,FRAME,'paint')
                            pitched(f,pos-1.27,pos+1.27,-.38,0,2.45,22,axis='v',
                                    over=.045,color=ROOF,gable=FRAME)
                        continue
                    sill = .91+row*2.91
                    windows.append(W(pos,1.88,sill,sill+1.32,bars=(1,1),
                                     depth=.115,glass=('#344351','#435565')[j%2]))
            wall(f,L,-1.2,h,BRICK,windows,lod)
            if not lod:
                for opening in windows:
                    if opening.get('door'):
                        left,right = opening['x0'],opening['x1']
                        for jamb in (left-.09, (left+right)/2, right+.09):
                            bx(f,jamb-.08,jamb+.08,-.018,.085,.08,2.32,'#edeae0','paint','')
                        bx(f,left-.17,right+.17,0,.12,2.30,2.36,'#edeae0','paint')
                downpipe(f,.29,h-.25)
                bx(f,0,L,0,.15,h-.09,h+.04,FRAME,'metal')
        gable(m,plan,axis,peak,.415,'brick',BRICK,('roof_asphalt',ROOF),elevation,lod)


build = turned(draw)
draw.angle = angle
