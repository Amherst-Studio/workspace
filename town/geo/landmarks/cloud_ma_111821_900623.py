"""Arrowhead field edge ranch. Measured intersecting roofs (USGS).
MLS lawn and yard views establish brick recess, single garage, triplets
and back landing. Side openings and vent details inferred. See site notes.
"""
from math import pi
from mesh import Mesh

NAME = 'Arrowhead field edge'
IDS = ['ma-111821_900623']


def build(b,lod,m,pieces):
    q = Mesh()
    box = q.box
    trim,wallcoat,stone = '#f6f3e7','#f1e1ca','#9c9385'
    roof = '#d8d1c2'
    pane = '#374041'
    # Saw cuts in the front wall for the three-light and the green entry.
    box(-10.08,-5.16,-4.71,4.69,.12,2.93,'clapboard',wallcoat)
    box(-5.16,1.86,-3.52,4.7,.14,2.92,'clapboard',wallcoat)
    box(1.86,7.6,-4.84,4.72,.17,2.94,'clapboard',wallcoat)
    box(-10.1,-5.15,-4.72,4.7,-.68,.12,'concrete',stone)
    box(-5.15,1.86,-5.07,4.71,-.67,.096,'concrete',stone)
    box(1.86,7.61,-4.85,4.73,-.68,.17,'concrete',stone)
    for l,r in [(-5.16,-3.77),(-1.59,-.19),(.79,1.86)]:
        box(l,r,-3.74,-3.52,.096,3.19,'brick','#a87449')
    box(-3.77,-1.59,-3.74,-3.52,.096,1.04,'brick','#a76e44')
    box(-3.77,-1.59,-3.74,-3.52,2.46,3.19,'brick','#aa764b')
    box(-.19,.79,-3.74,-3.52,2.24,3.19,'brick','#95583f')

    def lights(x,y,z,w,h,n,angle=0):
        sash=Mesh()
        l,r=-w/2,w/2
        sash.box(l,r,0,.048,0,h,'glass',pane)
        for j in range(n+1):
            a=l+w*j/n
            sash.box(a-.039,a+.039,-.075,.064,-.02,h+.02,'paint',trim)
        for a in (0,h):
            sash.box(l-.067,r+.067,-.09,.054,a-.042,a+.042,'wood',trim)
        if not lod:
            sash.box(l-.08,r+.08,-.144,.06,-.087,-.04,'wood','#e9ddc8')
            if n==1:
                sash.box(l+.01,r-.01,-.044,.015,h*.49,h*.53,'wood',trim)
            for a in (l+.057,r-.057):
                sash.box(a-.013,a+.013,-.027,.016,.04,h-.04,'metal','#c9bdab')
        q.add(sash,(x,y,z),yaw=angle)

    lights(-2.68,-3.69,1.04,2.18,1.42,3)
    box(-.19,.79,-3.68,-3.56,.14,2.24,'wood','#215344')
    for x in (-.19,.79):
        box(x-.055,x+.055,-3.79,-3.64,.13,2.29,'paint',trim)
    box(-.25,.85,-3.8,-3.67,2.23,2.33,'paint',trim)
    box(-.28,.87,-3.93,-3.6,.096,.145,'metal','#ab9576')
    if not lod:
        box(-.09,.69,-3.7,-3.675,1.3,2.13,'glass','#243d3c')
        for j in range(3):
            box(-.08,.68,-3.735,-3.68,.26+j*.31,.5+j*.31,'wood','#284d3e')
        box(-.16,-.07,-3.79,-3.66,1.07,1.21,'metal','#b28e55')
        box(-.76,-.56,-3.9,-3.73,1.89,2.15,'lit_glass','#eed4a4')
        q.tube((-.66,-3.84,2.15),(-.66,-3.84,2.27),.165,.044,6,'metal','#504a40')
        for f in (0,.16):
            q.tube((-.055+f,-3.738,.32),(.49+f,-3.738,1.05),.027,n=6,slot='paint',color='#466956')
        box(-.75,-.57,-3.86,-3.73,.59,.74,'paint',trim)
    box(-.4,1,-5.12,-5.07,-.38,.096,'concrete',stone)
    box(-5.19,1.87,-5.05,-3.7,2.75,3.11,'paint',trim)
    for x in (-5.09,-3.88,-1.33):
        box(x-.064,x+.064,-5.02,-4.89,.085,2.8,'wood',trim)
    # Drive faces the single sectional door left of the brick.
    for a,b in [(-10.08,-9.21),(-6.29,-5.16)]:
        box(a,b,-4.91,-4.71,-.34,3.13,'clapboard',wallcoat)
    box(-9.21,-6.29,-4.91,-4.71,2.14,3.13,'clapboard',wallcoat)
    box(-9.21,-6.29,-4.83,-4.75,-.045,2.14,'paint','#e9e6df')
    for x in (-9.21,-6.29):
        box(x-.065,x+.065,-4.976,-4.79,-.047,2.2,'wood',trim)
    box(-9.3,-6.2,-4.99,-4.79,2.15,2.25,'wood',trim)
    if not lod:
        for j in range(4):
            for h in range(4):
                x=-9.095+h*.69
                z=.04+j*.525
                box(x,x+.61,-4.866,-4.82,z,z+.42,'paint',trim)
        box(-7.84,-7.66,-5,-4.89,2.4,2.56,'metal','#443d38')
    cx,half,wall,sill,level,toe=-7.75,1.5,-5.12,-4.78,-.041,[-.179,-.139,-.109]
    # Two strips keep the three surveyed toe elevations across the drive.
    for j in range(2):
        a = cx + (j-1)*half
        b = a + half
        outer = wall - 1.5
        lip = [(a,outer,toe[j]),(b,outer,toe[j+1])]
        slab = lip + [(b,sill,level),(a,sill,level)]
        q.poly(slab,'concrete',stone)
        for u,v in zip(slab,slab[1:]+slab[:1]):
            if u[0] == v[0] == cx:
                continue
            q.poly([(*u[:2],-.58),(*v[:2],-.58),v,u],'concrete',stone)

    # The back has four distinct groups between two different projections.
    for x,z,w,h,n in [(4.55,1.29,1.02,1.2,1),(1.51,1.49,.84,1,1),
                      (-1.03,1.4,1.27,1.1,2),(-3.31,1.04,1.84,1.46,2)]:
        lights(x,4.755,z,w,h,n,pi)
    if not lod:
        box(-4.29,6.25,4.696,4.748,-.39,.43,'concrete',stone)
    for x in (-2.45,1.22,4.37):
        lights(x,4.79,.16,.74,.25,1,pi)
    box(-10.07,-4.63,4.69,6.14,.32,3.13,'clapboard',wallcoat)
    box(-10.08,-4.62,4.7,6.155,-.59,.32,'concrete',stone)
    lights(-7.75,6.21,1.07,2.23,1.43,3,pi)
    for y in (-2.18,2.55):
        lights(-10.12,y,1.1,1,1.4,1,-pi/2)
    box(-5.74,-4.72,6.13,6.217,.32,2.42,'paint',trim)
    box(-5.64,-4.82,6.21,6.24,1.28,2.31,'glass',pane)
    for x in (-5.37,-5.09):
        box(x-.016,x+.016,6.23,6.26,1.28,2.32,'paint',trim)
    for z in (1.62,1.96):
        box(-5.63,-4.83,6.237,6.27,z,z+.026,'paint',trim)
    box(-5.865,-4.595,6.135,7.43,-.45,.313,'wood','#87664a')
    box(-5.865,-4.595,7.43,7.74,-.47,.14,'wood','#987758')
    for x in (-5.81,-4.65):
        box(x-.044,x+.044,6.15,7.43,1.06,1.15,'wood','#765233')
        for j in range(2 if lod else 9):
            y=6.27+j*(1.08 if lod else .135)
            box(x-.031,x+.031,y-.03,y+.03,.31,1.06,'wood','#916947')

    # Long ridge, then the two transverse gables and the low east return.
    def ridge(x0,x1,a,b,c,e,p,t,rot=0):
        g=Mesh()
        g.extrude([(a+.195,2.72+.006*x0),(a+.195,e-.036),(b,p-.072),
                   (c-.195,t-.036),(c-.195,2.72+.006*x0)],x0+.187,x1-.187,'clapboard',wallcoat)
        g.extrude([(a,e-.145),(a,e),(b,p),(c,t),(c,t-.145),(b,p-.145)],
                  x0,x1,'roof_asphalt',roof,caps=False)
        for x in (x0-.024,x1-.021):
            g.extrude([(a-.014,e-.18),(a-.014,e-.01),(b,p-.01),(c+.014,t-.01),
                       (c+.014,t-.18),(b,p-.18)],x,x+.045,'paint',trim)
        for y,h in ((a,e),(c,t)):
            g.box(x0,x1,y-.045,y+.045,h-.18,h-.01,'paint',trim)
        q.add(g,yaw=rot)

    ridge(-10.3,7.84,-5.115,-.51,4.94,3.24,5.11,2.96)
    ridge(-8.15,-2.84,-7.84,-4.35,-1.65,2.99,4.38,3.16,pi/2)
    ridge(2.11,6.34,4.43,7.99,10.3,3.06,4.42,3.28,pi/2)
    ridge(6.22,10.21,-.2,3.02,7.56,3.24,4.58,2.84)
    box(1.85,7.64,-7.95,-4.84,.2,3.09,'clapboard',wallcoat)
    box(1.83,7.65,-7.96,-4.85,-.65,.2,'concrete',stone)
    lights(4.9,-8.001,1.14,1.06,1.34,1)
    box(4.57,5.12,-8.045,-7.94,3.2,3.79,'paint',trim)
    if not lod:
        for j in range(7):
            z=3.26+j*.067
            box(4.64,5.05,-8.061,-8.041,z,z+.036,'metal','#b5ada3')
    box(6.42,10,-.01,7.35,.42,2.81,'clapboard',wallcoat)
    box(6.41,10.01,-.02,7.36,-.66,.42,'concrete',stone)
    lights(8.16,7.39,1.34,2.17,1.31,3,pi)
    lights(10.04,3.7,1.28,1.6,1.28,2,pi/2)
    lights(7.684,-6.33,1.16,.91,1.3,1,pi/2)
    box(-5.49,-4.73,-1.63,-1.11,4.38,5.89,'brick','#915443')
    box(-5.55,-4.67,-1.69,-1.05,5.89,5.99,'concrete',stone)
    if not lod:
        for x in (-10,1.58,7.52):
            box(x-.046,x+.046,-5.07,-4.93,-.59,3.14,'paint',trim)
        for x,y in [(-10,6.17),(-4.48,4.75),(6.14,4.75),(9.93,7.39)]:
            box(x-.043,x+.043,y,y+.09,-.6,2.87,'paint',trim)
        for x in (-.3,1.09,2.44):
            z=4.9-.402*1.6
            q.tube((x,1.6,z-.21),(x,1.6,z+.36),.055,n=8,slot='metal',color=stone)
        box(-10.22,-10.06,.39,.72,1.08,1.48,'metal','#726a5d')
    m.add(q,yaw=.168597)
