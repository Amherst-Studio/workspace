"""Tan Brook condominiums off East Pleasant Street, Amherst (toa-10238): a row of three stepped blocks with saltbox roofs, two homes in each.

READ (OpenStreetMap and property listings, text only): the name and that they are condominiums. No text describes the outside.
MEASURED (2015 public laser scan): each block with its ridge at 9.8 m, eaves 5.3 m on the south side and only 2.8 m on the north side, slope
 44 degrees both ways; each block stands 1.2 m further north than the one west of it; six small bays on the north side, 3.4 m high.
MEASURED (record): the outline. Its year, 1900, does not fit this shape; it looks like the 1970s or 1980s.
INFERRED: two homes in a block and an entry in every bay (one bay per home); living rooms on the high south side.
INVENTED: board siding and its three colours, all windows, skylights, doors, sliding doors, decks, fences, chimneys, vents, lamps, meters and downspouts.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME='cloud_downtown_2_tan_brook';IDS=['toa-10238'];A=-10.16
SEAT={'toa-10238':-.22}   # the model keeps the heights of the scan; the game ground here is that much lower
COL=dict(a='#9a9384',b='#8b7d6b',c='#7f8a86');TR='#dedbcf';RF='#5a5752';DR=('#6e3b34','#38505c','#4a5b43','#73603a','#4c4257','#6e3b34')
G0={0:[-.12,-.1],1:[-.1,-.14],2:[-.14,-.11],3:[-.11,-.07],4:[-.07,-.03],5:[-.03,-.09],6:[-.09,-.11],7:[-.11,-.05],8:[-.05,-.07],9:[-.07,-.01],
 10:[-.01,-.02],11:[-.02,-.06],12:[-.06,-.08],13:[-.08,-.04],14:[-.04,-.05],15:[-.05,-.07],16:[-.07,-.05],17:[-.05,-.03],18:[-.03,-.01],
 19:[-.01,.01],20:[.01,.03],21:[.03,.01],22:[.01,.01],23:[.01,.02],24:[.02,-.02],25:[-.02,-.02],26:[-.02,-.04],27:[-.04,-.04],28:[-.04,-.06],
 29:[-.06,-.07,-.18],30:[-.18,-.18,-.2,-.18],31:[-.18,-.11],32:[-.11,-.18,-.16,-.11],33:[-.11,-.07],34:[-.07,-.01,.06,-.2],35:[-.2,-.14,-.12]}
K=.98                                            # slope of every roof
BL=dict(a=(-23.12,-7.64,-7.26,4.50,-2.66),b=(-7.64,7.80,-6.12,5.75,-1.48),c=(7.80,23.12,-4.89,6.87,-.28))     # u0,u1, south and north wall, ridge
BAY=((-21.10,-18.20,'a'),(-12.30,-9.35,'a'),(-5.90,-2.96,'b'),(3.10,6.07,'b'),(9.50,12.35,'c'),(18.40,21.18,'c'))

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.22);H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    pl=lambda n:[S_(BL[n][4],9.8,K),N_(BL[n][4],9.8,K)]
    ro=dict(a=Body([(-23.42,-7.66),(-7.40,-7.66),(-7.40,-6.48),(-7.58,-6.48),(-7.58,4.86),(-23.42,4.86)],pl('a'),**H),
            b=Body([(-7.70,-6.5),(8.04,-6.5),(8.04,-5.27),(7.86,-5.27),(7.86,6.1),(-7.88,6.1),(-7.88,4.88),(-7.70,4.88)],pl('b'),**H),
            c=Body([(7.74,-5.25),(23.42,-5.25),(23.42,7.22),(7.56,7.22),(7.56,6.12),(7.74,6.12)],pl('c'),**H))
    Z=[]
    for i,(a,c,n) in enumerate(BAY):
        v=BL[n][3];s=Body((a-.22,c+.22,v-1.05,v+1.22),[N_(v+.97,3.28,.12)],**{**H,'thick':.15});Z.append(('bay%d'%i,(a-.02,c+.02,v,v+1.6),0,dict(bodies=[s,ro[n]])))
    Z=tile(R,Z+[(n,(BL[n][0]-.5,BL[n][1],BL[n][2]-.5,BL[n][3]+.02),0,dict(bodies=[ro[n]])) for n in 'ab'],('c',0,dict(bodies=[ro['c']])))
    mid=lambda n:(BL[n][0]+BL[n][1])/2
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);bay=n.startswith('bay');h=BAY[int(n[3:])][2] if bay else n;co=COL[h]
        G=lambda x:max(g(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (x-1,x,x+1))
        win=lambda x,z0,z1,w=1.1,bars=(0,1):W(x,w,z0,z1,bars=bars,frame=TR,depth=.1,sill=False,head=None,case=TR)
        if bay and nb is not None:return None
        if bay:
            i=int(n[3:])
            if s=='N':z0=max(G(L*.36)+.05,.08);o=[W(L*.36,.98,z0,z0+2.1,door=True,solid=True,leaf=DR[i],frame=TR,depth=.12,head=None,case=TR),win(L*.78,.75,2.2,.62,(0,2))]
            elif s in 'EW' and L>.6:o=[win(L/2,.95,2.2,.5,(0,1))]
        elif nb is None:
            if s=='S':
                for k in (0,1):
                    c=mid(h)+(k-.5)*7.7;f_=1 if k else -1
                    z0=max(G(X(c+f_*1.55))+.1,.12);o+=[W(X(c+f_*1.55),1.95,z0,z0+2.12,door=True,frame=TR,leaf='#d5d2c7',bars=(0,0),depth=.1,head=None,case=TR,nostep=True),win(X(c-f_*1.55),.85,2.2,1.75,(2,1))]
                    o+=[win(X(c+t),3.32,4.68,w,(k_,1)) for t,w,k_ in ((f_*1.55,1.5,1),(-f_*1.55,1.5,1))]
            elif s=='N' and L>1.2:
                k=max(1,round(L/2.6));o=[win(L*(i+.5)/k,1.0,2.2,1.05 if L>1.9 else .7,(1,0)) for i in range(k)]
            elif s in 'EW' and L>9:
                r=BL[h][4];o=[win(X(r+t),1.0,2.3) for t in (-2.9,-.4,2.3,4.8)]+[win(X(r+t),3.35,4.7) for t in (-2.6,0,2.6)]+[win(X(r),6.45,7.75,1.1,(1,1))]
        def dress(f,L,o):
            if lod:return
            trimmed(f,L,o,TR,.42)
            if nb is not None:return
            if bay:
                if s=='N':lamp(f,L*.36+.78,2.0)
                return
            if s=='S':
                for x in (.42,L-.42):spout(f,x,color=TR)
                for k in (0,1):
                    c=mid(h)+(k-.5)*7.7;f_=1 if k else -1;x=X(c+f_*1.55);zg=max(f.g(x+t,d) for t in (-1.8,0,1.8) for d in (.3,1.2,2.5));zd=max(zg+.04,.1)
                    bx(f,x-1.9,x+1.9,.02,2.5,zd-.075,zd,'#8f7f66','wood','');bx(f,x-1.85,x+1.85,.05,2.45,zg-.9,zd-.075,'#6f6453','wood','b')
                    hood(f,X(c-f_*3.2),1.9);lamp(f,X(c+f_*2.95),2.0)
                xs=[X(mid(h))]+([.24] if h=='a' else [])+([L-.24] if h=='c' else [])
                for x in xs:                                              # board fences between the decks
                    zg=f.g(x,1.5);bx(f,x-.035,x+.035,.03,2.9,zg+.06,1.75,'#8a7a62','board_batten','');bx(f,x-.06,x+.06,2.85,2.97,zg-.5,1.85,'#7a6b55','wood','');bx(f,x-.06,x+.06,.03,2.9,1.75,1.82,'#7a6b55','wood','')
            if s in 'EW' and L>9:meter(f,X(BL[h][4]+1.0),n=2);condenser(f,X(BL[h][4]-1.65))
        return dict(color=co,slot='clapboard',ops=o,base=(.32,'concrete','#98948a'),extra=dress)
    B=stand(m,Z,lod,-1.3,look,g=g)
    if lod:return
    for n in 'abc':
        u0,u1,v0,v1,r=BL[n]
        for k in (0,1):
            c=(u0+u1)/2+(k-.5)*7.7
            for t in (-1.7,1.5):                                          # skylights on the long north slope
                v=r+3.1;a=math.atan(K);ca,sa=math.cos(a),math.sin(a);zc=9.8-K*(v-r)
                q_=lambda x,y,h_:(c+t+x,v+y*ca+h_*sa,zc-y*sa+h_*ca)
                m.poly([q_(-.36,-.56,.10),q_(.36,-.56,.10),q_(.36,.56,.10),q_(-.36,.56,.10)],'glass',GLASS)
                for x0,x1,y0,y1 in ((-.44,.44,-.64,-.56),(-.44,.44,.56,.64),(-.44,-.36,-.56,.56),(.36,.44,-.56,.56)):
                    m.poly([q_(x0,y0,.12),q_(x1,y0,.12),q_(x1,y1,.12),q_(x0,y1,.12)],'metal','#6b6a66')
                for (x0,y0),(x1,y1) in (((-.44,-.64),(.44,-.64)),((.44,-.64),(.44,.64)),((.44,.64),(-.44,.64)),((-.44,.64),(-.44,-.64))):
                    m.poly([q_(x0,y0,-.05),q_(x1,y1,-.05),q_(x1,y1,.12),q_(x0,y0,.12)],'metal','#6b6a66')
        c=(u0+u1)/2;m.box(c-.55,c+.55,r+.25,r+.95,8.6,10.35,'clapboard',COL[n],'d');m.box(c-.62,c+.62,r+.18,r+1.02,10.35,10.45,'metal','#5b5a57','d')
        for t in (-.27,.27):m.tube((c+t,r+.6,10.45),(c+t,r+.6,10.85),.1,n=8,slot='metal',color='#6b6a66')
        vents(m,B,((c-5.2,r+1.2),(c+5.0,r+1.2)))
draw.angle=A
build=turned(draw)
