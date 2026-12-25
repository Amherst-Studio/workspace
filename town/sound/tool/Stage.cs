using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Text;
using Amherst.TownSound;

// Which cells of the town are buildings, from town/people/out: for what stands between a sound and the ear.
sealed class Walls
{
    readonly int w,h;readonly float x0,y0,step;readonly byte[] cell;
    static readonly Dictionary<string,Walls> all=new Dictionary<string,Walls>();
    public static Walls Of(string area){lock(all){if(!all.TryGetValue(area,out var v))all[area]=v=new Walls(Path.Combine(Folder(),"town/people/out/ground-"+area+".bin"));return v;}}
    static string Folder(){var d=new DirectoryInfo(AppContext.BaseDirectory);while(!Directory.Exists(Path.Combine(d.FullName,"town/people")))d=d.Parent;return d.FullName;}
    Walls(string path){
        var b=File.ReadAllBytes(path);w=BitConverter.ToInt32(b,4);h=BitConverter.ToInt32(b,8);x0=BitConverter.ToSingle(b,12);y0=BitConverter.ToSingle(b,16);step=BitConverter.ToSingle(b,20);
        cell=new byte[w*h];using var z=new DeflateStream(new MemoryStream(b,24,b.Length-24),CompressionMode.Decompress);int n=0;while(n<cell.Length){int k=z.Read(cell,n,cell.Length-n);if(k==0)break;n+=k;}
        if(n!=cell.Length)throw new Exception(path+" is short");
    }
    public bool Building(float x,float y){int i=(int)((x-x0)/step),j=(int)((y-y0)/step);return i>=0&&j>=0&&i<w&&j<h&&(cell[j*w+i]&7)==1;}
    public float Between(float ax,float ay,float bx,float by){
        float d=MathF.Sqrt((bx-ax)*(bx-ax)+(by-ay)*(by-ay));int n=(int)MathF.Min(160,d/1.5f);if(n<2)return 0;
        int hit=0;for(int i=1;i<n;i++){float t=(float)i/n;if(Building(ax+(bx-ax)*t,ay+(by-ay)*t))hit++;}
        return Dsp.Sat(hit*d/n/9);                                  // nine metres of house stop nearly everything
    }
    public float Beside(float x,float y,float dx,float dy){for(float t=.5f;t<30;t+=.5f)if(Building(x+dx*t,y+dy*t))return t;return 99;}
}

// A way through the map, by metres along it.
sealed class Way
{
    public readonly float[] P,At;public float Length=>At[At.Length-1];
    public Way(params float[] p){P=p;At=new float[p.Length/2];for(int i=1;i<At.Length;i++)At[i]=At[i-1]+MathF.Sqrt((p[2*i]-p[2*i-2])*(p[2*i]-p[2*i-2])+(p[2*i+1]-p[2*i-1])*(p[2*i+1]-p[2*i-1]));}
    public void At_(float s,out float x,out float y,out float heading){
        s=Dsp.Clamp(s,0,Length);int i=1;while(i<At.Length-1&&At[i]<s)i++;float t=(s-At[i-1])/MathF.Max(.01f,At[i]-At[i-1]);
        float dx=P[2*i]-P[2*i-2],dy=P[2*i+1]-P[2*i-1];x=P[2*i-2]+dx*t;y=P[2*i-1]+dy*t;heading=MathF.Atan2(dx,-dy);
    }
    public Way Back(){var q=new float[P.Length];for(int i=0;i<At.Length;i++){q[2*i]=P[P.Length-2-2*i];q[2*i+1]=P[P.Length-1-2*i];}return new Way(q);}
}

