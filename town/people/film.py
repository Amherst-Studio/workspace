"""python3 film.py [seed]  ->  review/main-junction.gif: five minutes of the main downtown junction from above, today's drivers left, the new ones right, eight times as fast."""
import os,struct,subprocess,sys,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from ground import *
from life import Town
HERE=os.path.dirname(os.path.abspath(__file__));C=np.array([-397.4,1864.4]);HALF=52;PX=430;K=PX/HALF/2
INK=np.array([[150,176,128],[150,98,90],[84,84,92],[166,166,172],[228,223,212]],np.uint8);LAMP=[(70,220,90),(250,210,60),(240,60,50)]
def main(seed='5000'):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['dotnet','run','-c','Release','--project',HERE+'/csharp/Test','--','film',t+'/f',seed],check=True);raw=open(t+'/f','rb').read()
    at=0
    def part(k):
        nonlocal at;n,=struct.unpack_from('<i',raw,at);v=np.frombuffer(raw,'<f4',n*k,at+4).reshape(n,k);at+=4+n*k*4;return v
    F=[[(part(2),part(6),part(3)) for _ in range(600)] for _ in range(2)];assert at==len(raw)
    g=Ground('downtown');r,c=g.cell(C[0]-HALF,C[1]-HALF);n=int(HALF*4);B=Image.fromarray(INK[g.kind[r:r+n,c:c+n]]).resize((PX,PX),0);d=ImageDraw.Draw(B);U=lambda p:tuple((np.asarray(p)-C+HALF)*K)
    for a,b in Town('downtown').zebra:
        L=np.hypot(*(b-a));e=(b-a)/max(L,1e-6);o=np.array([-e[1],e[0]])*1.1
        for u in np.arange(.4,L-.4,1.3):p=a+e*u;q=a+e*min(u+.6,L);d.polygon([U(v) for v in(p+o,q+o,q-o,p-o)],fill=(235,235,235))
    font=ImageFont.load_default(size=16);out=[]
    for i in range(0,600,2):
        im=Image.new('RGB',(PX*2+8,PX+26),(250,250,248));d=ImageDraw.Draw(im)
        for k,name in enumerate(("today's drivers (copy)",'the new drivers')):
            q=B.copy();D=ImageDraw.Draw(q);men,cars,lamps=F[k][i]
            for x,y,h,l,w,s in cars:
                e=np.array([np.cos(h),np.sin(h)]);o=np.array([-e[1],e[0]]);p=np.array([x,y]);D.polygon([U(p+e*u*l/2+o*v*w/2) for u,v in((1,.7),(1,-.7),(.8,-1),(-1,-1),(-1,1),(.8,1))],fill=(235,150,60) if s else (90,150,230),outline=(25,25,25))
            for x,y,s in lamps:u,v=U((x,y));D.ellipse([u-3,v-3,u+3,v+3],fill=LAMP[int(s)],outline=(20,20,20))
            for x,y in men:u,v=U((x,y));D.ellipse([u-2.5,v-2.5,u+2.5,v+2.5],fill=(250,235,90),outline=(20,20,20))
            im.paste(q,(k*(PX+8),26));d.text((k*(PX+8)+6,4),name,fill=(20,20,20),font=font)
        s=f'{i//120}:{i//2%60:02d}';d.text((PX*2-34,4),s,fill=(20,20,20),font=font);out.append(im)
    pal=out[100].quantize(64,dither=0);out=[v.quantize(palette=pal,dither=0) for v in out];p=HERE+'/review/main-junction.gif';out[0].save(p,save_all=True,append_images=out[1:],duration=120,loop=0,optimize=True);print(p,os.path.getsize(p)//1024,'KB')
    im=Image.new('RGB',out[0].size);im=out[150].convert('RGB');im.save(tempfile.gettempdir()+'/film-check.png') if os.environ.get('CHECK') else None
if __name__=='__main__':main(*sys.argv[1:])
