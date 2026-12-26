using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Graphics options: presets, the parts they switch, saving, the first choice by graphics card.
//   -gfx low|medium|high|ultra    a preset for one run (nothing is saved)
//   -gfxSet upscaler=unity.stp,mode=2,gi=1    single options on top of it
//   -gfxTune key=v,key=v          any number of the look (Gfx15Look.cs) for one run
//   -nogfx15                      the game as it was before
// Gfx15Upscale.cs holds the upscalers, Gfx15Look.cs the light and
// colour, Gfx15Menu.cs the page in the pause menu, Gfx15Bench.cs the measuring.
namespace Amherst
{
    [Serializable] sealed class Gfx15Options
    {
        public int preset=2;            // 0 low .. 3 ultra, 4 own mix
        public string upscaler="";      // id of Gfx15Upscalers, "" uses automatic spatial filtering
        public int mode=2;              // 0 off, 1 native AA, 2 quality, 3 balanced, 4 performance, 5 ultra performance
        public int aa=2;
        public int gi=1,reflect=1,shadow=2,plants=2;
        public float crowd=1;           // most traffic, people and small detail (Valley.Quality), set by the preset
        public float sharp=.45f,fov;
        public int sync=1,limit;        // sync: 0 off, 1 the game's own pacing, 2 every refresh. limit: frames per second, 0 none
        public Gfx15Options Copy()=>(Gfx15Options)MemberwiseClone();
    }
    static class G15
    {
        static readonly Dictionary<string,float> set=new Dictionary<string,float>();
        public static float Get(string key,float standard)=>set.Count>0&&set.TryGetValue(key,out float v)?v:standard;
        public static float Set(string key,float v){float old=Get(key,float.NaN);if(float.IsNaN(v))set.Remove(key);else set[key]=v;return old;}
        public static void Read(string list){
            if(string.IsNullOrEmpty(list))return;
            foreach(var item in list.Split(',')){
                var pair=item.Split('=');
                if(pair.Length==2&&float.TryParse(pair[1],NumberStyles.Float,CultureInfo.InvariantCulture,out float v))set[pair[0].Trim()]=v;
            }
        }
    }
    public sealed partial class Homecoming
    {
        const string Gfx15Save="amherst.gfx15.v1";
        internal static readonly string[] Gfx15Presets={"Low","Medium","High","Ultra","Custom"};
        Gfx15Options gfx15=new Gfx15Options();
        bool gfx15On,gfx15Pinned;       // pinned: from the command line, not to be saved
        Volume gfx15Volume;
        ScreenSpaceReflectionVolumeSettings gfx15Mirror;
        Bloom gfx15Bloom;
        DepthOfField gfx15Focus;
        ColorAdjustments gfx15Grade;
        ShadowsMidtonesHighlights gfx15Shade;

        void Gfx15PlayStart(){
            if(Valley.Headless||Valley.Off("gfx15")||lens==null)return;
            G15.Read(Gfx15Word("-gfxTune"));
            gfx15Asset=GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            if(!gfx15Asset||!lensData)return;
            Gfx15FindUpscalers();
            Gfx15Choose();
            var go=new GameObject("Graphics options");go.transform.SetParent(transform,false);
            gfx15Volume=go.AddComponent<Volume>();gfx15Volume.isGlobal=true;gfx15Volume.priority=200;
            var profile=gfx15Volume.profile;
            gfx15Mirror=profile.Add<ScreenSpaceReflectionVolumeSettings>();
            Town.TownLight.Mirrors(gfx15Mirror);
            gfx15Bloom=profile.Add<Bloom>();
            gfx15Focus=profile.Add<DepthOfField>();
            gfx15Grade=profile.Add<ColorAdjustments>();
            gfx15Shade=profile.Add<ShadowsMidtonesHighlights>();
            gfx15On=true;
            Gfx15LookStart();
            Gfx15Apply();
            Debug.Log($"AMHERST gfx ready: {Gfx15Line()}, upscalers {string.Join(", ",gfx15Upscalers.ConvertAll(u=>u.name+" ("+u.id+")"))}, {SystemInfo.graphicsDeviceName} {SystemInfo.graphicsMemorySize} MB, {SystemInfo.graphicsDeviceType}");
        }
        void Gfx15PlayDispose(){
            if(!gfx15On)return;
            gfx15On=false;
            gfx15Restore?.Invoke();gfx15Restore=null;
            Neighborhood.gfx15Thin=4;Neighborhood.gfx15Reach=Neighborhood.gfx15Leaf=Neighborhood.gfx15Far=1;
            if(gfx15Volume!=null)Destroy(gfx15Volume.gameObject);
        }
        string Gfx15Line()=>FormattableString.Invariant($"preset {Gfx15Presets[gfx15.preset]}, upscaler {Gfx15UpscalerName()} {Gfx15Modes[gfx15.mode]}, gi {gfx15.gi}, reflections {gfx15.reflect}, shadows {gfx15.shadow}, AA {Gfx15AA[gfx15.aa]}, plants {gfx15.plants}");

