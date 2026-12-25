using System;

namespace Amherst.TownSound
{
    // Small parts shared by all voices. Its own namespace, so nothing clashes with the game's Dsp, Noise and Svf.
    public static class Dsp
    {
        public const int Rate=48000,Block=64;
        static readonly float[] sine=Sines();
        static float[] Sines(){var t=new float[2050];for(int i=0;i<t.Length;i++)t[i]=(float)Math.Sin(2*Math.PI*i/2048);return t;}
        // Sine of a phase in turns, 0 or more.
        public static float Sin(float turns){float x=(turns-(int)turns)*2048;int i=(int)x;return sine[i]+(sine[i+1]-sine[i])*(x-i);}
        public static float Db(float db)=>MathF.Exp(db*.11512925f);
        public static float ToDb(float gain)=>8.685889f*MathF.Log(MathF.Max(gain,1e-9f));
        public static float Coef(float hz)=>1-MathF.Exp(-6.2831853f*MathF.Min(hz,22000)/Rate);
        public static float Ease(float seconds,float dt)=>1-MathF.Exp(-dt/seconds);
        public static float Sat(float x)=>x<0?0:x>1?1:x;
        public static float Clamp(float x,float a,float b)=>x<a?a:x>b?b:x;
        public static float Lerp(float a,float b,float t)=>a+(b-a)*t;
        public static float Smooth(float x,float a,float b){x=Sat((x-a)/(b-a));return x*x*(3-2*x);}
        // 1 between the hours, soft for half an hour on each side; to may be past 24.
        public static float Hours(float hour,float from,float to){
            float h=hour<from-.5f?hour+24:hour;
            return Smooth(h,from-.5f,from+.5f)*(1-Smooth(h,to-.5f,to+.5f));
        }
        public static void Pan(float pan,out float left,out float right){
            float a=(Clamp(pan,-1,1)+1)*.125f;left=Sin(a+.25f);right=Sin(a);
        }
    }

    public struct Rng
    {
        uint s;
        public Rng(int seed){s=(uint)seed*2654435761u+97u;s|=1;for(int i=0;i<4;i++)Next();}
        uint Next(){s^=s<<13;s^=s>>17;s^=s<<5;return s;}
        public float White()=>(int)Next()*(1f/2147483648f);
        public float Unit()=>(Next()>>8)*(1f/16777216f);
        public float Range(float a,float b)=>a+(b-a)*Unit();
        // Seconds until the next event of a random stream with this many a second.
        public float Wait(float perSecond)=>perSecond<=1e-6f?1e6f:-MathF.Log(1-Unit()*.9999f)/perSecond;
        public float Normal()=>(Unit()+Unit()+Unit()+Unit()-2)*1.732f;
    }

    // Two-pole filter that stays in tune while its pitch moves.
    public struct Svf
    {
        float a1,a2,a3,k,c1,c2;
        public void Set(float hz,float q){
            float g=MathF.Tan(MathF.PI*MathF.Min(hz,21000)/Dsp.Rate);k=1/q;a1=1/(1+g*(g+k));a2=g*a1;a3=g*a2;
        }
        public float Band(float x){Step(x,out float v1,out _);return k*v1;}
        public float Low(float x){Step(x,out _,out float v2);return v2;}
        public float High(float x){Step(x,out float v1,out float v2);return x-k*v1-v2;}
        void Step(float x,out float v1,out float v2){
            float v3=x-c2;v1=a1*c1+a2*v3;v2=c2+a2*c1+a3*v3;c1=2*v1-c1+1e-20f;c2=2*v2-c2+1e-20f;
        }
    }
}
