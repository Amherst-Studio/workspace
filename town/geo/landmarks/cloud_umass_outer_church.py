"""Church on North Pleasant Street beside the campus, toa-10511.

The record has no name; it says "church", 1962, two storeys. The place fits the First Baptist Church, which moved to North Pleasant
 Street from downtown in 1957 (read in a public history page), but nothing read describes the building, so the name is not certain.
MEASURED (2015 public laser scan): nave with a gable roof, ridge 10.85 m, eaves about 6.7 m, its front bay narrower than the rest;
 steeple near the front - a 2.6 m square base to 13.6 m and a thin spire to 22.4 m; flat-roofed block at 5.5 m with a pointed north end;
 lower flat block at 5.15 m to the west; roof units; terrace at 2.7 m along the south. The ground drops 3 m from the front to the west.
MEASURED (record): the outline. INFERRED: the terrace roofs a lower floor that is open to the south; two storeys on the downhill side.
INVENTED: brick and white trim, all windows and doors, the shape of the spire, porch, railing, planting beds, colours. No photograph.
SEAT: the model keeps the heights of the scan; the ground file (raised 2.5) reads 2.36 m lower, so the seat is .14.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_outer import *

NAME='cloud_umass_outer_church';IDS=['toa-10511'];A=20.4
SEAT={'toa-10511':.14}
BRICK='#9a5a45';BRICK2='#87503f';WHITE='#ebe8df';LIME='#cfc8b9';ROOF='#5b5f62';CAP='#8b9090';GL=('#31434c','#3a4d57');FOOT=-2.4
G={0:[-2.66,-2.44],1:[-2.44,-1.62],2:[-1.62,-1.29],3:[-1.29,-.33],4:[-.33,-.04],5:[-.04,.12],6:[.12,.32,.22],7:[.22,.26],8:[.26,.1],9:[.1,.27,.31,.26,-.15],10:[-.15,-.38],11:[-.38,-.45],12:[-.45,-.45],13:[-.45,-.45],
   14:[-.45,-1.72,-2.67,-3.62],15:[-3.62,-3.85],16:[-3.85,-2.81],17:[-2.81,-3.2],18:[-3.2,-3.29],19:[-3.29,-3.4],20:[-3.4,-3.31],21:[-3.31,-3.18],22:[-3.18,-3.24,-3.14],23:[-3.14,-3.08],24:[-3.08,-2.92,-2.95,-2.42],25:[-2.42,-2.66]}
U0,U1,U2,V,VF,C=-2.2,21.9,23.05,7.2,5.2,.05                      # nave: west end, shoulders, front; half widths; ridge line
RZ,SL=10.88,.568;rz=lambda u,v:RZ-SL*abs(v-C)
Z=[dict(name='nave',poly=Polygon([(U0,-V),(U1,-V),(U1,-VF),(U2,-VF),(U2,VF),(U1,VF),(U1,V),(U0,V)]),deck=6.7,top=6.7,roof=False),
   dict(name='mid',poly=Polygon([(-13.5,-7.2),(U0,-7.2),(U0,V),(-.8,V),(-.8,16.8),(-4.3,18.4),(-7.8,16.8),(-7.8,12.5),(-13.5,12.5)]),deck=5.5,top=5.62,roof=True),
   dict(name='west',poly=Polygon([(-23.1,2.85),(-13.5,2.85),(-13.5,12.5),(-23.1,12.5)]),deck=5.12,top=5.24,roof=True),
   dict(name='terrace',poly=Polygon([(-17,-5.5),(-17,-11.1),(-12.7,-11.1),(-12.7,-13.7),(-.5,-13.7),(-.5,-12.5),(15.55,-12.5),(15.55,-9.5),(17.3,-9.5),(19.2,-8.7),(19.2,-7.2),(-13.5,-7.2),(-13.5,-5.5)]),deck=2.68,top=2.68,roof=True)]

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,-2.36)
    lite=lambda x,w,z0,z1,k=0,**o:W(x,w,z0,z1,head=None,frame=WHITE,glass=GL[k%2],**o)
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];ex=[];top=z['top'];gm=g((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);col=BRICK
        def band(f,z0,z1,d,c=LIME,slot='stone'):
            a,e=f.ends
            for x0,x1 in sorted((w['x0'],w['x1']) for w in o if w['z0']<z1 and w['z1']>z0)+[(e,e)]:
                if x0-a>.05:bx(f,a,x0,0,d,z0,z1,c,slot,'b')
                a=max(a,x1)
        if n=='nave':
            if s in 'NS' and L>15:                                # seven tall windows a side, brick piers between
                xs=[abs(u-p0[0]) for u in (1.0,4.3,7.6,10.9,14.2,17.5,20.4)]
                o=[W(x,1.35 if i<6 else 1.0,3.45,6.05,arch=True,stonearch=True,bars=(1,3),frame=WHITE,glass=GL[i%2]) for i,x in enumerate(xs)]
                def piers(f,L):
                    for u in (-.65,2.65,5.95,9.25,12.55,15.85,19.05,21.55):
                        x=abs(u-p0[0]);bx(f,x-.24,x+.24,0,.3,max(low,-1.0),6.2,BRICK2,'brick','bd');bx(f,x-.28,x+.28,0,.36,6.2,6.32,LIME,'stone','b')
                ex.append(piers)
            if s=='E' and L>9:                                    # front
                x=L/2;o=[W(x,2.2,2.64,5.35,door=True,frame=WHITE,leaf='#6b2f27',head=None,depth=.4),W(x-3.5,1.05,3.45,6.0,arch=True,stonearch=True,bars=(1,3),frame=WHITE,glass=GL[0]),W(x+3.5,1.05,3.45,6.0,arch=True,stonearch=True,bars=(1,3),frame=WHITE,glass=GL[1])]
                def porch(f,L):
                    bx(f,x-2.0,x+2.0,0,2.1,1.5,2.62,LIME,'concrete','bd')
                    for t in (-1,1):
                        if lod:bx(f,x+t*1.6-.18,x+t*1.6+.18,1.4,1.76,2.62,5.7,WHITE,'wood','bdu')
                        else:
                            column(f,x+t*1.6,1.6,2.62,5.7,.2,12,WHITE);bx(f,x+t*1.6-.17,x+t*1.6+.17,0,.12,2.62,5.7,WHITE,'wood','b');lamp(f,x+t*2.15,4.4)
                            a,c=sorted((x+t*2.35,x+t*4.9));bx(f,a,c,.02,1.5,1.5,2.95,BRICK2,'brick','bd');bx(f,a-.04,c+.04,.02,1.54,2.95,3.03,LIME,'stone','bd');q(f,a+.1,c-.1,2.9,2.94,1.2,'#4d6b3a')
                    bx(f,x-1.9,x+1.9,0,1.85,5.7,6.15,WHITE,'wood','b');f.poly([(x-2.05,-2.0,6.15),(x+2.05,-2.0,6.15),(x,-2.0,7.2)],'wood',WHITE)
                    for t in (-1,1):
                        p=[(x+t*2.15,-2.05,6.15),(x,-2.05,7.25),(x,0,7.25),(x+t*2.15,0,6.15)];f.poly(p if t<0 else p[::-1],'roof_asphalt',ROOF)
                        p=[(x+t*2.15,-2.05,6.0),(x,-2.05,7.1),(x,-2.05,7.25),(x+t*2.15,-2.05,6.15)];f.poly(p if t<0 else p[::-1],'wood',WHITE)
                ex.append(porch)
        elif n=='mid':
            col=BRICK if s!='N' else BRICK
            if nb is None and abs(p0[1]-p1[1])>.3 and abs(p0[0]-p1[0])>.3:    # the two faces of the pointed end: tall narrow lights
                o=[lite(x,.55,2.75,5.0,k,bars=(0,3),depth=.3) for k,x in enumerate(bays(L,3,.45))]
            elif s=='E' and nb is None:
                o=[W(6.9,2.0,2.42,4.75,door=True,frame='#767d7f',leaf='#4a5356',head=None,depth=.3)]+[lite(x,1.3,3.2,4.75,k,bars=(1,0)) for k,x in enumerate((1.7,4.2))]
                ex.append(lambda f,L:(bx(f,5.5,8.3,0,1.7,4.95,5.15,CAP,'metal','b'),bx(f,5.7,8.1,0,1.8,1.4,2.4,LIME,'concrete','bd'),None if lod else (f.tube((5.65,-1.55,2.4),(5.65,-1.55,4.95),.06,n=8,slot='metal',color=CAP,caps=False),f.tube((8.15,-1.55,2.4),(8.15,-1.55,4.95),.06,n=8,slot='metal',color=CAP,caps=False),lamp(f,5.5,3.9))))
            elif s=='S':
                o=[lite(x,1.5,3.55,4.95,k,bars=(1,0)) for k,x in enumerate(bays(L,4)) if k!=2]+[W(bays(L,4)[2],1.9,2.72,4.95,door=True,frame='#767d7f',leaf='#4a5356',head=None)]
            elif s in 'WN':
                k_=max(1,round(L/3.2));o=[lite(x,1.5,3.45,4.9,k,bars=(1,0)) for k,x in enumerate(bays(L,k_))]
                if s=='W' and low<-1 and L>6:o+=[lite(x,1.5,.35,1.75,k,bars=(1,0)) for k,x in enumerate(bays(L,k_)) if k!=k_-1]+[W(bays(L,k_)[-1],1.1,gm+.12,gm+2.4,door=True,frame='#767d7f',leaf='#4a5356',head=None)]
            ex.append(lambda f,L:band(f,2.98,3.16,.05) if low<2.6 else None)
        elif n=='west':
            k_=max(1,round(L/3.2));o=[lite(x,1.6,3.25,4.65,k,bars=(1,0)) for k,x in enumerate(bays(L,k_))]+[lite(x,1.6,.15,1.55,k,bars=(1,0)) for k,x in enumerate(bays(L,k_)) if not(s=='S' and k==1)]
            if s=='S':x=bays(L,k_)[1];o.append(W(x,1.9,gm+.14,gm+2.45,door=True,frame='#767d7f',leaf='#4a5356',head=None));ex.append(lambda f,L:(bx(f,x-1.4,x+1.4,0,1.3,gm+2.6,gm+2.78,CAP,'metal','b'),None if lod else lamp(f,x+1.3,gm+1.9)))
            ex.append(lambda f,L:band(f,2.75,2.93,.05))
        else:
            if L>5 and s in 'SW':
                k_=max(1,round(L/3.0));X=bays(L,k_);o=[lite(x,1.7,.1,1.75,k,bars=(1,0)) for k,x in enumerate(X) if not(L>14 and k==2)]
                if L>14:
                    x=X[2];o.append(W(x,2.0,gm+.12,gm+2.45,door=True,frame='#767d7f',leaf='#4a5356',head=None));ex.append(lambda f,L:None if lod else (bx(f,x-1.3,x+1.3,0,1.2,gm+2.6,gm+2.75,CAP,'metal','b'),lamp(f,x+1.25,gm+1.9)))
            ex.append(lambda f,L:bx(f,f.ends[0],f.ends[1],0,.12,2.38,2.685,LIME,'concrete','b'))
        ops=clear(o,p0,p1,g,.15) if nb is None else o
        o[:]=ops
        return dict(color=col,ops=o,extra=(lambda f,L:None) if lod and n!='nave' else (lambda f,L:[e(f,L) for e in ex]))
    mass(m,Z,lod,FOOT,look,deckcol='#8d9092',cope=LIME,back=BRICK2)
    # ---- terrace paving and rail
    T=Z[3]['poly']
    if not lod:
        flat(m,T.buffer(-.35),2.70,'concrete','#b9b3a7')
        rail=[(-13.65,-5.6),(-16.85,-5.6),(-16.85,-10.95),(-12.55,-10.95),(-12.55,-13.55),(-.65,-13.55),(-.65,-12.35),(15.4,-12.35),(15.4,-9.4)]
        for a,c in zip(rail,rail[1:]):
            L=math.dist(a,c);k=max(1,round(L/1.8));P=lambda t:(a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t)
            for z in (3.1,3.68):m.tube((*a,z),(*c,z),.024,n=5,slot='metal',color=IRON,caps=False)
            for i in range(k):m.tube((*P(i/k),2.69),(*P(i/k),3.7),.026,n=5,slot='metal',color=IRON,caps=False)
        for u in (3,9.2):face(m,(u,-7.2),(u+1,-7.2),lambda f,L:bench(f,.5,2.6,2.7))
    # ---- nave roof, gables and boards
    o=.18;e=o*.5
    for s in (-1,1):
        y=lambda v:C+s*v
        P=[(U0-o,y(V+o-.05)),(U1+o,y(V+o-.05)),(U1+o,y(VF+o)),(U2+o,y(VF+o)),(U2+o,C),(U0-o,C)]
        flat(m,Polygon(P),rz,'roof_asphalt',ROOF)
        run=[(P[0],P[1]),(P[1],P[2]),(P[2],P[3]),(P[3],P[4]),(P[5],P[0])]
        for a,c in run:
            q_=[(*a,rz(*a)-.26),(*c,rz(*c)-.26),(*c,rz(*c)),(*a,rz(*a))];m.poly(q_ if s<0 else q_[::-1],'wood',WHITE)
        if not lod:
            I=[(U0,y(V)),(U1,y(V)),(U1,y(VF)),(U2,y(VF)),(U2,C),(U0,C)]
            for j in (0,1,2,3):
                a,c,d,h=P[j],P[j+1],I[j+1],I[j];q_=[(*t,rz(*t)-.26) for t in (h,d,c,a)];m.poly(q_ if s<0 else q_[::-1],'wood',WHITE)
            a,c,d,h=P[5],P[0],I[0],I[5];q_=[(*t,rz(*t)-.26) for t in (h,d,c,a)];m.poly(q_ if s<0 else q_[::-1],'wood',WHITE)
    t=.2
    m.poly([(U0,C+V-.05,6.7),(U0,C-V+.05,6.7),(U0,C,RZ-t)],'brick',BRICK)
    m.poly([(U2,-VF,6.7),(U2,VF,6.7),(U2,VF,rz(0,VF)-t),(U2,C,RZ-t),(U2,-VF,rz(0,-VF)-t)],'brick',BRICK)
    for s in (-1,1):
        p=[(U1,s*V,6.7),(U1,s*VF,6.7),(U1,s*VF,rz(0,s*VF)-t),(U1,s*V,max(6.705,rz(0,s*V)-t))];m.poly(p[::-1] if s>0 else p,'brick',BRICK)
        p=[(U1,s*VF,6.7),(U2,s*VF,6.7),(U2,s*VF,rz(0,s*VF)-t),(U1,s*VF,rz(0,s*VF)-t)];m.poly(p[::-1] if s>0 else p,'brick',BRICK)
    def rose(f,L):                                                # round window high in the front
        x=L/2;c=8.75;K=16;R=lambda r:[(x+r*math.cos(i*math.tau/K),c+r*math.sin(i*math.tau/K)) for i in range(K)];i_,o_=R(.72),R(.95)
        f.poly([(a,-.03,z) for a,z in i_],'glass',GL[0])
        if lod:return
        for k in range(K):j=(k+1)%K;f.poly([(o_[k][0],-.07,o_[k][1]),(o_[j][0],-.07,o_[j][1]),(i_[j][0],-.07,i_[j][1]),(i_[k][0],-.07,i_[k][1])],'stone',LIME)
        for k in range(4):
            a=k*math.pi/4;ux,uz=math.cos(a),math.sin(a);f.poly([(x-ux*.72+uz*.025,-.05,c-uz*.72-ux*.025),(x+ux*.72+uz*.025,-.05,c+uz*.72-ux*.025),(x+ux*.72-uz*.025,-.05,c+uz*.72+ux*.025),(x-ux*.72-uz*.025,-.05,c-uz*.72+ux*.025)],'wood',WHITE)
    face(m,(U2,-VF),(U2,VF),rose)
    # ---- steeple
    a,c=18.65,21.25;v0,v1=-1.2,1.4;um,vm=(a+c)/2,(v0+v1)/2
    m.box(a,c,v0,v1,9.6,13.45,'wood',WHITE,'du');m.box(a-.14,c+.14,v0-.14,v1+.14,13.3,13.55,'wood',WHITE,'')
    if not lod:
        m.box(a-.07,c+.07,v0-.07,v1+.07,11.15,11.3,'wood',WHITE,'')
        for p0,p1 in (((a,v0),(c,v0)),((c,v0),(c,v1)),((c,v1),(a,v1)),((a,v1),(a,v0))):
            face(m,p0,p1,lambda f,L:(louvre(f,L/2,1.1,11.55,12.95),bx(f,L/2-.68,L/2-.55,0,.1,11.45,13.1,WHITE,'wood','b'),bx(f,L/2+.55,L/2+.68,0,.1,11.45,13.1,WHITE,'wood','b'),bx(f,L/2-.55,L/2+.55,0,.1,12.97,13.1,WHITE,'wood','b')))
    m.tube((um,vm,13.55),(um,vm,15.2),.86,.86,8,'wood',WHITE);m.tube((um,vm,15.2),(um,vm,15.4),1.0,1.0,8,'wood',WHITE)
    m.tube((um,vm,15.4),(um,vm,21.6),.84,.05,8,'roof_seam','#dfe0db')
    if not lod:
        for k in range(8):                                        # small lights in the drum
            t_=(k+.5)*math.tau/8;r=.86*math.cos(math.pi/8)+.02;x,y=um+r*math.cos(t_),vm+r*math.sin(t_);tx,ty=-math.sin(t_),math.cos(t_)
            m.poly([(x-tx*.17,y-ty*.17,13.85),(x+tx*.17,y+ty*.17,13.85),(x+tx*.17,y+ty*.17,14.95),(x-tx*.17,y-ty*.17,14.95)],'metal','#59605f')
    m.box(um-.04,um+.04,vm-.04,vm+.04,21.4,22.5,'metal','#b79a55','d');m.box(um-.04,um+.04,vm-.33,vm+.33,21.98,22.06,'metal','#b79a55','')
    # ---- roof units, as scanned
    m.box(-13.0,-12.2,1.9,9.0,5.12 if lod else 5.5,6.0,'metal_panel','#9a9f9f','d');m.box(-11.5,-9.6,5.9,7.4,5.5,6.45,'metal_panel','#9a9f9f','d')
    if not lod:
        m.box(-11.6,-9.5,5.8,7.5,5.5,5.62,'metal',DARK,'d');m.tube((-10.55,6.65,6.45),(-10.55,6.65,6.7),.5,n=12,slot='metal',color=METAL)
        for u,v in ((-5,-3),(-8,1),(-4.3,12),(-18,8)):m.tube((u,v,5.1),(u,v,5.95),.12,n=8,slot='metal',color=METAL)
        for u,v,w in ((U0+.35,V,'n'),(U1-.35,V,'n')):face(m,(u+.2,V),(u-.2,V),lambda f,L:f.tube((.2,-.08,1.9 if u>0 else 5.5),(.2,-.08,6.6),.05,n=6,slot='metal',color=WHITE,caps=False))
draw.angle=A
build=turned(draw)
