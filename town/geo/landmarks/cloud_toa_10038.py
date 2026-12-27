"""Pray parking court. Local x runs west along edge zero."""
from math import radians
from mesh import Mesh

NAME = 'cloud_toa_10038'
IDS = ['toa-10038']
TRIM = '#edeae4'
BRICK = '#6e524c'
ROOF = '#44574b'
DARK = '#30333a'


def build(b, lod, m, pieces):
    q = Mesh()
    box = q.box
    w, d = 17.285, 8.25
    box(-w,w,-d,d, -1.2,-.18,'concrete','#93897c',skip='u')
    box(-w,w,-d,d,-.18,2.9,'brick',BRICK)
    # Continuous gable with shallow eaves. Two short cross ridges at rear.
    for x in (-w,w):
        pts = [(x,-d,2.9),(x,d,2.9),(x,d,3.18),(x,.35,5.87),(x,-d,2.98)]
        q.poly(pts if x>0 else pts[::-1],'brick',BRICK)
    for y in (-8.55,8.58):
        z = 2.88 if y<0 else 3.08
        corners = [(-17.53,y,z),(17.53,y,z),(17.53,.35,5.87),(-17.53,.35,5.87)]
        q.poly(corners if y<0 else corners[::-1],'roof_asphalt',ROOF)
        box(-17.54,17.54,y-.055,y+.055,z-.19,z,'paint',TRIM)
        box(-17.52,17.52,min(y,0),max(y,0),z-.2,z-.185,'paint',TRIM)
        for x in (-17.53,17.53):
            q.tube((x,y,z-.08),(x,.35,5.8),.112,n=6,color=TRIM)
    box(-w,w,-8.36,-8.24,2.36,2.84,'paint','#e2ded4')
    for y,h in ((-8.48,2.904),(8.46,3.121)):
        q.extrude([(y,h-.12),(y,h+.18),(.35,6.05),(.35,5.75)],-2.93,-2.67,'brick',BRICK)
        q.extrude([(y,h+.165),(y,h+.23),(.35,6.10),(.35,6.035)],-2.96,-2.64,'metal','#745953')
    box(-17.55,17.55,.26,.44,5.83,5.92,'metal','#625957')

    def pediment(x,y,h,base,rise,run):
        box(x-h,x+h,y-.045,y+.045,base-.135,base+.018,"paint",TRIM)
        a,b,c = (x-h,y,base),(x+h,y,base),(x,y,base+rise)
        q.poly([a,b,c] if run>0 else [b,a,c],'clapboard',TRIM)
        for side in (a,b):
            tip = (x,y+run,base+rise)
            q.poly([side,c,tip] if (side[0]-x)*run<0 else [side,tip,c],'roof_asphalt',ROOF)
            q.tube(side,c,.079,n=6,color=TRIM)
    pediment(3.4,-8.65,3.52,2.91,1.5,4.75)
    for x in (-9.85,9.9):
        pediment(x,8.62,2.15,3.09,1.88,-5.6)
    # Individual openings on the parking elevation, viewed from the north.
    def opening(t,x,y,width,z,door=False):
        a,c = x-width/2,x+width/2
        top = 2.33
        def strip(l,r,u,v,depth=.134,color=TRIM):
            t.box(l,r,y-depth,y-depth+.045,u,v,'metal',color)
        t.box(a,c,y-.066,y+.01,z,top,'glass','#26333e' if door else '#293342')
        for j in (a,c):
            strip(j-.055,j+.055,z,top)
        strip(a+.055,c-.055,top-.09,top)
        strip(a+.055,c-.055,z,z+(.023 if door else .085),.17)
        if door:
            strip(x-.043,x+.043,z+.086,top-.1)
            strip(a,c,z+.022,z+.24,.122,DARK)
            for j in (a+.09,c-.09):
                strip(j-.02,j+.02,z+.25,top-.115,.106,DARK)
            if not lod:
                for j in (x-.13,x+.13):
                    t.tube((j,y-.21,.83),(j,y-.21,1.26),.018,n=8,slot='metal',color=TRIM)
                    for k in (.83,1.26):
                        t.tube((j,y-.21,k),(j,y-.065,k),.017,slot='metal',color=TRIM)
                strip(x-.32,x+.32,2.13,2.22,.173,DARK)
                strip(a+.1,c-.1,2.235,2.26,.185,TRIM)
        elif not lod:
            strip(a,c,z+.092,z+.12,.113,DARK)
            strip(a,c,top-.14,top-.1,.109,DARK)
    for x,width in [(-15.7,1.94),(-9.76,2.23),(-6.51,2.1),(-1.8,2.05),(1.03,1.94),(5.83,1.84),(8.83,2.28),(15.52,1.84)]:
        opening(q,x,-d,width,.42)
    for x,z,grades in [(-13.2,.051,(-.036,-.051,-.069)),(3.4,-.122,(-.234,-.241,-.246)),(12.14,-.19,(-.271,-.282,-.293))]:
        opening(q,x,-d,1.86,z,True)
        # Tapered thresholds. Edge zero falls towards the west.
        a,c=x-1.13,x+1.13
        toe=[(u,-9.62,h+.004) for u,h in zip((a,x,c),grades)]
        sill=[(u,-8.34,z+.019) for u in (a,x,c)]
        for j in (0,1):
            q.poly([toe[j],toe[j+1],sill[j+1]],'concrete','#b6afa3')
            q.poly([toe[j],sill[j+1],sill[j]],'concrete','#b6afa3')
        for l,r in [(sill[0],toe[0]),(toe[0],toe[1]),(toe[1],toe[2]),(toe[2],sill[2])]:
            q.poly([(*l[:2],-.52),(*r[:2],-.52),r,l],'concrete','#918879')
    for x in (-14.43,-7.95,-3.24,2.32,7.4,10.83,13.55):
        box(x-.124,x+.124,-8.51,-8.24,1.98,2.29,'metal','#b4b0a4')
        if not lod:
            box(x-.09,x+.09,-8.53,-8.5,2.01,2.21,'lit_glass','#e6dfc6')
    # End wall and service side, local frames looking inward.
    end = Mesh()
    opening(end,-4.66,0,2.62,.73)
    opening(end,0,0,1.04,.035,True)
    end.box(-.62,.62,-.1,.02,3.8,4.5,'metal',TRIM)
    if not lod:
        for j in range(8):
            end.box(-.55,.55,-.14,-.095,3.86+j*.076,3.9+j*.076,'metal',DARK)
    q.add(end,(w,0,0),radians(90))
    rear = Mesh()
    for x in (-12.2,-.65,14.6):
        opening(rear,x,0,1.14,.02,True)
        rear.box(x-1.25,x+1.25,-1.64,.01,2.45,2.59,'metal','#817873')
    q.add(rear,(0,d,0),radians(180))
    for x in (-16.84,-4.58,7.91,16.82):
        for y in (-8.37,8.37):
            box(x-.062,x+.062,y-.066,y+.066,-.4,2.86,'metal',TRIM)
            if not lod:
                for z in (.4,1.98):
                    box(x-.077,x+.077,y-.081,y+.081,z,z+.044,'metal','#928e88')
    m.add(q,yaw=radians(174.97))
