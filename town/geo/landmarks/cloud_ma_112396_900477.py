"""Fourth row, west of office. East aisle seen in the operator frontal view.
The survey resolves the shallow crown. Module count and west face inferred.
"""
from math import atan2, pi, sin, cos
from mesh import Mesh

NAME = 'cloud_ma_112396_900477'
IDS = ['ma-112396_900477']
POST = '#dedfdb'
PANEL = '#cbd1d3'
DOOR = '#003932'


def aisle(lod, east):
    wall = Mesh()
    pitch = 90.65/29
    wall.box(0,90.65,0,.19,2.65,3.19,'metal_panel',PANEL,'ublr')
    wall.box(0,90.65,-.105,.04,3.06,3.21,'metal',POST,'b')
    wall.box(0,90.65,-.035,.24,-.27,.12,'concrete','#a49b89','bdlr')
    for j in range(29):
        c=(j+.5)*pitch
        a,d=c-1.31,c+1.31
        wall.box(c-pitch/2,a,0,.18,.12,2.65,'metal_panel',POST,'budl')
        wall.box(d,c+pitch/2,0,.18,.12,2.65,'metal_panel',POST,'budr')
        wall.poly([(a,.14,.12),(d,.14,.12),(d,.14,2.65),(a,.14,2.65)],
                  'metal',DOOR)
        if lod:
            continue
        for x in (a-.035,d+.035):
            wall.box(x-.035,x+.035,-.041,0,.12,2.62,'metal',POST,'bd')
        for i in range(26):
            z=.19+.094*i
            wall.extrude([(.14,z),(.111,z+.014),(.14,z+.04)],a,d,'metal',
                         '#002f2b',caps=False)
        wall.box(a+.009,d-.009,.075,.14,.12,.18,'metal','#9da29e','bd')
        wall.box(c-.18,c+.18,.035,.09,.16,.21,'metal','#353b38','b')
        wall.box(d-.16,d+.04,-.055,.14,.91,.99,'metal','#b4b2a4','b')
        wall.tube((d-.07,-.06,.89),(d-.07,-.06,1.01),.038,n=6,slot='metal',color='#827552')
        # Small plates along the header, no lettering.
        wall.box(c-.082,c+.082,-.017,0,2.69,2.75,'paint','#747879','b')
    if not lod:
        for j in ([2,8,14,20,26] if east else [4,10,16,22,28]):
            x=j*pitch
            wall.box(x-.062,x+.062,-.13,0,.2,3.06,'metal',POST,'bu')
            wall.extrude([(-.13,.24),(-.005,.2),(-.16,.09),(-.23,.16)],
                         x-.061,x+.061,'metal',POST)
    return wall


def build(b,lod,m,pieces):
    g=Mesh()
    for s in (-1,1):
        g.add(aisle(lod,s==1),(s*4.795,-s*45.325,0),s*pi/2)
        end=Mesh()
        end.box(-4.795,4.795,0,.12,-.27,3.19,'metal_panel',PANEL,'budlr')
        end.poly([(-4.795,0,3.19),(4.795,0,3.19),(0,0,3.31)],'metal_panel',POST)
        if not lod:
            for j in range(-15,16):
                x=j*.305
                end.box(x-.018,x+.018,-.035,0,.06,3.17,'metal',POST,'b')
            end.box(-4.79,4.79,-.056,0,.03,.13,'metal','#939490','b')
        if s>0:
            for x in (-4.94,4.94):
                octagon=[(x+.105*cos(j*pi/4),-.1+.105*sin(j*pi/4)) for j in range(8)]
                for a,b1 in zip(octagon,octagon[1:]+octagon[:1]):
                    end.poly([(*a,-.18),(*b1,-.18),(*b1,1.12),(*a,1.12)],'paint','#ffaf00')
                end.poly([(*a,1.12) for a in octagon],'paint','#ffaf00')
            end.box(-.13,.13,-.18,-.05,2.78,2.97,"metal","#464744","b")
            end.box(-.11,.11,-.17,-.055,2.74,2.78,"lit_glass","#efead1","u")
        g.add(end,(0,-s*45.325,0),0 if s==1 else pi)
    for a,d,z,t in [(-4.795,0,3.19,3.31),(0,4.795,3.31,3.19)]:
        g.poly([(a,-45.325,z),(d,-45.325,t),(d,45.325,t),(a,45.325,z)],
               'roof_seam','#c5c8c7')
    g.box(-.12,.12,-45.34,45.34,3.295,3.335,'metal','#d5d6cf','d')
    m.add(g,yaw=atan2(.79,9.55))
