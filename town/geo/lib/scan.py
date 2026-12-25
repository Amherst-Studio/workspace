"""Compare a model's roof with the 2015 laser scan. ./run.sh py lib/scan.py <id> [more ids]
Reads scan/<id>.npz (points around one building: x east, y north, z above ground, metres from the record's origin) and
out/landmarks/<id>.npz. Prints the share of the roof within 0.75 m of the scan and saves out/shots/<id>-scan.png:
scan | model | difference (red = model too high, blue = too low). With no model yet it draws the scan alone."""
import sys,os,json,numpy as np,shapely as s
from PIL import Image,ImageDraw
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));RES=.5;NO=-1e9
def raster(t,x0,y0,w,h):
    g=np.full((h,w),NO,np.float32);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);t=t[np.abs(n[:,2])>1e-4]
    for a,b,c in t:
        lo=np.minimum(np.minimum(a,b),c);hi=np.maximum(np.maximum(a,b),c)
        u0,u1=max(0,int((lo[0]-x0)/RES)),min(w,int((hi[0]-x0)/RES)+2);v0,v1=max(0,int((lo[1]-y0)/RES)),min(h,int((hi[1]-y0)/RES)+2)
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if u0>=u1 or v0>=v1 or abs(d)<1e-9:continue
        X,Y=np.meshgrid(x0+(np.arange(u0,u1)+.5)*RES,y0+(np.arange(v0,v1)+.5)*RES)
        l=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;m=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;k=1-l-m
        q=(l>=-1e-3)&(m>=-1e-3)&(k>=-1e-3);S=g[v0:v1,u0:u1];S[q]=np.maximum(S[q],(l*a[2]+m*b[2]+k*c[2])[q])
    return g
def compare(r,P,tris):
    """-> dict(match, cover, offset, error), and the grids. match ignores a constant height offset, which is reported."""
    ring=s.Polygon(r['ring']).buffer(0);x0,y0,x1,y1=ring.bounds;x0-=3;y0-=3;w,h=int((x1+3-x0)/RES),int((y1+3-y0)/RES)
    L=np.full((h,w),NO,np.float32);u=((P[:,0]-x0)/RES).astype(int);v=((P[:,1]-y0)/RES).astype(int);q=(u>=0)&(u<w)&(v>=0)&(v<h);np.maximum.at(L,(v[q],u[q]),P[q,2])
    X,Y=np.meshgrid(x0+(np.arange(w)+.5)*RES,y0+(np.arange(h)+.5)*RES);inn=s.contains_xy(ring.buffer(-.7),X,Y);ok=inn&(L>1.5)
    if tris is None:return None,L,None,inn
    N=raster(tris,x0,y0,w,h);q=ok&(N>NO/2)
    if q.sum()<50:return dict(match=0,cover=round(float(q.sum()/max(1,ok.sum())),2)),L,N,inn
    d=N[q]-L[q];o=float(np.median(d));d=d-o
    return dict(match=round(float((np.abs(d)<.75).sum()/ok.sum()),2),cover=round(float(q.sum()/ok.sum()),2),offset=round(o,2),error=round(float(np.abs(np.clip(d,-6,6)).mean()),2)),L,N,inn
def picture(out,name,e,L,N,inn):
    F=L.copy()
    for _ in range(3):
        m=F<NO/2;S=np.max([np.roll(F,1,0),np.roll(F,-1,0),np.roll(F,1,1),np.roll(F,-1,1)],0);F[m]=S[m]
    hi=max(3,float(np.percentile(F[inn],98)))
    def shade(g):
        f=np.where(g<NO/2,0,g);gy,gx=np.gradient(f);sh=np.clip(.62+.33*(gx-gy),.15,1);t=np.clip(f/hi,0,1);im=np.stack([90+150*t,110+110*t,150-20*t],-1)*sh[...,None];im[~inn]*=.45;return im
    P=[('LASER SCAN',shade(F))]
    if N is not None:
        d=np.where((L>1.5)&(N>NO/2)&inn,N-e.get('offset',0)-L,0);a=np.clip(np.abs(d)/3,0,1)[...,None];c=np.where(d[...,None]>0,[230,60,50],[60,110,240])
        P+=[(f"MODEL  match {e['match']}",shade(N)),('DIFFERENCE  red high, blue low',(1-a)*np.array([40,42,46])+a*c)]
    h,w=L.shape;k=460/max(w,h);W=max(330,int(w*k)+10);im=Image.new('RGB',(W*len(P),int(h*k)+44),(20,20,22));D=ImageDraw.Draw(im)
    for i,(t,p) in enumerate(P):im.paste(Image.fromarray(np.clip(p[::-1],0,255).astype('u1')).resize((int(w*k),int(h*k))),(W*i+5,38));D.text((W*i+8,10),t if i else f'{name}  {t}',fill=(255,255,255))
    os.makedirs(os.path.dirname(out),exist_ok=True);im.save(out)
def main(ids):
    R={r['id']:r for r in json.load(open(G+'/records/buildings.json'))}
    for i in ids:
        f=f'{G}/scan/{i}.npz'
        if not os.path.exists(f):print(i,'has no scan file');continue
        P=np.load(f)['p'].astype(np.float32)/100;m=f'{G}/out/landmarks/{i}.npz';T=np.load(m)['pos0'].reshape(-1,3,3) if os.path.exists(m) else None
        e,*g=compare(R[i],P,T);o=f'{G}/out/shots/{i}-scan.png';picture(o,i,e,*g);print(i,e or 'no model yet',o)
if __name__=='__main__':main(sys.argv[1:])
