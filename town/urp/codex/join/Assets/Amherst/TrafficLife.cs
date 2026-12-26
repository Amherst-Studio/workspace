using System.Collections.Generic;
using UnityEngine;
using static Amherst.WorldData;

namespace Amherst
{
    // Living traffic. Cars keep the verified lane-length motion model of
    // Traffic.cs; this adds density by road, district and hour, turns at
    // junctions, queuing, giving way and an overlap guard. All storage is
    // allocated in TrafficStart. Every choice comes from Valley.Hash01.
    public sealed partial class Homecoming
    {
        partial class Neighbor {
            public int uid;
            // Chosen way through the next node ahead on this road.
            public int planAt=-1,planNode=-1,exitTo,exitStep,turnKind;
            public Road exit;
            public bool planned,curving,braking,gone,held;
            // Turn path: a cubic between the two lane poses, by arc length.
            public Vector2 c0,c1,c2,c3,exitPosition,nodePoint;
            public readonly float[] arc=new float[CurveSteps+1];
            public float along,planDistance,offset,factor,stuck,waited,cap;
            public int holding=-1,want=-1;
            public float wantSince;
            public void Fresh(){
                planAt=planNode=holding=want=-1;exit=null;planned=curving=braking=gone=false;
                along=stuck=waited=0;traveled=0;onLane=false;joinTarget=-1;speed=0;startSpeed=0;deck=null;driver.Reset();
                StreamFresh();SolidFresh();
            }
        }
        const int PoolCars=52,CurveSteps=16,PathSteps=13;
        static int LiveCars=>StreetLife?38:28;
        const float PathStep=3,OneLaneOffset=1.5f;
        struct RoadLink { public int road,index; }
        struct RoadNode { public Vector2 point; public int first,count,legs; }
        bool trafficLive;
        bool Living=>trafficLive&&!Valley.Off(Valley.Sys.Traffic);
        readonly Dictionary<Vector2,int> nodeIds=new Dictionary<Vector2,int>(48000);
        RoadNode[] roadNodes;
        RoadLink[] roadLinks;
        readonly Dictionary<Vector2Int,List<RoadLink>> roadCells=new Dictionary<Vector2Int,List<RoadLink>>();
        Neighbor[] carPool;
        Neighbor carProbe;
        readonly Vector2[] pathPoint=new Vector2[PoolCars*PathSteps],pathDir=new Vector2[PoolCars*PathSteps];
        const int SiteLimit=6000;
        readonly RoadLink[] sites=new RoadLink[SiteLimit];
        readonly float[] siteWeight=new float[SiteLimit];
        const int ChoiceLimit=32;
        readonly RoadLink[] choice=new RoadLink[ChoiceLimit];
        readonly int[] choiceStep=new int[ChoiceLimit],choiceKind=new int[ChoiceLimit];
        readonly float[] choiceWeight=new float[ChoiceLimit];
        float trafficClock,spawnClock,densityClock,retireClock;
        // Cost probe only: cars hold still while draw settings are compared.
        bool frozenTraffic,hiddenTraffic;
        int spawnSerial,carSerial,trafficTarget;
        // Running totals, read by the probe.
        int wentStraight,wentLeft,wentRight,retiredCars,spawnedCars;
        Vector2 countAt;float countRadius=float.PositiveInfinity;

        partial void TrafficStart(){
            if(data==null||data.roads==null||data.controls==null)return;
            BuildRoadGraph();
            carPool=new Neighbor[PoolCars];
            for(int i=0;i<PoolCars;i++)carPool[i]=new Neighbor();
            carProbe=new Neighbor();
            traffic.Capacity=Mathf.Max(traffic.Capacity,64);
            town.passing.Capacity=Mathf.Max(town.passing.Capacity,64);
            town.FleetSizes(Valley.CarLength,Valley.CarWidth);
            trafficLive=true;Valley.CarsOwned=true;
            SolidStart();
            FillStreets();
            int junctions=0;
            foreach(var n in roadNodes)if(n.legs>=3)junctions++;
            Debug.Log($"AMHERST traffic ready: {roadNodes.Length} road nodes, {junctions} junctions, {traffic.Count} cars, target {trafficTarget}");
            if(Valley.Has("-trafficProbe"))Debug.Log("AMHERST traffic probe armed");
        }
        partial void TrafficReset(){ if(Living){SolidClear();FillStreets();SolidPlace();} }
        partial void TrafficDispose(){ Valley.CarsOwned=false;Valley.CarCount=0;SolidDispose(); }

