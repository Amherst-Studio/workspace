using System;

namespace Amherst.TownSound
{
    // What an engine is made of. Angles are parts of one full cycle (two turns of the crank).
    public sealed class EngineKind
    {
        public string Name;public float[] Fire;public int[] Pipe;       // when each cylinder fires, and into which exhaust
        public float PipeLength=3.2f,Muffle=700,Echo=.45f,Body=120;     // metres; Hz at rest; reflection; Hz of the boom
        public float Rasp=.25f,Intake=.2f,Clatter=.1f,Knock,Whistle;    // shares of noise, induction, valve gear, diesel knock, turbo
        public float Uneven=.12f,Idle=-33,Full=-17,Rough=.012f;         // cylinder to cylinder; LUFS at 3 m standing and flat out
        static float[] Even(int n){var a=new float[n];for(int i=0;i<n;i++)a[i]=(float)i/n;return a;}
        public static readonly EngineKind
            Four=new EngineKind{Name="four",Fire=Even(4),Pipe=new[]{0,0,0,0},PipeLength=3.4f,Muffle=620,Body=135,Idle=-36,Full=-19},
            Hybrid=new EngineKind{Name="four",Fire=Even(4),Pipe=new[]{0,0,0,0},PipeLength=3.4f,Muffle=420,Body=120,Idle=-42,Full=-23,Rasp=.15f},
            Six=new EngineKind{Name="six",Fire=Even(6),Pipe=new[]{0,1,0,1,0,1},PipeLength=2.9f,Muffle=760,Body=115,Idle=-34,Full=-16.5f,Rasp=.3f,Uneven=.09f},
            // Crossplane V8: an even beat, but each bank gets its pulses at 90, 180, 270 degrees. That is the burble.
            Eight=new EngineKind{Name="eight",Fire=Even(8),Pipe=new[]{0,1,1,0,1,0,0,1},PipeLength=3.0f,Muffle=640,Body=95,Idle=-31,Full=-15,Rasp=.34f,Uneven=.16f,Echo=.5f},
            Diesel=new EngineKind{Name="diesel",Fire=Even(6),Pipe=new[]{0,0,0,0,0,0},PipeLength=4.5f,Muffle=480,Body=82,Idle=-28,Full=-16,Rasp=.25f,Clatter=.2f,Knock=.5f,Whistle=.08f,Uneven=.1f,Rough=.006f},
            // Parallel twin with a 270 degree crank: fires at 0 and 270, then waits 450.
            Twin=new EngineKind{Name="twin",Fire=new[]{0f,.375f},Pipe=new[]{0,0},PipeLength=1.5f,Muffle=1100,Body=150,Idle=-29,Full=-16.5f,Rasp=.4f,Intake=.3f,Clatter=.16f,Uneven=.14f,Rough=.02f},
            Single=new EngineKind{Name="single",Fire=new[]{0f},Pipe=new[]{0},PipeLength=1.0f,Muffle=1250,Body=210,Idle=-34,Full=-18,Rasp=.3f,Intake=.25f,Clatter=.22f,Uneven=.12f,Rough=.02f},
            // The boat's 6 hp four-stroke: one cylinder under a plastic hood, the exhaust goes out through the propeller under water. Low, hollow, hood and valve gear on top.
            Outboard=new EngineKind{Name="outboard",Fire=new[]{0f},Pipe=new[]{0},PipeLength=.75f,Muffle=430,Echo=.6f,Body=185,Idle=-37,Full=-20,Rasp=.09f,Intake=.24f,Clatter=.15f,Uneven=.16f,Rough=.025f};
        public static readonly EngineKind[] All={Four,Six,Eight,Diesel,Twin,Single,Outboard};
        // Names from town/vehicles/specs.json, and the two that are not in it yet.
        public static EngineKind For(string vehicle)=>vehicle switch{
            "hatchback"=>Four,"sedan"=>Four,"suv"=>Four,"taxi"=>Hybrid,"coupe"=>Six,"pickup"=>Six,"van"=>Six,"police"=>Six,
            "roadster"=>Eight,"ambulance"=>Eight,"bus"=>Diesel,"fire_engine"=>Diesel,"motorcycle"=>Twin,"scooter"=>Single,"boat"=>Outboard,_=>Four};
    }

