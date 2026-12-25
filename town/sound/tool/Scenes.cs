using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Amherst;
using Amherst.TownSound;
using Ground=Amherst.TownSound.Ground;

// Ten minutes of play, one minute each. Every sound is asked for the way the game would ask.
static class Scenes
{
    public sealed class Scene{public string Name;public Action<Stage> Run;}
    public static readonly Scene[] All={
        S("01_home_street_8h",Home),S("02_downtown_noon",Downtown),S("03_alley_night",Alley),S("04_campus_between_classes",Campus),S("05_drive_home_to_downtown",Drive),
        S("06_storm_in_the_woods",Storm),S("07_motorcycle_farm_fields",Motorcycle),S("08_cafe_from_the_rain",Cafe),S("09_pond_at_dusk",Pond),S("10_hard_drive_v8",Hard)};
    static Scene S(string name,Action<Stage> run)=>new Scene{Name=name,Run=run};
    static Dictionary<string,float[]> routes;
    static Way Route(string name){lock(All){routes??=Json.Map(Json.Read(File.ReadAllText(Path.Combine(Folder(),"tool","routes.json")))).ToDictionary(p=>p.Key,p=>Json.List(p.Value).Select(v=>(float)(double)v).ToArray());return new Way(routes[name]);}}
    static string Folder(){var d=new DirectoryInfo(AppContext.BaseDirectory);while(!File.Exists(Path.Combine(d.FullName,"mix.json")))d=d.Parent;return d.FullName;}
    const float Clock=.5f/60;                                     // a game day takes 48 minutes: a minute of play is half an hour
    static float Gusts(float t,float seed)=>Dsp.Sat(.5f+.32f*MathF.Sin(t*.21f+seed)+.24f*MathF.Sin(t*.53f+seed*2.3f)+.12f*MathF.Sin(t*1.31f+seed*4.1f));
    static void Air(Stage s,float hour,float wind,float t,float seed){s.W.Hour=(hour+t*Clock)%24;s.W.Wind=wind;s.W.Gust=Gusts(t,seed);}
    static void Ears(Stage s,Person p,float look=0){s.W.X=p.X;s.W.Y=p.Y;s.W.Heading=p.H+look;}
    static Way Beside(Way w,float from,float to,float side){var q=new List<float>();for(float m=from;m<=to;m+=4){w.At_(m,out float x,out float y,out float h);q.Add(x+MathF.Cos(h)*side);q.Add(y+MathF.Sin(h)*side);}return new Way(q.ToArray());}

