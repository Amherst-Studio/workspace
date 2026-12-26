"""Hampshire Arts Village.
MEASURED interconnected roofs, shed pitches, plant positions.
FOUND two rows of dark lights, blue joints, ribbed panels and glass lobby
https://commons.wikimedia.org/wiki/Category:Buildings_in_Hampshire_College
https://live.staticflickr.com/2347/3542916286_042f72da69_b.jpg
INFERRED orientation from the walk and low annex.
MADE UP studio openings, loading and mechanical detail on unseen wings.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import turned, face, wall, W, bx, q, lamp, plant, louvre, bays

NAME = 'codex_arts'
IDS = ['toa-444']
BLUE = '#638095'
SASH = '#343638'
PANEL = '#a99480'
SILVER = '#c1c6c5'
DECK = '#777675'


def rect(x,X,y,Y):
    return [(x,y),(X,y),(X,Y),(x,Y)]


def draw(m,b,lod,pieces):
    def wing(plan,height,finish,layout,fall=0):
        # Slope expressed as rise per metre north from the south eave.
        def z(p):
            return height + fall*(p[1]-plan[0][1])
        m.poly([(*p,z(p)) for p in plan],'roof_membrane',DECK)
        for i,a in enumerate(plan):
            c = plan[(i+1)%len(plan)]
            mode = layout.get(i,'')
            def elevation(f,L):
                h = min(z(a),z(c))
                ops = []
                def pane(x,w,lo,hi,n,fr=SASH):
                    ops.append(W(x,w,lo,hi,bars=(n,0),head=None,sill=False,
                                 frame=fr,glass='#293b41',depth=.16))
                def entrance(x,base):
                    ops.append(W(x,2.1,base,base+2.1,door=True,leaf=finish,frame=SILVER))
                    if not lod:
                        if mode == "lobby":
                            return
                        lamp(f,x-1.36,base+1.92)

                if mode in ('ribbon','rear'):
                    width = L-5.1
                    for lo in (1.03,4.89):
                        pane(L/2+.91,width,lo,lo+1.88,23)
                        if not lod:
                            for x in bays(width,6):
                                x += 3.46
                                q(f,x-1.27,x+1.27,lo-.4,lo-.015,.04,SASH,'metal')
                                bx(f,x-1.29,x+1.29,.03,.16,lo-.44,lo-.39,BLUE,'metal')
                elif mode=='end':
                    pane(L*.48,6.5,5,6.69,4)
                    entrance(L*.6,.42)
                elif mode=='gallery':
                    entrance(L*.5,.16)
                    for x in (L*.25,L*.75):
                        pane(x,L*.5-2.25,.19,2.95,4,SILVER)
                    bx(f,1,L-1,-.04,1.7,3.08,3.56,SILVER,'metal_panel',skip='')
                elif mode=='lobby':
                    entrance(L/2,.16)
                    for x in (L/2-2.5,L/2+2.5):
                        pane(x,2.75,.18,2.86,2,SILVER)
                    pane(L/2,2.1,2.44,2.86,1,SILVER)
                    bx(f,-.12,L+.12,-.08,1.48,2.91,3.32,SILVER,'metal_panel',skip='')
                    bx(f,.2,L-.2,.01,1.9,-.32,.145,'#a39d90','concrete')
                elif mode=='studio':
                    for x in bays(L,max(1,round(L/6)),.6):
                        pane(x,3.15,1.02,2.68,2,SILVER)
                elif mode=='clerestory':
                    pane(L*.5,L-2,h-1.41,h-.41,round(L/1.9),SILVER)
                elif mode=='load':
                    entrance(2,.22)
                    if not lod:
                        louvre(f,L-1.66,1.9,1.6,2.52)
                    if L>11:
                        bx(f,4.3,8.3,0,.11,.14,3.4,'#656765','metal_panel')
                        if not lod:
                            for k in range(8):
                                q(f,4.37,8.23,.3+k*.4,.34+k*.4,.13,SASH,'metal')
                if not lod:
                    for o in ops:
                        a0,a1,z0,z1 = (o[k] for k in ('x0','x1','z0','z1'))
                        if z0 >= 4:
                            continue
                        if o.get('door'):
                            bx(f,a0-.05,a1+.05,-.39,.16,z0-.05,z0+.012,SILVER,'metal')
                            for jamb in (a0,a1):
                                bx(f,jamb-.045,jamb+.045,-.37,.027,z0+.02,z1+.04,SILVER,'metal')
                            for side in (-1,1):
                                mid = (a0+a1)/2
                                u = mid+side*.21
                                bx(f,u-.022,u+.022,-.34,-.25,z0+.88,z0+1.41,SASH,'metal')
                                u = mid+side*.72
                                bx(f,u-.15,u+.15,-.36,-.26,z1-.15,z1-.06,SASH,'metal')
                                bx(f,u-.24,u+.24,-.35,-.32,z0+.04,z0+.23,SASH,'metal')
                        else:
                            bx(f,a0,a1,-.14,.06,z0-.038,z0+.014,SILVER,'metal')
                            if mode in ('lobby','gallery'):
                                bx(f,a0,a1,-.13,-.055,2.35,2.405,SILVER,'metal')
                                for j in range(1,o['bars'][0]+1):
                                    u = a0+(a1-a0)*j/(o['bars'][0]+1)
                                    bx(f,u-.024,u+.024,-.125,-.035,z0+.03,z1-.035,SILVER,'metal')
                    if mode == 'load' and L > 11:
                        for u in (4.08,8.52):
                            bx(f,u-.12,u+.12,0,.26,.27,.94,SASH,'metal')
                            f.tube((u,-.72,-.25),(u,-.72,1.04),.096,slot='metal',color='#ae812f')
                        bx(f,4.25,8.35,0,.19,3.42,3.58,BLUE,'metal')
                    if mode in ('ribbon','rear'):
                        for u in bays(width,6):
                            for row in range(3):
                                vent_z = .67+row*.106
                                bx(f,u+2.25,u+4.67,.05,.117,vent_z,vent_z+.032,'#555453','metal')
                    if mode == 'lobby':
                        bx(f,L-.49,L-.24,.01,.126,1.07,1.42,SASH,'metal')
                        q(f,L-.45,L-.28,1.16,1.33,.134,SILVER,'metal')
                wall(f,L,-1.22,h,finish,ops,lod,'metal_panel')
                if abs(z(a)-z(c))>.001:
                    f.poly([(0,0,h),(L,0,h),(0,0,z(a)) if z(a)>h else (L,0,z(c))],
                           'metal_panel',finish)
                if h>8:
                    for level in (2.97,6.81):
                        bx(f,.03,L-.03,0,.08,level,level+.105,BLUE,'metal')
                if not lod:
                    f.poly([(0,-.06,z(a)-.18),(L,-.06,z(c)-.18),(L,-.06,z(c)),(0,-.06,z(a))],
                           'metal',SASH)
            face(m,a,c,elevation)

    # South academic hall and low east return.
    wing(rect(13,50.1,-58.7,-40),8.39,PANEL,{0:'ribbon',2:'rear',3:'end'})
    wing(rect(50.08,62.9,-57.7,-44.6),4.66,'#a7a597',{0:'studio',1:'load',2:'clerestory'})
    if not lod:
        for x in (20.1,26.7):
            m.box(x-.075,x+.075,-60.3,-60.15,-.54,1.62,'metal',SILVER)
        m.box(19.92,26.88,-60.42,-60.21,.86,1.68,'paint','#d2cfbf')
        m.box(19.9,26.9,-60.46,-60.2,.78,.9,'paint','#673934')
    # Film center and the stepped roof above the screening room.
    wing(rect(13,44.1,-1.3,20.6),5.54,'#b9b8af',{0:'studio',2:'clerestory',3:'studio'})
    wing([(44,-.7),(74.6,-.7),(74.6,8),(64.3,8),(64.3,25.4),(46.8,25.4),
          (46.8,19.8),(44,19.8)],3.94,"#afb8b7",{1:'studio',3:'studio',4:'load'},.023)
    wing(rect(44.2,56.4,1,20),6.38,'#b4b9ba',{2:'clerestory'})
    # Canted glass vestibule facing the parking approach.
    wing([(46.8,-3.5),(54.8,-5.3),(56,-.63),(47.6,-.63)],3.36,SILVER,{0:'lobby'})
    if not lod:
        for x in (57.4,61.1,67.3,71.1):
            m.box(x-1.2,x+1.2,-.81,-.69,1.0,2.55,'metal',SILVER)
            m.box(x-1.07,x+1.07,-.83,-.8,1.13,2.44,'glass','#344949')
        for x in (46,49,52):
            plant(m,x,12,6.35,1.6,5,.72,lod)
    # North and west studios, linked by the barn.
    wing([(-39.5,-62.4),(-14.3,-62.4),(-14.3,-37.1),(-5,-37.1),(-5,7.9),
          (-24.1,7.9),(-24.1,-37.5),(-39.5,-37.5)],5.51,'#ada898',
         {0:'load',1:'studio',3:'studio',5:'clerestory',6:'studio',7:'load'})
    wing(rect(-27.1,-12.8,-65.7,-56.1),3.78,PANEL,{0:'studio'})
    wing(rect(-51.5,-5.2,17,38.9),5.48,'#aaa89e',{0:'studio',1:'gallery',2:'clerestory',3:'load'})
    wing([(-51.1,38.88),(-24,38.88),(-24,57.2),(-36.5,57.2),(-36.5,47.7),
          (-51.1,47.7)],5.31,PANEL,{1:'studio',3:'clerestory'},-.024)
    wing(rect(-41.2,-22.7,57.1,74.4),4.52,'#a5a299',{1:'load',3:'studio'})
    wing([(-39.7,73.2),(-16.7,73.2),(-16.7,84),(-21.5,84),(-21.5,90.2),
          (-28.2,90.2),(-28.2,87.7),(-39.7,87.7)],6.68,PANEL,
         {1:'studio',5:'clerestory',7:'load'},-.197)

    # Open steel walks. Separate roof strips leave daylight between the halls.
    for x,X,y,Y in [(-3.8,11.5,-52,18.3),(-12.9,-3.81,-39.8,-37.12),
                    (-19.7,-3.81,7.88,15.9),(11.51,29.8,-9.2,-2.3),(10.5,13,-56.1,-52.01),(11.51,13,-52,-42.8)]:
        m.box(x,X,y,Y,4.39,4.86,'metal_panel','#aaa99f')
        for u in (x+.27,X-.27):
            for v in bays(Y-y,max(1,round((Y-y)/5))):
                m.box(u-.105,u+.105,y+v-.11,y+v+.11,-1.17,4.43,'metal',BLUE,'du')
                if not lod:
                    m.box(u-.19,u+.19,y+v-.2,y+v+.2,-.35,.32,'concrete','#928c81','d')
    if not lod:
        for k in range(15):
            y = -50+k*4.48
            for x in (-2.9,4.1):
                m.extrude([(y,4.91),(y+3,5.15),(y+3,5.06),(y,4.82)],x,x+6.2,'metal','#424f59')
    for x,y,z,w,d in [(22,-49,8.36,5,3),(30,-46,8.36,4,2),(39,-47,8.36,3,2),
                      (54,-51,4.62,2,2),(-34,43,5.11,5,2),
                      (-31,53,4.86,5,2),(-33,22,5.46,4,2),(-16,-8,5.48,2,6)]:
        plant(m,x,y,z,w,d,1.05,lod)


draw.angle = .74
build = turned(draw)
