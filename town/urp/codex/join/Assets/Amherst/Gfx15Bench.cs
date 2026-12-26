using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Measuring for the graphics pass, uncapped, at a chosen size.
//   -amherstTest -detail -gfxBench      the shot list in AMHERST_SHOTS: one picture and one timing line per row
//     -gfxSize 2560x1440                size of the picture (default 2560x1440, offscreen; -shotHud draws to the window)
//     -gfxTry "a:gi=0|b:shadow=0;gi=0"  after each row, the same view again with these keys changed (Gfx15Key)
//     -gfxTryShots                      a picture of every variant too
//   -amherstTest -detail -gfxDrive 60   a guided ride through town for so many seconds: frame times and hitches
namespace Amherst
{
    public sealed partial class Homecoming
    {
        readonly List<float> gfx15Frame=new List<float>(16384),gfx15Cpu=new List<float>(16384),gfx15Gpu=new List<float>(16384),gfx15Thread=new List<float>(16384);
        readonly FrameTiming[] gfx15Timing=new FrameTiming[1];

        static string Gfx15Word(string flag){
            var line=Environment.GetCommandLineArgs();
            int at=Array.FindIndex(line,a=>string.Equals(a,flag,StringComparison.OrdinalIgnoreCase));
            return at>=0&&at+1<line.Length?line[at+1]:null;
        }
        void Gfx15Uncap(){QualitySettings.vSyncCount=0;Application.targetFrameRate=-1;}
        void Gfx15Target(){
            var size=(Gfx15Word("-gfxSize")??"2560x1440").Split('x');
            if(Valley.Has("-shotHud")){Screen.SetResolution(int.Parse(size[0]),int.Parse(size[1]),FullScreenMode.FullScreenWindow);return;}
            if(auditTarget!=null)return;
            auditTarget=new RenderTexture(int.Parse(size[0]),int.Parse(size[1]),24,RenderTextureFormat.ARGB32);
            lens.targetTexture=auditTarget;
        }
        IEnumerator Gfx15Bench(){
            var rows=ReadShots(Environment.GetEnvironmentVariable("AMHERST_SHOTS"));
            Directory.CreateDirectory(TestFolder);
            mute=true;Gfx15Uncap();Gfx15Target();
            Debug.Log($"AMHERST gfx bench {rows.Count} views, {lens.pixelWidth}x{lens.pixelHeight}, {SystemInfo.graphicsDeviceName}, {SystemInfo.graphicsDeviceType}");
            var tries=(Gfx15Word("-gfxTry")??"").Split(new[]{'|'},StringSplitOptions.RemoveEmptyEntries);
            yield return Settle(60);
            foreach(var row in rows){
                Gfx15Uncap();
                yield return TakeShot(row);
                Valley.RequestHour(row.hour,true);
                yield return Gfx15Measure(row.name+" base",60,240);
                foreach(var one in tries){
                    int cut=one.IndexOf(':');
                    string label=one.Substring(0,cut);
                    var undo=new List<(string,float)>();
                    foreach(var pair in one.Substring(cut+1).Split(new[]{';'},StringSplitOptions.RemoveEmptyEntries)){
                        var kv=pair.Split('=');
                        undo.Add((kv[0],Gfx15Key(kv[0],float.Parse(kv[1],CultureInfo.InvariantCulture))));
                    }
                    yield return Gfx15Measure(row.name+" "+label,90,240);
                    if(Valley.Has("-gfxTryShots"))yield return Gfx15Picture(row.name+"-"+label);
                    for(int i=undo.Count-1;i>=0;i--)Gfx15Key(undo[i].Item1,undo[i].Item2);
                }
            }
            if(Valley.Has("-gfxMenu")){
                page=3;for(int i=0;i<30;i++)yield return null;yield return Gfx15Picture("menu_pause");
                page=Gfx15Page;for(int i=0;i<150;i++)yield return null;yield return Gfx15Picture("menu_graphics");
                page=0;
                // What the menu saves comes back the same (under a name of its own, the player's options are not touched).
                const string check="amherst.gfx15.check";
                var mine=gfx15.Copy();mine.preset=4;mine.gi=2;mine.fov=6;mine.sharp=.7f;mine.limit=120;mine.upscaler="unity.stp";
                PlayerPrefs.SetString(check,JsonUtility.ToJson(mine));
                string back=JsonUtility.ToJson(JsonUtility.FromJson<Gfx15Options>(PlayerPrefs.GetString(check)));
                Debug.Log("AMHERST gfx save check "+(back==JsonUtility.ToJson(mine)?"passed ":"FAILED ")+back);
                PlayerPrefs.DeleteKey(check);
            }
            ReleaseCamera();
            Debug.Log("AMHERST gfx bench passed");
        }
        IEnumerator Gfx15Picture(string name){
            yield return new WaitForEndOfFrame();
            var image=CaptureView();
            File.WriteAllBytes(Path.Combine(TestFolder,name+".png"),image.EncodeToPNG());
            Destroy(image);
        }
        void Gfx15Clear(){gfx15Frame.Clear();gfx15Cpu.Clear();gfx15Gpu.Clear();gfx15Thread.Clear();}
        void Gfx15Sample(){
            gfx15Frame.Add(Time.unscaledDeltaTime*1000);
            FrameTimingManager.CaptureFrameTimings();
            if(FrameTimingManager.GetLatestTimings(1,gfx15Timing)==0)return;
            gfx15Cpu.Add((float)(gfx15Timing[0].cpuMainThreadFrameTime-gfx15Timing[0].cpuMainThreadPresentWaitTime));
            gfx15Thread.Add((float)gfx15Timing[0].cpuRenderThreadFrameTime);
            if(gfx15Timing[0].gpuFrameTime>0)gfx15Gpu.Add((float)gfx15Timing[0].gpuFrameTime);
        }
        static float Gfx15At(List<float> values,float share){
            if(values.Count==0)return 0;
            values.Sort();
            return values[Mathf.Clamp((int)(values.Count*share),0,values.Count-1)];
        }
        IEnumerator Gfx15Measure(string label,int warm,int count){
            for(int i=0;i<warm;i++){yield return null;if(page!=0)page=0;}
            Gfx15Clear();Load13.Clear();Load13.On=true;
            for(int i=0;i<count;i++){yield return null;Gfx15Sample();}
            Load13.On=false;
            var parts=new List<string>();
            for(int k=Load13.Stream;k<Load13.Count;k++)if(Load13.Ms[k]/count>.04)parts.Add(FormattableString.Invariant($"{Load13.Names[k]} {Load13.Ms[k]/count:F2}"));
            if(Valley.Has("-gfxParts"))Debug.Log("AMHERST gfx parts "+label+": "+string.Join(", ",parts));
            Debug.Log(FormattableString.Invariant($"AMHERST gfx {label}: frame {Gfx15At(gfx15Frame,.5f):F2} p95 {Gfx15At(gfx15Frame,.95f):F2} | gpu {Gfx15At(gfx15Gpu,.5f):F2} p95 {Gfx15At(gfx15Gpu,.95f):F2} | main {Gfx15At(gfx15Cpu,.5f):F2} render {Gfx15At(gfx15Thread,.5f):F2} | {(gfx15On?Gfx15Running():"old picture")}"));
        }
        IEnumerator Gfx15Drive(){
            Directory.CreateDirectory(TestFolder);
            mute=true;Gfx15Uncap();Gfx15Target();
            float.TryParse(Gfx15Word("-gfxDrive"),NumberStyles.Float,CultureInfo.InvariantCulture,out float seconds);
            if(seconds<=0)seconds=60;
            float.TryParse(Gfx15Word("-gfxHour")??"16.5",NumberStyles.Float,CultureInfo.InvariantCulture,out float hour);
            Valley.RequestHour(hour,true);Valley.RequestWeather(0,true);
            // From the south end of downtown north towards the pond.
            // -gfxFrom x,z,stop: another start and goal.
            var line=(Gfx15Word("-gfxFrom")??"-385,1700,1").Split(',');int goal=int.Parse(line[2]);
            var start=data.Snap(new Vector2(float.Parse(line[0],CultureInfo.InvariantCulture),float.Parse(line[1],CultureInfo.InvariantCulture)));
            Place(start,WorldData.Heading(new Vector2(0,-1)));
            yield return Settle(90);
            page=0;Navigate(goal);GuidedRide();
            Debug.Log($"AMHERST gfx drive {seconds:F0} s, {lens.pixelWidth}x{lens.pixelHeight}, riding {cruise}");
            for(int i=0;i<120;i++)yield return null;
            Gfx15Clear();
            double from=Time.realtimeSinceStartupAsDouble,gone=0;int over=0,over16=0,swept=GC.CollectionCount(0);float worst=0,metres=0;var was=player;
            var bad=new List<string>();int picture=0;
            while(gone<seconds){
                yield return null;Gfx15Sample();
                gone=Time.realtimeSinceStartupAsDouble-from;
                float ms=Time.unscaledDeltaTime*1000;
                metres+=Vector2.Distance(was,player);was=player;
                if(ms>16.7f)over16++;
                if(ms>25){
                    over++;
                    if(bad.Count<20)bad.Add(FormattableString.Invariant($"{gone:F1}s {ms:F0}ms at {player.x:F0},{player.y:F0} collections {GC.CollectionCount(0)-swept}"));
                }
                worst=Mathf.Max(worst,ms);
                if(Valley.Has("-gfxDriveShots")&&gone>picture*10+5){picture++;yield return Gfx15Picture("ride"+picture);yield return null;}
                if(!cruise&&page==0){Navigate(goal);GuidedRide();}
            }
            float mean=0;foreach(float v in gfx15Frame)mean+=v;mean/=gfx15Frame.Count;
            Debug.Log(FormattableString.Invariant($"AMHERST gfx drive result: {gfx15Frame.Count} frames, {metres:F0} m, {1000/mean:F1} fps, frame {Gfx15At(gfx15Frame,.5f):F2} p95 {Gfx15At(gfx15Frame,.95f):F2} p99 {Gfx15At(gfx15Frame,.99f):F2} worst {worst:F1} | gpu {Gfx15At(gfx15Gpu,.5f):F2} p95 {Gfx15At(gfx15Gpu,.95f):F2} | main {Gfx15At(gfx15Cpu,.5f):F2} render {Gfx15At(gfx15Thread,.5f):F2} | over 16.7 ms {over16}, over 25 ms {over}"));
            foreach(string way in bad)Debug.Log("AMHERST gfx hitch "+way);
        }

