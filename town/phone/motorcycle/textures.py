"""Paints the one 2048 atlas of the motorcycle: colour and normal map. All drawn here, nothing taken from a picture."""
import numpy as np, os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf
N=2048
R=dict(white=(0,0,64,64),side=(0,64,2048,128),treadF=(0,192,1024,256),treadR=(1024,192,1024,256),tank=(0,448,1024,512),coverR=(1024,448,512,512),coverL=(1536,448,512,512),
 seat=(0,960,1024,512),clockS=(1024,960,512,512),clockT=(1536,960,512,512),plate=(0,1472,512,256),amber=(512,1472,256,256),red=(768,1472,256,256),reflex=(1024,1472,128,256),lens=(1152,1472,256,256),
 badge=(1408,1472,640,256),tri=(512,1728,256,256),pad=(768,1728,512,256),grip=(1280,1728,256,256),cast=(1536,1728,256,256),crinkle=(1792,1728,256,256),cooler=(0,1728,256,256))
def uv(name,a,b):
    """a,b in 0..1 inside the region, b up."""
    x,y,w,h=R[name];a=np.clip(a,0,1);b=np.clip(b,0,1);return ((x+.75+a*(w-1.5))/N,1-(y+.75+(1-b)*(h-1.5))/N)
TANK=(-.21,.35,.70,.99);COVER=(-.392,-.168,.445,.675)          # y0 y1 z0 z1 seen from the right
CREAM=(233,226,205);RED=(158,8,24);GOLD=(205,163,78);BLACK=(16,16,17)
LINE=[(-.21,.752),(-.186,.756),(-.10,.764),(-.02,.777),(.039,.793),(.074,.803),(.112,.819),(.17,.8235),(.338,.826),(.36,.826)]
FD='/System/Library/Fonts/'
def font(names,size):
    for n,i in names:
        for d in(FD,FD+'Supplemental/'):
            if os.path.exists(d+n):return ImageFont.truetype(d+n,size,index=i)
    raise SystemExit('no font '+str(names))
SANS=[('HelveticaNeue.ttc',1),('Helvetica.ttc',1),('Arial Bold.ttf',0)];SCRIPT=[('Snell Roundhand.ttc',1),('SnellRoundhand.ttc',1),('Brush Script.ttf',0)];SERIF=[('Copperplate.ttc',1),('Copperplate.ttc',0)]
def text(d,xy,s,f,fill,stretch=1.,im=None,slant=0.,stroke=0):
    b=d.textbbox((0,0),s,font=f,stroke_width=stroke);w,h=b[2]-b[0]+4,b[3]-b[1]+4;m=Image.new('L',(w,h),0);ImageDraw.Draw(m).text((2-b[0],2-b[1]),s,font=f,fill=255,stroke_width=stroke)
    W=int(w*stretch)
    m=m.resize((W,h),Image.LANCZOS)
    if slant:m=m.transform((W+int(h*slant),h),Image.AFFINE,(1,slant,-h*slant,0,1,0),Image.BICUBIC)
    im.paste(Image.new(im.mode,m.size,fill),(int(xy[0]-m.width/2),int(xy[1]-h/2)),m);return m.width
