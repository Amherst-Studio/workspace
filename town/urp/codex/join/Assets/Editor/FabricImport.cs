using UnityEditor;

// The town's grayscale wall gains are linear. Import tangent normals for Lit's _BumpMap.
sealed class FabricImport : AssetPostprocessor
{
    void OnPreprocessTexture(){
        if(!assetPath.StartsWith("Assets/Resources/Fabric/"))return;
        var t=(TextureImporter)assetImporter;
        t.textureType=assetPath.EndsWith("_normal.png")?TextureImporterType.NormalMap:TextureImporterType.Default;
        t.sRGBTexture=false;
        t.alphaSource=TextureImporterAlphaSource.FromInput;
        t.alphaIsTransparency=false;
        t.wrapMode=UnityEngine.TextureWrapMode.Repeat;
        t.filterMode=UnityEngine.FilterMode.Trilinear;
        t.mipmapEnabled=true;
        t.anisoLevel=8;
        t.maxTextureSize=1024;
        t.textureCompression=TextureImporterCompression.CompressedHQ;
    }
}
