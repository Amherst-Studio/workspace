using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using static Amherst.WorldData;

// Fists and the bat, the people who take exception, and what lies on the ground.
// Left click (without dragging the view) or gamepad X punches on foot. Scripted: Key.Z.
namespace Amherst
{
    public sealed partial class Homecoming
    {
        struct Street13Person {
            public int slot,id,hits;
            public byte mode;            // 0 free, 1 standing and hit, 2 down, 3 fighting
            public float clock,swing;
        }
        struct Street13Drop { public bool on;public Vector2 map;public Vector3 at;public int amount;public float age; }
        readonly Street13Person[] street13People=new Street13Person[10];
        readonly Street13Drop[] street13Drops=new Street13Drop[10];
        readonly int[] street13Counted=new int[FolkCapacity];
        float street13Swing=-1,street13SinceSwing=9,street13PressAt;
        int street13Combo;bool street13Landed,street13Bat,street13Pressed;
        Vector2 street13PressPoint;
        readonly Vector2[] street13BatAt=new Vector2[3];
        readonly bool[] street13BatSet=new bool[3];
        readonly float[] street13BatAway=new float[3];
        Mesh street13BatMesh,street13BoxMesh;
        Material street13Wood,street13Green;

        static Mesh Street13Box(){
            var cube=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="Street13 box"};
            var v=new List<Vector3>(24);var t=new List<int>(36);
            for(int face=0;face<6;face++){
                Vector3 n=face<2?Vector3.right:face<4?Vector3.up:Vector3.forward;
                if(face%2==1)n=-n;
                var a=new Vector3(n.y,n.z,n.x);var b=Vector3.Cross(n,a);
                int at=v.Count;
                v.Add((n-a-b)*.5f);v.Add((n+a-b)*.5f);v.Add((n+a+b)*.5f);v.Add((n-a+b)*.5f);
                t.Add(at);t.Add(at+1);t.Add(at+2);t.Add(at);t.Add(at+2);t.Add(at+3);
            }
            cube.SetVertices(v);cube.SetTriangles(t,0);cube.RecalculateNormals();cube.RecalculateBounds();
            return cube;
        }
        // Along +Y from the knob (0) to the end of the barrel (.86 m).
        static Mesh Street13BatShape(){
            const int sides=10;
            float[] y={0,.03f,.06f,.35f,.62f,.83f,.86f},r={.026f,.028f,.015f,.018f,.033f,.033f,.012f};
            var v=new Vector3[y.Length*(sides+1)];var t=new int[(y.Length-1)*sides*6];
            for(int i=0;i<y.Length;i++)for(int s=0;s<=sides;s++){
                float a=s*Mathf.PI*2/sides;
                v[i*(sides+1)+s]=new Vector3(Mathf.Cos(a)*r[i],y[i],Mathf.Sin(a)*r[i]);
            }
            int n=0;
            for(int i=0;i<y.Length-1;i++)for(int s=0;s<sides;s++){
                int a=i*(sides+1)+s,b=a+sides+1;
                t[n++]=a;t[n++]=b;t[n++]=a+1;t[n++]=a+1;t[n++]=b;t[n++]=b+1;
            }
            var m=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name="Street13 bat",vertices=v,triangles=t};
            m.RecalculateNormals();m.RecalculateBounds();
            return m;
        }
        static Material Street13Paint(Color color,float smooth){
            var m=Valley.NewMaterial("Lit");
            if(m!=null){m.SetColor("_BaseColor",color);m.SetFloat("_Smoothness",smooth);}
            return m;
        }
        void Street13FightStart(){
            street13BoxMesh=Street13Box();street13BatMesh=Street13BatShape();
            street13Wood=Street13Paint(new Color(.55f,.34f,.16f),.45f);
            street13Green=Street13Paint(new Color(.12f,.5f,.2f),.3f);
        }
        void Street13FightDispose(){
            Street13FightClear();
            if(street13BoxMesh)Destroy(street13BoxMesh);
            if(street13BatMesh)Destroy(street13BatMesh);
            if(street13Wood)Destroy(street13Wood);
            if(street13Green)Destroy(street13Green);
        }
        void Street13FightClear(){
            for(int i=0;i<street13People.Length;i++){
                var p=street13People[i];
                if(p.mode!=0&&Street13Alive(p,out var f))f.pinned=false;
                street13People[i]=default;
            }
            for(int i=0;i<street13Drops.Length;i++)street13Drops[i].on=false;
            System.Array.Clear(street13Counted,0,street13Counted.Length);
            street13Swing=-1;street13Pressed=false;
        }
        bool Street13Alive(in Street13Person p,out Folk f){
            f=folkReady&&p.slot<folks.Length?folks[p.slot]:null;
            return f!=null&&f.alive&&f.id==p.id;
        }
        int Street13Record(int slot,Folk f){
            int free=-1;
            for(int i=0;i<street13People.Length;i++){
                if(street13People[i].mode!=0&&street13People[i].slot==slot&&street13People[i].id==f.id)return i;
                if(street13People[i].mode==0&&free<0)free=i;
            }
            if(free>=0)street13People[free]=new Street13Person{slot=slot,id=f.id,mode=1};
            return free;
        }
        void Street13Flee(Folk f,Vector2 away,Vector2 from){
            f.pinned=false;
            f.fleeWay=away.sqrMagnitude>.01f?away.normalized:Direction(f.heading);
            f.fleeWait=.35f;f.flee=4;f.gawkAt=from;
            Rag10Free(f);
        }
        void Street13Fighter(int slot,Folk f){
            int i=Street13Record(slot,f);
            if(i<0)return;
            street13People[i].mode=3;street13People[i].clock=1;
            f.pinned=true;f.flee=f.gawk=0;
            Rag10Free(f);
        }

        // ------------------------------------------------------------ input and swing
        bool Street13PunchPressed(){
            if(coop16Menu)return false;            // a click in a menu over a running world
            if(testing)return castTaps.Contains(Key.Z);
            var pad=Gamepad.current;
            if(pad!=null&&pad.buttonWest.wasPressedThisFrame)return true;
            var mouse=Mouse.current;
            if(mouse==null)return false;
            if(mouse.leftButton.wasPressedThisFrame){street13Pressed=true;street13PressAt=Time.unscaledTime;street13PressPoint=mouse.position.ReadValue();}
            if(!street13Pressed||!mouse.leftButton.wasReleasedThisFrame)return false;
            street13Pressed=false;
            // A drag turns the view; a click punches.
            return Time.unscaledTime-street13PressAt<.3f&&(mouse.position.ReadValue()-street13PressPoint).sqrMagnitude<14*14;
        }
        void Street13FightTick(float dt){
            street13SinceSwing+=dt;
            bool can=Feet13&&!inspecting&&!Move10Busy&&!Move10Limp;
            if(Street13PunchPressed()&&can&&street13Swing<0){
                street13Combo=street13SinceSwing<Street13ComboWindow?street13Combo%3+1:1;
                street13Swing=0;street13Landed=false;
                Street13FaceTarget();
            }
            if(street13Swing>=0){
                street13Swing+=dt;
                if(!street13Landed&&street13Swing>=Street13PunchAt){street13Landed=true;if(Feet13)Street13Land();}
                if(street13Swing>=Street13PunchTime+(street13Bat?.16f:0)){street13Swing=-1;street13SinceSwing=0;}
            }
            Street13PeopleTick(dt);
            Street13RunOvers();
            Street13GroundTick(dt);
        }
        int Street13Target(Vector2 dir){
            if(!folkReady)return -1;
            float reach=Street13PunchReach+(street13Bat?.4f:0),best=reach*reach;int found=-1;
            for(int i=0;i<folks.Length;i++){
                var f=folks[i];
                if(!f.alive||f.rag!=null||f.state==FolkState.Sitting)continue;
                var rel=f.map-player;
                float d=rel.sqrMagnitude;
                if(d<best&&Vector2.Dot(rel.normalized,dir)>.2f){best=d;found=i;}
            }
            return found;
        }
        void Street13FaceTarget(){
            var dir=Direction(bodyAngle);
            int i=Street13Target(dir);
            if(i<0)i=Street13Target(Direction(heading));
            if(i>=0)bodyAngle=Heading(folks[i].map-player);
        }
        void Street13Land(){
            var dir=Direction(bodyAngle);
            bool finisher=street13Bat||street13Combo==3;
            if(Street13PunchOfficer(dir,finisher))return;
            int i=Street13Target(dir);
            if(i<0)return;
            var f=folks[i];
            int r=Street13Record(i,f);
            if(r<0)return;
            var p=street13People[r];
            p.hits++;
            // A passer-by goes down at once. Someone squaring up takes the whole combination.
            bool down=p.mode!=3||finisher||p.hits>=3;
            street13Counted[i]=f.id;
            Street13Thump(f.map);
            if(down){
                var push=new Vector3(dir.x,0,-dir.y)*(street13Bat?4.5f:2.8f)+Vector3.up*.8f;
                f.pinned=false;
                if(Rag10On&&Rag10Hit(i,push,3)){p.mode=2;p.clock=0;p.hits=0;Street13Leaves(f.map,i);}
                else{p.mode=0;Street13Flee(f,f.map-player,player);}
            }else f.flinch=1;
            street13People[r]=p;
            Street13Crime(Street13HeatPunch,1,f.id);
        }
        // The stock thump, when the audio system is running.
        void Street13Thump(Vector2 at){
            if(!On(Valley.Sys.Audio)||chassis==null)return;
            Rag10Thump(data.World(at,1.3f),street13Bat?8:4.5f);
        }
        void Street13Leaves(Vector2 at,int slot){
            for(int i=0;i<street13Drops.Length;i++){
                if(street13Drops[i].on)continue;
                var spot=at+Direction(Valley.Hash01(++street13Serial,431)*Mathf.PI*2)*.6f;
                if(town.InBuilding(spot))spot=at;
                street13Drops[i]=new Street13Drop{on=true,map=spot,at=data.World(spot,town.WalkLift(spot)+.04f),
                    amount=Street13DropLeast+Valley.HashInt(street13Serial*31+slot,Street13DropMost-Street13DropLeast+1)};
                return;
            }
        }

        // ------------------------------------------------------------ afterwards
        void Street13PeopleTick(float dt){
            for(int i=0;i<street13People.Length;i++){
                var p=street13People[i];
                if(p.mode==0)continue;
                if(!Street13Alive(p,out var f)){street13People[i]=default;continue;}
                p.clock+=dt;p.swing=Mathf.Max(0,p.swing-dt);
                if(p.mode==1&&p.clock>6)p.mode=0;
                else if(p.mode==2&&f.rag==null){
                    if(Valley.Hash01(f.id,881)<.3f&&Feet13&&(f.map-player).sqrMagnitude<100){
                        p.mode=3;p.clock=0;f.pinned=true;f.flee=f.gawk=0;
                    }else{p.mode=0;Street13Flee(f,f.map-player,player);}
                }else if(p.mode==3){
                    var to=player-f.map;
                    float d=to.magnitude;
                    if(f.rag!=null){p.mode=2;f.pinned=false;}
                    else if(!Feet13||d>18||p.clock>25){p.mode=0;Street13Flee(f,-to,player);}
                    else{
                        f.heading=FolkTurn(f.heading,Heading(to),8*dt);
                        Rag10Walk(f,d>1.15f?to/d*2.6f:default,dt,false);
                        if(d<1.4f&&p.clock>1.1f&&!Move10Limp){p.clock=0;p.swing=Street13PunchTime;}
                        // The blow lands partway through the swing.
                        if(p.swing>0&&p.swing<=Street13PunchTime-Street13PunchAt&&p.swing+dt>Street13PunchTime-Street13PunchAt&&d<1.5f){
                            Street13Hurt(Street13FighterPunch);Street13Thump(player);
                        }
                    }
                }
                street13People[i]=p;
            }
        }
        // A person who went down in front of a moving car the player is driving.
        void Street13RunOvers(){
            if(!folkReady)return;
            for(int i=0;i<folks.Length;i++){
                var f=folks[i];
                if(!f.alive||f.rag==null||f.rag.rising||street13Counted[i]==f.id)continue;
                if(Feet13||Mathf.Abs(Pace13)<2.5f||(f.map-player).sqrMagnitude>36)continue;
                street13Counted[i]=f.id;
                Street13Crime(Street13HeatRunOver,1,f.id);
            }
        }
        void Street13GroundTick(float dt){
            for(int i=0;i<street13Drops.Length;i++){
                if(!street13Drops[i].on)continue;
                street13Drops[i].age+=dt;
                if(street13Drops[i].age>60){street13Drops[i].on=false;continue;}
                if(Feet13&&!Move10Limp&&(street13Drops[i].map-player).sqrMagnitude<1.3f*1.3f){
                    street13Drops[i].on=false;
                    StreetPay(street13Drops[i].amount,"picked up");
                }
            }
            for(int i=0;i<street13BatSpots.Length;i++){
                if(street13BatAway[i]>0){street13BatAway[i]-=dt;continue;}
                var spot=street13BatSpots[i];
                if(!street13BatSet[i]){
                    if((spot-player).sqrMagnitude>130*130||!town.Resident(WorldData.Cell(spot)))continue;
                    street13BatSet[i]=true;
                    street13BatAt[i]=SidewalkNear(spot,out var walk)&&!town.Blocked(walk,.3f)?walk:spot;
                }
                if(Feet13&&!street13Bat&&!Move10Limp&&(street13BatAt[i]-player).sqrMagnitude<1.3f*1.3f){
                    street13Bat=true;street13BatAway[i]=90;
                    Tell("You picked up a bat  /  Click to swing",3);
                }
            }
        }

        // ------------------------------------------------------------ posing and drawing
        static void Street13Bend(Transform bone,Transform child,Vector3 want,float weight){
            var now=(child.position-bone.position).normalized;
            bone.rotation=Quaternion.FromToRotation(now,Vector3.Slerp(now,want.normalized,weight))*bone.rotation;
        }
        // kind: 1 right jab, 2 left cross, 3 right hook, 4 two-handed bat swing. t: 0..1.
        static void Street13Arm(CastRig rig,int kind,float t){
            var body=rig.body;
            Vector3 f=body.forward,r=body.right,u=Vector3.up;
            float w=Mathf.Sin(Mathf.PI*Mathf.Clamp01(t)),reach=Mathf.Clamp01((t-.2f)*2.2f);
            if(kind==4){
                var sweep=Vector3.Slerp(r*1.1f-f*.35f+u*.25f,-r*.8f+f*.7f,Mathf.SmoothStep(0,1,reach));
                Street13Bend(rig.right.upper,rig.right.lower,sweep-u*.35f,w);
                Street13Bend(rig.right.lower,rig.right.wrist,sweep+f*.3f,w);
                Street13Bend(rig.left.upper,rig.left.lower,f+r*.5f*(1-reach)-u*.4f,w);
                Street13Bend(rig.left.lower,rig.left.wrist,f+r*(.9f-reach),w);
                return;
            }
            var side=kind==2?rig.left:rig.right;
            var out_=kind==2?-r:r;
            var upper=kind==3?Vector3.Slerp(out_+f*.2f,f-out_*.2f,reach):Vector3.Slerp(-u+f*.1f+out_*.2f,f-out_*.15f+u*.05f,reach);
            var fore=kind==3?Vector3.Slerp(f+u*.2f,-out_+f*.6f,reach):Vector3.Slerp(f*.6f+u,f-out_*.1f,reach);
            Street13Bend(side.upper,side.lower,upper,w);
            Street13Bend(side.lower,side.wrist,fore,w);
        }
        void Street13FightLate(float dt){
            var params_=new RenderParams(street13Green){receiveShadows=true,shadowCastingMode=ShadowCastingMode.On};
            if(street13Green!=null)for(int i=0;i<street13Drops.Length;i++){
                if(!street13Drops[i].on||!Valley.Visible(street13Drops[i].at,.4f))continue;
                Graphics.RenderMesh(params_,street13BoxMesh,0,
                    Matrix4x4.TRS(street13Drops[i].at,Quaternion.Euler(0,i*47,0),new Vector3(.17f,.04f,.085f)));
            }
            // Additive on a freshly posed skeleton: never while time stands still.
            bool mine=Feet13&&walker.gameObject.activeSelf&&!Move10Limp;
            if(dt>0&&mine&&street13Swing>=0)
                Street13Arm(activePerson,street13Bat?4:street13Combo,street13Swing/(Street13PunchTime+(street13Bat?.16f:0)));
            if(dt>0&&folkReady)for(int i=0;i<street13People.Length;i++){
                var p=street13People[i];
                if(p.mode!=3||p.swing<=0||!Street13Alive(p,out var f)||f.near<0||f.rag!=null)continue;
                Street13Arm(folkPool[f.near],1,1-p.swing/Street13PunchTime);
            }
            if(street13Wood==null)return;
            var wood=new RenderParams(street13Wood){receiveShadows=true,shadowCastingMode=ShadowCastingMode.On};
            if(street13Bat&&mine){
                var hand=activePerson.right;
                var fore=(hand.wrist.position-hand.lower.position).normalized;
                var axis=street13Swing>=0?(fore+walker.forward*.25f).normalized:(walker.forward*.8f-Vector3.up*.45f).normalized;
                Graphics.RenderMesh(wood,street13BatMesh,0,
                    Matrix4x4.TRS(hand.wrist.position+fore*.06f-axis*.08f,Quaternion.FromToRotation(Vector3.up,axis),Vector3.one));
            }
            // Waiting to be picked up: standing, turning slowly.
            for(int i=0;i<street13BatSpots.Length;i++){
                if(!street13BatSet[i]||street13BatAway[i]>0)continue;
                var at=data.World(street13BatAt[i],town.WalkLift(street13BatAt[i])+.2f);
                if(!Valley.Visible(at,1))continue;
                Graphics.RenderMesh(wood,street13BatMesh,0,
                    Matrix4x4.TRS(at,Quaternion.Euler(12,Valley.Time*70,0),Vector3.one));
            }
        }
    }
}