        // The card's memory and family, no benchmark: a wrong guess is one click away from right.
        static int Gfx15Guess(){
            string card=SystemInfo.graphicsDeviceName.ToLowerInvariant();int memory=SystemInfo.graphicsMemorySize;
            if(SystemInfo.graphicsDeviceType==GraphicsDeviceType.Metal)return 1;
            bool shared=card.Contains("intel")&&!card.Contains("arc")||card.Contains("radeon(tm) graphics")||card.Contains("vega");
            if(shared||memory<5500)return 0;
            return memory<9500?1:2;
        }
        internal static void Gfx15Preset(Gfx15Options o,int preset){
            o.preset=preset;
            o.mode=preset==0?4:preset==3?1:2;
            o.gi=preset<2?0:preset-1;
            o.reflect=preset<1?0:preset<3?1:2;
            o.shadow=preset;
            o.aa=preset==0?1:2;
            o.plants=Mathf.Min(preset,2);
            o.crowd=preset==0?.5f:preset==1?.8f:1;
        }
        void Gfx15Choose(){
            gfx15=new Gfx15Options();
            Gfx15Preset(gfx15,Gfx15Guess());
            string word=Gfx15Word("-gfx"),single=Gfx15Word("-gfxSet");
            gfx15Pinned=Valley.Testing||word!=null||single!=null;
            if(!gfx15Pinned&&PlayerPrefs.HasKey(Gfx15Save)){
                try{
                    var read=JsonUtility.FromJson<Gfx15Options>(PlayerPrefs.GetString(Gfx15Save));
                    if(read!=null)gfx15=read;
                }catch(Exception e){Debug.LogWarning("AMHERST gfx: options unreadable, starting fresh: "+e.Message);}
            }
            if(word!=null){
                int at=Array.FindIndex(Gfx15Presets,p=>string.Equals(p,word,StringComparison.OrdinalIgnoreCase));
                if(at>=0&&at<4)Gfx15Preset(gfx15,at);else Debug.LogWarning("AMHERST gfx: no preset "+word);
            }
            if(single!=null)foreach(var item in single.Split(',')){
                var kv=item.Split('=');if(kv.Length!=2)continue;
                if(kv[0]=="upscaler")gfx15.upscaler=kv[1];
                else if(float.TryParse(kv[1],NumberStyles.Float,CultureInfo.InvariantCulture,out float v))Gfx15Key(kv[0],v);
            }
            gfx15.preset=Mathf.Clamp(gfx15.preset,0,4);gfx15.mode=Mathf.Clamp(gfx15.mode,0,5);
            gfx15.gi=Mathf.Clamp(gfx15.gi,0,2);gfx15.reflect=Mathf.Clamp(gfx15.reflect,0,2);gfx15.shadow=Mathf.Clamp(gfx15.shadow,0,3);
            gfx15.sync=Mathf.Clamp(gfx15.sync,0,2);gfx15.aa=Mathf.Clamp(gfx15.aa,0,3);gfx15.plants=Mathf.Clamp(gfx15.plants,0,2);gfx15.sharp=Mathf.Clamp01(gfx15.sharp);
            gfx15.fov=Mathf.Clamp(gfx15.fov,-10,20);gfx15.crowd=Mathf.Clamp(gfx15.crowd,.35f,1);
        }
        void Gfx15Store(){
            if(gfx15Pinned)return;
            PlayerPrefs.SetString(Gfx15Save,JsonUtility.ToJson(gfx15));PlayerPrefs.Save();
        }

