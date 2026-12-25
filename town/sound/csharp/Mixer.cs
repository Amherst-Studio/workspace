using System;
using System.Threading;

namespace Amherst.TownSound
{
    // The audio thread: 29 sample voices, three live voices (engine, road, and the reverb's own work), never more than 32.
    // The game thread writes targets into Slot; the audio thread glides to them. No memory is taken and no lock is held.
    public sealed class Mixer
    {
        public const int Slots=29,Voices=32,Buses=4;      // buses as in the game's MixBus: engine, tyre, ambience, ui
        public struct Slot{
            // written by the game thread
            public Sound sound;public int variant;public bool wide;public float left,right,hz,rate,send;public int start,stop;public bool taken;
            // owned by the audio thread
            internal int started;public volatile int ended;
            internal short[] pcm;internal int from,length;internal double at,at2;internal float gl,gr,gs,cut,low,low2,rlow,rlow2,step,fade,fadeTo;internal bool playing,loop,two;internal int bus,stopped;
        }
        public readonly Slot[] slots=new Slot[Slots];
        public readonly EngineVoice Engine=new EngineVoice(11);public readonly RoadVoice Road=new RoadVoice();public readonly Reverb Reverb=new Reverb();
        public float EngineSend=.1f,RoadSend=.05f;        // how much of the player's own vehicle the place answers
        public volatile int Active;                        // sample voices sounding in the last block
        readonly float[] send=new float[Dsp.Block],scratchL=new float[Dsp.Block],scratchR=new float[Dsp.Block];

        // Game thread.
        public void Play(int i,Sound s,int variant,bool wide,float left,float right,float hz,float rate,float send){
            ref var v=ref slots[i];
            v.sound=s;v.variant=variant;v.wide=wide;v.left=left;v.right=right;v.hz=hz;v.rate=rate;v.send=send;v.taken=true;
            Volatile.Write(ref v.start,v.start+1);
        }
        public void Stop(int i)=>Volatile.Write(ref slots[i].stop,slots[i].start);
        // True once a voice has come to its end and its slot may be used again.
        public bool Free(int i){
            ref var v=ref slots[i];
            if(v.taken&&v.ended==v.start)v.taken=false;
            return !v.taken;
        }

