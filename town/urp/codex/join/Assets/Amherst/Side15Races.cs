using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;

// Six street races on real roads. Digit 8 starts one at its gate, 9 leaves it.
namespace Amherst
{
    public sealed partial class Side15Host
    {
        const int Side15RaceCount=6,Side15RivalCount=3,Side15GateMax=16;
        static readonly string[] Side15RaceName={
            "Mill River sprint","South East loop","Night lantern run","Russell Street dash","Campus ring","Pleasant Street sprint"
        };
        static readonly int[] Side15RacePrize={180,220,260,300,240,200};

        bool side15RaceOn,side15RaceBuilt;
        int side15Race=-1,side15RaceGate,side15RacePlace,side15NearRace=-1;
        float side15RaceClock,side15RaceCount,side15RaceBestShown;
        readonly List<Vector2>[] side15RacePath=new List<Vector2>[Side15RaceCount];
        readonly Vector2[] side15RaceStart=new Vector2[Side15RaceCount];
        readonly float[] side15RaceHead=new float[Side15RaceCount];
        readonly bool[] side15RaceNight=new bool[Side15RaceCount];
        readonly bool[] side15RaceLoop=new bool[Side15RaceCount];
        readonly Vector2[] side15Gate=new Vector2[Side15GateMax];
        readonly float[] side15GateHead=new float[Side15GateMax];
        int side15GateCount;
        readonly Side15Rival[] side15Rival=new Side15Rival[Side15RivalCount];
        string side15RaceLine="",side15RaceSub="";
        int side15RaceStamp=-1;
        Material side15ArchMat;
        Material side15FleetGlass,side15FleetAlloy;
        readonly Material[] side15FleetPaint=new Material[6];
        readonly Mesh[] side15FleetPane=new Mesh[6],side15FleetTire=new Mesh[6];
        readonly float[] side15FleetRadius=new float[6],side15FleetTrack=new float[6],side15FleetFront=new float[6],side15FleetBack=new float[6];
        bool side15FleetReady,side15PlayProbe;

        sealed class Side15Rival
        {
            public Vector2 map,forward;
            public float speed,travel,along,wasSpeed;
            public int gate,shape,paint;
            public bool done;
        }

        void Side15RacesStart(Homecoming game){
            for(int i=0;i<Side15RivalCount;i++)side15Rival[i]=new Side15Rival();
            for(int i=0;i<Side15RaceCount;i++)side15RacePath[i]=new List<Vector2>(160);
            Side15MakeArchMat();
            Side15MakeFleetLook();
            Side15BuildRaces(game);
            if(side15Probe)side15Probed=true;
        }

        void Side15BuildRaces(Homecoming game){
            var data=game.TownData;
            if(data==null||data.roads==null)return;
            Vector2 russell=Side15RoadPoint(data,"Russell",new Vector2(-3307,3814));
            Vector2 campus=Side15RoadPoint(data,"Massachusetts",new Vector2(-1155,83));
            Vector2 pleasant=Side15RoadPoint(data,"Pleasant",new Vector2(-400,1500));
            Vector2 mill=Side15RoadPoint(data,"Mill",new Vector2(-250,-400));
            Vector2 south=Side15RoadPoint(data,"South East",new Vector2(200,-200));
            Vector2 east=Side15RoadPoint(data,"East Pleasant",new Vector2(80,-900));
            Side15FillSprint(game,0,mill,mill+new Vector2(420,-180),false,false);
            Side15FillLoop(game,1,south,south+new Vector2(260,40),south+new Vector2(80,-240));
            Side15FillSprint(game,2,pleasant,pleasant+new Vector2(40,-520),true,false);
            Side15FillSprint(game,3,russell,russell+new Vector2(780,220),false,false);
            Side15FillLoop(game,4,campus,campus+new Vector2(220,80),campus+new Vector2(-40,240));
            Side15FillSprint(game,5,east,east+new Vector2(-80,-460),false,false);
            side15RaceBuilt=true;
        }

        static Vector2 Side15RoadPoint(WorldData data,string token,Vector2 fallback){
            float best=float.PositiveInfinity;Vector2 found=fallback;bool hit=false;
            for(int i=0;i<data.roads.Length;i++){
                var road=data.roads[i];
                if(road==null||road.name==null||road.points==null||road.points.Length<2)continue;
                if(road.name.IndexOf(token,System.StringComparison.OrdinalIgnoreCase)<0)continue;
                var p=road.points[road.points.Length/2];
                float d=(p-fallback).sqrMagnitude;
                if(d<best){best=d;found=p;hit=true;}
            }
            if(hit)return found;
            // Longest road of a useful class, nearest the fallback.
            for(int i=0;i<data.roads.Length;i++){
                var road=data.roads[i];
                if(road==null||road.points==null||road.points.Length<4||road.type<2)continue;
                var p=road.points[road.points.Length/2];
                float d=(p-fallback).sqrMagnitude;
                if(d<best){best=d;found=p;}
            }
            return found;
        }

        void Side15FillSprint(Homecoming game,int race,Vector2 a,Vector2 b,bool night,bool loop){
            var path=side15RacePath[race];path.Clear();
            Side15AppendRoute(game,path,a,b);
            if(path.Count<2){path.Add(a);path.Add(b);}
            side15RaceStart[race]=path[0];
            side15RaceHead[race]=path.Count>1?WorldData.Heading(path[1]-path[0]):0;
            side15RaceNight[race]=night;side15RaceLoop[race]=loop;
        }

