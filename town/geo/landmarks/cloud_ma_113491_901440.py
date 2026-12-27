"""Hadley Verizon. April/May 2024 roof returns and local shop photos.
Paired sign parapets are measured. Parking canopy from local photo, door bay and plant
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
    # Hipped standing seam canopy. Shared diagonal from the wall corner to
    # the outboard post, with both planes falling toward the parking rows.
    red = '#93473c'
    corner=(22.84,17.77,4.64)
    tip=(24.78,19.50,3.76)
    box(19.08,24.78,17.77,19.50,3.51,3.76,'metal_panel',trim)
    box(22.84,24.78,13.43,17.77,3.51,3.76,'metal_panel',trim)
    body.poly([(19.08,17.77,4.64),corner,tip,(19.08,19.5,3.76)],'roof_seam',red)
    body.poly([(22.84,13.43,4.64),(24.78,13.43,3.76),tip,corner],'roof_seam',red)
    body.poly([(19.08,17.77,3.76),(19.08,17.77,4.64),(19.08,19.5,3.76)],'metal_panel',red)
    body.poly([(22.84,13.43,3.76),(24.78,13.43,3.76),
               (22.84,13.43,4.64)],'metal_panel',red)
    for x,y in [(19.28,19.23),(24.51,19.23),(24.51,13.7)]:
        box(x-.14,x+.14,y-.14,y+.14,-.39,.53,'stone','#afa38f')
        box(x-.096,x+.096,y-.096,y+.096,.53,3.52,'stucco',trim)
    if not lod:
        for j in range(8):
            x=19.38+j*.47
            body.tube((x,17.77,4.65),(x,19.5,3.77),.021,n=6,color=red)
        for j in range(9):
            y=13.57+j*.48
            body.tube((22.84,y,4.65),(24.78,y,3.77),.021,n=6,color=red)
        for x in [19.93,21.86,23.67]:
            body.tube((x,18.58,3.46),(x,18.58,3.52),.107,n=10,color=white)
    # Keep the accessible hatch open. Two low stops under ordinary stalls.
    for x in [6.6,9.33]:
        body.extrude([(19.21,-.23),(19.41,-.23),(19.41,.09),(19.37,.15),
                      (19.25,.15),(19.21,.09)],x-.83,x+.83,'concrete','#a89e91')
    # Four large fixed lights on the road. A pair of leaves faces the parking row.
    for parking in [False,True]:
        wall = Mesh()
        w = wall.box
        for a,c in [(0,3.92),(18.92,22.84)]:
            if parking and a==0:
                w(.01,c-.01,0,.25,3.31,6.02,'block',stone)
                w(.01,.27,0,.25,-.45,3.31,'block',stone)
                w(3.65,c-.01,0,.25,-.45,3.31,'block',stone)
                w(.27,3.65,.13,.22,.02,3.31,'glass',glass)
                for x in [.32,.97,1.96,2.95,3.6]:
                    w(x-.04,x+.04,.034,.14,.012,3.30,'paint',dark)
                for z in [.016,2.13,3.22]:
                    w(.29,3.63,.019,.129,z,z+.078,'paint',dark)
                wall.extrude([(-1.74,-.34),(.25,-.34),(.25,.016),(-1.74,.002)],
                             .27,3.65,'concrete','#bcb6ae')
                if not lod:
                    for x in [1.84,2.08]:
                        w(x-.021,x+.021,-.086,.154,.84,1.32,'metal','#b5b6b8')
                        w(x-.095,x+.095,-.015,.076,2.02,2.145,'metal',dark)
                    for x in [.65,3.23]:
                        w(x-.26,x+.26,.013,.14,.098,.53,'metal_panel',grey)
            else:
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
        if not parking:
            wall.tube((14.05,-.32,5.51),(14.38,-.32,6.04),.086,n=8,color='#cf342c')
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
                wall.tube((x,-.249,2.06),(x,-.249,2.42),.1,n=12,color=dark)
                wall.tube((x,-.249,2.045),(x,-.249,2.06),.086,n=12,color=white)
            if j==4:
                continue
            a,c=x+.25,x+3.375
            sill=.62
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
            if not lod:
                for k in range(1,5):
                    q=a+(c-a)*k/5
                    w(q-.009,q+.009,-.162,-.15,.02,.608,'stone','#988c7d')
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
