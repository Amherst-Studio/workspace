"""Floating dock of moulded cream plastic, as a set: straight section, corner, end, bench, mooring post. Each part lies about its own origin: middle of the part, z = 0 at the water when empty."""
from hull import *
from shapely.geometry import box as SB,LineString,Point
W,LS,HT,DR=1.524,3.048,.381,.085;TOP=HT-DR;GP=.254
CREAM='#ffffff'
def block(k,w,l,name,skip=(),round_=0.):
    """Moulded float: grooves down the sides, black couplers in every second groove, raised strips across."""
    L=k.lod;g=SB(-w/2,-l/2,w/2,l/2);g=g.buffer(-round_).buffer(round_,quad_segs=4 if not L else 2) if round_ else g;gr=[]
    ny,nx=round(l/GP),round(w/GP)
    if not L:
        for i in range(1,ny):
            for s in(1,-1):gr.append((s*w/2,-l/2+i*GP,1,0,i))
        for i in range(1,nx):
            for s in(1,-1):gr.append((-w/2+i*GP,s*l/2,0,1,i))
        if round_:gr=[q for q in gr if g.exterior.distance(Point(q[:2]))<.002 and not(abs(abs(q[0])-w/2)<.02 and abs(q[1])>l/2-round_) and not(abs(abs(q[1])-l/2)<.02 and abs(q[0])>w/2-round_)]
        for x,y,a,b,i in gr:g=g.difference(SB(x-(.012 if a else .009),y-(.012 if b else .009),x+(.012 if a else .009),y+(.012 if b else .009)))
    p=k.plate(g,-DR,TOP,lambda a,b,h:V3(a,b,h),'dock',CREAM,bevel=.018 if not L else 0,smooth=30,name=name)
    V=p['V'][p['F']];n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);up=np.abs(n[:,2])>.8*np.linalg.norm(n,axis=1);ox=np.abs(n[:,0])>np.abs(n[:,1]);S=1.524
    a=np.where(up[:,None],V[...,1]/S,np.where(ox[:,None],V[...,1],V[...,0])/3.05+.5);b=np.where(up[:,None],V[...,0]/S+.5,(V[...,2]+DR)/HT)
    a=np.where(up[:,None],a-np.floor(a.min(1,keepdims=True)+1e-6),a);a=np.where(up[:,None]&(a.max(1,keepdims=True)>1),a/np.maximum(a.max(1,keepdims=True),1),a)
    u1=np.stack(TX.uv('deck',a*0+.012,b),-1);u2=np.stack(TX.uv('dockside',a,b),-1);p['uv']=np.where(up[:,None,None],u1,u2)
    if L:
        if L==1:
            for i in range(ny):pass
        return
    q=l/round(l/.127);m=round(l/.127)
    for i in range(m):                                                                 # raised strips with a fine grain
        y=-l/2+q*(i+.5);r=(round_*(1-np.sqrt(max(0,1-max(0,(abs(y)-(l/2-round_))/round_)**2))) if round_ else 0);x=w/2-.030-r;O=[[(-x,y+a,TOP+h),(x,y+a,TOP+h)] for a,h in((-.046,-.001),(-.040,.0065),(.040,.0065),(.046,-.001))]
        p=k.raw(np.array(O).reshape(-1,3),[(0,1,3),(0,3,2),(2,3,5),(2,5,4),(4,5,7),(4,7,6)],'dock',CREAM,closed=False,smooth=20,name='deck strip');setuv(p,'deck',lambda Q:(np.clip((Q[:,1]-y)/.76+.0,-.06,.06)%1*0+.5+(Q[:,1]-y)*.8,Q[:,0]/w+.5))
        if p['V'][p['F'][2]].shape and np.cross(p['V'][p['F'][2][1]]-p['V'][p['F'][2][0]],p['V'][p['F'][2][2]]-p['V'][p['F'][2][0]])[2]<0:p['F']=p['F'][:,::-1];p['uv']=p['uv'][:,::-1]
    for x,y,a,b,i in gr:
        if i%2:
            for z,h in((TOP-.040,.050),(-.012,.060)):k.box((x-.004*np.sign(x)*a,y-.004*np.sign(y)*b,z),(.022 if a else .052,.022 if b else .052,h),'black','#1a1b1c',name='coupler')
def cleat(k,x,y,r=0):
    if k.lod:return
    M=rotm((0,0,1),r);c=V3(x,y,TOP+.006)
    for a in(-.035,.035):k.lathe([(.016,0),(.011,.008),(.011,.040)],c+M@V3(0,a,0),(0,0,1),'black','#1d1e1f',n=8,name='cleat foot')
    k.tube([c+M@V3(0,a,h) for a,h in((-.115,.050),(-.06,.044),(.06,.044),(.115,.050))],[.006,.011,.011,.006],'black','#1d1e1f',n=8,lim=0.,name='cleat')
