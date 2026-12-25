// A copy of today's drivers for the test scenes. The middle part is the game's own code, word for word from ../../reference; what that code
// calls but the reference does not show (signals and stop signs, lane offsets, following distance, bends, where cars appear) is written
// here from the brief and marked INVENTED. Made once by hand; not part of the game.
using System;
using System.Collections.Generic;
using System.IO;

namespace Amherst
{
    internal struct Vector2
    {
        public float x, y; public Vector2(float x, float y) { this.x = x; this.y = y; }
        public static Vector2 operator +(Vector2 a, Vector2 b) => new Vector2(a.x + b.x, a.y + b.y); public static Vector2 operator -(Vector2 a, Vector2 b) => new Vector2(a.x - b.x, a.y - b.y);
        public static Vector2 operator *(Vector2 a, float f) => new Vector2(a.x * f, a.y * f); public static Vector2 operator *(float f, Vector2 a) => a * f; public static Vector2 operator /(Vector2 a, float f) => a * (1 / f);
        public float sqrMagnitude => x * x + y * y; public float magnitude => MathF.Sqrt(sqrMagnitude); public Vector2 normalized { get { float m = magnitude; return m > 1e-5f ? this / m : new Vector2(0, 0); } }
        public static float Dot(Vector2 a, Vector2 b) => a.x * b.x + a.y * b.y; public static float Distance(Vector2 a, Vector2 b) => (a - b).magnitude;
    }
    internal static class Mathf
    {
        public static float Sqrt(float v) => MathF.Sqrt(v); public static float Min(float a, float b) => a < b ? a : b; public static float Max(float a, float b) => a > b ? a : b; public static float Abs(float a) => MathF.Abs(a);
        public static float Clamp01(float a) => a < 0 ? 0 : a > 1 ? 1 : a; public static float MoveTowards(float a, float b, float d) => MathF.Abs(b - a) <= d ? b : a + MathF.Sign(b - a) * d;
    }
    internal sealed class DriversToday
    {
        internal sealed class Road { public int id, name, type; public Vector2[] points; public bool service, rotary; }
        internal sealed class Controls { public int[] direction, lanes, mph; public int Speed(int road, Vector2 lane, Vector2 dir) => mph[road]; }
        internal sealed class MapData { public Road[] roads; public Controls controls = new Controls(); }
        internal struct Node { public int first, count, legs; public Vector2 point; }
        internal struct Link { public int road, index; }
        internal struct Walker { public bool crossing; public Vector2 map; }
        internal sealed class ValleyData { public Walker[] Walkers = new Walker[96]; public int WalkerCount; public float Hash01(int a, int b) => (float)Dice13.Rnd((uint)a, (uint)b); }
        internal sealed class TownData { public float RoadTime; }
        internal sealed class Sign { public int kind, direction, all, cluster; public Vector2 point; }
        internal sealed class Neighbor
        {
            public Vector2 position, forward, nodePoint, lane, c0, c1, c2, c3, exitPosition; public Road road, exit; public int to, step, planAt = -1, planNode = -1, exitStep, exitTo, turnKind, uid, joinTarget, deck, holding = -1, want = -1, crash8Past = -1;
            public string why=""; public bool planned, stream, curving, gone, held, playerAhead, braking; public float planDistance, along, offset, traveled, speed, waited, stuck, factor = 1, holdFor, walk12Hit; public double wantSince; public float[] arc = new float[CurveSteps + 1]; public Driver driver;
        }
        const int ChoiceLimit = 24, CurveSteps = 12, PathSteps = 14; const float PathStep = 3, OneLaneOffset = 1.2f, Walk12Brake = 16; const bool Crash8On = false;
        readonly MapData data = new MapData(); readonly TownData town = new TownData(); public readonly ValleyData Valley = new ValleyData(); Node[] roadNodes; Link[] roadLinks; readonly Dictionary<long, int> nodeAt = new Dictionary<long, int>(); readonly Dictionary<long, Sign> signAt = new Dictionary<long, Sign>();
        readonly Link[] choice = new Link[ChoiceLimit]; readonly int[] choiceStep = new int[ChoiceLimit], choiceKind = new int[ChoiceLimit]; readonly float[] choiceWeight = new float[ChoiceLimit];
        public readonly List<Neighbor> traffic = new List<Neighbor>(); readonly Neighbor carProbe = new Neighbor(); Vector2[] pathPoint = new Vector2[64 * PathSteps], pathDir = new Vector2[64 * PathSteps];
        double trafficClock; readonly int floor = 0, parkFloor = 0; readonly bool walking = false; Vector2 player = new Vector2(1e6f, 1e6f), parkedMap, countAt; float countRadius = 40; public int wentStraight, wentLeft, wentRight;
        // ============================================================ the game's own code, unchanged
        // ------------------------------------------------------------ routing
        // Look for the next junction or way end on this road and pick a way out.
        void PlanWay(Neighbor car){
            var line=car.road.points;
            float distance=Vector2.Distance(car.position,line[car.to]);
            for(int i=car.to;i>=0&&i<line.Length;i+=car.step){
                if(i!=car.to)distance+=Vector2.Distance(line[i],line[i-car.step]);
                if(distance>60)return;
                int n=NodeAt(line[i]);
                bool wayEnd=i+car.step<0||i+car.step>=line.Length;
                if(n<0){if(wayEnd){car.planned=true;car.planAt=i;car.exit=null;car.planNode=-1;return;}continue;}
                if(roadNodes[n].legs<3&&!wayEnd)continue;
                car.planned=true;car.planAt=i;car.planDistance=distance;
                car.planNode=roadNodes[n].legs>=3?n:-1;
                car.nodePoint=line[i];
                Choose(car,n,i);
                return;
            }
        }
        void Choose(Neighbor car,int node,int at){
            car.exit=null;
            var line=car.road.points;
            int back=at-car.step;
            Vector2 incoming=back>=0&&back<line.Length?(line[at]-line[back]).normalized:car.forward;
            int count=0;
            var n=roadNodes[node];
            for(int pass=0;pass<2&&count==0;pass++){
                for(int k=n.first;k<n.first+n.count;k++){
                    var link=roadLinks[k];
                    var road=data.roads[link.road];
                    for(int s=-1;s<=1;s+=2){
                        int next=link.index+s;
                        if(next<0||next>=road.points.Length||data.controls.direction[road.id]==-s||count>=ChoiceLimit)continue;
                        var dir=(road.points[next]-road.points[link.index]).normalized;
                        float dot=Vector2.Dot(incoming,dir);
                        if(dot<-.55f)continue;
                        // Second pass accepts cul-de-sacs when nothing else leads on.
                        if(pass==0&&DeadEnd(road,link.index,s))continue;
                        float cross=incoming.x*dir.y-incoming.y*dir.x;
                        int kind=dot>.79f?0:cross>0?2:1;
                        float w=ClassWeight(road.type)*(kind==0?(road.name==car.road.name?car.stream?40:7:3.5f):1.25f);
                        choice[count]=link;choiceStep[count]=s;choiceKind[count]=kind;choiceWeight[count]=w;count++;
                    }
                }
            }
            if(count==0)return;
            float total=0;
            for(int i=0;i<count;i++)total+=choiceWeight[i];
            float pick=Valley.Hash01(car.uid,node)*total;
            int chosen=0;
            for(;chosen<count-1;chosen++){pick-=choiceWeight[chosen];if(pick<=0)break;}
            car.exit=data.roads[choice[chosen].road];
            car.exitStep=choiceStep[chosen];
            car.exitTo=choice[chosen].index;
            car.turnKind=choiceKind[chosen];
        }
        // Metres of road from the axle to the planned node.
        float ToNode(Neighbor car){
            var line=car.road.points;
            float distance=Vector2.Distance(car.position,line[car.to]);
            for(int i=car.to;i!=car.planAt;i+=car.step){
                int next=i+car.step;
                if(next<0||next>=line.Length)return 0;
                distance+=Vector2.Distance(line[i],line[next]);
            }
            return distance;
        }
        bool SameWay(Neighbor car){
            int node=car.planAt;
            if(car.exit!=car.road||car.exitStep!=car.step||car.exitTo!=node)return false;
            return true;
        }
        static float TurnEntry(Neighbor car)=>car.turnKind==0?5:car.turnKind==1?9.5f:7.5f;
        // Build the path from the present lane pose onto the exit's lane.
        bool StartCurve(Neighbor car){
            var road=car.exit;var line=road.points;
            float left=TurnEntry(car);
            var p=line[car.exitTo];
            int to=car.exitTo+car.exitStep;
            while(true){
                Vector2 delta=line[to]-p;
                float length=delta.magnitude;
                int n=NodeAt(line[to]);
                bool last=to+car.exitStep<0||to+car.exitStep>=line.Length||n>=0&&roadNodes[n].legs>=3;
                if(length>left){p+=delta*(left/length);break;}
                // Do not carry the turn through the following junction.
                if(last){p+=delta*.7f;break;}
                p=line[to];left-=length;to+=car.exitStep;
            }
            carProbe.road=road;carProbe.step=car.exitStep;carProbe.to=to;carProbe.position=p;
            carProbe.joinTarget=-1;carProbe.offset=SideOffset(road);
            var lane=TrafficLane(carProbe,p,to,out var dir);
            var start=car.lane;
            float chord=Vector2.Distance(start,lane);
            if(chord<.3f)return false;
            float handle=chord*.39f;
            car.c0=start;car.c1=start+car.forward*handle;car.c2=lane-dir*handle;car.c3=lane;
            car.exitPosition=p;car.exitTo=to;
            var previous=start;car.arc[0]=0;
            for(int i=1;i<=CurveSteps;i++){
                var q=Bezier(car,i/(float)CurveSteps);
                car.arc[i]=car.arc[i-1]+Vector2.Distance(previous,q);previous=q;
            }
            car.curving=true;car.along=0;
            return true;
        }
        static Vector2 Bezier(Neighbor car,float t){
            float u=1-t;
            return car.c0*(u*u*u)+car.c1*(3*u*u*t)+car.c2*(3*u*t*t)+car.c3*(t*t*t);
        }
        static Vector2 OnCurve(Neighbor car,float s,out Vector2 dir){
            int i=1;
            while(i<CurveSteps&&car.arc[i]<s)i++;
            float span=car.arc[i]-car.arc[i-1];
            float t=(i-1+(span>.0001f?Mathf.Clamp01((s-car.arc[i-1])/span):0))/CurveSteps;
            float u=1-t;
            var slope=(car.c1-car.c0)*(u*u)+(car.c2-car.c1)*(2*u*t)+(car.c3-car.c2)*(t*t);
            dir=slope.sqrMagnitude>.0001f?slope.normalized:(car.c3-car.c0).normalized;
            return Bezier(car,t);
        }
        void CountTurn(Neighbor car){
            if(car.planNode<0||(car.nodePoint-countAt).sqrMagnitude>countRadius*countRadius)return;
            if(car.turnKind==0)wentStraight++;else if(car.turnKind==1)wentLeft++;else wentRight++;
        }
        void MoveCar(Neighbor car,float meters){
            if(meters<=0)return;
            car.traveled+=meters;
            if(car.curving){
                float length=car.arc[CurveSteps];
                if(car.along+meters<length){car.along+=meters;return;}
                meters=car.along+meters-length;
                car.road=car.exit;car.step=car.exitStep;car.to=car.exitTo;car.position=car.exitPosition;
                car.offset=SideOffset(car.road);
                car.curving=car.planned=false;car.planAt=car.planNode=-1;car.exit=null;
                car.driver.Reset();
            }else meters=LaneProgress(car,car.lane,meters);
            for(int guard=0;guard<32&&meters>0;guard++){
                var line=car.road.points;
                if(car.planned&&car.exit!=null&&!SameWay(car)){
                    float left=ToNode(car),entry=TurnEntry(car);
                    if(left-meters<=entry&&!car.held){
                        float before=Mathf.Max(0,left-entry);
                        Advance(car,before);
                        car.lane=TrafficLane(car,car.position,car.to,out car.forward);
                        CountTurn(car);
                        if(StartCurve(car)){car.along=Mathf.Min(meters-before,car.arc[CurveSteps]);return;}
                        car.road=car.exit;car.step=car.exitStep;car.to=car.exitTo+car.exitStep;
                        car.position=car.road.points[car.exitTo];car.offset=SideOffset(car.road);
                        car.planned=false;car.planAt=car.planNode=-1;car.exit=null;
                        return;
                    }
                }
                var delta=line[car.to]-car.position;
                float length=delta.magnitude;
                if(length>meters){car.position+=delta*(meters/length);return;}
                car.position=line[car.to];meters-=length;
                if(car.planned&&car.to==car.planAt){
                    if(car.exit!=null){CountTurn(car);car.planned=false;car.planAt=car.planNode=-1;car.exit=null;}
                }
                int next=car.to+car.step;
                if(next<0||next>=line.Length){car.gone=true;car.speed=0;return;}
                car.to=next;
            }
        }
        // Move along the polyline without crossing into another way.
        static void Advance(Neighbor car,float meters){
            var line=car.road.points;
            while(meters>0){
                var delta=line[car.to]-car.position;
                float length=delta.magnitude;
                if(length>meters){car.position+=delta*(meters/length);return;}
                car.position=line[car.to];meters-=length;
                int next=car.to+car.step;
                if(next<0||next>=line.Length)return;
                car.to=next;
            }
        }
        // Lane points ahead of the car, every few metres, through its chosen turn.
        void TracePath(Neighbor car,int slot){
            int at=slot*PathSteps;
            pathPoint[at]=car.lane;pathDir[at]=car.forward;
            var road=car.road;var line=road.points;
            int to=car.to,step=car.step;
            var p=car.position;
            float side=(car.lane-car.position).magnitude;
            float travelled=0,curveAt=car.along;
            bool curve=car.curving,turned=false;
            if(curve){road=car.exit;line=road.points;to=car.exitTo;step=car.exitStep;p=car.exitPosition;}
            for(int k=1;k<PathSteps;k++){
                if(curve){
                    curveAt+=PathStep;
                    if(curveAt<=car.arc[CurveSteps]){
                        pathPoint[at+k]=OnCurve(car,curveAt,out pathDir[at+k]);continue;
                    }
                    curve=false;travelled=curveAt-car.arc[CurveSteps];
                    side=data.controls.direction[road.id]!=0?(data.controls.lanes[road.id]>1?1.56f:0):car.offset>0||data.controls.lanes[road.id]<2?OneLaneOffset:1.7f;
                }else travelled=PathStep;
                var dir=pathDir[at+k-1];
                for(int guard=0;guard<24;guard++){
                    var delta=line[to]-p;
                    float length=delta.magnitude;
                    if(length>.001f)dir=delta/length;
                    if(length>travelled){p+=dir*travelled;break;}
                    p=line[to];travelled-=length;
                    if(!turned&&car.planned&&!car.curving&&car.exit!=null&&road==car.road&&to==car.planAt){
                        turned=true;
                        road=car.exit;line=road.points;step=car.exitStep;p=line[car.exitTo];to=car.exitTo+step;
                        continue;
                    }
                    if(to+step<0||to+step>=line.Length){p+=dir*travelled;break;}
                    to+=step;
                }
                pathDir[at+k]=dir;
                pathPoint[at+k]=p+new Vector2(-dir.y,dir.x)*side;
            }
        }

