"""Hampshire Athletic Club.
MEASURED: three parallel spans and the steep perpendicular pool headhouse.
FOUND: west approach, white siding and brick gables in the town assessment
photograph (https://gis.amherstma.gov/apps/assessment/Search.aspx).
INFERRED: pool glazing from https://hampshireac.com/the-club/ and aerial.
MADE UP: east exits, hall sides, equipment and unseen fenestration.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, face, turned, bx, bays, q

NAME = 'codex_club'
IDS = ['toa-16682']
WHITE, BRICK, TRIM = '#deded5', '#944f41', '#e5e2d8'
GREY, BLUE = '#52545a', '#427aa2'


def draw(m, b, lod, pieces):
    def wing(x, X, y, Y, peak, pitch, roof, kind, cross=False):
        # Cross wings run northward. Local south becomes east.
        a, c = (y,Y) if cross else (x,X)
        d, e = (-X,-x) if cross else (y,Y)
        mid = (d+e)/2
        h = peak-pitch*(e-d)/2
        def xy(u,v):
            return (-v,u) if cross else (u,v)
        brick = kind in ('pool','lobby','bay')
        material = 'brick' if brick else 'metal_panel' if kind=='court' else 'clapboard'
        color = BRICK if brick else WHITE
        for low,high in [(d-.26,mid),(mid,e+.26)]:
            cuts = [a-.24,c+.24]
            if kind=='court':
                cuts[1:1] = [-6.4,.3]
            for k,(u,U) in enumerate(zip(cuts,cuts[1:])):
                plane = [(*xy(i,j),peak-pitch*abs(j-mid)) for i,j in
                         [(u,low),(U,low),(U,high),(u,high)]]
                m.poly(plane,'roof_seam' if kind in ('court','pool') else 'roof_asphalt',
                       '#e3e3dc' if k == 1 else roof)
                under = [(i,j,z-.15) for i,j,z in plane]
                m.poly(under[::-1],'paint',TRIM)
                for j in range(4):
                    if (j==0 and low==mid) or (j==2 and high==mid): continue
                    if (j==1 and U<c) or (j==3 and u>a): continue
                    t = (j+1)%4
                    m.poly([under[j],under[t],plane[t],plane[j]],'metal',GREY)
        corners = [xy(a,d),xy(c,d),xy(c,e),xy(a,e)]
        for j in range(4):
            def elevation(f,L):
                ops = []
                def window(x,w,z,H,n=0):
                    ops.append(W(x,w,z,H,frame=TRIM,glass='#35434b',head=None,
                                 sill=False,bars=(n,0),depth=.16))
                def door(x,z):
                    ops.append(W(x,1.95,z,z+2.1,door=True,leaf=GREY,head=None))
                if kind=='court':
                    if j==3:
                        for u in bays(L,6,1.55):
                            for z in (.76,3.72): window(u,1.29,z,z+1.15)
                    elif j==0:
                        for u in bays(17,5): window(u,2.28,3.5,4.93,1)
                        door(L-3,.22)
                    elif j==2:
                        door(4,.12)
                    elif j==1:
                        door(5,.08)
                elif kind=='pool':
                    if j in (0,2):
                        for u in bays(L,11,.45): window(u,2.66,1.35,2.77,2)
                    elif j==1:
                        for u in bays(L,5,.55): window(u,2.76,1.28,2.8,2)
                elif kind=='lobby' and j==1:
                    window(2.6,1.3,1.1,2.6,1)
                    window(L-2.6,1.3,1.1,2.6,1)
                elif kind=='lobby' and j==2:
                    for u in bays(L,11,.5): window(u,1.49,.68,2.98,2)
                elif kind=='bay' and j==3:
                    window(L/2,1.21,1,2.6)
                elif kind=='entry' and j==3:
                    window(L*.38,1.26,1,2.36)
                    window(L-.99,1.3,.85,2.43,1)
                elif kind=='studio' and j in (0,2):
                    for u in bays(L,6,.3): window(u,1.76,1.1,2.7,1)
                elif kind=='studio' and j in (1,3):
                    window(L/2,1.03,3.23,4.28)
                elif kind=='link' and j==2:
                    door(6.65,.16)
                    window(3.45,1.85,.86,2.4,1)
                    window(10.1,1.85,.86,2.4,1)
                wall(f,L,-1.15,h-.1,color,ops,lod,material)
                if j%2:
                    f.poly([(0,0,h-.1),(L,0,h-.1),(L/2,0,peak-.1)],material,color)
                    if not lod and peak-h>1.7 and kind!='court':
                        for k in range(5):
                            bx(f,L/2-.31,L/2+.31,.01,.075,peak-1.42+k*.09,
                               peak-1.36+k*.09,GREY,'metal')
                if not lod:
                    bx(f,0,L,0,.07,h-.24,h-.1,GREY,'metal')
                    bx(f,0,L,0,.04,-.89,.065,'#908b83','concrete')
                    if kind=='court' and j in (1,2):
                        for u in bays(L,round(L/5)):
                            bx(f,u-.08,u+.08,0,.08,.07,h-.26,'#bebfba','metal')
            face(m,corners[j],corners[(j+1)%4],elevation)

    wing(-21.7,30.7,-2.1,31.8,9.88,.252,'#b6b8ad','court')
    wing(-18.65,16.15,-35.9,-18.9,6.19,.385,'#c1c0b4','pool')
    wing(-12.1,3.3,-14.8,-4.9,8.15,.656,GREY,'studio')
    wing(3.25,12.9,-11.8,-4.96,7.25,.68,GREY,'studio')
    wing(-17.33,-12,-12.5,-5.8,6.12,.73,GREY,'entry')
    wing(-21,-16.8,-17.4,-2.09,3.15,.06,GREY,'link',True)
    wing(-27.92,-17.1,-37.15,-16.93,8.57,.954,GREY,'lobby',True)
    for y in (-37.1,-22.72):
        wing(-28.85,-24.55,y,y+5.48,5.92,.91,GREY,'bay')
    wing(-25.7,-18.7,-40,-37,6.21,.82,GREY,'bay',True)
    m.box(-22.9,-22.0,-26.2,-25.27,7.45,9.64,'brick',BRICK)
    m.box(-22.98,-21.92,-26.28,-25.19,9.64,9.83,'stone','#a59886')
    # East pool service projection and mechanical screen.
    m.box(16.1,23.06,-28.15,-26.56,-.5,3.85,'block','#918c81')
    m.box(16.12,23.13,-28.23,-26.5,3.85,4.02,'metal',GREY)
    if not lod:
        for i in range(9):
            m.box(23.06,23.14,-27.94,-26.78,1.5+i*.13,1.58+i*.13,'metal',GREY)
    # Arched fabric walk between the court and pool buildings.
    def arch(i,y):
        theta = i*math.pi/10
        return (-22.38+1.44*math.cos(theta),y,2.43+1.23*math.sin(theta))
    for i in range(10):
        m.poly([arch(i,-16),arch(i+1,-16),arch(i+1,-6),arch(i,-6)],'paint',BLUE)
    m.box(-23.88,-20.98,-16,-5.98,-.69,.12,'concrete','#aba79d')
    for y in (-15.9,-13.5,-11,-8.5,-6.1):
        for x in (-23.78,-21.03):
            m.box(x-.06,x+.06,y-.06,y+.06,.1,2.47,'metal',GREY)
        if not lod:
            for i in range(10):
                m.tube(arch(i,y),arch(i+1,y),.038,n=5,color='#344d61',caps=False)


draw.angle = -2
build = turned(draw)
