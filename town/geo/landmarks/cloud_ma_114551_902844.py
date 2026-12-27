"""Narrow Stadium range flanked by the orange and mixed ranges."""
from math import atan2, dist
from numpy import interp
from mesh import Mesh

NAME = 'stadium_narrow'
IDS = ['ma-114551_902844']
SKIN = '#cac4bd'
EDGE = '#ad9f92'
SHEET = '#e1e2df'
BLUE = '#00bbd2'
SLATE = '#2e91b2'
AQUA = '#71d1d9'


def build(b,lod,m,pieces):
    r = b['ring']
    nw,sw,se,ne = [(*v,z) for v,z in zip(r,(3.125,3.115,3.065,3.075))]
    n,s = (2.05,26.025,3.245),(-2.04,-25.97,3.235)
    for left,right in [((nw,sw),(n,s)),((n,s),(ne,se))]:
        a,c = left
        d,e = right
        m.poly([a,c,e,d],'metal_panel',SHEET)
        if not lod:
            for j in range(1,57):
                def at(u,v):
                    return tuple(x+(y-x)*j/57 for x,y in zip(u,v))
                u,v = at(a,c),at(d,e)
                m.tube(u,v,.021,n=5,slot='metal',color='#d9dad8')
    m.poly([sw,se,s],'metal_panel',SKIN)
    m.poly([ne,nw,n],'metal_panel',SKIN)
    m.tube((-2.03,-25.91,3.23),(2.04,25.96,3.24),.045,n=8,slot='metal',color=SHEET)

    # Field-facing gable, four singles between orange posts. East is inferred.
    south = [(.94,1.24),(2.55,1.24),(4.16,1.24),(5.77,1.24)]
    east = [(1.84+3.04*j,2.61) for j in range(17)]
    west = [(2.95+1.52*j,1.13) for j in range(18)]
    west += [(31.05+3.04*j,2.57) for j in range(6)]
    west += [(48.72,1.12),(50.24,1.12)]
    for i, bays, grade, eave in [
        (0,west,[-8,-5,-2,1,2,3,3,2,0,-2,-3,-4,-5,-8,-11],3.12),
        (1,south,[-11,-12,-17],3.07),
        (2,east,[-17,-10,-6,-2,-1,0,2,4,5,5,5,5,4,1,-3],3.07),
        (3,[(2.60,1.10),(4.14,1.10)],[-3,1,-8],3.07)]:
        a,c = r[i],r[(i+1)%4]
        L = dist(a,c)
        f = Mesh('fluted sheet')
        def panel(x,y,base,h,depth,col):
            f.poly([(x,depth,base),(y,depth,base),(y,depth,h),(x,depth,h)],'metal_panel',col)
        def pier(x,y):
            panel(x,y,-.21,2.43,0,SKIN)
        panel(0,L,2.43,eave,0,SKIN)
        f.box(0,L,-.09,.06,eave-.125,eave+.065,'metal',EDGE,skip='lr')
        f.box(0,L,.012,.19,-.31,-.18,'concrete','#9d9993',skip='lr')
        last = 0
        for x,width in bays:
            left,right = x-width/2,x+width/2
            h = .056+interp(x*(len(grade)-1)/L,range(len(grade)),grade)/100
            pier(last,left)
            last = right
            paint = BLUE
            if i==1:
                paint = AQUA if 2<x<5 else SLATE
            if i==0 and x==48.72:
                paint = '#9d4250'
            panel(left,right,h,2.43,.08,paint)
            f.box(left,right,-.068,.1,-.225,h,'concrete','#c1bcb3',skip='lrbd')
            for t in (left,right):
                f.box(t-.033,t+.033,-.016,.091,h,2.43,'metal','#59595a',skip='bdu')
            f.box(left,right,-.027,.09,2.38,2.445,'metal','#524d49',skip='blr')
            if not lod:
                for j in range(1,34):
                    z = h+(2.38-h)*j/34
                    panel(left+.033,right-.033,z,z+.01,.075,'#104862')
                f.box(right-.20,right+.01,-.032,.081,h+.91,h+1,'metal','#ded9ce')
                f.box(right-.115,right-.065,-.069,-.025,h+.85,h+.95,'metal','#686666')
                panel(right-.06,right+.064,2.48,2.546,-.009,'#faf4e3')
        pier(last,L)
        if not lod:
            for j in range(1,int(L/.31)):
                x = j*.31
                f.box(x,x+.026,-.021,.003,2.43 if any(abs(x-t)<w/2+.07 for t,w in bays) else -.21,eave-.125,'metal_panel','#aa9f91',skip='bdu')
        if i==1:
            for u,lean in [(.04,-.11),(L-.04,0)]:
                f.tube((u,-.17,-.26),(u+lean,-.17,1.78),.067,n=10,color='#e84d26')
                if not lod:
                    for z in (1.46,1.68):
                        t = u+lean*(z+.26)/2.04
                        f.tube((t,-.17,z),(t,-.17,z+.04),.075,n=10,color='#f1b746',caps=False)
            if not lod:
                f.box(L/2-.43,L/2+.43,-.127,-.065,3.03,3.20,'metal','#e1dcd5')
        if i==0:
            f.tube((.1,-.14,-.26),(.1,-.14,1.92),.065,n=9,color='#e04d21')
        m.add(f,(*a,0),atan2(c[1]-a[1],c[0]-a[0]))
