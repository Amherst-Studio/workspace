"""Hadley Senior Center. Local X south along the drop-off, Y east.
MEASURED 2024 3DEP transverse hall, long rear ridge, cupolas and shed dormers.
FOUND https://www.edmstudiocreates.com/project/hadleyseniorcenter/
West and south bays, entrance, metal roofs, porch and service yard.
INFERRED dimensions of joinery and pockets. MADE UP north and east fenestration.
"""
from math import pi
from mesh import Mesh
from letters import sign

NAME = 'hadley_senior_center'
IDS = ['ma-110472_899746']
IVORY, HONEY, ROOF = '#faf8ee', '#fae0c4', '#e1d6ca'
STONE, DARK = '#886e5b', '#39332e'


def build(b,lod,m,pieces):
    a=Mesh()
    def wall(x,y,angle,L,H,bays,colour=HONEY,skirt=False):
        w=Mesh()
        def panel(u,v,z,h):
            if v-u<.001 or h-z<.001:return
            if lod:
                w.poly([(u,0,z),(v,0,z),(v,0,h),(u,0,h)],'clapboard',colour)
            else:
                w.box(u,v,0,.18,z,h,'clapboard',colour,skip='bud'+('l' if u==0 else '')+('r' if v==L else ''))
            if skirt and z<0:
                w.box(u,v,-.065,-.005,-1.1,min(.73,h),'stone',STONE,skip='blrd')
        def trim(u,v,z,h,d=.075):
            w.box(u,v,-d,.025,z,h,'paint',IVORY,skip='b')
        end=0
        for c,width,z,h,n in bays:
            u,v=c-width/2,c+width/2
            assert u>=end and v<=L and h<H,(L,c)
            panel(end,u,-1.2,H)
            panel(u,v,-1.2,z)
            panel(u,v,h,H)
            end=v
            col='#374443' if n else IVORY
            w.poly([(u,.115,z),(v,.115,z),(v,.115,h),(u,.115,h)],'glass' if n else 'paint',col)
            if lod: continue
            trim(u-.11,u+.055,z-.04,h+.105)
            trim(v-.055,v+.11,z-.04,h+.105)
            trim(u+.055,v-.055,h-.06,h+.105)
            trim(u-.14,v+.14,z-.055,.142 if skirt and z<.3 else z+.035,.11)
            if n:
                for j in range(1,n):
                    t=u+width*j/n
                    trim(t-.053,t+.053,z+.04,h-.06,.045)
                for j in range(n):
                    t=u+(j+.5)*width/n
                    w.box(t-.015,t+.015,.046,.117,z,h,'paint',IVORY,skip='b')
                for k in ([.52,.81] if z<.3 else [.52,.79]):
                    t=z+k*(h-z)
                    w.box(u,v,.03,.11,t-.026,t+.026,'paint',IVORY,skip='b')
        panel(end,L,-1.2,H)
        if not lod:
            trim(0,.14,-.1,H-.19)
            trim(L-.14,L,-.1,H-.19)
            trim(0,L,H-.18,H,.105)
        a.add(w,(x,y,0),angle)

    def gable(cx,y,r,e,h,back=False):
        p=[(cx-r,y,e),(cx+r,y,e),(cx,y,h)]
        a.poly(p[::-1] if back else p,'clapboard',HONEY)

    def pitched(x0,x1,c,r,e,h,turned=False):
        w=Mesh()
        w.extrude([(c-r,e-.14),(c,h-.14),(c+r,e-.14),(c+r,e),(c,h),(c-r,e)],x0,x1,'roof_seam',ROOF)
        if not lod:
            for x in (x0-.034,x1+.034):
                w.extrude([(c-r,e-.24),(c,h-.24),(c+r,e-.24),(c+r,e-.035),(c,h-.035),(c-r,e-.035)],x-.024,x+.024,'paint',IVORY)
            for s in (-1,1):
                q=c+s*r
                for j in range(int((x1-x0)/.48)):
                    t=x0+.22+j*.48
                    w.tube((t,c,h+.009),(t,q,e+.009),.021,n=4,slot="metal",color="#b0a89e")
                w.box(x0+.012,x1-.012,q-.055,q+.055,e-.18,e-.015,'paint',IVORY)
        a.add(w,yaw=pi/2 if turned else 0)

    # Rear rooms have a much shallower pitch than the transverse hall.
    pitched(-9,21.5,0,12.85,3.51,7.23,True)
    wall(-12.1,20.9,-pi/2,29.2,3.58,[(c,1.55,.9,2.53,2) for c in (2,6,10,16,20,24)])
    wall(12.1,-8.2,pi/2,29.1,3.58,[(1.85,.94,1.53,2.49,1),(4,.94,1.53,2.49,1),
         (6.15,.94,1.53,2.49,1),(9.8,1.13,.12,2.28,0),(12,1,.9,2.58,0),(15,1,.9,2.58,0),
         (18,1.08,.12,2.38,1),(20.6,1.12,1,2.6,1),(25.4,3.55,.91,2.58,3)])
    wall(12.1,20.9,pi,24.2,3.6,[(3,2.8,.86,2.57,3),(9,1.05,.13,2.26,0),(14,2,.9,2.5,2),(20,2,.9,2.5,2)])
    gable(0,20.9,12.1,3.6,7.13,True)
    for y in (-3.15,6.05,15.42):
        a.box(-1.23,1.23,y-1.22,y+1.22,6.72,8.36,'paint',IVORY)
        for j in range(4):
            w=Mesh()
            w.poly([(-1.78,-1.78,8.3),(1.78,-1.78,8.3),(0,0,9.23)],'roof_seam',ROOF)
            if not lod:
                for k in range(6):
                    z=7.39+k*.125
                    w.box(-.99,.99,-1.27,-1.21,z,z+.064,'metal','#8a7964')
            a.add(w,(0,y,0),j*pi/2)

    pitched(-13.1,15.83,-10.72,4.83,5.34,9.03)
    wall(-12.35,-15.02,0,27.45,5.5,[(2,1.24,.9,2.6,1),(5,1.24,.9,2.6,1),
         (8,1.24,.9,2.6,1),(12.75,.85,.94,2.6,1),(15.12,2.9,.16,2.77,4),
         (18.2,.88,.9,2.6,1),(20.77,1.83,.91,2.63,2),(23.57,1.83,.91,2.63,2),(26.14,1.7,.91,2.63,2)],IVORY,True)
    for s,x in [(-1,-12.35),(1,15.1)]:
        wall(x,-10.72-s*4.3,s*pi/2,8.6,5.51,[(4.3,5.8,.75,4.66,3)])
        w=Mesh()
        w.poly([(-4.3,0,5.51),(4.3,0,5.51),(0,0,8.96)],'clapboard',HONEY)
        a.add(w,(x,-10.72,0),s*pi/2)
    wall(15.1,-6.42,pi,3,5.46,[(1.5,1.22,.93,2.54,1)])
    # Projecting sign gable.
    pitched(-24,-12,6.02,6.1,3.57,6.71,True)
    wall(-11.57,-23.12,0,11.1,3.77,[(c,1.29,.84,2.88,1) for c in (2,5.55,9.1)])
    wall(-.47,-23.12,pi/2,8.1,3.72,[(1.54,1.32,.88,2.9,1),(5.83,1.2,1,2.67,1)])
    wall(-11.57,-15.02,-pi/2,8.1,3.72,[(2,1.28,.88,2.9,1),(5.9,1.28,.88,2.9,1)])
    gable(-6.02,-23.12,5.55,3.77,6.56)
    a.box(-7.86,-4.18,-23.23,-23.11,4.06,5.07,'paint',IVORY)
    for text,z in [('HADLEY',4.61),('SENIOR CENTER',4.18)]:
        sign(a,text,-6.02,-23.24,z,.29,depth=.02,color=DARK,lod=lod)

    for u,v,n in [(-1.8,3.5,3),(4.92,11.02,5)]:
        a.extrude([(-15.43,5.28),(-12.25,7.78),(-15.43,7.15)],u,v,'clapboard',HONEY)
        a.extrude([(-15.94,7.08),(-12.15,7.83),(-12.15,7.94),(-15.94,7.19)],u-.18,v+.18,'roof_seam',ROOF)
        a.box(u+.29,v-.29,-15.49,-15.41,5.6,6.8,'paint',IVORY)
        for k in range(n):
            c=u+.4+(k+.5)*(v-u-.8)/n
            r=(v-u-.8)/n/2-.07
            a.box(c-r,c+r,-15.51,-15.48,5.73,6.69,'glass','#384446')
    a.extrude([(-22.42,2.79),(-14.8,4.32),(-14.8,4.46),(-22.42,2.93)],-.45,15.4,'roof_seam',ROOF)
    pitched(-23.25,-16.7,-2.88,2,3.08,4.09,True)
    for x in (.82,4.95,8.15,11.35,14.55):
        a.box(x-.11,x+.11,-21.82,-21.6,-.21,3.01,'paint',IVORY)
    # Fill the east attic return where the lower roof dies into the hall.
    a.poly([(12.1,-6.42,3.48),(-12.35,-6.42,3.48),(-12.35,-6.42,5.54),(12.1,-6.42,5.54)],'clapboard',HONEY)
    a.poly([(-12.1,-6.42,-1.1),(-12.35,-6.42,-1.1),(-12.35,-6.42,3.48),(-12.1,-6.42,3.48)],'clapboard',HONEY)
    a.poly([(.97,-23.13,2.9),(4.79,-23.13,2.9),(2.88,-23.13,3.95)],"paint",IVORY)
    a.box(-.42,15.39,-22.47,-22.39,2.71,2.92,'paint',IVORY)
    a.box(-.38,15.31,-21.84,-21.52,2.61,2.84,'paint',IVORY)
    # West lip follows the game survey. Carry the same crossfall up the
    # approach, then hold the last 1.70 m level in the direction of travel.
    grade = [(-.45,-.114),(4.2,-.114),(8,-.117),(12,-.129),(15.18,-.163)]
    rows = [(-22.21,0),(-16.65,.264),(-14.95,.264)]
    def concrete(*vertices):
        a.poly(vertices,'concrete','#d7caba')

    for (u,h),(v,k) in zip(grade,grade[1:]):
        for (y,z),(Y,Z) in zip(rows,rows[1:]):
            concrete((u,y,h+z),(v,y,k+z),(v,Y,k+Z),(u,Y,h+Z))
        concrete((u,-22.21,-.32),(v,-22.21,-.32),(v,-22.21,k),(u,-22.21,h))
        concrete((v,-14.95,-.32),(u,-14.95,-.32),(u,-14.95,h+.264),(v,-14.95,k+.264))
        concrete((u,-14.95,-.32),(v,-14.95,-.32),(v,-22.21,-.32),(u,-22.21,-.32))
    for x,h in (grade[0],grade[-1]):
        for (y,z),(Y,Z) in zip(rows,rows[1:]):
            side = [(x,y,-.32),(x,Y,-.32),(x,Y,h+Z),(x,y,h+z)]
            concrete(*(side if x>0 else side[::-1]))
    if not lod:
        for x in (.82,4.95,8.15,11.35,14.55):
            a.box(x-.145,x+.145,-21.85,-21.57,-.18,.085,'paint',IVORY)
            for s in (-1,1):
                if (x==.82 and s<0) or (x==14.55 and s>0):continue
                a.tube((x,-21.73,1.97),(x+s*.66,-21.73,2.66),.085,n=4,slot='wood',color=IVORY)
        for x in (2.72,3.03):
            a.tube((x,-15.16,.94),(x,-15.16,1.47),.023,n=8,slot='metal',color=DARK)
            for z in (.95,1.46):
                a.tube((x,-15.16,z),(x,-14.9,z),.021,n=8,slot='metal',color=DARK)
        a.box(1.44,4.23,-15.14,-14.9,2.24,2.32,'paint',IVORY)
        a.box(1.39,4.19,-15.32,-14.98,.128,.158,'metal','#a69985')
        for x in (2.52,3.24):
            a.box(x-.23,x+.23,-15.19,-15.1,2.13,2.23,'metal','#8e8981')
        for x in (4.91,7.23,10,12.84):
            a.tube((x,-15.01,2.47),(x,-15.35,2.47),.042,n=8,slot='metal',color=DARK)
            a.tube((x,-15.32,2.34),(x,-15.32,2.5),.15,.054,n=10,slot='metal',color=DARK)
            a.tube((x,-15.32,2.28),(x,-15.32,2.34),.063,n=8,slot='lit_glass',color='#ffe2ab')
        for x in (8.42,11.54):
            for j in range(4):
                z=.66+j*.09
                a.box(x-.92,x+.92,-15.45,-15.37,z,z+.076,'wood','#ab6430')
            for j in range(4):
                y=-15.89+j*.12
                a.box(x-.91,x+.91,y,y+.103,.54,.6,'wood','#b77941')
            for s in (-1,1):
                t=x+.74*s
                for y in (-15.82,-15.43):
                    a.box(t-.032,t+.032,y-.036,y+.036,.075,.84,'metal',DARK)
                a.box(t-.04,t+.04,-15.93,-15.34,.8,.85,'metal',DARK)
        for u,v,n in [(-1.8,3.5,3),(4.92,11.02,5)]:
            for k in range(n):
                c=u+.4+(k+.5)*(v-u-.8)/n
                r=(v-u-.8)/n/2-.07
                a.box(c-.02,c+.02,-15.55,-15.5,5.73,6.69,'paint',IVORY)
                a.box(c-r,c+r,-15.56,-15.51,6.38,6.42,'paint',IVORY)
            a.box(u-.17,v+.17,-15.98,-15.91,7,7.17,'paint',IVORY)
        a.box(15.11,15.23,-13.72,-7.72,2.55,3.13,'paint',IVORY)
        for y in (-12.66,-10.72,-8.78):
            a.tube((15.2,y,2.94),(15.6,y,3.07),.036,n=8,slot='metal',color=DARK)
            a.tube((15.6,y,2.88),(15.6,y,3.08),.18,.045,n=10,slot='metal',color=DARK)
        for c in (3.8,6.8):
            for j in range(14):
                h=1+j*.107
                a.box(12.12,12.18,c-.4,c+.4,h,h+.052,'metal','#ad997f')
        for y in (1.6,9.8):
            a.box(12.11,12.35,y-.66,y+.66,-.2,.108,'concrete','#b9b1a2')
            a.box(12.12,12.21,y+.28,y+.38,.99,1.08,'metal',DARK)
        for x,y in [(-2,-2),(-3,10),(4.4,10),(4.9,10.4),(4.5,11.2)]:
            z=7.23-.29*abs(x)
            a.tube((x,y,z-.15),(x,y,z+.52),.11,n=10,slot='metal',color='#88837d')
            a.tube((x,y,z+.5),(x,y,z+.61),.15,n=10,slot='metal',color='#99948e')
        # Standing seams cast narrow shadows along each fall.
        for j in range(33):
            x=-.38+j*.48
            a.tube((x,-22.4,2.944),(x,-14.84,4.464),.021,n=4,slot='metal',color='#a99f94')
        for x in (-7.14,-6.02,-4.9):
            a.tube((x,-23.1,5.37),(x,-23.59,5.54),.031,n=7,slot='metal',color=DARK)
            a.tube((x,-23.59,5.35),(x,-23.59,5.55),.15,.039,n=10,slot='metal',color=DARK)
        for x in (-.35,-11.68):
            a.box(x-.05,x+.05,-22.93,-22.8,-.21,3.66,'metal',IVORY)
        for x in (12.23,-12.23):
            for y in (1,20.54):
                a.box(x-.061,x+.061,y-.064,y+.064,.12,3.56,'metal',IVORY)
        for y in (-6.35,-4.2,-2.05):
            a.box(12.105,12.21,y-.64,y+.64,-.6,.74,'stone',STONE)
        for y in (1.6,9.8):
            a.box(12.14,12.27,y-.17,y+.17,2.68,2.88,'metal',DARK)
            a.box(12.18,12.25,y-.13,y+.13,2.6,2.69,'lit_glass','#f4dfb1')
        for z in (1.05,1.32,1.59):
            a.box(12.12,12.32,2.71,2.98,z,z+.19,'metal','#8c8882')
        for x in (1.52,2.16,2.88,3.6,4.16):
            a.box(x-.039,x+.039,-15.09,-14.97,.21,2.23,'paint',IVORY)
        a.box(1.49,4.15,-15.1,-15.025,.15,.31,'metal',IVORY)
        for x in (.94,4.85):
            a.box(x-.11,x+.11,-15.19,-15.02,.11,.79,'stone',STONE)
    m.add(a,yaw=-pi/2)
