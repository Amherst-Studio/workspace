using System;
using System.Diagnostics;
using UnityEngine;
using static Amherst.WorldData;

namespace Amherst
{
    // Crashes: the rigidbody solves the hit. This file builds the compound body,
    // reads the contacts, keeps the map rules (water, edge, deep overlap) as a
    // push-out instead of a dead stop, and rights an overturned car. -nocrash
    // restores the old behaviour.
    public sealed partial class Homecoming
    {
        bool crash8Built,crash8Touring;
        GameObject crash8Cabin,crash8Nose;
        BoxCollider crash8CabinBox;
        CapsuleCollider crash8NoseShape;
        PhysicsMaterial crash8Skin;
        Vector3 crash8PreVelocity,crash8PreSpin,crash8Safe;
        Quaternion crash8SafeTurn;
        float crash8Hot,crash8Flipped,crash8Window,crash8Sum,crash8Best,crash8Reach,crash8SoundWait,crash8ScrapeWait;
        Vector3 crash8Point,crash8Normal;
        int crash8Stuck;
        bool crash8Told,crash8Kicked;
        Collider crash8Other;
        SolidBreakable crash8Break;
        Vector3 crash8BreakPoint,crash8BreakImpulse;
        // Read by the probe.
        int crash8Impacts,crash8Scrapes,crash8RuleHits,crash8Righted,crash8Broken;
        float crash8LastDv,crash8PeakDv;
        long crash8StepTicks,crash8StepWorst;int crash8StepCount;

        bool Crash8On=>!Valley.Off("crash");
        const float Crash8Damping=1.54f,Crash8LooseDamping=.22f;

