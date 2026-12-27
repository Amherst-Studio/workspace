"""Two-storey office with southern entrance pavilion.
Measured roof plant, skylight and panel fields. Assessment photograph shows
banded brick and a recessed arcade. Unseen openings inferred in research.
"""
import math
from mesh import Mesh

NAME = 'cloud_toa_17033'
IDS = ['toa-17033']
BRICK, BAND, CAP = '#c38f6e', '#ded6ca', '#4e4a49'
SASH, GLASS = '#30292a', '#354748'


def wall(w, length, edge, lod):
    # The photo shows three paired openings along the short return,
    # separated by narrow brick piers. The lower arcade is set behind them.
    count = (5,3,3,3,5,12,12,12)[edge]
    pitch = length/count
    arcade = edge in (1,2,3)
    for row, (lower,upper) in enumerate(((.87,3.05),(4.54,6.47))):
        inset = 1.23 if arcade and not row else 0
        start=1.23 if inset and edge in (2,3) else 0
        stop=length-1.23 if inset and edge in (1,2) else length
        def slab(a,b,z,h,mat='brick',col=BRICK):
            a,b=max(a,start),min(b,stop)
            if b<=a: return
            w.poly([(a,inset,z),(b,inset,z),(b,inset,h),(a,inset,h)],mat,col)
        if row:
            slab(0,length,3.73,lower)
            slab(0,length,upper,8.16)
        else:
            slab(0,length,-1.2,.26,'concrete','#9e9182')
            slab(0,length,upper,3.73)
        bays=2 if inset and edge in (1,3) else count
        spacing=(stop-start)/bays
        for j in range(bays):
            centre=start+(j+.5)*spacing
            width = spacing*(.77 if arcade or edge in (0,4) else .69)
            if edge==6 and j in (1,2,8):
                width=1.22
            entry = not row and edge==2 and j==1
            service = not row and edge==6 and j==5
            a,b=centre-width/2,centre+width/2
            if entry: width=1.83
            z=.2 if entry else .15 if service else lower
            if not row and not (entry or service):
                slab(start+j*spacing,start+(j+1)*spacing,.26,lower)
            elif entry or service:
                slab(start+j*spacing,a,.26,lower)
                slab(b,start+(j+1)*spacing,.26,lower)
            slab(start+j*spacing,a,lower,upper)
            slab(b,start+(j+1)*spacing,lower,upper)
            if lod:
                slab(a,b,z,upper,'glass',GLASS)
                continue
            w.box(a,b,inset+.155,inset+.2,z,upper,'glass',GLASS,'lrudb')
            for x in (a,b):
                w.box(x-.047,x+.047,inset-.028,inset+.17,z,upper,'metal',SASH,'bdu')
            for h in (z,upper):
                w.box(a,b,inset-.042,inset+.175,h-.045,h+.045,'metal',SASH,'b')
            w.box(centre-.036,centre+.036,inset+.017,inset+.16,z,upper,'metal',SASH,'bdu')
            h=z+2.13 if entry or service else upper-.57
            w.box(a,b,inset+.006,inset+.17,h-.032,h+.032,'metal',SASH,'b')
            if entry or service:
                w.box(a+.014,b-.014,inset-.057,inset+.13,z,z+.19,'metal',CAP,'b')
                for x in (centre-.12,centre+.12):
                    w.tube((x,inset-.11,z+.81),(x,inset-.11,z+1.41),.026,n=8,color=BAND)
                    for k in (.82,1.4):
                        w.tube((x,inset-.11,z+k),(x,inset+.16,z+k),.021,n=6,color=BAND)
                for x in (a+.29,b-.29):
                    w.box(x-.18,x+.18,inset-.025,inset+.05,h-.15,h-.03,'metal',CAP)
                w.box(b+.09,b+.24,inset-.088,inset+.01,z+1,z+1.28,'metal',SASH)
                w.box(b+.11,b+.22,inset-.098,inset-.08,z+1.03,z+1.24,'paint','#8b9597')
                if service:
                    w.box(a-.2,b+.2,-1.06,.025,3.17,3.31,'metal',CAP)
    for z in (.75,3.03,4.42,6.47):
        d=1.23 if arcade and z<3.2 else 0
        if edge in (2,6) and z<1:
            k=1 if edge==2 else 5
            spans=((0,k*pitch),((k+1)*pitch,length))
        else:
            spans=((0,length),)
        if d:
            lo,hi=(1.23 if edge in (2,3) else 0),(length-1.23 if edge in (1,2) else length)
            spans=((lo,(length-1.88)/2),((length+1.88)/2,hi)) if edge==2 and z<1 else ((lo,hi),)
        for a,b in spans:
            w.box(a,b,d-.055,d+.013,z,z+.11,'stone',BAND,'blr')
    w.box(0,length,-.06,.18,8.12,8.25,'metal',CAP,'lr')
    if arcade:
        if edge==2 and not lod:
            w.box(length/2-.95,length/2+.95,.87,1.32,.18,.215,"metal","#aea48e","d")
            w.box(length/2+1.13,length/2+1.24,1.11,1.18,1.31,1.49,"paint",BAND,"b")
        w.box(0,length,-.018,1.39,3.45,3.74,'concrete',BAND,'lr')
        for k in range(1,count+1):
            x=k*pitch-.22
            w.box(x-.22,x+.22,-.03,.41,-1.15,3.45,'brick',BRICK,'du')
            for z in (.65,2.86):
                w.box(x-.235,x+.235,-.044,.426,z,z+.14,'stone',BAND,'du')
        if not lod:
            for x in (pitch/2,length-pitch/2):
                w.box(x-.17,x+.17,.55,.89,3.39,3.49,'lit_glass','#ffefc6')
    elif not lod:
        for x in (pitch,length-pitch):
            w.box(x-.12,x+.12,-.17,.04,3.37,3.67,'metal',CAP)
            w.box(x-.09,x+.09,-.15,-.04,3.32,3.38,'lit_glass','#ffefcd')
        if edge in (5,6,7):
            w.box(.28,.4,-.16,-.016,.09,8.14,'metal',CAP)
            for z in (.48,3.55,7.6):
                w.box(.25,.43,-.19,.02,z,z+.05,'metal',SASH)