        // ------------------------------------------------------------ giving way
        // Would my way through this node cross the other car's way?
        bool Crosses(int mine,Neighbor other,int theirs,Vector2 node){
            int a=mine*PathSteps,b=theirs*PathSteps;
            var rear=other.lane-other.forward*2.5f;
            for(int i=0;i<PathSteps;i++){
                var p=pathPoint[a+i];
                if((p-node).sqrMagnitude>12*12)continue;
                var d=pathDir[a+i];
                if((p-rear).sqrMagnitude<2.6f*2.6f&&Vector2.Dot(d,other.forward)<.8f)return true;
                for(int j=0;j<PathSteps;j++){
                    var q=pathPoint[b+j];
                    if((q-node).sqrMagnitude>12*12)continue;
                    if((p-q).sqrMagnitude<2.8f*2.8f&&Vector2.Dot(d,pathDir[b+j])<.8f)return true;
                }
            }
            return false;
        }
        // Returns the fastest speed at which the car may approach its node.
        float Junction(Neighbor car,int slot,float signalCap,float dt){
            if(car.holding>=0){
                var at=roadNodes[car.holding].point;
                var rel=at-car.lane;
                if(rel.sqrMagnitude>13*13&&Vector2.Dot(rel,car.forward)<0||rel.sqrMagnitude>40*40)car.holding=-1;
            }
            if(!car.planned||car.planNode<0||car.holding==car.planNode){car.want=-1;return float.PositiveInfinity;}
            float distance=car.curving?0:ToNode(car);
            if(distance>30){car.want=-1;return float.PositiveInfinity;}
            // Not yet released by its signal or stop sign: the bar already holds it.
            bool released=float.IsPositiveInfinity(signalCap)||signalCap==4.3f;
            float hold=9;
            float approach=Mathf.Sqrt(6.4f*Mathf.Max(0,distance-hold));
            if(!released&&distance>3){car.want=-1;return float.PositiveInfinity;}
            if(distance<5.5f){car.holding=car.planNode;car.want=-1;return float.PositiveInfinity;}
            if(car.want!=car.planNode){car.want=car.planNode;car.wantSince=trafficClock;}
            var node=roadNodes[car.planNode].point;
            bool blocked=false,moving=false;
            for(int j=0;j<traffic.Count&&!blocked;j++){
                var other=traffic[j];
                if(other==car)continue;
                bool holds=other.holding>=0&&(roadNodes[other.holding].point-node).sqrMagnitude<22*22;
                bool first=!holds&&other.want>=0&&(other.wantSince<car.wantSince||other.wantSince==car.wantSince&&other.uid<car.uid)&&
                    (roadNodes[other.want].point-node).sqrMagnitude<22*22;
                if((holds||first)&&Crosses(slot,other,j,node)){
                    blocked=true;moving=holds&&other.speed>.5f;
                }
            }
            // Do not stop inside the junction behind a standing queue.
            if(!blocked)for(int k=1;k<PathSteps&&!blocked;k++){
                var p=pathPoint[slot*PathSteps+k];
                float past=k*PathStep-distance;
                if(past<3||past>12)continue;
                for(int j=0;j<traffic.Count;j++){
                    var other=traffic[j];
                    if(other!=car&&other.speed<.4f&&(other.lane-p).sqrMagnitude<2.2f*2.2f&&
                       Vector2.Dot(other.forward,pathDir[slot*PathSteps+k])>.5f){blocked=true;break;}
                }
            }
            if(!blocked||car.waited>9&&!moving){
                car.holding=car.planNode;car.want=-1;car.waited=0;return float.PositiveInfinity;
            }
            if(car.speed<.5f)car.waited+=dt;
            return approach;
        }
        void DriveCar(Neighbor car,int slot,float dt){
            if(Crash8Drive(car,dt))return;
            Vector2 lane=car.lane,dir=car.forward;
            var level=car.deck;
            float following=float.PositiveInfinity;
            bool wait=false;
            int at=slot*PathSteps;
            for(int j=0;j<traffic.Count;j++){
                var other=traffic[j];
                if(other==car||other.deck!=level||(other.lane-lane).sqrMagnitude>40*40||other.uid==car.crash8Past)continue;
                for(int k=0;k<PathSteps-1;k++){
                    var a=pathPoint[at+k];var segment=pathPoint[at+k+1]-a;
                    float size=segment.magnitude;
                    if(size<.1f)continue;
                    var tangent=segment/size;
                    var rel=other.lane-a;
                    float along=Vector2.Dot(rel,tangent);
                    if(along<(k==0?.05f:0)||along>size)continue;
                    float facing=Vector2.Dot(tangent,other.forward);
                    float side=Mathf.Abs(rel.x*tangent.y-rel.y*tangent.x);
                    if(side>(Mathf.Abs(facing)>.8f?1.9f:2.3f))continue;
                    float gap=k*PathStep+along;
                    // A crossing body matters only close ahead, and a standing
                    // tangle is resolved by whoever has waited longest.
                    if(facing<.5f&&(gap>14||car.stuck>8&&car.uid<other.uid))break;
                    float lead=Mathf.Max(0,other.speed*facing);
                    following=Mathf.Min(following,QueueSpeed(gap,lead));
                    if(gap<11&&car.speed*car.speed>lead*lead+14*Mathf.Max(0,gap-5.6f))wait=true;
                    break;
                }
            }
            // The player's car, or the player on foot in the lane.
            car.playerAhead=false;
            if(level==floor){
                var rel=player-lane;
                float ahead=Vector2.Dot(rel,dir);
                if(ahead>0&&ahead<30&&Mathf.Abs(rel.x*dir.y-rel.y*dir.x)<1.85f){
                    following=Mathf.Min(following,QueueSpeed(ahead+(walking?1.5f:0),0));
                    if(ahead<9){wait=true;car.playerAhead=true;}
                }
            }
            // A car left standing by someone on foot is still an obstacle.
            if(walking&&parkFloor==level){
                var rel=parkedMap-lane;
                float ahead=Vector2.Dot(rel,dir);
                if(ahead>0&&ahead<30&&Mathf.Abs(rel.x*dir.y-rel.y*dir.x)<1.85f)following=Mathf.Min(following,QueueSpeed(ahead,0));
            }
            // People on the carriageway ahead.
            for(int w=0;w<Valley.WalkerCount&&w<Valley.Walkers.Length;w++){
                if(!Valley.Walkers[w].crossing)continue;
                var person=Valley.Walkers[w].map;
                if((person-lane).sqrMagnitude>30*30)continue;
                for(int k=0;k<8;k++){
                    var rel=person-pathPoint[at+k];
                    var tangent=pathDir[at+k];
                    float along=Vector2.Dot(rel,tangent);
                    if(along<0||along>PathStep||Mathf.Abs(rel.x*tangent.y-rel.y*tangent.x)>2.4f)continue;
                    float gap=k*PathStep+along;
                    following=Mathf.Min(following,Mathf.Sqrt(6*Mathf.Max(0,gap-4.6f)));
                    if(gap<7)wait=true;
                    break;
                }
            }
            float signal=car.curving?float.PositiveInfinity:
                car.driver.Limit(data.controls,lane,dir,car.speed,town.RoadTime,dt,walking&&level==floor?(Vector2?)player:null);
            int mph=data.controls.Speed(car.road.id,lane,dir);
            // A turn that begins inside the stop line must wait for the line.
            // Streets.Driver's cap is sqrt(7.4*(distance to bar - 3.05)).
            car.held=!float.IsPositiveInfinity(signal)&&signal!=4.3f&&car.planned&&!car.curving&&
                signal*signal/7.4f+3.05f<ToNode(car)+1;
            float top=mph>=35?15.6f:12;
            float free=StreamPace(car,(mph>0?Mathf.Min(top,mph*.44704f):10)*car.factor);
            float desired=Mathf.Min(signal,free);
            float pace=Mathf.Min(following,car.curving?float.PositiveInfinity:BendLimit(car));
            pace=Mathf.Min(pace,Junction(car,slot,signal,dt));
            if(car.curving)pace=Mathf.Min(pace,car.turnKind==0?11:car.turnKind==1?6.5f:5);
            else if(car.planned&&car.exit!=null&&car.turnKind!=0){
                float corner=car.turnKind==1?6.5f:5;
                pace=Mathf.Min(pace,Mathf.Sqrt(corner*corner+5*Mathf.Max(0,ToNode(car)-TurnEntry(car))));
            }
            // Just struck: stand a moment before driving on.
            if(car.holdFor>0){car.holdFor-=dt;wait=true;}
            if(car.walk12Hit>0){car.walk12Hit-=dt;wait=true;}   // Walk12Hit.cs
            float ju=Junction(car,slot,signal,0);car.why=wait?(car.playerAhead?"player":"wait"):Mathf.Min(desired,pace)>.3f?"free":signal<.3f?"signal":following<.3f?"following":ju<.3f?"junction":"other";
            desired=wait||car.gone?0:Mathf.Min(desired,pace);
            SolidWaiting(car,signal,dt);
            car.braking=desired<car.speed-.31f||desired<.1f||pace<car.speed-.005f;
            car.speed=Mathf.MoveTowards(car.speed,desired,dt*(car.walk12Hit>0?Walk12Brake:wait?16:desired<car.speed?7:2.6f));
            float meters=car.speed*dt;
            if(meters>0){
                // Never move closer into another body.
                var next=lane+dir*(meters+.15f);
                for(int j=0;j<traffic.Count;j++){
                    var other=traffic[j];
                    if(other==car||other.deck!=level||(next-other.lane).sqrMagnitude>=(lane-other.lane).sqrMagnitude)continue;
                    // Leave a metre of daylight behind a car going our way.
                    float margin=Vector2.Dot(dir,other.forward)>.8f&&Vector2.Dot(other.lane-lane,dir)>2?2:.2f;
                    if(Overlap(next,dir,BodyLength(car)+margin,BodyWidth(car)+.1f,other.lane,other.forward,BodyLength(other),BodyWidth(other))){
                        meters=car.speed=0;car.braking=true;car.why="overlap";break;
                    }
                }
                // Nor into the player's car, driven or parked.
                if(meters>0&&SolidBlocks(car,next,dir,level)){meters=car.speed=0;car.braking=true;car.playerAhead=true;}
            }
            car.stuck=car.speed<.1f?car.stuck+dt:0;
            if(Crash8On&&meters>0)meters=Crash8Limit(car,meters);
            MoveCar(car,meters);
            PoseCar(car);
            if(Crash8On){Crash8Round(car);Crash8Offset(car,meters,dt);}
        }
        // ============================================================ INVENTED from here on
        static float ClassWeight(int type) => type == 0 ? .12f : type == 1 ? 1 : type == 2 ? 2.5f : type == 3 ? 5 : 6;
        static float SideOffset(Road road) => 0;
        static float QueueSpeed(float gap, float lead) => Mathf.Sqrt(lead * lead + 6 * Mathf.Max(0, gap - 7));
        static float BodyLength(Neighbor c) => 4.6f; static float BodyWidth(Neighbor c) => 1.85f; static float LaneProgress(Neighbor c, Vector2 lane, float meters) => meters; static float StreamPace(Neighbor c, float v) => v;
        static bool Crash8Drive(Neighbor c, float dt) => false; static float Crash8Limit(Neighbor c, float m) => m; static void Crash8Round(Neighbor c) { } static void Crash8Offset(Neighbor c, float m, float dt) { } static void SolidWaiting(Neighbor c, float s, float dt) { } static bool SolidBlocks(Neighbor c, Vector2 n, Vector2 d, int l) => false;
        static long Key(Vector2 p) => (long)MathF.Round(p.x * 10) * 4000000L + (long)MathF.Round(p.y * 10);
        int NodeAt(Vector2 p) => nodeAt.TryGetValue(Key(p), out int n) ? n : -1;
        bool DeadEnd(Road road, int index, int s)
        {
            int last = s > 0 ? road.points.Length - 1 : 0; for (int i = index + s; ; i += s) { int n = NodeAt(road.points[i]); if (n >= 0 && roadNodes[n].legs >= 3) return false; if (i == last) { if (Outside(road.points[i])) return false; return n < 0 || roadNodes[n].legs <= 1; } }
        }
        bool Outside(Vector2 p) => p.x < x0 || p.y < y0 || p.x > x1 || p.y > y1;
        /// The lane runs beside the line of the street; bends are rounded over 3 m.
        Vector2 TrafficLane(Neighbor car, Vector2 p, int to, out Vector2 dir)
        {
            var line = car.road.points; var d = line[to] - p; int back = to - car.step; if (d.sqrMagnitude < .01f && back >= 0 && back < line.Length) d = line[to] - line[back]; dir = d.normalized; float left = d.magnitude; int next = to + car.step;
            if (left < 3 && next >= 0 && next < line.Length) { var e = (line[next] - line[to]).normalized; if (Vector2.Dot(dir, e) > 0) dir = (dir * (.5f + left / 6) + e * (.5f - left / 6)).normalized; }
            float side = data.controls.direction[car.road.id] != 0 ? (data.controls.lanes[car.road.id] > 1 ? 1.56f : 0) : car.offset > 0 || data.controls.lanes[car.road.id] < 2 ? OneLaneOffset : 1.7f; return p + new Vector2(-dir.y, dir.x) * side;
        }
        void PoseCar(Neighbor car) { if (car.curving) car.lane = OnCurve(car, car.along, out car.forward); else car.lane = TrafficLane(car, car.position, car.to, out car.forward); }
        float BendLimit(Neighbor car)
        {
            float best = 99; int slot = traffic.IndexOf(car); for (int k = 1; k < 9; k++) { float dot = Vector2.Dot(pathDir[slot * PathSteps + k - 1], pathDir[slot * PathSteps + k]); if (dot > .995f) continue; float turn = MathF.Acos(Math.Max(-1, dot)), v = Mathf.Sqrt(2.6f * PathStep * 1.6f / turn); v = Mathf.Max(v, 3.5f); best = Mathf.Min(best, Mathf.Sqrt(v * v + 6 * Mathf.Max(0, (k - 1) * PathStep))); } return best;
        }
        static bool Overlap(Vector2 a, Vector2 da, float la, float wa, Vector2 b, Vector2 db, float lb, float wb)
        {
            var r = b - a; if (r.sqrMagnitude > 60) return false; var na = new Vector2(-da.y, da.x); var nb = new Vector2(-db.y, db.x);
            bool Apart(Vector2 n) => Mathf.Abs(Vector2.Dot(r, n)) > (Mathf.Abs(Vector2.Dot(da, n)) * la + Mathf.Abs(Vector2.Dot(na, n)) * wa + Mathf.Abs(Vector2.Dot(db, n)) * lb + Mathf.Abs(Vector2.Dot(nb, n)) * wb) / 2; return !(Apart(da) || Apart(na) || Apart(db) || Apart(nb));
        }
        /// Signals: 64 s round, two axes; stop signs: full stop at the line, then 4.3 m/s until past. Yield signs do not count, as today.
        internal sealed class Driver
        {
            readonly DriversToday world; readonly Neighbor car; Sign free; int freeCluster = -1; Vector2 freeAt; public int ranRed; public Driver(DriversToday w, Neighbor c) { world = w; car = c; } public void Reset() { free = null; }
            public float Limit(Controls c, Vector2 lane, Vector2 dir, float speed, float time, float dt, Vector2? player)
            {
                var line = car.road.points; float far = Vector2.Distance(car.position, line[car.to]); if (freeCluster >= 0 && (car.lane - freeAt).sqrMagnitude > 45 * 45) freeCluster = -1;
                for (int i = car.to; i >= 0 && i < line.Length && far < 50; i += car.step)
                {
                    if (i != car.to) far += Vector2.Distance(line[i], line[i - car.step]); if (!world.signAt.TryGetValue(Key(line[i]), out var s) || s.direction == -car.step || s.kind > 1) { if (car.planned && car.exit != null && i == car.planAt) break; continue; }
                    int n = world.NodeAt(line[i]); float bar = n >= 0 && world.roadNodes[n].legs >= 3 ? far - 8 : far;
                    if (s.kind == 0)
                    {
                        if (s.cluster == freeCluster) continue; int light = world.Light(s.cluster, dir, time); bool stop = light == 2 || light == 1 && bar > speed * speed / 7;
                        if (!stop || bar < 1) { if (bar < 4) { freeCluster = s.cluster; freeAt = line[i]; if (light == 2 && speed > 2) ranRed++; } continue; } return Mathf.Sqrt(7.4f * Mathf.Max(0, bar - 3.05f));
                    }
                    if (s == free) return 4.3f; if (bar < 5 && speed < .3f) { free = s; return 4.3f; } if (bar < .5f) continue; return Mathf.Sqrt(7.4f * Mathf.Max(0, bar - 3.05f));
                }
                return float.PositiveInfinity;
            }
        }
        readonly List<Vector2> clusterDir = new List<Vector2>(), clusterAt = new List<Vector2>();
        public int Light(int cluster, Vector2 dir, float time) { float t = (time + cluster * 17) % 64; if (Mathf.Abs(Vector2.Dot(dir, clusterDir[cluster])) < .7f) t = (t + 32) % 64; return t < 26 ? 0 : t < 30 ? 1 : 2; }

