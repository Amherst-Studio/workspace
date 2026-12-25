// The C# core against the Python one (expected.csv), against today's unchanged code (../../out/today, if it was run), and the clock.
//   cd csharp/test && dotnet run -c Release
using System;using System.Collections.Generic;using System.Diagnostics;using System.Globalization;using System.IO;using Amherst;
sealed class TestGround:IGround {
    static readonly Vec ramp=new Vec(0,1,-.48f).Unit,hill=new Vec(0,1,-.08f).Unit,flat=new Vec(0,1,0);
    public void At(float x,float z,out float height,out Vec normal,out Ground surface){
        surface=x<-14?Ground.Grass:Ground.Asphalt;normal=flat;
        if(z>60&&z<60.25f){height=(z-60)*.48f;normal=ramp;}else if(z>=60.25f&&z<90)height=.12f;else if(z>=90&&z<190){height=.12f+(z-90)*.08f;normal=hill;}else height=z<=60?0:8.12f;
    }
}
static class Test {
    static readonly CultureInfo I=CultureInfo.InvariantCulture;static float N(string s)=>float.Parse(s,I);static int bad;
    static readonly float[,] Run={{1.5f,0,0,0},{6,1,0,0},{1.5f,1,.4f,0},{1.5f,0,-.6f,0},{2,-1,0,0},{2.5f,.6f,1,0},{1.2f,0,-1,1},{3,-1,.3f,0},{3,1,0,0},{3,0,0,0}};
    static VehicleTable Table(string n){foreach(var t in VehicleTables.All)if(t.Name==n)return t;throw new Exception("no vehicle "+n);}
    static float Yaw(Rot q){var f=q*new Vec(0,0,1);return MathF.Atan2(f.X,f.Z)*180/MathF.PI;}
    static float Turn(float a){a%=360;return MathF.Abs(a>180?a-360:a<-180?a+360:a);}
    static void Say(string what,bool ok){Console.WriteLine($"{what}  {(ok?"ok":"DIFFERENT")}");if(!ok)bad++;}
    static void Python(){
        var rows=new Dictionary<string,List<string[]>>();foreach(var line in File.ReadAllLines("expected.csv")){var c=line.Split(',');if(c[0]=="vehicle")continue;var k=c[0]+","+c[1];if(!rows.ContainsKey(k))rows[k]=new List<string[]>();rows[k].Add(c);}
        var drift=new Dictionary<string,float>();foreach(var line in File.ReadAllLines("drift.csv")){var c=line.Split(',');if(c[0]!="vehicle")drift[c[0]+","+c[1]]=N(c[2]);}
        Console.WriteLine("C# against Python, 25 s each: launch, bends, brakes, handbrake, 12 cm kerb, 8 % hill, grass. Limit: 5 cm, or 3 times what rounding does to the Python run");
        foreach(var kv in rows){
            var h=kv.Key.Split(',');var s=new VehicleSim(Table(h[0]),new TestGround()){Wet=N(h[1])};int step=0,row=0;float place=0,speed=0,yaw=0,way=0,limit=MathF.Max(.05f,3*drift[kv.Key]);Vec last=default;
            for(int r=0;r<Run.GetLength(0);r++)for(int j=0;j<(int)MathF.Round(Run[r,0]*100);j++){
                s.Step(Run[r,1],Run[r,2],Run[r,3]>0);step++;if(step%25!=0)continue;var c=kv.Value[row++];if(int.Parse(c[2])!=step)throw new Exception("rows");var b=s.Body;
                var p=new Vec(N(c[3]),N(c[4]),N(c[5]));way+=(p-last).Length;last=p;place=MathF.Max(place,(b.Position-p).Length);speed=MathF.Max(speed,(b.Velocity-new Vec(N(c[6]),N(c[7]),N(c[8]))).Length);yaw=MathF.Max(yaw,Turn(Yaw(b.Rotation)-N(c[9])));
            }
            Say($"  {h[0],-14}{(h[1]=="1"?"wet":"dry")}  {way,5:0} m driven, off by {place*100,6:0.00} cm (limit {limit*100,5:0.0}), {speed,6:0.000} m/s, {yaw,6:0.00} deg",place<limit&&speed<.3f&&yaw<2);
        }
    }
    static void Today(){
        var dir="../../out/today";if(!Directory.Exists(dir)){Console.WriteLine("today's code was not run: skipped (see README.md)");return;}
        Console.WriteLine("C# against today's unchanged code");
        foreach(var line in File.ReadAllLines("../../today/runs.txt")){
            if(line.Length==0||line[0]=='#')continue;var p=line.Split(';');var h=p[0].Split(' ',StringSplitOptions.RemoveEmptyEntries);var ground=new FlatGround();int surface=int.Parse(h[3]);
            var s=new VehicleSim(Table(h[1]),ground,new Vec(0,.03f,0));for(int i=0;i<120;i++)s.Step(0,0,false);if(surface>=0){ground.Surface=(Ground)surface;foreach(var w in s.Drive.Wheels)w.Surface=ground.Surface;}
            s.Wet=N(h[4]);if(N(h[2])!=0)s.Push(N(h[2]));var rows=File.ReadAllLines($"{dir}/{h[0]}-{h[1]}.csv");int n=0;float place=0,speed=0,yaw=0;
            for(int k=1;k<p.Length;k++){var c=p[k].Split(' ',StringSplitOptions.RemoveEmptyEntries);if(c.Length<4)continue;for(int j=(int)MathF.Round(N(c[0])*100);j>0;j--){
                s.Step(N(c[1]),N(c[2]),c[3]=="1");var r=rows[++n].Split(',');var b=s.Body;place=MathF.Max(place,(b.Position-new Vec(N(r[1]),N(r[2]),N(r[3]))).Length);speed=MathF.Max(speed,(b.Velocity-new Vec(N(r[8]),N(r[9]),N(r[10]))).Length);
                yaw=MathF.Max(yaw,Turn(Yaw(b.Rotation)-Yaw(new Rot(N(r[4]),N(r[5]),N(r[6]),N(r[7])))));}}
            Say($"  {h[0]+" "+h[1],-22}{n,5} steps, off by {place*100,6:0.000} cm, {speed,7:0.0000} m/s, {yaw,7:0.000} deg",place<.05f&&speed<.05f&&yaw<.5f);
        }
    }
    static readonly float[,] Way={{1,0,0,0,0},{5,1,0,0,0},{2,.4f,1,0,0},{1.5f,1,-1,0,0},{2,-1,.5f,0,0},{3,1,0,0,1},{1.5f,.3f,-.6f,0,0},{1,0,0,1,0},{3,-1,0,0,0},{2,-1,0,0,0},{4,.8f,.3f,0,0},{2,0,0,0,0},{3,.5f,1,0,1},{3,0,0,0,0}};
    static void Rides(){
        var drift=new Dictionary<string,(float,float)>();foreach(var line in File.ReadAllLines("rides_drift.csv")){var c=line.Split(',');if(c[0]!="vehicle")drift[c[0]+","+c[1]]=(N(c[2]),N(c[3]));}
        var rows=new Dictionary<string,List<string[]>>();foreach(var line in File.ReadAllLines("rides.csv")){var c=line.Split(',');if(c[0]=="vehicle")continue;var k=c[0]+","+c[1];if(!rows.ContainsKey(k))rows[k]=new List<string[]>();rows[k].Add(c);}
        Console.WriteLine("Two wheels, C# against Python, 34 s each: launch, both bends, brakes, sprint or wheelie, Space, paddling back, kerb, a bend with Shift. Same limits");
        foreach(var t in VehicleTables.Bikes)for(int wet=0;wet<2;wet++){
            var key=t.Name+","+wet;var s=new Bike(t,new TestGround()){Wet=wet};int step=0,row=0,lying=0,falls=0;float place=0,lean=0,way=0,most=0;bool same=true;Vec last=default;
            for(int r=0;r<Way.GetLength(0);r++)for(int j=0;j<(int)MathF.Round(Way[r,0]*100);j++){
                s.Step(Way[r,1],Way[r,2],Way[r,3]>0,Way[r,4]>0);if(s.Down==Fall.None)lying=0;else if(++lying==1)falls++;else if(lying==150)s.Reset();if(++step%25!=0)continue;var c=rows[key][row++];if(int.Parse(c[2])!=step)throw new Exception("rows");var p=new Vec(N(c[3]),N(c[4]),N(c[5]));
                way+=(p-last).Length;last=p;place=MathF.Max(place,(new Vec(s.X,s.Y,s.Z)-p).Length);lean=MathF.Max(lean,MathF.Abs(s.Lean*180/MathF.PI-N(c[9])));most=MathF.Max(most,MathF.Abs(N(c[9])));same&=(s.Down!=Fall.None)==(c[13]=="1");
            }
            float a=MathF.Max(.05f,3*drift[key].Item1),b=MathF.Max(.5f,3*drift[key].Item2);Say($"  {t.Name,-14}{(wet==1?"wet":"dry")}  {way,5:0} m ridden, off by {place*100,6:0.00} cm (limit {a*100,5:0.0}), lean off by {lean:0.000} of {most:0} deg, {falls} falls",place<a&&lean<b&&same);
        }
    }
    static void Clock(){
        Console.WriteLine("Time and memory of one step");
        foreach(var t in VehicleTables.All){
            var s=new VehicleSim(t,new TestGround());for(int i=0;i<20000;i++)s.Step(1,.3f,false);
            long m=GC.GetAllocatedBytesForCurrentThread();var w=Stopwatch.StartNew();const int N=20000;for(int i=0;i<N;i++)s.Step(i%900<600?1:-1,i%700<300?.5f:-.4f,false);
            double ms=w.Elapsed.TotalMilliseconds/N;m=GC.GetAllocatedBytesForCurrentThread()-m;Say($"  {t.Name,-14}{ms:0.00000} ms, {m} bytes in {N} steps",ms<.15&&m<200);
        }
        foreach(var t in VehicleTables.Bikes){
            var s=new Bike(t,new TestGround());for(int i=0;i<20000;i++)s.Step(1,.3f,false,false);
            long m=GC.GetAllocatedBytesForCurrentThread();var w=Stopwatch.StartNew();const int N=20000;for(int i=0;i<N;i++){s.Step(i%900<600?1:-1,i%700<300?.5f:-.4f,false,false);if(s.Down!=Fall.None)s.Reset();}
            double ms=w.Elapsed.TotalMilliseconds/N;m=GC.GetAllocatedBytesForCurrentThread()-m;Say($"  {t.Name,-14}{ms:0.00000} ms, {m} bytes in {N} steps",ms<.15&&m<200);
        }
    }
    static int Main(){CultureInfo.CurrentCulture=I;Python();Rides();Today();Clock();Console.WriteLine(bad==0?"all ok":$"{bad} DIFFERENT");return bad==0?0:1;}
}