    static void Home(Stage s){
        var street=Route("home_to_downtown");var w=s.W;w.District="Home";
        var me=new Person{Own=true,Way=Beside(street,0,140,4.2f),V=0,Surface=(x,y)=>"wood"};s.People.Add(me);
        s.At(.6f,()=>s.D.Once("door/wood",me.X,me.Y,1,4));
        s.At(1.6f,()=>me.V=1.25f);s.At(3.4f,()=>me.Surface=(x,y)=>"concrete");s.At(8,()=>me.Surface=(x,y)=>"grass");s.At(12,()=>me.Surface=(x,y)=>"asphalt");
        s.At(24,()=>me.Surface=(x,y)=>"leaves_dry");s.At(32,()=>me.Surface=(x,y)=>"asphalt");s.At(44,()=>me.V=0);
        s.At(4,()=>s.Cars.Add(new Car{Way=street.Back(),S=street.Length-330,V=8,Want=9.5f}));                   // a neighbour comes home
        s.At(34,()=>s.Cars.Add(new Car{Way=street,S=2,V=0,Want=8,Kind=EngineKind.Six}));
        void Each(float t){Air(s,8,2.6f,t,.4f);Ears(s,me);w.People=1;}
        s.Settle(Each);s.Run(60,Each);
    }
    static void Downtown(Stage s){
        s.Walls=Walls.Of("downtown");var street=Route("downtown_through");var w=s.W;w.District="Downtown";
        var me=new Person{Own=true,Way=Beside(street,260,360,8.2f),V=1.3f,Surface=(x,y)=>y>1530?"brick":"concrete"};s.People.Add(me);
        for(int i=0;i<9;i++){int k=i;var way=Beside(street,215+i*13,330+i*13,(i&1)==0?7.2f:-8);if(i%3!=0)way=way.Back();s.People.Add(new Person{Way=way,V=1.2f+.07f*(i%4),S=3*i%11});}
        var kinds=new[]{EngineKind.Four,EngineKind.Four,EngineKind.Six,EngineKind.Hybrid,EngineKind.Four,EngineKind.Diesel,EngineKind.Four,EngineKind.Eight,EngineKind.Four};
        for(int i=0;i<9;i++)s.Cars.Add(new Car{Way=(i&1)==0?street:street.Back(),S=(i&1)==0?60+i*26:40+i*33,V=6,Want=8+i%3,Kind=kinds[i],StopAt=i is 2 or 5?290+i*4:-1,StopFor=i==5?9:5});
        s.At(22,()=>{s.Cars.Add(new Car{Way=street,S=30,V=8,Want=9});s.Cars.Add(new Car{Way=street.Back(),S=60,V=8,Want=8.5f,Kind=EngineKind.Six});});
        s.At(38,()=>{s.Cars.Add(new Car{Way=street,S=60,V=9,Want=10,Kind=EngineKind.Twin});s.Cars.Add(new Car{Way=street.Back(),S=90,V=8,Want=9});});
        s.At(15,()=>{s.Cars[3].Horn=true;});s.At(15.35f,()=>s.Cars[3].Horn=false);
        s.At(18.5f,()=>s.D.Door(-389.7f,1489.8f));s.At(41,()=>s.D.Door(-418.9f,1533.6f));
        s.At(28,()=>{var c=s.Cars[5];s.D.Once("bus/air",w.X+7,w.Y-6,1);});s.At(29.2f,()=>s.D.Once("bus/door",w.X+7,w.Y-6,1));
        s.At(47,()=>me.V=0);
        void Each(float t){Air(s,11.93f,2.8f,t,1.7f);Ears(s,me);w.People=22;w.Talk=.75f;}
        s.Settle(Each);s.Run(60,Each);
    }
    static void Alley(Stage s){
        s.Walls=Walls.Of("downtown");var w=s.W;w.District="Downtown";
        var me=new Person{Own=true,Way=new Way(-405,1711.4f,-414,1711.2f,-430,1711.2f,-452,1711.2f),V=0,Surface=(x,y)=>x>-412?"concrete":"asphalt"};s.People.Add(me);
        var street=Route("downtown_through");
        s.At(1.5f,()=>me.V=1.15f);s.At(19,()=>me.V=0);s.At(33,()=>me.V=1.1f);s.At(46,()=>me.V=0);
        s.At(6,()=>s.Cars.Add(new Car{Way=street,S=330,V=8,Want=9}));s.At(27,()=>s.D.Once("door/wood",-427,1708.3f,1,3));
        s.At(37,()=>s.Cars.Add(new Car{Way=street.Back(),S=10,V=9,Want=9,Kind=EngineKind.Six}));
        void Each(float t){Air(s,22.9f,1.9f,t,3.1f);Ears(s,me,t>20&&t<33?.8f*MathF.Sin((t-20)*.5f):0);w.People=0;}
        s.Settle(Each);s.Run(60,Each);
    }
    static void Campus(Stage s){
        s.Walls=Walls.Of("umass-core");var w=s.W;w.District="Campus";
        var path=new Way(-1030,-20,-1012,8,-1000,30,-997,60,-1003,92);
        var me=new Person{Own=true,Way=path,V=1.3f,Surface=(x,y)=>y>26&&y<34?"leaves_dry":"concrete"};s.People.Add(me);
        for(int i=0;i<13;i++){var way=Beside(path,0,100,(i%5-2)*1.9f+(i&1));if(i%2==0)way=way.Back();s.People.Add(new Person{Way=way,V=1.25f+.08f*(i%5),S=(i*17)%70});}
        s.At(26,()=>{for(int i=0;i<8;i++){var way=Beside(path,0,120,(i%4-2)*2.3f);if(i%2==0)way=way.Back();s.People.Add(new Person{Way=way,V=1.35f+.06f*(i%4),S=i*2});}});
        s.At(12,()=>s.D.Once("bike/freewheel",w.X+3,w.Y-4,.4f));s.At(39,()=>s.D.Once("bike/freewheel",w.X-3,w.Y+4,.4f));
        s.At(33,()=>s.D.Door(-1055.9f,-70.9f));s.At(50,()=>me.V=0);
        void Each(float t){Air(s,11.84f,2.6f,t,2.2f);Ears(s,me);w.People=26+(int)(10*MathF.Sin(t*.07f));w.Talk=.8f;w.Day=3;}
        s.Settle(Each);s.Run(60,Each);
    }

