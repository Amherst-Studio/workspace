// The C# skiff against the Python one (expected.csv from ../../rides.py), then time and memory a step.    dotnet run -c Release
using System;
using System.Diagnostics;
using System.IO;
using Amherst.Lake;
static class Test {
    const double BX=7300,BY=12000;
    sealed class Beach:IBottom{public float At(double x,double y)=>(float)(-1.2+.12*Math.Max(0,y-BY));}
    static readonly string[] names={"one at rest","full throttle","bend","two in wind and waves","rowing","turning with the oars","paddle","walks to the bow","four go over","up the beach","against the dock","tied up in wind","full of water","astern"};
    static void Seat(Skiff b,float[] s,bool standing=false)=>b.Board(80,s[0],s[1],s[2],standing);
    static Rope Tie(float[] at,double x,double y,float z,float length)=>new Rope{X=at[0],Y=at[1],Z=at[2],ToX=x,ToY=y,ToZ=z,Length=length,Stiffness=2600,Damping=160,Tied=true};
    static Skiff Start(int i,out Controls c){
        var b=new Skiff(BX+(i==11?.1:0),BY,i>=3&&i<=5?30:0);bool on=i==1||i==2||i==3||i==9||i==13;c=new Controls{Running=on,Tilt=on?0:65,PaddleSide=1};
        if(on||i==0||i==7||i==12)Seat(b,SkiffTable.SeatsMotor);if(i==3||i==4||i==5||i==12)Seat(b,SkiffTable.SeatsRower);if(i==6)Seat(b,SkiffTable.StandPaddler,true);
        if(i==1||i==2){c.Gear=1;c.Throttle=1;}
        if(i==3){c.Gear=1;c.Throttle=.5f;b.Waves.Set(7,200,900);c.WindX=-2.4f;c.WindY=-6.6f;}
        if(i==4)c.OarLeft=c.OarRight=.8f;
        if(i==5){c.OarLeft=-.9f;c.OarRight=.9f;}
        if(i==6)c.Paddle=.9f;
        if(i==8)foreach(float y in new[]{-1.4f,-.6f,.2f,.8f})b.Board(80,0,y,.36f);
        if(i==9){b.Bottom=new Beach();c.Gear=1;c.Throttle=.35f;}
        if(i==10||i==11){b.Docks[0]=new Dock(BX+1.6,BY-8,BX+1.6,BY+8,1.52f,.3025f);b.DockCount=1;}
        if(i==10)c.PushX=60;
        if(i==11){b.Waves.Set(8,290,500);c.WindX=-8;c.WindY=3;b.Ropes[0]=Tie(SkiffTable.BowEye,BX+.9,BY+3.2,.35f,1.6f);b.Ropes[1]=Tie(new[]{SkiffTable.Cleats[0,0],SkiffTable.Cleats[0,1],SkiffTable.Cleats[0,2]},BX+.9,BY-3,.35f,1.3f);}
        if(i==12)b.Water=.7f;
        if(i==13){c.Gear=-1;c.Throttle=1;}
        return b;
    }
    static void Change(int i,int t,Skiff b,ref Controls c){
        if(i==2&&t==1000)c.Steer=15;
        if(i==7&&t==300){b.People[0].ToX=0;b.People[0].ToY=1.12f;b.People[0].ToZ=.427f;}
        if(i==8&&t==300)for(int j=0;j<4;j++){b.People[j].ToX=.6f;b.People[j].ToZ=.5f;}
        if(i==9&&t==420){c.Throttle=0;c.Gear=0;c.Tilt=60;}
    }
    static float Turn(float a){a=Math.Abs(a)%360;return a>180?360-a:a;}
    static int Main(){
        string dir=AppContext.BaseDirectory;while(!File.Exists(Path.Combine(dir,"expected.csv")))dir=Path.GetDirectoryName(dir.TrimEnd('/'));
        var lines=File.ReadAllLines(Path.Combine(dir,"expected.csv"));int at=0,bad=0;Console.WriteLine("| ride of 20 s | place, m | heading, trim, lean, degrees | speed, m/s | water, l |\n|---|---|---|---|---|");
        for(int i=0;i<names.Length;i++){
            var b=Start(i,out Controls c);float place=0,turn=0,speed=0,water=0;
            for(int k=0;k<1000;k++){
                Change(i,k*2,b,ref c);b.Step(.02f,c);if(k%10!=9)continue;
                var e=Array.ConvertAll(lines[at++].Split(','),float.Parse);if((int)e[0]!=i||(int)e[1]!=k*2+2)throw new Exception("expected.csv does not fit");
                float dx=(float)(b.X-BX)-e[2],dy=(float)(b.Y-BY)-e[3],dz=b.Z-e[4];place=MathF.Max(place,MathF.Sqrt(dx*dx+dy*dy+dz*dz));turn=MathF.Max(turn,MathF.Max(b.Over?0:Turn(b.Heading-e[5]),MathF.Max(Turn(b.Trim-e[6]),Turn(b.Heel-e[7]))));speed=MathF.Max(speed,MathF.Abs(b.Speed-e[8]));water=MathF.Max(water,MathF.Abs(b.Water-e[9])*1000);
            }
            bool wild=i==8,ok=place<(wild?.5f:.06f)&&turn<(wild?20:.6f)&&speed<(wild?.6f:.04f)&&water<(wild?60:3);if(!ok)bad++;Console.WriteLine($"| {names[i]}{(ok?"":" BAD")} | {place:0.0000} | {turn:0.000} | {speed:0.0000} | {water:0.00} |");
        }
        Console.WriteLine();
        foreach(int i in new[]{1,3,11,9}){
            var b=Start(i,out Controls c);for(int k=0;k<500;k++)b.Step(.02f,c);long m0=GC.GetAllocatedBytesForCurrentThread();var w=Stopwatch.StartNew();const int n=5000;for(int k=0;k<n;k++)b.Step(.02f,c);double ms=w.Elapsed.TotalMilliseconds/n;long mem=GC.GetAllocatedBytesForCurrentThread()-m0;
            if(ms>.15||mem>200)bad++;Console.WriteLine($"{names[i]}: {ms:0.0000} ms for a step of 0.02 s, {mem} bytes in {n} steps");
        }
        Console.WriteLine($"faults: {bad}");return bad;
    }
}
