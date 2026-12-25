using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using Amherst.TownSound;

// engines <folder> <names>   loops of engines for build.py
// scenes [names]             the proof scenes into ../wav, with a log of what played
// probes                     a click in every reverb and a sweep of every engine, into ../wav
// bench                      cost and memory per block
// places                     thirty seconds in every room, empty and with guests, a year at the lake, a night of drivers, into ../wav/places.json
// files                      what the core reads out of each file of the bank, as a checksum, and how long all of them take
static class Tools{public static Director NewDirector(World w)=>Program.NewDirector(w);}
static class Program
{
    static readonly string Root=Find();
    static string Find(){var d=new DirectoryInfo(AppContext.BaseDirectory);while(d!=null&&!File.Exists(Path.Combine(d.FullName,"mix.json")))d=d.Parent;return d?.FullName??throw new Exception("town/sound not found");}
    static string Text(string name)=>File.ReadAllText(Path.Combine(Root,name));
    static string bankText,mixText;static Dictionary<string,byte[]> files;
    static Bank NewBank(){
        lock(Root){bankText??=Text("bank/bank.json");mixText??=Text("mix.json");files??=new Dictionary<string,byte[]>();}
        return new Bank(bankText,mixText,f=>{lock(files){if(!files.TryGetValue(f,out var b))files[f]=b=File.ReadAllBytes(Path.Combine(Root,"bank",f));return b;}});
    }
    public static Director NewDirector(World w=null)=>new Director(NewBank(),mixText,Text("map.json"),Text("reverb.json"),w,Text("rooms.json"),Text("lake.json"));