        void Side15FillLoop(Homecoming game,int race,Vector2 a,Vector2 b,Vector2 c){
            var path=side15RacePath[race];path.Clear();
            Side15AppendRoute(game,path,a,b);
            Side15AppendRoute(game,path,b,c);
            Side15AppendRoute(game,path,c,a);
            if(path.Count<2){path.Add(a);path.Add(b);path.Add(c);path.Add(a);}
            side15RaceStart[race]=path[0];
            side15RaceHead[race]=path.Count>1?WorldData.Heading(path[1]-path[0]):0;
            side15RaceNight[race]=false;side15RaceLoop[race]=true;
        }

        static void Side15AppendRoute(Homecoming game,List<Vector2> path,Vector2 from,Vector2 to){
            var leg=game.RouteBetween(from,to);
            if(leg==null||leg.Count==0){if(path.Count==0)path.Add(from);path.Add(to);return;}
            int start=path.Count>0?1:0;
            for(int i=start;i<leg.Count&&path.Count<220;i++)path.Add(leg[i]);
        }

        void Side15RaceTryStart(Homecoming game){
            if(side15RaceOn||side15JobOn)return;
            if(game.Side15Walking){return;}
            int near=Side15NearestRace(game.Side15Player,22);
            if(near<0)return;
            if(Mathf.Abs(game.Side15Speed)>3.5f){game.Side15Tell("Stop at the gate to start");return;}
            Side15RaceBegin(game,near);
        }

        int Side15NearestRace(Vector2 map,float reach){
            int best=-1;float score=reach*reach;
            for(int i=0;i<Side15RaceCount;i++){
                if(side15RacePath[i]==null||side15RacePath[i].Count<2)continue;
                float d=(map-side15RaceStart[i]).sqrMagnitude;
                if(d<score){score=d;best=i;}
            }
            return best;
        }

        void Side15RaceBegin(Homecoming game,int race){
            side15Race=race;side15RaceOn=true;side15RaceGate=1;side15RaceClock=0;side15RaceCount=3.2f;side15RacePlace=1;
            if(side15RaceNight[race])Valley.RequestHour(21.4f,true);
            Side15LayGates(race);
            var path=side15RacePath[race];
            var ahead=WorldData.Direction(side15RaceHead[race]);
            var side=new Vector2(-ahead.y,ahead.x);
            // Chase camera looks forward, so the grid sits beside and ahead of the player.
            float[] gridAhead={7.4f,7.4f,12.2f};
            float[] gridSide={-2.7f,2.7f,0f};
            var stand=game.Side15Player;
            for(int i=0;i<Side15RivalCount;i++){
                var r=side15Rival[i];
                r.map=stand+ahead*gridAhead[i]+side*gridSide[i];
                r.forward=ahead;r.speed=0;r.wasSpeed=0;r.travel=0;r.along=Side15Along(path,r.map);r.gate=1;r.done=false;
                r.shape=(race+i)%6;r.paint=i;
            }
            Side15ChimePlay(side15RaceClip,.5f);
            game.Side15Tell(Side15RaceName[race]);game.Coop16RaceStarted(race);
            side15RaceStamp=-1;
        }

        void Side15LayGates(int race){
            side15GateCount=0;
            var path=side15RacePath[race];
            if(path==null||path.Count<2)return;
            float walked=0,next=0;
            side15Gate[0]=path[0];side15GateHead[0]=WorldData.Heading(path[1]-path[0]);side15GateCount=1;
            for(int i=1;i<path.Count&&side15GateCount<Side15GateMax;i++){
                walked+=Vector2.Distance(path[i-1],path[i]);
                if(walked>=next+90||i==path.Count-1){
                    side15Gate[side15GateCount]=path[i];
                    side15GateHead[side15GateCount]=WorldData.Heading(path[i]-path[i-1]);
                    side15GateCount++;
                    next=walked;
                }
            }
        }

        void Side15RaceClear(bool told){
            if(told&&side15RaceOn&&side15Game!=null)side15Game.Side15Tell("Race left");
            side15RaceOn=false;side15Race=-1;side15RaceCount=0;side15GateCount=0;
            side15RaceLine="";side15RaceStamp=-1;
        }

        void Side15RacesTick(Homecoming game,float dt){
            side15NearRace=game.Side15Walking?-1:Side15NearestRace(game.Side15Player,28);
            if(!side15RaceOn||side15Race<0||dt<=0){Side15RaceText();return;}
            if(game.Side15Walking){Side15RaceClear(true);return;}
            if(Side15HitHard(game)){Side15RaceClear(false);game.Side15Tell("The race ends with the wreck");return;}
            if(side15RaceCount>0){
                side15RaceCount-=dt;
                Side15RaceText();
                return;
            }
            side15RaceClock+=dt;
            Side15DriveRivals(game,dt);
            var here=game.Side15Player;
            if(side15RaceGate<side15GateCount&&(here-side15Gate[side15RaceGate]).sqrMagnitude<14*14){
                side15RaceGate++;
                Side15ChimePlay(side15Chime,.3f);
            }
            side15RacePlace=1;
            float mine=Side15Along(side15RacePath[side15Race],here);
            for(int i=0;i<Side15RivalCount;i++)if(!side15Rival[i].done&&side15Rival[i].along>mine+2)side15RacePlace++;
            game.Coop16RacePlace(side15Race,side15RaceGate,mine,ref side15RacePlace);
            if(side15RaceGate>=side15GateCount)Side15RaceFinish(game);
            Side15RaceText();
        }