        void Crash8Build(){
            crash8Built=true;
            crash8Skin=new PhysicsMaterial("Car panel"){dynamicFriction=.3f,staticFriction=.32f,bounciness=.12f,
                frictionCombine=PhysicsMaterialCombine.Minimum,bounceCombine=PhysicsMaterialCombine.Maximum};
            chassis.GetComponent<BoxCollider>().sharedMaterial=crash8Skin;
            crash8Cabin=new GameObject("Crash8 cabin");
            crash8Cabin.transform.SetParent(chassis.transform,false);
            crash8CabinBox=crash8Cabin.AddComponent<BoxCollider>();
            crash8CabinBox.sharedMaterial=crash8Skin;
            crash8Nose=new GameObject("Crash8 nose");
            crash8Nose.transform.SetParent(chassis.transform,false);
            crash8NoseShape=crash8Nose.AddComponent<CapsuleCollider>();
            crash8NoseShape.direction=0;crash8NoseShape.sharedMaterial=crash8Skin;
            chassis.gameObject.AddComponent<Crash8Body>();
            // Speculative, not swept: the swept mode stops the body without turning
            // it, so a corner hit would not spin the car.
            chassis.collisionDetectionMode=CollisionDetectionMode.ContinuousSpeculative;
            chassis.maxDepenetrationVelocity=4;
            chassis.maxAngularVelocity=9;
            var driver=new GameObject("Crash8 effects").AddComponent<Crash8Driver>();
            driver.game=this;
            Crash8FxBuild();
            crash8Touring=!touring;
            Crash8Shape();
            Physics.SyncTransforms();
            UnityEngine.Debug.Log("AMHERST crash ready: compound body, continuous collision, "+Crash8Slots+" loose cars");
        }
        // Cabin and rounded nose follow the selected car.
        void Crash8Shape(){
            if(crash8Touring==touring)return;
            crash8Touring=touring;
            // Read this car's dentable meshes now, not in the middle of the first hit.
            if(!Valley.Off("dents"))Crash8Prepare(touring?1:0);
            var shell=chassis.GetComponent<BoxCollider>();
            float top=touring?1.23f:1.17f;
            crash8CabinBox.size=new Vector3(1.46f,top-.94f,touring?1.65f:1.45f);
            crash8CabinBox.center=new Vector3(0,(top+.94f)*.5f,touring?-.18f:-.12f);
            float front=shell.center.z+shell.size.z*.5f;
            crash8NoseShape.radius=.2f;crash8NoseShape.height=shell.size.x-.06f;
            crash8NoseShape.center=new Vector3(0,.55f,front-.16f);
            // The explicit mass properties survive added colliders; set them again to be certain.
            chassis.centerOfMass=new Vector3(0,.393f,.05f);
            chassis.inertiaTensor=new Vector3(2020,2450,690);
            chassis.inertiaTensorRotation=Quaternion.identity;
        }
        // Before Physics.Simulate, every 10 ms step.
        void Crash8PreStep(){
            if(!Crash8On)return;
            if(!crash8Built)Crash8Build();
            Crash8Shape();
            crash8PreVelocity=chassis.linearVelocity;crash8PreSpin=chassis.angularVelocity;
            crash8Other=null;
            var up=chassis.rotation*Vector3.up;
            int grounded=0;
            for(int i=0;i<4;i++)if(tires[i].isGrounded)grounded++;
            var f=chassis.rotation*Vector3.forward;
            float along=Vector3.Dot(crash8PreVelocity,f),flat=new Vector2(crash8PreVelocity.x,crash8PreVelocity.z).magnitude;
            bool sliding=flat>7&&Mathf.Abs(along)<flat*.78f;
            bool loose=crash8Hot>0||grounded<2||up.y<.6f||sliding;
            chassis.angularDamping=Mathf.MoveTowards(chassis.angularDamping,loose?Crash8LooseDamping:Crash8Damping,Step*(loose?30:3));
            // Tyres let go for a moment after a hard hit so the car can spin.
            if(crash8Hot>1.7f&&crash8LastDv>3)for(int i=0;i<4;i++){
                var side=tires[i].sidewaysFriction;side.stiffness*=.55f;tires[i].sidewaysFriction=side;
            }
            Crash8CarsStep(true);
            Rag10PreStep();
        }
        // Called by Crash8Body while Physics.Simulate reports contacts.
        internal void Crash8Contact(Collision hit,bool enter){
            if(!Crash8On||hit.contactCount==0||Rag10Contact(hit,enter))return;
            // The middle of the touching patch, not whichever corner came first.
            int count=hit.contactCount;
            var at=hit.GetContact(0);
            var normal=at.normal;var point=at.point;
            var other=at.otherCollider;
            for(int i=1;i<count;i++){var next=hit.GetContact(i);normal+=next.normal;point+=next.point;}
            point/=count;normal=normal.sqrMagnitude>.01f?normal.normalized:at.normal;
            // Bottoming out on the road is not a crash.
            var up=chassis.rotation*Vector3.up;
            float dv=hit.impulse.magnitude/chassis.mass;
            // Bodies wedged into each other report the force that pries them apart, hundreds of m/s.
            // A hit can never take more speed than the two brought to it.
            dv=Mathf.Min(dv,hit.relativeVelocity.magnitude*1.5f+.12f);
            if(normal.y>.8f&&up.y>.7f&&dv<3)return;
            if(crash16Trace)Crash16Touch(hit,point,normal,dv,other);
            float closing=Mathf.Max(0,-Vector3.Dot(crash8PreVelocity+Vector3.Cross(crash8PreSpin,point-chassis.worldCenterOfMass),normal));
            // A jump landed on the wheels is not a crash either: up to a fall of 5 m it is a thump that hurts nobody.
            if(normal.y>.8f&&up.y>.7f&&closing<10)dv=Mathf.Min(dv,.6f);
            if(dv>.025f&&(enter||dv>.12f))Crash8Report(point,normal,dv,other,Mathf.Max(closing,Mathf.Abs(Vector3.Dot(hit.relativeVelocity,normal))));
            if(!enter||dv<=.025f){
                var slide=crash8PreVelocity-normal*Vector3.Dot(crash8PreVelocity,normal);
                if(slide.sqrMagnitude>6&&dv>.004f)Crash8Scrape(point,slide,normal);
            }else if(closing>1){
                var slide=crash8PreVelocity-normal*Vector3.Dot(crash8PreVelocity,normal);
                if(slide.sqrMagnitude>16)Crash8Scrape(point,slide,normal);
            }
            if(other!=null&&crash8Break==null&&other.attachedRigidbody==null&&other.TryGetComponent<SolidBreakable>(out var fragile)
                    &&enter&&hit.impulse.magnitude>fragile.strength){
                crash8Break=fragile;crash8BreakPoint=point;crash8BreakImpulse=hit.impulse;
            }
        }
        void Crash8Report(Vector3 point,Vector3 normal,float dv,Collider other,float closing){
            if(crash8Window<=0){crash8Window=.05f;crash8Sum=crash8Best=crash8Reach=0;crash8Kicked=false;}
            crash8Sum+=dv;
            // Several steps and several panels report one hit: together no more than its speed and the bounce.
            crash8Reach=Mathf.Max(crash8Reach,closing);
            if(!crash16Old)crash8Sum=Mathf.Min(crash8Sum,crash8Reach*1.25f+.5f);
            if(dv>crash8Best){crash8Best=dv;crash8Point=point;crash8Normal=normal;if(other!=null)crash8Other=other;Crash8Struck(other);}
        }
        // Right after Physics.Simulate.
        void Crash8PostStep(){
            if(!Crash8On)return;
            Rag10PostStep();
            long began=Stopwatch.GetTimestamp();
            if(crash8Break!=null){
                var item=crash8Break;crash8Break=null;
                // Keep the speed: only the strength of the thing is paid.
                var lost=crash8PreVelocity-chassis.linearVelocity;
                chassis.linearVelocity=crash8PreVelocity-Vector3.ClampMagnitude(lost,item.strength/chassis.mass);
                chassis.angularVelocity=Vector3.Lerp(crash8PreSpin,chassis.angularVelocity,.2f);
                item.Break(crash8BreakPoint,-crash8BreakImpulse);
                crash8Broken++;
            }
            if(crash8Hot>0)crash8Hot-=Step;
            if(crash8SoundWait>0)crash8SoundWait-=Step;
            if(crash8ScrapeWait>0)crash8ScrapeWait-=Step;
            if(crash8Window>0&&!crash8Kicked&&crash8Sum>6){crash8Kicked=true;Crash8Kick(crash8Point,crash8Normal,crash8Sum);}
            if(crash8Window>0&&(crash8Window-=Step)<=0&&crash8Sum>.7f)Crash8Impact(crash8Point,crash8Normal,crash8Sum);
            Crash8Upright();
            long spent=Stopwatch.GetTimestamp()-began;
            crash8StepTicks+=spent;crash8StepCount++;if(spent>crash8StepWorst)crash8StepWorst=spent;
        }
        // A hit off the centre line throws the car round: the solver's friction at
        // the corner otherwise eats most of the turn. Given in the same step as
        // the hit, so it comes out of the energy the hit removed.
        void Crash8Kick(Vector3 point,Vector3 normal,float dv){
            if(Mathf.Abs(normal.y)>=.5f)return;
            var lever=point-chassis.worldCenterOfMass;
            if(Mathf.Abs(Vector3.Dot(lever,chassis.rotation*Vector3.right))<=.45f)return;
            float yaw=Vector3.Cross(lever,normal*(dv*chassis.mass)).y/chassis.inertiaTensor.y;
            chassis.angularVelocity+=Vector3.up*Mathf.Clamp(yaw*.35f,-2.4f,2.4f);
        }
        void Crash8Impact(Vector3 point,Vector3 normal,float dv){
            crash8LastDv=dv;crash8PeakDv=Mathf.Max(crash8PeakDv,dv);
            crash8Impacts++;
            crash8Hot=2.5f;
            Crash8Shake(dv);
            Crash8Burst(point,normal,dv);
            Crash8Dent(point,normal,dv);
            if(crash8SoundWait<=0){crash8SoundWait=.14f;Crash8Sound(point,normal,dv);}
        }
        void Crash8Sound(Vector3 point,Vector3 normal,float dv){
            if(!On(Valley.Sys.Audio))return;
            var map=new Vector2(point.x,-point.z);
            var impact=new Valley.Impact{point=player,probe=map,normal=new Vector2(normal.x,-normal.z).normalized,heading=heading,forwardSpeed=dv,
                front=true,velocity=chassis.linearVelocity,safePosition=chassis.position,safeRotation=chassis.rotation};
            try{AudioImpact(in impact);}catch(Exception e){Fault(Valley.Sys.Audio,e);}
        }
        void Crash8Scrape(Vector3 point,Vector3 slide,Vector3 normal){
            if(crash8ScrapeWait>0)return;
            crash8ScrapeWait=.03f;crash8Scrapes++;
            Crash8Sparks(point,slide,normal);
            if(crash8SoundWait<=0){crash8SoundWait=.32f;Crash8Sound(point,normal,Mathf.Min(2.2f,slide.magnitude*.12f));}
        }