    // The player's car on a way: engine speed, gears, load and slip from the game's own vehicle core; the way does the steering.
    sealed class Driver
    {
        public readonly VehicleSim Sim;public readonly FlatGround Floor=new FlatGround();public Way Way;public float S,Limit=13,StopAt=-1;double owed;
        public Driver(VehicleTable t){Sim=new VehicleSim(t,Floor);for(int i=0;i<150;i++)Sim.Step(0,0,false);}
        float Bend(float s){Way.At_(s,out _,out _,out float a);Way.At_(s+9,out _,out _,out float b);float d=MathF.Abs(MathF.IEEERemainder(b-a,2*MathF.PI))/9;return MathF.Sqrt(2.6f/MathF.Max(d,.0008f));}
        public void Step(World w,float dt){
            float v=Sim.Speed,want=Limit;
            for(float a=0;a<60;a+=6)want=MathF.Min(want,MathF.Sqrt(Bend(S+a)*Bend(S+a)+2*2.2f*a));
            if(StopAt>=0)want=MathF.Min(want,MathF.Sqrt(MathF.Max(0,2*2.3f*(StopAt-S)))-.1f);
            float gas=Dsp.Clamp((want-v)*.35f,-.6f,.62f);if(gas<0&&gas>-.12f)gas=0;if(want<=0&&v<.4f)gas=0;
            for(owed+=dt;owed>=VehicleSim.Dt;owed-=VehicleSim.Dt)Sim.Step(gas,0,gas==0&&v<.4f&&want<=0);
            S+=v*dt;Way.At_(S,out w.X,out w.Y,out w.Heading);Scenes.Tell(Sim,w);
        }
    }
    static void Drive(Stage s){
        var w=s.W;var way=Route("home_to_downtown");var car=new Driver(VehicleTables.Coupe){Way=way,Limit=11};w.Kind=EngineKind.For("coupe");w.Ear=Ear.Car;w.District="Home";
        int part=0;var town=Route("downtown_through");
        void Each(float t){
            if(part==1)car.Limit=16.5f+1.9f*MathF.Sin(t*.62f)+.7f*MathF.Sin(t*1.7f);      // nobody holds a speed exactly
            Air(s,8.4f+part*.1f,2.5f,t,.9f);w.X=0;car.Step(w,Stage.Dt);w.GroundLeft=w.GroundRight=Ground.Asphalt;
        }
        // leaving home: into the car, start, indicator, away
        car.StopAt=0;s.Settle(Each);w.EngineOn=false;w.Ear=Ear.Outside;
        s.At(.4f,()=>s.D.Once("car/open_car",w.X,w.Y,1));s.At(2.0f,()=>{s.D.Once("car/shut_car",w.X,w.Y,1);w.Ear=Ear.Car;});s.At(3.4f,()=>w.EngineOn=true);s.At(5.2f,()=>w.Indicator=true);s.At(7,()=>car.StopAt=-1);s.At(9.4f,()=>w.Indicator=false);
        s.At(12,()=>s.Cars.Add(new Car{Way=way.Back(),S=way.Length-car.S-120,V=10,Want=11}));
        s.Run(22,t=>{Each(t);Cut(s,t,0,22);});
        // the main road, windows up
        part=1;s.Cars.Clear();car.S=1650;car.Limit=17;w.District="Residential";car.Sim.Push(15);s.Settle(Each);
        s.Cars.Add(new Car{Way=way.Back(),S=way.Length-car.S-170,V=15,Want=16,Kind=EngineKind.Diesel});s.Cars.Add(new Car{Way=way.Back(),S=way.Length-car.S-330,V=15,Want=15});s.Cars.Add(new Car{Way=way.Back(),S=way.Length-car.S-420,V=15,Want=16,Kind=EngineKind.Six});
        s.Run(19,t=>{Each(t);Cut(s,t,0,19);if(t>9)w.GroundRight=t>10&&t<11?Ground.Leaves:Ground.Asphalt;});
        // arriving downtown, window down, the street comes in
        part=2;s.Cars.Clear();s.Walls=Walls.Of("downtown");w.District="Downtown";car.S=way.Length-190;car.Limit=9.5f;car.Sim.Push(9);w.Ear=Ear.Car;s.Settle(Each);
        for(int i=0;i<4;i++)s.Cars.Add(new Car{Way=town.Back(),S=130+i*45,V=8,Want=9,Kind=i==1?EngineKind.Eight:EngineKind.Four});
        s.At(4,()=>w.Ear=Ear.CarOpen);s.At(6,()=>car.StopAt=way.Length-50);w.People=10;s.At(9,()=>w.Indicator=true);s.At(13,()=>w.Horn=true);s.At(13.22f,()=>w.Horn=false);s.At(17,()=>w.EngineOn=false);
        s.Run(19,t=>{Each(t);Cut(s,t,0,19);});
    }
    static void Cut(Stage s,float t,float from,float to)=>s.Fade=Dsp.Sat(MathF.Min((t-from)/.35f,(to-.05f-t)/.5f));