    // Engine speed and load of somebody else's car, of which only speed and acceleration are known. One per vehicle; no memory taken.
    public struct Gears
    {
        static readonly float[] car={255,150,102,76,59,47},bus={330,205,140,100,78,64},bike={520,360,280,232,200,178};     // engine turns a minute for one metre a second
        float rpm;int gear;
        public void Step(EngineKind kind,float speed,float accel,float dt,out float turns,out float load){
            bool heavy=kind==EngineKind.Diesel,two=kind==EngineKind.Twin||kind==EngineKind.Single;if(gear<1)gear=1;
            var g=heavy?bus:two?bike:car;float idle=heavy?600:kind==EngineKind.Twin?1200:two?1700:760,up=(heavy?1500:two?4200:1900)+1100*Dsp.Sat(accel/2);
            if(speed*g[gear-1]>up&&gear<g.Length)gear++;else if(gear>1&&speed*g[gear-2]<up*.62f)gear--;
            float to=MathF.Max(idle,speed*g[gear-1]);rpm=rpm<1?to:rpm+(to-rpm)*Dsp.Ease(.12f,dt);
            turns=rpm;load=accel<-.3f?0:Dsp.Sat(.12f+.42f*MathF.Max(0,accel)+speed*speed*.0007f);
        }
    }