        // ---- the map rules ----
        // 0 clear, 1 pushed back out, 2 a person ahead: the old stop applies.
        int Crash8Judge(Vector2 centre,float nose,float u){
            var dir=Direction(nose);
            bool person=false;
            if(On(Valley.Sys.Folk))try{FolkDriveBlocked(centre,dir,u,ref person);}catch(Exception e){Fault(Valley.Sys.Folk,e);}
            if(person)return 2;
            bool deep=false;
            if(On(Valley.Sys.Traffic))try{TrafficDriveBlocked(centre,dir,u,ref deep);}catch(Exception e){Fault(Valley.Sys.Traffic,e);}
            float reach=u<0?-1.83f:1.92f;
            var probe=centre+dir*reach;
            var at=centre;
            bool bad=deep;
            if(!bad){
                if(BridgeBarrier(centre,.94f))bad=true;
                else if(BridgeBarrier(probe,.82f)){bad=true;at=probe;}
                else if(SolidWorldLive){
                    // Buildings, trees and props have colliders: only water, the edge
                    // of the map and a body already deep inside something.
                    if(town.Crash8Water(probe,.2f)){bad=true;at=probe;}
                    else bad=town.Crash8Water(centre,.6f)||town.Blocked(centre,.02f);
                }else{
                    if(town.Blocked(probe,.82f)){bad=true;at=probe;}
                    else bad=town.Blocked(centre,.91f);
                    if(!bad&&On(Valley.Sys.Kerbside))try{KerbsideDriveBlocked(centre,dir,u,ref bad);}catch(Exception e){Fault(Valley.Sys.Kerbside,e);}
                }
            }
            var safe=new Vector2(crash8Safe.x,-crash8Safe.z);
            if(!bad){crash8Stuck=0;crash8Safe=chassis.position;crash8SafeTurn=chassis.rotation;return 0;}
            // Outward normal: the free directions round the point that is inside.
            var free=Vector2.zero;
            for(int i=0;i<8;i++){
                var d=Direction(i*Mathf.PI/4);
                if(!town.Blocked(at+d*1.3f,.3f)&&!BridgeBarrier(at+d*1.3f,.3f))free+=d;
            }
            var back=safe-centre;
            var velocity=chassis.linearVelocity;
            if(free.sqrMagnitude<.1f)free=back.sqrMagnitude>.0004f&&back.sqrMagnitude<36?back:new Vector2(-velocity.x,velocity.z);
            if(free.sqrMagnitude<1e-4f)free=-dir;
            var out2=free.normalized;
            var n=new Vector3(out2.x,0,-out2.y);
            float into=Vector3.Dot(velocity,n);
            // Already leaving: let it go.
            if(into>.3f){crash8Stuck=0;return 0;}
            crash8RuleHits++;
            var from=chassis.position;
            if(back.sqrMagnitude<9)chassis.position=new Vector3(crash8Safe.x,from.y,crash8Safe.z);
            var changed=velocity-n*(into*1.2f);
            chassis.linearVelocity=changed;
            var lever=new Vector3(at.x,from.y,-at.y)-from;
            var spin=Vector3.Cross(lever,n*(-into*1.2f*chassis.mass)).y/chassis.inertiaTensor.y;
            chassis.angularVelocity+=Vector3.up*Mathf.Clamp(spin*.5f,-2.5f,2.5f);
            if(into<-1)Crash8Impact(new Vector3(at.x,from.y+.6f,-at.y),n,-into*1.2f);
            speed=Vector3.Dot(changed,chassis.rotation*Vector3.forward);
            // Nowhere to go for two seconds: back to the road.
            if(++crash8Stuck>200&&changed.sqrMagnitude<1){crash8Stuck=0;Recover();}
            return 1;
        }

