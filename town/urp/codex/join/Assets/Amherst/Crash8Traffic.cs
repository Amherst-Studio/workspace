using System.Collections.Generic;
using UnityEngine;
using static Amherst.WorldData;

namespace Amherst
{
    // Other cars get shoved. A car about to be struck leaves its kinematic lane
    // box for a loose body of its own mass, comes to rest, waits with hazards and
    // either rejoins its lane or stays until nobody is looking.
    public sealed partial class Homecoming
    {
        partial class Neighbor {
            public int crash8;            // loose slot + 1, 0 while on its lane
            public int crash8Past;        // uid of a wreck being driven round
            public float crash8Want,crash8Swerve;
            public Vector2 crash8Blend;   // decaying offset after rejoining
            public void Crash8Fresh(){crash8=crash8Past=0;crash8Want=crash8Swerve=0;crash8Blend=default;}
        }
        const int Crash8Slots=8;
        sealed class Crash8Car {
            public GameObject go;public Rigidbody body;public BoxCollider box;public readonly SphereCollider[] wheels=new SphereCollider[4];
            public Neighbor car;public int uid,type,color;
            public bool active,parked,wreck,waiting;
            public float age,still,unseen,wait,travel,damage;
            public Mesh dent;
        }
        readonly Crash8Car[] crash8Cars=new Crash8Car[Crash8Slots];
        PhysicsMaterial crash8Tyre,crash8Panel;
        float crash8Banked;
        bool crash8NoParked,crash8Scripted; // probe only
        int crash8Woken,crash8Rejoined,crash8Retired;

