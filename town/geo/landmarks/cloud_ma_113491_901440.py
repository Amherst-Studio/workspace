"""Hadley Verizon. April/May 2024 roof returns and local shop photos.
Paired sign parapets are measured. Parking entrance, returns and plant
detail are inferred. See out/research/ma-113491_901440.md.
"""
import math
from letters import sign
from mesh import Mesh

NAME = 'hadley_wireless'
IDS = ['ma-113491_901440']


def build(b, lod, m, pieces):
    body = Mesh()
    box = body.box
    stone, trim, grey = '#cdbfad', '#eee6db', '#a5b3b8'
    dark, glass, white = '#28292b', '#37444b', '#d8d8d5'
    # Tapered insulation, one drainage plane between raised sign walls.
    body.extrude([(-.02,5.57),(17.79,5.36),(17.79,5.56),(-.02,5.78)],
                 -.02,22.86,'roof_membrane','#e0ded5')
    for x in [0,22.56]:
        box(x,x+.28,.01,17.76,-.44,6.01,'block',stone)
        box(x-.023,x+.303,0,17.77,6.01,6.09,'metal',dark)
        box(x-.038,x+.318,-.09,4.05,-.45,7.03,'stucco',trim)
        box(x-.06,x+.34,-.11,4.07,7.03,7.12,'metal',dark)
        if not lod:
            for y in [5,10,13]:
                box(x-.07,x+.35,y,y+.34,4,4.22,'metal',dark)
            for z in [4.27,5.34]:
                box(x-.01,x+.29,4.06,17.72,z,z+.07,'brick','#887266')
    # Lower L-shaped projection at the northeast corner of the record.
    for a,c,y,t in [(22.84,24.78,13.43,19.50),(19.08,22.84,17.77,19.50)]:
        box(a,c,y,t,-.41,3.88,'block','#937967')
        box(a,c,y,t,3.88,4,'roof_membrane','#8b8277')
    box(23.12,24.44,13.38,13.45,0,2.22,'metal_panel','#604e43')
    for j in range(17):
        x=23.15+j*.075
        box(x,x+.032,13.35,13.39,.07,2.17,'metal',dark)
    # Four large fixed lights on the road. A pair of leaves faces the parking row.
    for parking in [False,True]:
        wall = Mesh()
        w = wall.box
        for a,c in [(0,3.92),(18.92,22.84)]:
            w(a+.01,c-.01,0,.25,-.45,6.02,'block',stone)
            w(a,c,-.02,.27,6.02,6.09,'metal',dark)
            if not lod:
                w(a+.05,c-.05,-.026,.04,4.27,5.34,'brick','#bcae97')
                w((a+c)/2-.23,(a+c)/2+.23,-.18,0,4.45,4.65,'metal',dark)
        w(3.92,18.92,-.16,.33,3.56,7.04,'stucco',trim)
        w(3.85,18.99,-.24,.39,7.04,7.12,'metal',dark)
        w(3.87,18.97,-.23,.36,6.77,6.94,'stucco','#efdfc8')
        w(8.23,14.61,-.215,-.15,3.92,6.56,'metal_panel',grey)
        sign(wall,'verizon',11.42,-.27,4.82,1.1,lod=lod,color=white)
        if not lod:
            for j in range(22):
                z=3.96+j*.118
                w(8.25,14.59,-.237,-.206,z,z+.02,'paint','#566369')
            for j in range(7):
                x=8.76+.885*j
                wall.tube((x,-.19,6.39),(x,-.6,6.49),.027,color=white)
                wall.tube((x,-.6,6.49),(x,-.6,6.24),.045,.153,color=white)
            for x in [6.08,16.76]:
                for z in [3.88,5.21,6.54]:
                    w(x-1.77,x+1.77,-.21,-.145,z,z+.093,'stucco',trim)
                for t in [-1.8,0,1.8]:
                    w(x+t-.055,x+t+.055,-.225,-.14,3.85,6.62,'stucco',trim)
                wall.tube((x,-.21,5.26),(x,-.26,5.26),.29,n=12,color=trim)
        for j in range(5):
            x=4.17+3.625*j
            w(x-.25,x+.25,-.16,.31,.61,3.56,'stucco',trim)
            w(x-.25,x+.25,-.19,.32,-.43,.62,'stone','#b7a793')
            if not lod:
                w(x-.068,x+.068,-.34,-.15,2.09,2.39,'metal',dark)
                w(x-.053,x+.053,-.325,-.2,2.05,2.09,'paint',white)
            if j==4:
                continue
            a,c=x+.25,x+3.375
            door=parking and j==1
            sill=.045 if door else .62
            w(a,c,-.155,.24,-.4,sill,'stone','#c1b4a3')
            w(a+.016,c-.016,.055,.13,sill+.01,3.54,'glass',glass if j%2 else '#323d42')
            for t in [a+.032,(a+c)/2,c-.032]:
                w(t-.032,t+.032,-.012,.074,sill+.026,3.55,'paint',dark)
            for z in [sill,2.94,3.48]:
                w(a+.01,c-.01,-.024,.056,z+.006,z+.068,'paint',dark)
            if not lod:
                for k in range(1,10):
                    t=a+(c-a)*k/10
                    w(t-.012,t+.012,.008,.058,3.01,3.48,'metal',dark)
                w(a+.02,c-.02,-.002,.05,3.23,3.254,'paint',dark)
            if door:
                mid=(a+c)/2
                w(a+.015,c-.015,-.04,.054,2.13,2.22,'metal',dark)
                wall.extrude([(-.74,-.22),(-.15,-.22),(-.15,.05),(-.74,.008)],a,c,'concrete','#bcb6ae')
                for t in [mid-.97,mid+.97]:
                    w(t-.04,t+.04,-.033,.05,.06,2.13,'metal',dark)
                if not lod:
                    for t in [mid-.12,mid+.12]:
                        w(t-.018,t+.018,-.152,.065,.87,1.33,'metal','#aaacad')
                        w(t-.09,t+.09,-.075,.01,2,2.14,'metal',dark)
        body.add(wall,(22.84,17.77,0) if parking else (0,0,0),math.pi if parking else 0)
    for x,y,h in [(9.1,10.62,7.06),(15.82,10.51,7.08),(12.6,7.86,6.98),(2.48,14.93,6.6)]:
        r=.95 if x>3 else .49
        box(x-r,x+r,y-1,y+1,5.48,h-.13,'metal_panel','#acaca7')
        box(x-r-.04,x+r+.04,y-1.04,y+1.04,h-.13,h,'metal','#d1d0c9')
        if not lod:
            body.tube((x,y,h),(x,y,h+.06),r*.64,n=16,color=dark)
            for j in range(6):
                z=h-.28-j*.091
                box(x-r+.07,x+r-.07,y-1.04,y-.96,z,z+.04,'metal',dark)
    if not lod:
        for y in [6.7,15.1]:
            body.tube((-.075,y,-.31),(-.075,y,5.94),.075,color='#89786d')
        box(-.13,.01,10,11,.75,1.58,'metal_panel',grey)
    m.add(body,(*b['ring'][6],0),.605489283)
