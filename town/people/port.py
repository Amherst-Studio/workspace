"""The body step once more in plain loops, to be read next to INTEGRATE.md and carried over to C# line by line. It uses only the files in
out/ and test/port-case.json; numpy only opens the network file and fills the two distance fields.
python3 port.py         checks this version against the recorded case (made by the fast simulator, sim.py)
python3 port.py make    records the case again"""
import sys,json,math,struct,zlib
import numpy as np
from math import cos,sin,atan2,hypot,sqrt,pi
HERE=__file__.rsplit('/',1)[0] if '/' in __file__ else '.'
LOOK=json.load(open(HERE+'/out/life.json'))['look']
RING=[0,18,-18,40,-40,65,-65,95,-95,130,-130,180]
clamp=lambda v,a,b:a if v<a else b if v>b else v
wrap=lambda a:(a+pi)%(2*pi)-pi

class Ground:
    def __init__(s,area,posts):
        from ground import reach                                        # distance to the nearest marked cell centre, capped at 6 m
        d=open(f'{HERE}/out/ground-{area}.bin','rb').read();_,s.w,s.h,s.x0,s.y0,step=struct.unpack('<4siifff',d[:24]);a=np.frombuffer(zlib.decompress(d[24:],-15),np.uint8).reshape(s.h,s.w);kind=a&7;wall=kind==1
        for x,y in posts:wall[int((y-s.y0)*2),int((x-s.x0)*2)]=True
        s.kind=kind;s.Dw=reach(wall,6);s.Ds=reach(kind==2,6)
    def cell(s,F,x,y):return float(F[clamp(int((y-s.y0)*2),0,s.h-1),clamp(int((x-s.x0)*2),0,s.w-1)])
    def soft(s,F,x,y):                                                  # between cell centres
        u=(x-s.x0)*2-.5;v=(y-s.y0)*2-.5;c=clamp(math.floor(u),0,s.w-2);r=clamp(math.floor(v),0,s.h-2);a=clamp(u-c,0,1);b=clamp(v-r,0,1)
        return (float(F[r,c])*(1-a)+float(F[r,c+1])*a)*(1-b)+(float(F[r+1,c])*(1-a)+float(F[r+1,c+1])*a)*b

class Way:
    """p: a point every metre; half: free half width there; kind: link kind there. cs, ce: first and last index of the next (or present) crossing, -1 if none."""
    def __init__(s,p,half,kind):
        s.p,s.half,s.kind,s.n=p,half,kind,len(p);s.cs=[-1]*s.n;s.ce=[-1]*s.n;s.dk=[99.]*s.n;i=last=0
        while i<s.n:
            if kind[i]==3:
                j=i
                while j+1<s.n and kind[j+1]==3 and s.straight(i,j+1):j+=1               # two streets at a corner are two crossings
                for k in range(last,j+1):s.cs[k]=i;s.ce[k]=j;s.dk[k]=max(i-k,0)
                last=j+1;i=j
            i+=1
    def straight(s,a,b):
        A,B=s.p[a],s.p[b];ex,ey=B[0]-A[0],B[1]-A[1];l=hypot(ex,ey);return not (b-a>1 and l<.8*(b-a)) and all(abs((q[0]-A[0])*ey-(q[1]-A[1])*ex)<=.6*l for q in s.p[a+1:b])
    def at(s,q):                                                        # point, direction, half width, index
        q=clamp(q,0,s.n-1);a=min(int(q),max(s.n-2,0));f=q-a;b=min(a+1,s.n-1);A,B=s.p[a],s.p[b];E=s.p[min(a+2,s.n-1)];S=s.p[max(a-1,0)];dx,dy=E[0]-S[0],E[1]-S[1];l=hypot(dx,dy)
        return A[0]*(1-f)+B[0]*f,A[1]*(1-f)+B[1]*f,(dx/l if l>.05 else 1.),(dy/l if l>.05 else 0.),s.half[a],a

def lane(b,hw):
    """Metres right of the middle of the way where body b wants to walk."""
    n=b['size'];wide=hw>.7+.36*(n-1);side=(b['member']-(n-1)/2)*.78 if wide else 0.;room=max(hw-.4-((n-1)*.39 if wide else 0),0)
    o=min(room*.85,2.6)*(b['habit']*1.8-.75) if room>1.2 else min(room,.95)*b['habit']
    return side+(max(min(room,2.),o) if b['aside']>0 else o)

