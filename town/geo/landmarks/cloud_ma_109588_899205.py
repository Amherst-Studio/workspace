"""Pale green pediment facing the common. Recessed north return on the ell."""
from math import pi, sin, cos

NAME = 'common_pediment'
IDS = ['ma-109588_899205']


def build(b, lod, m, pieces):
    sage, cream, ash = '#d1dcd7', '#e5e3d8', '#84988d'
    slate, stone = '#908682', '#7c776b'
    box = m.box
    # High east volume. The ridge sits south of the middle of the pediment.
    box(-.55,11.02,-4.91,4.66,-.44,.335,'stone',stone)
    m.extrude([(-4.91,.335),(4.66,.335),(4.66,6.02),(-.75,8.86),(-4.91,6.68)],
              -.55,11.02,'clapboard',sage)
    for y,eave in ((-5.29,6.55),(5,5.99)):
        m.extrude([(-.75,9),(y,eave),(y,eave-.155),(-.75,8.845)],
                  -.87,11.41,'roof_asphalt',slate)
        box(-.92,11.46,y-.047,y+.047,eave-.19,eave+.01,'paint',ash)
        m.extrude([(-.75,9.01),(y,eave+.01),(y,eave-.24),(-.75,8.76)],
                  11.39,11.48,'wood',sage)
        w = -4.91 if y<0 else 4.66
        box(-.66,11.19,w-.21,w+.21,eave-.30,eave-.135,'paint',ash)
        box(-.63,11.21,w-.24,w+.24,eave-.19,eave-.11,'paint',cream)
        if not lod:
            for j in range(37):
                x = -.44+j*.315
                box(x,x+.094,w-.26,w+.26,eave-.37,eave-.195,'wood',sage)
        for x in (-.49,10.96):
            box(x-.096,x+.096,w-.072,w+.072,.29,eave-.26,'wood',ash)

    # Southern slope turns into a shallower shed run north of the ell ridge.
    for left,right,n in [(-10.55,-5.05,5.98),(-5.05,-.55,4.66)]:
        z = 4.45-.294*n
        box(left,right,-4.93,n,-.43,.29,'stone',stone)
        m.extrude([(-4.93,.29),(n,.29),(n,z-.13),(0,4.32),(-1.91,5.55),(-4.93,3.55)],
                  left,right,'clapboard','#bfd0bb')
        m.extrude([(0,4.45),(n+.18,z-.053),(n+.18,z-.184),(0,4.32)],
                  left,right,'roof_asphalt','#807972')
        box(left+.012,right-.012,n,n+.21,z-.23,z-.055,'wood',ash)
    for y,h in ((-5.25,3.47),(0,4.45)):
        m.extrude([(-1.91,5.68),(y,h),(y,h-.13),(-1.91,5.55)],
                  -10.76,-.54,'roof_asphalt','#81786f')
    box(-10.79,-.57,-5.27,-5.18,3.27,3.47,'wood',ash)
    box(5.17,6.19,-1.42,-.12,8.44,10.06,'brick','#895846')
    box(5.11,6.25,-1.48,-.06,10.06,10.18,'brick','#99614e')
    box(5.25,6.11,-1.36,-.18,10.18,10.20,'metal','#594941')

    def panel(wall,u,v,low,high,color,depth,base=0,material='paint'):
        axis,y = wall
        if axis=='east':
            box(y+base,y+depth,u,v,low,high,material,color,skip='l')
        elif axis=='west':
            box(y-depth,y-base,u,v,low,high,material,color,skip='r')
        elif axis=='north':
            box(u,v,y+base,y+depth,low,high,material,color,skip='f')
        else:
            box(u,v,y-depth,y-base,low,high,material,color,skip='b')

    east = ('east',11.02)
    south = ('south',-4.91)
    def light(wall,x,z,h=1.6,w=.83):
        def paint(*args):
            panel(wall,*args)
        a,c = x-w/2,x+w/2
        paint(a,c,z,z+h,'#49504d',.017,0,'glass')
        paint(a-.088,c+.088,z-.074,z,cream,.145)
        if lod:
            return
        paint(a-.073,c+.073,z+h,z+h+.078,cream,.108)
        for u in (a,c):
            paint(u-.047,u+.047,z,z+h,cream,.112)
        for j in range(1,4):
            t = z+j*h/4
            paint(a+.048,c-.048,t-.012,t+.012,cream,.063 if j==2 else .043,.017)
        for u in (x-w/6,x+w/6):
            paint(u-.012,u+.012,z,z+h,cream,.051,.017)
    for y in (-2.93,-.17,2.97):
        light(east,y,4.03,1.54)
        if y<1:
            light(east,y,1.04)
    for x in (.83,3.04,5.48,7.88,9.86):
        light(south,x,4.03)
        if x!=5.48:
            light(south,x,1.04)
    for x in (-9.31,-6.94,-3.85,-1.72):
        light(('south',-4.93),x,.95,1.37,.72)
    for x in (1.03,3.48,7.4,9.62):
        for z in (1.08,3.93):
            light(('north',4.66),x,z,1.39)
    for x,n in ((-9.16,5.98),(-6.68,5.98),(-2.45,4.66)):
        light(('north',n),x,.92,1.11)
    light(('west',-10.55),-1.97,1.08,1.28)
    # Horizontal cornice and lunette with radial dividers.
    panel(east,-5.08,4.85,5.89,6.04,ash,.34)
    panel(east,-5.12,4.87,6.04,6.12,cream,.386)
    def arch(a,r):
        return (11.106,-.59+r*cos(a),6.26+r*sin(a))
    count = 12 if lod else 24
    for j in range(count):
        a,c = pi*j/count,pi*(j+1)/count
        m.poly([arch(0,0),arch(a,.83),arch(c,.83)],'glass','#394942')
        m.tube(arch(a,.86),arch(c,.86),.058,n=5,slot='paint',color=ash,caps=False)
        if j and j%(count//6)==0:
            m.tube(arch(0,0),arch(a,.83),.019,n=4,slot='paint',color=ash,caps=False)
    panel(east,-1.58,.4,6.16,6.26,ash,.15)

    # Deeply trimmed east door and separate projecting south entrance.
    box(4.42,6.50,-5.85,-4.91,-.38,2.97,'clapboard',sage)
    box(4.24,6.68,-6.04,-4.89,2.97,3.11,'paint',cream)
    m.extrude([(-6.04,3.11),(-4.91,3.11),(-4.91,3.56)],4.21,6.71,'roof_asphalt',slate)
    for wall,x,sill in ((east,2.97,.335),(('south',-5.85),5.46,.34)):
        def trim(*args):
            panel(wall,*args)
        trim(x-.51,x+.51,sill,2.61,'#4c4439',.047,0,'wood')
        trim(x-.51,x+.51,2.61,2.89,'#374540',.045,0,'glass')
        for d in (-1,1):
            u = x+d*.604
            trim(u-.092,u+.092,sill,2.9,cream,.167)
            trim(u-.113,u+.113,2.76,2.89,ash,.203)
            if not lod:
                for z in (.51,1.19,1.93):
                    trim(x+d*.056,x+d*.424,z,z+.50,'#5a4c3c',.071,.047,'wood')
        trim(x-.79,x+.79,2.89,2.966,cream,.211)
        trim(x+.39,x+.45,1.28,1.45,'#ae9055',.138,.047,'metal')
        levels = (.335,.174) if wall==east else (.34,.175,.01)
        for j,z in enumerate(levels):
            trim(x-.81,x+.81,-.29,z,stone,(.76,1.08,1.4)[j],(0,.76,1.08)[j],'stone')
    # Slim leaders turn out just above grade on the driveway side.
    for x in (-.29,10.82):
        m.tube((x,-5.16,.19),(x,-5.16,6.38),.054,n=6,slot="metal",color=ash)
        m.tube((x,-5.16,.19),(x,-5.39,.07),.054,n=6,slot="metal",color=ash)
    a = .032
    m.v = [(x*cos(a)-y*sin(a),y*cos(a)+x*sin(a),z) for x,y,z in m.v]