        void BuildRoadGraph(){
            var lists=new List<List<RoadLink>>(48000);
            var points=new List<Vector2>(48000);
            foreach(var road in data.roads){
                if(road.type<1||road.points.Length<2||System.Array.IndexOf(data.spans.buried,road.id)>=0)continue;
                for(int i=0;i<road.points.Length;i++){
                    var p=road.points[i];
                    if(!nodeIds.TryGetValue(p,out int id)){
                        nodeIds.Add(p,id=lists.Count);lists.Add(new List<RoadLink>(2));points.Add(p);
                    }
                    lists[id].Add(new RoadLink{road=road.id,index=i});
                    if(i==0)continue;
                    var key=WorldData.Cell((road.points[i-1]+p)*.5f);
                    if(!roadCells.TryGetValue(key,out var cell))roadCells.Add(key,cell=new List<RoadLink>());
                    cell.Add(new RoadLink{road=road.id,index=i});
                }
            }
            roadNodes=new RoadNode[lists.Count];
            var flat=new List<RoadLink>(64000);
            for(int n=0;n<lists.Count;n++){
                int legs=0;
                foreach(var link in lists[n]){
                    var line=data.roads[link.road].points;
                    if(link.index>0)legs++;
                    if(link.index<line.Length-1)legs++;
                }
                roadNodes[n]=new RoadNode{point=points[n],first=flat.Count,count=lists[n].Count,legs=legs};
                flat.AddRange(lists[n]);
            }
            roadLinks=flat.ToArray();
        }
        int NodeAt(Vector2 p)=>nodeIds.TryGetValue(p,out int id)?id:-1;
        // A way that runs out without meeting any other street.
        bool DeadEnd(Road road,int index,int step){
            var line=road.points;
            float length=0;
            for(int i=index+step;i>=0&&i<line.Length;i+=step){
                length+=Vector2.Distance(line[i],line[i-step]);
                int n=NodeAt(line[i]);
                if(n>=0&&(roadNodes[n].legs>=3||roadNodes[n].count>1))return false;
                if(length>260)return false;
            }
            return true;
        }
        static float ClassWeight(int type)=>type>=4?1.3f:type==3?1:type==2?.6f:.2f;

        // ------------------------------------------------------------ density
        static float HourFactor(float h){
            // Rush 7-9 and 16-18, steady by day, nearly empty around 3.
            if(h<4)return Mathf.Lerp(.15f,.05f,h/3);
            if(h<5.5f)return .08f;
            if(h<7)return Mathf.Lerp(.15f,1,(h-5.5f)/1.5f);
            if(h<=9)return 1;
            if(h<10)return Mathf.Lerp(1,.7f,h-9);
            if(h<15)return .7f;
            if(h<16)return Mathf.Lerp(.7f,1,h-15);
            if(h<=18)return 1;
            if(h<19.5f)return Mathf.Lerp(1,.55f,(h-18)/1.5f);
            if(h<22)return .42f;
            return Mathf.Lerp(.42f,.15f,(h-22)/2);
        }
        // The main roads fill up at going-to-work and going-home time.
        static float Rush(float h)=>!StreetLife?1:1+.25f*Mathf.Max(Mathf.Clamp01(1-Mathf.Abs(h-8)/1.6f),Mathf.Clamp01(1-Mathf.Abs(h-17)/1.8f));
        int DensityTarget(){
            float arterial=0,collector=0,local=0;
            var centre=WorldData.Cell(player);
            for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){
                if(!roadCells.TryGetValue(centre+new Vector2Int(i,j),out var list))continue;
                for(int k=0;k<list.Count;k++){
                    var road=data.roads[list[k].road];
                    var a=road.points[list[k].index-1];var b=road.points[list[k].index];
                    if(((a+b)*.5f-player).sqrMagnitude>300*300)continue;
                    float length=Vector2.Distance(a,b);
                    if(road.type>=3)arterial+=length;else if(road.type==2)collector+=length;else local+=length;
                }
            }
            var district=DistrictOf(player);
            float busy=district==Valley.District.Downtown?1.2f:district==Valley.District.Commercial?1.35f:
                district==Valley.District.College||district==Valley.District.Campus?1.1f:
                district==Valley.District.Woods||district==Valley.District.Rural?.75f:1;
            float peak=Mathf.Clamp((StreetLife?arterial/52+collector/105+local/800:arterial/70+collector/120+local/550)*busy,arterial+collector+local>200?3:0,LiveCars);
            float wanted=peak*HourFactor(Valley.Hour)*Mathf.Clamp01(Valley.Quality)*Rush(Valley.Hour);
            return Mathf.Min(LiveCars,Mathf.RoundToInt(wanted));
        }