def dockset(k):
    k.part='straight';block(k,W,LS,'dock section');[cleat(k,s*(W/2-.09),y) for s in(1,-1) for y in(-1.016,1.016)]
    k.part='corner';block(k,W,W,'dock corner');cleat(k,W/2-.09,W/2-.25)
    k.part='end';block(k,W,W,'dock end',round_=.30);cleat(k,0,W/2-.10,np.pi/2)
    k.part='bench';L=k.lod;c='#dccfab';w=1.22
    from shapely.geometry import box as B
    for y0,y1,z,nm in((-.20,.20,.0,'bench seat'),):
        g=B(-w/2,-.20,w/2,.20)
        if not L:
            for i in range(5):
                for y in(-.10,.02,.12):g=g.difference(B(-w/2+.10+i*.215,y-.010,-w/2+.25+i*.215,y+.010))
        k.plate(g,.0,.045,lambda a,b,h:V3(a,b,.425+h),'dock',c,bevel=.010 if not L else 0,smooth=30,name=nm)
    g=B(-w/2,0,w/2,.40)
    if not L:
        for i in range(4):
            for z in(.12,.26):g=g.difference(B(-w/2+.14+i*.26,z-.022,-w/2+.14+i*.26+.16,z+.022))
    v=unit(V3(0,-.20,1));q=np.cross(V3(1,0,0),v);k.plate(g,-.020,.022,lambda a,b,h:V3(a,-.215,.50)+v*b+q*h,'dock',c,bevel=.010 if not L else 0,smooth=30,name='bench back')
    for s in(1,-1):
        k.tube(fillet([(s*.52,.17,.002),(s*.52,.17,.41),(s*.52,-.19,.41)],.05,3),.019,'steel','#6f7270',n=8 if not L else 4,name='bench leg');k.tube([V3(s*.52,-.20,.002),V3(s*.52,-.215,.48),V3(s*.52,-.215,.50)+v*.36+q*-.022],.019,'steel','#6f7270',n=8 if not L else 4,lim=.5,name='bench post')
        if not L:
            for y in(.17,-.20):k.lathe([(.045,0),(.045,.008),(.024,.012)],(s*.52,y,0),(0,0,1),'steel','#6f7270',n=10,name='bench foot')
    k.part='post';k.tube([(0,0,-1.2),(0,0,1.45)],.044,'plastic','#e9ebea',n=12 if not L else 5,name='post');k.lathe([(.049,0),(.049,.035),(.030,.052),(0,.054)],(0,0,1.44),(0,0,1),'plastic','#e4e6e5',n=12,name='post cap')
    if not L:k.box((-.075,0,TOP-.06),(.10,.14,.10),'black','#1c1d1e',bevel=.008,name='post bracket');k.ring([(.047,-.03),(.062,-.03),(.062,.03),(.047,.03)],(0,0,TOP-.06),(0,0,1),'black','#1c1d1e',n=12,name='post ring')
DPARTS=['straight','corner','end','bench','post']
def dockmeta():
    c=lambda y0:dict(z_deck=round(TOP+.0065,4),height=HT,draft_empty=DR)
    J=lambda pts:[dict(point=[round(a,3) for a in p],facing=f) for p,f in pts]
    return dict(name='dock',kind='floating dock',units='m',axes='x right, y forward, z up; each part about its own middle, z = 0 at the water when empty',deck_z=round(TOP+.0065,4),parts=[dict(name=n,parent=None,pivot=[0,0,0]) for n in DPARTS],
     pieces=dict(straight=dict(size=[W,LS,HT],mass_estimate=125,joins=J([((0,LS/2,0),[0,1,0]),((0,-LS/2,0),[0,-1,0]),((W/2,LS/2-W/2,0),[1,0,0]),((-W/2,LS/2-W/2,0),[-1,0,0])]),collision=[dict(centre=[0,0,TOP-HT/2],size=[W,LS,HT])]),
      corner=dict(size=[W,W,HT],mass_estimate=63,joins=J([((0,W/2,0),[0,1,0]),((0,-W/2,0),[0,-1,0]),((W/2,0,0),[1,0,0]),((-W/2,0,0),[-1,0,0])]),collision=[dict(centre=[0,0,TOP-HT/2],size=[W,W,HT])]),
      end=dict(size=[W,W,HT],mass_estimate=61,joins=J([((0,-W/2,0),[0,-1,0])]),collision=[dict(centre=[0,0,TOP-HT/2],size=[W,W,HT])]),
      bench=dict(size=[1.22,.50,.90],stands_on='deck, its z = 0 is the top of the deck',seats=[dict(point=[x,.0,.47],facing=[0,1,0],pose='bench') for x in(-.36,.0,.36)],collision=[dict(centre=[0,0,.24],size=[1.22,.44,.48]),dict(centre=[0,-.26,.70],size=[1.22,.12,.44])]),post=dict(radius=.044,top=1.45,stands_beside=[W/2+.125,0,0],collision=[dict(centre=[0,0,.7],size=[.09,.09,1.5])])),
     slots=None)
