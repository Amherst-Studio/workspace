using System;
using System.Collections.Generic;

namespace Amherst.TownSound
{
    // rooms.json: one walk-in room. x to the right of somebody walking in, y into the building.
    public sealed class RoomInfo
    {
        public struct Source{public int Sound;public float X,Y,H,Gain,From,To,Share,PerMinute;public bool Guests;}
        public string Name,Floor,Space;public float X,Y,Sin,Cos,Up,Height,WallDb,WallHz,Front,BedLufs,Wind,Roof,DoorX,DoorY;public int Bed,Voices=-1,Door,Seats;public float[] Outline;
        public Source[] Loops,Single;
        public static Dictionary<string,RoomInfo> Read(string json,Bank bank){
            var all=new Dictionary<string,RoomInfo>();
            foreach(var pair in Json.Map(Json.Map(Json.Read(json))["rooms"])){
                var m=Json.Map(pair.Value);float a=Json.Num(m,"heading")*MathF.PI/180;var wall=Json.Nums(m,"wall");var at=Json.Nums(m,"door_at");string people=Json.Str(m,"people",null);
                var q=new RoomInfo{Name=pair.Key,Floor=Json.Str(m,"floor"),Space=Json.Str(m,"space"),X=Json.Num(m,"x"),Y=Json.Num(m,"y"),Sin=MathF.Sin(a),Cos=MathF.Cos(a),Up=Json.Num(m,"up"),Height=Json.Num(m,"height"),WallDb=wall[0],WallHz=wall[1],
                    Front=Json.Num(m,"front"),Bed=bank.Id(Json.Str(m,"bed")),BedLufs=Json.Num(m,"bed_lufs"),Wind=Json.Num(m,"wind"),Roof=Json.Num(m,"roof"),Seats=(int)Json.Num(m,"seats"),Door=bank.Id(Json.Str(m,"door")),Outline=Json.Nums(m,"outline"),
                    Voices=people==null?-1:bank.Id("voices/"+people)};
                q.ToMap(at[0],at[1],out q.DoorX,out q.DoorY);
                Source[] Take(string key){
                    var l=Json.List(m[key]);var o=new Source[l.Count];
                    for(int i=0;i<o.Length;i++){
                        var s=Json.Map(l[i]);var h=Json.Nums(s,"hours");
                        o[i]=new Source{Sound=bank.Id(Json.Str(s,"sound")),H=Json.Num(s,"h"),Gain=Json.Num(s,"gain"),From=h!=null?h[0]:0,To=h!=null?h[1]:24,Share=Json.Num(s,"share",1),PerMinute=Json.Num(s,"per_minute"),Guests=s.ContainsKey("guests")};
                        q.ToMap(Json.Num(s,"x"),Json.Num(s,"y"),out o[i].X,out o[i].Y);
                    }
                    return o;
                }
                q.Loops=Take("loops");q.Single=Take("single");all[pair.Key]=q;
            }
            return all;
        }
        public void ToMap(float x,float y,out float mx,out float my){mx=X+x*Cos+y*Sin;my=Y+x*Sin-y*Cos;}
        public void ToRoom(float mx,float my,out float x,out float y){mx-=X;my-=Y;x=mx*Cos+my*Sin;y=mx*Sin-my*Cos;}
        // Inside the outline, with a hand's breadth more, so that what stands at a wall belongs to the room.
        public bool Has(float mx,float my){
            ToRoom(mx,my,out float x,out float y);bool odd=false;int n=Outline.Length/2;
            for(int i=0,j=n-1;i<n;j=i++){
                float xi=Outline[2*i],yi=Outline[2*i+1],xj=Outline[2*j],yj=Outline[2*j+1];
                if((yi>y)!=(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)odd=!odd;
                float dx=xj-xi,dy=yj-yi,t=Dsp.Sat(((x-xi)*dx+(y-yi)*dy)/(dx*dx+dy*dy+1e-6f)),ex=x-xi-t*dx,ey=y-yi-t*dy;if(ex*ex+ey*ey<.5f)return true;
            }
            return odd;
        }
    }