        // Changes one thing by name and returns what it was. Used by the bench and by -gfxTune.
        float Gfx15Key(string key,float v){
            float old;
            int Turn(ref int part,int to){int was=part;part=to;Gfx15Apply();return was;}
            switch(key){
                case "mode":return Turn(ref gfx15.mode,Mathf.Clamp((int)v,0,5));
                case "gi":return Turn(ref gfx15.gi,Mathf.Clamp((int)v,0,2));
                case "reflect":return Turn(ref gfx15.reflect,Mathf.Clamp((int)v,0,2));
                case "shadows":return Turn(ref gfx15.shadow,Mathf.Clamp((int)v,0,3));
                case "plants":return Turn(ref gfx15.plants,Mathf.Clamp((int)v,0,2));
                case "sharp":old=gfx15.sharp;gfx15.sharp=Mathf.Clamp01(v);Gfx15Apply();return old;
                case "fov":old=gfx15.fov;gfx15.fov=v;return old;
                case "up":{                        // number in the list of upscalers this computer has
                    old=Gfx15Index();
                    if(v>=0&&v<gfx15Upscalers.Count)gfx15.upscaler=gfx15Upscalers[(int)v].id;
                    Gfx15Apply();return old;}
                case "gfx":{                       // a whole preset; undone by the preset number only
                    old=gfx15.preset;if(v>=0&&v<4)Gfx15Preset(gfx15,(int)v);Gfx15Apply();return old;}
                case "sync":return Turn(ref gfx15.sync,Mathf.Clamp((int)v,0,2));
                case "limit":return Turn(ref gfx15.limit,(int)v);
                case "photo":old=cleanFrame?1:0;cleanFrame=v>.5f;return old;
                case "look":old=gfx15Look?1:0;gfx15Look=v>.5f;Gfx15Apply();return old;
                case "bloom":{
                    var profile=GetComponent<Volume>().profile;
                    if(!profile.TryGet<Bloom>(out var bloom))return 0;
                    old=bloom.active?1:0;
                    bloom.active=gfx15BloomOn=v>.5f;
                    if(gfx15Bloom)gfx15Bloom.active=gfx15Look&&gfx15BloomOn;
                    return old;}
                case "shadow":old=sun.shadows==LightShadows.None?0:1;sun.shadows=v>.5f?LightShadows.Soft:LightShadows.None;return old;
                case "trees":old=town.testHideTrees?0:1;town.testHideTrees=v<.5f;return old;
                case "distance":old=town.testHideDistance?0:1;town.testHideDistance=v<.5f;return old;
                case "aa":
                case "taa":return Turn(ref gfx15.aa,Mathf.Clamp((int)v,0,Gfx15AA.Length-1));
                case "quality":old=Valley.Quality;Valley.Quality=v;return old;
            }
            // Any number of the look: @name.
            if(key.StartsWith("@",StringComparison.Ordinal)){old=G15.Set(key.Substring(1),v);Gfx15Apply();return old;}
            Debug.LogWarning("AMHERST gfx: no key "+key);
            return v;
        }
    }
}