def atlas(out):
    rng=np.random.default_rng(7);C=Image.new('RGB',(N,N),(255,255,255));H=np.zeros((N,N),np.float32)   # height in pixels
    def put(n,im,h=None):
        x,y,w,hh=R[n]
        if im is not None:C.paste(im if im.size==(w,hh) else im.resize((w,hh),Image.LANCZOS),(x,y))
        if h is not None:H[y:y+hh,x:x+w]=h
    S=4
    # tyre side: two rounds of 2048 px; top of the region is the shoulder
    w,h=2048,128;im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);f=font(SANS,44);f2=font(SANS,17)
    text(d,(430,70),'RIDGEWAY',f,255,1.5,im);text(d,(1010,72),'ROADMARK 6',f2,200,1.5,im);text(d,(1420,70),'100/90-19 57H',font(SANS,24),230,1.3,im);text(d,(1840,72),'TUBE TYPE  MAX LOAD 507 LBS AT 41 PSI COLD',f2,170,.62,im)
    a=np.asarray(im,np.float32)/255;b=np.zeros((h,w),np.float32)
    for y in(104,110,24):b[y:y+2]=1
    hh=gf(a*2.6,.8)+gf(b*1.8,.7);im=Image.fromarray(np.uint8(np.clip(27+rng.normal(0,1.2,(h,w))+a*13+b*5,0,255)));put('side',Image.merge('RGB',(im,im,im)),hh)
    # treads: 1/8 of the way round; u along, v across
    for n,k in(('treadF',6),('treadR',5)):
        w,h=1024,256;im=Image.new('L',(w*2,h*2),0);d=ImageDraw.Draw(im);st=w*2//k
        for i in range(-2,k+2):
            for s in(1,-1):
                P=lambda q:[(i*st+a+(0 if s>0 else st/2),h+s*b) for a,b in q]
                d.line(P([(0,26),(st*.35,78),(st*.52,150),(st*.60,238)]),fill=255,width=17,joint='curve')
                d.line(P([(st*.62,60),(st*.86,118),(st*1.0,196)]),fill=255,width=11,joint='curve')
        if n=='treadF':d.rectangle((0,h-7,w*2,h+7),fill=255)
        else:
            for s in(-1,1):d.rectangle((0,h+s*30-6,w*2,h+s*30+6),fill=255)
        a=gf(np.asarray(im.resize((w,h),Image.LANCZOS),np.float32)/255,(.8,.8),mode=('nearest','wrap'))
        g=np.clip(40+rng.normal(0,2.2,(h,w))-a*30,0,255);g=Image.fromarray(np.uint8(g));put(n,Image.merge('RGB',(g,g,Image.fromarray(np.uint8(np.asarray(g)*.96)))),-a*6)
    # tank side
    w,h=1024*2,512*2;y=TANK[0]+(np.arange(w)+.5)/w*(TANK[1]-TANK[0]);z=TANK[3]-(np.arange(h)+.5)/h*(TANK[3]-TANK[2])
    from scipy.interpolate import PchipInterpolator as Pc
    L=np.array(LINE);zl=Pc(L[:,0],L[:,1])(y);D=(z[:,None]-zl[None])*1000;D=D/np.sqrt(1+np.gradient(zl,y)**2)
    m=np.where(D[...,None]>0,np.array(CREAM,float),np.array(RED,float));q=np.clip(1.5-np.abs(D),0,1)[...,None];m=m*(1-q)+np.array(GOLD)*q
    put('tank',Image.fromarray(np.uint8(m)))
    # side covers: red with fine gold letters, set toward the front on the right, toward the right edge as read on both sides
    for n in('coverR','coverL'):
        im=Image.new('RGB',(1024,1024),RED);d=ImageDraw.Draw(im);x=572 if n=='coverR' else 520
        text(d,(x,300),'BONNEVILLE',font(SANS,76),(222,184,104),1.52,im,stroke=5);text(d,(x,300),'BONNEVILLE',font(SANS,76),(92,12,20),1.555,im);text(d,(x+215,408),'T100',font(SCRIPT,112),(228,192,114),1.12,im,.10,stroke=1)
        put(n,im)
    # seat: grain, stitch line along the edge (v = across)
    w,h=1024,512;g=gf(rng.normal(0,1,(h,w)),1.0)*2.2+gf(rng.normal(0,1,(h,w)),2.2)*1.5;c=30+g*.8;hh=g*.35
    for v in(.10,.90):
        yy=int(v*h);hh[yy-1:yy+2]-=1.2;c[yy-1:yy+1]-=8
        for x in range(0,w,9):c[yy-1:yy+2,x:x+5]=92;hh[yy-1:yy+2,x:x+5]+=1.6
    for u in(.47,):                                                        # cross seam between rider and passenger
        x=int(u*w);hh[:,x-2:x+2]-=2;c[:,x-1:x+1]-=10
        for yv in range(0,h,9):c[yv:yv+5,x+5:x+7]=80;hh[yv:yv+5,x+5:x+7]+=1.4
    im=Image.fromarray(np.uint8(np.clip(c,4,255)));put('seat',Image.merge('RGB',(im,im,Image.fromarray(np.uint8(np.clip(c*1.03,0,255))))),hh)
    # clocks
    for n in('clockS','clockT'):
        q=1024;im=Image.new('RGB',(q,q),(14,14,15));d=ImageDraw.Draw(im);c=q/2;top=(140 if n=='clockS' else 10);step=(2 if n=='clockS' else .2);big=(20 if n=='clockS' else 1)
        A=lambda v:np.radians(225-270*v/top)
        k=0
        while k*step<=top+1e-6:
            v=k*step;a=A(v);M=abs(v/big-round(v/big))<1e-6;mid=abs(v/(big/2)-round(v/(big/2)))<1e-6;r0=370 if M else 395 if mid else 412
            red=n=='clockT' and v>=7.5
            d.line([(c+r0*np.cos(a),c-r0*np.sin(a)),(c+440*np.cos(a),c-440*np.sin(a))],fill=(215,40,30) if red else (236,234,224),width=10 if M else 5)
            if M:text(d,(c+308*np.cos(a),c-308*np.sin(a)),str(int(round(v))),font(SANS,74),(236,234,224),1,im)
            k+=1
        text(d,(c,c-150),'mph' if n=='clockS' else 'rpm x 1000',font(SANS,46),(236,234,224),1,im);text(d,(c,c-215),'',font(SANS,46),(0,0,0),1,im) if 0 else None
        d.rounded_rectangle((c-150,c+130,c+150,c+215),14,fill=(150,156,138),outline=(60,60,60),width=5);text(d,(c,c+172),'018 442' if n=='clockS' else '10:42',font(SANS,58),(28,30,26),1,im)
        if n=='clockT':
            for i,co in enumerate([(30,120,50),(150,110,20),(150,25,20)]):d.ellipse((c-110+i*90,c+255,c-70+i*90,c+295),fill=co)
        put(n,im)
    # licence plate, invented: Massachusetts manner, white with red, letters that no real motorcycle series uses here
    im=Image.new('RGB',(1024,512),(238,238,234));d=ImageDraw.Draw(im);d.rounded_rectangle((8,8,1015,503),40,outline=(170,30,36),width=8);text(d,(512,75),'MASSACHUSETTS',font(SANS,60),(30,50,120),1.2,im);text(d,(512,268),'QX 00Z',font(SANS,230),(178,24,32),.95,im);text(d,(512,445),'MOTORCYCLE',font(SANS,46),(178,24,32),1.2,im)
    a=np.asarray(im.resize((512,256)).convert('L'),np.float32);put('plate',im,gf((a<150)*2.,1.))
    # lenses
    q=256;Y,X=np.mgrid[:q,:q]
    dots=np.maximum(0,1-((((X+(Y//11%2)*6)%12-6)**2+((Y%11)-5.5)**2)/26))
    a=np.full((q,q),1.);put('amber',Image.fromarray(np.uint8(np.stack([238*a+dots*16,(92+dots*62),(8+dots*16)],-1).clip(0,255))),dots*3.5)
    put('red',Image.fromarray(np.uint8(np.stack([176+dots*50,(12+dots*22),(14+dots*20)],-1).clip(0,255))),dots*3.5)
    Y,X=np.mgrid[:256,:128];hx=np.abs(((X+Y*.577)%9)-4.5)+np.abs(((X-Y*.577)%9)-4.5);t=hx/9
    put('reflex',Image.fromarray(np.uint8(np.stack([214+t*40,84+t*52,6+t*22],-1).clip(0,255))),t*2.4)
    Y,X=np.mgrid[:q,:q];put('lens',None,np.cos(X/q*2*np.pi*11)*1.3*(np.abs(Y-128)<118)+np.cos(Y/q*2*np.pi*5)*.7)
    # tank badge (letters dark, wing bars above and below) and the three-cornered engine badge
    im=Image.new('RGB',(1280,512),(224,225,226));d=ImageDraw.Draw(im);d.rectangle((6,6,1273,505),outline=(92,94,96),width=12);text(d,(640,246),'TRIUMPH',font(SERIF,330),(14,14,15),.80,im,stroke=12);text(d,(640,246),'TRIUMPH',font(SERIF,330),(58,60,62),.80,im)
    for yy in(196,250,304):
        for x0,x1 in((40,132),(1148,1240)):d.rectangle((x0,yy-9,x1,yy+3),fill=(60,61,62))
    a=np.asarray(im.resize((640,256),Image.LANCZOS).convert('L'),np.float32)/255;put('badge',im,gf((a<.5)*-3.,.9))
    im=Image.new('RGB',(512,512),(222,223,224));d=ImageDraw.Draw(im);d.polygon([(52,62),(460,62),(256,428)],fill=(18,18,19));text(d,(256,128),'TRIUMPH',font(SERIF,72),(222,223,224),1.,im);d.line([(150,180),(362,180)],fill=(200,200,200),width=5);text(d,(256,222),'T100',font(SANS,46),(200,200,200),1,im);put('tri',im)
    Y,X=np.mgrid[:256,:512];e=np.minimum(np.minimum(X,511-X)/40,np.minimum(Y,255-Y)/26).clip(0,1);r=(np.sin(Y/256*2*np.pi*26)*.5+.5)*e;put('pad',Image.fromarray(np.uint8(np.repeat((20+r*16+rng.normal(0,1,r.shape))[...,None],3,2).clip(0,255))),r*3.4)
    Y,X=np.mgrid[:q,:q];r=np.maximum(0,np.cos(X/q*2*np.pi*22))*(((Y//32)%2)*.35+.65);put('grip',Image.fromarray(np.uint8(np.repeat((19+r*15)[...,None],3,2))),r*2.6)
    g=gf(rng.normal(0,1,(q,q)),1.2,mode='wrap')*3;put('cast',Image.fromarray(np.uint8(np.repeat((236+g*5)[...,None],3,2).clip(0,255))),g*.5);g=gf(rng.normal(0,1,(q,q)),1.6,mode='wrap')*4;put('crinkle',Image.fromarray(np.uint8(np.repeat((240+g*7)[...,None],3,2).clip(0,255))),g*.7)
    r=(np.sin(Y/q*2*np.pi*16)>-.2)*1.;r=gf(r,1);put('cooler',Image.fromarray(np.uint8(np.repeat((12+r*26)[...,None],3,2))),r*5)
    gx=np.zeros_like(H);gy=np.zeros_like(H)
    for x,y,w,h in R.values():                                               # slopes inside each region only
        P=H[y:y+h,x:x+w];gy[y:y+h,x:x+w],gx[y:y+h,x:x+w]=np.gradient(P)
    n=np.stack([-gx*.55,gy*.55,np.ones_like(H)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    os.makedirs(out,exist_ok=True);C.save(out+'/motorcycle_color.png',optimize=True);Image.fromarray(np.uint8(np.round((n*.5+.5)*255))).save(out+'/motorcycle_normal.png',optimize=True);return C
if __name__=='__main__':
    import sys;atlas(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'))