def follow(b,W):
    """Move the own place along the way to the nearest point just ahead (twice)."""
    for _ in range(2):
        best=1e9
        for o in(-.4,0,.15,.3,.6,1.2):
            q=clamp(b['s']+o,0,W.n-1);a=int(q);f=q-a;c=min(a+1,W.n-1);x=W.p[a][0]*(1-f)+W.p[c][0]*f;y=W.p[a][1]*(1-f)+W.p[c][1]*f;d=hypot(x-b['x'],y-b['y'])
            if d<best:best=d;s=q
        b['s']=s

def inputs(i,B,ways,cars,g):
    """The 76 numbers of body i, and the raw metres the rules use. follow() must have run for everybody first. Changes b['round'] and b['room'] for the next tick."""
    b=B[i];W=ways[i];C,S=cos(b['heading']),sin(b['heading']);loc=lambda x,y:(x*C+y*S,-x*S+y*C);px,py,dx,dy,hw,ia=W.at(b['s']);cross=W.kind[ia]==3;dk,cs,ce=W.dk[ia],W.cs[ia],W.ce[ia];left=W.n-1-b['s']
    lat=(b['x']-px)*-dy+(b['y']-py)*dx;ln=lane(b,hw);rd=b['round'];off=lat-ln-rd                   # round: metres aside to pass a car that stands on the crossing; room: metres to it
    def aim(ahead):
        q=b['s']+(clamp(b['room']-1.75,-1,.3) if abs(rd)>.01 and abs(off)>.5 else ahead);x,y,ex,ey,w,_=W.at(q);o=(lane(b,min(w,hw+.3))+rd)*max(clamp((W.n-1-q)/1.6,0,1),.8 if b['size']>1 else .25);return loc(x-ey*o-b['x'],y+ex*o-b['y'])
    nx,ny=aim(1.5+.8*b['speed']);fx,fy=aim(5+1.5*b['speed'])
    wish=b['pace']
    if b['size']>1:                                                     # level with the friends; in a row on a narrow way
        m=[k for k in range(96) if B[k]['walking'] and B[k]['party']==b['party']];sp=lambda k:B[k]['s']+(B[k]['member']*.95 if ways[k].at(B[k]['s'])[4]<=.7+.36*(B[k]['size']-1) else 0);mean=sum(map(sp,m))/len(m);wish*=clamp(1+.45*(mean-sp(i)),.45,1.28)
    wish*=clamp(.45+left/3,.4,1)
    if b['pause']>0:wish=.5*b['pace'] if abs(off)>.3 and b['pause']>2 else 0.
    f=C*dx+S*dy
    if rd!=0 and abs(off)>.5 and f>.2:wish=min(wish,.25+sqrt(5*max(b['room']-1.7,0))/f)        # not into the car I walk round
    ring=[]
    for a in RING:
        a=b['heading']+math.radians(a);t=.05
        for _ in range(7):x,y=b['x']+cos(a)*t,b['y']+sin(a)*t;t=min(t+max(min(g.cell(g.Dw,x,y),g.cell(g.Ds,x,y)+(9 if cross else 0))-.25,0),5.)
        ring.append(t)
    N=[]
    for k in range(96):
        o=B[k]
        if k==i or not o['here']:continue
        x,y=o['x']-b['x'],o['y']-b['y'];d=hypot(x,y);f,r=loc(x,y);vf,vr=loc(o['speed']*cos(o['heading'])-b['speed']*C,o['speed']*sin(o['heading'])-b['speed']*S);N.append((d*(1.7 if f<-.2 else 1),d,f,r,vf,vr,o['party']==b['party']))
    N=sorted(N)[:6];N+=[(99,99,0,0,0,0,False)]*(6-len(N))
    K=[];inside=stop=pinned=False;shut=[];room=9.;line=lat if cross and rd==0 else ln+rd;back=clamp(ln-lat,-3,3) if cross and rd==0 and abs(ln-lat)>.5 else 0.;walk=max(b['pace'],.8);brake=b['speed']**2/7;Q=LOOK
    for c in cars:
        if not c['here']:continue
        x,y=c['x']-b['x'],c['y']-b['y'];d=hypot(x,y);cc,cn=cos(c['heading']),sin(c['heading']);bad=hit=False;gap=6.;tta=0
        if ce>=0 and dk<9:
            a,e=W.p[cs],W.p[ce];ex,ey=e[0]-a[0],e[1]-a[1];L=max(hypot(ex,ey),.5);ex/=L;ey/=L;me=(b['x']-a[0])*ex+(b['y']-a[1])*ey if cross else -dk;ax,ay=a[0]-ey*line-c['x'],a[1]+ex*line-c['y'];det=cc*ey-cn*ex
            if abs(det)>=.25:
                u=(ax*ey-ay*ex)/det;m=(ax*cn-ay*cc)/det                                     # u: metres of the car to the line really walked, m: where on the line, me: where the body is
                if c['speed']<.3 and -14<u<14 and -1.5<m<L+1.5 and -1.2<m-me<3.6 and len(shut)<8:                     # a car stands across my line: which lines are shut
                    q=sorted((line+(u-3.1)*det,line+(u+3.1)*det));shut.append(q)
                    if m>me:room=min(room,m-me)
                if c['speed']<.6 and u>2.2:tta=25.
                else:tta=max(u-2.2,0)/max(c['speed'],.5)
                u1=min(u,u-back/det);u2=max(u,u-back/det)                              # on the way back to the own line the whole strip counts
                if back and (u1<2.2 and u2>-2.6 or c['speed']>=.6):tta=max(u1-2.2,0)/max(c['speed'],.5)
                wide=1.5+clamp(.15*u,0,5)
                if -wide<m<L+wide and u2>-2.6 and -14<u<80 and m-me>-1.2 and tta<14:                   # look: can the lane be crossed before the car comes, or after it has gone?
                    din=m-me-1.2;tin=max(din,0)/walk;tout=(m-me+1.2)/walk;rear=(u2+2.6)/max(c['speed'],.5)
                    if tta<tout+Q['late'] and rear>tin-Q['early']:
                        beside=u1<2.9 and m-me>.9;pinned|=beside
                        if din<=0 and not beside:inside=True                                                         # already in that lane: do not stop here
                        if din<Q['line']+brake or not cross and dk<Q['kerb']+brake:stop=True
                if -1.5<m<L+1.5 and -2.5<u<80 and m-me>-1.2:
                    hit=True;gap=clamp(tta-max(m-me-1.2,0)/max(b['pace'],.8),-6,6);bad=gap>-1.3 and tta<14
        K.append(((gap if bad else 20+tta if hit else 60+d)+d*.001,d,*loc(x,y),*loc(c['speed']*cc,c['speed']*cn),gap if bad else 6.,bad))
    goal=0.;best=1e9;b['room']=room
    if shut and (cross or dk<2.6):                                      # the nearest open line
        for to in[ln]+[v for q in shut for v in q]:
            q=abs(to-lat)+.3*abs(to)
            if abs(to)<=5.5 and not any(l+.01<to<h-.01 for l,h in shut) and q<best:best=q;goal=to-ln
    b['round']=goal
    danger=min([k[6] for k in K]+[6.]);K=sorted(K)[:2];K+=[(1e6,99,0,0,0,0,6.,False)]*(2-len(K));kerb=9. if cross or ce<0 else dk;I=[1.,nx/3,ny/3,fx/8,fy/8,b['speed']/2,wish/2,clamp(off/2,-1.5,1.5),min(hw,4)/4,b['last_acc']/3,b['last_turn']/3,clamp(1-kerb/6,0,1),float(cross),clamp((ce-b['s'])/14,0,1) if cross else 0.,clamp(1-left/6,0,1),min(b['stuck']/4,1)]
    I+=[1-t/5 for t in ring]
    for _,d,f,r,vf,vr,fr in N:I+=[f/4,r/4,vf/2,vr/2,clamp(1-d/4,0,1),float(fr)] if d<8 else [0.]*6
    for _,d,f,r,vf,vr,gp,bad in K:I+=[f/20,r/20,vf/10,vr/10,gp/6,float(bad)] if d<45 else [0.]*6
    return [clamp(v,-3,3) for v in I],dict(near=(nx,ny),wish=wish,ring=ring,people=N,kerb=kerb,gap=min(K[0][6],K[1][6]),danger=danger,halt=stop and (pinned or not inside),cross=cross)

