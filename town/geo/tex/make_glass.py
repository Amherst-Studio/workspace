"""glass_detail.png: slightly wavy panes, HDRP detail layout (R albedo, G normalY, B smoothness, A normalX).
Period 1.6 m."""
import os,json
import numpy as np
from PIL import Image
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=512;P=1.6
v,u=np.meshgrid((N-.5-np.arange(N))/N*P,(np.arange(N)+.5)/N*P,indexing='ij')
u=(u+P/2)%P-P/2
s=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
# No curtains here: the UV origin differs from piece to piece, so any pattern tied to the middle of a window lands off centre.
albedo=np.full_like(u,.5)
rng=np.random.default_rng(7);k=np.fft.fftfreq(N)*N;ky,kx=np.meshgrid(k,k,indexing='ij');f=np.hypot(kx,ky)
h=np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(N,N)))*np.exp(-(f/4.0)**2)*(f>0)));h/=h.std()
gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);g=np.percentile(np.hypot(gx,gy),99)
nx=.5+.5*gx/g*.10;ny=.5-.5*gy/g*.10
im=np.stack([albedo,ny,np.full_like(u,.5),nx],-1)
Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{G}/tex/glass_detail.png')
p=f'{G}/tex/scale.json';d=json.load(open(p));d['glass']=P;json.dump(d,open(p,'w'),indent=1)
