"""Home grandstand of Pratt Field (Lehrman Stadium), Amherst College, with the press building on top. The batch lists it as one of two long halls
south-west of the college; OpenStreetMap has it as building=grandstand, and the football field lies in front of it.
Read: rebuilt 2012-13 ("a new press box at the top of the home grandstands", "a brick paved area behind the home grandstands", low brick wall:
 Amherst magazine and the football league's page of 14 April 2012; the college's list of finished projects gives 2013).
Measured in the public laser scan of 14 May 2024: nine rows, front walk, back wall 4.6 m, ramps at both ends; press building 29.4 m long with a
 gable roof (eaves 8.1 m, ridge 9.45 m), a middle block with a hipped roof (eaves 12.25 m) and a lantern on it (eaves 15.65 m, ridge 16.7 m),
 two floodlight masts 25 m high.
Inferred: ground floor for visitors behind the stand, press level behind the last row, a filming floor in the middle block.
Invented: red brick, stone courses, slate-coloured metal roofs, windows, doors, benches, rails, steps to the track, lamps. The outline in the map
 is turned one degree and its press building sits 3 m off the middle; the model follows the scan."""
from cloud_newer_stands import *
NAME,IDS='cloud_extra_pratt_north',[]
ORIGIN=(-743.4,2287.1);ZERO=-13.45;A=-30.6;SHIFT=(-1.5,.1)
RING=[(-36.1,14.1),(30.8,-24.0),(36.2,-14.5),(27.8,-9.8),(26.8,-11.7),(13.7,-4.2),(15.9,-.4),(6.1,5.2),(7.4,7.4),(-2.3,12.9),(-3.4,10.9),(-10.8,15.1),(-13.0,11.2),(-23.2,17.0),(-22.0,19.1),(-30.5,23.9)]
GROUND=[z-ZERO for z in (-14.19,-14.26,-13.35,-13.45,-13.5,-13.62,-13.52,-13.55,-13.47,-13.51,-13.56,-13.51,-13.58,-13.6,-13.5,-13.47)]
ROOF='#50575c';WHT='#dcd9cf'
g=lambda u,v:-.02 if v>0 else -.88

def draw(m,b,lod,pieces):
    WALLS.clear();X0,X1=-36.5,36.2
    grand(m,X0,X1,(-27,-16.3,-5.4,5.4,16.2,27),lod,gap=(-14.5,14.8))
    wing=gable(-14.5,14.8,YB,7.95,8.1,9.5,over=.35,end=.3,slot='roof_seam',color=ROOF,trim=WHT);T=(-6.4,6.6,YB,10.65);L_=(-3.2,3.0,2.9,7.35)
    tower=Body((T[0]-.4,T[1]+.4,T[2]-.4,T[3]+.4),[W_(T[0],12.25,.42),E_(T[1],12.25,.42),S_(T[2],12.2,.48),N_(T[3],12.3,.27),(0,0,13.6)],'roof_seam',ROOF,trim=WHT)
    lant=gable(*L_,15.6,16.6,over=.3,end=.3,slot='roof_seam',color=ROOF,trim=WHT)
    Z=tile([(-14.5,YB),(14.8,YB),(14.8,7.95),(6.6,7.95),(6.6,10.65),(-6.4,10.65),(-6.4,7.95),(-14.5,7.95)],[('lantern',L_,15,dict(bodies=[lant])),('tower',T,12,dict(bodies=[tower]))],('wing',8,dict(bodies=[wing])))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];X=along(s,p0);ops=[];tr=dict(frame=WHT);out=nb is None;base=None
        if n=='wing' and s=='S':
            c=(p0[0]+p1[0])/2
            for i in range(3):ops.append(W(L*(i+.5)/3,L/3-.35,5.15,7.35,bars=(2,0),glass='#3a4c55',depth=.14,**tr))
        elif n=='wing' and s=='N':
            for u in ((-12.6,-10.4,-8.2) if p1[0]<0 else (8.4,10.6,12.8)):ops+=[W(X(u),1.3,5.3,7.2,bars=(1,1),**tr)]
            for u,k in ((-11.5,1),(-8.4,0)) if p1[0]<0 else ((11.7,1),(8.6,0)):ops.append(W(X(u),1.0,.1,2.25,door=True,solid=True,leaf='#3e4a44') if k else W(X(u),1.3,1.5,2.6,bars=(1,0),**tr))
        elif n=='wing' and s in'EW':
            ops+=[W(X(3.8),1.2,5.3,7.2,bars=(1,1),**tr),W(X(6.2),1.2,5.3,7.2,bars=(1,1),**tr)]+[W(X(5.7),1.05,.1,2.25,door=True,solid=True,leaf='#3e4a44')]
        elif n=='tower' and s=='S':
            for i in range(4):ops+=[W(L*(i+.5)/4,L/4-.4,5.15,7.35,bars=(2,0),glass='#3a4c55',depth=.14,**tr),W(L*(i+.5)/4,L/4-.4,9.1,11.35,bars=(2,0),glass='#3a4c55',depth=.14,**tr)]
        elif n=='tower' and s=='N':
            ops.append(W(X(.1),2.4,.08,2.9,arch=True,door=True,leaf='#3e4a44'))
            for u in (-4.2,4.4):ops.append(W(X(u),2.0,.9,2.9,bars=(1,1),arch=False,**tr))
            for u in (-4.6,-1.5,1.7,4.8):ops+=[W(X(u),1.5,5.2,7.3,bars=(1,1),**tr),W(X(u),1.5,9.3,11.2,bars=(1,1),**tr)]
        elif n=='tower' and s in'EW':
            ops+=[W(X(9.4),1.0,1.4,2.8,bars=(1,1),**tr),W(X(9.4),1.0,5.3,7.2,bars=(1,1),**tr)] if out else [W(X(v),1.2,9.75,11.3,bars=(1,1),**tr) for v in (3.6,5.3,7.0)]
        elif n=='lantern':
            k=4 if s in'NS' else 3
            for i in range(k):ops.append(W(L*(i+.5)/k,L/k-.4,13.95,15.2,bars=(1,1),frame='#7b7f7c',glass='#4d5858'))
        def fn(f,L,o):
            if lod:return
            if n!='lantern':
                for zz in (4.45,) if n=='wing' else (4.45,8.35):
                    if at(f.low,.02)<zz-.2 or out:bx(f,.0,L,0,.07,zz-.12,zz+.08,CAP,'stone')
                if out and s!='S':
                    x=0
                    for d in sorted([d for d in o if d['z0']<.5],key=lambda d:d['x0'])+[dict(x0=L,x1=L)]:
                        if d['x0']-x>.1:bx(f,x,d['x0'],0,.08,-.9,.5,'#9d978b','stone','bd')
                        x=d['x1']
                for d in o:
                    if d.get('door'):lamp(f,d['x1']+.4,2.0)
            else:trimmed(f,L,o,WHT,12)
        return dict(color='#c9c6ba' if n=='lantern' else BRK,slot='board_batten' if n=='lantern' else 'brick',ops=ops,extra=fn)
    stand(m,Z,lod,-1.2,look,cope=CAP,g=g)
    m.tube((.3,5.1,16.5),(.3,5.1,18.2),.05,.03,n=5,slot='metal',color='#c9cccb')
    if not lod:
        for x in (-10.5,10.7):m.tube((x,5,9.3),(x,5,10.1),.12,n=8,slot='metal',color='#777d7f')
    for x in (-30.5,30.5):mast(m,x,7.5,24.9,lod)
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer','src/map.json, buildings, index 25668'))
