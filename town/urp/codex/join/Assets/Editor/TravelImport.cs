using UnityEngine;
using UnityEditor;
using System.Linq;
using System.IO;
public class TravelImport : AssetPostprocessor{
    public const float Cutoff=.405f;
    bool Person=>assetPath.StartsWith("Assets/Afterhours/person0/")||
        assetPath.StartsWith("Assets/Afterhours/person1/")||assetPath.StartsWith("Assets/Afterhours/person2/")||
        assetPath.StartsWith("Assets/Afterhours/person3/");
    void OnPreprocessModel(){
        if(!Person&&!assetPath.StartsWith("Assets/Afterhours/moves/"))return;
        var m=(ModelImporter)assetImporter;
        m.animationType=ModelImporterAnimationType.Legacy;
        m.importAnimation=assetPath.Contains("/moves/");m.animationCompression=ModelImporterAnimationCompression.Off;
        m.isReadable=true;m.importCameras=false;m.importLights=false;
        m.importNormals=ModelImporterNormals.Import;
        m.importTangents=ModelImporterTangents.CalculateMikk;
        m.importBlendShapes=false;
    }
    void OnPreprocessTexture(){
        if(!Person)return;
        var t=(TextureImporter)assetImporter;
        if(assetPath.Contains("_normal")){t.textureType=TextureImporterType.NormalMap;t.flipGreenChannel=true;}
        t.maxTextureSize=2048;t.anisoLevel=4;t.mipmapEnabled=true;
        t.filterMode=FilterMode.Trilinear;
        t.textureCompression=TextureImporterCompression.CompressedHQ;
        if(assetPath.EndsWith("_specular.tga")){
            // Reserve alpha for Lit smoothness, derived from the grayscale source.
            t.sRGBTexture=false;t.alphaSource=TextureImporterAlphaSource.FromGrayScale;
            t.maxTextureSize=1024;
        }
        if(assetPath.EndsWith("opacity_color.tga")){
            t.alphaIsTransparency=true;
            t.mipMapsPreserveCoverage=true;t.alphaTestReferenceValue=Cutoff;
        }
    }
    // Calibrate the two dark jackets once, while the original RGB is still
    // uncompressed. Coordinates are in Rocketbox body atlas UVs, bottom up.
    // Preserve the source files, skin, heads, jeans and specular textures.
    void OnPostprocessTexture(Texture2D image){
        // The first three travelers already ship packed gloss maps. Pack the
        // fourth at import time, preserving the source and its texture GUID.
        if(assetPath.StartsWith("Assets/Afterhours/person3/")&&assetPath.EndsWith("_specular.tga")){
            bool head=assetPath.EndsWith("head_specular.tga");
            var packed=image.GetPixels32();
            for(int i=0;i<packed.Length;i++){
                float gloss=Mathf.Lerp(head?.276f:.187f,head?.87f:.81f,packed[i].r/255f);
                packed[i]=new Color32(0,255,0,(byte)Mathf.RoundToInt(255*gloss));
            }
            image.SetPixels32(packed);image.Apply(true,false);
            return;
        }
        bool brown=assetPath=="Assets/Afterhours/person1/body_color.tga";
        if(!brown&&assetPath!="Assets/Afterhours/person0/body_color.tga")return;
        Color32[] pixels=image.GetPixels32();
        int width=image.width,height=image.height;
        int changed=0;
        for(int y=0;y<height;y++){
            float v=(y+.5f)/height;
            if(v<.165f)continue;
            bool sleeves=brown?v>.471f&&v<.738f:v<.562f;
            int margin=sleeves?0:Mathf.RoundToInt(width*(brown?.30f:.29f));
            for(int x=margin;x<width-margin;x++){
                int i=y*width+x;
                Color32 c=pixels[i];
                int peak=Mathf.Max(c.r,Mathf.Max(c.g,c.b));
                if(peak>=164||peak==0)continue;
                // Taper off toward the shirt and warm trim of each jacket.
                float weight=brown?Mathf.InverseLerp(52,27,c.r-c.g):Mathf.InverseLerp(19,5,c.r-c.g);
                if(weight<=0)continue;
                float shade=1-peak/164f;
                float gain=1+weight*(brown?1.24f:.65f)*shade*shade;
                pixels[i]=new Color32((byte)(c.r*gain+.5f),(byte)(c.g*gain+.5f),(byte)(c.b*gain+.5f),c.a);
                changed++;
            }
        }
        image.SetPixels32(pixels);image.Apply(true,false);
        Debug.Log("CAST jacket "+assetPath+" texels "+changed);
    }
    public static void RefreshJackets(){
        foreach(int id in new[]{0,1})
            AssetDatabase.ImportAsset("Assets/Afterhours/person"+id+"/body_color.tga",
                ImportAssetOptions.ForceSynchronousImport|ImportAssetOptions.ForceUpdate);
    }
    public static void Survey(){
        foreach(var f in Directory.GetFiles("Assets/Afterhours","*.fbx",SearchOption.AllDirectories)){
            var src=AssetDatabase.LoadAssetAtPath<GameObject>(f);
            var a=Object.Instantiate(src);
            var t=a.GetComponentsInChildren<Transform>(true);
            Debug.Log("STUDIO "+f+" bones "+t.Length+" "+string.Join("|",t.Take(16).Select(v=>v.name)));
            foreach(var r in a.GetComponentsInChildren<SkinnedMeshRenderer>()){
                var m=r.sharedMesh;
                Debug.Log("STUDIO mesh "+r.name+" "+m.vertexCount+" "+r.bounds+" "+string.Join(",",r.sharedMaterials.Select(x=>x?x.name:"none"))+" rig "+r.bones.Length+" "+r.rootBone.name+" "+m.boneWeights.Length);
            }
            foreach(var clip in AssetDatabase.LoadAllAssetsAtPath(f).OfType<AnimationClip>().Where(x=>!x.name.StartsWith("__"))){
                Debug.Log("STUDIO clip "+clip.name+" "+clip.length+" fps "+clip.frameRate+" "+AnimationUtility.GetCurveBindings(clip)[0].path);
                foreach(var u in new[]{0f,.25f,.5f,.75f,.999f}){
                    clip.SampleAnimation(a,clip.length*u);
                    Debug.Log("SAMPLE "+u+" "+string.Join("|",t.Where(v=>v.name.EndsWith("Pelvis")||v.name.EndsWith("Head")||v.name.EndsWith("Foot")||v.name.EndsWith("Toe0")).Take(8).Select(v=>v.name+v.position.ToString("F3"))));
                }
            }
            Object.DestroyImmediate(a);
        }
    }
}