def network(I,net,halt):
    x=I
    for l,(w,bias) in enumerate(net):
        x=[sum(x[i]*w[i][j] for i in range(len(x)))+bias[j] for j in range(len(bias))]
        if l<len(net)-1:x=[max(v,0.) for v in x]
    return x[0]*3,x[1]*3,1. if x[2]>0 or halt else 0.

def rules(b,r,k):
    want=atan2(r['near'][1],r['near'][0]);v=b['speed'];bend=0.;top=0.;soon=False;lead=9.;stop=False
    for _,d,px,py,ux,uy,fr in r['people']:
        t=clamp(-(px*ux+py*uy)/max(ux*ux+uy*uy,1e-3),0,k['look']);soon|=t<1.2
        if d>=8:continue
        mx,my=px+ux*t,py+uy*t;need=.52 if fr else k['need'];risk=clamp((need-hypot(mx,my))/need,0,1)*clamp(1.2-t/k['look'],0,1) if px>-.25 else 0.
        side=(1. if ux<-.6*v-.3 else -1. if py>0 else 1.) if abs(my)<k['right'] else -1. if my>0 else 1.
        bend+=risk*side;top=max(top,risk)
        if 0<px<2 and abs(py)<.42:
            if ux+v>.25:lead=min(lead,max(ux+v,0)+(px-.8)*k['gapk'])
            elif px<.62:stop=True
    bend*=k['bend'];w=r['wish']*(1-k['brake']*min(top*soon,1));w=min(w,max(lead,0))
    if stop:w=min(w,.25)
    R=r['ring'];lf=min(R[2],R[4],R[6]*1.3);rt=min(R[1],R[3],R[5]*1.3);bend+=(1 if lf<rt else -1)*clamp(1-min(lf,rt)/k['wall'],0,1)*k['wallk']
    if R[0]<.6:w=min(w,.5)
    if b['stuck']>2.5:w=max(w,.55)
    go=r['wish']>.05
    if go:w=max(w*clamp(1.15-abs(want)*k['slow'],.25,1),min(k['creep'],r['wish'])*(lead>.2))
    return clamp((w-v)/k['tau'],-3.5,1.8),clamp(k['gain']*wrap(want+clamp(bend,-1.2,1.2)),-3,3),float(r['halt'] or not go)