        // Audio thread. bus: 8 buffers, left and right of each bus; n at most Dsp.Block. Adds to what is there.
        public void Render(float[][] bus,int n){
            Array.Clear(send,0,n);
            Array.Clear(scratchL,0,n);Array.Clear(scratchR,0,n);
            Engine.Render(scratchL,scratchR,n);
            float es=EngineSend*.5f,rs=RoadSend*.5f;
            float[] l=bus[0],r=bus[1];
            for(int i=0;i<n;i++){l[i]+=scratchL[i];r[i]+=scratchR[i];send[i]+=(scratchL[i]+scratchR[i])*es;}
            Array.Clear(scratchL,0,n);Array.Clear(scratchR,0,n);
            Road.Render(scratchL,scratchR,n);
            l=bus[2];r=bus[3];
            for(int i=0;i<n;i++){l[i]+=scratchL[i];r[i]+=scratchR[i];send[i]+=(scratchL[i]+scratchR[i])*rs;}
            int active=0;
            for(int i=0;i<Slots;i++)if(One(ref slots[i],bus,n))active++;
            Active=active;
            Reverb.Render(send,bus[4],bus[5],n);
        }
        readonly float[] tone=new float[Dsp.Block];
        // Reads n samples at this rate into tone; fewer if a single sound ends.
        int Fill(ReadOnlySpan<short> p,ref double from,float step,bool loop,ref bool done,int n){
            double at=from;int length=p.Length;var o=new Span<float>(tone,0,n);
            if(at+n*(double)step+2<length){for(int i=0;i<o.Length;i++){int j=(int)at;float f=(float)(at-j),x=p[j];o[i]=x+(p[j+1]-x)*f;at+=step;}from=at;return n;}
            for(int i=0;i<o.Length;i++){
                int j=(int)at,k=j+1;if(k>=length){if(!loop){done=true;from=at;return i;}k-=length;}
                float x=p[j];o[i]=x+(p[k]-x)*(float)(at-j);at+=step;if(at>=length&&loop)at-=length;
            }
            from=at;return n;
        }
        void Dull(int n,float a,bool open,ref float low,ref float low2){
            if(open||n==0){if(n>0)low=low2=tone[n-1];return;}
            float x=low,y=low2;var o=new Span<float>(tone,0,n);
            for(int i=0;i<o.Length;i++){x+=(o[i]-x)*a;y+=(x-y)*a;o[i]=y;}
            low=x+1e-20f;low2=y+1e-20f;
        }
        bool One(ref Slot v,float[][] bus,int n){
            int start=Volatile.Read(ref v.start);
            if(start!=v.started){
                v.started=start;var s=v.sound;
                v.pcm=s.Pcm;v.from=s.Start[v.variant];v.length=s.Length[v.variant];v.loop=s.Loop;v.two=v.wide&&s.Loop;v.bus=s.Bus;
                // A bed begins somewhere in the middle and is read at two places: two ears, one mono file.
                v.at=s.Loop?(double)((uint)start*7919u%(uint)v.length):0;v.at2=(v.at+v.length*.47)%v.length;
                v.gl=v.left;v.gr=v.right;v.gs=v.send;v.step=v.rate;v.cut=Dsp.Coef(v.hz);v.low=v.low2=v.rlow=v.rlow2=0;
                v.fade=s.Loop?0:1;v.fadeTo=1;v.playing=true;v.stopped=0;
            }
            if(!v.playing)return false;
            float block=(float)n/Dsp.Rate;
            if(Volatile.Read(ref v.stop)==v.started)v.fadeTo=0;
            float fade0=v.fade;
            v.fade=v.fadeTo>v.fade?MathF.Min(1,v.fade+block/.25f):v.fadeTo<v.fade?MathF.Max(0,v.fade-block/(v.loop?.25f:.03f)):v.fade;
            float k=Dsp.Ease(v.loop?.08f:.03f,block),inv=1f/n;
            float gl0=v.gl*fade0,gr0=v.gr*fade0,gs0=v.gs*fade0;
            v.gl+=(v.left-v.gl)*k;v.gr+=(v.right-v.gr)*k;v.gs+=(v.send-v.gs)*k;v.step+=(v.rate-v.step)*k;v.cut+=(Dsp.Coef(v.hz)-v.cut)*k;
            float dl=(v.gl*v.fade-gl0)*inv,dr=(v.gr*v.fade-gr0)*inv,ds=(v.gs*v.fade-gs0)*inv;
            // Spans of exactly the right length: the compiler then leaves the range checks out.
            var l=new Span<float>(bus[v.bus*2],0,n);var r=new Span<float>(bus[v.bus*2+1],0,n);var to=new Span<float>(send,0,n);var p=new ReadOnlySpan<short>(v.pcm,v.from,v.length);
            const float unit=1f/32767f;
            float a=v.cut;int length=p.Length;float step=v.step;bool done=false,open=v.hz>=17000&&a>.85f;
            int m=Fill(p,ref v.at,step,v.loop,ref done,n);
            Dull(m,a,open,ref v.low,ref v.low2);
            for(int i=0;i<m;i++){float x=tone[i]*unit;gl0+=dl;gs0+=ds;l[i]+=x*gl0;to[i]+=x*gs0;}
            if(v.two){
                // the other ear hears the same bed elsewhere, a touch slower, so the two never line up again
                Fill(p,ref v.at2,step*.983f,true,ref done,n);Dull(n,a,open,ref v.rlow,ref v.rlow2);
            }
            for(int i=0;i<m;i++){gr0+=dr;r[i]+=tone[i]*unit*gr0;}
            if(done||v.fade<=0&&v.fadeTo==0){v.playing=false;v.ended=v.started;}
            return true;
        }
    }

    // For tests and for a game without its own master: sums the buses, takes out DC, keeps peaks under -1 dB.
    public sealed class Master
    {
        public float Gain=1;
        float inL,inR,outL,outR,hold;
        readonly float[] waitL=new float[Look],waitR=new float[Look];int at;
        const int Look=96;                                  // 2 ms ahead, so a bang is turned down before it comes out
        public float Least=1;
        public void Render(float[][] bus,float[] left,float[] right,int n){
            const float limit=.82f;
            for(int i=0;i<n;i++){
                float l=(bus[0][i]+bus[2][i]+bus[4][i]+bus[6][i])*Gain,r=(bus[1][i]+bus[3][i]+bus[5][i]+bus[7][i])*Gain;
                float a=l-inL+.9985f*outL,b=r-inR+.9985f*outR;inL=l;inR=r;outL=a+1e-20f;outR=b+1e-20f;
                float peak=MathF.Max(MathF.Abs(a),MathF.Abs(b)),need=peak>limit?limit/peak:1;
                hold=need<Least?Look:hold-1;
                if(need<Least)aim=need;else if(hold<=0)aim=1;
                Least+=(aim-Least)*(aim<Least?.07f:.0002f);
                float x=waitL[at]*Least,y=waitR[at]*Least;waitL[at]=a;waitR[at]=b;at=(at+1)%Look;
                left[i]=Soft(x);right[i]=Soft(y);
            }
        }
        float aim=1;
        static float Soft(float x){float a=MathF.Abs(x);if(a<=.76f)return x;float o=(a-.76f)/.1f;a=.76f+.1f*(o/(1+o));return x<0?-a:a;}
    }
}