    // One running engine from engine speed and load. Every firing is one push into a pipe that echoes.
    public sealed class EngineVoice
    {
        const int Table=1024,Pipes=2,Delay=2048;
        static readonly float[] push=Push();
        // Targets, written by the game.
        public float Rpm=800,Load,Idle=800,Redline=6500,Inside,Gain=1;public bool On,Steady;   // Steady: no wander of the speed, for writing loops
        EngineKind kind;Rng noise;
        readonly float[] was=new float[8],power=new float[8],pipe=new float[Pipes*Delay],low=new float[Pipes],damp=new float[Pipes];
        int at;float phase,rpm,load,on,inside,gain,muff,muff2,mean=1e-2f,quick,level,hp,hpIn,heavy,knock,wander,whistle,cabin,cabin2;
        Svf boom,gear,suck,rattle;
        static float[] Push(){
            // fast rise as the valve opens, a fall, then the wave that sucks back
            var t=new float[Table+2];float sum=0;
            for(int i=0;i<Table;i++){float p=(float)i/Table;t[i]=(1-MathF.Exp(-p/.010f))*MathF.Exp(-p/.045f)-.30f*MathF.Exp(-(p-.19f)*(p-.19f)/.0042f);sum+=t[i];}
            for(int i=0;i<Table;i++)t[i]-=sum/Table;
            t[Table]=t[Table+1]=t[0];return t;
        }
        public EngineVoice(int seed){noise=new Rng(seed);Use(EngineKind.Four);}
        public EngineKind Kind=>kind;
        public void Use(EngineKind k){kind=k;for(int i=0;i<8;i++)power[i]=1;}
        public void Jump(){rpm=Rpm;load=Load;on=On?1:0;inside=Inside;gain=Gain;}
        // Adds n samples, at most one block.
        public void Render(float[] left,float[] right,int n){
            float dt=(float)n/Dsp.Rate;
            on+=((On?1:0)-on)*Dsp.Ease(On?.10f:.22f,dt);
            gain+=(Gain-gain)*Dsp.Ease(.05f,dt);
            if(on<.0005f||gain<1e-5f){level=0;return;}
            // An engine that is switched off runs down instead of fading.
            float want=On?MathF.Max(Rpm,Idle*.6f):0;
            rpm+=(want-rpm)*Dsp.Ease(On?.035f:.25f,dt);
            load+=(Load-load)*Dsp.Ease(.05f,dt);inside+=(Inside-inside)*Dsp.Ease(.12f,dt);
            wander+=(noise.White()-wander)*.02f;if(Steady)wander=0;
            float speed=Dsp.Sat((rpm-Idle)/MathF.Max(1,Redline-Idle)),resting=1-Dsp.Smooth(rpm,Idle*1.05f,Idle*1.9f);
            float turn=MathF.Max(20,rpm)*(1+wander*(kind.Rough*8*resting+.004f))/120f/Dsp.Rate;
            int cylinders=kind.Fire.Length;
            float push0=.22f+.78f*load,jitter=kind.Uneven*(.35f+1.3f*resting);
            float open=kind.Muffle*(1+1.9f*load+1.2f*speed),aMuff=Dsp.Coef(open),aWall=Dsp.Coef(1500+1800*load);
            float aHeavy=Dsp.Coef(170);
            boom.Set(kind.Body*(1+.25f*speed),1.6f);gear.Set(2300+1500*speed,.9f);suck.Set(330+rpm*.13f,1.1f);rattle.Set(1750,1.6f);
            int d0=(int)(kind.PipeLength*2/440f*Dsp.Rate),d1=(int)(d0*1.17f);      // hot gas: about 440 m/s
            float noisy=kind.Rasp*(.35f+.9f*load),induct=kind.Intake*load*load*(.3f+.7f*speed),mech=kind.Clatter*(.35f+.65f*speed)*(.4f+.6f*MathF.Max(load,resting));      // foot off: the exhaust pops, the valves do not drown it
            float knocks=kind.Knock*Dsp.Lerp(.12f+.88f*load,.6f,resting)*(1-.45f*speed);       // no fuel, no knock
            // Loudness aims at a curve, whatever the resonances do.
            float aim=Dsp.Db(kind.Idle+(kind.Full-kind.Idle)*Dsp.Sat(.52f*load*(.45f+.55f*speed)+.48f*MathF.Pow(speed,.75f)));
            // What load adds is known beforehand, so that a foot put down does not shout for one beat before the measure follows.
            float drive=push0*(1+.6f*load);
            float target=aim*on*gain/(drive*MathF.Sqrt(mean)),slope=(target-level)/n,power2=0;
            if(level==0)level=target*.2f;
            float whine=rpm*kind.Fire.Length*.62f/Dsp.Rate;
            float aCab=Dsp.Coef(Dsp.Lerp(17000,680,inside)),keep=Dsp.Lerp(1,.5f,inside);
            for(int i=0;i<n;i++){
                phase+=turn;if(phase>=1)phase-=1;
                float p0=0,p1=0,hits=0,valves=0;
                for(int c=0;c<cylinders;c++){
                    float p=phase-kind.Fire[c];if(p<0)p+=1;
                    if(p<was[c]){power[c]=1+jitter*noise.Normal();if(knocks>0)knock+=(.5f+noise.Unit())*power[c];}
                    was[c]=p;
                    float x=p*Table;int j=(int)x;float v=(push[j]+(push[j+1]-push[j])*(x-j))*power[c]*push0;
                    if(kind.Pipe[c]==0)p0+=v;else p1+=v;
                    hits+=v>0?v:0;
                    float w=p<.5f?p:p-.5f;if(w<.036f)valves+=w<.006f?w*83:(.036f-w)*16.7f;
                }
                float white=noise.White();
                float rush=white*noisy*(.12f+hits);
                // each pipe: the push runs to the end and comes back upside down and duller
                int i0=(at-d0)&(Delay-1),i1=((at-d1)&(Delay-1))+Delay;
                damp[0]+=(pipe[i0]-damp[0])*aWall;damp[1]+=(pipe[i1]-damp[1])*aWall;
                float a=p0+rush-kind.Echo*damp[0],b=p1+rush*.6f-kind.Echo*damp[1];
                pipe[at]=a;pipe[at+Delay]=b;at=(at+1)&(Delay-1);
                float sum=a+b;
                muff+=(sum-muff)*aMuff;muff2+=(muff-muff2)*aMuff;
                float s=muff2+.55f*boom.Band(muff)+.10f*load*sum;
                knock*=.988f;
                float side=noise.White();
                s+=suck.Band(side)*induct*(.25f+1.4f*hits)*3f+gear.Band(side*(.12f+valves))*mech*1.6f;
                if(knocks>0)s+=rattle.Band(side*knock)*knocks*1.5f;
                if(kind.Whistle>0){whistle+=whine;if(whistle>=64)whistle-=64;s+=Dsp.Sin(whistle)*kind.Whistle*speed*load*.5f;}
                // nothing below 35 Hz, and loudness judged on what an ear counts
                float o=s-hpIn+.9954f*hp;hpIn=s;hp=o;
                heavy+=(o-heavy)*aHeavy;float k=o-.72f*heavy;power2+=k*k;
                level+=slope;
                float y=o*level;
                cabin+=(y-cabin)*aCab;cabin2+=(cabin-cabin2)*aCab;y=(cabin2+inside*.7f*heavy*level)*keep;
                left[i]+=y;right[i]+=y;
            }
            power2/=n*drive*drive;mean+=(power2-mean)*Dsp.Ease(.25f,dt);quick+=(power2-quick)*Dsp.Ease(.04f,dt);if(mean<.4f*quick)mean=.4f*quick;
            if(mean<1e-6f)mean=1e-6f;
        }
    }
}
