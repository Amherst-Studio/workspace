using System;
using System.Collections.Generic;

namespace Amherst.TownSound
{
    // What town/lake/boat/csharp/Skiff.cs knows, copied once per frame. Map metres, y south: Y=-skiff.Y, Vy=-skiff.Vy.
    public struct BoatState
    {
        public bool Live,Aboard,Running;                            // Aboard: the listener sits in it, the live engine plays; else its loops do
        public float X,Y,Heading,Vx,Vy,Vz;                          // Heading in radians
        public float Rpm,Throttle,Thrust,Wet,Aground,Stroke;public int Gear;public bool Rowing;
        public float Trailer;                                       // speed of the trailer under it, m/s
    }

    // The boat and Lake Wyola: water at the hull, propeller, knocks, small waves on the shore and under docks, frogs and loons in their months.
    public sealed partial class Director
    {
        const int BoatKeys=4010,LakeKeys=9000;
        sealed class Call{public int Sound;public float Rate,From,To,First,Last,Near,Far,Clock;public bool Land,Mild;}
        sealed class Dock{public SoundMap.Line Line;public bool Floats;}
        readonly List<SoundMap.Line> shores=new List<SoundMap.Line>();readonly List<Dock> docks=new List<Dock>();readonly List<SoundMap.Point> coves=new List<SoundMap.Point>();readonly List<Call> calls=new List<Call>();
        readonly List<float> coveFirst=new List<float>(),coveLast=new List<float>();
        SoundMap.Area lake;float shoreD=1e9f,shoreX,shoreY,dockD=1e9f,dockX,dockY,lakeD=1e9f;bool dockFloats,afloat;
        int lap,wash,spray,propAir,keel,trailer,slap,bumpDock,oar,rope,calm,windy,underDock,dockCreak,boatStart,boatStop;
        float vf,vs,sf,ss,zf,zs,slapWait,bumpWait,creakWait=5,oarWas,wasAground,air;bool boatWas;
        void ReadLake(string json){
            lap=bank.Id("boat/lap");wash=bank.Id("boat/wash");spray=bank.Id("boat/spray");propAir=bank.Id("boat/prop_air");keel=bank.Id("boat/scrape");trailer=bank.Id("boat/trailer");slap=bank.Id("boat/slap");bumpDock=bank.Id("boat/bump");
            oar=bank.Id("boat/oar");rope=bank.Id("boat/rope");calm=bank.Id("lake/calm");windy=bank.Id("lake/windy");underDock=bank.Id("lake/dock");dockCreak=bank.Id("lake/dock_creak");boatStart=bank.Id("boat/start");boatStop=bank.Id("boat/stop");
            if(json==null)return;
            var m=Json.Map(Json.Read(json));lake=SoundMap.Ring(Json.Nums(m,"outline"));
            foreach(var o in Json.List(m["lines"])){var a=Json.Map(o);var l=SoundMap.ReadLine(a);if(l.Kind=="lake")shores.Add(l);else map.Waters.Add(l);}
            foreach(var o in Json.List(m["docks"])){var a=Json.Map(o);docks.Add(new Dock{Line=SoundMap.ReadLine(a),Floats=Json.Str(a,"kind")=="floating"});}
            foreach(var o in Json.List(m["points"])){
                var a=Json.Map(o);var h=Json.Nums(a,"hours");var n=Json.Nums(a,"months");
                coves.Add(new SoundMap.Point{Id=Json.Str(a,"id"),Index=bank.Id(Json.Str(a,"sound")),X=Json.Num(a,"x"),Y=Json.Num(a,"y"),H=Json.Num(a,"h"),Gain=Json.Num(a,"gain"),From=h!=null?h[0]:0,To=h!=null?h[1]:24});
                coveFirst.Add(n!=null?n[0]:1);coveLast.Add(n!=null?n[1]:13);
            }
            foreach(var o in Json.List(m["calls"])){
                var a=Json.Map(o);var h=Json.Nums(a,"hours");var n=Json.Nums(a,"months");
                calls.Add(new Call{Sound=bank.Id(Json.Str(a,"sound")),Rate=Json.Num(a,"per_minute")/60,From=h[0],To=h[1],First=n[0],Last=n[1],Near=Json.Num(a,"near"),Far=Json.Num(a,"far"),Land=a.ContainsKey("land"),Mild=a.ContainsKey("mild"),Clock=r.Wait(1)});
            }
        }
        // 1 in these months, soft for a week at both ends. 10.5 is the middle of October.
        public static float Season(float month,float first,float last)=>first<=1&&last>=13?1:Dsp.Smooth(month,first-.12f,first+.12f)*(1-Dsp.Smooth(month,last-.12f,last+.12f));
        static bool Boxed(SoundMap.Line l,float x,float y,float grow)=>x>l.X0-grow&&x<l.X1+grow&&y>l.Y0-grow&&y<l.Y1+grow;
        // four times a second
        void NearWater(){
            shoreD=dockD=lakeD=1e9f;afloat=false;if(lake==null)return;var w=world;
            if(w.X<lake.X0-500||w.X>lake.X1+500||w.Y<lake.Y0-500||w.Y>lake.Y1+500)return;
            afloat=SoundMap.Inside(lake,w.X,w.Y)>=1;lakeD=afloat?0:1e9f;
            foreach(var l in shores){if(!Boxed(l,w.X,w.Y,500))continue;float d=SoundMap.Nearest(l,w.X,w.Y,out float x,out float y,out _);lakeD=MathF.Min(lakeD,d);if(d<shoreD){shoreD=d;shoreX=x;shoreY=y;}}
            foreach(var k in docks){if(!Boxed(k.Line,w.X,w.Y,26))continue;float d=SoundMap.Nearest(k.Line,w.X,w.Y,out float x,out float y,out _);if(d<dockD){dockD=d;dockX=x;dockY=y;dockFloats=k.Floats;}}
        }
        void Lake(float dt){
            var w=world;if(w.Ear==Ear.Room||lakeD>500)return;
            float now=w.Wind*(.55f+.9f*w.Gust);
            creakWait-=dt*Dsp.Smooth(now,.8f,6);
            if(dockD<20&&creakWait<=0){creakWait=r.Range(1.2f,7)*(dockFloats?1:1.8f);Once(dockFloats&&r.Unit()<.3f?rope:dockCreak,dockX,dockY,.2f,r.Range(-6,0)+5*Dsp.Smooth(now,3,9),0,r.Range(.9f,1.1f));}
            foreach(var c in calls){
                float rate=c.Rate*Season(w.Month,c.First,c.Last)*Dsp.Hours(w.Hour,c.From,c.To)*(1-Dsp.Sat(w.Rain*3))*(1-.7f*Dsp.Smooth(now,4,9))*(1-.8f*lullNow);
                if(c.Mild)rate*=.35f+Dsp.Sat(w.Wet*2);                     // an autumn peeper calls after warm rain rather than in dry cold
                if((c.Clock-=dt*rate)>0)continue;
                c.Clock=r.Wait(1);
                for(int i=0;i<8;i++){
                    float a=r.Range(0,6.2832f),d=r.Range(c.Near,c.Far),x=w.X+MathF.Sin(a)*d,y=w.Y-MathF.Cos(a)*d;
                    if(SoundMap.Inside(lake,x,y)>=1==c.Land)continue;
                    Once(c.Sound,x,y,.3f,r.Range(-3,2),0,r.Range(.97f,1.03f));break;
                }
            }
        }
        void CollectLake(){
            var w=world;if(lakeD>500)return;
            float now=w.Wind*(.55f+.9f*w.Gust),rough=Dsp.Smooth(now,1.6f,5);
            if(shoreD<85){
                if(rough<.98f)Add(LakeKeys,calm,shoreX,shoreY,0,20*MathF.Log10(1-rough+1e-3f),1);
                if(rough>.03f)Add(LakeKeys+1,windy,shoreX,shoreY,0,20*MathF.Log10(rough)+10*MathF.Log10(MathF.Max(now,1)/6),1);
            }
            if(dockD<25)Add(LakeKeys+2,underDock,dockX,dockY,0,-7+13*Dsp.Smooth(now,.5f,7),1);
            for(int i=0;i<coves.Count;i++){
                var p=coves[i];var s=bank.Sounds[p.Index];float dx=p.X-w.X,dy=p.Y-w.Y;if(dx*dx+dy*dy>s.Reach*s.Reach)continue;
                float open=Season(w.Month,coveFirst[i],coveLast[i])*(p.To-p.From>=24?1:Dsp.Hours(w.Hour,p.From,p.To));if(open<.02f)continue;
                Add(LakeKeys+10+i,p.Index,p.X,p.Y,p.H,p.Gain+20*MathF.Log10(open),1);
            }
        }
        // The propeller has air: it turns fast, is asked to push, and hardly does.
        public static bool Airy(in BoatState b)=>b.Running&&b.Gear!=0&&b.Rpm>2600&&b.Throttle>.3f&&MathF.Abs(b.Thrust)<.03f*Bollard(b.Rpm);
        static float Bollard(float rpm){float n=rpm/60/2.08f;return .416f*1000*n*n*.001464f;}     // N at rest: Kt0 * water * n^2 * D^4 of SkiffTable
        void Boat(float dt){
            ref var b=ref world.Boat;var w=world;
            if(!b.Live){if(boatWas&&w.Kind==EngineKind.Outboard){w.Kind=null;w.EngineOn=false;w.Speed=0;w.Grounded=true;}boatWas=false;return;}
            float sin=MathF.Sin(b.Heading),cos=MathF.Cos(b.Heading),ahead=b.Vx*sin-b.Vy*cos,side=b.Vx*cos+b.Vy*sin,speed=MathF.Sqrt(b.Vx*b.Vx+b.Vy*b.Vy);
            if(!boatWas){vf=vs=ahead;sf=ss=side;zf=zs=b.Vz;oarWas=b.Stroke;wasAground=b.Aground;air=0;}
            boatWas=true;
            if(b.Aboard){w.Kind=EngineKind.Outboard;w.EngineOn=b.Running;w.Rpm=b.Rpm;w.Load=b.Throttle*(b.Gear==0?.35f:1)*(1-.45f*air);w.Idle=900;w.Redline=5800;w.Speed=speed;w.Grounded=false;w.SlipFront=w.SlipRear=w.Scrape=0;}
            // A blow is a jump in speed: the last hundredths of a second against the last tenth, along and across the boat, so that a bend is none.
            float a=Dsp.Ease(.02f,dt),c=Dsp.Ease(.1f,dt);
            vf+=(ahead-vf)*a;vs+=(ahead-vs)*c;sf+=(side-sf)*a;ss+=(side-ss)*c;zf+=(b.Vz-zf)*a;zs+=(b.Vz-zs)*c;
            slapWait-=dt;bumpWait-=dt;
            float up=zf-zs,hit=MathF.Sqrt((vf-vs)*(vf-vs)+(sf-ss)*(sf-ss));
            if(up>.13f&&speed>2.2f&&slapWait<=0){slapWait=.28f;float k=Dsp.Sat((up-.1f)/.22f);Once(slap,b.X+sin*1.2f,b.Y-cos*1.2f,.1f,-13+15*k+6*Dsp.Smooth(speed,2.5f,6),0,r.Range(.93f,1.07f));}
            // Waves shake it as much as a soft landing does. A landing pushes it away from the dock; elsewhere only a hard blow counts.
            bool lands=false;
            if(dockD<3.5f&&hit>.08f){
                float away=(b.X-dockX)*cos+(b.Y-dockY)*sin>0?1:-1;lands=(sf-ss)*away>.08f;
            }
            if((lands||hit>.3f)&&bumpWait<=0&&b.Aground<=30){bumpWait=.7f;Knock(Dsp.Sat(hit/.4f));}
            wasAground=b.Aground;
            if(b.Rowing&&b.Stroke<oarWas-.3f){Once(oar,b.X-cos*1.1f,b.Y-sin*1.1f,.2f,r.Range(-2,1));Once(oar,b.X+cos*1.1f,b.Y+sin*1.1f,.2f,r.Range(-3,0),.03f,r.Range(.95f,1.05f));}
            oarWas=b.Stroke;
            air+=((Airy(b)?1:0)-air)*Dsp.Ease(.07f,dt);
        }
        // The boat against a dock, a post or another boat, strength 0..1. Comes by itself from the speed; call it for what the core does not know.
        public void Knock(float strength)=>Once(bumpDock,world.Boat.X,world.Boat.Y,.4f,-10+12*strength,0,r.Range(.93f,1.07f));
        void CollectBoat(){
            ref var b=ref world.Boat;if(!b.Live)return;var w=world;
            float sin=MathF.Sin(b.Heading),cos=MathF.Cos(b.Heading),speed=MathF.Sqrt(b.Vx*b.Vx+b.Vy*b.Vy),now=w.Wind*(.55f+.9f*w.Gust),wet=Dsp.Sat(b.Wet*5);
            float still=(1-Dsp.Smooth(speed,.7f,2.4f))*wet;
            if(still>.03f)Add(BoatKeys,lap,b.X+sin,b.Y-cos,0,20*MathF.Log10(still)+12*MathF.Log10((.5f+now)/3),1);
            if(speed>.5f&&wet>.1f)Add(BoatKeys+1,wash,b.X-sin*.6f,b.Y+cos*.6f,0,28*MathF.Log10(MathF.Min(speed,9)/6),.84f+.03f*speed);
            float sheet=Dsp.Smooth(speed,2.8f,5.8f);
            if(sheet>.03f)Add(BoatKeys+2,spray,b.X+cos*1.3f,b.Y+sin*1.3f,0,20*MathF.Log10(sheet),.96f+.01f*speed);
            if(air>.03f)Add(BoatKeys+3,propAir,b.X-sin*2.1f,b.Y+cos*2.1f,0,20*MathF.Log10(air),Dsp.Clamp(b.Rpm/4740,.5f,1.5f));     // the loop turns 38 times a second: 4740 rpm behind the gear
            if(b.Aground>30&&speed>.05f)Add(BoatKeys+4,keel,b.X,b.Y,0,14*MathF.Log10(MathF.Min(speed,3))+4*MathF.Log10(MathF.Min(b.Aground,900)/300),.8f+.2f*MathF.Min(speed,2));
            if(b.Trailer>.05f)Add(BoatKeys+5,trailer,b.X,b.Y,.4f,16*MathF.Log10(MathF.Min(b.Trailer,8)/1.5f),.8f+.1f*MathF.Min(b.Trailer,4));
            if(!b.Aboard&&b.Running){float d=Dist(b.X,b.Y)+.01f;Motor(BoatKeys+6,EngineKind.Outboard,b.Rpm,b.Throttle*(b.Gear==0?.35f:1),0,b.X-sin*1.9f,b.Y+cos*1.9f,343/(343+((b.X-w.X)*b.Vx+(b.Y-w.Y)*b.Vy)/d));}
        }
    }
}
