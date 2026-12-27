"""Arrowhead ranch. See research for 2012 facade and 2024 roof sections."""
from math import atan2, hypot
from mesh import Mesh

NAME = 'cloud_ma_111893_900570'
IDS = ['ma-111893_900570']
WHITE, SIDING, RED = '#ede9df', '#eceef4', '#551931'
ROOF, BASE, GLASS = '#948981', '#989489', '#38454a'


def build(b, lod, m, pieces):
    ring = b['ring']
    # Station measured along the CCW survey, starting at each vertex.
    openings = {
        0: [(2.3, 1.58), (7.95, 1.08)],
        1: [(3, .88), (8, 1.06)],
        2: [(3.16, 1.03)],
        4: [(1.55, 1.04), (4.05, 2.38), (9.25, 3.08)],
        5: [(2.4, .92), (8.63, 3.94)],
        6: [(2.21, 2.54), (5.79, 1.02)]
    }
    for i, (x,y) in enumerate(ring):
        X,Y = ring[(i+1)%8]
        L = hypot(X-x,Y-y)
        f = Mesh()
        def block(a,b,z,t,c=WHITE,d=-.05,e=.05,s='paint'):
            f.box(a,b,d,e,z,t,s,c,skip='b' if e>=0 else '')

        def siding(a,b,z,t):
            f.box(a,b,0,.16,z,t,'clapboard',SIDING,skip='bdulr')

        f.box(0,L,.008,.22,-.85,.16,'concrete',BASE,skip='bdulr')
        start = 0
        for u,w in openings.get(i,[]):
            garage = i == 4 and u > 8
            door = i == 4 and u < 2
            a,h = u-w/2,u+w/2
            bank = i == 5 and u > 7
            bottom = .39 if bank else .16 if garage else .32 if door else .91
            top = 2.63 if bank else 2.48 if garage else 2.54
            siding(start,a,.16,3.15)
            siding(a,h,top,3.15)
            if bottom > .16:
                siding(a,h,.16,bottom)
            start = h
            for j in (a,h):
                block(j-.055,j+.055,bottom,top+.07,WHITE,-.067,.13)
            block(a+.055,h-.055,top,top+.085,WHITE,-.07,.13)
            block(a-.07,h+.07,bottom-.044,bottom,BASE if garage else WHITE,-.1,.17)
            if garage:
                block(a,h,bottom,top,'#a1acb7',.11,.16,'metal_panel')
                for sign in (-1,1):
                    j = u+sign*w/2
                    f.poly([(j,0,top),(j,0,top-.31),(j-sign*.31,0,top)][::-sign], 'paint', WHITE)
                if not lod:
                    for k in range(4):
                        for j in range(4):
                            left = a+.11+j*.73
                            z = .24+k*.58
                            block(left,left+.66,z,z+.44,'#afbac7',.085,.12)
                    block(u-.11,u+.11,1,1.04,'#48413c',.04,.11,'metal')
                # Edge 4, direct terrain samples. Start at the outside of
                # the level sill and finish 8 mm over the measured toe.
                toe = [(a+.77*k,-1.5,z+.008) for k,z in
                       enumerate((.061,.070,.080,.089,.098))]
                sill = [(x,-.1,.16) for x,_,_ in toe]
                for k in range(4):
                    f.poly([toe[k],toe[k+1],sill[k+1]],'concrete',BASE)
                    f.poly([toe[k],sill[k+1],sill[k]],'concrete',BASE)
                perimeter = [sill[0],*toe,sill[-1]]
                for A,B in zip(perimeter,perimeter[1:]):
                    f.poly([(*A[:2],-.35),(*B[:2],-.35),B,A],'concrete',BASE)
                block(u-.13,u+.13,2.72,2.81,'#524c44',-.17,.01,'metal')
                block(u-.087,u+.087,2.68,2.75,'#fff1cd',-.15,-.04,'lit_glass')
            else:
                block(a+.015,h-.015,bottom-.008,top+.008,GLASS,.107,.16,'glass')
                if door:
                    block(a,h,bottom,1.23,'#d6d4cb',.068,.13)
                    block(u-.81,u+.81,-.4,.315,'#b8b0a0',-1.12,.1,'concrete')
                    block(u-.81,u+.81,-.4,.16,BASE,-1.46,-1.11,'concrete')
                    if not lod:
                        block(a+.14,h-.14,.47,1.1,WHITE,.045,.08)
                        block(h-.16,h-.09,1.23,1.5,'#806343',-.03,.09,'metal')
                        block(h+.17,h+.34,1.96,2.28,'#423b32',-.19,.03,'metal')
                        block(h+.19,h+.32,2,2.22,'#f6dfb4',-.21,-.18,'lit_glass')
                if bank:
                    # Fixed low-sill glazing beneath the rear cross roof.
                    for k in range(1,4):
                        j = a+w*k/4
                        block(j-.042,j+.042,bottom+.01,top-.01,WHITE,-.036,.116)
                    for k in range(1,5):
                        z = bottom+(top-bottom)*k/5
                        block(a+.055,h-.055,z-.022,z+.022,WHITE,.012,.11)
                    if not lod:
                        block(a-.11,h+.11,bottom-.11,bottom-.046,WHITE,-.07,.015)
                elif not lod:
                    cuts = [] if door else [.26,.74] if w>2 else [.5]
                    for t in cuts:
                        j = a+w*t
                        block(j-.028,j+.028,1.23 if door else bottom+.02,top-.02,WHITE,.035,.12)
                    if w<2 and not door:
                        block(a+.064,h-.064,1.68,1.74,WHITE,.018,.055)
            if i == 4 and not door and not garage:
                for j in (a-.64,h+.64):
                    block(j-.16,j+.16,.17,2.63,'#8c5346',-.035,.01,'brick')
                block(a-.45,h+.45,.22,.84,'#8c5346',-.033,.01,'brick')
                for post in (.61,3.61):
                    block(post-.067,post+.067,-.35,3.08,WHITE,-.36,-.22)
                    block(post-.104,post+.104,2.86,2.98,WHITE,-.4,-.18)
            if (i in (2,4,5)) and not door and not bank:
                for j in (a-.265,h+.265):
                    block(j-.18,j+.18,bottom,top,RED,-.075,.01)
                    if not lod:
                        for k in range(1,20):
                            z = bottom+(top-bottom)*k/20
                            block(j-.145,j+.145,z,z+.025,'#702334',-.09,-.07)
        siding(start,L,.16,3.15)
        block(.053 if i in (4,0) else .006,.115,.14,3.14,WHITE,-.05,0)
        block(L-.115,L-(.053 if i in (3,7) else .006),.14,3.14,WHITE,-.05,0)
        if not lod and i in (0,4,6):
            block(.12,.205,-.32,3.18,'#c7c6bc',-.11,.01,'metal')
        m.add(f,(x,y,0),atan2(Y-y,X-x))

    roof = Mesh()
    def gable(start,end,south,peak,north,ridge,low,at,yaw,ends,return_start=None):
        g = Mesh()
        for l,r,z,t in [(south,peak,low,ridge),(peak,north,ridge,low)]:
            # Cut the cross-roof back to the main eave on both sides.
            # Only the ridge runs deep into the main roof.
            eave = start if return_start is None else return_start
            x0 = start if l == peak else eave
            x1 = start if r == peak else eave
            g.poly([(x0,l,z),(end,l,z),(end,r,t),(x1,r,t)],'roof_asphalt',ROOF)
            g.poly([(x1,r,t-.14),(end,r,t-.14),(end,l,z-.14),(x0,l,z-.14)],'paint',WHITE)
            for a,b,side in [(x0,x1,-1),(end,end,1)]:
                g.poly([(a,l,z-.14),(b,r,t-.14),(b,r,t),(a,l,z)][::side],'paint',WHITE)
        for a,side in ends:
            left = south+.22
            right = north-.22
            if north == 4.95 and side==1:
                right = 4.57
            g.poly([(a,left,3.15),(a,right,3.15),(a,right,low+.015),(a,peak,ridge-.04),(a,left,low+.015)][::side],'clapboard',SIDING)
            if not lod:
                for k in range(6):
                    z = ridge-.83+k*.06
                    g.box(a-.04,a+.04,peak-.2,peak+.2,z,z+.045,'metal','#a3a49c')
        for y in (south,north):
            g.box(-4.84 if north==4.95 and y==south else eave+.02,2.15 if north==4.95 and y==north else end-.02,y-.04,y+.04,low-.17,low+.01,'paint',WHITE)
        g.tube((start-.025,peak,ridge),(end+.025,peak,ridge),.05,n=6,slot='roof_asphalt',color='#736e69')
        roof.add(g,at,yaw)

    gable(-9.58,8.98,-6.82,-1.18,4.95,5.27,3.19,(0,0,0),0,[(-9.26,-1),(8.64,1)])
    gable(.65,7.94,-3.41,0,3.41,4.56,3.18,(5.55,0,0),1.570796,[(7.59,1)],return_start=4.91)
    gable(3.1,7.38,-2.28,0,2.28,4.56,3.55,(-7.03,0,0),-1.570796,[(7.28,1)])
    # Soffits close the deep rear overhang and the recessed north porch.
    roof.box(-9.37,8.73,-6.74,4.89,3.015,3.07,'paint',WHITE)
    roof.box(2.34,8.77,4.76,7.88,3.01,3.065,'paint',WHITE)
    roof.box(-9.21,-4.85,-7.24,-6.36,3.02,3.44,'clapboard',SIDING)
    roof.box(8.49,8.66,2.3,7.56,3.055,3.18,'clapboard',SIDING)
    roof.box(-5.61,-4.74,-1.06,.37,4.46,6.16,'brick','#874e42')
    roof.box(-5.69,-4.66,-1.13,.44,6.12,6.24,'concrete','#756c62')
    if not lod:
        roof.box(-5.46,-4.89,-.88,.21,6.24,6.32,'brick','#583828')
    m.add(roof,yaw=.0904)
