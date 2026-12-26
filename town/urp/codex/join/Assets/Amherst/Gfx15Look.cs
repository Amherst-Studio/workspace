using System;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Light and colour on top of the day cycle, the native grade, as the last word of every frame. It only reads what they
// wrote and changes the result, so all of it can be switched off (key "look") and the old picture is back.
//   clearer air in sunlight, blue shade against a warm sun,
//   dusk that keeps its blue, and nights lit by lamps and windows instead of a green moon.
namespace Amherst
{
    public sealed partial class Homecoming
    {
        bool gfx15Look=true,gfx15BloomOn=true;
        Light[] gfx15Lamps;
        float gfx15Candela,gfx15Pool,gfx15Glow,gfx15Window;

        void Gfx15LookStart(){
            var root=GameObject.Find("Night lamp pool");
            gfx15Lamps=root?root.GetComponentsInChildren<Light>(true):new Light[0];
            var rig=town?town.nightRig:null;
            if(rig!=null){gfx15Candela=rig.candela;gfx15Pool=rig.poolGain;gfx15Glow=rig.glowGain;gfx15Window=rig.windowGain;}
        }
        void Gfx15LookApply(){
            bool on=gfx15Look;
            gfx15Grade.active=gfx15Shade.active=gfx15Focus.active=on;
            gfx15Bloom.active=on&&gfx15BloomOn;
            var rig=town?town.nightRig:null;
            if(rig!=null){
                rig.candela=gfx15Candela*(on?G15.Get("lamp",1.3f):1);
                rig.more=on&&gfx15.preset>0?gfx15.shadow>2?16:8:0;
                rig.poolGain=gfx15Pool*(on?G15.Get("pool",2):1);
                rig.glowGain=gfx15Glow*(on?G15.Get("glow",1.8f):1);
                rig.windowGain=gfx15Window*(on?G15.Get("window",3):1);
            }
            foreach(var light in gfx15Lamps){
                light.color=on?new Color(1,G15.Get("lampG",.68f),G15.Get("lampB",.38f)):new Color(1,.76f,.49f);
            }
        }
        void Gfx15LookFrame(){
            if(!gfx15Look||!dayReady||!On(Valley.Sys.Light))return;
            float el=sunElevation,low=1-Ramp(8,24,el),dark=Ramp(2,-8,el),day=1-dark;
            float grey=Mathf.Clamp01(1-skyMix.x),mist=skyMix.w,sunny=day*(1-grey);
            float gold=low*sunny;                                   // the sun is up, warm and slanting

            // DayStep resets the exponential fog, directional light, fill and white balance each frame.
            float clear=sunny*(1-mist);
            float far=Mathf.Lerp(G15.Get("air",1.35f),G15.Get("airGold",1.2f),low);
            Valley.FogDensity/=Mathf.Max(.01f,Mathf.Lerp(1,far,clear)*Mathf.Lerp(1,G15.Get("airNight",.9f),dark*(1-mist)));
            Valley.FogColor=Color.Lerp(Valley.FogColor,new Color(.80f,.92f,1.10f)*G15.Get("airTint",.92f),clear*(1-low));
            RenderSettings.fogDensity=Valley.FogDensity;
            RenderSettings.fogColor=Valley.FogColor.gamma;

            // Sun against sky: more of the one, less and bluer of the other.
            sun.intensity*=Mathf.Lerp(1,Mathf.Lerp(G15.Get("sun",1.3f),G15.Get("sunGold",.7f),low),sunny)*Mathf.Lerp(1,G15.Get("moon",.15f),dark);
            float fill=Mathf.Lerp(1,Mathf.Lerp(G15.Get("fill",.82f),G15.Get("fillGold",.72f),low),sunny)*Mathf.Lerp(1,G15.Get("fillNight",.55f),dark);
            bounceLight.intensity.Override(bounceLight.intensity.value*fill);
            // Increasing fixed exposure EV darkens the photograph. Post exposure has the opposite sign.
            gfx15Grade.postExposure.Override(-(sunny*Mathf.Lerp(G15.Get("ev",.18f),G15.Get("evGold",.4f)*Ramp(3,14,el)+G15.Get("evSet",-.3f)*(1-Ramp(-1,7,el)),low)+dark*G15.Get("evNight",-.9f)+day*grey*G15.Get("evGrey",0)));

            whiteBalance.temperature.Override(Mathf.Lerp(whiteBalance.temperature.value,G15.Get("duskWarm",-4),gold));
            whiteBalance.tint.Override(Mathf.Lerp(whiteBalance.tint.value,G15.Get("tintNight",26),dark));
            gfx15Shade.shadows.Override(Vector4.Lerp(shade.shadows.value,new Vector4(.93f,.98f,1.10f,G15.Get("liftGold",0)),gold*G15.Get("duskShade",1)));
            gfx15Shade.highlights.Override(Vector4.Lerp(new Vector4(1,1,1,0),new Vector4(1.05f,1,.93f,0),gold));
            gfx15Grade.saturation.Override(grading.saturation.value+G15.Get("sat",-7)*sunny+G15.Get("satNight",-12)*dark);
            gfx15Grade.contrast.Override(G15.Get("con",4)*day*(1-mist)*(1-.5f*grey)+G15.Get("conNight",8)*dark);
            gfx15Bloom.intensity.Override(Mathf.Lerp(Mathf.Lerp(G15.Get("bloom",.16f),G15.Get("bloomGold",.24f),low),G15.Get("bloomNight",.42f),dark));
            gfx15Bloom.scatter.Override(Mathf.Lerp(.66f,.74f,dark));
            // A soft background, only in postcards.
            bool photo=cleanFrame&&gfx15.preset!=0;
            gfx15Focus.mode.Override(photo?DepthOfFieldMode.Gaussian:DepthOfFieldMode.Off);
            if(photo){
                float near=walking?3.2f:7;
                gfx15Focus.gaussianStart.Override(near*12);
                gfx15Focus.gaussianEnd.Override(near*170);
            }
        }
    }
}
