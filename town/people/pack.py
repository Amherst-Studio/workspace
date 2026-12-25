"""python3 pack.py work/polished.npy  ->  out/mind.npz: weights, order, units and scale of the inputs, and 20 test pairs from real steps."""
import sys
import numpy as np
from sim import *;from net import *
scale=np.ones(CH,np.float32)
for i,n in enumerate(NAMES):
    g,_,c=n.partition('_')
    if n in('near_x','near_y','last_acc','last_turn'):scale[i]=3
    elif n in('far_x','far_y'):scale[i]=8
    elif n in('speed','wish','lane'):scale[i]=2
    elif n=='half':scale[i]=4
    elif n in('kerb','end'):scale[i]=6
    elif n=='cross_left':scale[i]=14
    elif n=='patience':scale[i]=4
    elif n.startswith('ring'):scale[i]=5
    elif g in[f'p{k}' for k in range(PEOPLE)]:scale[i]=dict(x=4,y=4,vx=2,vy=2,close=4,friend=1)[c]
    elif g in[f'c{k}' for k in range(CARS)]:scale[i]=dict(x=20,y=20,vx=10,vy=10,gap=6,risk=1)[c]
if __name__=='__main__':
    net=Net().load(np.load(sys.argv[1]));X=[]
    for a in AREAS:
        S=Sim(Yard(a),[2_000_000]);mv=mover(net)
        for t in range(400):
            S.wishes();S.step(*mv(S))
            if t%40==39:S.wishes();X.append(S.I.copy())
    X=np.stack(X).astype(np.float32);Y=np.stack([net(x) for x in X]);inv=np.array([n in('kerb','end') or n.startswith('ring') or n.startswith('p') and n.endswith('_close') for n in NAMES])
    np.savez_compressed(HERE+'/out/mind.npz',**{f'w{i}':w for i,w in enumerate(net.W)},**{f'b{i}':b for i,b in enumerate(net.b)},sizes=np.array(SIZES),input_names=np.array(NAMES),input_scale=scale,input_is_one_minus=inv,output_names=np.array(['acceleration','turn','yield']),output_scale=np.array([3,3,1],np.float32),step_seconds=np.float32(DT),test_in=X.transpose(0,2,1)[:,:,None],test_out=Y.transpose(0,2,1)[:,:,None]);print('weights',net.count(),'pairs',X.shape,Y.shape)
