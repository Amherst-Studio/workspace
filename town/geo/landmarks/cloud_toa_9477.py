"""South patio court. Two projecting entry towers over the parking apron."""
from mesh import Mesh
from math import pi

NAME='amity_patio_court'
IDS=['toa-9477']
sand='#d8d6ce'
chalk='#eeece5'
slate='#77776d'
pane='#495158'
cement='#988e7e'


def build(b,lod,m,pieces):
    h=Mesh()
    box=h.box
    def block(l,r,a,c,z,t,colour=sand,slot='clapboard'):
        box(l,r,a,c,z,t,slot,colour)
    block(-11.94,10.62,-2.89,4.66,-1.65,1.37,cement,'concrete')
    block(-11.94,10.62,-2.89,4.66,1.37,6.42)
    # Recessed south wall meets the rafters above the second-floor heads.
    h.extrude([(-2.89,6.42),(-2.89,7.59),(-.16,9.8),(4.66,6.42)],-11.94,10.62,'clapboard',sand)
    for y,z in [(-3.28,7.42),(4.93,6.26)]:
        h.extrude([(y,z),(y,z-.15),(-.16,9.8),(-.16,9.95)],-12.14,10.82,'roof_asphalt',slate)
        block(-12.16,10.84,y-.055,y+.055,z-.23,z-.09,chalk,'paint')

    def glazing(x,y,z,w,height,angle=0,door=False):
        f=Mesh()
        a=w/2
        f.box(-a-.055,a+.055,-.085,.02,z-.05,z+height+.055,'paint',chalk)
        f.box(-a,a,-.096,-.082,z,z+height,'glass',pane,skip="lrudb" if lod else "")
        if not lod:
            for u in (-a,a):
                f.box(u-.035,u+.035,-.158,-.078,z+.01,z+height-.01,'paint','#782e27' if door else chalk)
            f.box(-a-.075,a+.075,-.19,-.06,z-.08,z-.01,'paint',chalk)
            for j in range(1,6 if door else 4):
                v=z+height*j/(6 if door else 4)
                t=.023 if j==2 else .01
                f.box(-a+.01,a-.01,-.124,-.09,v-t,v+t,'paint',chalk)
            for u in (-a/3,a/3):
                f.box(u-.01,u+.01,-.113,-.086,z+.01,z+height-.01,'paint',chalk)
        h.add(f,(x,y,0),angle)

    for i,x in enumerate((-10.42,-6.48,1.7,5.02)):
        for j in (-1,0,1):
            door=i in (1,3) and j==0
            glazing(x+j*.83,-2.89,1.43 if door else 2.04,.665,2.08 if door else 1.47,door=door)
            glazing(x+j*.83,-2.89,5.76,.665,1.32)
    for x in (-10,-6.6,1.45,4.85):
        for j in (-.48,.48):
            glazing(x+j,4.66,1.4,.79,1.65,pi)
            glazing(x+j,4.66,4.46,.79,1.38,pi)
    for x,rot in [(-11.94,-pi/2),(10.62,pi/2)]:
        for y in (-1.17,2.68):
            for z in (2.14,5.45):
                glazing(x,y,z,.87,1.25,rot)

    def cross(x,front,back,width,e,r):
        g=Mesh()
        g.extrude([(-width,e),(0,r),(width,e)],-back,-front,'clapboard',sand)
        for s in (-1,1):
            edge=s*(width+.16)
            g.extrude([(0,r+.14),(edge,e+.01),(edge,e-.12),(0,r)],-back-.13,-front+.21,'roof_asphalt',slate)
            for y in (-back-.195,-front+.21):
                g.extrude([(0,r+.1),(edge,e-.03),(edge,e-.18),(0,r-.05)],y,y+.065,'paint',chalk)
        h.add(g,(x,0,0),-pi/2)
        block(x-.22,x+.22,front-.075,front,r-.87,r-.31,chalk,'paint')
        if not lod:
            for i in range(6):
                z=r-.8+i*.075
                block(x-.17,x+.17,front-.092,front-.07,z,z+.04,pane,'metal')

    for x,steps,toe in [(-2.46,12,-.539),(8.48,8,.125)]:
        # Upper gable runs through to the lower north eave.
        block(x-2.09,x+2.09,-5.25,-2.89,-.86,1.37,cement,'concrete')
        block(x-2.09,x+2.09,-5.25,-2.89,1.37,7.71)
        block(x-2.09,x+2.09,-2.87,4.66,6.40,7.71)
        cross(x,-5.25,4.66,2.09,7.71,9.22)
        for j in (-1,0,1):
            glazing(x+j*1.03,-5.25,6.42,.85,1.66 if not j else 1.11)
            glazing(x+j*.99,4.66,4.47,.83,1.36,pi)
            glazing(x+j*.99,4.66,1.39,.83,1.53,pi)
        # Open porch with half wall and offset opening.
        block(x-2.08,x+2.08,-6.66,-5.25,-1.05,1.37,cement,'concrete')
        block(x-2.08,x+2.08,-6.66,-6.5,1.37,3.09)
        block(x+.58,x+2.08,-6.66,-6.5,3.09,4.36)
        block(x+1.92,x+2.08,-6.5,-5.25,1.37,4.35)
        block(x-2.14,x+2.14,-6.69,-5.23,4.36,4.56,chalk,'paint')
        cross(x,-6.66,-5.25,2.08,4.58,6.09)
        for a in (-2.01,.56,2.01):
            block(x+a-.083,x+a+.083,-6.75,-6.48,3.06 if a==.56 else 1.4,4.39,chalk,'paint')
        block(x-2.1,x+.62,-6.79,-6.45,3.045,3.14,chalk,'paint')
        if not lod:
            for s in (-1,1):
                a=x+s*2.02
                block(a-.07,a+.07,-5.33,-5.22,4.61,7.68,chalk,"paint")
            h.tube((x+2.17,-6.62,-.77),(x+2.17,-6.62,4.59),.06,n=8,slot="metal",color=chalk)
            block(x-2.12,x+2.12,-6.74,-6.64,1.28,1.41,chalk,"paint")
        for u in (x-1.43,x+.17):
            block(u-.56,u+.56,-5.34,-5.24,1.375,3.81,chalk,'paint')
            block(u-.458,u+.458,-5.37,-5.33,1.39,3.71,'#692e29','wood')
            if not lod:
                block(u-.35,u+.35,-5.4,-5.36,2.28,3.56,pane,'glass')
                block(u+.35,u+.41,-5.48,-5.35,2.3,2.41,'#c8ab72','metal')
        if not lod:
            block(x-.78,x-.54,-5.52,-5.26,3.15,3.58,'#f0d498','lit_glass')
            for u in (x+.31,x+1.42):
                block(u-.45,u+.45,-7.58,-6.72,-.68,.94,'#696c65','metal_panel')
                for j in range(9):
                    block(u-.41,u+.41,-7.62,-7.57,.17+j*.08,.2+j*.08,pane,'metal')
        # Stairs run west alongside the lattice, leaving the aisle clear.
        start=x-2.08
        block(start-4.8,start,-5.01,-2.89,-1.05,1.37,cement,'concrete')
        rise=(1.37-toe)/steps
        end=start-(steps-1)*.295
        for i in range(1,steps):
            block(start-i*.295,start-(i-1)*.295,-6.56,-5.01,-.96,1.37-i*rise,cement,'concrete')
        for y in (-6.52,-5.08):
            h.tube((start,y,2.32),(end,y,toe+.95+rise),.048,n=6,slot='paint',color=chalk)
            for a,z in ((start,1.20),(end,toe)):
                block(a-.05,a+.05,y-.05,y+.05,z-.19,z+1.15,chalk,'paint')
        for z in (1.42,2.33):
            block(start-4.84,start,-5.035,-4.96,z-.045,z+.045,chalk,'paint')
        if not lod:
            for i in range(4):
                a=start-1.6*i
                block(a-.05,a+.05,-5.06,-4.95,1.33,2.45,chalk,'paint')
            for i in range(39):
                for d in (-1,1):
                    a=-.76+i*.145
                    lo=max(0,-a/.78)
                    hi=min(1,(4.8-a)/.78)
                    if hi<=lo: continue
                    def node(t):
                        return (start-4.8+a+.78*t,-5.015,1.42+.91*(t if d==1 else 1-t))
                    h.tube(node(lo),node(hi),.021,n=4,slot="paint",color=chalk)
        block(x+.71,x+1.56,.12,.87,8.65,10.72,'#d2cdc1','stucco')
        block(x+.65,x+1.62,.06,.93,10.72,10.86,pane,'metal')
    m.add(h,yaw=.059)