// Other people's cars and feet, simple enough for a test: they follow a way at a speed.
sealed class Car
{
    public Way Way;public float S,V,Want,Side=1.8f;public EngineKind Kind=EngineKind.Four;public bool Horn;public float StopAt=-1,StopFor;float gearRpm;int gear=1;public float Leave=-1;
    static readonly float[] car={255,150,102,76,59,47},bus={330,205,140,100,78,64},bike={520,360,280,232,200,178};
    public void Step(float dt,ref World.Mover m){
        float want=Want;if(StopAt>=0){float left=StopAt-S;if(left<0){if(StopFor>0){want=0;V=0;StopFor-=dt;}else StopAt=-1;}else want=MathF.Min(Want,MathF.Sqrt(MathF.Max(0,2*1.9f*left))+.15f);}
        float a=Dsp.Clamp((want-V)*.8f,-3.2f,Kind==EngineKind.Diesel?1.0f:1.9f);V=MathF.Max(0,V+a*dt);S+=V*dt;
        var g=Kind==EngineKind.Diesel?bus:Kind==EngineKind.Twin||Kind==EngineKind.Single?bike:car;float up=(Kind==EngineKind.Diesel?1500:Kind==EngineKind.Twin||Kind==EngineKind.Single?4200:1900)+1100*Dsp.Sat(a/2),idle=Kind==EngineKind.Diesel?600:Kind==EngineKind.Twin?1200:Kind==EngineKind.Single?1700:760;
        if(V*g[gear-1]>up&&gear<g.Length)gear++;else if(gear>1&&V*g[gear-2]<up*.62f)gear--;
        float to=MathF.Max(idle,V*g[gear-1]);gearRpm=gearRpm<1?to:gearRpm+(to-gearRpm)*Dsp.Ease(.12f,dt);
        Way.At_(S,out float x,out float y,out float h);x+=MathF.Cos(h)*Side;y+=MathF.Sin(h)*Side;
        m.Live=S<Way.Length&&S>=0;m.Kind=Kind;m.X=x;m.Y=y;m.Vx=MathF.Sin(h)*V;m.Vy=-MathF.Cos(h)*V;m.Rpm=gearRpm;m.Load=Dsp.Sat(.12f+.42f*MathF.Max(0,a)+V*V*.0007f)*(a<-.3f?0:1);m.Ground=Ground.Asphalt;m.Horn=Horn;
    }
}
sealed class Person
{
    public Way Way;public float S,V=1.35f;public Func<float,float,string> Surface=(x,y)=>"concrete";public bool Own;float beat;int side=1;public Gait Gait=Gait.Walk;
    public float X,Y,H;
    public void Step(Director d,float dt){
        if(V>.05f&&S<Way.Length){
            S+=V*dt;float stride=Gait==Gait.Run?1.05f+.1f*V:.42f+.22f*V;beat+=V*dt/stride;           // longer steps when faster
            if(beat>=1){beat-=1;side=-side;Way.At_(S,out X,out Y,out H);d.Step(Surface(X,Y),Gait,side,X,Y,Own,V/(Gait==Gait.Run?3.4f:1.35f)*.5f+.5f);}
        }
        Way.At_(S,out X,out Y,out H);
    }
}