        // ------------------------------------------------------------ spawning
        int GatherSites(float near,float far){
            int n=0;float total=0;
            var centre=WorldData.Cell(player);
            int reach=Mathf.CeilToInt(far/WorldData.Size);
            bool night=Valley.Hour<6||Valley.Hour>22;
            for(int i=-reach;i<=reach;i++)for(int j=-reach;j<=reach;j++){
                if(!roadCells.TryGetValue(centre+new Vector2Int(i,j),out var list))continue;
                for(int k=0;k<list.Count&&n<SiteLimit;k++){
                    var road=data.roads[list[k].road];
                    var a=road.points[list[k].index-1];var b=road.points[list[k].index];
                    float d=((a+b)*.5f-player).sqrMagnitude;
                    if(d>far*far||d<near*near)continue;
                    float w=ClassWeight(road.type);
                    if(night&&road.type<3)w*=.35f;
                    total+=w*Vector2.Distance(a,b);
                    sites[n]=list[k];siteWeight[n++]=total;
                }
            }
            return n;
        }
        Neighbor FreeCar(){
            for(int i=0;i<PoolCars;i++)if(!traffic.Contains(carPool[i]))return carPool[i];
            return null;
        }
        float SideOffset(Road road)=>data.controls.direction[road.id]==0&&data.controls.lanes[road.id]<2?OneLaneOffset:0;
        bool TrySpawn(int count,bool prefill){
            if(count==0||traffic.Count>=PoolCars)return false;
            int serial=++spawnSerial;
            float total=siteWeight[count-1];
            float pick=Valley.Hash01(serial,7919)*total;
            int lo=0,hi=count-1;
            while(lo<hi){int mid=(lo+hi)/2;if(siteWeight[mid]<pick)lo=mid+1;else hi=mid;}
            var road=data.roads[sites[lo].road];
            int end=sites[lo].index;
            int step=data.controls.direction[road.id];
            if(step==0)step=Valley.Hash01(serial,104729)<.5f?1:-1;
            int to=step>0?end:end-1,from=to-step;
            Vector2 a=road.points[from],b=road.points[to];
            float length=Vector2.Distance(a,b);
            if(length<1)return false;
            var p=Vector2.Lerp(a,b,.1f+.8f*Valley.Hash01(serial,611953));
            return SpawnAt(road,step,to,p,prefill,false)!=null;
        }
        // Put one car on a lane if the spot is clear and cannot be watched.
        Neighbor SpawnAt(Road road,int step,int to,Vector2 p,bool prefill,bool streamed){
            int from=to-step;
            if(traffic.Count>=PoolCars||from<0||from>=road.points.Length||to<0||to>=road.points.Length)return null;
            Vector2 a=road.points[from],b=road.points[to];
            float distance=Vector2.Distance(p,player);
            if(distance<(prefill?streamed?14:24:70))return null;
            // Never start on top of a junction, or into a cul-de-sac.
            int na=NodeAt(a),nb=NodeAt(b);
            if(na>=0&&roadNodes[na].legs>=3&&Vector2.Distance(p,a)<14)return null;
            if(nb>=0&&roadNodes[nb].legs>=3&&Vector2.Distance(p,b)<14)return null;
            if(!streamed&&DeadEnd(road,from,step))return null;
            var car=FreeCar();
            if(car==null)return null;
            car.Fresh();
            car.uid=++carSerial;
            car.road=road;car.step=step;car.to=to;car.position=p;
            int seed=unchecked(road.id*8317+carSerial*2381)&int.MaxValue;
            car.type=seed%6;car.color=(seed/23)%12;
            car.factor=.9f+.17f*Valley.Hash01(carSerial,31);
            car.offset=SideOffset(road);
            car.stream=streamed;
            car.lane=TrafficLane(car,p,to,out car.forward);
            if(!prefill&&distance<HiddenBeyond){
                var deckAt=data.spans.ForRoad(car.lane,road.id);
                // A wide margin: the view may be swinging round a corner.
                if(Valley.Visible(data.spans.Position(car.lane,deckAt,.9f),14))return null;
            }
            // In the player's own lane keep well clear.
            var rel=player-car.lane;
            float ahead=Vector2.Dot(rel,car.forward);
            if(Mathf.Abs(rel.x*car.forward.y-rel.y*car.forward.x)<2.5f&&ahead>-14&&ahead<(streamed&&prefill?22:34))return null;
            for(int i=0;i<traffic.Count;i++){
                var other=traffic[i];
                var gap=other.lane-car.lane;
                if(gap.sqrMagnitude<12*12)return null;
                if(Vector2.Dot(other.forward,car.forward)>.7f&&gap.sqrMagnitude<28*28&&
                   Mathf.Abs(gap.x*car.forward.y-gap.y*car.forward.x)<2.4f)return null;
            }
            car.speed=car.startSpeed=streamed?10:7;
            car.deck=data.spans.ForRoad(car.lane,road.id);
            traffic.Add(car);spawnedCars++;
            return car;
        }
        // After a teleport the streets are already busy.
        void FillStreets(){
            traffic.Clear();town.passing.Clear();
            spawnClock=densityClock=0;
            streamClock=0;
            TraceStream();
            trafficTarget=StreamTarget(DensityTarget());
            Valley.TrafficCap=trafficTarget;
            if(StreetLife)ParkedFill();
            StreamFill();
            int count=GatherSites(20,285);
            for(int i=0;i<900&&traffic.Count<trafficTarget;i++)TrySpawn(count,true);
            PublishCars();
            SubmitCars(0);
        }
        void RetireCars(){
            float farthest=0;int spare=-1;
            for(int i=traffic.Count-1;i>=0;i--){
                var car=traffic[i];
                if(car.ride14)continue;
                float d=coop16On?Coop16Nearest2(car.lane):(car.lane-player).sqrMagnitude;
                bool seen=d<300*300&&Valley.Visible(data.spans.Position(car.lane,car.deck,.9f),4);
                if(car.gone&&(!seen||car.stuck>7)||d>400*400||d>300*300&&!seen||
                   car.stuck>35&&(!seen&&d>30*30||car.stuck>90)){
                    traffic.RemoveAt(i);retiredCars++;continue;
                }
                if(!seen&&d>60*60&&!car.inStream&&d>farthest){farthest=d;spare=i;}
            }
            if(spare>=0&&spare<traffic.Count&&traffic.Count>trafficTarget){traffic.RemoveAt(spare);retiredCars++;}
        }

