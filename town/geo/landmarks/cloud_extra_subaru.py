"""Subaru dealer in Hadley, off Russell Street (Route 9). Opened on 20 November 2025, so no laser scan shows it.
Read (press reports, text only):
 WWLP, 20 Nov 2025 - opened; showroom 26 feet tall with large glass windows and a mezzanine, overhead doors for the service drive, waiting room;
 Daily Hampshire Gazette, 8 Feb 2024 - 31,568 square feet including a 1,400 square foot mezzanine, 20 service bays, an indoor service
  drive, about 175 feet back from Route 9, the old building comes down when the new one is ready.
Outline: 2,900 square metres = 31,200 square feet, so everything stands on one floor except the mezzanine: that fits.
Inferred: the showroom is the north end, which looks at Route 9; 20 bays = ten doors on each long side of the south wing, 4.4 m apart, which is
 exactly the length of that wing; the block that steps out on the east is the service drive; the wing is 5.9 m high (doors 3.7 m, lifts, a deck).
Invented: grey and white metal panels, the dark frame round the entrance, blue-grey band, canopies, roof units, bollards, lamps. No sign, no logo."""
from cloud_newer_common import *
NAME,IDS='cloud_extra_subaru',[]
ORIGIN=(-3626.9,4165.5);ZERO=-50.2;A=6.4;GONE=['ma-112757_900792']
GONE_WHY='the press report of 8 February 2024 says the old dealership is taken down when the new one is ready; the new building, open since 20 November 2025, stands on two thirds of its ground, and OpenStreetMap shows only the new one'
RING=[(-21.0,40.9),(-11.3,-45.8),(21.0,-42.2),(16.0,2.4),(20.5,2.9),(17.6,28.7),(6.8,27.5),(4.8,45.9),(1.4,45.5),(1.6,43.4)]
GROUND=[z-ZERO for z in (-50.87,-50.94,-50.25,-50.3,-50.26,-50.13,-49.89,-50.12,-50.3,-50.3)]
LIGHT=['#c9ccca','#c3c6c5','#cdd0ce'];GREY=['#8d9396','#878d90','#92989b'];DARK='#34393d';BLUE='#3f5568';WHT='#dfe1de';BASE=('concrete','#9a9a95')
SHOW,SERV,DRIVE=7.35,5.5,5.9          # roof decks; the parapets are .57, .4 and .45 higher
g=turned_ground(RING,GROUND,A)

