"""Sunderland, cliffside_court_north.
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


NAME = 'cliffside_court_north'
IDS = ['na312-107']
angle, south, ROOF = 41.16, False, '#767779'
sections = [
    ([24,25,18,23], .38, 8.93, 7, (20,21)),
    ([26,27,12,17], -1.54, 8.94, 7, (14,15)),
    ([28,29,6,11], .33, 8.93, 6, (8,9)),
    ([30,31,0,5], -1.54, 8.94, 7, (2,3)),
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
            if front:
                a,d = entry
                centre = (ring[a][0]+ring[d][0])/2
                x = L*(centre-p[0])/(t[0]-p[0])
                width = math.dist(ring[a],ring[d])
                depth = abs((ring[a][1]+ring[d][1])/2-p[1]-(t[1]-p[1])*x/L)
                windows += [W(x,1.68,.14,2.29,door=True,leaf=BLUE,depth=.15)]
                # Entry roof carried by the two white columns.
                half = width/2
                bx(f,x-half,x+half,0,depth,-1.2,.14,'#afa99d','concrete')
                for post in (x-half+.21,x+half-.21):
                    bx(f,post-.1,post+.1,depth-.32,depth-.12,.14,3.08,FRAME,'paint','')
                pitched(f,x-half,x+half,-depth,0,3.08,20,axis='v',
                        over=.09,color=ROOF,gable=FRAME,lod=lod)
                if not lod:
                    lamp(f,x-1.22,2.13)
                    bx(f,x-1.06,x+1.06,0,.19,2.37,2.52,FRAME,'paint')
            for j in range(bays):
                pos = L*(j+.5)/bays
                for row in range(2):
                    if front and abs(pos-x)<2.18:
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