    // The rooms one can walk into: a quiet bed, machines that run or rest, single sounds at their places, and the street through wall and window.
    public sealed partial class Director
    {
        const int RoomKeys=8000;
        readonly Dictionary<string,RoomInfo> rooms=new Dictionary<string,RoomInfo>();RoomInfo room;string roomName;
        readonly float[] runs=new float[16],rests=new float[16],clocks=new float[32];float shellDb=-22,shellHz=650;
        public RoomInfo Indoors=>room;public IReadOnlyDictionary<string,RoomInfo> Rooms=>rooms;
        void Enter(){
            var w=world;string name=w.Ear==Ear.Room?w.Room:null;
            if(name!=roomName){
                roomName=name;room=name!=null&&rooms.TryGetValue(name,out var q)?q:null;layerClock=0;
                if(room!=null){
                    bedSound[14]=room.Bed;bedGain[14]=-90;if(room.Voices>=0){bedSound[15]=room.Voices;bedGain[15]=-90;}
                    for(int i=0;i<room.Loops.Length;i++){var s=room.Loops[i];bool on=r.Unit()<s.Share;runs[i]=on?r.Range(6,24):0;rests[i]=on?0:r.Range(4,20)*(1/s.Share-1);}
                    for(int i=0;i<room.Single.Length;i++)clocks[i]=r.Wait(1);
                }
            }
            if(room!=null){
                // at the front the windows and the door let more in than in the back of the room; an open door most of all
                room.ToRoom(w.X,w.Y,out float x,out float y);float front=1-Dsp.Smooth(y,1,6),door=Dsp.Sat(w.DoorOpen)*(1-.7f*Dsp.Smooth(MathF.Sqrt((w.X-room.DoorX)*(w.X-room.DoorX)+(w.Y-room.DoorY)*(w.Y-room.DoorY)),2,12));
                shellDb=Dsp.Lerp(room.WallDb+room.Front*front,-7,door);shellHz=room.WallHz*(1+.9f*front)*(1+7*door);
            }else{shellDb=Dsp.Lerp(-22,-7,Dsp.Sat(w.DoorOpen));shellHz=650*(1+9*Dsp.Sat(w.DoorOpen));}
        }
        // Does this stand in the room the listener is in? In a room without a plan (shop, home) everything within a few steps does.
        bool Within(float x,float y){
            if(world.Ear!=Ear.Room)return false;
            if(room!=null)return room.Has(x,y);
            x-=world.X;y-=world.Y;return x*x+y*y<49;
        }
        // Switches a machine of the room, such as "room/jukebox" or "room/griddle", for this many seconds; 0 stops it.
        public void Run(string sound,float seconds){
            if(room==null)return;int id=bank.Id(sound);
            for(int i=0;i<room.Loops.Length;i++)if(room.Loops[i].Sound==id){runs[i]=seconds;rests[i]=seconds>0?0:60;}
        }
        float Guests(){float k=world.People*(room.Seats>30?.12f:.25f);return k>1.4f?1.4f:k;}
        void Inside(float dt){
            var w=world;if(room==null){Set(14,-90,0,0,dt,.5f);Set(15,-90,0,0,dt,.5f);return;}
            float now=w.Wind*(.55f+.9f*w.Gust);
            Set(14,room.BedLufs+(room.Wind>0?room.Wind*MathF.Log10(MathF.Max(now,.6f)/3):0),1,0,dt,.6f);
            float talkers=w.People*w.Talk;bool hall=room.Seats>30&&room.Height>3;
            Set(15,room.Voices<0||talkers<1.5f?-90:hall?-41+13*MathF.Log10(talkers/5):-41+12*MathF.Log10(talkers/3),1,0,dt,.8f);
            for(int i=0;i<room.Loops.Length;i++){
                ref var s=ref room.Loops[i];if(s.Share>=1)continue;
                if(runs[i]>0){runs[i]-=dt;if(runs[i]<=0)rests[i]=r.Range(12,30)*(1/s.Share-1)*.7f;}
                else{rests[i]-=dt*Dsp.Hours(w.Hour,s.From,s.To);if(rests[i]<=0)runs[i]=r.Range(12,30);}
            }
            for(int i=0;i<room.Single.Length;i++){
                ref var s=ref room.Single[i];
                float rate=s.PerMinute/60*(s.Guests?Guests():1)*(s.To-s.From>=24?1:Dsp.Hours(w.Hour,s.From,s.To));
                clocks[i]-=dt*rate;if(clocks[i]>0)continue;
                clocks[i]=r.Wait(1)*.8f+.2f;Once(s.Sound,s.X+r.Range(-.3f,.3f),s.Y+r.Range(-.3f,.3f),s.H,s.Gain+r.Range(-3,1.5f),0,r.Range(.96f,1.04f));
            }
        }
        void CollectRoom(){
            if(room==null)return;
            for(int i=0;i<room.Loops.Length;i++){
                ref var s=ref room.Loops[i];if(s.Share<1&&runs[i]<=0)continue;
                float open=s.To-s.From>=24?1:Dsp.Hours(world.Hour,s.From,s.To);if(open<.02f)continue;
                Add(RoomKeys+i,s.Sound,s.X,s.Y,s.H,s.Gain+20*MathF.Log10(open),1);
            }
        }
        // The door of a walk-in room, if one is there: its own sound. False if there is none.
        bool RoomDoor(float x,float y){
            foreach(var q in rooms.Values)if(MathF.Abs(q.DoorX-x)+MathF.Abs(q.DoorY-y)<3){
                Once(q.Door,q.DoorX,q.DoorY,1.2f);if(bank.Sounds[q.Door].Name=="room/chime")Once(bank.Id("door/glass"),q.DoorX,q.DoorY,1);return true;
            }
            return false;
        }
    }
}