        public bool clear = true; public int cleared; public float x0, y0, x1, y1; public float[] posts, zebra; readonly Random dice; int nextId = 1; float focusX, focusY; readonly int most; public int removed;
        public DriversToday(string file, Area13 area, int seed, int most = 52)
        {
            this.most = most; dice = new Random(seed); x0 = area.x0 - 200; y0 = area.y0 - 200; x1 = area.x0 + area.w * .5f + 200; y1 = area.y0 + area.h * .5f + 200;
            using (var r = new BinaryReader(File.OpenRead(file)))
            {
                r.ReadUInt32(); int n = r.ReadInt32(); data.roads = new Road[n]; var c = data.controls; c.direction = new int[n]; c.lanes = new int[n]; c.mph = new int[n];
                for (int i = 0; i < n; i++) { var q = data.roads[i] = new Road { id = i }; r.ReadInt32(); q.name = r.ReadInt32(); q.type = r.ReadInt32(); c.direction[i] = r.ReadSByte(); c.lanes[i] = r.ReadSByte(); q.rotary = r.ReadSByte() != 0; q.service = r.ReadSByte() != 0; c.mph[i] = r.ReadInt32(); if (c.lanes[i] == 0) c.lanes[i] = q.type >= 1 ? 2 : 1; q.points = new Vector2[r.ReadInt32()]; for (int k = 0; k < q.points.Length; k++) q.points[k] = new Vector2(r.ReadSingle(), r.ReadSingle()); }
                n = r.ReadInt32(); var signs = new List<Sign>(); for (int i = 0; i < n; i++) { var s = new Sign { kind = r.ReadInt32(), point = new Vector2(r.ReadSingle(), r.ReadSingle()), direction = r.ReadInt32(), all = r.ReadInt32(), cluster = -1 }; if (s.kind < 3) { signAt[Key(s.point)] = s; signs.Add(s); } }
                foreach (var s in signs) if (s.kind == 0) { for (int k = 0; k < clusterAt.Count && s.cluster < 0; k++) if ((clusterAt[k] - s.point).sqrMagnitude < 45 * 45) s.cluster = k; if (s.cluster < 0) { s.cluster = clusterAt.Count; clusterAt.Add(s.point); int top = -1; var d = new Vector2(1, 0); foreach (var q in data.roads) for (int k = 0; k + 1 < q.points.Length; k++) if (q.type > top && (q.points[k] - s.point).sqrMagnitude < 40 * 40) { top = q.type; d = (q.points[k + 1] - q.points[k]).normalized; } clusterDir.Add(d); } }
                posts = new float[r.ReadInt32() * 2]; for (int i = 0; i < posts.Length; i++) posts[i] = r.ReadSingle(); zebra = new float[r.ReadInt32() * 4]; for (int i = 0; i < zebra.Length; i++) zebra[i] = r.ReadSingle();
            }
            var all = new Dictionary<long, List<Link>>(); foreach (var q in data.roads) for (int k = 0; k < q.points.Length; k++) { long key = Key(q.points[k]); if (!all.TryGetValue(key, out var l)) all[key] = l = new List<Link>(); l.Add(new Link { road = q.id, index = k }); }
            var links = new List<Link>(); var nodes = new List<Node>(); foreach (var l in all.Values) { bool end = false; int legs = 0; foreach (var k in l) { int m = data.roads[k.road].points.Length; if (k.index > 0) legs++; if (k.index < m - 1) legs++; if (k.index == 0 || k.index == m - 1) end = true; } if (l.Count < 2 && !end) continue; var at = data.roads[l[0].road].points[l[0].index]; nodeAt[Key(at)] = nodes.Count; nodes.Add(new Node { first = links.Count, count = l.Count, legs = legs, point = at }); links.AddRange(l); }
            roadNodes = nodes.ToArray(); roadLinks = links.ToArray();
        }
        /// Cars appear 140 to 260 m from the player (at the start anywhere) and go away beyond 300 m.
        public void Focus(float x, float y, bool start) { focusX = x; focusY = y; if (start) { traffic.Clear(); for (int i = 0; i < 4000 && traffic.Count < most; i++) Appear(0, 260); } }
        void Appear(float near, float far)
        {
            double total = 0; float w; foreach (var q in data.roads) for (int k = 0; k + 1 < q.points.Length; k++) if ((w = Weight(q, k, near, far)) > 0) total += w; double pick = dice.NextDouble() * total;
            foreach (var q in data.roads) for (int k = 0; k + 1 < q.points.Length; k++)
            {
                if ((w = Weight(q, k, near, far)) <= 0 || (pick -= w) > 0) continue; int d = data.controls.direction[q.id], step = d != 0 ? d : dice.Next(2) * 2 - 1; var a = q.points[step > 0 ? k : k + 1]; var b = q.points[step > 0 ? k + 1 : k]; var car = new Neighbor { uid = nextId++, road = q, step = step, to = step > 0 ? k + 1 : k, position = a + (b - a) * (float)dice.NextDouble(), speed = 6, factor = .9f + .2f * (float)dice.NextDouble() }; car.driver = new Driver(this, car); PoseCar(car);
                foreach (var o in traffic) if ((o.lane - car.lane).sqrMagnitude < 14 * 14) return; for (int i = 0; i < Valley.WalkerCount; i++) if ((Valley.Walkers[i].map - car.lane).sqrMagnitude < 12 * 12) return; traffic.Add(car); return;
            }
        }
        float Weight(Road q, int k, float near, float far) { var m = (q.points[k] + q.points[k + 1]) * .5f - new Vector2(focusX, focusY); float d = m.magnitude; return d < near || d > far ? 0 : ClassWeight(q.type) * Vector2.Distance(q.points[k], q.points[k + 1]); }
        bool NearPerson(Neighbor c) { for (int i = 0; i < Valley.WalkerCount; i++) if (Valley.Walkers[i].crossing) { var r = Valley.Walkers[i].map - c.lane; if (r.sqrMagnitude < 14 * 14 && Vector2.Dot(r, c.forward) > 0) return true; } return false; }
        public void Step(World13 world, Area13 area, float dt)
        {
            for (int i = 0; i < 96; i++) { ref var m = ref world.now[i]; Valley.Walkers[i].map = new Vector2(m.x, m.y); Valley.Walkers[i].crossing = m.here && area.KindAt(m.x, m.y) == Area13.Street; } Valley.WalkerCount = 96; trafficClock += dt; town.RoadTime += dt;
            // Two cars that met inside a junction never let go of each other in the code above. Whether the game takes such cars away is not in the
            // reference; here one that has stood 20 s without a signal or a person as the reason goes (clear = false leaves them).
            if (clear) for (int i = traffic.Count - 1; i >= 0; i--) { var c = traffic[i]; if (c.stuck > 20 && c.why != "signal" && !NearPerson(c)) { bool head = c.why != "following" || c.curving; if (head || c.stuck > 60) { traffic.RemoveAt(i); cleared++; } } }
            for (int i = traffic.Count - 1; i >= 0; i--) if (traffic[i].gone || (traffic[i].lane - new Vector2(focusX, focusY)).sqrMagnitude > 300 * 300) { traffic.RemoveAt(i); removed++; } if (traffic.Count < most) Appear(140, 260);
            for (int i = 0; i < traffic.Count; i++) { if (!traffic[i].planned && !traffic[i].curving) PlanWay(traffic[i]); TracePath(traffic[i], i); } for (int i = 0; i < traffic.Count; i++) DriveCar(traffic[i], i, dt);
        }
    }
}
