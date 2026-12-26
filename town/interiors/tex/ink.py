"""Drawing for the picture sheets: a hand-lettered alphabet of my own (chalk, marker, pencil), little landscapes, a packer."""
import math,random,json,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__));D='/usr/share/fonts/'
FONT=dict(serif='truetype/crosextra/Caladea-Bold.ttf',serifi='truetype/crosextra/Caladea-BoldItalic.ttf',book='truetype/crosextra/Caladea-Regular.ttf',sans='opentype/inter/Inter-Bold.otf',thin='opentype/inter/Inter-Medium.otf',black='opentype/inter/InterDisplay-Black.otf',mono='truetype/liberation/LiberationMono-Regular.ttf')
font=lambda k,s:ImageFont.truetype(D+FONT[k],int(s))
# strokes on a 4 x 6 grid, y down; a stroke is a list of points, bent into a curve when it starts with '~'
G={'A':'06 20 46|14 34','B':'00 06|~00 30 42 23 03|~03 33 44 36 06','C':'~41 20 02 04 26 45','D':'00 06|~00 30 43 36 06','E':'40 00 06 46|03 33','F':'40 00 06|03 33','G':'~41 20 02 04 26 45|45 43 23','H':'00 06|40 46|03 43','I':'20 26',
 'J':'~30 34 26 05','K':'00 06|40 03 46','L':'00 06 46','M':'06 00 23 40 46','N':'06 00 46 40','O':'~20 02 04 26 44 42 20','P':'06 00|~00 30 42 23 03','Q':'~20 02 04 26 44 42 20|24 46','R':'06 00|~00 30 42 23 03|23 46','S':'~41 20 02 23 44 26 05','T':'00 40|20 26',
 'U':'~00 04 26 44 40','V':'00 26 40','W':'00 16 23 36 40','X':'00 46|40 06','Y':'00 23 40|23 26','Z':'00 40 06 46','0':'~20 02 04 26 44 42 20','1':'11 20 26','2':'~01 20 41 24 06|06 46','3':'~00 30 42 23|~23 44 26 05','4':'36 30 04 44','5':'40 00 02|~02 32 44 26 05',
 '6':'~30 02 04 26 44 23 04','7':'00 40 16','8':'~20 01 23 44 26 04 23 41 20','9':'~42 20 02 23 42|42 36','.':'25 26','-':'13 33','&':'~46 11 20 31 04 26 44','$':'~41 20 02 23 44 26 05|20 26','!':'20 24|25 26','?':'~01 20 41 23 24|25 26',"'":'20 21',',':'25 16',':':'22 23|25 26','/':'40 06','(':'~30 13 36',')':'~10 33 16','+':'13 33|22 24','%':'00 01|40 06|45 46','"':'10 11|30 31','=':'12 32|14 34'}
def curve(P,n=7):
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for k in range(n):t=k/n;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
def hand(d,x,y,text,size,fill,w=None,seed=0,align='l',slant=.06):
    """Hand-lettered capitals; size = height in pixels."""
    r=random.Random(text+str(seed));w=w or max(1,round(size*.11));k=size/6;adv=lambda c:3.2*k if c==' ' else 3*k if c in"I.,!':1" else 5.6*k;L=sum(adv(c) for c in text)
    x-=L if align=='r' else L/2 if align=='c' else 0
    for c in text.upper():
        dy=r.uniform(-.25,.25)*k;s=r.uniform(.94,1.06)
        for st in G.get(c,'').split('|'):
            if not st:continue
            cu=st[0]=='~';P=[((int(q[0]))*s+r.uniform(-.13,.13),int(q[1])+r.uniform(-.13,.13)) for q in st.strip('~').split()];P=curve(P) if cu and len(P)>2 else P
            Q=[(x+(p[0]-(1 if c in"I.,!':1" else 0))*k+(6-p[1])*k*slant,y+p[1]*k+dy) for p in P];d.line(Q,fill=fill,width=w,joint='curve')
            for q in(Q[0],Q[-1]):d.ellipse([q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2],fill=fill)
        x+=adv(c)
    return L
def text(d,x,y,t,f,s,fill,a='mm',fit=None):
    while fit and font(f,s).getlength(t)>fit and s>5:s-=1
    d.text((x,y),t,font=font(f,s),fill=fill,anchor=a)