        void Side15DriveRivals(Homecoming game,float dt){
            var path=side15RacePath[side15Race];
            if(path==null||path.Count<2||game.Coop16Racing(side15Race))return;
            var data=game.TownData;
            for(int n=0;n<Side15RivalCount;n++){
                var r=side15Rival[n];
                if(r.done)continue;
                int look=Side15NearestIndex(path,r.map);
                int aim=Mathf.Min(path.Count-1,look+2);
                var target=path[aim];
                var to=target-r.map;
                float want=16+n*1.1f;
                if(side15Race==3)want+=4;
                if(side15RaceNight[side15Race])want-=1.5f;
                if(data!=null&&data.controls!=null&&game.RoadNear(r.map,out var road)){
                    int mph=data.controls.Speed(road.id,r.map,r.forward);
                    if(mph>0)want=Mathf.Min(want,mph*.44704f*1.05f);
                }
                if(aim+1<path.Count){
                    float bend=Mathf.Abs(Mathf.DeltaAngle(WorldData.Heading(path[aim]-r.map)*Mathf.Rad2Deg,WorldData.Heading(path[aim+1]-path[aim])*Mathf.Rad2Deg))*Mathf.Deg2Rad;
                    if(bend>.28f)want=Mathf.Min(want,7.5f+Vector2.Distance(r.map,path[aim])*.35f);
                }
                r.wasSpeed=r.speed;
                r.speed=Mathf.MoveTowards(r.speed,want,(want<r.speed?14:7)*dt);
                if(to.sqrMagnitude>.04f){
                    float facing=WorldData.Heading(r.forward);
                    float turn=Mathf.DeltaAngle(facing*Mathf.Rad2Deg,WorldData.Heading(to)*Mathf.Rad2Deg)*Mathf.Deg2Rad;
                    float rate=Mathf.Lerp(3.2f,1.5f,Mathf.Clamp01(r.speed/28))*dt;
                    facing+=Mathf.Clamp(turn,-rate,rate);
                    r.forward=WorldData.Direction(facing);
                }
                var next=r.map+r.forward*(r.speed*dt);
                r.travel+=Vector2.Distance(r.map,next);
                r.map=next;
                r.along=Side15Along(path,r.map);
                if(r.gate<side15GateCount&&(r.map-side15Gate[r.gate]).sqrMagnitude<16*16)r.gate++;
                if(r.gate>=side15GateCount||r.along>Side15PathLength(path)-8)r.done=true;
            }
        }

        void Side15RaceFinish(Homecoming game){
            int place=side15RacePlace;
            int race=side15Race;
            float time=side15RaceClock;
            if(side15Best[race]<=0||time<side15Best[race])side15Best[race]=time;
            int pay=place==1?Side15RacePrize[race]:place==2?Side15RacePrize[race]/2:place==3?Side15RacePrize[race]/4:20;
            Side15Pay(game,pay,"race");game.Coop16RaceFinished(race);
            if(place==1&&side15RaceWon[race]==0){side15RaceWon[race]=1;side15RaceWins++;}
            Side15ChimePlay(side15RaceClip,.6f);
            game.Side15Tell((place==1?"Won  $":"Finished  $")+pay+"   "+Side15Clock(time));
            Side15RaceClear(false);
        }

        static float Side15Along(List<Vector2> path,Vector2 map){
            if(path==null||path.Count<2)return 0;
            float walked=0,best=float.PositiveInfinity,along=0;
            for(int i=1;i<path.Count;i++){
                var a=path[i-1];var ab=path[i]-a;
                float len=ab.magnitude;
                float t=len>1e-4f?Mathf.Clamp01(Vector2.Dot(map-a,ab)/(len*len)):0;
                var q=a+ab*t;
                float d=(q-map).sqrMagnitude;
                if(d<best){best=d;along=walked+len*t;}
                walked+=len;
            }
            return along;
        }

        static float Side15PathLength(List<Vector2> path){
            float n=0;if(path==null)return 0;
            for(int i=1;i<path.Count;i++)n+=Vector2.Distance(path[i-1],path[i]);
            return n;
        }

        static int Side15NearestIndex(List<Vector2> path,Vector2 map){
            int best=0;float score=float.PositiveInfinity;
            for(int i=0;i<path.Count;i++){
                float d=(path[i]-map).sqrMagnitude;
                if(d<score){score=d;best=i;}
            }
            return best;
        }

        static string Side15Clock(float seconds){
            int s=Mathf.Max(0,Mathf.FloorToInt(seconds));
            int cs=Mathf.FloorToInt((seconds-s)*100);
            return (s/60)+":"+(s%60).ToString("00")+"."+cs.ToString("00");
        }