def step(b,acc,turn,stand,g,cars=()):
    a=-min(b['speed']/.1,3.5) if stand>.5 else clamp(acc,-3.5,1.8);v=clamp(b['speed']+a*.1,0,3.6);m=1.1+1.7/max(v,.45);w=clamp(turn,-m,m)
    if v<.05:w=clamp(w,-1.5,1.5)
    h=wrap(b['heading']+w*.1);x=b['x']+v*cos(h)*.1;y=b['y']+v*sin(h)*.1;d=g.soft(g.Dw,x,y)-.25
    if d<.18:
        gx=g.soft(g.Dw,x+.3,y)-g.soft(g.Dw,x-.3,y);gy=g.soft(g.Dw,x,y+.3)-g.soft(g.Dw,x,y-.3);l=max(hypot(gx,gy),.05);q=min(.18-d,.15);x+=gx/l*q;y+=gy/l*q
    for c in cars:                                                      # (only for those on or within 2 m of a crossing) a standing car is a wall
        X,Y=x-c['x'],y-c['y'];C,S=cos(c['heading']),sin(c['heading']);u=X*C+Y*S;l=Y*C-X*S;p,q=2.6-abs(u),1.1-abs(l)
        if not c['here'] or c['speed']>.3 or X*X+Y*Y>12 or p<=0 or q<=0:continue
        if q<p:q=min(q,.15)*(1 if l>0 else -1);x-=S*q;y+=C*q
        else:p=min(p,.15)*(1 if u>0 else -1);x+=C*p;y+=S*p
    return x,y,h,v                                                      # then: any two bodies nearer than .36 m are pushed half way apart each