def paper(w,h,c,seed=0,n=9):
    r=np.random.default_rng(seed);a=np.array(Image.new('RGB',(w,h),c)).astype(float);z=np.array(Image.fromarray(np.uint8(r.uniform(0,255,(max(2,h//24),max(2,w//24))))).resize((w,h),3)).astype(float)/255-.5
    return Image.fromarray(np.uint8(np.clip(a+z[...,None]*n*2+r.normal(0,n/5,(h,w,1)),0,255)))
def hills(w,h,seed,sky=('#e8b98a','#8fa9c4'),land=('#7f8ba0','#9a7a5c','#b5672f','#5c4a2c'),light=False):
    """A small painted landscape: bands of autumn hills; light = with a lighthouse on a rock."""
    r=random.Random(seed);S=2;im=Image.new('RGB',(w*S,h*S));d=ImageDraw.Draw(im);c=lambda k:tuple(int(k[i:i+2],16) for i in(1,3,5))
    for y in range(h*S):t=y/(h*S);d.line([(0,y),(w*S,y)],fill=tuple(int(c(sky[1])[i]*(1-t)+c(sky[0])[i]*t) for i in range(3)))
    for b in range(26):x,y,q=r.uniform(0,w*S),r.uniform(0,h*S*.42),r.uniform(.05,.25)*w*S;d.ellipse([x-q,y-q*.09,x+q,y+q*.09],fill=tuple(min(255,int(v*1.06+8)) for v in im.getpixel((min(w*S-1,int(x)),int(y)))))
    for i,k in enumerate(land):
        y0=h*S*(.42+.15*i);P=[(0,h*S)];f=[(r.uniform(1,4)*(1+i*.5),r.uniform(0,6),h*S*.045/(1+j)) for j in range(3)]
        for x in range(0,w*S+8,8):P.append((x,y0+sum(a*math.sin(q*x/(w*S)*6.28+p) for q,p,a in f)))
        d.polygon(P+[(w*S,h*S)],fill=c(k))
        if i>0:
            for _ in range(130*i):
                x=r.uniform(0,w*S);yy=y0+r.uniform(0,h*S*.16);q=r.uniform(2,5)*i;v=r.uniform(.75,1.3);d.ellipse([x-q,yy-q*.8,x+q,yy+q*.8],fill=tuple(min(255,int(a*v)) for a in c(r.choice(land[1:3]+('#c98a35','#7a3f2a')))))
    if light:
        x=w*S*r.uniform(.3,.7);y=h*S*.66;q=h*S*.05;d.polygon([(x-q*3.4,y+q*2.6),(x-q*1.4,y-.2*q),(x+q*1.6,y-.3*q),(x+q*3.8,y+q*2.6)],fill='#4a443f');d.polygon([(x-q*.75,y),(x-q*.5,y-q*6),(x+q*.5,y-q*6),(x+q*.75,y)],fill='#ece4d4')
        for k in(1.2,3.4):d.polygon([(x-q*(.75-.04*k),y-q*k),(x-q*(.75-.04*k-.05),y-q*(k+1.1)),(x+q*(.75-.04*k-.05),y-q*(k+1.1)),(x+q*(.75-.04*k),y-q*k)],fill='#a83a2c')
        d.rectangle([x-q*.62,y-q*6.3,x+q*.62,y-q*6],fill='#2c2c2e');d.rectangle([x-q*.36,y-q*7.2,x+q*.36,y-q*6.3],fill='#ffe9a0');d.polygon([(x-q*.55,y-q*7.2),(x,y-q*8),(x+q*.55,y-q*7.2)],fill='#2c2c2e')
    a=np.array(im.filter(ImageFilter.ModeFilter(5)).resize((w,h),1)).astype(float);a+=np.random.default_rng(seed).normal(0,4,(h,w,1));return Image.fromarray(np.uint8(np.clip(a,0,255)))
class Pack:
    """Puts named pictures into one sheet and writes <name>.png and <name>.json (u0,v0,u1,v1; v from the bottom)."""
    def __init__(s,name,w,h,mode='RGB',back='#808080'):s.name=name;s.new_=lambda:Image.new(mode,(w,h),back);s.im=s.new_();s.r={'_size':[w,h]};s.items=[]
    def add(s,name,im):s.items.append((name,im))
    def new(s,name,w,h,c='#ffffff'):im=Image.new(s.im.mode,(w,h),c);s.items.append((name,im));return im,ImageDraw.Draw(im)
    def save(s,k=1.0):
        W,H_=s.im.size;x=y=row=0;g=3;items=s.items if k==1 else [(n,im.resize((max(4,round(im.size[0]*k)),max(4,round(im.size[1]*k))),1)) for n,im in s.items]
        for n,im in sorted(items,key=lambda q:(-q[1].size[1],-q[1].size[0],q[0])):
            w,h=im.size
            if x+w+2*g>W:x=0;y+=row;row=0
            if y+h+2*g>H_:s.r={'_size':[W,H_]};s.im=s.new_();return s.save(k*.96)                  # too full: everything a little smaller
            e=im.resize((w+2*g,h+2*g),0) if im.mode!='RGBA' else None
            if e:s.im.paste(e,(x,y))
            s.im.paste(im,(x+g,y+g));s.r[n]=[round((x+g+.5)/W,5),round(1-(y+g+h-.5)/H_,5),round((x+g+w-.5)/W,5),round(1-(y+g+.5)/H_,5)];x+=w+2*g;row=max(row,h+2*g)
        s.im.save(f'{H}/{s.name}.png',optimize=True);json.dump(s.r,open(f'{H}/{s.name}.json','w'));print(s.name,len(s.items),'pictures at',round(k,2),'used to row',y+row,'of',H_)
def note(w,h,ground,lines,size=16,ink='#24425a',seed=1,pen=2):
    """A hand-written note, lines in the middle."""
    im=paper(w,h,ground,seed,5);d=ImageDraw.Draw(im);k=h/(len(lines)+.35);[hand(d,w//2,int(k*(i+.3)),t,size,ink,pen,i+seed,'c') for i,t in enumerate(lines)];return im
def plaque(w,h,ground,lines,ink='#2a2420',rim=None,seed=1):
    """A printed sign. lines: (text, font, size)."""
    im=paper(w,h,ground,seed,4);d=ImageDraw.Draw(im);T=sum(q[2] for q in lines);g=(h-T)/(len(lines)+1);y=g
    if rim:d.rectangle([5,5,w-6,h-6],outline=rim,width=3)
    for t,f,z,*c in lines:text(d,w/2,y+z/2,t,f,z,c[0] if c else ink,fit=w-24);y+=z+g
    return im
def prices(w,h,ground,head,rows,ink='#f3e6c4',ink2='#f0c46a',size=24,seed=1):
    im=paper(w,h,ground,seed,5);d=ImageDraw.Draw(im);text(d,w/2,size*1.1,head,'serif',int(size*1.5),ink2,fit=w-40);k=(h-size*2.4)/len(rows)
    for i,(a,b) in enumerate(rows):y=size*2.2+k*(i+.5);text(d,22,y,a,'book',size,ink,'lm');text(d,w-22,y,b,'serif',size,ink2,'rm')
    return im
