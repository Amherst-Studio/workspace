"""Two offset packing-yard spans.
MEASURED: 2024 lidar, unequal runs, valley step and apron.
FOUND: MassGIS shows bright metal-like roofing, trucks west, apron south.
INFERRED: service doors towards yard and loading access from south.
MADE UP: colour, glazing, bay division and fittings.
"""
from math import pi, radians
from mesh import Mesh

NAME = 'whately_packing_yard'
IDS = ['na312-138']


def build(b, lod, m, pieces):
    shed = Mesh()
    pale, dark = '#dad9ce', '#464f50'

    def span(left,ridge,right,start,end,west,peak,east,tint):
        hall = Mesh()
        hall.extrude([(left,-1.05),(right,-1.05),(right,east-.13),
                      (ridge,peak-.13),(left,west-.13)],-end,-start,'metal_panel',tint)
        for u,h in [(left,west),(right,east)]:
            hall.extrude([(u,h),(ridge,peak),(ridge,peak-.15),(u,h-.15)],
                         -end-.16,-start+.16,'roof_seam',pale)
        hall.box(-end-.18,-start+.18,ridge-.11,ridge+.11,peak-.05,peak+.07,'metal','#bbc1be')
        shed.add(hall,yaw=-pi/2)

    span(-9.77,-.56,7.6,2.57,16.17,4.34,7.72,4.67,'#9b9e93')
    span(-7.90,3.64,11.51,-15.67,3.03,4.04,7.78,5.14,'#a9aba0')

    def facade(origin,yaw,length,grade,top,bays,person,lights):
        w = Mesh()
        w.box(.01,length-.01,-.071,.03,-1.12,grade+.28,'block','#858179')
        w.box(-.05,length+.05,-.084,.012,top-.15,top,'metal','#808785')
        for x in (.14,length-.14):
            w.box(x-.075,x+.075,-.11,.014,grade+.26,top-.11,'metal',pale)
        for x,width,h in bays:
            a,c = x-width/2,x+width/2
            w.box(a,c,-.09,.01,grade,grade+h,'metal_panel','#626e6c')
            w.box(a-.22,c+.22,-.44,.018,-.95,grade+.02,'concrete','#969489')
            for t in (a,c):
                w.box(t-.095,t+.095,-.22,-.04,grade+.04,grade+h+.115,'metal',pale)
            w.box(a-.15,c+.15,-.31,.021,grade+h,grade+h+.18,'metal',dark)
            if not lod:
                for j in range(1,9):
                    z = grade+h*j/9
                    w.box(a+.13,c-.13,-.118,-.08,z,z+.026,'metal','#4e5a59')
                for dx in (-.98,0,.98):
                    w.box(x+dx-.39,x+dx+.39,-.14,-.082,grade+1.59,grade+1.91,'glass','#334650')
                for t in (a-.25,c+.25):
                    w.tube((t,-.36,-.87),(t,-.36,grade+.99),.087,slot='metal',color='#ca923a')
        if person:
            # The apron falls toward the small west door.
            u = person
            if person == 2.6:
                grade = -.02
            elif person == 10.12:
                grade = .08
            w.box(u-.51,u+.51,-.10,.015,grade,grade+2.1,'metal_panel',dark)
            w.box(u-.65,u+.65,-.41,.02,-.95,grade+.033,'concrete','#a29f97')
            if not lod:
                for x in (u-.52,u+.52):
                    w.box(x-.041,x+.041,-.18,-.06,grade+.02,grade+2.15,'metal',pale)
                w.box(u-.34,u+.34,-.119,-.084,grade+1.13,grade+1.88,'glass','#566874')
                w.box(u+.29,u+.43,-.199,-.09,grade+.96,grade+1.02,'metal','#bdbbb3')
                w.box(u-.74,u+.74,-.59,.04,grade+2.18,grade+2.29,'metal',dark)
                w.box(u+.77,u+.94,-.236,.015,grade+1.76,grade+2.00,'lit_glass','#efe3c6')
        for x in lights:
            w.box(x-.77,x+.77,-.075,.01,grade+1.35,grade+2.41,'glass','#485b64')
            if not lod:
                for u in (x-.78,x,x+.78):
                    w.box(u-.036,u+.036,-.16,-.05,grade+1.34,grade+2.44,'metal',pale)
                for z in (1.31,2.4):
                    w.box(x-.84,x+.84,-.19,-.02,grade+z,grade+z+.065,'metal',pale)
        if not lod and abs(yaw)==pi/2:
            for x in (.36,length-.36):
                w.tube((x,-.122,-.43),(x,-.122,top-.05),.07,slot='metal',color='#afb0a5')
        shed.add(w,origin,yaw)

    facade((-7.9,-15.67,0),0,19.41,.20,3.86,[(8.1,4.4,3.57),(14.05,4.26,3.54)],2.6,[])
    facade((11.51,-15.67,0),pi/2,18.7,.24,4.98,[],5.4,[2,10,13,16])
    facade((7.60,3.03,0),pi/2,13.14,.27,4.4,[],None,[3.3,8.8])
    facade((7.60,16.17,0),pi,17.37,-.23,4.29,[(8.2,4.1,3.77)],None,[2.3,14])
    facade((-9.77,16.17,0),-pi/2,13.6,.00,4.28,[(5.1,3.91,3.24)],10.12,[])
    facade((-7.90,2.57,0),-pi/2,18.24,-.37,3.87,[],None,[12.5,15.86])
    m.add(shed,yaw=radians(-16))