// Runs the game's side and the audio side in step, and keeps what comes out.
sealed class Stage
{
    public const int Per=12;public const float Dt=(float)Per*Dsp.Block/Dsp.Rate;
    public readonly string Name;public readonly Director D;public readonly World W;public readonly List<Car> Cars=new List<Car>();public readonly List<Person> People=new List<Person>();
    public Walls Walls;public float Time,Fade=1;float fade=1;readonly List<float> left=new List<float>(3000000),right=new List<float>(3000000);
    readonly float[][] bus=Enumerable.Range(0,8).Select(_=>new float[Dsp.Block]).ToArray();readonly float[] l=new float[Dsp.Block],r=new float[Dsp.Block];readonly Master master=new Master();
    int most;float least=1;readonly SortedDictionary<string,float> heard=new SortedDictionary<string,float>(),share=new SortedDictionary<string,float>();readonly StringBuilder log=new StringBuilder();double voices;int frames;readonly int[] was=new int[Mixer.Slots];
    readonly List<(float,Action)> plan=new List<(float,Action)>();
    public Stage(string name){Name=name;W=new World();D=Tools.NewDirector(W);W.Blocked=(a,b,c,d)=>Walls==null?0:Walls.Between(a,b,c,d);}
    public void At(float time,Action what)=>plan.Add((time,what));
    // Lets the glides settle at the first place without keeping the sound.
    public void Settle(Action<float> each=null){D.Reset();for(int i=0;i<250;i++)Frame(each,false);Time=0;}
    public void Run(float seconds,Action<float> each){int n=(int)MathF.Round(seconds/Dt);for(int i=0;i<n;i++)Frame(each,true);}
    float Now=>left.Count/(float)Dsp.Rate-Dt;                    // seconds into the file at the start of this frame
    void Frame(Action<float> each,bool keep){
        if(keep)for(int i=0;i<plan.Count;i++)if(plan[i].Item1<=Time){plan[i].Item2();plan.RemoveAt(i--);}
        each?.Invoke(Time);
        for(int i=0;i<W.Movers.Length;i++)W.Movers[i].Live=false;
        for(int i=0;i<Cars.Count;i++)Cars[i].Step(Dt,ref W.Movers[i]);
        foreach(var p in People){if(keep)p.Step(D,Dt);else p.Way.At_(p.S,out p.X,out p.Y,out p.H);}
        if(Walls!=null){float c=MathF.Cos(W.Heading),s=MathF.Sin(W.Heading);W.WallLeft=Walls.Beside(W.X,W.Y,-c,-s);W.WallRight=Walls.Beside(W.X,W.Y,c,s);}
        D.Update(Dt);
        for(int b=0;b<Per;b++){
            for(int k=0;k<8;k++)Array.Clear(bus[k],0,Dsp.Block);
            D.mix.Render(bus,Dsp.Block);master.Render(bus,l,r,Dsp.Block);
            if(!keep)continue;
            for(int i=0;i<Dsp.Block;i++){fade+=(Fade-fade)*.004f;left.Add(l[i]*fade);right.Add(r[i]*fade);}
            most=Math.Max(most,D.mix.Active+3);voices+=D.mix.Active+3;frames++;least=MathF.Min(least,master.Least);
        }
        if(keep)for(int i=0;i<Mixer.Slots;i++){ref var v=ref D.mix.slots[i];if(!v.taken||v.ended==v.start||v.sound==null)continue;string k=v.sound.Name;float p=(v.left*v.left+v.right*v.right)*Dsp.Db(v.sound.Lufs*2);share[k]=share.TryGetValue(k,out float q)?q+p:p;}
        if(keep)for(int i=0;i<Mixer.Slots;i++){ref var v=ref D.mix.slots[i];if(v.start==was[i])continue;was[i]=v.start;heard[v.sound.Name]=heard.TryGetValue(v.sound.Name,out float q)?q+1:1;log.Append(FormattableString.Invariant($"{Now:F2}\t{v.sound.Name}\t{v.variant}\t{v.sound.Lufs+Dsp.ToDb(MathF.Sqrt(v.left*v.left+v.right*v.right)):F1}\n"));}
        if(keep&&Environment.GetEnvironmentVariable("SLIP")!=null&&frames%600==0)Console.WriteLine(FormattableString.Invariant($"{Now:F1} v {W.Speed:F1} rpm {W.Rpm:F0} load {W.Load:F2} slip {W.SlipFront:F2} {W.SlipRear:F2} {W.GroundLeft}"));
        if(keep&&W.Kind!=null&&W.Speed>1&&(RoadVoice.Loose(W.GroundLeft)||RoadVoice.Loose(W.GroundRight)))log.Append(FormattableString.Invariant($"{Now:F2}\t(stones)\t0\t0\n"));
        Time+=Dt;
    }
    public void Save(string folder){
        int n=left.Count,edge=Dsp.Rate/20;var b=new byte[44+n*4];
        void I(int at,int v)=>BitConverter.GetBytes(v).CopyTo(b,at);void S(int at,short v)=>BitConverter.GetBytes(v).CopyTo(b,at);
        Encoding.ASCII.GetBytes("RIFF").CopyTo(b,0);I(4,36+n*4);Encoding.ASCII.GetBytes("WAVEfmt ").CopyTo(b,8);I(16,16);S(20,1);S(22,2);I(24,Dsp.Rate);I(28,Dsp.Rate*4);S(32,4);S(34,16);Encoding.ASCII.GetBytes("data").CopyTo(b,36);I(40,n*4);
        var dither=new Rng(1);
        for(int i=0;i<n;i++){
            float e=MathF.Min(1,MathF.Min((float)i/edge,(float)(n-1-i)/edge));
            S(44+4*i,(short)MathF.Round(Dsp.Clamp(left[i]*e,-1,1)*32766+dither.White()*.5f+dither.White()*.5f));S(46+4*i,(short)MathF.Round(Dsp.Clamp(right[i]*e,-1,1)*32766+dither.White()*.5f+dither.White()*.5f));
        }
        File.WriteAllBytes(Path.Combine(folder,Name+".wav"),b);File.WriteAllText(Path.Combine(folder,Name+".log"),log.ToString());
        File.WriteAllText(Path.Combine(folder,Name+".json"),FormattableString.Invariant($"{{\"seconds\": {n/48000.0:F2}, \"most_voices\": {most}, \"mean_voices\": {voices/Math.Max(1,frames):F1}, \"limiter_db\": {Dsp.ToDb(least):F2}, \"refused\": {D.Refused}, \"loudest\": {{{string.Join(", ",share.OrderByDescending(p=>p.Value).Take(14).Select(p=>FormattableString.Invariant($"\"{p.Key}\": {Dsp.ToDb(MathF.Sqrt(p.Value/Math.Max(1,frames/Per))):F1}")))}}}, \"sounds\": {{{string.Join(", ",heard.Select(p=>$"\"{p.Key}\": {(int)p.Value}"))}}}}}\n"));
    }
    public string Summary()=>FormattableString.Invariant($"{Name,-22} voices {voices/Math.Max(1,frames):F1} mean {most} most, limiter {Dsp.ToDb(least):F1} dB, {heard.Count} kinds of sound");
}
