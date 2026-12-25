using UnityEngine;
using System.Collections.Generic;
using UnityEngine.InputSystem;

namespace Amherst {
    public sealed partial class Homecoming {
        readonly Transform[] coupeWheels=new Transform[4];
        readonly Transform[] coupeCarriers=new Transform[4];
        // Axial centers of the existing 118, 218, 318 and 418 discs in socket space.
        static readonly float[] coupeDiscX={.00102f,-.00161f,.00929f,-.01784f};
        Mesh coupeBrake;
        Transform coupe,concept,parkedModel,parkedGT,steeringRim,gtRim,gtLamps;
        bool touring;
        int enamel;
        readonly int[] selectedColors={1,0};
        readonly Dictionary<int,Material> coachwork=new Dictionary<int,Material>();
        // Coordinates in metres in the common local space of body and chassis.
        static readonly Vector3[] sockets={
            new Vector3(.829f,.361f,1.324f),new Vector3(-.843f,.358f,1.325f),
            new Vector3(.824f,.358f,-1.326f),new Vector3(-.821f,.358f,-1.325f)
        };
        static readonly Vector3 coupeColumn=new Vector3(-.346f,.800f,.526f);
        static readonly Vector3 columnAxis=Quaternion.Euler(20,0,0)*Vector3.forward;
        static Vector3 Original(int i)=>new Vector3((i%2==0?1:-1)*.975f,.3837f,i<2?1.4857f:-1.313f);
        static readonly string[] finishes={"bf211d","1c4265","d0cfc7","414144","e5a12b","375948"};
        static readonly string[] paintNames={"Garnet","Midnight blue","Pearl","Graphite","Amber","Pine"};
        float CabinSteer=>-Mathf.Clamp((motoring?steerDegrees:steering*22f)*2.2f,-66f,66f);
        void TravelerCabin(out Vector3 pelvis,out Vector3 wheel,out float radius,out float scale){
            pelvis=touring?new Vector3(-.355f,.386f,.111f):new Vector3(0,.266f,.499f);
            wheel=touring?coupeColumn:new Vector3(.001f,.653f,.934f);
            radius=touring?.177f:.144f;
            scale=touring?.90f:.85f;
        }
        void Coat(){
            selectedColors[touring?1:0]=enamel;
            ColorUtility.TryParseHtmlString("#"+finishes[enamel],out var c);
            var m=touring?coachwork[14]:finish[11];
            m.SetColor("_BaseColor",c);
            m.SetFloat("_Metallic",enamel==2?.59f:.37f);
            m.SetFloat("_Smoothness",.865f);
        }
        Material CoupeFinish(int k){
            if(k==9)return windshield;
            if(coachwork.TryGetValue(k,out var old))return old;
            string color="303135";float metal=.08f,smooth=.41f;
            switch(k){
                case 0:color="8e5340";break;
                case 1:case 20:color="a7130c";smooth=.92f;metal=.23f;break;
                case 2:color="36393c";break;
                case 3:color="6a7075";metal=.78f;smooth=.54f;break;
                case 4:case 5:case 21:color="d3dfe5";smooth=.85f;metal=.66f;break;
                case 6:color="a56444";smooth=.395f;break;
                case 22:color="503c32";smooth=.26f;break;
                case 23:color="744734";smooth=.33f;break;
                case 7:color="35383a";smooth=.38f;break;
                case 8:color="242426";smooth=.19f;break;
                case 10:color="c8c7c4";smooth=.885f;metal=.93f;break;
                case 11:color="292828";smooth=.08f;break;
                case 12:color="292b30";metal=.33f;smooth=.72f;break;
                case 13:color="222124";smooth=.36f;break;
                case 14:color="bf211d";smooth=.865f;metal=.37f;break;
                case 16:color="ca910d";smooth=.81f;break;
                case 17:color="c5c3bf";smooth=.69f;metal=.83f;break;
                case 18:color="898581";smooth=.49f;metal=.61f;break;
                case 19:color="141419";smooth=.4f;break;
            }
            var m=new Material(Resources.Load<Material>("TownSurface")){name="Coupe finish "+k};
            ColorUtility.TryParseHtmlString("#"+color,out var albedo);
            m.SetColor("_BaseColor",albedo);m.SetFloat("_Metallic",metal);m.SetFloat("_Smoothness",smooth);
            if(k==4)m.SetColor("_EmissiveColor",new Color(1540,1570,1630));
            if(k==5)m.SetColor("_EmissiveColor",new Color(680,704,755));
            coachwork.Add(k,m);return m;
        }
        static Transform GarageNode(string label, Transform parent){
            var t=new GameObject(label){layer=8}.transform;t.SetParent(parent,false);return t;
        }
        void GarageBody(Transform body,string file,bool classic=false){
            foreach(var part in ImportMesh.Read("Afterhours/Cars/"+file)){
                int assembly=part.id/100, key=part.id%100;
                var t=GarageNode(part.mesh.name,body);
                t.gameObject.AddComponent<MeshFilter>().sharedMesh=part.mesh;
                var finish=classic?CarFinish(key):CoupeFinish(key);
                t.gameObject.AddComponent<MeshRenderer>().sharedMaterial=file=="Coupe"?
                    CarSurface(part.mesh,assembly,key,false,finish):finish;
                part.mesh.UploadMeshData(true);fascia.Add(part.mesh);
                if(assembly!=0)t.SetParent(assembly==5?steeringRim:coupeWheels[assembly-1],true);
            }
            town.Plate(body);
            if(!classic){
                var plate=body.GetChild(body.childCount-1);
                plate.localPosition=new Vector3(0,.565f,-2.102f);
                plate.localRotation=Quaternion.Euler(8.8f,0,0);
            }
        }
        // Adapt the Car Concept front caliper (Eric Chadwick / Darmstadt
        // Graphics Group, CC BY 4.0) to the coupe's larger swept annulus.
        // One shared mesh. Read the existing part before its normal GT upload.
        Mesh CoupeBrake(Mesh source){
            var v=source.vertices;
            var normals=source.normals;
            var upright=Quaternion.AngleAxis(46.8f,Vector3.right)*Quaternion.Euler(0,30,0);
            var origin=Original(0);
            for(int i=0;i<v.Length;i++){
                var p=upright*(v[i]-origin);
                float radius=Mathf.Sqrt(p.y*p.y+p.z*p.z);
                var radial=new Vector3(0,p.y,p.z)/radius;
                // At 195 mm blend the radial scale from .90 to .34 over
                // 20 mm. Keep the bridge outside the 217 mm rotor and
                // inside the barrel's narrowest point at 237 mm.
                float d=radius-.195f,t=Mathf.Clamp(d+.01f,0,.02f);
                float fitted=.2205f+.90f*d-.56f*(25*t*t+Mathf.Max(d-.01f,0));
                v[i]=radial*fitted+Vector3.right*((p.x+.0454f)*1.4f);
                // Inverse-transpose in the axial, radial and tangent frame.
                var n=upright*normals[i];
                var axial=Vector3.right*n.x;
                var along=radial*Vector3.Dot(n,radial);
                normals[i]=(axial/1.4f+along/(.90f-28*t)+(n-axial-along)*(radius/fitted)).normalized;
            }
            var mesh=new Mesh{name="Touring brake",vertices=v,normals=normals,uv=source.uv,triangles=source.triangles};
            mesh.RecalculateBounds();mesh.RecalculateTangents();
            mesh.UploadMeshData(true);fascia.Add(mesh);
            return mesh;
        }
        void MountCoupeBrake(int i){
            var pivot=coupeCarriers[i]=GarageNode("Touring carrier "+i,coupe);
            pivot.localPosition=sockets[i];
            var clamp=GarageNode("Touring caliper "+i,pivot);
            clamp.localPosition=Vector3.right*coupeDiscX[i];
            // Front brakes trail and rear brakes lead. Turn the casting
            // around for the opposite side without reflecting its winding.
            clamp.localRotation=Quaternion.AngleAxis(i<2?-78:78,Vector3.right)*Quaternion.Euler(0,i%2==0?0:180,0);
            clamp.localScale=Vector3.one*(i<2?1:.944f);
            clamp.gameObject.AddComponent<MeshFilter>().sharedMesh=coupeBrake;
            clamp.gameObject.AddComponent<MeshRenderer>().sharedMaterial=CarFinish(16);
        }
        // Only the two parts containing the center steering wheel are replaced
        // by seam-separated meshes. The original CC BY vehicle stays intact.
        IEnumerable<(int id,Mesh mesh)> DriverReadyRoadster(){
            foreach(var part in ImportMesh.Read("Roadster")){
                if(part.id==3||part.id==6){Destroy(part.mesh);continue;}
                if(part.id==116)coupeBrake=CoupeBrake(part.mesh);
                yield return part;
            }
            foreach(var part in ImportMesh.Read("Afterhours/Cars/GTTrim"))yield return part;
        }
        void BuildGarage(){
            car=new GameObject("Motor pool").transform;
            gtRim=GarageNode("Center steering rim",car);
            gtRim.localPosition=new Vector3(.001f,.653f,.934f);
            concept=BuildRoadster();concept.SetParent(car,false);
            gtRim.SetParent(concept,false);
            // Preserve the light signature when switching the parked body.
            gtLamps=GarageNode("GT lamps",car);
            RearLighting(gtLamps);
            coupe=GarageNode("Touring coupe",car);
            parkedModel=GarageNode("Touring coupe at distance",car);
            parkedGT=GarageNode("Valley GT at distance",car);
            for(int i=0;i<4;i++){
                var hub=coupeWheels[i]=GarageNode("Hub "+i,coupe);
                hub.localPosition=sockets[i];
                if(coupeBrake)MountCoupeBrake(i);
            }
            steeringRim=GarageNode("Steering rim",coupe);steeringRim.localPosition=coupeColumn;
            GarageBody(coupe,"Coupe");
            GarageBody(parkedModel,"Parked");
            GarageBody(parkedGT,"ParkedGT",true);
            CreateChassis();SelectVehicle(true);
        }
        void SelectVehicle(bool useCoupe){
            ParkPhysics();wheelAngle=0;steering=0;touring=useCoupe;
            gtLamps.gameObject.SetActive(!touring);
            concept.gameObject.SetActive(!touring);coupe.gameObject.SetActive(touring);
            parkedModel.gameObject.SetActive(false);parkedGT.gameObject.SetActive(false);
            for(int i=0;i<4;i++){
                tires[i].transform.localPosition=(touring?sockets[i]:Original(i))+Vector3.up*.155f;
                tires[i].radius=touring?.359f:.3837f;
            }
            var shell=chassis.GetComponent<BoxCollider>();
            shell.size=touring?new Vector3(1.93f,.76f,4.32f):new Vector3(1.98f,.74f,4.09f);
            shell.center=new Vector3(0,.64f,touring?.17f:.075f);
            enamel=selectedColors[touring?1:0];Coat();
        }
        void GarageControls(){
            bool change=Tap(Key.B),paint=Tap(Key.K);
            if(!change&&!paint)return;
            if(Mathf.Abs(speed)>=.2f||cruise){Tell("Stop first to change cars or paint");return;}
            if(walking&&(parked-player).sqrMagnitude>25){Tell("Walk closer to the car");return;}
            // A visit to the garage also straightens the panels.
            Crash8Repair();
            if(change){SelectVehicle(!touring);Tell(touring?"Touring coupe":"Valley GT");}
            if(paint){enamel=(enamel+1)%finishes.Length;Coat();Tell(paintNames[enamel]);}
        }
        void MotorPose(float dt){
            var distant=touring?parkedModel:parkedGT;
            bool far=walking&&(parked-player).sqrMagnitude>(distant.gameObject.activeSelf?49f*49f:57f*57f);
            if(distant.gameObject.activeSelf!=far){
                distant.gameObject.SetActive(far);(touring?coupe:concept).gameObject.SetActive(!far);
            }
            if(far)return;
            if(!touring){
                gtRim.localRotation=Quaternion.AngleAxis(CabinSteer,columnAxis);
                return;
            }
            wheelAngle=(wheelAngle+speed*dt*159.6f)%360;
            for(int i=0;i<4;i++){
                var hub=coupeWheels[i];
                if(motoring){
                    tires[i].GetWorldPose(out var wheel,out var rotation);hub.SetPositionAndRotation(wheel,rotation);
                    if(coupeCarriers[i]){
                        var up=car.up;
                        var forward=Vector3.Cross(rotation*Vector3.right,up);
                        coupeCarriers[i].SetPositionAndRotation(wheel,Quaternion.LookRotation(forward,up));
                    }
                }else{
                    var steer=Quaternion.Euler(0,i<2?steering*22:0,0);
                    hub.localPosition=sockets[i];hub.localRotation=steer*Quaternion.AngleAxis(wheelAngle,Vector3.right);
                    if(coupeCarriers[i])coupeCarriers[i].SetLocalPositionAndRotation(sockets[i],steer);
                }
            }
            steeringRim.localRotation=Quaternion.AngleAxis(CabinSteer,columnAxis);
            coachwork[20].SetColor("_EmissiveColor",braking?new Color(11200,86,8):new Color(810,8,2));
            coachwork[21].SetColor("_EmissiveColor",speed<-.18f?new Color(4200,4100,3800):Color.black);
        }
        void ReleaseGarage(){ReleaseCarSurfaces();foreach(var m in coachwork.Values)Destroy(m);}
    }
}
