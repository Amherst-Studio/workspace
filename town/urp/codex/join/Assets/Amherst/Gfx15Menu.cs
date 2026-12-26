using System;
using UnityEngine;

// The Graphics page of the pause menu.
namespace Amherst
{
    public sealed partial class Homecoming
    {
        const int Gfx15Page=Valley.PagePlay;
        static readonly int[] Gfx15Limits={0,30,60,75,90,100,120,144,165,240};
        float gfx15Fps,gfx15Ms,gfx15Clock;int gfx15Count;string gfx15Live="";

        partial void PlayPause(Rect panel){
            if(gfx15On&&Button("GRAPHICS",new Rect(panel.x+292,panel.y+38,176,40)))page=Gfx15Page;
        }
        void Gfx15Measured(){
            if(Event.current.type!=EventType.Repaint)return;
            FrameTimingManager.CaptureFrameTimings();
            if(FrameTimingManager.GetLatestTimings(1,gfx15Timing)>0&&gfx15Timing[0].gpuFrameTime>0)gfx15Ms=Mathf.Lerp(gfx15Ms,(float)gfx15Timing[0].gpuFrameTime,gfx15Ms>0?.1f:1);
            gfx15Clock+=Time.unscaledDeltaTime;gfx15Count++;
            if(gfx15Clock<.5f)return;
            gfx15Fps=gfx15Count/gfx15Clock;gfx15Clock=0;gfx15Count=0;
            gfx15Live=FormattableString.Invariant($"{gfx15Fps:F0} real frames per second    /    GPU {(gfx15Ms>0?gfx15Ms.ToString("F1")+" ms":"not reported")}    /    {Gfx15Running()}");
        }
        // One line: name, value and two arrows. Returns -1, 0 or +1.
        int Gfx15Row(ref float y,float left,string name,string value,bool fixedValue=false){
            Fill(left+42,y,705,1,new Color(.4f,.5f,.6f,.27f));
            Text(name,left+45,y,300,31,17,fixedValue?Muted:Milk);
            int step=0;
            if(fixedValue)Center(value,left+430,y,270,31,16,Muted);
            else{
                if(Button("‹",new Rect(left+392,y+3,34,26)))step=-1;
                Center(value,left+430,y,270,31,17,Mint,bold);
                if(Button("›",new Rect(left+704,y+3,34,26)))step=1;
            }
            y+=32;
            return step;
        }
        partial void PlayPage(int which){
            if(which!=Gfx15Page||!gfx15On){page=0;return;}
            Gfx15Measured();
            Fill(0,0,W,H,Glass);
            float left=(W-788)/2,top=(H-624)/2;
            Fill(left,top,788,624,Ink);
            Text("Graphics",left+42,top+4,440,84,56,Gold,script);
            Right("ESC TO RESUME",left+354,top+34,393,37,17,Muted,bold);
            float y=top+92;
            var o=gfx15;bool own=false,changed=false;
            int Turn(int value,int step,int count)=>(value+step+count)%count;
            void Own(ref int value,int step,int count){if(step==0)return;value=Mathf.Clamp(value+step,0,count-1);own=changed=true;}

            int s=Gfx15Row(ref y,left,"Preset",Gfx15Presets[o.preset]);
            if(s!=0){Gfx15Preset(o,o.preset>3?(s>0?0:3):Turn(o.preset,s,4));changed=true;}
            int at=Gfx15Index();
            s=Gfx15Row(ref y,left,"Upscaler",Gfx15UpscalerName());
            if(s!=0){o.upscaler=gfx15Upscalers[Turn(at,s,gfx15Upscalers.Count)].id;changed=true;}
            Own(ref o.mode,Gfx15Row(ref y,left,"Upscaler mode",Gfx15Modes[o.mode]),6);
            if(o.mode>0&&Gfx15UpscalerId()=="unity.stp")Gfx15Row(ref y,left,"Anti-aliasing","Set by STP",true);
            else Own(ref o.aa,Gfx15Row(ref y,left,"Anti-aliasing",Gfx15AA[o.aa]),Gfx15AA.Length);
            Own(ref o.gi,Gfx15Row(ref y,left,"Global illumination",new[]{"Off","On","High"}[o.gi]),3);
            Own(ref o.reflect,Gfx15Row(ref y,left,"Reflections",new[]{"Off","On","High"}[o.reflect]),3);
            Own(ref o.shadow,Gfx15Row(ref y,left,"Shadows",new[]{"Low","Medium","High","Ultra"}[o.shadow]),4);
            Own(ref o.plants,Gfx15Row(ref y,left,"Vegetation density",new[]{"Low","Medium","High"}[o.plants]),3);
            if(o.mode==0||Gfx15UpscalerId()!="amd.fsr1")Gfx15Row(ref y,left,"Sharpness","FSR 1 only",true);
            else if((s=Gfx15Row(ref y,left,"Sharpness",Mathf.RoundToInt(o.sharp*100)+" %"))!=0){o.sharp=Mathf.Clamp01(Mathf.Round(o.sharp*20+s)/20);changed=true;}
            s=Gfx15Row(ref y,left,"V-Sync",new[]{"Off","On, even pace","On, every refresh"}[o.sync]);
            if(s!=0){o.sync=Turn(o.sync,s,3);changed=true;}
            if(o.sync!=0)Gfx15Row(ref y,left,"Frame limit","Set by V-Sync",true);
            else if((s=Gfx15Row(ref y,left,"Frame limit",o.limit==0?"None":o.limit+" per second"))!=0){
                o.limit=Gfx15Limits[Turn(Mathf.Max(0,Array.IndexOf(Gfx15Limits,o.limit)),s,Gfx15Limits.Length)];changed=true;}
            s=Gfx15Row(ref y,left,"Field of view",o.fov==0?"Standard":(o.fov>0?"+":"−")+Mathf.Abs(o.fov)+"°");
            if(s!=0){o.fov=Mathf.Clamp(o.fov+s*2,-10,20);changed=true;}
            Fill(left+42,y,705,1,new Color(.4f,.5f,.6f,.27f));
            Center(gfx15Live,left+18,y+6,752,26,15,Gold,bold);
            if(Button("BACK",new Rect(left+44,top+568,209,42),true))page=3;
            if(Button("BEST FOR THIS COMPUTER",new Rect(left+270,top+568,287,42))){Gfx15Preset(o,Gfx15Guess());o.upscaler="";changed=true;}
            if(own)o.preset=4;
            if(changed){Gfx15Apply();Gfx15Store();}
        }
    }
}
