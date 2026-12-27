"""Reads one of the bought-in cars (glTF) into triangle soup in our model space: x right, y ahead, z up, metres."""
import json,os
import numpy as np
T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'};N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def load(folder):
    g=json.load(open(folder+'/scene.gltf'));b=open(folder+'/scene.bin','rb').read()
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n=N[a['type']];s=np.dtype(T[a['componentType']]).itemsize
        return np.ndarray((a['count'],n),T[a['componentType']],b,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',n*s),s)).copy()
    out=[]
    def walk(i,M):
        n=g['nodes'][i]
        if 'matrix' in n:L=np.array(n['matrix'],float).reshape(4,4).T
        else:
            L=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);L[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(n.get('scale',[1,1,1]));L[:3,3]=n.get('translation',[0,0,0])
        M=M@L
        if 'mesh' in n:
            for p in g['meshes'][n['mesh']]['primitives']:
                k=acc(p['indices']).ravel();P=acc(p['attributes']['POSITION'])[k]@M[:3,:3].T+M[:3,3];R=acc(p['attributes']['NORMAL'])[k]@np.linalg.inv(M[:3,:3]);R/=np.maximum(np.linalg.norm(R,axis=1),1e-9)[:,None]
                u=acc(p['attributes']['TEXCOORD_0'])[k] if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(k),2));S=[2,0,1]
                out.append(dict(name=n['name'],mat=g['materials'][p['material']]['name'],P=P[:,S].reshape(-1,3,3),N=R[:,S].reshape(-1,3,3),uv=u.reshape(-1,3,2)))
        for c in n.get('children',[]):walk(c,M)
    for r in g['scenes'][g.get('scene',0)]['nodes']:walk(r,np.eye(4))
    return g,out
def patches(P,angle):
    """Triangles that hang together over edges flatter than the angle -> number of the patch for each."""
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];_,v=np.unique(np.round(P.reshape(-1,3)/.0004).astype(np.int64),axis=0,return_inverse=True);v=v.reshape(-1,3)
    e=np.sort(np.concatenate([v[:,[0,1]],v[:,[1,2]],v[:,[2,0]]]),1);t=np.tile(np.arange(len(P)),3);o=np.lexsort((e[:,1],e[:,0]));e,t=e[o],t[o];same=(e[1:]==e[:-1]).all(1);a,b=t[1:][same],t[:-1][same];ok=np.abs((n[a]*n[b]).sum(1))>np.cos(np.radians(angle))
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(ok.sum()),(a[ok],b[ok])),shape=(len(P),len(P))),directed=False)[1],n