        void Crash8CarsBuild(){
            crash8Tyre=new PhysicsMaterial("Loose tyre"){dynamicFriction=0,staticFriction=0,bounciness=0,frictionCombine=PhysicsMaterialCombine.Minimum};
            crash8Panel=new PhysicsMaterial("Loose panel"){dynamicFriction=.35f,staticFriction=.4f,bounciness=.1f,bounceCombine=PhysicsMaterialCombine.Maximum};
            for(int i=0;i<Crash8Slots;i++){
                var s=crash8Cars[i]=new Crash8Car();
                s.go=new GameObject("Crash8 loose car "+i);
                s.body=s.go.AddComponent<Rigidbody>();
                s.body.mass=1500;s.body.linearDamping=.05f;s.body.angularDamping=.3f;
                s.body.collisionDetectionMode=CollisionDetectionMode.ContinuousSpeculative;
                s.body.maxDepenetrationVelocity=3;
                s.box=s.go.AddComponent<BoxCollider>();s.box.sharedMaterial=crash8Panel;
                for(int w=0;w<4;w++){s.wheels[w]=s.go.AddComponent<SphereCollider>();s.wheels[w].sharedMaterial=crash8Tyre;}
                s.go.SetActive(false);
            }
        }
        int Crash8Free(){
            for(int i=0;i<Crash8Slots;i++)if(!crash8Cars[i].active)return i;
            // All in use: give up the oldest wreck that nobody sees.
            int best=-1;float oldest=8;
            for(int i=0;i<Crash8Slots;i++)if(crash8Cars[i].unseen>1&&crash8Cars[i].age>oldest){oldest=crash8Cars[i].age;best=i;}
            if(best>=0)Crash8Retire(best);
            return best;
        }
        Crash8Car Crash8Spawn(int type,Vector3 at,Quaternion turn,Vector3 velocity){
            if(crash8Cars[0]==null)Crash8CarsBuild();
            int i=Crash8Free();
            if(i<0)return null;
            var s=crash8Cars[i];
            float length=Valley.CarLength[type%Valley.CarLength.Length],width=Valley.CarWidth[type%Valley.CarWidth.Length];
            s.box.size=new Vector3(width,.95f,length);s.box.center=new Vector3(0,.88f,0);
            for(int w=0;w<4;w++){
                s.wheels[w].radius=.36f;
                s.wheels[w].center=new Vector3((w%2==0?1:-1)*(width*.5f-.3f),.36f,(w<2?1:-1)*(length*.5f-.85f));
            }
            s.go.transform.SetPositionAndRotation(at,turn);
            s.go.SetActive(true);
            s.body.position=at;s.body.rotation=turn;
            s.body.centerOfMass=new Vector3(0,.55f,0);
            s.body.inertiaTensor=new Vector3(2400,2700,800);s.body.inertiaTensorRotation=Quaternion.identity;
            s.body.linearVelocity=velocity;s.body.angularVelocity=Vector3.zero;
            s.active=true;s.parked=s.wreck=s.waiting=false;s.age=s.still=s.unseen=s.wait=s.damage=0;
            s.type=type;s.car=null;
            crash8Woken++;
            return s;
        }
        // A lane car becomes a loose body.
        bool Crash8Wake(Neighbor c){
            if(c.crash8!=0)return true;
            var turn=data.spans.Rotation(c.lane,Heading(c.forward),c.deck);
            var s=Crash8Spawn(c.type,data.spans.Position(c.lane,c.deck,0),turn,turn*Vector3.forward*c.speed);
            if(s==null)return false;
            s.car=c;s.uid=c.uid;s.color=c.color;s.travel=c.traveled;
            c.crash8=System.Array.IndexOf(crash8Cars,s)+1;
            c.holding=c.want=-1;c.crash8Past=0;c.crash8Want=0;
            for(int i=0;i<SolidCount;i++)if(solids[i]!=null&&solids[i].car==c){solids[i].car=null;solids[i].go.SetActive(false);}
            Physics.SyncTransforms();
            return true;
        }
        // A kerbside car is made loose where it stands, and leaves the parked list.
        bool Crash8WakeParked(in ParkedSlot slot){
            var turn=slot.pose.rotation;
            var at=(Vector3)slot.pose.GetColumn(3)-Vector3.up*.012f;
            var s=Crash8Spawn(slot.type,at,turn,Vector3.zero);
            if(s==null)return false;
            s.parked=true;s.wreck=true;s.color=slot.paint;
            var key=WorldData.Cell(slot.map);
            if(parkedCells.TryGetValue(key,out var list))
                for(int i=list.Count-1;i>=0;i--)if((list[i].map-slot.map).sqrMagnitude<.01f)list.RemoveAt(i);
            for(int i=parkedNear.Count-1;i>=0;i--)if((parkedNear[i].map-slot.map).sqrMagnitude<.01f)parkedNear.RemoveAt(i);
            Physics.SyncTransforms();
            return true;
        }
        // Just before a step: anything about to be hit hard enough goes loose first,
        // so that the solver shares the momentum.
        void Crash8Watch(){
            SolidShell();
            var v=chassis.linearVelocity;
            var mine=new Vector2(v.x,-v.z);
            if(solidLive)for(int i=0;i<SolidCount;i++){
                var s=solids[i];var c=s.car;
                if(c==null||!s.near||c.uid!=s.uid||c.deck!=floor||c.crash8!=0)continue;
                if((c.lane-shellMap).sqrMagnitude>8*8)continue;
                float gap=BoxGap(shellMap,shellForward,shellLength,shellWidth,c.lane,c.forward,BodyLength(c),BodyWidth(c),out var normal);
                float closing=Vector2.Dot(mine-c.forward*c.speed,normal);
                if(closing>1&&gap<.12f+closing*Step*3){
                    Strike(c,shellMap,normal,closing,speed);
                    Crash8Wake(c);
                }
            }
            if(mine.sqrMagnitude<1||crash8NoParked)return;
            if(Lots10Watch(mine))return;
            for(int i=0;i<parkedNear.Count;i++){
                var p=parkedNear[i];
                if((p.map-shellMap).sqrMagnitude>8*8)continue;
                // Wider than the "stop short" test for parked cars, so this comes first.
                float gap=BoxGap(shellMap,shellForward,shellLength+.8f,shellWidth+.12f,p.map,p.forward,p.length,p.width,out var normal);
                if(Vector2.Dot(mine,normal)>1&&gap<.12f+mine.magnitude*Step*3){Crash8WakeParked(in p);break;}
            }
            // A sliding loose car can strike others still on their lanes.
            if(solidLive)for(int k=0;k<Crash8Slots;k++){
                var l=crash8Cars[k];
                if(l==null||!l.active||l.body.linearVelocity.sqrMagnitude<4)continue;
                var at=SolidMap(l.body.position);var lv=SolidMap(l.body.linearVelocity);
                var lf=SolidMap(l.body.rotation*Vector3.forward).normalized;
                for(int i=0;i<SolidCount;i++){
                    var c=solids[i].car;
                    if(c==null||c.crash8!=0||(c.lane-at).sqrMagnitude>7*7)continue;
                    float gap=BoxGap(at,lf,Valley.CarLength[l.type%6],Valley.CarWidth[l.type%6],c.lane,c.forward,BodyLength(c),BodyWidth(c),out var normal);
                    float closing=Vector2.Dot(lv-c.forward*c.speed,normal);
                    if(closing>1.5f&&gap<.1f+closing*Step*3)Crash8Wake(c);
                }
            }
        }
        // Tyre forces for the loose cars: grip across, the driver on the brakes.
        void Crash8CarsStep(bool watch){
            if(watch)Crash8Watch();
            for(int i=0;i<Crash8Slots;i++){
                var s=crash8Cars[i];
                if(s==null||!s.active)continue;
                var body=s.body;
                var turn=body.rotation;
                if((turn*Vector3.up).y<.7f)continue;
                var v=body.linearVelocity;
                var right=turn*Vector3.right;var ahead=turn*Vector3.forward;
                float across=Vector3.Dot(v,right),along=Vector3.Dot(v,ahead);
                // Only on the ground.
                if(v.y>1.5f)continue;
                body.AddForce(-right*Mathf.Clamp(across,-7*Step,7*Step)-ahead*Mathf.Clamp(along,-(s.parked?5f:3.5f)*Step,(s.parked?5f:3.5f)*Step),ForceMode.VelocityChange);
                var spin=body.angularVelocity;
                spin.y*=1-1.6f*Step;
                body.angularVelocity=spin;
            }
        }
        // While the player is out of the car or parked the chassis sleeps: keep the
        // loose cars settling on the same 10 ms clock.
        void Crash8Idle(float dt){
            bool any=false;
            for(int i=0;i<Crash8Slots;i++)if(crash8Cars[i]!=null&&crash8Cars[i].active&&!crash8Cars[i].body.IsSleeping())any=true;
            if(!any&&!Rag10Loose||motoring){crash8Banked=0;return;}
            crash8Banked+=Mathf.Min(dt,.066f);
            while(crash8Banked>=Step){crash8Banked-=Step;Crash8CarsStep(false);Rag10PreStep();Physics.Simulate(Step);Rag10PostStep();}
        }
        // Contact from the player's side: remember the damage done to the other car.
        void Crash8Struck(Collider other){
            if(other==null)return;
            var body=other.attachedRigidbody;
            if(body==null)return;
            for(int i=0;i<Crash8Slots;i++){
                var s=crash8Cars[i];
                if(s==null||s.body!=body)continue;
                s.still=0;s.waiting=false;
                return;
            }
        }
        void Crash8CarsTick(float dt){
            for(int i=0;i<Crash8Slots;i++){
                var s=crash8Cars[i];
                if(s==null||!s.active)continue;
                var body=s.body;
                var p=body.position;
                var map=new Vector2(p.x,-p.z);
                if(s.car!=null&&(s.car.uid!=s.uid||s.car.crash8!=i+1||!traffic.Contains(s.car))){Crash8Release(i);continue;}
                if(float.IsNaN(p.x+p.y+p.z)||p.y<data.Height(map)-2){Crash8Retire(i);continue;}
                s.age+=dt;
                float far=(map-player).magnitude;
                bool seen=far<300&&Valley.Visible(p+Vector3.up*.9f,3.5f);
                s.unseen=seen?0:s.unseen+dt;
                bool still=body.linearVelocity.sqrMagnitude<.12f&&body.angularVelocity.sqrMagnitude<.09f;
                s.still=still?s.still+dt:0;
                if(s.car!=null&&!s.wreck&&s.still>.8f){
                    if(!s.waiting){s.waiting=true;s.wait=3+3*Valley.Hash01(s.uid,83);}
                    if(!Crash8CanDrive(s)){s.wreck=true;s.waiting=false;}
                    else if((s.wait-=dt)<=0&&(map-player).sqrMagnitude>4.6f*4.6f){Crash8Rejoin(i);continue;}
                }
                if(far>350||s.unseen>4&&far>28&&(s.wreck||s.age>30)||s.parked&&s.unseen>6&&far>60)Crash8Retire(i);
            }
        }
        bool Crash8CanDrive(Crash8Car s){
            if(s.damage>=2.5f)return false;
            var turn=s.body.rotation;
            if((turn*Vector3.up).y<.9f)return false;
            var rel=SolidMap(s.body.position)-s.car.lane;
            var dir=s.car.forward;
            var f=SolidMap(turn*Vector3.forward).normalized;
            return Mathf.Abs(rel.x*dir.y-rel.y*dir.x)<1.4f&&Mathf.Abs(Vector2.Dot(rel,dir))<12&&Vector2.Dot(f,dir)>.8f;
        }
        void Crash8Rejoin(int i){
            var s=crash8Cars[i];var c=s.car;
            var map=SolidMap(s.body.position);
            float ahead=Vector2.Dot(map-c.lane,c.forward);
            Crash8Release(i);
            if(ahead>0&&!c.curving&&!c.ride14){MoveCar(c,ahead);PoseCar(c);}
            c.crash8Blend=Vector2.ClampMagnitude(map-c.lane,6);
            c.lane+=c.crash8Blend;
            c.speed=c.startSpeed=0;c.holdFor=.8f;c.stuck=0;
            crash8Rejoined++;
        }
        void Crash8Release(int i){
            var s=crash8Cars[i];
            if(s.car!=null&&s.car.crash8==i+1)s.car.crash8=0;
            s.car=null;s.active=false;
            // Quitting tears the cars down in any order: this one may already be gone.
            if(s.go!=null)s.go.SetActive(false);
            if(s.dent!=null){Destroy(s.dent);s.dent=null;crash8Dents--;}
        }
        void Crash8Retire(int i){
            var s=crash8Cars[i];
            var c=s.car;
            Crash8Release(i);
            if(c!=null)traffic.Remove(c);
            crash8Retired++;
        }
        void Crash8CarsClear(){
            for(int i=0;i<Crash8Slots;i++)if(crash8Cars[i]!=null&&crash8Cars[i].active)Crash8Release(i);
        }
        void Crash8CarsDispose(){
            Crash8CarsClear();
            if(crash8Cars[0]==null)return;
            for(int i=0;i<Crash8Slots;i++){Destroy(crash8Cars[i].go);crash8Cars[i]=null;}
            Destroy(crash8Tyre);Destroy(crash8Panel);
        }
        // DriveCar's place for a loose car: publish the body's state to the others.
        bool Crash8Drive(Neighbor car,float dt){
            if(car.crash8==0)return false;
            var s=crash8Cars[car.crash8-1];
            var p=s.body.position;
            car.lane=new Vector2(p.x,-p.z);
            var f=s.body.rotation*Vector3.forward;
            var flat=new Vector2(f.x,-f.z);
            if(flat.sqrMagnitude>.05f)car.forward=flat.normalized;
            var v=s.body.linearVelocity;
            car.speed=Mathf.Max(0,v.x*car.forward.x-v.z*car.forward.y);
            car.braking=true;
            car.stuck=car.speed<.1f?car.stuck+dt:0;
            return true;
        }
        // A lane box is kinematic and would hurl a loose car: stop short of any
        // that lies in the way, whatever angle it came to rest at.
        float Crash8Limit(Neighbor car,float meters){
            var right=new Vector2(-car.forward.y,car.forward.x);
            for(int i=0;i<Crash8Slots;i++){
                var s=crash8Cars[i];
                if(s==null||!s.active||s.car==car)continue;
                var p=s.body.position;
                var rel=new Vector2(p.x,-p.z)-car.lane;
                float ahead=Vector2.Dot(rel,car.forward);
                if(ahead<=0||ahead>20||Mathf.Abs(p.y-data.Height(car.lane))>3&&car.deck==null)continue;
                var f=s.body.rotation*Vector3.forward;
                var flat=new Vector2(f.x,-f.z).normalized;
                float along=Mathf.Abs(Vector2.Dot(flat,car.forward)),across=Mathf.Abs(Vector2.Dot(flat,right));
                float length=Valley.CarLength[s.type%Valley.CarLength.Length],width=Valley.CarWidth[s.type%Valley.CarWidth.Length];
                if(Mathf.Abs(Vector2.Dot(rel,right))>.5f*(length*across+width*along+BodyWidth(car))+.2f)continue;
                float room=Mathf.Max(0,ahead-.5f*(length*along+width*across+BodyLength(car))-.9f);
                if(room>=meters+car.speed*car.speed/12)continue;
                meters=Mathf.Min(meters,room);
                car.speed=Mathf.Min(car.speed,Mathf.Sqrt(12*room));
                car.braking=true;
            }
            return RampRoom(car,meters);
        }
        // A stunt ramp on this car's side of the street: how far off, and how far left to pass it.
        const int RampPast=-77;
        bool RampAhead(Neighbor car,float swerved,out float ahead,out float want){
            ahead=want=0;
            if(!Side15Host.Side15RampsUp||car.curving)return false;
            var right=new Vector2(-car.forward.y,car.forward.x);
            float reach=Side15Host.Side15RampWide*.5f+BodyWidth(car)*.5f;
            for(int i=0;i<Side15Host.Side15RampAt.Length;i++){
                var rel=Side15Host.Side15RampAt[i]-car.lane;
                if(rel.sqrMagnitude>45*45||Mathf.Abs(Vector2.Dot(Side15Host.Side15RampWay[i],car.forward))<.9f)continue;
                ahead=Vector2.Dot(rel,car.forward);
                float side=Vector2.Dot(rel,right)+swerved;                // from the lane, not from where the swerve has put it
                if(ahead<-(Side15Host.Side15RampLen+BodyLength(car))*.5f-1||Mathf.Abs(side)>reach+.15f)continue;
                want=side-reach-.35f;
                return true;
            }
            return false;
        }
        float RampRoom(Neighbor car,float meters){
            if(!RampAhead(car,car.crash8Swerve,out float ahead,out float want)||ahead<0||car.crash8Swerve<want+.4f)return meters;
            float room=Mathf.Max(0,ahead-(Side15Host.Side15RampLen+BodyLength(car))*.5f-1.5f);
            if(room>=meters+car.speed*car.speed/12)return meters;
            car.speed=Mathf.Min(car.speed,Mathf.Sqrt(12*room));car.braking=true;
            return Mathf.Min(meters,room);
        }
        // Held up behind a wreck: go round on the left when that side is free.
        void Crash8Round(Neighbor car){
            if(!coop16ServerOn&&OwnRound16(car))return;
            if(RampAhead(car,0,out float near,out float round)){           // just posed on its lane, not yet offset
                if(car.crash8Past==RampPast)return;
                // Only into a free lane; until then the car waits in front of the ramp (see RampRoom).
                var across=new Vector2(-car.forward.y,car.forward.x);
                for(int k=0;k<traffic.Count;k++){
                    var o=traffic[k];if(o==car||o.deck!=car.deck)continue;
                    var at=o.lane-car.lane;
                    float a=Vector2.Dot(at,car.forward),b=Vector2.Dot(at,across);
                    if(a>-6&&a<near+45&&Mathf.Abs(b-round)<2.1f&&Vector2.Dot(o.forward,car.forward)<.5f)return;
                }
                car.crash8Past=RampPast;car.crash8Want=round;
                return;
            }
            if(car.crash8Past==RampPast){car.crash8Past=0;car.crash8Want=0;}
            if(car.crash8Past!=0){
                bool keep=false;
                for(int j=0;j<traffic.Count;j++){
                    var other=traffic[j];
                    if(other.uid!=car.crash8Past||other.crash8==0&&!Standing14(other))continue;
                    keep=Vector2.Dot(other.lane-car.lane,car.forward)>-6.5f&&(other.lane-car.lane).sqrMagnitude<20*20;
                }
                if(!keep){car.crash8Past=0;car.crash8Want=0;}
                return;
            }
            if(car.stuck<3.5f||car.curving)return;
            var right=new Vector2(-car.forward.y,car.forward.x);
            for(int j=0;j<traffic.Count;j++){
                var wreck=traffic[j];
                if(wreck==car||wreck.deck!=car.deck||!Standing14(wreck))continue;
                var rel=wreck.lane-car.lane;
                float ahead=Vector2.Dot(rel,car.forward),side=Vector2.Dot(rel,right);
                if(ahead<0||ahead>13||Mathf.Abs(side)>2.6f)continue;
                float half=.5f*(BodyLength(wreck)*Mathf.Abs(Vector2.Dot(wreck.forward,right))+BodyWidth(wreck)*Mathf.Abs(Vector2.Dot(wreck.forward,car.forward)));
                float want=side-half-BodyWidth(car)*.5f-.45f;
                if(want< -4.6f||want>0)continue;
                // Nobody coming the other way.
                bool clear=true;
                for(int k=0;k<traffic.Count&&clear;k++){
                    var o=traffic[k];
                    if(o==car||o==wreck||o.crash8!=0)continue;
                    var at=o.lane-car.lane;
                    float a=Vector2.Dot(at,car.forward),b=Vector2.Dot(at,right);
                    if(a>-5&&a<38&&Mathf.Abs(b-want)<2.1f)clear=false;
                }
                if(!clear)continue;
                car.crash8Past=wreck.uid;car.crash8Want=want;
                return;
            }
        }
        // After the lane pose is set: the swerve round a wreck and the rejoin offset.
        void Crash8Offset(Neighbor car,float meters,float dt){
            if(car.crash8Swerve!=0||car.crash8Want!=0){
                car.crash8Swerve=Mathf.MoveTowards(car.crash8Swerve,car.crash8Want,Mathf.Max(meters*.7f,car.crash8Past!=0?dt*.9f:0));
                car.lane+=new Vector2(-car.forward.y,car.forward.x)*car.crash8Swerve;
            }
            if(car.crash8Blend!=default){
                car.crash8Blend=Vector2.MoveTowards(car.crash8Blend,default,meters*.35f+dt*.1f);
                car.lane+=car.crash8Blend;
            }
        }
        // Drawn pose of a loose car, and the kerbside cars that have gone loose.
        Matrix4x4 Crash8Pose(Neighbor car)=>Matrix4x4.TRS(crash8Cars[car.crash8-1].body.position+Vector3.up*.012f,crash8Cars[car.crash8-1].body.rotation,Vector3.one);
        Mesh Crash8Shell(Neighbor car)=>car.crash8==0?null:crash8Cars[car.crash8-1].dent;
        void Crash8SubmitParked(){
            for(int i=0;i<Crash8Slots;i++){
                var s=crash8Cars[i];
                if(s==null||!s.active||!s.parked)continue;
                town.passing.Add(new Neighborhood.PassingCar{type=s.type,paint=s.color,parked=true,dent=s.dent,
                    pose=Matrix4x4.TRS(s.body.position+Vector3.up*.012f,s.body.rotation,Vector3.one)});
            }
        }
    }
}
