using UnityEngine;
using static Amherst.WorldData;

namespace Amherst
{
    public sealed partial class Homecoming
    {
        // The physical chassis is independent of the render hierarchy. During a
        // map visit or a guided ride the route owns the pose and the body sleeps.
        Rigidbody chassis;
        readonly WheelCollider[] tires=new WheelCollider[4];
        bool motoring,braking,serviceSteps;
        float bankedTime,throttle,steerDegrees,reverseDelay;
        float rackDirection,rackAge,wheelbase,halfTrackRatio;
        const float Step=.01f;
        void CreateChassis(){
            Physics.simulationMode=SimulationMode.Script;
            var go=new GameObject("Valley GT · four wheel suspension");
            chassis=go.AddComponent<Rigidbody>();
            chassis.isKinematic=true;chassis.mass=1490;
            chassis.angularDamping=1.54f;chassis.linearDamping=.018f;
            var shell=go.AddComponent<BoxCollider>();
            shell.center=new Vector3(0,.64f,.075f);shell.size=new Vector3(1.98f,.74f,4.09f);
            chassis.centerOfMass=new Vector3(0,.393f,.05f);
            chassis.inertiaTensor=new Vector3(2020,2450,690);
            for(int i=0;i<4;i++){
                var t=new GameObject("Contact "+i).transform;
                t.SetParent(go.transform,false);
                t.localPosition=rims[i].localPosition+Vector3.up*.155f;
                var w=tires[i]=t.gameObject.AddComponent<WheelCollider>();
                w.radius=.3837f;w.mass=28;w.wheelDampingRate=.52f;
                w.suspensionDistance=.31f;
                w.suspensionSpring=new JointSpring{spring=41800,damper=5350,targetPosition=.78f};
                w.forceAppPointDistance=.21f;
                w.forwardFriction=Grip(.33f,1.19f,.85f,.81f);
                w.sidewaysFriction=Grip(.26f,i<2?1.08f:1.14f,.68f,.86f);
            }
            tires[0].ConfigureVehicleSubsteps(6,3,1);
            go.SetActive(false);
        }
        static WheelFrictionCurve Grip(float peak,float grip,float falloff,float slide){
            return new WheelFrictionCurve{extremumSlip=peak,extremumValue=grip,asymptoteSlip=falloff,asymptoteValue=slide,stiffness=1};
        }
        void ParkPhysics(){
            if(motoring){
                SetServiceSteps(false);
                chassis.linearVelocity=chassis.angularVelocity=Vector3.zero;
                chassis.isKinematic=true;chassis.gameObject.SetActive(false);
            }
            Drive10Rest();
            motoring=braking=false;bankedTime=steerDegrees=steering=throttle=reverseDelay=0;
        }
        void Engage(){
            // SelectVehicle places the four contact sockets before engagement.
            // Derive the rack from those hard points for each car.
            var right=tires[0].transform.localPosition;
            var left=tires[1].transform.localPosition;
            wheelbase=.5f*(right.z+left.z-tires[2].transform.localPosition.z-tires[3].transform.localPosition.z);
            halfTrackRatio=.5f*(right.x-left.x)/wheelbase;
            rackDirection=rackAge=0;
            chassis.transform.SetPositionAndRotation(data.spans.Position(player,floor,.018f),data.spans.Rotation(player,heading,floor));
            chassis.gameObject.SetActive(true);chassis.isKinematic=false;
            chassis.linearVelocity=chassis.transform.forward*speed;
            motoring=true;Physics.SyncTransforms();
        }
        // A narrow section of service drive 3438 crosses the detailed
        // blacktop. Resolve coarse verge samples against the actual paved
        // triangles. Off that patch, retain the original surface rule.
        bool LooseGround(Vector2 p,Color32 c){
            if(c.a==2||!(c.g>c.b*1.35f||c.r>c.b*1.46f))return false;
            if(p.x>=134.5f&&p.x<137.5f&&p.y>=-472.5f&&p.y< -466.5f){
                float lift=town.WalkLift(p);
                if(lift>.002f&&lift<.016f)return false;
            }
            return true;
        }
        void SteerRack(float turn,float v){
            // A tap should trim the line without throwing the car sideways.
            // Accelerate the rack over 100 ms of continuous input or release.
            // Deliberate countersteer can unwind immediately at the old rate.
            float command=turn==0?0:Mathf.Sign(turn);
            rackAge=command==rackDirection?Mathf.Min(.1f,rackAge+Step):Step;
            rackDirection=command;
            float rate=turn*steering<0?5.2f:turn==0?Mathf.Lerp(2.1f,6.55f,rackAge*10):Mathf.Lerp(1.44f,3.92f,rackAge*10);
            steering=Mathf.MoveTowards(steering,turn,Step*rate);
            float limit=Mathf.Clamp(Mathf.Atan(wheelbase*10.4f/(v*v+28))*Mathf.Rad2Deg+2.1f,4.6f,35);
            steerDegrees=limit*steering;
            Drive10Assist(limit);

            // Ackermann geometry. Both projected front axles intersect the
            // rear axle at the same point. Positive steering turns right.
            float tangent=Mathf.Tan(steerDegrees*Mathf.Deg2Rad);
            float split=halfTrackRatio*tangent;
            tires[0].steerAngle=Mathf.Atan(tangent/(1-split))*Mathf.Rad2Deg;
            tires[1].steerAngle=Mathf.Atan(tangent/(1+split))*Mathf.Rad2Deg;
        }
        void SetServiceSteps(bool active){
            if(serviceSteps==active)return;
            // Integrate the brake impulse in smaller tire steps while slowing.
            // The chassis and its single simulation clock stay at 100 Hz.
            tires[0].ConfigureVehicleSubsteps(6,active?6:3,active?3:1);
            serviceSteps=active;
        }
        float ServiceTorque(WheelCollider tire,WheelFrictionCurve grip,float demand){
            if(!tire.GetGroundHit(out var hit))return 0;
            // Use the velocity under this wheel, including yaw in a bend.
            // Reverse has the opposite tread and contact velocity signs.
            float road=Vector3.Dot(chassis.GetPointVelocity(hit.point),hit.forwardDir);
            float tread=tire.rpm*(2*Mathf.PI/60)*tire.radius*Mathf.Sign(road);
            float slip=1-tread/Mathf.Max(.65f,Mathf.Abs(road));

            // Brake bias follows the actual suspension load. The wheel's own
            // inertia (solid cylinder) also needs torque as it spins down.
            float capacity=tire.radius*(Mathf.Max(0,hit.force)*grip.extremumValue+
                .5f*tire.mass*Physics.gravity.magnitude)*grip.stiffness;
            // Bleed pressure beyond the grip peak, then restore as it rolls.
            float bleed=Mathf.InverseLerp(grip.extremumSlip*.9f,grip.asymptoteSlip,slip);
            return Mathf.Min(demand,capacity)*Mathf.SmoothStep(1,0,bleed);
        }
        void Motor(float dt,float gas,float turn,bool handbrake){
            if(!motoring){
                if(gas==0&&Mathf.Abs(speed)<.05f)return;
                Engage();
            }
            bankedTime+=dt;
            while(bankedTime>=Step){
                bankedTime-=Step;
                var rot=chassis.rotation;
                Vector3 velocity=chassis.linearVelocity;
                float u=Vector3.Dot(velocity,rot*Vector3.forward),v=Mathf.Abs(u);
                SteerRack(turn,v);
                bool opposite=gas*u<-.12f;
                if(opposite)reverseDelay=.21f;
                else reverseDelay=Mathf.Max(0,reverseDelay-Step);
                if(gas==0)reverseDelay=0;
                braking=handbrake||opposite||reverseDelay>0;
                float input=braking?0:gas;
                throttle=Mathf.MoveTowards(throttle,input,Step*(braking?22:5.4f));
                float torque=throttle*(throttle<0?510f:1070f)*Mathf.Clamp01(1-v/(throttle<0?10:47));
                float brake=opposite||reverseDelay>0?1930:gas==0?(v<.5f?1200:92):0;
                if(handbrake)brake=Mathf.Max(brake,890);
                TorqueHooks(gas,u,handbrake,ref torque,ref brake);
                // Leave the handbrake and final crawl/gear-change hold direct.
                bool service=opposite&&!handbrake&&v>.65f;
                SetServiceSteps(service&&!Drive10On);
                for(int i=0;i<4&&!Drive10On;i++){
                    var tire=tires[i];
                    bool front=i<2;
                    var pos=tire.transform.position;
                    var patch=town.Tile(new Vector2(pos.x,-pos.z));
                    Color32 c=patch?.At(new Vector2(pos.x,-pos.z))??default;
                    bool loose=floor==null&&LooseGround(new Vector2(pos.x,-pos.z),c);
                    var lateral=tire.sidewaysFriction;var longitudinal=tire.forwardFriction;
                    lateral.stiffness=(1-.105f*rain)*(loose?.59f:1f)*(handbrake&&!front?.29f:1f);
                    longitudinal.stiffness=(loose?.6f:1f)*(1-.12f*rain);
                    tire.sidewaysFriction=lateral;tire.forwardFriction=longitudinal;
                    float demand=brake+(handbrake&&!front?3100f:0)+(loose&&v>1?143:0);
                    tire.brakeTorque=service?ServiceTorque(tire,longitudinal,demand):demand;
                    tire.motorTorque=braking?0:torque*(front?.87f:1.13f);
                }
                chassis.AddForce(-velocity*(.56f*velocity.magnitude),ForceMode.Force);
                Crash8PreStep();
                if(Drive10On)Drive10Step(torque,brake,handbrake,opposite,gas,turn);
                Physics.Simulate(Step);
                Crash8PostStep();
                if(Drive10On)Drive10After();
                var p=chassis.position;var dir=chassis.rotation*Vector3.forward;
                // Standing on its nose or tail the body has no bearing of its own.
                float nose=Crash8On&&dir.x*dir.x+dir.z*dir.z<.1f?heading:Mathf.Atan2(dir.x,dir.z);
                Vector2 candidate=new Vector2(p.x,-p.z);
                // The streamed collision mesh supplies the road. Preserve the
                // footprint and shoreline masks for buildings and deep water.
                if(drive10OnPad){
                    // Probe test pad, above the map: no map rules.
                }else if(Crash8On){
                    // The solver owns the hit; the map rules push out, and only
                    // a person ahead still stops the car short.
                    int verdict=Crash8Judge(candidate,nose,u);
                    if(verdict==1)continue;
                    if(verdict==2){
                        if(ImpactHandled(candidate,nose,u))continue;
                        speed=0;ParkPhysics();Tell("Reverse out or press R to return to the road",1.8f);return;
                    }
                }else if(BridgeBarrier(candidate,.94f)||BridgeBarrier(candidate+Direction(nose)*(u<0?-1.83f:1.92f),.82f)||town.Blocked(candidate+Direction(nose)*(u<0?-1.83f:1.92f),.82f)||town.Blocked(candidate,.91f)||DriveBarred(candidate,nose,u)){
                    if(ImpactHandled(candidate,nose,u))continue;
                    speed=0;ParkPhysics();Tell("Reverse out or press R to return to the road",1.8f);return;
                }
                if(p.y<data.Height(candidate)-1.2f||!Crash8On&&Vector3.Dot(chassis.transform.up,Vector3.up)<.31f){
                    Recover();return;
                }
                player=candidate;heading=nose;Layer();
                speed=Vector3.Dot(chassis.linearVelocity,dir);
                StepHooks();
            }
        }
    }
}
