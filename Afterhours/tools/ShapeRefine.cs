using UnityEngine;
using System.Linq;
using System.Collections.Generic;
using UnityEngine.Rendering;
using System;
public static class ShapeRefine {
    // Phong interpolation pulls new midpoints toward the local tangent planes.
    // Respect hard edges. Weld the guide normals by position to keep UV seams closed.
    public static Mesh Refine(Mesh src){
        var pos=src.vertices.ToList();var n=src.normals.ToList();var uv=src.uv.ToList();
        var weights=src.boneWeights.ToList();
        if(n.Count!=pos.Count||weights.Count!=pos.Count||uv.Count!=pos.Count)throw new Exception("Missing skin channels on "+src.name);
        var common=new Dictionary<Vector3,Vector3>();
        var edges=new Dictionary<(int,int),int>();
        for(int i=0;i<pos.Count;i++){
            common.TryGetValue(pos[i],out var v);common[pos[i]]=v+n[i];
        }
        BoneWeight Blend(BoneWeight a,BoneWeight b){
            var map=new Dictionary<int,float>();
            void Add(int j,float w){if(w<=0)return;map.TryGetValue(j,out float old);map[j]=w+old;}
            foreach(var bone in new[]{a,b}){
                Add(bone.boneIndex0,bone.weight0);Add(bone.boneIndex1,bone.weight1);
                Add(bone.boneIndex2,bone.weight2);Add(bone.boneIndex3,bone.weight3);
            }
            var q=map.OrderByDescending(p=>p.Value).ThenBy(p=>p.Key).Take(4).ToArray();
            float sum=q.Sum(p=>p.Value);Array.Resize(ref q,4);
            return new BoneWeight{boneIndex0=q[0].Key,weight0=q[0].Value/sum,boneIndex1=q[1].Key,weight1=q[1].Value/sum,
                boneIndex2=q[2].Key,weight2=q[2].Value/sum,boneIndex3=q[3].Key,weight3=q[3].Value/sum};
        }
        int Mid(int a,int b){
            if(a>b)(a,b)=(b,a);
            if(edges.TryGetValue((a,b),out int index))return index;
            index=pos.Count;edges[(a,b)]=index;
            Vector3 q=pos[a],p=pos[b],u=common[q].normalized,v=common[p].normalized,delta=p-q;
            float blend=.16f*Mathf.SmoothStep(0,1,Mathf.Clamp01((Vector3.Dot(u,v)-.22f)*2));
            Vector3 curve=blend*(Vector3.Dot(v,delta)*v-Vector3.Dot(u,delta)*u);
            pos.Add((q+p)*.5f+Vector3.ClampMagnitude(curve,delta.magnitude*.08f));
            n.Add((n[a]+n[b]).normalized);uv.Add((uv[a]+uv[b])*.5f);weights.Add(Blend(weights[a],weights[b]));
            return index;
        }
        var groups=new List<int[]>();
        for(int group=0;group<src.subMeshCount;group++){
            var t=src.GetTriangles(group);var dst=new List<int>(t.Length*4);
            for(int i=0;i<t.Length;i+=3){
                int a=t[i],b=t[i+1],c=t[i+2],d=Mid(a,b),e=Mid(b,c),f=Mid(c,a);
                dst.AddRange(new[]{a,d,f,d,b,e,f,e,c,d,e,f});
            }
            groups.Add(dst.ToArray());
        }
        var mesh=new Mesh{name=src.name+" tailored",indexFormat=pos.Count>65535?IndexFormat.UInt32:IndexFormat.UInt16};
        mesh.SetVertices(pos);mesh.SetNormals(n);mesh.SetUVs(0,uv);mesh.boneWeights=weights.ToArray();mesh.bindposes=src.bindposes;
        mesh.subMeshCount=groups.Count;
        for(int i=0;i<groups.Count;i++)mesh.SetTriangles(groups[i],i);
        mesh.RecalculateBounds();mesh.RecalculateTangents();return mesh;
    }
}