        void Side15RaceText(){
            int stamp=side15RaceOn?(Mathf.FloorToInt(side15RaceClock*10)+side15RaceGate*1000+side15RacePlace*100000+(int)(side15RaceCount*10)*1000000):side15NearRace+7;
            if(stamp==side15RaceStamp)return;
            side15RaceStamp=stamp;
            if(side15RaceOn){
                if(side15RaceCount>0){
                    int n=Mathf.CeilToInt(side15RaceCount);
                    side15RaceLine=n>3?"READY":n.ToString();
                    side15RaceSub=Side15RaceName[side15Race];
                }else{
                    side15RaceLine=side15RacePlace+(side15RacePlace==1?"st":side15RacePlace==2?"nd":side15RacePlace==3?"rd":"th")+"   "+Side15Clock(side15RaceClock);
                    side15RaceSub="Gate "+Mathf.Min(side15RaceGate,side15GateCount)+" / "+side15GateCount+"    9 leaves";
                }
            }else if(side15NearRace>=0){
                side15RaceLine=Side15RaceName[side15NearRace];
                float best=side15Best[side15NearRace];
                side15RaceSub=best>0?("8 starts    best "+Side15Clock(best)):"8 starts the race";
            }else{side15RaceLine="";side15RaceSub="";}
        }

        void Side15DrawRivals(){
            if(!side15RaceOn||side15Game==null||side15Game.TownData==null||side15Game.Coop16Racing(side15Race))return;
            var data=side15Game.TownData;
            Side15MakeFleetLook();
            for(int i=0;i<Side15RivalCount;i++){
                var r=side15Rival[i];
                var pos=data.World(r.map,.02f);
                if(!Valley.Visible(pos,8))continue;
                var rot=data.Orientation(r.map,WorldData.Heading(r.forward));
                var pose=Matrix4x4.TRS(pos,rot,Vector3.one);
                int shape=r.shape%6,paint=r.paint%3;
                var shell=side15Game.Side15Shell(shape);
                bool braking=r.speed+0.35f<r.wasSpeed||r.speed<1.2f;
                var body=side15FleetPaint[paint+(braking?3:0)];
                if(body==null)body=side15Paint[paint];
                if(shell!=null)Side15Put(shell,body,pose);
                else Side15Put(side15Cube,side15Paint[paint],Matrix4x4.TRS(pos+Vector3.up*.6f,rot,new Vector3(1.8f,1.1f,4.4f)));
                if(side15FleetGlass!=null&&side15FleetPane[shape]!=null)Side15Put(side15FleetPane[shape],side15FleetGlass,pose);
                Side15FleetWheels(shape,pose,rot,r.travel);
            }
        }

        void Side15FleetWheels(int shape,Matrix4x4 pose,Quaternion rot,float travel){
            var tire=side15FleetTire[shape];
            var alloy=side15FleetAlloy!=null?side15FleetAlloy:side15WheelMat;
            if(tire==null||alloy==null){
                var pos=pose.GetColumn(3);
                Side15WheelAt(pos,rot,new Vector3(.78f,.34f,1.35f),travel);
                Side15WheelAt(pos,rot,new Vector3(-.78f,.34f,1.35f),travel);
                Side15WheelAt(pos,rot,new Vector3(.78f,.34f,-1.35f),travel);
                Side15WheelAt(pos,rot,new Vector3(-.78f,.34f,-1.35f),travel);
                return;
            }
            float radius=Mathf.Max(.12f,side15FleetRadius[shape]);
            var spin=Quaternion.AngleAxis(travel/radius*Mathf.Rad2Deg,Vector3.right);
            for(int wheel=0;wheel<4;wheel++){
                bool right=wheel%2==0;
                var center=new Vector3(right?side15FleetTrack[shape]:-side15FleetTrack[shape],radius,wheel<2?-side15FleetFront[shape]:-side15FleetBack[shape]);
                var turn=right?spin:spin*Quaternion.Euler(0,180,0);
                Side15Put(tire,alloy,pose*Matrix4x4.TRS(center,turn,Vector3.one));
            }
        }

        void Side15WheelAt(Vector3 pos,Quaternion rot,Vector3 local,float travel){
            var spin=rot*Quaternion.Euler(travel/.34f*Mathf.Rad2Deg,0,0);
            Side15Put(side15Wheel,side15WheelMat,Matrix4x4.TRS(pos+rot*local,spin,Vector3.one));
        }

        void Side15DrawGates(){
            if(side15Game==null||side15Game.TownData==null)return;
            var data=side15Game.TownData;
            if(side15RaceOn){
                int g=Mathf.Clamp(side15RaceGate,0,Mathf.Max(0,side15GateCount-1));
                if(side15GateCount>0)Side15ArchAt(data,side15Gate[g],side15GateHead[g]);
                if(side15RaceGate>0)Side15ArchAt(data,side15Gate[0],side15GateHead[0]);
            }else{
                for(int i=0;i<Side15RaceCount;i++){
                    if(side15RacePath[i]==null||side15RacePath[i].Count<2)continue;
                    if((Valley.PlayerMap-side15RaceStart[i]).sqrMagnitude>180*180)continue;
                    Side15ArchAt(data,side15RaceStart[i],side15RaceHead[i]);
                }
            }
        }

        void Side15MakeArchMat(){
            if(side15ArchMat!=null)return;
            side15ArchMat=Valley.NewMaterial("LitEmissive");
            if(side15ArchMat==null)return;
            side15ArchMat.SetColor("_BaseColor",new Color(.16f,.38f,.36f));
            LitGlow.Set(side15ArchMat,new Color(.18f,.52f,.48f)*36f);
            side15ArchMat.SetFloat("_Smoothness",.28f);
        }

