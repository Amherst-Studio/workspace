"""The network: four 1x1 convolutions with ReLU between them, shared by all 96 people; that is the same small stack for every column of
an input of shape (1, channels, 1, 96). Output per person: acceleration / 3, turn / 3, yield (> 0 = stand and wait)."""
import json,os
import numpy as np
from ground import HERE
SIZES=[76,128,128,64,3]
class Net:
    def __init__(s,seed=0,sizes=SIZES):
        r=np.random.default_rng(seed);s.W=[(r.normal(size=(a,b))*np.sqrt(2/a)*(1 if i<len(sizes)-2 else .1)).astype(np.float32) for i,(a,b) in enumerate(zip(sizes,sizes[1:]))];s.b=[np.zeros(b,np.float32) for b in sizes[1:]]
    def count(s):return sum(w.size for w in s.W)+sum(b.size for b in s.b)
    def __call__(s,x):
        for i,(w,b) in enumerate(zip(s.W,s.b)):
            x=x@w+b
            if i<len(s.W)-1:x=np.maximum(x,0)
        return x
    def half(s,x):
        """The same with 16-bit floats everywhere: inputs, weights, every product and sum rounded to 16 bits between layers and in 8 partial sums."""
        x=x.astype(np.float16)
        for i,(w,b) in enumerate(zip(s.W,s.b)):
            w=w.astype(np.float16);n=w.shape[0];y=np.zeros((len(x),w.shape[1]),np.float16)
            for k in range(8):j=slice(k*n//8,(k+1)*n//8);y=(y+(x[:,j].astype(np.float32)@w[j].astype(np.float32)).astype(np.float16)).astype(np.float16)
            x=(y+b.astype(np.float16)).astype(np.float16)
            if i<len(s.W)-1:x=np.maximum(x,np.float16(0))
        return x.astype(np.float32)
    def grad(s,x,dout):
        """Forward, then gradients for d loss / d output given by dout(y) -> (loss, dy)."""
        A=[x]
        for i,(w,b) in enumerate(zip(s.W,s.b)):
            y=A[-1]@w+b
            A.append(np.maximum(y,0) if i<len(s.W)-1 else y)
        loss,d=dout(A[-1]);gW=[];gb=[]
        for i in range(len(s.W)-1,-1,-1):
            gW.append(A[i].T@d);gb.append(d.sum(0))
            if i:d=(d@s.W[i].T)*(A[i]>0)
        return loss,gW[::-1]+gb[::-1]
    def flat(s):return np.concatenate([p.ravel() for p in s.W+s.b])
    def load(s,v):
        i=0
        for p in s.W+s.b:p[...]=v[i:i+p.size].reshape(p.shape);i+=p.size
        return s
def mover(net,half=False):
    """The network as a mover for sim.run, exactly as the game uses it. Looking for cars (halt) is not left to it."""
    f=net.half if half else net
    def go(s):o=f(s.I);return o[:,0]*3,o[:,1]*3,np.where((o[:,2]>0)|s.halt,1.,0.)
    return go
def read(path=HERE+'/out/mind.npz'):
    z=np.load(path);n=Net(sizes=[int(v) for v in z['sizes']]);n.W=[z[f'w{i}'].astype(np.float32) for i in range(len(n.W))];n.b=[z[f'b{i}'].astype(np.float32) for i in range(len(n.b))];return n
