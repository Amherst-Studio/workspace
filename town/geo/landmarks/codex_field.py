"""Field and Grayson on Orchard Hill.
MEASURED Four staggered wings, projecting end stairs, 20.1 m roof and lift heads.
FOUND Paired lights, concrete grid, stacked balconies, glazed court and blue base.
https://www.umass.edu/living/housing-options/residence-directory/traditional-housing/orchard-hill-area
INFERRED Seven typical bays per wing from the area view, mirrored stair cores.
MADE UP East elevation, service equipment, blind patterns and fine railing spacing.
"""
import math
import os
import sys
from mesh import Mesh

sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import face, q, bx, bays, lamp, louvre, plant

NAME = 'codex_field'
IDS = ['toa-10804']
BRICK = ('#b19589','#9e7059','#a67358')
COURT = ('#a37661','#9d705b','#a87c66')
CRETE = '#bebcb3'
SASH = '#d8d9d8'
IRON = '#313535'
BLUE = '#4c5e70'
GLASS = ('#313c43','#3e484b','#536062','#2d3338')
DECK = 20.08
BASE = 3.28
FLOOR = 2.8


def balcony(f,x,lod):
    a,b=x-2.65,x+2.65
    bx(f,a,b,0,1.85,19.85,20.19,CRETE,'concrete')
    for k in range(6):
        z = BASE+k*FLOOR
        bx(f,a,b,0,1.76,z-.16,z,'#878577','concrete')
        if lod:
            q(f,a,b,z,z+.91,1.75,IRON,'metal')
            continue
        for u in (a,b):
            bx(f,u-.035,u+.035,0,1.78,z+.96,z+1.03,IRON,'metal')
            for i in range(7):
                d=.18+i*.25
                f.poly([(u,-d,z),(u,-d-.035,z),(u,-d-.035,z+1),(u,-d,z+1)][::1 if u==a else -1],'metal',IRON)
        for h in (.08,.95):
            bx(f,a,b,1.7,1.77,z+h,z+h+.065,IRON,'metal')
        for j in range(27):
            u=a+.05+j*.2
            q(f,u-.022,u+.022,z,z+1,1.74,IRON,'metal')
        for u in (a+.035,x,b-.035):
            bx(f,u-.04,u+.04,1.68,1.76,z,z+1,IRON,'metal')


def court_doors(f, x):
    """Pale aluminium storefront leaves below a glazed transom."""
    def section(a, b, low, high, front, color=SASH):
        bx(f, x+a, x+b, -.52, front, low, high, color, 'metal')

    section(-1.17,1.17,.122,.164,-.16,'#85827a')
    section(-1.2,1.2,2.26,2.38,-.245)
    for side in (-1,1):
        c = side*.527
        section(2*c-.055,2*c+.055,.165,2.253,-.28)
        section(2*c-.04,2*c+.04,2.39,3.02,-.335)
        q(f,x+c-.49,x+c+.49,.17,2.26,-.495,'#2c3d41','glass')
        for u in (c-.46,c+.46):
            section(u-.035,u+.035,.166,2.254,-.337)
        section(c-.425,c+.425,.17,.362,-.33)
        section(c-.425,c+.425,2.126,2.254,-.33)
        section(c-.41,c+.41,1.018,1.105,-.318)
        section(c-.4,c+.4,.182,.32,-.316,'#87857e')
        for u in (c-.336,c+.336):
            section(u-.038,u+.038,1.024,1.098,-.19,IRON)
        bx(f,x+c-.376,x+c+.376,-.22,-.157,1.032,1.087,SASH,'metal')
        section(c-.18,c+.18,2.142,2.233,-.226,'#6e7472')
        f.tube((x+c,.23,2.21),(x+1.53*c,.215,2.29),.018,n=6,slot='metal',color=IRON)
    section(1.13,1.255,1.067,1.31,-.24,IRON)
    q(f,x+1.151,x+1.226,1.244,1.26,-.23,'#b4c19c','lit_glass')


