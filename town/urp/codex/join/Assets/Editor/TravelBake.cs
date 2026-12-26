using UnityEngine;
using UnityEditor;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using Obj=UnityEngine.Object;

public static class TravelBake {
    const string Source="Assets/Afterhours/",Out="Assets/Resources/Afterhours/People/";
    static T Keep<T>(T asset,string path) where T:Obj{
        var old=AssetDatabase.LoadAssetAtPath<T>(path);
        if(old){EditorUtility.CopySerialized(asset,old);EditorUtility.SetDirty(old);Obj.DestroyImmediate(asset);return old;}
        AssetDatabase.CreateAsset(asset,path);return asset;
    }
    static Material Fabric(int id,string kind){
        string file=Source+"person"+id+"/"+kind;
        bool cut=kind=="opacity";
        // Reuse the checked-in Lit variants, including the double-sided cutout
        // queue, keywords, render tags and per-surface bump strength.
        var template=AssetDatabase.LoadAssetAtPath<Material>(Out+"p0"+kind+".mat");
        if(!template||template.shader.name!="Universal Render Pipeline/Lit")
            throw new System.Exception("Missing Lit traveler template for "+kind);
        var m=new Material(template){name="p"+id+kind};
        var color=AssetDatabase.LoadAssetAtPath<Texture2D>(file+"_color.tga");
        if(!color)throw new System.Exception(file);
        m.SetTexture("_BaseMap",color);m.SetTexture("_MainTex",color);
        m.SetColor("_BaseColor",Color.white);
        if(cut)m.SetFloat("_Cutoff",TravelImport.Cutoff);
        else{
            var normal=AssetDatabase.LoadAssetAtPath<Texture2D>(file+"_normal.tga");
            var gloss=AssetDatabase.LoadAssetAtPath<Texture2D>(file+(id==3?"_specular.tga":"_gloss.png"));
            if(!normal||!gloss)throw new System.Exception("Missing surface textures at "+file);
            m.SetTexture("_BumpMap",normal);m.SetTexture("_MetallicGlossMap",gloss);
        }
        if(cut?!m.IsKeywordEnabled("_ALPHATEST_ON"):(!m.IsKeywordEnabled("_NORMALMAP")||!m.IsKeywordEnabled("_METALLICSPECGLOSSMAP")))
            throw new System.Exception("Lit material state "+file+" "+string.Join(",",m.shaderKeywords));
        Debug.Log($"CAST fabric {id} {kind} queue {m.renderQueue} {string.Join(",",m.shaderKeywords)}");
        return Keep(m,Out+"p"+id+kind+".mat");
    }
    static void Motion(int id,GameObject a,SkinnedMeshRenderer skin){
        var bones=a.GetComponentsInChildren<Transform>(true).Where(x=>x.name.StartsWith("Bip01")).ToArray();
        var hips=bones.First(b=>b.name=="Bip01 Pelvis");var head=bones.First(b=>b.name=="Bip01 Head");
        var root=bones.First(b=>b.name=="Bip01");
        if(bones.Select(b=>b.name).Distinct().Count()!=bones.Length)throw new System.Exception("Duplicate rig joints");
        var mesh=new Mesh();
        using(var w=new BinaryWriter(File.Open(Out+"poses"+id+".bytes",FileMode.Create))){
            w.Write(bones.Length);foreach(var b in bones)w.Write(b.name);
            foreach(string key in new[]{"idle_breathe_01","walk_neutral","run_neutral","sit_chair_idle_neutral_01"}){
                string path=Source+"moves/"+(id==1?"f_":"m_")+key+".fbx";
                var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().First(q=>!q.name.StartsWith("__"));
                bool seat=key.StartsWith("sit");
                int count=Mathf.RoundToInt(clip.length*(seat?10:30));
                w.Write(count);w.Write(clip.length);
                clip.SampleAnimation(a,0);
                var start=hips.position;clip.SampleAnimation(a,clip.length-.00003f);
                var step=hips.position-start;
                if((key=="walk_neutral"||key=="run_neutral")&&step.z<1)throw new System.Exception("Missing root motion "+key);
                float min=999,max=-999;
                var offsets=new Vector3[count];var turns=new Quaternion[count*bones.Length];var locations=new Vector3[count*bones.Length];
                var samples=new List<Vector3>();
                for(int k=0;k<count;k++){
                    float u=(float)k/count;clip.SampleAnimation(a,u*clip.length);
                    offsets[k]=root.position-new Vector3(start.x+u*step.x,seat?hips.position.y:0,start.z+u*step.z);
                    if(k==0){
                        Debug.Log($"CAST axes {id} {key} root {root.position.ToString("F4")} hips {hips.position.ToString("F4")} local {root.localPosition.ToString("F4")}");
                        foreach(var b in bones.Where(b=>new[]{"Bip01 L Foot","Bip01 L Hand","Bip01 Spine2","Bip01 Head","Bip01 L Finger1"}.Contains(b.name)))
                            Debug.Log($"CAST joint {id} {key} {b.name} {b.position.ToString("F3")} rotation {b.rotation.ToString("F3")}");
                    }
                    for(int z=0;z<bones.Length;z++){turns[k*bones.Length+z]=bones[z].localRotation;locations[k*bones.Length+z]=bones[z].localPosition;}
                    if(seat&&k%10!=0)continue;
                    skin.BakeMesh(mesh);mesh.GetVertices(samples);
                    var mat=skin.localToWorldMatrix;
                    foreach(var v in samples){var q=mat.MultiplyPoint3x4(v);min=Mathf.Min(min,q.y);max=Mathf.Max(max,q.y);}
                }
                Debug.Log($"CAST pose {id} {key} {count} feet {min:F3} top {max:F3} step {step} hip {hips.position} head {head.position} root {root.position}");
                if(max>2.32f||max<.88f||min<-.28f)throw new System.Exception("Check character binding");
                for(int k=0;k<count;k++){
                    for(int z=0;z<bones.Length;z++){
                        int ix=k*bones.Length+z;
                        Vector3 p=bones[z]==root?root.parent.InverseTransformPoint(offsets[k]-Vector3.up*(seat?0:min)):locations[ix];
                        Quaternion r=turns[ix];
                        w.Write(p.x);w.Write(p.y);w.Write(p.z);w.Write(r.x);w.Write(r.y);w.Write(r.z);w.Write(r.w);
                    }
                }
            }
        }
        Obj.DestroyImmediate(mesh);
    }
    public static void Cook()=>CookPeople(0,3);
    // Rebuild the fourth traveler independently of the original three.
    public static void CookCandido()=>CookPeople(3,4);
    static void CookPeople(int first,int end){
        Directory.CreateDirectory(Out);
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        for(int id=first;id<end;id++){
            string file=Directory.GetFiles(Source+"person"+id,"*.fbx").Single();
            var source=AssetDatabase.LoadAssetAtPath<GameObject>(file);
            var a=Obj.Instantiate(source);a.name="Traveler"+id;
            var skin=a.GetComponentInChildren<SkinnedMeshRenderer>();
            var clipper=a.GetComponent<Animation>();if(clipper)Obj.DestroyImmediate(clipper);
            var mesh=ShapeRefine.Refine(skin.sharedMesh);
            skin.sharedMesh=Keep(mesh,Out+"skin"+id+".asset");
            skin.sharedMaterials=skin.sharedMaterials.Select(m=>Fabric(id,m.name.Split('_').Last())).ToArray();
            skin.quality=SkinQuality.Bone4;
            skin.updateWhenOffscreen=false;
            var box=skin.localBounds;box.Expand(.8f);skin.localBounds=box;
            var prefab=PrefabUtility.SaveAsPrefabAsset(a,Out+"Traveler"+id+".prefab");
            if(!prefab)throw new System.Exception("Missing Traveler prefab "+id);
            Debug.Log($"CAST prefab {id} {skin.sharedMesh.vertexCount} vertices {skin.sharedMesh.triangles.Length/3} triangles {skin.bones.Length} joints");
            Motion(id,a,skin);Obj.DestroyImmediate(a);
        }
        AssetDatabase.SaveAssets();AssetDatabase.Refresh();
        Debug.Log("CAST cook complete");
    }
}
