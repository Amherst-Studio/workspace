using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Amherst
{
    public sealed partial class Homecoming
    {
        internal static readonly string[] Gfx15Modes={"Off","Native resolution","Quality","Balanced","Performance","Ultra performance"};
        static readonly float[] Gfx15Scale={1,1,.667f,.588f,.5f,.334f};
        static readonly string[] Gfx15AA={"Off","FXAA","SMAA","TAA"};
        static readonly AntialiasingMode[] Gfx15Filters={
            AntialiasingMode.None,AntialiasingMode.FastApproximateAntialiasing,
            AntialiasingMode.SubpixelMorphologicalAntiAliasing,AntialiasingMode.TemporalAntiAliasing};
        readonly List<(string id,string name)> gfx15Upscalers=new List<(string,string)>();
        UniversalRenderPipeline gfx15Pipeline;
        UniversalRenderPipelineAsset gfx15Asset;
        Action gfx15Restore;

        void Gfx15FindUpscalers(){
            // TownURP starts at native resolution with scaling disabled. Save shared asset values for editor play mode.
            var asset=gfx15Asset;
            float scale=asset.renderScale,sharp=asset.fsrSharpness,far=asset.shadowDistance,two=asset.cascade2Split;
            bool sharpen=asset.fsrOverrideSharpness;
            int resolution=asset.mainLightShadowmapResolution,cascades=asset.shadowCascadeCount;
            var four=asset.cascade4Split;
            var aa=lensData.antialiasing;
            gfx15Restore=()=>{
                if(asset){
                    asset.renderScale=scale;asset.fsrOverrideSharpness=sharpen;asset.fsrSharpness=sharp;
                    asset.shadowDistance=far;asset.mainLightShadowmapResolution=resolution;
                    asset.shadowCascadeCount=cascades;asset.cascade2Split=two;asset.cascade4Split=four;
                }
                if(lensData)lensData.antialiasing=aa;
                if(gfx15Pipeline!=null&&gfx15Pipeline==RenderPipelineManager.currentPipeline)gfx15Pipeline.SetUpscaler("unity.auto");
            };
            Gfx15BindPipeline();
        }
        void Gfx15BindPipeline(){
            gfx15Pipeline=RenderPipelineManager.currentPipeline as UniversalRenderPipeline;
            gfx15Upscalers.Clear();
            gfx15Upscalers.Add(("unity.auto","Auto"));
            if(gfx15Pipeline==null)return; // first render may follow PlayStart
            // Registration alone does not guarantee device support in Core's SetActiveUpscaler.
            foreach(string id in gfx15Pipeline.availableUpscalerIds){
                switch(id){
                    case "unity.bilinear":gfx15Upscalers.Add((id,"Bilinear"));break;
                    case "unity.point":gfx15Upscalers.Add((id,"Nearest"));break;
                    case "amd.fsr1":if(FSRUtils.IsSupported())gfx15Upscalers.Add((id,"FSR 1"));break;
                    case "unity.stp":if(STP.IsSupported())gfx15Upscalers.Add((id,"STP"));break;
                }
            }
        }
        int Gfx15Index()=>Mathf.Max(0,gfx15Upscalers.FindIndex(u=>u.id==gfx15.upscaler));
        string Gfx15UpscalerId()=>gfx15Upscalers[Gfx15Index()].id;
        string Gfx15UpscalerName()=>gfx15Upscalers[Gfx15Index()].name;
        void Gfx15Upscale(){
            string id=gfx15.mode==0?"unity.auto":Gfx15UpscalerId();
            if(gfx15Pipeline!=null&&!gfx15Pipeline.SetUpscaler(id)){
                Debug.LogWarning("AMHERST gfx: unavailable upscaler "+id);
                gfx15.upscaler=id="unity.auto";
                gfx15Pipeline.SetUpscaler(id);
            }
            gfx15Asset.renderScale=Gfx15Scale[gfx15.mode];
            gfx15Asset.fsrOverrideSharpness=id=="amd.fsr1";
            gfx15Asset.fsrSharpness=gfx15.sharp;
            lensData.antialiasing=id=="unity.stp"?AntialiasingMode.TemporalAntiAliasing:Gfx15Filters[gfx15.aa];
            CutHistory();
        }
        string Gfx15Running(){
            string active=gfx15.mode==0?"Native":gfx15Pipeline?.activeUpscalerName;
            return FormattableString.Invariant($"{active} / {gfx15Asset.renderScale:P0} / output {lens.pixelWidth}x{lens.pixelHeight}");
        }
    }
}