    static int Main(string[] a){
        CultureInfo.DefaultThreadCurrentCulture=CultureInfo.InvariantCulture;
        switch(a.Length>0?a[0]:""){
            case "engines":Parallel.For(2,a.Length,i=>EngineLoop(a[1],a[i]));return 0;
            case "scenes":return RunScenes(a.Skip(1).ToArray());
            case "bench":return Bench();
            case "probes":return Probes();
            case "files":return Files();
            case "places":return Places();
            default:Console.WriteLine("engines | scenes | probes | bench");return 1;
        }
    }
    // name: engine/<kind>/<rpm>_<on|off>. A whole number of cycles, its end faded into its beginning.
    static void EngineLoop(string folder,string name){
        var p=name.Split('/');var q=p[2].Split('_');float rpm=float.Parse(q[0],CultureInfo.InvariantCulture);
        var e=new EngineVoice(name.Length*31+(int)rpm+q[1].Length){Steady=true};var kind=EngineKind.All.First(k=>k.Name==p[1]);
        e.Use(kind);e.On=true;e.Rpm=rpm;e.Load=q[1]=="on"?.75f:.08f;e.Idle=rpm<1800?rpm*.98f:800;e.Redline=kind.Name=="diesel"?2300:kind.Name=="twin"||kind.Name=="single"?9000:6300;e.Jump();
        double cycle=120.0/rpm*Dsp.Rate;int cycles=(int)Math.Ceiling(.8*Dsp.Rate/cycle),length=(int)Math.Round(cycles*cycle),fade=960;
        int warm=Dsp.Rate*2;var x=new float[warm+length+fade+64];var other=new float[Dsp.Block];var one=new float[Dsp.Block];
        for(int i=0;i+Dsp.Block<=x.Length;i+=Dsp.Block){Array.Clear(one,0,64);Array.Clear(other,0,64);e.Render(one,other,Dsp.Block);Array.Copy(one,0,x,i,64);}
        var o=new float[length];
        for(int i=0;i<length;i++)o[i]=i<fade?x[warm+i]*i/fade+x[warm+length+i]*(1-(float)i/fade):x[warm+i];
        var b=new byte[length*4];Buffer.BlockCopy(o,0,b,0,b.Length);File.WriteAllBytes(Path.Combine(folder,name.Replace('/','_')+".f32"),b);
    }
    static int RunScenes(string[] only){
        var all=Scenes.All.Where(s=>only.Length==0||only.Any(o=>s.Name.StartsWith(o,StringComparison.Ordinal))).ToArray();
        string folder=Path.Combine(Root,"wav");Directory.CreateDirectory(folder);
        Parallel.ForEach(all,s=>{
            var stage=new Stage(s.Name);s.Run(stage);stage.Save(folder);
            Console.WriteLine(stage.Summary());
        });
        return 0;
    }
    static int Files(){
        var text=new StringBuilder();double ms=0;using var md5=System.Security.Cryptography.MD5.Create();
        foreach(var path in Directory.GetFiles(Path.Combine(Root,"bank"),"*.flac").OrderBy(p=>p,StringComparer.Ordinal)){
            var b=File.ReadAllBytes(path);var watch=Stopwatch.StartNew();var x=Flac.Read(b);ms+=watch.Elapsed.TotalMilliseconds;
            text.Append(Path.GetFileName(path)+" "+x.Length+" "+Convert.ToHexString(md5.ComputeHash(System.Runtime.InteropServices.MemoryMarshal.AsBytes(x.AsSpan()).ToArray())).ToLowerInvariant()+"\n");
        }
        File.WriteAllText(Path.Combine(Root,"wav","files.txt"),text+"ms "+ms.ToString("F0",CultureInfo.InvariantCulture)+"\n");Console.WriteLine($"{ms:F0} ms");return 0;
    }
    // Sounds that start and the loudness of so many seconds, for one listener who stands still.
    static float Listen(Director d,float seconds,SortedDictionary<string,int> heard,Action<float> each=null){
        var bus=Enumerable.Range(0,8).Select(_=>new float[Dsp.Block]).ToArray();var l=new float[Dsp.Block];var r=new float[Dsp.Block];var master=new Master();var x=new List<float>();const int per=12;float dt=(float)per*Dsp.Block/Dsp.Rate;var was=new int[Mixer.Slots];
        int frames=(int)(seconds/dt),warm=(int)(4/dt);
        for(int f=0;f<frames+warm;f++){
            each?.Invoke(dt);d.Update(dt);
            for(int b=0;b<per;b++){for(int k=0;k<8;k++)Array.Clear(bus[k],0,Dsp.Block);d.mix.Render(bus,Dsp.Block);master.Render(bus,l,r,Dsp.Block);if(f>=warm)for(int i=0;i<Dsp.Block;i++){x.Add(l[i]);x.Add(r[i]);}}
            for(int i=0;i<Mixer.Slots;i++){ref var v=ref d.mix.slots[i];if(v.start==was[i])continue;was[i]=v.start;if(v.sound!=null)heard[v.sound.Name]=heard.TryGetValue(v.sound.Name,out int q)?q+1:1;}
        }
        double e=0;foreach(float v in x)e+=v*v;return (float)(10*Math.Log10(e/(x.Count/2)+1e-12));
    }
    static int Places(){
        string Q(SortedDictionary<string,int> h)=>"{"+string.Join(", ",h.Select(p=>$"\"{p.Key}\": {p.Value}"))+"}";
        var names=NewDirector().Rooms.Keys.ToArray();var rooms=new string[names.Length];
        Parallel.For(0,names.Length,i=>{
            var o=new float[3];var h=new[]{new SortedDictionary<string,int>(),new SortedDictionary<string,int>(),new SortedDictionary<string,int>()};
            for(int k=0;k<3;k++){
                // 0 empty, 1 with guests, 2 the same street heard from in front of the door
                var w=new World{Hour=12.5f,District="Downtown",People=k==1?16:k==2?4:0,Talk=.7f};var d=NewDirector(w);var q=d.Rooms[names[i]];
                float cx=0,cy=0;for(int j=0;j<q.Outline.Length;j+=2){cx+=q.Outline[j]/(q.Outline.Length/2);cy+=q.Outline[j+1]/(q.Outline.Length/2);}
                q.ToMap(k==2?0:cx,k==2?-3:cy,out w.X,out w.Y);w.Ear=k==2?Ear.Outside:Ear.Room;w.Room=k==2?null:names[i];
                for(int j=0;j<6;j++){q.ToMap(-30+12*j,-8,out float x,out float y);w.Movers[j]=new World.Mover{Live=true,Kind=EngineKind.Four,X=x,Y=y,Vx=8*q.Cos,Vy=8*q.Sin,Rpm=1600,Load=.3f};}
                o[k]=Listen(d,30,h[k]);
            }
            rooms[i]=$"  \"{names[i]}\": {{\"empty\": {o[0]:F1}, \"guests\": {o[1]:F1}, \"street\": {o[2]:F1}, \"heard\": {Q(h[1])}}}";
        });
        var months=new[]{1.5f,4.8f,7.3f,10.5f,12.2f};var year=new string[months.Length];
        Parallel.For(0,months.Length,i=>{
            var h=new SortedDictionary<string,int>();var w=new World{Hour=21.2f,Month=months[i],District="Waterside",X=7378,Y=-11860,Wind=1.5f,Wet=.5f};Listen(NewDirector(w),420,h);year[i]=$"  \"{months[i]}\": {Q(h)}";
        });
        // ten minutes behind a car that sleeps at a green light, at noon and at night
        var night=new string[2];
        for(int k=0;k<2;k++){
            var w=new World{Hour=k==0?12:23,District="Downtown",X=-403,Y=1480};var d=NewDirector(w);var t=new Tempers(d);var h=new SortedDictionary<string,int>();
            for(int i=0;i<8;i++)w.Movers[i]=new World.Mover{Live=true,Kind=EngineKind.Four,X=-400,Y=1490+6*i,Rpm=800};
            Listen(d,120,h,dt=>{t.Step(dt);for(int i=1;i<8;i++)t.Drive(i,new DriverNow{Why=1,Blame=i-1,BlameWhy=(byte)(i==1?0:1),Dec=3,Manner=(byte)(i%4)},dt);});night[k]=$"  \"{(k==0?"noon":"night")}\": {{\"taps\": {t.Taps}, \"annoyed\": {t.Annoyeds}, \"long\": {t.Longs}}}";
        }
        File.WriteAllText(Path.Combine(Root,"wav","places.json"),"{\"rooms\": {\n"+string.Join(",\n",rooms)+"\n},\n\"year\": {\n"+string.Join(",\n",year)+"\n},\n\"drivers\": {\n"+string.Join(",\n",night)+"\n}}\n");return 0;
    }
    static void Raw(string name,List<float> l,List<float> r){var x=new float[l.Count*2];for(int i=0;i<l.Count;i++){x[2*i]=l[i];x[2*i+1]=r[i];}var b=new byte[x.Length*4];Buffer.BlockCopy(x,0,b,0,b.Length);File.WriteAllBytes(Path.Combine(Root,"wav",name+".f32"),b);}
    static int Probes(){
        foreach(var space in Space.Read(Text("reverb.json")).Values){
            var v=new Reverb();v.Go(space);var send=new float[64];var a=new float[64];var c=new float[64];var l=new List<float>();var r=new List<float>();
            for(int i=0;i<4000;i++){Array.Clear(send,0,64);send[0]=1e-6f;v.Render(send,a,c,64);}              // let the glide end
            for(int i=0;i<3000;i++){Array.Clear(send,0,64);Array.Clear(a,0,64);Array.Clear(c,0,64);if(i==0)send[0]=1;v.Render(send,a,c,64);l.AddRange(a);r.AddRange(c);}
            Raw("ir_"+space.Name,l,r);
        }
        foreach(var kind in EngineKind.All){
            // idle 2 s, pull from idle to the red line in 6 s, 3 s back with the foot off, idle again
            var e=new EngineVoice(3);e.Use(kind);e.On=true;bool two=kind.Name=="twin"||kind.Name=="single";float idle=kind.Name=="diesel"?600:kind.Name=="twin"?1250:kind.Name=="single"?1700:kind.Name=="outboard"?900:720,top=kind.Name=="diesel"?2300:two?9000:kind.Name=="outboard"?5800:6300;e.Idle=idle;e.Redline=top;
            var a=new float[64];var c=new float[64];var l=new List<float>();var r=new List<float>();
            for(int i=0;i*64<Dsp.Rate*13;i++){float t=i*64f/Dsp.Rate;e.Rpm=t<2?idle:t<8?Dsp.Lerp(idle,top,(t-2)/6):t<11?Dsp.Lerp(top,idle,(t-8)/3):idle;e.Load=t>=2&&t<8?.9f:.03f;if(i==0)e.Jump();Array.Clear(a,0,64);Array.Clear(c,0,64);e.Render(a,c,64);l.AddRange(a);r.AddRange(c);}
            Raw("sweep_"+kind.Name,l,r);
        }
        // rolling at 50 km/h on every ground, sliding, wind: 1.5 s each, in this order
        var sl=new List<float>();var sr=new List<float>();var steps=new List<RoadVoice>();
        for(int g=0;g<8;g++)steps.Add(new RoadVoice{Speed=13.9f,Left=(Ground)g,Right=(Ground)g});
        steps.Add(new RoadVoice{Speed=13.9f,Wet=1});foreach(float q in new[]{.3f,.6f,1f})steps.Add(new RoadVoice{Speed=13.9f,SlipFront=q,SlipRear=q});
        steps.Add(new RoadVoice{Speed=13.9f,SlipFront=1,SlipRear=1,Wet=1});steps.Add(new RoadVoice{Speed=13.9f,SlipFront=1,SlipRear=1,Left=Ground.Gravel,Right=Ground.Gravel});
        foreach(float w in new[]{1f,2f,3f})steps.Add(new RoadVoice{Speed=30,Wind=w,Inside=w==1?1:w==2?.3f:0});
        foreach(var v in steps){var a=new float[64];var c=new float[64];for(int i=0;i<1500;i++){Array.Clear(a,0,64);Array.Clear(c,0,64);v.Render(a,c,64);if(i>=375){sl.AddRange(a);sr.AddRange(c);}}}
        Raw("road",sl,sr);
        return 0;
    }
    // The busiest moment there is: downtown at noon in the rain, driving a V8 through forty cars. One second of sound at a time.
    static int Bench(){
        var report=new StringBuilder();report.Append("{\n");
        foreach(var (name,busy) in new[]{("busy",true),("walk",false),("boat",false),("room",false)}){
            var w=new World{X=-403,Y=1480,Hour=12.2f,Rain=busy?.8f:0,Wet=busy?1:0,District="Downtown",People=30,WallLeft=9,WallRight=11};
            var d=NewDirector(w);
            if(busy){w.Kind=EngineKind.Eight;w.EngineOn=true;w.Ear=Ear.CarOpen;w.Speed=14;w.Rpm=3200;w.Load=.8f;w.SlipRear=.4f;w.Wipers=true;w.Indicator=true;}
            if(name=="boat"){w.X=7350;w.Y=-12060;w.District="Waterside";w.People=0;w.Wind=7;w.Rain=.5f;w.Boat=new BoatState{Live=true,Aboard=true,Running=true,Gear=1,Throttle=1,Rpm=5100,Thrust=380,Wet=.25f};}
            if(name=="room"){var q=d.Rooms["diner"];q.ToMap(-1,3,out w.X,out w.Y);w.Ear=Ear.Room;w.Room="diner";w.People=20;w.Wet=1;w.Rain=.5f;}
            for(int i=0;i<(busy?40:12);i++)w.Movers[i]=new World.Mover{Live=true,Kind=EngineKind.All[i%6],X=w.X+(i%8-4)*7,Y=w.Y+(i/8-2)*13,Vx=0,Vy=(i&1)==0?9:-9,Rpm=1500+130*(i%9),Load=.3f,Horn=i==3,Music=(byte)(i%4),Window=i&1};
            var bus=Enumerable.Range(0,8).Select(_=>new float[Dsp.Block]).ToArray();var l=new float[Dsp.Block];var r=new float[Dsp.Block];var master=new Master();
            const int per=12;float dt=(float)per*Dsp.Block/Dsp.Rate;var steps=new Rng(3);
            void Frame(int f){if(f%(busy?9:31)==0)d.Step("brick",Gait.Walk,f&1,w.X+steps.Range(-6,6),w.Y+steps.Range(-6,6),!busy);w.Y+=busy?.01f:.004f;if(name=="boat"){ref var b=ref w.Boat;b.X=w.X;b.Y=w.Y;b.Heading=f*.001f;b.Vx=5.5f*MathF.Sin(b.Heading);b.Vy=-5.5f*MathF.Cos(b.Heading);b.Vz=.3f*MathF.Sin(f*.11f);b.Thrust=f%500>440?0:380;b.Aground=f%700>650?200:0;}d.Update(dt);}
            for(int f=0;f<400;f++){Frame(f);for(int b=0;b<per;b++){for(int k=0;k<8;k++)Array.Clear(bus[k],0,Dsp.Block);d.mix.Render(bus,Dsp.Block);master.Render(bus,l,r,Dsp.Block);}}
            // Three times seven seconds: another program on the machine can only make it slower, so the quickest run is the cost.
            var share=new double[3];double game=9;int most=0;long bytesAudio=0,bytesFrame=0;var watch=new Stopwatch();const int frames=450;
            for(int turn=0;turn<3;turn++){
                double audio=0,update=0;
                for(int f=0;f<frames;f++){
                    long m0=GC.GetAllocatedBytesForCurrentThread();watch.Restart();Frame(f);update+=watch.Elapsed.TotalMilliseconds;long m1=GC.GetAllocatedBytesForCurrentThread();
                    watch.Restart();
                    for(int b=0;b<per;b++){for(int k=0;k<8;k++)Array.Clear(bus[k],0,Dsp.Block);d.mix.Render(bus,Dsp.Block);master.Render(bus,l,r,Dsp.Block);}
                    audio+=watch.Elapsed.TotalMilliseconds;long m2=GC.GetAllocatedBytesForCurrentThread();
                    bytesFrame+=m1-m0;bytesAudio+=m2-m1;most=Math.Max(most,d.mix.Active+3);
                }
                share[turn]=audio/(frames*dt*10);game=Math.Min(game,update/frames);
            }
            report.Append($"  \"{name}\": {{\"audio_percent_of_a_core\": {share.Min():F2}, \"slowest_run_percent\": {share.Max():F2}, \"update_ms_per_frame\": {game:F3}, \"most_voices\": {most}, \"bytes_per_audio_block\": {bytesAudio}, \"bytes_per_update\": {bytesFrame}}}{(name=="room"?"":",")}\n");
        }
        // the player's engine and road alone, as they replace two voices the game has
        var e=new EngineVoice(1);e.Use(EngineKind.Eight);e.On=true;e.Rpm=4200;e.Load=.8f;e.Jump();var road=new RoadVoice{Speed=20,SlipRear=.5f,Wind=2};var a=new float[64];var c=new float[64];
        for(int i=0;i<4000;i++){e.Render(a,c,64);road.Render(a,c,64);}
        Array.Clear(a,0,64);Array.Clear(c,0,64);var t=Stopwatch.StartNew();for(int i=0;i<15000;i++){e.Render(a,c,64);}double te=t.Elapsed.TotalSeconds;t.Restart();for(int i=0;i<15000;i++)road.Render(a,c,64);double tr=t.Elapsed.TotalSeconds;
        report.Insert(2,$"  \"engine_alone_percent\": {te/20*100:F2}, \"road_alone_percent\": {tr/20*100:F2},\n");
        report.Append("}\n");File.WriteAllText(Path.Combine(Root,"wav","bench.json"),report.ToString());Console.Write(report);return 0;
    }
}
