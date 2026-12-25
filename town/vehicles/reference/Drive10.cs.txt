using System.Diagnostics;
using UnityEngine;

namespace Amherst
{
    public enum Drive10Surface { Asphalt, Gravel, Grass, Sand }

    // Our own tyres and body over the four wheel contacts. The WheelColliders keep the contact
    // and the springs; their friction is zero and every ground force comes from here. -nodrive10
    // restores the old grip. Off in the classic image harnesses unless -drive10 is given.
    public sealed partial class Homecoming
    {
        // ---- tune by hand ----
        const float Drive10GripX=.96f;                        // peak braking/drive friction, dry asphalt
        const float Drive10GripFront=1.17f,Drive10GripRear=1.23f; // peak cornering friction
        const float Drive10LoadFall=.12f;                      // friction lost per doubling of load
        const float Drive10WetGrip=.66f;
        const float Drive10PeakSlip=.11f,Drive10PeakAngle=.14f;   // ratio, tan(angle)
        const float Drive10Shape=1.42f;
        const float Drive10FrontDrive=.3f,Drive10RearDrive=1.7f;  // share of the torque law, per wheel
        const float Drive10BarFront=13000,Drive10BarRear=7000; // anti-roll, N per m of travel difference
        const float Drive10LatHeight=.03f,Drive10LongHeight=0; // where tyre forces act above the road
        const float Drive10Traction=.17f,Drive10TractionLoose=.42f; // wheelspin allowed: straight, turning on power
        const float Drive10Abs=.14f;
        const float Drive10Counter=.6f,Drive10CounterFrom=4;   // steering added per degree of slide past this
        const float Drive10Catch=1.3f,Drive10Spin=4.5f;        // yaw damping (1/s): hands off in a slide, past 28 degrees
        const float Drive10Angular=.2f;
        const int Drive10Substeps=8;