        static readonly int[] Gfx15ShadowSize={1024,2048,4096,4096};
        static readonly float[] Gfx15ShadowFar={80,118,165,230};
        // Everything takes effect with the next frame; nothing here needs a restart.
        void Gfx15Apply(){
            if(!gfx15On)return;
            var o=gfx15;
            bounceLight.enabled.Override(!Valley.Off("bounce")&&o.gi>0);
            bounceLight.ApplyPreset(o.gi==2?SurfaceCacheGIVolumeOverride.PresetQuality.High:SurfaceCacheGIVolumeOverride.PresetQuality.Medium);
            bounceLight.volumeDistanceFallback.Override(true);
            gfx15Mirror.mode.Override(o.reflect==0||Valley.Off("mirrors")?ScreenSpaceReflectionVolumeSettings.ReflectionMode.Disabled:
                Valley.Off("townglass")?ScreenSpaceReflectionVolumeSettings.ReflectionMode.OpaquesOnly:
                ScreenSpaceReflectionVolumeSettings.ReflectionMode.OpaquesAndTransparents);
            gfx15Mirror.maxRayLength.Override(o.reflect==2?90:60);
            gfx15Asset.shadowDistance=Gfx15ShadowFar[o.shadow];
            gfx15Asset.mainLightShadowmapResolution=Gfx15ShadowSize[o.shadow];
            gfx15Asset.shadowCascadeCount=o.shadow==0?2:4;
            gfx15Asset.cascade2Split=.22f;
            gfx15Asset.cascade4Split=o.shadow<2?new Vector3(.062f,.165f,.42f):new Vector3(.045f,.13f,.38f);
            if(!Valley.Has("-quality"))Valley.Quality=o.crowd;
            Neighborhood.gfx15Leaf=o.plants==0?3.5f:o.plants==1?1.6f:1;
            Neighborhood.gfx15Far=o.plants==0?.4f:1;
            Neighborhood.gfx15Thin=o.plants==0?2:o.plants==1?3:4;
            Neighborhood.gfx15Reach=o.plants==0?.6f:o.plants==1?.8f:1;
            Gfx15LookApply();
            Gfx15Upscale();
            Gfx15Pace();
        }
        // The screen's pace. Test harnesses keep their own.
        void Gfx15Pace(){
            if(testing&&!Valley.Has("-gfxPace"))return;
            paceDisplay=gfx15.sync==1;
            if(paceDisplay)lastSync=0;else QualitySettings.vSyncCount=gfx15.sync==2?1:0;
            Application.targetFrameRate=gfx15.sync==0&&gfx15.limit>0?gfx15.limit:-1;
            // The governor reads long frames as a slow computer: a chosen low limit is not one.
            governorOff=Valley.Has("-quality")||Valley.Off("governor")||gfx15.sync==0&&gfx15.limit>0&&gfx15.limit<58;
        }
        partial void PlayCamera(float dt,int view,ref Vector3 eye,ref Vector3 aim,ref float fov,ref bool handled){
            if(!gfx15On||view>3||Mathf.Abs(gfx15.fov)<.5f)return;
            fov=Mathf.Clamp(fov+gfx15.fov,30,110);handled=true;
        }
        void Gfx15PlayLate(float dt){
            if(!gfx15On)return;
            if(Valley.Quality>gfx15.crowd&&!Valley.Has("-quality"))Valley.Quality=gfx15.crowd;
            Gfx15LookFrame();
            if(gfx15Pipeline!=RenderPipelineManager.currentPipeline){Gfx15BindPipeline();Gfx15Upscale();}
        }
    }
    public sealed partial class Homecoming
    {
        // Townsfolk past the rigged ones are drawn one by one: with last frame's pose they leave no trail behind them.
        sealed partial class Folk{public Matrix4x4 gfx15Was;public int gfx15Frame=-9;}
        static Neighborhood.Car10Pose Gfx15Step(Folk f,Matrix4x4 now){
            var was=f.gfx15Frame==Time.frameCount-1&&((Vector3)(f.gfx15Was.GetColumn(3)-now.GetColumn(3))).sqrMagnitude<1?f.gfx15Was:now;
            f.gfx15Was=now;f.gfx15Frame=Time.frameCount;
            return new Neighborhood.Car10Pose{objectToWorld=now,prevObjectToWorld=was};
        }
    }
    public sealed partial class Neighborhood
    {
        // Share of the grass clumps drawn (of four) and how far, for the vegetation option (Grass9.cs).
        internal static int gfx15Thin=4;
        internal static float gfx15Reach=1;
        // Squared distance to a tree counts this many times when its level of detail is picked (GatherGrove).
        internal static float gfx15Leaf=1;
        // Share of the squared range the valley forest is drawn to (DrawForest).
        internal static float gfx15Far=1;
    }
}