    static void Storm(Stage s){
        var w=s.W;w.District="Woods";var a=s.D.map.Areas.First(q=>q.Id=="woods 6");float x=a.P[0],y=a.P[1];
        var me=new Person{Own=true,Way=new Way(x-30,y,x-10,y+8,x+12,y+4,x+34,y+12,x+50,y+10),V=1.2f,Surface=(q,z)=>"leaves_wet"};s.People.Add(me);
        s.At(5,()=>s.D.Lightning(5200,1.2f));s.At(17,()=>s.D.Lightning(340,-.9f));s.At(21,()=>me.V=0);s.At(29,()=>{me.V=3.3f;me.Gait=Gait.Run;});s.At(38,()=>{me.V=0;s.D.Step("leaves_wet",Gait.Land,1,w.X,w.Y,true);});
        s.At(37.3f,()=>s.D.Step("leaves_wet",Gait.Jump,1,w.X,w.Y,true));s.At(41,()=>s.D.Lightning(1500,2.4f));s.At(52,()=>s.D.Lightning(3900,-2));
        void Each(float t){Air(s,17.1f,8.2f,t,5.2f);Ears(s,me);w.Rain=.75f+.25f*Gusts(t,2);w.Wet=1;w.Canopy=.95f;}
        s.Settle(Each);s.Run(60,Each);
    }
    static void Motorcycle(Stage s){
        // No motorcycle in specs.json yet: 210 kg with rider weight added, 55 kW, six gears, all invented for this scene.
        var w=s.W;w.District="Rural";w.Kind=EngineKind.Twin;w.Ear=Ear.Bike;w.EngineOn=true;w.Idle=1250;w.Redline=9000;w.HornType="motorcycle";
        var way=Route("farm_fields");float at=700,v=0,rpm=1250,shift=0,load=0;int gear=1;float[] g={560,395,310,258,222,198};float want=0;bool settled=false;
        s.At(4,()=>want=23);s.At(27,()=>want=26);s.At(41,()=>want=14);s.At(47,()=>want=25);
        s.At(18,()=>s.Cars.Add(new Car{Way=way.Back(),S=way.Length-at-260,V=20,Want=20,Kind=EngineKind.Six}));s.At(33,()=>s.Cars.Add(new Car{Way=way.Back(),S=way.Length-at-300,V=18,Want=18,Kind=EngineKind.Diesel}));
        void Each(float t){
            Air(s,16.2f,3.4f,t,.2f);float dt=Stage.Dt;
            if(settled){
                float gas=Dsp.Clamp((want+(want>5?1.3f*MathF.Sin(t*.7f)+.5f*MathF.Sin(t*1.9f):0)-v)*.22f,-1,.85f);if(want<1)gas=0;shift-=dt;
                float push=gas>0&&shift<=0?MathF.Min(2300,55000*gas/MathF.Max(v,4)):0,drag=.42f*v*v+60;
                v=MathF.Max(0,v+((push-drag)/290+(gas<0?gas*3.2f:0))*dt);
                float r=v*g[gear-1];if(shift<=0&&r>5000+3200*MathF.Max(0,gas)&&gear<6){gear++;shift=.16f;}else if(shift<=0&&gear>1&&v*g[gear-2]<3600+1500*MathF.Max(0,gas)){gear--;shift=.18f;}
                r=MathF.Max(1250+(gear==1&&gas>0?2200*(1-Dsp.Sat(v/6)):0),v*g[gear-1]);rpm+=(r-rpm)*Dsp.Ease(.05f,dt);load+=((shift>0||gas<0?.02f:gas>0?.15f+.85f*gas:.05f)-load)*Dsp.Ease(.05f,dt);
            }
            at+=v*dt;way.At_(at,out w.X,out w.Y,out w.Heading);w.Rpm=rpm;w.Load=load;w.Speed=v;w.GroundLeft=w.GroundRight=Ground.Asphalt;w.Heavy=.6f;
        }
        s.Settle(Each);settled=true;s.Run(60,Each);
    }
    static void Cafe(Stage s){
        s.Walls=Walls.Of("downtown");var w=s.W;w.District="Downtown";var street=Route("downtown_through");
        var me=new Person{Own=true,Way=new Way(-392.6f,1525,-392.6f,1510,-392.6f,1492,-389.5f,1489.8f,-384,1489.6f,-381,1487),V=1.4f,Surface=(x,y)=>x>-389.7f?"wood":"concrete"};s.People.Add(me);
        for(int i=0;i<5;i++)s.Cars.Add(new Car{Way=(i&1)==0?street:street.Back(),S=(i&1)==0?160+i*38:150+i*48,V=7,Want=8,Kind=i==2?EngineKind.Diesel:EngineKind.Four});
        s.At(26,()=>{for(int i=0;i<4;i++)s.Cars.Add(new Car{Way=(i&1)==0?street:street.Back(),S=100-i*20,V=7,Want=8});});
        bool inside=false;s.At(8,()=>s.D.Lightning(5600,2));
        s.At(35,()=>s.D.Door(-389.7f,1489.8f));s.At(48,()=>s.D.Lightning(4800,-1));
        void Each(float t){
            Air(s,15.4f,4.6f,t,1.1f);Ears(s,me);w.Rain=.55f;w.Wet=1;bool now=w.X>-390.4f;if(now&&!inside){s.D.Door(-389.7f,1489.8f);inside=true;}
            w.Ear=inside?Ear.Room:Ear.Outside;w.Room=inside?"cafe":null;w.People=inside?14:5;w.Talk=.8f;if(me.S>me.Way.Length-.3f)me.V=0;
        }
        s.Settle(Each);inside=false;s.Run(60,Each);
    }
    static void Pond(Stage s){
        var w=s.W;w.District="Waterside";
        var me=new Person{Own=true,Way=new Way(-322,-2868,-316,-2875,-300,-2876,-280,-2870,-262,-2872,-240,-2868),V=1.05f,Surface=(x,y)=>x<-314?"stairs_wood":x>-290&&x<-276?"leaves_dry":"gravel"};s.People.Add(me);
        s.At(23,()=>me.V=0);s.At(48,()=>me.V=1);s.At(9,()=>s.D.Geese(-.6f));s.At(29,()=>s.D.Once("train/horn",220,-3620,5));
        void Each(float t){Air(s,18.5f,1.7f,t,4.4f);Ears(s,me,t>24&&t<48?-.7f:0);w.Canopy=.6f;}
        s.Settle(Each);s.D.TrainGo(-700);s.Run(60,Each);
    }
    sealed class Lot:IGround{public void At(float x,float z,out float height,out Vec normal,out Amherst.Ground surface){height=0;normal=new Vec(0,1,0);surface=z>150&&z<250?Amherst.Ground.Gravel:Amherst.Ground.Asphalt;}}
    static void Hard(Stage s){
        var w=s.W;w.District="Commercial";w.Kind=EngineKind.For("roadster");w.EngineOn=false;w.Ear=Ear.CarOpen;w.HornType="car";
        var sim=new VehicleSim(VehicleTables.Roadster,new Lot());for(int i=0;i<150;i++)sim.Step(0,0,false);
        double owed=0;float gas=0,way=0;bool hand=false;const float X=-2700,Y=3700;
        void Do(float t,float g,float turn,bool h=false)=>s.At(t,()=>{gas=g;way=turn;hand=h;});
        s.At(.8f,()=>w.EngineOn=true);Do(3,.5f,0);Do(3.3f,0,0);Do(4.4f,1,0);Do(9.6f,-1,0);Do(11.2f,0,0);Do(11.6f,.8f,0);Do(17,.7f,.35f);Do(17.8f,.8f,-.3f);Do(18.6f,.8f,0);
        Do(20.5f,.2f,1,true);Do(22.3f,1,.6f);Do(25,.9f,-.4f);Do(26.5f,.9f,0);Do(32,-1,0);Do(33.4f,0,0);Do(35,1,1);Do(39,1,.5f);Do(41,.8f,0);Do(45,.35f,0);Do(49,-1,0);Do(52,0,0);
        s.At(13,()=>w.Horn=true);s.At(13.5f,()=>w.Horn=false);s.At(13.7f,()=>w.Horn=true);s.At(14.6f,()=>w.Horn=false);
        s.At(28.6f,()=>s.D.Bump(.35f));s.At(29.4f,()=>w.Scrape=.7f);s.At(30.5f,()=>w.Scrape=0);s.At(43,()=>s.D.Bump(.9f));s.At(43.1f,()=>w.Scrape=.5f);s.At(43.7f,()=>w.Scrape=0);s.At(48,()=>s.D.Bump(.15f));
        s.At(55.5f,()=>w.EngineOn=false);s.At(56.8f,()=>s.D.Once("car/open_car",w.X,w.Y,1));s.At(57.6f,()=>{w.Ear=Ear.Outside;w.Kind=null;});s.At(58.2f,()=>s.D.Once("car/shut_car",w.X,w.Y,1));
        void Each(float t){
            Air(s,13.3f,3,t,2.9f);float g=gas;if(sim.Speed<1&&gas<0)g=0;
            for(owed+=Stage.Dt;owed>=VehicleSim.Dt;owed-=VehicleSim.Dt)sim.Step(g,way,hand);
            var p=sim.Body.Position;var f=sim.Body.Rotation*new Vec(0,0,1);w.X=X+p.X;w.Y=Y-p.Z;w.Heading=MathF.Atan2(f.X,f.Z);
            Tell(sim,w);sim.Ground.At(p.X,p.Z,out _,out _,out var under);w.GroundLeft=w.GroundRight=under==Amherst.Ground.Gravel?Ground.Gravel:Ground.Asphalt;
        }
        s.Settle(Each);s.Run(60,Each);
    }
    public static void Tell(VehicleSim sim,World w){
        var d=sim.Drive;w.Rpm=d.Box.Rpm;w.Idle=sim.T.Idle;w.Redline=sim.T.Redline;w.Load=d.Braking||d.Box.Cut>0?.03f:Dsp.Sat(MathF.Abs(d.Throttle)*.95f+.05f);w.Speed=sim.Speed;
        float f=0,b=0;for(int i=0;i<4;i++)if(i<2)f=MathF.Max(f,d.Wheels[i].Slide);else b=MathF.Max(b,d.Wheels[i].Slide);w.SlipFront=Dsp.Smooth(f,.9f,8);w.SlipRear=Dsp.Smooth(b,.9f,8);      // metres a second the rubber slides over the ground
        w.Heavy=MathF.Min(2,MathF.Pow(sim.T.Mass/1500,.35f));
    }
}
