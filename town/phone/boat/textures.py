"""Atlas (2048 x 2048) for the aluminium boat and the floating dock, drawn here: bare dull aluminium with scratches, streaks and rivets, grey bench paint, wood, labels.
The registration MS 0000 ZZ is made up."""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf
N=2048;R=dict(hullS=(0,0,2048,448),hullP=(0,448,2048,448),inner=(0,896,1024,384),bench=(1024,896,512,384),wood=(1536,896,512,384),deck=(0,1280,512,512),dockside=(512,1280,512,256),
 label=(1024,1280,256,256),cowl=(1280,1280,512,256),can=(1024,1536,512,256),white=(1536,1536,64,64),cast=(1600,1536,448,448),grip=(1024,1792,256,256),oar=(0,1792,512,256),rope=(512,1536,512,128),cap=(512,1664,256,128))
def uv(n,a,b):
    x,y,w,h=R[n];return (x+1.5+np.clip(a,0,1)*(w-3))/N,1-(y+h-1.5-np.clip(b,0,1)*(h-3))/N
def font(size,bold=True):
    for f,i in(('HelveticaNeue.ttc',1 if bold else 0),('Helvetica.ttc',1),('Arial.ttf',0)):
        for d in('/System/Library/Fonts/','/System/Library/Fonts/Supplemental/'):
            if os.path.exists(d+f):
                try:return ImageFont.truetype(d+f,size,index=i)
                except Exception:pass
    return ImageFont.load_default(size)
def fish(d,x,y,s,flip,c):
    """A small line drawing of a jumping fish."""
    def q(P,w=3):
        o=[]
        for a,b in P:
            a,b=a*.42-b*.90,a*.90+b*.42                                                # leaping upward
            o.append((x+(-a if flip else a)*s*.8,y-b*s*.8))
        d.line(o,fill=c,width=w,joint='curve')
    t=np.linspace(0,1,13);up=.36*np.sin(np.pi*t**.62)*(1-.25*t)+.03;lo=-.30*np.sin(np.pi*t**.7)*(1-.2*t)-.03;X=1-1.75*t
    q(list(zip(X,up)));q(list(zip(X,lo)));q([(1,.03),(.93,-.03),(.80,-.02)]);q([(-.75,.03),(-1.12,.36),(-.98,.0),(-1.10,-.34),(-.75,-.03)]);q([(.42,.38),(.22,.62),(-.12,.52),(-.18,.33)]);q([(.30,-.31),(.12,-.52),(.02,-.29)]);q([(.52,.31),(.44,.02),(.52,-.24)],2);q([(.74,.12),(.70,.14),(.71,.09),(.74,.12)],3)
    for i in range(4):q([(.26-i*.24,.16),(.18-i*.24,.0),(.26-i*.24,-.14)],2)