        void Side15ArchAt(WorldData data,Vector2 map,float heading){
            var pos=data.World(map,0);
            if(!Valley.Visible(pos+Vector3.up*2,8))return;
            Side15MakeArchMat();
            var rot=data.Orientation(map,heading);
            var glow=side15ArchMat!=null?side15ArchMat:side15Glow;
            var mesh=side15Cube!=null?side15Cube:side15Arch;
            if(mesh==side15Arch){
                Side15Put(mesh,glow,Matrix4x4.TRS(pos,rot,new Vector3(.32f,.82f,.32f)));
                return;
            }
            // Thin posts and a slim lintel, drawn as unit cubes.
            Side15Put(mesh,glow,Matrix4x4.TRS(pos+rot*new Vector3(-3.25f,1.72f,0),rot,new Vector3(.11f,3.44f,.11f)));
            Side15Put(mesh,glow,Matrix4x4.TRS(pos+rot*new Vector3(3.25f,1.72f,0),rot,new Vector3(.11f,3.44f,.11f)));
            Side15Put(mesh,glow,Matrix4x4.TRS(pos+rot*new Vector3(0,3.38f,0),rot,new Vector3(6.62f,.10f,.11f)));
        }

        void Side15MakeFleetLook(){
            if(side15FleetReady)return;
            side15FleetReady=true;
            var glassSrc=Resources.Load<Material>("AutoGlass");
            if(glassSrc!=null)side15FleetGlass=new Material(glassSrc){name="side15 race glass"};
            side15FleetAlloy=Valley.NewMaterial("Lit");
            if(side15FleetAlloy!=null){side15FleetAlloy.SetColor("_BaseColor",new Color(.07f,.07f,.075f));side15FleetAlloy.SetFloat("_Smoothness",.35f);}
            var src=Resources.Load<TextAsset>("Afterhours/Cars/Traffic");
            var finish=Resources.Load<Material>("AutoFinish");
            if(src==null||finish==null)return;
            try{
                using(var input=new BinaryReader(new MemoryStream(src.bytes))){
                    if(input.ReadUInt32()!=0x32524143)return;
                    int entries=input.ReadInt32(),stock=input.ReadInt32();
                    if(entries<4||stock<1)return;
                    var baseColors=new Color32[entries];
                    var mask=new Color32[entries];
                    for(int i=0;i<entries;i++){
                        baseColors[i]=new Color32(input.ReadByte(),input.ReadByte(),input.ReadByte(),255);
                        mask[i]=new Color32(input.ReadByte(),input.ReadByte(),0,input.ReadByte());
                    }
                    var lights=new Color32[entries];var brakes=new Color32[entries];
                    for(int i=0;i<entries;i++)lights[i]=brakes[i]=new Color32(0,0,0,255);
                    lights[entries-2]=brakes[entries-2]=new Color32(168,160,146,255);
                    lights[entries-1]=new Color32(19,0,0,255);brakes[entries-1]=new Color32(255,3,1,255);
                    for(int j=0;j<stock;j++){input.ReadByte();input.ReadByte();input.ReadByte();}
                    Color[] rival={new Color(.72f,.18f,.14f),new Color(.16f,.28f,.62f),new Color(.82f,.74f,.28f)};
                    var maskTex=Side15FleetTable(mask,true);
                    var lampTex=Side15FleetTable(lights,true);
                    var brakeTex=Side15FleetTable(brakes,true);
                    for(int p=0;p<3;p++){
                        var cells=(Color32[])baseColors.Clone();
                        cells[0]=rival[p];
                        var palette=Side15FleetTable(cells,false);
                        side15FleetPaint[p]=Side15FleetPaintMat(finish,palette,maskTex,lampTex);
                        side15FleetPaint[p+3]=Side15FleetPaintMat(finish,palette,maskTex,brakeTex);
                    }
                    for(int i=0;i<6;i++){
                        input.ReadSingle();input.ReadSingle();
                        side15FleetRadius[i]=input.ReadSingle();
                        side15FleetTrack[i]=input.ReadSingle();
                        side15FleetFront[i]=input.ReadSingle();
                        side15FleetBack[i]=input.ReadSingle();
                        for(int k=0;k<3;k++){
                            Side15FleetSkip(input);
                            var pane=Side15FleetMesh(input,entries,true,"side15 pane "+i+"/"+k,k==0);
                            var tire=Side15FleetMesh(input,entries,false,"side15 tire "+i+"/"+k,k==0);
                            if(k==0){side15FleetPane[i]=pane;side15FleetTire[i]=tire;}
                        }
                    }
                }
            }catch(System.Exception){}
        }

        static Texture2D Side15FleetTable(Color32[] cells,bool linear){
            var tex=new Texture2D(cells.Length,1,TextureFormat.RGBA32,false,linear){filterMode=FilterMode.Point,wrapMode=TextureWrapMode.Clamp};
            tex.SetPixels32(cells);tex.Apply(false,true);return tex;
        }