def haunch(f, u, side):
    """Round the inside corner where a narrow post carries the deep beam."""
    points = [(u+side*.31*(1-math.cos(i*math.pi/10)),2.803+.31*math.sin(i*math.pi/10))
              for i in range(6)]
    for (a,z),(b,h) in zip(points,points[1:]):
        f.poly([(a,-.084,z),(a,.627,z),(b,.627,h),(b,-.084,h)][::side],'concrete',CRETE)
        f.poly([(u,-.084,3.116),(a,-.084,z),(b,-.084,h)][::side],'concrete',CRETE)


def lobby(f,L,n,entry,lod):
    # Recess behind the columns, with high transoms over the blue infill.
    q(f,0,L,-1.35,BASE,-.63,BLUE,'metal_panel')
    f.poly([(0,0,BASE),(0,.63,BASE),(L,.63,BASE),(L,0,BASE)],'concrete',CRETE)
    for x in (.025,L-.025):
        f.poly([(x,0,-1.35),(x,.63,-1.35),(x,.63,BASE),(x,0,BASE)][::1 if x<1 else -1],'concrete',CRETE)
    if lod:
        return
    if entry:
        for d in (1.58,3.04):
            a,b=L/2+.98,L/2+10.24
            for j in range(7):
                u=a+(b-a)*j/6
                bx(f,u-.026,u+.026,d-.025,d+.025,-.86,.96-j*.094,IRON,'metal')
            for h in (.54,.96):
                f.tube((a,-d,h),(b,-d,h-.564),.035,n=6,slot='metal',color=IRON)
        slab=Mesh()
        slab.extrude([(a,-1.24),(b,-1.24),(b,-.444),(a,.12)],1.47,3.15,'concrete','#aba695')
        f.add(slab,yaw=-math.pi/2)
        bx(f,a-2,a,1.33,3.16,-1.35,.12,'#aba695','concrete')
    pitch=L/n
    for j,x in enumerate(bays(L,n)):
        a,b=x-pitch/2+.14,x+pitch/2-.14
        bx(f,max(.042,a-.24),a+.04,-.65,.09,-1.34,BASE-.12,CRETE,'concrete','d')
        # Split the high glazing over each panel and return the sill to the pier.
        for u in (x-.24*pitch, x+.24*pitch):
            bx(f,u-.029,u+.029,-.62,-.513,2.267,3.016,SASH,'metal','bdu')
        bx(f,a+.057,b-.105,-.63,-.452,2.17,2.252,SASH,'metal')
        bx(f,a+.056,b-.107,-.64,-.472,3.025,3.115,IRON,'metal')
        if j:
            haunch(f, a+.04, 1)
            haunch(f, a-.24, -1)
            bx(f,a-.27,a+.071,-.68,.125,-.15,.19,'#9f9788','concrete','d')
        if not entry or abs(j-n//2)>=2:
            bx(f,a+.052,b-.109,-.64,-.487,.135,.245,'#777871','block')
            for u in (x-.64,x+.64):
                bx(f,u-.014,u+.014,-.632,-.595,.249,2.153,'#363f48','metal','bdu')
        q(f,a,b,2.26,3.02,-.61,'#293335','glass')
        if entry and abs(j-n//2)<2:
            q(f,a,b,.2,2.15,-.57,'#354048','glass')
            bx(f,x-.165,x+.165,-.45,-.12,3.166,3.262,IRON,'metal')
            bx(f,x-.13,x+.13,-.42,-.15,3.145,3.162,'#e1d8b7','lit_glass')
            if j!=n//2:
                bx(f,a+.1,b-.17,-.62,-.38,.154,.256,CRETE,'concrete')
                bx(f,a+.1,b-.17,-.602,-.44,1.02,1.077,IRON,'metal')
            for u in (a+.08,b-.08,x):
                bx(f,u-.04,u+.04,-.61,-.48,.17,3.04,IRON,'metal')
            if j==n//2:
                court_doors(f,x)
                bx(f,a,b,-.61,1.34,-1.37,.12,'#a5a099','concrete')
                # Exit panel on the beam, plain red with a pale border.
                bx(f,x-.29,x+.29,.10,.143,3.14,3.301,SASH,'metal')
                q(f,x-.264,x+.264,3.158,3.282,.15,'#94463c','paint')
        elif j==0:
            louvre(f,x,1.34,.69,1.55)
            bx(f,x-.77,x+.77,-.63,0,.56,1.69,BLUE,'metal')
    bx(f,L-.27,L-.045,-.68,.08,-1.35,BASE-.14,CRETE,'concrete','d')


def rooms(f,L,lod,stack=None,entry=False):
    # The dark vertical slots are pairs of separate narrow sash in pale panels.
    start = 5.45 if stack=='left' else 0
    end = L-5.45 if stack=='right' else L
    n = round((end-start)/4.12)
    centers = [start+x for x in bays(end-start,n)]
    lobby(f,L,max(3,round(L/4.2)),entry,lod)
    if stack:
        x=2.72 if start else L-2.72
        balcony(f,x,lod)
        a,b=(0,start) if start else (end,L)
        q(f,a,b,BASE,DECK,-.16,'#38454d','glass')
        for u in bays(b-a,5):
            q(f,a+u-.06,a+u+.06,BASE,DECK,-.1,SASH,'metal')
    if lod:
        q(f,start,end,BASE,DECK,0,COURT[0])
        for x in centers:
            q(f,x-.81,x+.81,BASE,DECK,.025,CRETE,'concrete')
    for k in range(6):
        z = BASE+k*FLOOR
        if lod:
            q(f,0,L,z-.16,z+.045,.09,CRETE,'concrete')
            for x in centers:
                q(f,x-.61,x+.61,z+.75,z+2.62,.05,GLASS[k%4],'glass')
            continue
        bx(f,0,L,-.19,.095,z-.16,z+.045,CRETE,'concrete','blr')
        prev=start
        for j,x in enumerate(centers):
            a,b=x-.83,x+.83
            q(f,prev,a,z,z+FLOOR,0,COURT[(j+k//3)%3])
            prev=b
            q(f,a,b,z,z+FLOOR,-.17,SASH,'metal_panel')
            for u in (a,b):
                f.poly([(u,0,z),(u,.17,z),(u,.17,z+FLOOR),(u,0,z+FLOOR)][::1 if u==a else -1],'concrete',CRETE)
            for side in (-1,1):
                u=x+side*.408
                q(f,u-.322,u+.322,z+.79,z+2.56,-.145,GLASS[(j+side+k)%4],'glass')
                q(f,u-.322,u+.322,z+1.64,z+1.7,-.13,SASH,'metal')
                if (j*5+k+side)%4:
                    q(f,u-.31,u+.31,z+1.75+(j%3)*.18,z+2.55,-.12,'#b8b9b1','paint')
            bx(f,x-.082,x+.082,-.17,.055,z+.045,z+2.64,CRETE,'concrete','bdu')
        q(f,prev,end,z,z+FLOOR,0,COURT[k%3])
    bx(f,0,L,-.22,.15,19.81,DECK+.12,CRETE,'concrete','blr')


def stair(g,s,lod):
    # Projecting blade walls stand just above the concrete head of the stairs.
    x=-8.27
    y=s*67.55
    t=s*72.13
    for u in (x-1.31,x+1.31):
        g.box(u-.11,u+.11,min(y,t),max(y,t),-1.32,21.12,'brick',BRICK[1],'d')
    g.box(x-1.21,x+1.21,min(y,t)+.03,max(y,t)-.03,20.87,21,'roof_membrane','#726f68')
    def front(f,L):
        q(f,0,L,-1.32,20.94,-.16,CRETE,'concrete')
        bx(f,.54,L-.54,-.15,.01,.06,2.16,'#bfb8a7','metal')
        if not lod:
            q(f,.71,.94,.55,1.92,.025,IRON,'glass')
            for u in (.5,L-.5):
                bx(f,u-.041,u+.041,-.14,.07,.04,2.17,SASH,'metal')
            bx(f,.45,L-.45,-.13,.08,2.17,2.27,SASH,'metal')
            bx(f,.44,L-.44,-.14,.38,-.135,.052,CRETE,'concrete')
            bx(f,1.57,1.62,.015,.098,.93,1.24,IRON,'metal')
            bx(f,.76,1.64,.014,.048,.08,.27,'#949084','metal')
            bx(f,.62,.96,.023,.1,2.017,2.116,'#85847a','metal')
            lamp(f,1.22,2.55)
        for k in range(6):
            z=BASE+.55+k*FLOOR
            q(f,.02,L-.02,z,z+1.25,-.12,SASH,'metal')
            q(f,.09,L-.09,z-1.43,z-.05,-.13,'#ccc7bf','concrete')
            if not lod:
                q(f,.81,1.59,z+.53,z+.59,-.07,SASH,'metal')
                q(f,.81,1.59,z+.6,z+1.19,-.08,'#c6c5b6','paint')
            for j in range(3):
                q(f,j*.8+.06,j*.8+.76,z+.06,z+1.2,-.09,GLASS[j],'glass')
    face(g,(x+s*1.2,t),(x-s*1.2,t),front)


def build(b,lod,m,pieces):
    g=Mesh()
    def long(x,a,b,stack=None,entry=False):
        face(g,(x,a),(x,b),lambda f,L:rooms(f,L,lod,stack,entry))
    def end(y,a,b,glazed=False):
        def draw(f,L):
            q(f,0,L,-1.35,DECK,0,BRICK[0])
            if not glazed:
                for low in (.27,L-4.98):
                    q(f,low,low+4.71,.04,2.29,.025,BLUE,'metal_panel')
                    q(f,low,low+4.71,2.35,3.05,.025,GLASS[0],'glass')
                    bx(f,low,low+4.71,0,.11,3.05,3.32,CRETE,'concrete')
            bx(f,0,L,0,.13,19.82,20.21,CRETE,'concrete','blr')
            if glazed:
                for k in range(6):
                    z=BASE+k*FLOOR
                    q(f,L-.99*5,L-.25,z+.17,z+2.56,.035,SASH,'metal')
                    for j in range(4):
                        a=L-4.84+j*1.13
                        q(f,a,a+1.02,z+.31,z+2.42,.055,GLASS[j],'glass')
                if not lod:
                    bx(f,1.1,1.8,0,.12,7.4,10.2,'#782732','metal_panel')
            elif not lod:
                louvre(f,L*.24,1.5,1.16,1.92)
        face(g,(a,y),(b,y),draw)
    for s in (-1,1):
        # The offset outer blocks overlap the inboard bars in plan by 8 m.
        def roof(a,b,c,d):
            c,d=sorted((s*c,s*d))
            g.poly([(a,c,DECK),(b,c,DECK),(b,d,DECK),(a,d,DECK)],'roof_membrane','#83817c')
        roof(-14.85,-1.64,30.12,67.55)
        roof(-1.64,1.57,30.12,38.31)
        roof(1.57,14.93,1,38.31)
        long(-14.85,67.55 if s>0 else -30.12,30.12 if s>0 else -67.55,'right' if s>0 else 'left')
        long(-1.64,*sorted((s*38.31,s*67.55)))
        long(1.57,max(s,s*30.12),min(s,s*30.12),entry=True)
        long(14.93,*sorted((s,s*38.31)),'right' if s>0 else 'left')
        end(s*67.55,*((-1.64,-14.85) if s>0 else (-14.85,-1.64)))
        end(s*38.31,*((14.93,-1.64) if s>0 else (-1.64,14.93)),True)
        end(s*30.12,*((-14.85,1.57) if s>0 else (1.57,-14.85)),True)
        stair(g,s,lod)
        plant(g,-3.65,s*33,DECK,2.15,3.22,1.33,lod)
        if not lod:
            for x,y in ((-5,45),(3.4,23),(4.6,32),(7.2,37)):
                g.tube((x,s*y,20.04),(x,s*y,21.04),.21,n=8,slot='metal',color='#787570')
    for y in (-1,1):
        for a,b in ((1.57,6.5),(13.8,14.93)):
            face(g,(a if y>0 else b,y),(b if y>0 else a,y),
                 lambda f,L:q(f,0,L,-1.35,DECK,0,BRICK[1]))
    g.box(6.5,13.8,-1,1,-1.3,20.01,'metal_panel','#74736a','dfb')
    # A compact high return above the north bar is separate from the deck.
    g.box(6.44,7.87,11.5,13.3,20.05,23.55,'brick',BRICK[2],'d')
    g.box(6.35,7.96,11.41,13.39,23.55,23.74,'metal',IRON,'d')
    m.add(g,yaw=math.radians(13.05))