def atlas(out,riv,RS):
    """riv: rivet places (u along the boat 0..1, v from keel to gunwale 0..1) per region name; RS: v of the spray rail."""
    rng=np.random.default_rng(7);C=np.full((N,N,3),255,np.float32);H=np.zeros((N,N),np.float32)
    def put(n,c,h=None):
        x,y,w,q=R[n];C[y:y+q,x:x+w]=np.asarray(c,np.float32)[...,:3]
        if h is not None:H[y:y+q,x:x+w]=h
    def metal(w,h,base,scr,seed):
        r=np.random.default_rng(seed);g=np.full((h,w),float(base));g+=gf(r.normal(0,1,(h,w)),(3,28),mode='wrap')*26+gf(r.normal(0,1,(h,w)),30,mode='wrap')*190+r.normal(0,1.5,(h,w));im=Image.fromarray(np.uint8(g.clip(0,255)));d=ImageDraw.Draw(im)
        for _ in range(scr):
            x,y=r.uniform(0,w),r.uniform(0,h);l=r.uniform(15,160);a=r.normal(0,.16);c=int(np.clip(base+r.choice([-34,28])*r.uniform(.4,1),0,255));d.line([(x,y),(x+l*np.cos(a),y+l*np.sin(a))],fill=c,width=1)
        return np.asarray(im.filter(ImageFilter.GaussianBlur(.5)),np.float32)
    def rivets(P,w,h):
        o=np.zeros((h,w),np.float32);Y,X=np.mgrid[-5:6,-5:6];dome=np.sqrt(np.maximum(0,1-(X*X+Y*Y)/9.))
        for u,v in P:
            i,j=int(round(u*(w-3)+1)),int(round((1-v)*(h-3)+1))
            if 5<=i<w-6 and 5<=j<h-6:o[j-5:j+6,i-5:i+6]=np.maximum(o[j-5:j+6,i-5:i+6],dome)
        return o
    for n,fl in(('hullS',0),('hullP',1)):
        x,y,w,h=R[n];g=metal(w,h,180,420,11+fl);V=1-np.mgrid[:h,:w][0]/h;U=np.mgrid[:h,:w][1]/w
        # waterline stain: greenish brown below, paler streaks
        wl=.47-.05*(U if not fl else 1-U);st=np.clip((wl-V)/.05,0,1)*.32;g=g*np.array([1.])[0];c=np.stack([g*(1.012-st*.42),g*(1-st*.38),g*(.955-st*.50)],-1);sk=gf(rng.normal(0,1,(h,w)),(40,1.6));c+=(sk/np.abs(sk).max()*18*(V<.62))[...,None]
        im=Image.fromarray(np.uint8(c.clip(0,255)));d=ImageDraw.Draw(im)
        # registration on lighter patches, partly worn; fish on the stern quarter
        t='MS 0000 ZZ';f=font(74);x0=int(w*(.475 if not fl else .280));yy=int(h*.115)
        bb=d.textbbox((x0,yy-4),t,font=f);wm=d.textlength('MS ',font=f);d.polygon([(bb[0]+wm-8,bb[1]-9),(bb[2]+34,bb[1]-6),(bb[2]+28,bb[3]+10),(bb[0]+wm-2,bb[3]+7)],fill=(214,214,211));d.text((x0,yy-4),t,font=f,fill=(74,76,78));fish(d,int(w*(.055 if not fl else .945)),int(h*.23),58,fl,(62,64,66))
        a=np.asarray(im,np.float32);wear=gf(rng.normal(0,1,(h,w)),2.2);wear=(wear>np.quantile(wear,.86))[...,None];a=np.where(wear&(a.mean(-1,keepdims=True)<130),g[...,None]*.95,a)
        r=rivets([(u if not fl else 1-u,v) for u,v in riv['side']],w,h);a=a*(1-.10*gf((r>0)*1.,2)[...,None])+r[...,None]*14;put(n,a,r*3.4+gf(rng.normal(0,1,(h,w)),14)*9)
    x,y,w,h=R['inner'];g=metal(w,h,190,160,5);V=1-np.mgrid[:h,:w][0]/h;dk=np.clip((.42-V)/.18,0,1)*.42*(1+gf(rng.normal(0,1,(h,w)),16)*3).clip(.75,1.25);a=np.stack([g*(1.01-dk),g*(1-dk*1.02),g*(.94-dk*1.04)],-1);r=rivets(riv['side'],w,h);sp=gf(rng.normal(0,1,(h,w)),1.1);a-=((sp>np.quantile(sp,.985))*26)[...,None];put('inner',a,-r*2.+gf(rng.normal(0,1,(h,w)),10)*5)
    x,y,w,h=R['bench'];g=rng.normal(0,1,(h,w));b=np.array([139,146,146.])+(gf(g,20)*160+gf(g,(1.5,18))*14+g*1.5)[...,None];Y,X=np.mgrid[:h,:w];e=np.minimum(Y,h-Y)/h;z=gf(rng.normal(0,1,(h,w)),(3.,8));z/=z.std();ch=(z+np.clip(.055-e,0,1)*26>2.05);b=np.where(ch[...,None],np.array([178,170,154.])+g[...,None]*5,b);put('bench',b,ch*-.9+gf(g,1)*.4)
    x,y,w,h=R['wood'];Y,X=np.mgrid[:h,:w];rr=gf(rng.normal(0,1,(h,w)),(1.3,70),mode='wrap');rr/=rr.std();bl=gf(rng.normal(0,1,(h,w)),(26,46),mode='wrap');bl/=bl.std();wr=gf(rng.normal(0,1,(h,w)),(30,80),mode='wrap');ww=np.sin(Y/13+wr/wr.std()*2.2);a=np.array([124,82,50.])+(rr*6+ww*5+bl*12)[...,None]*np.array([1,.82,.62]);a*=(1-.38*np.clip((Y/h-.68)/.32,0,1)*(1+.3*bl))[...,None];put('wood',a,rr*.4)
    x,y,w,h=R['oar'];rr=gf(rng.normal(0,1,(h,w)),(3,120),mode='wrap');rr/=rr.std();put('oar',np.array([198,158,104.])+(rr*11)[...,None]*np.array([1,.85,.6]),rr*.25)
    # dock: raised strips across, sides with faint dirt at the water
    x,y,w,h=R['deck'];Y,X=np.mgrid[:h,:w];s=np.clip(np.cos(X/w*2*np.pi*12)*2.2,-1,1);dots=np.maximum(0,1-(((X%16)-8)**2+((Y%16)-8)**2)/16.);g=gf(rng.normal(0,1,(h,w)),24)*150;a=np.array([226,212,176.])+(s*6+g*.5+rng.normal(0,1.5,(h,w)))[...,None];put('deck',a,s*1.6+dots*1.1)
    x,y,w,h=R['dockside'];V=1-np.mgrid[:h,:w][0]/h;g=gf(rng.normal(0,1,(h,w)),(18,5))*70;k=np.clip((.42-V)/.3,0,1)*.42;a=(np.array([224,209,172.])+g[...,None])*(1-k[...,None]*np.array([.8,.85,1.1]));put('dockside',a,g*.02)
    im=Image.new('RGB',(256,256),(20,21,23));d=ImageDraw.Draw(im);d.rectangle((60,30,196,226),fill=(200,202,203));d.rectangle((60,30,196,58),fill=(214,92,36));d.text((74,35),'WARNING',font=font(22),fill=(20,20,20))
    for i in range(12):d.line([(72,72+i*12),(72+100+(i*37)%20,72+i*12)],fill=(90,92,94),width=3)
    put('label',im)
    im=Image.new('RGB',(512,256),(255,255,255));put('cowl',im);im=Image.new('RGB',(512,256),(20,21,23));d=ImageDraw.Draw(im);d.text((40,60),'LAKEWOOD',font=font(76),fill=(196,198,200));d.text((330,150),'6',font=font(84),fill=(196,198,200));d.line([(40,150),(300,150)],fill=(140,30,26),width=6);put('cowl',im)
    im=Image.new('RGB',(512,256),(188,20,14));h=np.zeros((256,512),np.float32);hm=Image.new('L',(512,256),0);d=ImageDraw.Draw(hm);d.text((120,60),'GASOLINE',font=font(56),fill=255);d.rounded_rectangle((90,40,430,210),30,outline=255,width=6);d.text((190,140),'3 GAL',font=font(40),fill=200);e=np.asarray(hm,np.float32)/255;a=np.asarray(im,np.float32)*(1+.06*gf(e,1)[...,None])+rng.normal(0,1.5,(256,512,1));put('can',a,gf(e,1.2)*4)
    x,y,w,h=R['cast'];g=rng.normal(0,1,(h,w));a=np.array([150,146,134.])+(gf(g,1.2)*16+gf(g,14)*170)[...,None];sp=gf(rng.normal(0,1,(h,w)),2);a[sp>np.quantile(sp,.95)]*=.80;put('cast',a,gf(g,1.8)*1.1)
    x,y,w,h=R['grip'];Y,X=np.mgrid[:h,:w];r=np.maximum(0,np.cos(Y/h*2*np.pi*12));put('grip',np.repeat((20+r*14)[...,None],3,2),r*3)
    x,y,w,h=R['rope'];Y,X=np.mgrid[:h,:w];r=np.abs(np.sin((X*.5+Y)/w*2*np.pi*20));put('rope',np.repeat((175+r*75)[...,None],3,2),r*4)
    im=Image.new('RGB',(256,128),(24,24,25));d=ImageDraw.Draw(im);[d.line([(i*16,0),(i*16,128)],fill=(44,44,46),width=6) for i in range(17)];put('cap',im,np.asarray(im,np.float32)[...,0]*.1)
    gy,gx=np.gradient(H);n=np.stack([-gx,gy,np.full_like(H,1.)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray(np.uint8(C.clip(0,255))).save(out+'/boat_color.png');Image.fromarray(np.uint8((n*.5+.5)*255)).save(out+'/boat_normal.png')