        static Material Side15FleetPaintMat(Material template,Texture2D palette,Texture2D mask,Texture2D lamps){
            var paint=new Material(template){enableInstancing=true};
            paint.SetTexture("_BaseMap",palette);
            paint.SetTexture("_MetallicGlossMap",mask);
            paint.SetTexture("_OcclusionMap",mask);
            paint.SetTexture("_EmissionMap",lamps);
            LitGlow.Set(paint,Color.white*6200);
            return paint;
        }

        static void Side15FleetSkip(BinaryReader input){
            int n=input.ReadInt32(),len=input.ReadInt32();
            input.BaseStream.Position+=n*32+len*2;
        }

        static Mesh Side15FleetMesh(BinaryReader input,int entries,bool pane,string name,bool keep){
            int n=input.ReadInt32(),len=input.ReadInt32();
            if(!keep){input.BaseStream.Position+=n*32+len*2;return null;}
            if(n<3||len<3)return null;
            var data=new float[n*8];
            System.Buffer.BlockCopy(input.ReadBytes(n*32),0,data,0,n*32);
            var p=new Vector3[n];var normals=new Vector3[n];var uv=new Vector2[n];
            for(int i=0;i<n;i++){
                int j=i*8;
                p[i]=new Vector3(data[j],data[j+1],data[j+2]);
                normals[i]=new Vector3(data[j+3],data[j+4],data[j+5]);
                uv[i]=new Vector2((data[j+6]+.5f)/entries,pane?data[j+7]:.5f);
            }
            var ids=new ushort[len];
            System.Buffer.BlockCopy(input.ReadBytes(len*2),0,ids,0,len*2);
            var mesh=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name=name,vertices=p,normals=normals,uv=uv};
            mesh.SetIndices(ids,MeshTopology.Triangles,0);mesh.RecalculateBounds();
            return mesh;
        }

        internal void Side15BeginPlayProbe(){
            if(side15PlayProbe)return;
            side15PlayProbe=true;
            StartCoroutine(Side15PlayProbeRun());
        }

        IEnumerator Side15PlayProbeRun(){
            int fails=0;
            void Line(bool pass,string what,string numbers){
                if(pass)Debug.Log("PROBE PASS "+what);
                else{fails++;Debug.Log("PROBE FAIL "+what+" "+numbers);}
            }
            var game=side15Game;
            float waitJump=Time.time;
            while(!side15JumpsReady&&Time.time-waitJump<60f)yield return null;
            Line(Side15RaceCount==6,"six races",Side15RaceCount+" 6");
            Line(Side15JumpCount==12,"twelve jumps",Side15JumpCount+" 12");
            Line(Side15FindCount==40,"forty finds",Side15FindCount+" 40");
            int sets=0;for(int s=0;s<5;s++){int n=0;for(int i=0;i<40;i++)if(side15FindSet[i]==s)n++;if(n==8)sets++;}
            Line(sets==5,"five sets of eight",sets+" 5");
            var sample=new List<Vector2>(4){Vector2.zero,new Vector2(100,0)};
            float clock=Side15LimitSeconds(game,sample);
            Line(clock>=28&&clock<=240,"fare clock",(int)clock+" 28");
            Line(Side15SaveKey=="amherst.sidejobs.v1","save key",Side15SaveKey.Length+" 18");
            Line(!side15Stats,"stats closed",(side15Stats?1:0)+" 0");
            int named=0;
            for(int i=0;i<Side15JumpCount;i++)if(!string.IsNullOrEmpty(side15JumpName[i]))named++;
            Line(named==12,"jump names",named+" 12");

            game.StreetPay(4000,"probe");
            yield return Side15ProbeFare(game,false,Line);
            yield return Side15ProbeFare(game,true,Line);
            yield return Side15ProbeRace(game,Line);
            yield return Side15ProbeJump(game,Line);
            yield return Side15ProbeFind(game,Line);
            Line(fails==0,"sidejobs probe",fails+" 0");
            Application.Quit();
        }

        IEnumerator Side15ProbeFare(Homecoming game,bool food,System.Action<bool,string,string> line){
            string tag=food?"supper":"fare";
            float limit=food?50f:50f,began=Time.time;
            int cash=game.StreetCash,had=food?side15Foods:side15Fares;
            if(game.Side15Walking)game.Side15BoardCar();
            Side15ToggleJob(game,food);
            line(side15JobOn&&side15JobFood==food,tag+" start",(side15JobOn?1:0)+" "+(int)(Time.time-began));
            while(side15JobOn&&!side15JobCarry&&Time.time-began<limit){
                Side15ProbeHop(game,side15JobPick);
                yield return null;
            }
            line(side15JobCarry,tag+" pickup",(side15JobCarry?1:0)+" "+(int)(Time.time-began));
            while(side15JobOn&&side15JobCarry&&Time.time-began<limit){
                Side15ProbeHop(game,side15JobDrop);
                yield return null;
            }
            int now=food?side15Foods:side15Fares;
            bool paid=now==had+1&&game.StreetCash>cash;
            line(paid,tag+" paid",game.StreetCash+" "+cash+" "+now);
            line(Time.time-began<limit,tag+" time",(int)((Time.time-began)*10)+" "+(int)(limit*10));
            if(side15JobOn)Side15JobsClear("probe");
        }