        struct Drive10Wheel {
            public Drive10Slip slip;
            public float omega,load,fx,fy,slideSpeed,power,demand,drive,vx,vy;
            public bool grounded;
            public Vector3 point,normal,forward,right;
            public Drive10Surface surface;
        }
        readonly Drive10Wheel[] drive10Wheels=new Drive10Wheel[4];
        readonly IDrive10Tyre drive10Tyre=new Drive10Pacejka();
        bool drive10Ready,drive10Fresh=true,drive10OnPad;
        int drive10Forced=-1;               // probe: surface override
        float drive10Wetness;
        long drive10Ticks,drive10Worst;int drive10Count;
        bool drive10Known;bool drive10Enabled;
        internal bool Drive10On{
            get{
                if(!drive10Known){drive10Known=true;drive10Enabled=!Valley.Has("-nodrive10")&&(!Valley.Classic||Valley.Has("-drive10"));}
                return drive10Enabled;
            }
        }
        // Body slip angle in degrees, positive when the car slides to its right.
        float Drive10Slide(){
            var v=chassis.linearVelocity;var r=chassis.rotation;
            float f=Vector3.Dot(v,r*Vector3.forward),s=Vector3.Dot(v,r*Vector3.right);
            if(f<3)return 0;
            return Mathf.Atan2(s,f)*Mathf.Rad2Deg;
        }
        // Counter-steer help: the front wheels lean towards where the car is really going.
        void Drive10Assist(float limit){
            if(!Drive10On)return;
            float slide=Drive10Slide(),over=Mathf.Abs(slide)-Drive10CounterFrom;
            if(over<=0)return;
            // The player's own correction gets the lock the slide needs.
            if(steering*slide>0)steerDegrees=steering*Mathf.Max(limit,Mathf.Min(Mathf.Abs(slide)*1.1f,32));
            steerDegrees=Mathf.Clamp(steerDegrees+Mathf.Sign(slide)*Mathf.Min(over*Drive10Counter,24),-37,37);
        }
        void Drive10Rest(){
            drive10Fresh=true;
            for(int i=0;i<4;i++)drive10Wheels[i]=default;
        }
        static void Drive10Grip(Drive10Surface surface,float wet,out float grip,out float peak,out float shape,out float rolling){
            peak=1;shape=Drive10Shape;
            switch(surface){
                case Drive10Surface.Gravel:grip=Mathf.Lerp(.66f,.6f,wet);peak=2.2f;shape=1.22f;rolling=.035f;break;
                case Drive10Surface.Grass:grip=Mathf.Lerp(.56f,.42f,wet);peak=1.9f;shape=1.26f;rolling=.06f;break;
                case Drive10Surface.Sand:grip=.55f;peak=2.4f;shape=1.15f;rolling=.11f;break;
                default:grip=Mathf.Lerp(1,Drive10WetGrip,wet);rolling=.013f;break;
            }
        }
        Drive10Surface Drive10Under(Vector3 at){
            if(drive10Forced>=0)return (Drive10Surface)drive10Forced;
            if(drive10OnPad)return Drive10Surface.Asphalt;
            if(floor!=null)return Drive10Surface.Asphalt;
            var p=new Vector2(at.x,-at.z);
            var patch=town.Tile(p);Color32 c=patch?.At(p)??default;
            if(!LooseGround(p,c))return Drive10Surface.Asphalt;
            var kind=GroundKind(p,false);
            return kind==Valley.Ground.Sand?Drive10Surface.Sand:kind==Valley.Ground.Dirt||c.r>c.g?Drive10Surface.Gravel:Drive10Surface.Grass;
        }
        void Drive10Prepare(){
            drive10Ready=true;
            for(int i=0;i<4;i++){
                var f=tires[i].forwardFriction;f.stiffness=0;tires[i].forwardFriction=f;
                var s=tires[i].sidewaysFriction;s.stiffness=0;tires[i].sidewaysFriction=s;
            }
            UnityEngine.Debug.Log("AMHERST drive10 ready: own combined-slip tyres, 4 contacts, "+Drive10Substeps+" substeps");
        }
        float Drive10Travel(WheelCollider tire,in WheelHit hit){
            // Compression from full droop, metres.
            float ext=(-tire.transform.InverseTransformPoint(hit.point).y-tire.radius)/tire.suspensionDistance;
            return (1-Mathf.Clamp01(ext))*tire.suspensionDistance;
        }
        // Before Physics.Simulate, every 10 ms step: find the contacts and apply the ground forces.
        void Drive10Step(float torque,float brake,bool handbrake,bool opposite,float gas,float turn){
            long began=Stopwatch.GetTimestamp();
            if(!drive10Ready)Drive10Prepare();
            var rot=chassis.rotation;
            Vector3 up=rot*Vector3.up,ahead=rot*Vector3.forward,velocity=chassis.linearVelocity;
            float u=Vector3.Dot(velocity,ahead);
            drive10Wetness=Mathf.Clamp01(Mathf.Max(rain,Valley.Wet));
            float kicked=Crash8On&&crash8Hot>1.7f&&crash8LastDv>3?.55f:1;
            chassis.angularDamping=Mathf.Min(chassis.angularDamping,Drive10Angular);
            // Contacts and anti-roll bars.
            WheelHit h0=default,h1=default,h2=default,h3=default;
            bool g0=tires[0].GetGroundHit(out h0),g1=tires[1].GetGroundHit(out h1),g2=tires[2].GetGroundHit(out h2),g3=tires[3].GetGroundHit(out h3);
            float barFront=g0&&g1?(Drive10Travel(tires[0],in h0)-Drive10Travel(tires[1],in h1))*Drive10BarFront:0;
            float barRear=g2&&g3?(Drive10Travel(tires[2],in h2)-Drive10Travel(tires[3],in h3))*Drive10BarRear:0;
            for(int i=0;i<4;i++){
                var tire=tires[i];
                ref var w=ref drive10Wheels[i];
                bool front=i<2;
                var hit=i==0?h0:i==1?h1:i==2?h2:h3;
                bool grounded=i==0?g0:i==1?g1:i==2?g2:g3;
                float bar=(front?barFront:barRear)*(i%2==0?1:-1);
                if(bar!=0)chassis.AddForceAtPosition(up*bar,tire.transform.position);
                float radius=tire.radius;
                var turned=rot*Quaternion.Euler(0,tire.steerAngle,0)*Vector3.forward;
                if(drive10Fresh)w.omega=Vector3.Dot(velocity,turned)/radius;
                // Drive, brake and aids for this wheel.
                float drive=braking?0:torque*(front?Drive10FrontDrive:Drive10RearDrive);
                float demand=brake;
                if(handbrake){
                    if(!front)demand+=3100;
                    else if(!opposite&&Mathf.Abs(u)>1)demand=0;   // only the rears lock
                }
                float inertia=.5f*tire.mass*radius*radius+(front?0:.9f);
                w.drive=drive;w.demand=demand;w.grounded=grounded;
                if(!grounded){
                    w.omega+=.01f*drive/inertia;
                    float dry=.01f*demand/inertia;
                    w.omega=Mathf.Abs(w.omega)<=dry?0:w.omega-Mathf.Sign(w.omega)*dry;
                    w.omega=Mathf.Clamp(w.omega,-180,180);
                    w.slip=default;w.load=w.fx=w.fy=w.slideSpeed=w.power=0;
                    continue;
                }
                w.point=hit.point;w.normal=hit.normal;
                var forward=Vector3.ProjectOnPlane(turned,hit.normal).normalized;
                var right=Vector3.Cross(hit.normal,forward);
                w.forward=forward;w.right=right;
                float now=Mathf.Clamp(hit.force+bar,0,14000);
                w.load=w.load<=0?now:Mathf.Lerp(w.load,now,.6f);
                var under=chassis.GetPointVelocity(hit.point);
                if(hit.collider.attachedRigidbody!=null)under-=hit.collider.attachedRigidbody.GetPointVelocity(hit.point);
                w.surface=Drive10Under(hit.point);
                Drive10Grip(w.surface,drive10Wetness,out float grip,out float peak,out float shape,out float rolling);
                float loaded=grip*Mathf.Clamp(1-Drive10LoadFall*(w.load/3650-1),.75f,1.15f);
                var patch=new Drive10Patch{
                    vx=Vector3.Dot(under,forward),vy=Vector3.Dot(under,right),radius=radius,load=w.load,
                    muX=loaded*Drive10GripX,muY=loaded*(front?Drive10GripFront:Drive10GripRear)*kicked,
                    peakX=Drive10PeakSlip*peak,peakY=Drive10PeakAngle*peak,shape=shape};
                float allowed=(Mathf.Abs(turn)>.5f&&gas>0?Drive10TractionLoose:Drive10Traction)*peak;
                bool locking=handbrake&&!front;
                float sumX=0,sumY=0,dt=Step/Drive10Substeps;
                for(int k=0;k<Drive10Substeps;k++){
                    patch.omega=w.omega;
                    drive10Tyre.Force(in patch,ref w.slip,dt,out float fx,out float fy);
                    sumX+=fx;sumY+=fy;
                    float engine=w.drive;
                    // Traction control: ease off a spinning wheel.
                    if(engine!=0&&!handbrake){
                        float spin=w.slip.x*Mathf.Sign(engine);
                        if(spin>allowed)engine*=Mathf.Clamp01(1-(spin-allowed)/.12f);
                    }
                    w.omega+=dt*(engine-radius*fx)/inertia;
                    float hold=w.demand;
                    // ABS: let a wheel that is about to lock roll again.
                    if(!locking&&hold>200&&Mathf.Abs(patch.vx)>2.5f&&w.slip.x*Mathf.Sign(patch.vx)<-Drive10Abs*peak)hold=0;
                    float stop=dt*hold/inertia;
                    w.omega=Mathf.Abs(w.omega)<=stop?0:w.omega-Mathf.Sign(w.omega)*stop;
                }
                w.fx=sumX/Drive10Substeps;w.fy=sumY/Drive10Substeps;
                w.vx=patch.vx;w.vy=patch.vy;
                float slip=w.omega*radius-patch.vx;
                w.slideSpeed=Mathf.Sqrt(slip*slip+patch.vy*patch.vy);
                w.power=Mathf.Sqrt(w.fx*w.fx+w.fy*w.fy)*w.slideSpeed;
                float resist=rolling*w.load*Mathf.Clamp(patch.vx,-1,1);
                chassis.AddForceAtPosition(forward*(w.fx-resist),hit.point+up*Drive10LongHeight);
                chassis.AddForceAtPosition(right*w.fy,hit.point+up*Drive10LatHeight);
                if(hit.collider.attachedRigidbody!=null&&!hit.collider.attachedRigidbody.isKinematic)
                    hit.collider.attachedRigidbody.AddForceAtPosition(-(forward*w.fx+right*w.fy),hit.point);
            }
            drive10Fresh=false;
            // The wheels turn as this model says: no torque inside the collider.
            for(int i=0;i<4;i++){
                // A wheel with exactly no torque gets PhysX's "sticky tyre" hold, which pins the car whatever
                // the friction is set to. A hair of torque keeps it off.
                tires[i].motorTorque=.001f;tires[i].brakeTorque=0;
                tires[i].rotationSpeed=drive10Wheels[i].omega*Mathf.Rad2Deg;
            }
            // Catching a slide.
            float slide=Mathf.Abs(Drive10Slide());
            if(!handbrake&&slide>6&&(g0||g1||g2||g3)){
                float yaw=chassis.angularVelocity.y;
                float k=(turn==0?Drive10Catch*Mathf.Clamp01((slide-6)/10):0)+Drive10Spin*Mathf.Clamp01((slide-28)/15);
                if(k>0&&kicked>=1)chassis.AddTorque(Vector3.up*(-yaw*k),ForceMode.Acceleration);
            }
            long spent=Stopwatch.GetTimestamp()-began;
            drive10Ticks+=spent;drive10Count++;if(drive10Count>5&&spent>drive10Worst)drive10Worst=spent;
        }
        // After Physics.Simulate: what each wheel was given, for the tests and the gearbox probe.
        void Drive10After(){
            for(int i=0;i<4;i++){
                tires[i].motorTorque=drive10Wheels[i].drive;
                tires[i].brakeTorque=drive10Wheels[i].demand;
            }
            Drive10Mark();
        }
    }
}