def make():
    import sim,net as nn,life;from life import Life,Town,rnd,mix
    Y=sim.Yard('downtown');S=sim.Sim(Y,[3]);mv=nn.mover(nn.read());f=lambda v,n=6:round(float(v),n)
    for t in range(4000):
        r=getattr(S,'raw',None)
        if t>250 and r is not None:
            ok=lambda m:np.nonzero(S.move&S.on&(r['left']>8)&m)[0].tolist();G=[ok(S.size==3),ok(S.pau>1),ok(r['cross']),ok((r['kerb']<4)&(S.danger<4)),ok(S.halt),ok(S.round!=0),ok(r['pd'][:,0]<1),ok(S.dw<.6),ok(S.stuck>.2)]
            if all(G[:6]) and sum(map(bool,G))>=7:break
        S.wishes();S.step(*mv(S))
    pick=[]
    for q in G:pick+=[i for i in q if i not in pick][:3]
    who=sorted(set(pick)|{j for i in pick for j in range(96) if S.gid[j]==S.gid[i] and S.on[j] and not S.stand[j]})
    B=[dict(here=bool(S.on[i]),walking=bool(S.on[i]&~S.stand[i]),x=f(S.x[i]),y=f(S.yy[i]),heading=f(S.h[i]),speed=f(S.v[i]),s=f(S.sp[i]),pace=f(S.pace[i]),habit=f(S.habit[i]),member=int(S.mem[i]),size=int(S.size[i]),party=int(S.gid[i]),pause=f(S.pau[i]),aside=f(S.aside[i]),stuck=f(S.stuck[i]),round=f(S.round[i]),room=f(S.room[i]),last_acc=f(S.acc[i]),last_turn=f(S.turn[i])) for i in range(96)]
    cars=[dict(here=bool(S.con[0,j]),x=f(S.cp[0,j,0]),y=f(S.cp[0,j,1]),heading=f(S.ch[0,j]),speed=f(S.cv[0,j])) for j in range(sim.NC)]
    ways={i:dict(points=[[f(v,4) for v in q] for q in S.RP[i,:S.rn[i]]],half=[f(v,4) for v in S.RH[i,:S.rn[i]]],kind=S.RK[i,:S.rn[i]].tolist()) for i in who}
    I=S.wishes().copy();R=sim.rules(S);O=mv(S);s1=S.sp.copy();rd=S.round.copy();S.step(*O);exp=[dict(body=i,s=f(s1[i]),round=f(rd[i]),inputs=[f(v,5) for v in I[i]],rules=[f(q[i],5) for q in R],network=[f(q[i],5) for q in O],after=[f(q[i],5) for q in(S.x,S.yy,S.h,S.v)]) for i in pick]
    pts=[[f(S.x[i],3),f(S.yy[i],3)] for i in pick];T=Y.t;L=Life(T,7,11.8,40);P=[dict(id=p.id,kind=p.kind,people=p.n,pace=f(p.pace),key=p.key,home=p.home,work=p.work,place=p.place,state=p.state,until=f(p.until,4),trip=p.trip,to=p.route.to if p.route else None,links=p.route.links if p.route else None,length=p.route.n if p.route else None,middle=[f(v,3) for v in p.route.p[p.route.n//2]] if p.route else None) for p in L.P]
    json.dump(dict(area='downtown',note='state before a tick; expect: after wishes, movers and step with the network',posts=[[f(v,3) for v in q] for q in Y.posts],fields=[dict(at=q,wall=f(Y.soft(Y.Dw,*q)),street=f(Y.soft(Y.Ds,*q))) for q in pts],bodies=B,cars=cars,ways=ways,expect=exp,hash=[dict(keys=k,mix=mix(*k),rnd=f(rnd(*k),9)) for k in([1],[7,0,1],[7,39,11],[4294967295,5,50,3],[123456789,2,31])],life=dict(seed=7,hour=11.8,parties=40,expect=P)),open(HERE+'/test/port-case.json','w'),separators=(',',':'));print('tick',t,'bodies',pick,[len(q) for q in G])

def check():
    c=json.load(open(HERE+'/test/port-case.json'));g=Ground(c['area'],c['posts']);ways={int(i):Way(w['points'],w['half'],w['kind']) for i,w in c['ways'].items()};z=np.load(HERE+'/out/mind.npz');net=[(z[f'w{i}'].tolist(),z[f'b{i}'].tolist()) for i in range(4)];K=json.load(open(HERE+'/out/life.json'))['rules'];B=c['bodies'];E=dict(field=0,way=0,round=0,inputs=0,rules=0,network=0,after=0);bad=None
    for q in c['fields']:E['field']=max(E['field'],abs(g.soft(g.Dw,*q['at'])-q['wall']),abs(g.soft(g.Ds,*q['at'])-q['street']))
    for i,w in ways.items():follow(B[i],w)
    for e in c['expect']:
        b=B[e['body']];I,r=inputs(e['body'],B,ways,c['cars'],g);N=network(I,net,r['halt']);R=rules(b,r,K);A=step(b,*N,g,c['cars'] if r['cross'] or r['kerb']<2 else ());E['way']=max(E['way'],abs(b['s']-e['s']));E['round']=max(E['round'],abs(b['round']-e['round']))
        for n,u,v in(('inputs',I,e['inputs']),('rules',R,e['rules']),('network',N,e['network']),('after',A,e['after'])):
            d=[abs(p-q) for p,q in zip(u,v)]
            if max(d)>5e-3 and bad is None:bad=(e['body'],n,d.index(max(d)),max(d))
            E[n]=max(E[n],max(d))
    print(len(c['expect']),'bodies; largest differences:',{k:float(f'{v:.1e}') for k,v in E.items()},bad or '');return max(E.values())<5e-3
if __name__=='__main__':
    if 'make' in sys.argv:make()
    sys.exit(not check())
