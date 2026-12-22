using UnityEngine;
using UnityEditor;
using UnityEngine.Rendering.HighDefinition;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using Obj=UnityEngine.Object;

public static class TravelBake {
    const string Source="Assets/Afterhours/",Out="Assets/Resources/Afterhours/";
    static T Keep<T>(T asset,string path) where T:Obj{
        var old=AssetDatabase.LoadAssetAtPath<T>(path);
        if(old){EditorUtility.CopySerialized(asset,old);EditorUtility.SetDirty(old);return old;}
        AssetDatabase.CreateAsset(asset,path);return asset;
    }
    static Material Fabric(int id,string kind){
        string file=Source+"person"+id+"/"+kind;
        bool cut=kind=="opacity";
        var m=new Material(AssetDatabase.LoadAssetAtPath<Material>("Assets/Resources/TownSurface.mat"));
        var color=AssetDatabase.LoadAssetAtPath<Texture2D>(file+"_color.tga");
        if(color==null)throw new System.Exception(file);
        m.SetTexture("_BaseColorMap",color);m.SetColor("_BaseColor",new Color(.94f,.94f,.94f));
        m.SetFloat("_Metallic",0);m.SetFloat("_Smoothness",kind=="head"?.32f:.235f);
        if(!cut){
            m.SetTexture("_NormalMap", AssetDatabase.LoadAssetAtPath<Texture2D>(file+"_normal.tga"));
            m.SetFloat("_NormalScale",kind=="head"?.61f:.92f);
        }else{
            m.SetFloat("_AlphaCutoffEnable",1);m.SetFloat("_AlphaCutoff",.405f);
            m.SetFloat("_DoubleSidedEnable",1);m.SetFloat("_CullMode",0);m.SetFloat("_CullModeForward",0);
        }
        HDMaterial.ValidateMaterial(m);
        return Keep(m,Out+"p"+id+kind+".mat");
    }
    static void Motion(int id,GameObject a,SkinnedMeshRenderer skin){
        var bones=a.GetComponentsInChildren<Transform>(true).Where(x=>x.name.StartsWith("Bip01")).ToArray();
        var hips=bones.First(b=>b.name=="Bip01 Pelvis");var head=bones.First(b=>b.name=="Bip01 Head");
        var root=bones.First(b=>b.name=="Bip01");
        var mesh=new Mesh();
        using(var w=new BinaryWriter(File.Open(Out+"poses"+id+".bytes",FileMode.Create))){
            w.Write(bones.Length);foreach(var b in bones)w.Write(b.name);
            foreach(string key in new[]{"idle_breathe_01","walk_neutral","run_neutral","sit_chair_idle_neutral_01"}){
                string path=Source+"moves/"+(id==1?"f_":"m_")+key+".fbx";
                var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().First(q=>!q.name.StartsWith("__"));
                bool seat=key.StartsWith("sit");
                int count=seat?1:Mathf.RoundToInt(clip.length*30);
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
                    offsets[k]=root.position-new Vector3(start.x+u*step.x,0,start.z+u*step.z);
                    for(int z=0;z<bones.Length;z++){turns[k*bones.Length+z]=bones[z].localRotation;locations[k*bones.Length+z]=bones[z].localPosition;}
                    skin.BakeMesh(mesh);mesh.GetVertices(samples);
                    var mat=skin.localToWorldMatrix;
                    foreach(var v in samples){var q=mat.MultiplyPoint3x4(v);min=Mathf.Min(min,q.y);max=Mathf.Max(max,q.y);}
                }
                Debug.Log($"CAST pose {id} {key} {count} feet {min:F3} top {max:F3} step {step} hip {hips.position} head {head.position} root {root.position}");
                if(max>2.32f||max<.88f||min<-.28f)throw new System.Exception("Check character binding");
                for(int k=0;k<count;k++){
                    for(int z=0;z<bones.Length;z++){
                        int ix=k*bones.Length+z;
                        Vector3 p=bones[z]==root?offsets[k]-Vector3.up*(seat?0:min):locations[ix];
                        Quaternion r=turns[ix];
                        w.Write(p.x);w.Write(p.y);w.Write(p.z);w.Write(r.x);w.Write(r.y);w.Write(r.z);w.Write(r.w);
                    }
                }
            }
        }
        Obj.DestroyImmediate(mesh);
    }
    public static void Cook(){
        for(int id=0;id<3;id++){
            string file=Directory.GetFiles(Source+"person"+id,"*.fbx").Single();
            var source=AssetDatabase.LoadAssetAtPath<GameObject>(file);
            var a=Obj.Instantiate(source);a.name="Traveler"+id;
            var skin=a.GetComponentInChildren<SkinnedMeshRenderer>();
            var clipper=a.GetComponent<Animation>();if(clipper)Obj.DestroyImmediate(clipper);
            var mesh=ShapeRefine.Refine(skin.sharedMesh);
            if(mesh.vertexCount<28500){var baseMesh=mesh;mesh=ShapeRefine.Refine(baseMesh);Obj.DestroyImmediate(baseMesh);}
            skin.sharedMesh=Keep(mesh,Out+"skin"+id+".asset");
            skin.sharedMaterials=skin.sharedMaterials.Select(m=>Fabric(id,m.name.Split('_').Last())).ToArray();
            skin.quality=SkinQuality.Bone4;
            skin.updateWhenOffscreen=true;
            PrefabUtility.SaveAsPrefabAsset(a,Out+"Traveler"+id+".prefab");
            Debug.Log($"CAST prefab {id} {mesh.vertexCount} vertices {mesh.triangles.Length/3} triangles {skin.bones.Length} joints");
            Motion(id,a,skin);Obj.DestroyImmediate(a);
        }
        AssetDatabase.SaveAssets();AssetDatabase.Refresh();
    }
    public static void Build(){Cook();BuildAmherst.Mac();}
}