        // ---- overturned ----
        void Crash8Upright(){
            float up=(chassis.rotation*Vector3.up).y;
            if(up>.35f||chassis.linearVelocity.sqrMagnitude>.8f||chassis.angularVelocity.sqrMagnitude>.5f){
                if(up>.6f){crash8Flipped=0;crash8Told=false;}
                return;
            }
            crash8Flipped+=Step;
            if(crash8Flipped>2.5f&&!crash8Told){crash8Told=true;Tell("R   Right the car",2.6f);}
            if(crash8Flipped<5)return;
            Crash8Right();
        }
        void Crash8Right(){
            crash8Flipped=0;crash8Told=false;crash8Righted++;
            var p=chassis.position;
            var map=new Vector2(p.x,-p.z);
            if(town.Blocked(map,.6f)){Recover();return;}
            var turn=data.spans.Rotation(map,heading,floor);
            var at=data.spans.Position(map,floor,.25f);
            chassis.position=at;chassis.rotation=turn;
            chassis.transform.SetPositionAndRotation(at,turn);
            chassis.linearVelocity=chassis.angularVelocity=Vector3.zero;
            speed=0;
            Physics.SyncTransforms();
        }
        // Repair, after R, a teleport or a visit to the garage.
        void Crash8Repair(){
            crash8Window=crash8Hot=crash8Flipped=0;crash8Told=false;crash8Stuck=0;
            crash8Safe=new Vector3(player.x,0,-player.y);
            Crash8Mend();
        }
    }
    public sealed partial class Neighborhood
    {
        // Water and the edge of the map: the only places with no collider to stop at.
        internal bool Crash8Water(Vector2 p,float margin){
            if(p.x< -10245||p.y< -8390||p.x>20995||p.y>13095)return true;
            var tile=Tile(p);if(tile==null)return true;
            if(AtFootbridge(p))return false;
            if(RiverBlocked(p,margin))return true;
            Color32 c=tile.At(p);
            if(Data.lakes.Nearby(tile.cell)){
                float shore=Data.lakes.Distance(p);
                if(shore>-.45f-margin){
                    var roadway=Data.Nearest(tile,p);
                    return roadway.distance>roadway.width+margin;
                }
                return !Reservoirs.AtIslets(p.x,p.y)&&shore<=-12.6f&&c.b>c.r*1.7f&&c.a!=9&&c.a!=10;
            }
            return c.b>c.r*1.7f;
        }
    }
}