def build(b,lod,m,pieces):
    ring=b['ring']
    for e,(a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        w=Mesh()
        wall(w,math.dist(a,c),e,lod)
        m.add(w,(*a,0),math.atan2(c[1]-a[1],c[0]-a[0]))
    m.poly([(*p,8.07) for p in ring],'roof_membrane','#eeeae1')
    roof=Mesh()
    roof.box(-4.05,4.19,-18.45,-18.28,.16,3.73,'brick',BRICK,'du')
    roof.box(-4.02,4.13,-26.18,-18.25,-1.12,.19,'concrete','#bab4a9','d')
    # Rows stop around the central service court and at the skylight.
    for j in range(14):
        y=-14.45+j*2.27
        if j==0:
            spans=[(-17,-5),(5,17)]
        elif j<=3:
            spans=[(-17,-1.8),(1.8,17)]
        elif j<=9:
            spans=[(-17,-9),(8,17)]
        elif j==13:
            spans=[(-17,3)]
        else:
            spans=[(-17,17)]
        for a,c in spans:
            n=round((c-a)/1.14) if not lod else 1
            step=(c-a)/n
            for k in range(n):
                left=a+k*step
                roof.extrude([(y,8.085),(y+1.88,8.186),(y+1.88,8.24),(y,8.139)],
                             left,left+step-.043,'metal_panel','#a39e96' if k%3 else '#aba59a')
            if not lod:
                roof.box(a,c-.06,y+1.41,y+1.5,8.055,8.18,'metal',CAP,'du')
    roof.box(-4.4,.8,-6.4,-2.72,8,11.09,'metal_panel','#8b8780','d')
    roof.box(-4.49,.89,-6.5,-2.63,11.06,11.17,'roof_membrane','#d9d8d0')
    if not lod:
        for j in range(11):
            roof.box(-4.01,.35,-6.52,-6.36,8.46+.18*j,8.56+.18*j,'metal',CAP)
    for x,y in ((-2,4.25),(1,-1),(-1,1),(7,16.8),(10,16.2)):
        roof.box(x-.64,x+.64,y-.52,y+.52,8.03,8.65,'metal_panel','#aeada6','d')
        if not lod:
            roof.tube((x,y,8.64),(x,y,8.69),.37,n=12,color=CAP)
    # South raised rooflight on a continuous curb.
    roof.box(-1.14,1.14,-26.08,-12.46,8.01,8.48,'metal',CAP,'d')
    light=Mesh()
    for s in (-1,1):
        light.extrude([(0,9.09),(s*1.13,8.43),(s*1.13,8.52),(0,9.18)],12.45,26.09,'glass',GLASS)
        if not lod:
            for j in range(10):
                x=12.48+j*1.51
                light.tube((x,0,9.18),(x,s*1.13,8.52),.043,n=5,color=SASH)
    for x in (12.48,26.06):
        cap=[(x,-1.13,8.46),(x,1.13,8.46),(x,0,9.15)]
        light.poly(cap if x>20 else cap[::-1],'glass',GLASS)
    roof.add(light,yaw=-math.pi/2)
    m.add(roof,yaw=math.radians(-5.1))