        IEnumerator Side15ProbeRace(Homecoming game,System.Action<bool,string,string> line){
            float limit=80f,began=Time.time;
            int cash=game.StreetCash;
            if(game.Side15Walking)game.Side15BoardCar();
            int race=0;
            if(side15RacePath[race]==null||side15RacePath[race].Count<2)race=1;
            while((game.Side15Player-side15RaceStart[race]).sqrMagnitude>4f&&Time.time-began<limit){
                Side15ProbeHop(game,side15RaceStart[race]);
                yield return null;
            }
            Side15RaceBegin(game,race);
            line(side15RaceOn,"race start",(side15RaceOn?1:0)+" "+race);
            while(side15RaceOn&&side15RaceCount>0&&Time.time-began<limit)yield return null;
            while(side15RaceOn&&Time.time-began<limit){
                int g=Mathf.Clamp(side15RaceGate,0,Mathf.Max(0,side15GateCount-1));
                if(side15GateCount>0)Side15ProbeHop(game,side15Gate[g]);
                yield return null;
            }
            bool paid=!side15RaceOn&&game.StreetCash>cash;
            line(paid,"race paid",game.StreetCash+" "+cash);
            line(Time.time-began<limit,"race time",(int)((Time.time-began)*10)+" "+(int)(limit*10));
            if(side15RaceOn)Side15RaceClear(false);
        }

        // Drives at every named jump from a standstill with the scripted keys. All must pay and leave the car on its wheels.
        // AMHERST_RAMPS names a file of candidates (x,y,degrees,kind,road): those are driven instead, to choose the table.
        IEnumerator Side15ProbeJump(Homecoming game,System.Action<bool,string,string> line){
            const float each=26f;
            string file=System.Environment.GetEnvironmentVariable("AMHERST_RAMPS");
            var scout=string.IsNullOrEmpty(file)?null:System.IO.File.ReadAllLines(file);
            int total=scout!=null?scout.Length:Side15JumpCount,good=0,cash=game.StreetCash,had=side15JumpsFound;
            float hurt=game.StreetHealthNow;
            if(game.Side15Walking)game.Side15BoardCar();
            line(side15JumpsReady,"jump start",total+" "+had);
            for(int n=0;n<total;n++){
                int k=scout!=null?0:n;
                if(scout!=null){
                    var f=scout[n].Split(',');var inv=System.Globalization.CultureInfo.InvariantCulture;
                    Side15JumpSet(0,float.Parse(f[0],inv),float.Parse(f[1],inv),float.Parse(f[2],inv),f[4]);
                    side15JumpBit[0]=0;Side15PlaceRamps(game);
                }
                var at=side15JumpAt[k];var dir=WorldData.Direction(side15JumpHead[k]);
                game.Side15ProbeSet(at-dir*(Side15RampLen+80f),side15JumpHead[k]);
                for(int w=0;w<20||game.Side15Loading;w++)yield return null;
                float from=Time.time,top=0,closest=999,air=0,aside=0,told=0;bool shot=false;
                while(Time.time-from<each){
                    game.Side15ProbeEmpty();           // this measures the ramp, not who comes the other way
                    Side15ProbeJumpDrive(game,at,dir);
                    var off=game.Side15Player-at;float along=Vector2.Dot(off,dir);
                    if(Mathf.Abs(along)<30){top=Mathf.Max(top,game.Side15Speed*2.237f);air=Mathf.Max(air,side15AirTime);}
                    if(Mathf.Abs(along)<2)aside=off.x*dir.y-off.y*dir.x;
                    closest=Mathf.Min(closest,off.magnitude);
                    if(along>50)break;
                    if(scout!=null&&n<2&&(Time.time-told>1.5f||Mathf.Abs(along)<30&&Time.time-told>.12f)){
                        told=Time.time;
                        Debug.Log($"AMHERST sidejobs trace along {along:F1} aside {off.x*dir.y-off.y*dir.x:F1} mph {game.Side15Speed*2.237f:F1} y {Valley.CarPos.y:F2} ground {game.TownData.World(game.Side15Player,0).y:F2} turned {Mathf.DeltaAngle(side15JumpHead[k]*Mathf.Rad2Deg,game.Side15Heading*Mathf.Rad2Deg):F0} pitch {(Valley.CarRot*Vector3.forward).y:F2}");
                        if(along>3&&!shot){shot=true;ScreenCapture.CaptureScreenshot(System.Environment.GetEnvironmentVariable("AMHERST_OUTPUT")+"/scout"+n+".png");}
                    }
                    yield return null;
                }
                Side15ProbeJumpKeys(game,false,false,false);
                for(float t=0;t<1.2f;t+=Time.deltaTime)yield return null;
                float up=(Valley.CarRot*Vector3.up).y;
                bool ok=side15JumpBit[k]!=0&&up>.8f;if(ok)good++;
                Debug.Log($"AMHERST sidejobs jump {n} {(ok?"GOOD":"BAD")} {side15JumpName[k]} at {at.x:F1},{at.y:F1} closest {closest:F1} m, aside {aside:F1}, {top:F0} mph, {air:F2} s in the air, paid {side15JumpBit[k]!=0}, upright {up:F2}");
            }
            line(good==total,"every jump pays and lands upright",good+" of "+total);
            // Traffic has to get past a ramp without touching it, both ways.
            for(int k=0,done=0;scout==null&&k<Side15JumpCount&&done<3;k++){
                var dir=WorldData.Direction(side15JumpHead[k]);
                game.Side15ProbeSet(side15JumpAt[k]+dir*70f,side15JumpHead[k]);
                for(int w=0;w<20||game.Side15Loading;w++)yield return null;
                if(!game.Side15ProbeCar(side15JumpAt[k]-dir*62f,dir))continue;
                done++;float gap=99,past=-99;
                for(float t=0;t<22&&past<12;t+=Time.deltaTime){yield return null;if(!game.Side15ProbeCarSee(side15JumpAt[k],dir,ref gap,ref past))break;}
                line(gap>.1f&&past>0,"traffic goes round ramp "+k,$"gap {gap:F2} m, past {past:F1} m");
            }
            line(game.StreetHealthNow>hurt-15,"jumps do not hurt",$"health {hurt:F0} to {game.StreetHealthNow:F0}");
            line(game.StreetCash>cash,"jump paid",game.StreetCash+" "+cash+" "+side15JumpsFound);
        }