        // ------------------------------------------------------------ routing
        // Look for the next junction or way end on this road and pick a way out.
        void PlanWay(Neighbor car){
            if(car.ride14)return;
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
            if(car.ride14)return car.planDistance;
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
            if(car.ride14){Trace14(car,slot);return;}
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
        static bool Overlap(Vector2 a,Vector2 af,float al,float aw,Vector2 b,Vector2 bf,float bl,float bw){
            var d=b-a;
            if(d.sqrMagnitude>64)return false;
            var ar=new Vector2(-af.y,af.x);var br=new Vector2(-bf.y,bf.x);
            al*=.5f;aw*=.5f;bl*=.5f;bw*=.5f;
            return !Apart(af,d,al,af,ar,aw,bl,bf,br,bw)&&!Apart(ar,d,al,af,ar,aw,bl,bf,br,bw)&&
                   !Apart(bf,d,al,af,ar,aw,bl,bf,br,bw)&&!Apart(br,d,al,af,ar,aw,bl,bf,br,bw);
        }
        static bool Apart(Vector2 axis,Vector2 d,float al,Vector2 af,Vector2 ar,float aw,float bl,Vector2 bf,Vector2 br,float bw)=>
            Mathf.Abs(Vector2.Dot(d,axis))>al*Mathf.Abs(Vector2.Dot(af,axis))+aw*Mathf.Abs(Vector2.Dot(ar,axis))+
                bl*Mathf.Abs(Vector2.Dot(bf,axis))+bw*Mathf.Abs(Vector2.Dot(br,axis));
        static float BodyLength(Neighbor car)=>Valley.CarLength[car.type%Valley.CarLength.Length];
        static float BodyWidth(Neighbor car)=>Valley.CarWidth[car.type%Valley.CarWidth.Length];

        // ------------------------------------------------------------ the step
        // Probe only: heap growth and worst time of each part of the step.
        static readonly string[] partNames={"density","retire","spawn","plan","drive","publish"};
        readonly long[] partBytes=new long[6];
        readonly double[] partWorst=new double[6];
        // The same, counting this thread only: other systems' threads do not show.
        readonly long[] partMine=new long[6];
        long markBytes,markTime,markMine;
        int markCollections;
        void Mark(int part){
            if(!probing)return;
            long bytes=System.GC.GetTotalMemory(false),time=System.Diagnostics.Stopwatch.GetTimestamp();
            long mine=System.GC.GetAllocatedBytesForCurrentThread();
            partMine[part]+=mine-markMine;markMine=mine;
            partBytes[part]+=System.Math.Max(0,bytes-markBytes);
            partWorst[part]=System.Math.Max(partWorst[part],(time-markTime)*1000.0/System.Diagnostics.Stopwatch.Frequency);
            markBytes=bytes;markTime=time;
        }
        partial void TrafficTick(float dt){
            if(StreetLife&&Living)ParkedStep(dt);
            if(!trafficLive)return;
            if(coop16Client&&coop16CarsHeard){Coop16MirrorCars(dt);return;}
            long bytes=probing?System.GC.GetTotalMemory(false):0,began=System.Diagnostics.Stopwatch.GetTimestamp();
            trafficClock+=dt;
            if(probing){markMine=System.GC.GetAllocatedBytesForCurrentThread();markBytes=bytes;markTime=began;markCollections=System.GC.CollectionCount(0);}
            if(frozenTraffic){SubmitCars(0);return;}
            if((densityClock-=dt)<=0){densityClock=1;trafficTarget=StreamTarget(DensityTarget());if(coop16On){Coop16CountCars();trafficTarget=Mathf.Min(PoolCars-2,trafficTarget+coop16FarWant);}Valley.TrafficCap=trafficTarget;}
            Mark(0);
            if((retireClock-=dt)<=0){retireClock=.4f;RetireCars();}
            Mark(1);
            StreamStep(dt);
            if((spawnClock-=dt)<=0){
                spawnClock=.3f;
                if(traffic.Count-coop16FarCars<trafficTarget-coop16FarWant-streamShort){
                    int count=GatherSites(75,285);
                    for(int i=0;i<12;i++)if(TrySpawn(count,false))break;
                }
            }
            if(coop16On&&spawnClock>=.3f)Coop16SpawnAround();
            Mark(2);
            for(int i=0;i<traffic.Count;i++){
                var car=traffic[i];
                car.startSpeed=car.speed;
                if(!car.planned&&!car.curving&&!car.gone)PlanWay(car);
                TracePath(car,i);
            }
            Mark(3);
            for(int i=0;i<traffic.Count;i++)DriveCar(traffic[i],i,dt);
            Mark(4);
            PublishCars();
            SubmitCars(dt);
            SolidStep(dt);
            Mark(5);
            double ms=(System.Diagnostics.Stopwatch.GetTimestamp()-began)*1000.0/System.Diagnostics.Stopwatch.Frequency;
            probeTicks++;probeTickSum+=ms;if(ms>probeTickMax&&probeTicks>60)probeTickMax=ms;
            if(probing){
                probeBytes+=System.Math.Max(0,System.GC.GetTotalMemory(false)-bytes);
                if(ms>2)probeSlow++;
                if(ms>10){
                    probeVerySlow++;
                    if(probeVerySlow<=12)Debug.Log($"AMHERST traffic probe slow tick {ms:F1} ms, collections {System.GC.CollectionCount(0)-markCollections}");
                }
            }
        }
        void DriveCar(Neighbor car,int slot,float dt){
            if(Crash8Drive(car,dt))return;
            if(car.ride14){Drive14(car,slot,dt);return;}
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
            if(level==floor&&!aboard14&&!Coop16Riding&&!coop16ServerOn){
                var rel=player-lane;
                float ahead=Vector2.Dot(rel,dir);
                if(ahead>0&&ahead<30&&Mathf.Abs(rel.x*dir.y-rel.y*dir.x)<1.85f){
                    following=Mathf.Min(following,QueueSpeed(ahead+(walking?1.5f:0),0));
                    if(ahead<9){wait=true;car.playerAhead=true;}
                }
            }
            if(coop16On)Coop16Obstacles(car,lane,dir,level,ref following,ref wait);
            // A car left standing by someone on foot is still an obstacle.
            if(walking&&parkFloor==level&&!coop16ServerOn&&car.crash8Past!=OwnUid16){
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
                car.driver.Limit(data.controls,lane,dir,car.speed,town.RoadTime,dt,walking&&level==floor&&!aboard14?(Vector2?)player:null);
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
                        meters=car.speed=0;car.braking=true;break;
                    }
                }
                // Nor into the player's car, driven or parked.
                if(meters>0&&SolidBlocks(car,next,dir,level)){meters=car.speed=0;car.braking=true;car.playerAhead=true;}
            }
            car.stuck=car.speed<.1f?car.stuck+dt:0;
            if(Crash8On&&meters>0)meters=Crash8Limit(car,meters);
            if(meters>0)meters=Street13Limit(car,meters);
            MoveCar(car,meters);
            PoseCar(car);
            if(Crash8On){Crash8Round(car);Crash8Offset(car,meters,dt);}
        }
        void PoseCar(Neighbor car){
            if(car.curving)car.lane=OnCurve(car,car.along,out car.forward);
            else car.lane=TrafficLane(car,car.position,car.to,out car.forward);
            car.deck=data.spans.ForRoad(car.lane,car.road.id);
        }
        void SubmitCars(float dt){
            town.passing.Clear();town.model14=null;
            if(StreetLife)ParkedSubmit();
            Crash8SubmitParked();
            for(int i=0;i<traffic.Count&&!hiddenTraffic;i++){
                var car=traffic[i];
                var pose=car.crash8!=0?Crash8Pose(car):Matrix4x4.TRS(data.spans.Position(car.lane,car.deck,.012f),data.spans.Rotation(car.lane,Heading(car.forward),car.deck),Vector3.one);
                town.passing.Add(new Neighborhood.PassingCar{type=car.type,paint=car.color,travel=car.traveled,braking=car.braking,dent=Crash8Shell(car),pose=pose,own=ModelOwn14(car,pose)});
            }
        }
        void PublishCars(){
            int n=0;
            for(int i=0;i<traffic.Count&&n<Valley.Cars.Length;i++){
                var car=traffic[i];
                ref var c=ref Valley.Cars[n++];
                c.map=car.lane;c.forward=new Vector3(car.forward.x,0,-car.forward.y);
                c.pos=data.spans.Position(car.lane,car.deck,0);
                c.heading=Heading(car.forward);c.speed=car.speed;
                c.braking=car.braking;c.upper=car.deck!=null;c.type=car.type;c.id=car.uid;
                c.length=BodyLength(car);c.width=BodyWidth(car);
            }
            Valley.CarCount=n;
        }
    }

    public static class Traffic
    {
        // True when a moving car will pass within a few metres of this map
        // point, coming from no farther than "metres" away.
        public static bool Approaching(Vector2 map,float metres){
            for(int i=0;i<Valley.CarCount;i++){
                ref var car=ref Valley.Cars[i];
                var rel=map-car.map;
                if(rel.sqrMagnitude>metres*metres||car.speed<.3f)continue;
                var forward=new Vector2(car.forward.x,-car.forward.z);
                if(Vector2.Dot(rel,forward)>-1&&Mathf.Abs(rel.x*forward.y-rel.y*forward.x)<4)return true;
            }
            return false;
        }
    }
}