def draw(m,b,lod,pieces):
    WALLS.clear();R=square(uv(b['ring'],A))
    W0,E0,E1,S0,N0,N1=-16.33,16.17,20.7,-44.27,42.97,45.07
    Z=tile(R,[('drive',(E0-6.4,22,.6,26.57),DRIVE,dict(par=.45)),('show',(-20,12,14.6,50),SHOW,dict(par=.57))],('serv',SERV,dict(par=.4)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];X=along(s,p0);top=z['deck']+z['o']['par'];gz=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L+(p1[1]-p0[1])/L*.4,p0[1]+(p1[1]-p0[1])*x/L-(p1[0]-p0[0])/L*.4)
        out=nb is None;ops=[];ex=[];col=LIGHT[0]
        if not out:                                                    # a higher wall above the next roof
            def fn(f,L,o):
                if not lod:panels(f,o,.05,L-.05,nb['deck']+.05,top-.25,GREY if n=='show' else LIGHT,1.5)
            return dict(color=GREY[0] if n=='show' else LIGHT[0],slot='metal_panel',ops=(),extra=fn)
        if n=='serv' and s in'EW' and L>30:
            lo=S0+.2;pitch=(L-1.4)/10 if s=='E' else 4.4
            for i in range(10):
                v=S0+.9+pitch*(i+.5) if s=='E' else S0+.9+4.4*(i+.5);x=X(v);zd=round(gz(x)+.05,2)
                ops.append(dict(roll(x,3.5,zd,zd+3.66,'#d4d6d3',6,2),nostep=True))
            if s=='W':
                for v in (3.4,7.2,11.):ops.append(W(X(v),1.8,1.0,2.6,bars=(1,0),frame=DARK))
                ops.append(W(X(5.3),1.0,round(gz(X(5.3))+.06,2),round(gz(X(5.3))+2.2,2),door=True,solid=True,leaf='#7f8689',nostep=True))
        if n=='serv' and s=='S':
            for u in (-13.2,-9.4,-5.6,5.6,9.4,13.2):ops.append(W(X(u),2.4,3.0,4.2,bars=(2,0),frame=DARK))
            z0=round(gz(X(0))+.05,2);ops+=[dict(roll(X(0),4.2,z0,z0+4.0,'#d4d6d3',7,2),nostep=True)]
            for u in (-11.3,11.3):zd=round(gz(X(u))+.06,2);ops.append(W(X(u),1.0,zd,zd+2.13,door=True,solid=True,leaf='#7f8689',nostep=True))
        if n=='drive' and s in'NS':
            c=L/2 if L<6 else X(17.0) if s=='N' else X(E1-2.3);zd=round(gz(c)+.05,2)
            ops.append(dict(roll(c,3.6,zd,zd+3.9,'#3f464a',6,None),glazed=True,nostep=True))
            if s=='N':ops.append(W(X(12.4),2.6,round(gz(X(12.4))+.5,2),3.6,bars=(2,1),frame=DARK))
        if n=='drive' and s=='E':
            for v in (3.6,8.3,13,17.7,22.4):ops.append(W(X(v),3.2,1.1,3.7,bars=(3,1),frame=DARK))
        G_=[]
        if n=='show' and s=='N' and L>8:G_=[(1.0,L-1.0)]
        elif n=='show' and s=='N':G_=[(.35,L-.35)]
        elif n=='show' and s=='W':G_=[(L-(N0-15.6)+.9,L-.9)] if L>27 else [(.9,L-.9)]
        elif n=='show' and s=='E' and L>5:G_=[(1.0,L-.9)]
        def fn(f,L,o):
            zb=max(gz(x) for x in (0,L/2,L))
            if n=='show':
                for a,c in G_:
                    w=c-a;curtain(f,a,c,max(.12,zb+.06),6.35,max(1,round(w/1.55)),(2.55,4.3),DARK,y=-.05,lod=lod,seed=int(p0[0]*3)%7,depth=.13)
                if not lod:
                    panels(f,o,.05,L-.05,6.45,top-.22,LIGHT,1.55)
                    for a,c in ((0.05,G_[0][0]-.02),(G_[0][1]+.02,L-.05)) if G_ else ((.05,L-.05),):
                        if c-a>.2:panels(f,o,a,c,.35,6.4,GREY,.8,joints=(2.55,4.3))
            elif not lod:
                hi=top-.22
                if n=='serv':
                    panels(f,o,.05,L-.05,zb+.45 if s!='W' else .1,hi,LIGHT,1.1,joints=(4.35,))
                    q(f,.05,L-.05,4.2,4.34,.065,BLUE,'metal')
                else:panels(f,o,.05,L-.05,.4,hi,GREY,1.13,joints=(4.35,))
            if lod:return
            for d in o:
                if d.get('roll') and d['x1']-d['x0']>3.4:
                    for x in (d['x0']-.28,d['x1']+.28):f.tube((x,-.55,gz(x)-.3),(x,-.55,gz(x)+.95),.08,n=7,slot='metal',color='#c9a23a')
                elif d.get('door'):lamp(f,(d['x0']+d['x1'])/2,d['z1']+.25);bx(f,d['x0']-.2,d['x1']+.2,0,.8,d['z1']+.62,d['z1']+.7,DARK,'metal')
            if n=='serv' and s in'EW' and L>30:
                for d in [d for d in o if d.get('roll')][::2]:lamp(f,d['x1']+.45,d['z1']+.0)
                for d in [d for d in o if d.get('roll')][1:9:3]:spout(f,d['x1']+.45,z1=top-.5,color='#b5b9b8')
            if n=='drive' and s=='E':
                meter(f,.6,n=2);canopy(f,.5,L-.5,.9,4.0,DARK,.14)
            if n=='drive' and s in'NS':
                d=next(d for d in o if d.get('roll'));canopy(f,d['x0']-.4,d['x1']+.4,1.3,d['z1']+.3,DARK,.22)
            if n=='serv' and s=='S':meter(f,X(-14.9),n=3)
            if n=='show' and s=='N' and L>8:entrance(f,L)
        def entrance(f,L):
            c=L*.5;zd=.12;w=4.6                                         # a dark frame that stands out from the glass, doors inside it
            for x in (c-w/2-.45,c+w/2):f.box(x,x+.45,-1.9,-.19,gz(c)-.6,7.55,'metal_panel',DARK,'bd')
            f.box(c-w/2,c+w/2,-1.9,-.19,3.0,3.5,'metal_panel',DARK,'blr');f.box(c-w/2,c+w/2,-1.9,-.19,7.0,7.55,'metal_panel',DARK,'blr')
            curtain(f,c-w/2,c+w/2,3.5,7.0,4,(5.2,),DARK,y=-1.0,depth=.1,seed=3)
            f.box(c-w/2,c+w/2,-2.4,-.0,gz(c)-.6,zd-.02,'concrete','#b1afa7','b')
            for i,x in enumerate((c-1.0,c)):
                f.box(x+.03,x+.97,-.34,-.2,zd,2.35,'metal',DARK,'b');f.poly([(x+.12,-.35,zd+.2),(x+.88,-.35,zd+.2),(x+.88,-.35,2.25),(x+.12,-.35,2.25)],'glass','#41565e')
                f.tube((x+(.84 if i==0 else .16),-.42,zd+.75),(x+(.84 if i==0 else .16),-.42,zd+1.5),.02,n=5,slot='metal',color='#c9cccb')
            for x in (c-w/2+.5,c+w/2-.5):lampbox(f,x)
        def lampbox(f,x):f.box(x-.12,x+.12,-1.95,-1.9,2.55,2.85,'lit_glass','#eee3bd','b')
        return dict(color=(GREY if n!='serv' else LIGHT)[0],slot='metal_panel',ops=ops,base=(max(gz(x) for x in (0,L/2,L))+.35 if s!='W' else -.05,*BASE),extra=fn)
    for z in Z:z['o'].setdefault('decks',('roof_membrane','#c8c9c4'))
    stand(m,Z,lod,-1.5,look,cope='#6f767a',g=g)
    # ---- roof
    for u,v,w,d,h,fans in ((-7,36,5.2,2.3,1.7,2),(4,30,4.2,2.2,1.6,2),(-9,22,3.0,2.0,1.4,1)):unit(m,u-w/2,u+w/2,v-d/2,v+d/2,SHOW+.02,SHOW+.35+h,lod=lod,fans=0 if lod else fans)
    for v in (-36,-22,-8,6):
        unit(m,-2.2,2.2,v-1.1,v+1.1,SERV+.02,SERV+1.75,lod=lod,fans=2)
        if lod:continue
        for u in (-10.5,10.5) if v<0 else (-10.5,):
            m.box(u-.75,u+.75,v-.75,v+.75,SERV+.02,SERV+.4,'metal','#8b9091','d');m.box(u-.68,u+.68,v-.68,v+.68,SERV+.4,SERV+.55,'glass','#a9bcc2','d')      # skylights
            m.tube((u*.62,v+5,SERV-.05),(u*.62,v+5,SERV+.75),.22,n=9,slot='metal',color='#8b9091')
            m.tube((u*.62,v+5,SERV+.75),(u*.62,v+5,SERV+.95),.34,.2,n=9,slot='metal',color='#7a8081')
    if not lod:
        m.tube((13.5,12,DRIVE),(13.5,12,DRIVE+.7),.16,n=8,slot='metal',color='#8b9091')
        for v in (-2,):m.box(12.2,13.4,v-.6,v+.6,SERV+.02,SERV+.8,'metal_panel','#a4a8a6','d')
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer','src/map.json, buildings, index 8844'))
