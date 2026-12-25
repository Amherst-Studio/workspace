"""Motel on Route 9, Hadley (ma-113990_901591): a long two-storey 1966 motor lodge with a taller 1990s wing across its north end.

READ (local newspaper and planning reports, text only): opened as a motor lodge in 1966; its steep lobby building was taken
 down and an addition of 40 rooms built in the middle of the 1990s; about 100 rooms. No report describes materials.
MEASURED (2015 public laser scan): the long wing's shallow gable, ridge 7.3 m and eaves 5.5 m, with the recess on its west
 side; the north wing's flat roof at 11.7 m behind a sloping screen from 12.0 to 13.7 m that turns every corner; two stair
 and lift tops at 13.6 and 12.4 m; the one-storey lobby at 5.2 m with the same screen to 6.9 m; the low links at 5.0, 6.2
 and 6.3 m; two roof units; a canopy on the west side and one in front of the lobby.
MEASURED (record): the outline, built 1966.
INFERRED: three storeys in the north wing and two in the long wing from the heights; room bays about 3.7 m wide; the main
 door is under the lobby canopy, which runs out of the scan (its length is a guess).
INVENTED: brick, stucco, brown shingles and all colours, every window and door, air conditioners, lamps, steps, benches and
 vents. There is no sign and no brand on the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_motel';IDS=['ma-113990_901591'];A=34.15
SEAT={'ma-113990_901591':-1.24}   # the model keeps the heights of the scan; the game ground here is that much lower
BRK='#94604a';STU='#cdc3ab';STU2='#b9ac91';MAN='#5d4c42';RF='#6a645d';TR='#e0dccf';FR='#5b5148';UNIT='#a39d90'
G0={0:[-.31,-.08,-.09],1:[-.09,-.08,-.07,-.01,.14,.35,.63,.53,.6,.57,.22],2:[.22,.38],3:[.38,.51],4:[.51,-.49],5:[-.49,-.36,-.14,-.02,.04],6:[.04,-.43],7:[-.43,-.56],
 8:[-.56,-1.03,-1.12,-1.12,-1.11,-1.07,-1.19,-1.2],9:[-1.2,-1.14],10:[-1.14,-1.12],11:[-1.12,-1.15],12:[-1.15,-1.2],13:[-1.2,-1.16],14:[-1.16,-1.18],15:[-1.18,-1.25],
 16:[-1.25,-1.15,-1.22,-1.19,-1.23,-1.24,-1.35],17:[-1.35,-1.28,-1.31,-1.35,-1.31],18:[-1.31,-1.24,-1.22,-1.23,-1.23,-1.2,-1.16,-1.13,-1.14,-1.16,-1.19,-1.18,-1.16,-1.18,-1.16,-1.17,-1.04],
 19:[-1.04,-1.03],20:[-1.03,-.28],21:[-.28,-.31]}
FN=(1.75,4.95,8.15);FW=(.22,2.85);FL=1.22        # floors of the north wing, the long wing and the lobby
CR=3.07                                          # ridge of the long wing

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-1.24);k=dict(color=MAN,trim=TR,thick=.24);far=60
    def P(ax,at_,r,z=12.0):return slope_(ax,at_,z,r)
    cap=(0,0,13.7);N=P('v',44.68,-.95);E=P('u',7.75,-1.0)
    # the screen: one hipped block for every step of the outline, all with the same slope
    B1=Body((-32.72,8.5,35.16,45.33),[P('u',-32.5,1.0),N,E,P('v',35.9,1.05),cap],**k)
    B2=Body((-30.86,8.5,29.25,45.33),[P('u',-30.6,1.05),N,E,P('v',30.2,1.05),cap],**k)
    B3=Body((-28.7,-24.6,27.1,45.33),[P('u',-28.0,1.05),N,P('v',28.05,1.05),cap],**k)
    B4=Body((5.6,8.5,30.7,45.33),[E,N,P('v',31.3,1.05),cap],**k)
    led=[Body(q_,[(0,0,12.0)],color=MAN,trim=TR,thick=.24) for q_ in ((-32.72,8.5,35.0,45.33),(-30.86,-24.6,29.25,45.33),(-28.7,-24.6,27.1,45.33),(5.6,8.5,30.7,45.33))]
    scr=[B1,B2,B3,B4,*led]
    k2=dict(k,thick=.22);c2=(0,0,6.95)
    LB=Body((8.3,18.55,30.2,45.3),[slope_('u',17.6,5.4,-1.0),slope_('v',44.95,5.4,-1.05),slope_('v',30.9,5.4,1.0),c2],**k2);LL=Body((8.3,18.55,30.2,45.3),[(0,0,5.36)],**k2)
    k3=dict(color=RF,trim=TR,thick=.26)
    wing=[Body((-8.15-.3,14.29+.3,v0,v1),[slope_('u',CR,7.28,.16),slope_('u',CR,7.28,-.16)],**k3) for v0,v1 in ((-61.68,-28.18),(-14.11,23.32))]
    rec=Body([(.63,-28.6),(14.59,-28.6),(14.59,-13.7),(.63,-13.7),(.63,-17.95),(-3.36,-17.95),(-3.36,-25.34),(.63,-25.34)],[slope_('u',2.8,6.2,.16),slope_('u',CR,7.28,-.16)],**k3)   # beside the recess
    link=Body((-1.36,10.13+.25,23.2,25.6),[slope_('u',4.4,6.35,.185),slope_('u',4.4,6.35,-.165)],**k3)
    F=lambda n,a,d,h:(n,a,d,dict(par=h))
    I=[(-30.75,42.72),(-30.75,37.7),(-28.3,37.7),(-28.3,32.45),(-25.75,32.45),(-25.75,30.0),(-24.7,30.0),(-24.7,27.75),(1.2,27.75),(1.2,30.95),(5.6,30.95),(5.65,30.95),(5.65,42.72)]
    def cut(L,*holes):                                       # keep only the rim of the hipped blocks, in simple pieces
        O=[]
        for q_ in L:
            for g_ in parts(q_.poly.difference(shp.union_all(holes))):O.append(Body(g_,q_.planes,q_.slot,q_.color,q_.trim,q_.thick))
        return O
    scr=cut(scr,Polygon(I).buffer(-.06,join_style=2),box(1.2,25,5.55,30.9),box(-24.64,26,5.55,30));lob=cut((LB,LL),box(8,32.96,15.49,43.04))
    Z=tile(R,[F('stair',(1.2,5.6,28.3,30.95),13.55,.08),F('lift',(.6,6.2,25.6,28.3),12.35,.08),F('edge',(-24.7,.6,27.0,27.75),12.1,0),F('deck',I,11.72,0),
        F('pocket',(-31,-28.5,27,29.45),4.95,.08),('scr',[(-33,46),(-33,29.45),(-28.5,29.45),(-28.5,27),(-24.7,27),(-24.7,30.95),(8.3,30.95),(8.3,46)],0,dict(bodies=scr)),
        F('ldeck',(8.3,15.55,32.9,43.1),5.18,0),('lobby',(8.3,19,30.37,46),0,dict(bodies=lob)),F('mid',(5.6,10.2,25.6,30.96),6.12,.1),('link',(-1.2,10.2,23.2,25.6),0,dict(bodies=[link])),
        ('rec',(-4,15,-28.48,-13.81),0,dict(bodies=[rec])),F('conn',(-10.2,-1.2,23.2,27.4),4.95,.08)],('wing',0,dict(bodies=wing)))
    room=lambda x,z,w=2.2:W(x,w,z+.72,z+2.15,bars=(1,0),frame=FR,depth=.12,sill=False,head=None)
    def acs(f,o,Fs,col=UNIT):
        if lod:return
        for v in o:
            if not v.get('door') and v['x1']-v['x0']>2:
                x=(v['x0']+v['x1'])/2;z=v['z0'];bx(f,x-.53,x+.53,0,.13,z-.52,z-.12,col,'metal')
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];out=nb is None
        if n in('stair','lift'):return dict(color=STU2,slot='stucco',ops=[W(L/2,1.0,FN[2]+1,FN[2]+2.1,bars=(0,1),frame=FR,depth=.1)] if n=='lift' and s=='S' else [])
        if n in('deck','ldeck'):return dict(color=TAR,slot='roof_membrane')
        if n in('scr','edge','pocket'):
            if nb is not None and nb['name'] in('deck','stair','lift','edge','mid') and n!='edge':return dict(color='#7a746b',slot='roof_membrane')
            # x of the bays is counted along the whole wall
            if out or n in('scr','edge'):
                if L>5:
                    k_=max(1,round((L-.8)/3.72));X=bays(L,k_,.4)
                    for i,x in enumerate(X):
                        for j,f_ in enumerate(FN):
                            if n=='pocket' and j:continue
                            if nb is not None and j==0:continue
                            if s=='N' and i==k_//2:
                                o.append(W(x,1.3,f_+.7,f_+2.3,bars=(0,1),frame=FR,depth=.18));continue   # the stair; the ground is too high for a door
                            if s=='W' and i==1 and L<12:o.append(W(x,1.3,f_+.7,f_+2.3,bars=(0,1),frame=FR,depth=.14));continue
                            o.append(room(x,f_))
                elif s=='W' and out and L>3:                 # the side door under the canopy
                    o=[]
                elif L>1.7:o=[W(L/2,1.0,f_+.8,f_+2.2,bars=(0,1),frame=FR,depth=.12) for f_ in FN[(1 if nb is not None else 0):] if n!='pocket']
            if s=='W' and out and abs(p0[1]-35.16)<.1:
                o=[W(1.0,1.15,FN[0]+.02,FN[0]+2.25,door=True,frame=FR,leaf='#5a4c42',depth=.16)]+[room(3.4,f_) for f_ in FN]
            def dress(f,L,o):
                acs(f,o,FN);a,e=f.ends;lo=at(f.low,L/2)
                for z_ in FN[1:]:
                    if lo<z_-.6 and n!='pocket':bx(f,a+.004,e-.004,0,.05,z_-.32,z_-.1,TR,'stucco')
                if lod or not out:return
                if L>9:downpipe(f,.35,11.7);downpipe(f,L-.35,11.7)
                for v in o:
                    if v.get('door'):lamp(f,v['x1']+.4,v['z0']+1.95);bx(f,v['x0']-.4,v['x1']+.4,0,1.2,v['z1']+.2,v['z1']+.34,MAN,'wood','b')
            return dict(color=STU,slot='stucco',ops=o,base=(FN[1]-.32,'brick',BRK),extra=dress)
        if n=='lobby':
            if not out:return dict(color=TAR,slot='roof_membrane')
            if s=='E':
                c=40.6-p0[1];o=[W(c,2.6,FL,FL+2.5,door=True,frame=FR,leaf='#50483f',depth=.25)]+[W(x,2.3,FL+.3,FL+2.6,bars=(2,1),frame=FR,depth=.15) for x in (2.2,5.2,13.0)]
            else:o=[W(x,2.0,FL+.55,FL+2.5,bars=(1,1),frame=FR,depth=.15) for x in bays(L,max(1,round(L/3.2)),.3)]
            def lb(f,L,o):
                if lod:return
                bx(f,f.ends[0],f.ends[1],0,.06,FL+3.05,FL+3.3,TR,'stucco')
                if s=='E':
                    for t in (-1,1):lamp(f,40.6-p0[1]+t*1.75,FL+2.0)
            return dict(color=STU,slot='stucco',ops=o,base=(FL+.24,'brick',BRK),extra=lb)
        if n in('mid','link','conn'):
            if not out:return dict(color=STU2,slot='stucco')
            zf=1.3 if n=='conn' else .5
            o=[W(x,1.5,zf+1.0,zf+2.4,bars=(1,0),frame=FR,depth=.12) for x in bays(L,max(1,round(L/3.2)),.3)] if L>2.2 else []
            if n=='mid' and s=='E':o=[W(1.6,1.5,1.0,3.2,door=True,frame=FR,leaf='#5a4c42',depth=.16)]
            return dict(color=BRK,slot='brick',ops=o,base=None,extra=lambda f,L,o:None if lod else [lamp(f,v['x1']+.3,v['z0']+1.9) for v in o if v.get('door')])
        # the long wing: brick ends, stucco between brick piers on the sides
        if not out:return dict(color=STU2,slot='stucco')
        sd=s in 'EW';X=[];k_=0
        if sd and L>5:
            k_=max(1,round((L-.6)/3.66));X=bays(L,k_,.3)
            for i,x in enumerate(X):
                dr=k_>8 and s=='E' and i==k_//3
                for j,f_ in enumerate(FW):
                    if dr:o.append(W(x,1.25,f_+(0 if j==0 else .7),f_+(2.2 if j==0 else 2.1),bars=(0,1),door=j==0,frame=FR,leaf='#5a4c42',depth=.18))
                    else:o.append(room(x,f_))
        elif s=='S' and L>12:
            c=CR-p0[0];o=[W(c,1.7,FW[0],FW[0]+2.2,door=True,frame=FR,leaf='#5a4c42',depth=.2),W(c,1.7,FW[1]+.6,FW[1]+2.2,bars=(1,1),frame=FR,depth=.16)]+[W(c+t*6.4,1.1,f_+.9,f_+2.1,bars=(0,1),frame=FR,depth=.12) for t in (-1,1) for f_ in FW]
        elif s in 'NS' and L>6:o=[W(L*.45,1.1,f_+.9,f_+2.1,bars=(0,1),frame=FR,depth=.12) for f_ in FW]+([W(L*.8,1.1,FW[0],FW[0]+2.15,door=True,solid=True,frame=FR,leaf='#5a4c42',depth=.14)] if s=='S' else [])
        def side_(f,L,o):
            acs(f,o,FW);a,e=f.ends
            if sd:bx(f,a+.004,e-.004,0,.05,FW[1]-.3,FW[1]-.06,TR,'wood')
            if lod:return
            if k_>1:
                w=(L-.6)/k_
                for i in range(0,k_+1,2):
                    x=min(max(.3+w*i,a+.23),e-.23);bx(f,x-.2,x+.2,0,.11,-.9,5.2,BRK,'brick','bdu')
            for v in o:
                if v.get('door'):lamp(f,v['x1']+.38,2.15);bx(f,v['x0']-.4,v['x1']+.4,0,1.2,v['z1']+.12,v['z1']+.26,MAN,'wood','b');bx(f,v['x0']-.3,v['x1']+.3,0,1.3,-.6,v['z0']-.02,'#a9a498','concrete','bd')
            if k_>8:
                for i in range(3,k_,6):downpipe(f,.3+w*i+.35,5.2)
        return dict(color=STU if sd else BRK,slot='stucco' if sd else 'brick',ops=o,base=(.42,'brick',BRK) if sd else None,extra=side_)
    B=stand(m,Z,lod,-.9,look,cope='#8d877b',g=g)
    # canopies: in front of the lobby and over the west side door
    m.box(18.33,21.6,38.1,43.1,4.0,4.5,'wood',TR,'');m.box(18.33,21.75,37.95,43.25,4.504,4.62,'roof_asphalt',MAN,'d')
    for v in (38.45,42.75):m.box(20.95,21.4,v-.22,v+.22,-.3,4.0,'brick',BRK,'du')
    m.box(-33.0,-30.65,33.55,35.14,5.18,5.42,'wood',TR,'');m.box(-32.95,-32.75,33.6,33.8,-.3,5.18,'wood',TR,'du')
    for a in ((11.9,13.7,34.9,36.7,6.25),(12.6,14.2,39.9,42.0,6.1)):
        if lod:m.box(*a[:4],5.18,a[4],'metal_panel','#8f9593','d')
        else:plant(m,(a[0]+a[1])/2,(a[2]+a[3])/2,5.18,a[1]-a[0],a[3]-a[2],a[4]-5.18)
    if lod:return
    m.box(18.33,21.7,37.9,43.3,-.4,FL-.03,'concrete','#a9a498','d');m.box(-32.9,-30.65,33.6,35.1,-.3,FN[0]-.02,'concrete','#a9a498','d')
    for v in (36.3,44.2):f=Mesh();bench(f,0,.35,FL-.25);m.add(f,at=(18.35,v,0),yaw=math.pi/2)
    for u,v in ((-20,36),(-8,38),(-14,33),(-2,35)):m.tube((u,v,11.7),(u,v,12.25),.18,n=8,slot='metal',color=METAL)
    vents(m,B,[(CR+(1.6 if i%2 else -1.6),-57+i*7.4) for i in range(11)],.35)
draw.angle=A
build=turned(draw)