        void Side15ProbeJumpDrive(Homecoming game,Vector2 at,Vector2 dir){
            var me=game.Side15Player;
            float along=Vector2.Dot(me-at,dir);
            float mph=Mathf.Abs(game.Side15Speed)*2.236936f;
            var aim=at+dir*Mathf.Clamp(along+16f,-110f,36f);
            float want=WorldData.Heading(aim-me);
            float err=Mathf.DeltaAngle(game.Side15Heading*Mathf.Rad2Deg,want*Mathf.Rad2Deg);
            bool gas=along<36f&&mph<57f;
            if(along>=-12f&&along<28f&&mph<45f)gas=true;
            Side15ProbeJumpKeys(game,gas,err< -2.4f,err>2.4f);
        }

        void Side15ProbeJumpKeys(Homecoming game,bool gas,bool left,bool right){
            game.Side15CastHold(Key.W,gas);
            game.Side15CastHold(Key.A,left);
            game.Side15CastHold(Key.D,right);
        }

        IEnumerator Side15ProbeFind(Homecoming game,System.Action<bool,string,string> line){
            float limit=40f,began=Time.time;
            int cash=game.StreetCash,had=side15FindsFound;
            line(true,"find start",had+" 0");
            int set=-1;
            for(int s=0;s<5&&set<0;s++){
                int left=0;for(int i=0;i<8;i++)if(side15FindBit[s*8+i]==0)left++;
                if(left>0)set=s;
            }
            if(set<0)set=0;
            for(int i=0;i<8&&Time.time-began<limit;i++){
                int id=set*8+i;
                if(side15FindBit[id]!=0)continue;
                while(side15FindBit[id]==0&&Time.time-began<limit){
                    Side15ProbeHop(game,side15FindAt[id]);
                    yield return null;
                }
            }
            bool got=side15FindsFound>had;
            bool paid=side15SetPaid[set]!=0&&game.StreetCash>cash;
            line(got,"find finished",side15FindsFound+" "+had);
            line(paid,"find paid",game.StreetCash+" "+cash+" "+side15SetPaid[set]);
            line(Time.time-began<limit,"find time",(int)((Time.time-began)*10)+" "+(int)(limit*10));
        }

        void Side15ProbeHop(Homecoming game,Vector2 to){
            var from=game.Side15Player;
            var d=to-from;
            float dist=d.magnitude;
            float heading=dist>0.05f?WorldData.Heading(d):game.Side15Heading;
            if(dist>70f)game.Teleport(from+d*(70f/dist),heading);
            else game.Teleport(to,heading);
        }
    }

    public sealed partial class Homecoming
    {
        internal void Side15BoardCar(){
            if(!walking)return;
            ToggleCar();
        }
        internal void Side15CastHold(Key key,bool on){
            if(on)castHeld.Add(key);else castHeld.Remove(key);
        }
    }

    public sealed partial class Homecoming
    {
        // For the jump test: the car on that spot, at rest, facing that way.
        internal void Side15ProbeSet(Vector2 at,float bearing)=>Teleport(at,bearing);
        internal Solid8World Side15Solid=>solid8;
        internal bool Side15Loading=>town.Queued>0;
    }

    [DefaultExecutionOrder(200)]
    public sealed class Side15PlayProbe:MonoBehaviour
    {
        static Side15PlayProbe side15PlayLive;
        float side15PlayWait;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Side15PlayProbeBoot(){
            if(!Valley.Has("-sidejobs15Probe")||side15PlayLive!=null)return;
            var go=new GameObject("sidejobs play probe");
            DontDestroyOnLoad(go);
            side15PlayLive=go.AddComponent<Side15PlayProbe>();
        }

        void Update(){
            side15PlayWait+=Time.unscaledDeltaTime;
            var host=Side15Host.Market15Live;
            var game=Homecoming.Game;
            if((host==null||game==null||!game.Side15Alive)&&side15PlayWait<25f)return;
            if(host!=null&&game!=null&&game.Side15Alive&&side15PlayWait<2f)return;
            if(host!=null&&!host.Side15JumpsReady&&side15PlayWait<60f)return;
            if(host==null||game==null){
                Debug.Log("PROBE FAIL sidejobs play host 0 0");
                Application.Quit();
                enabled=false;
                return;
            }
            enabled=false;
            game.StopAllCoroutines();          // the stock drive test would end the run
            host.Side15BeginPlayProbe();
        }
    }
}
