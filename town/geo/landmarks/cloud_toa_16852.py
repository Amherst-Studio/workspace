"""Brick Cape. Southwest photo establishes the entrance gable, white link,
shed dormer and western upper sash. Garage face and rear openings inferred.
"""
from mesh import Mesh
from math import radians

NAME='cloud_toa_16852'
IDS=['toa-16852']
RED='#eac8ac'
SLATE='#c9c3ae'
PALE='#e4e1d8'


def build(b,lod,m,pieces):
    h=Mesh()
    def block(a,b,c,d,e,f,C=PALE,S='paint'):
        h.box(a,b,c,d,e,f,S,C)
    def cross(P,y,Y,S,C):
        g=Mesh()
        g.extrude([(-x,z) for x,z in P],y,Y,S,C)
        h.add(g,yaw=radians(90))

    # East-west ridge. Long rear shed, steeper street pitch.
    h.extrude([(-4.65,.22),(5.08,.22),(5.08,5.23),(.23,8.42),(-4.65,3.17)],-1.02,8.36,'brick',RED)
    block(-1.02,8.36,-4.65,5.08,-.55,.22,'#807974','block')
    for y,z,Y,Z in [(-4.98,2.96,.23,8.55),(.23,8.55,5.35,5.20)]:
        h.extrude([(y,z),(Y,Z),(Y,Z-.14),(y,z-.14)],-1.25,8.59,'roof_asphalt',SLATE)
        for x in [-1.314,8.59]:
            h.extrude([(y,z),(Y,Z),(Y,Z-.19),(y,z-.19)],x,x+.064,'paint',PALE)
    # Shed dormer with full-depth returns at the steep pitch.
    h.extrude([(-3.77,4.13),(-3.77,5.69),(-.18,7.91)],3.56,7.98,'clapboard',PALE)
    h.extrude([(-3.95,5.57),(-.08,7.97),(-.08,8.12),(-3.95,5.72)],3.42,8.12,'roof_asphalt',SLATE)
    block(6.68,7.25,-1.81,-1.16,6.24,8.94,'#984b37','brick')
    block(6.63,7.3,-1.86,-1.11,8.94,9.08,'#af7354','brick')
    # Front cross gable. Stop both slopes at the valley on the main roof.
    block(-1.32,3.94,-5.94,-4.65,-.52,.22,'#827b78','block')
    cross([(-1.32,.22),(3.94,.22),(3.94,2.95),(1.31,7.19),(-1.32,2.95)],-5.94,-4.65,'brick',RED)
    block(-1.32,-1.02,-4.65,-1.95,-.56,2.95,RED,'brick')
    for x in [-1.48,4.10]:
        p=[(x,-6.24,2.84),(1.31,-6.24,7.34),(1.31,-.89,7.34),(x,-4.78,2.84)]
        if x>1.31:p.reverse()
        q=[(u,v,w-.16) for u,v,w in p]
        h.poly(p,'roof_asphalt',SLATE)
        h.poly(q[::-1],'paint',PALE)
        for j in range(4):
            k=(j+1)%4
            h.poly([p[j],q[j],q[k],p[k]],'paint',PALE)
    # Infill the internal ends of the valley up to the underside.
    cross([(-1.16,2.98),(3.78,2.98),(1.31,7.18)],-4.65,-.92,'brick',RED)
    # Attached west garage, link and small projecting vestibule.
    cross([(-9.82,-.39),(-4.49,-.39),(-4.49,2.41),(-7.17,3.45),(-9.82,2.41)],-3.42,4.57,'clapboard','#d4d0c8')
    block(-9.82,-4.49,-3.42,4.57,-1.32,-.39,'#817d77','concrete')
    for x in (-10.04,-4.27):
        cross([(x,2.47),(-7.17,3.59),(-7.17,3.45),(x,2.33)],-3.68,4.81,'roof_asphalt','#6a6763')
        cross([(x,2.47),(-7.17,3.59),(-7.17,3.4),(x,2.28)],-3.74,-3.68,'paint',PALE)
    h.extrude([(-1.95,-.76),(1.80,-.76),(1.80,2.92),(-.1,3.51),(-1.95,2.92)],-4.49,-1.02,'clapboard',PALE)
    # Close the west cheek of the link above the garage slope.
    h.extrude([(-1.88,2.32),(1.74,2.32),(1.74,2.93),(-.1,3.51),(-1.88,2.94)],-5.96,-4.49,'clapboard',PALE)
    for y in (-2.19,2.04):
        h.extrude([(y,2.98),(-.1,3.65),(-.1,3.51),(y,2.84)],-5.98,-1,'roof_asphalt','#777375')
    block(-3.26,-2.04,-2.94,-1.95,-.57,2.79,PALE,'clapboard')
    block(-3.39,-1.91,-3.09,-1.92,2.79,2.92,'#777375','roof_asphalt')

    def frame(x,y,yaw,width,base,top,door=False):
        f=Mesh()
        a=width/2
        def rect(l,r,d,z,Z,C=PALE,S='paint'):
            f.box(l,r,-d,.008 if d==.036 else -.017 if d>.1 else -.023 if d>.08 else -.029,z,Z,S,C)
        rect(-a,a,.036,base,top,'#465452' if not door else '#475867','glass' if not door else 'wood')
        for u in (-a-.083,a):
            rect(u,u+.083,.154,base,top+.11)
        rect(-a,a,.148,top,top+.11)
        rect(-a-.105,a+.105,.192,base-.058,base,'#c3bcb1','stone')
        if not door:
            if not lod: rect(-a,a,.094,(base+top)/2-.027,(base+top)/2+.027)
            if not lod:
                for u in [-a/3,a/3]:
                    f.box(u-.015,u+.015,-.073,-.032,base+.01,top-.01,'paint',PALE)
                for v in (.25,.75):
                    z=base+(top-base)*v
                    f.box(-a+.01,a-.01,-.079,-.041,z-.014,z+.014,'paint',PALE)
        else:
            rect(-.37,.37,.072,base+1.03,top-.17,'#273638','glass')
            rect(.34,.397,.16,base+.8,base+.98,'#957659','metal')
            for u in (-.36,.024):
                rect(u,u+.336,.069,base+.16,base+.83,'#394951','wood')
        h.add(f,(x,y,0),radians(yaw))
    for x in (-.43,3.08):
        frame(x,-5.94,0,.74,.89,2.34)
    frame(1.31,-5.94,0,1,.45,2.57,True)
    frame(1.31,-5.94,0,.83,4.04,5.43)
    for x in (4.84,6.88):
        frame(x,-4.65,0,.8,1.01,2.46)
        frame(x,-3.77,0,.74,4.27,5.46)
    for y in [-1.71,.14,1.93]:
        frame(-1.02,y,-90,.75,4.15,5.51)
    for x in (-.07,2.14,4.83,7.22):
        frame(x,5.08,180,.82,1.06,2.51)
        frame(x,5.08,180,.72,3.54,4.82)
    for y in (-2.52,.35,3.18):
        frame(8.36,y,90,.81,1.04,2.43)
    frame(8.36,.35,90,.83,4.24,5.72)
    frame(-2.65,-2.94,0,.82,.94,2.38)
    frame(-3.86,-1.95,0,.78,.96,2.41)
    frame(-7.15,4.57,180,1.22,.93,2.11)
    for y in (-1.56,2.71):
        frame(-9.82,y,-90,.88,.77,1.99)
    # Sectional door opens onto an apron sloped across and along the drive.
    block(-8.92,-5.40,-3.46,-3.41,-.16,1.96,'#afafaa','metal_panel')
    for x in (-9.05,-5.4):
        block(x,x+.13,-3.57,-3.4,-.42,2.09)
    block(-8.92,-5.4,-3.565,-3.408,1.96,2.09)
    for i in range(4):
        x=-8.79+i*.865
        block(x,x+.69,-3.49,-3.455,1.38,1.78,'#384345','glass')
        if not lod:
            for z in (-.09,.38,.85):
                block(x,x+.69,-3.503,-3.45,z,z+.39,'#c9c7bf','metal_panel')
    for x,X,z,Z in [(-8.92,-7.16,-.47,-.29),(-7.16,-5.4,-.29,-.22)]:
        a,b,c,d=(x,-5.22,z),(X,-5.22,Z),(X,-3.42,-.16),(x,-3.42,-.16)
        for f in ([a,b,c],[a,c,d]):
            h.poly(f,'concrete','#918d86')
        # Side returns meet the terrain below the tapered wearing surface.
        for u,v in [(a,b),(b,c),(d,a)]:
            if u[0]==v[0]==-7.16:continue
            h.poly([u,(*u[:2],-.84),(*v[:2],-.84),v],'concrete','#867f76')
    for j in range(3):
        block(.49,2.13,-7.23-.32*j,-5.94 if not j else -6.91-.32*j,-.49,.397-.17*j,'#aaa49a','concrete')
    if not lod:
        for x in (-9.79,-4.52):
            block(x-.055,x+.055,-3.50,-3.41,-.45,2.39)
        for x in (-1.28,3.91):
            block(x-.052,x+.052,-6.05,-5.93,-.41,2.83,'#b7afa7','metal')
    m.add(h,yaw=radians(32.5))
