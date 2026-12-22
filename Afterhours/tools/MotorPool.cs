using UnityEngine;
using UnityEngine.Rendering;
using System.Collections.Generic;
using UnityEngine.InputSystem;
namespace Amherst {
    public sealed partial class Homecoming {
        readonly Transform[] coupeWheels=new Transform[4];
        Transform coupe,concept,parkedModel;
        bool touring;
        int enamel;
        readonly Dictionary<int,Material> coachwork=new Dictionary<int,Material>();
        static readonly Vector3[] sockets={
            new Vector3(.829f,.361f,1.324f),new Vector3(-.843f,.358f,1.325f),
            new Vector3(.824f,.358f,-1.326f),new Vector3(-.821f,.358f,-1.325f)
        };
        static Vector3 Original(int i)=>new Vector3((i%2==0?1:-1)*.975f,.3837f,i<2?1.4857f:-1.313f);
        static readonly string[] finishes={"a91a17","123557","c8c6b9","333133","e1a23a","294d40"};
        void Coat(){
            ColorUtility.TryParseHtmlString("#"+finishes[enamel],out var c);
            var m=touring?coachwork[14]:finish[11];
            m.SetColor("_BaseColor",c);
            m.SetFloat("_Metallic",enamel==2?.65f:.43f);
            m.SetFloat("_Smoothness",.89f);
        }
        Material CoupeFinish(int k){
            if(coachwork.TryGetValue(k,out var old))return old;
            if(k==9)return windshield;
            string color="222326";float metal=.1f,smooth=.4f;
            switch(k){
              case 0:color="713327";break;
              case 1:case 20:color="b5160d";smooth=.92f;metal=.23f;break;
              case 2:color="343638";break;
              case 3:color="575b60";metal=.78f;smooth=.54f;break;
              case 4:case 5:color="e2eaed";smooth=.85f;metal=.7f;break;
              case 6:color="51332a";smooth=.39f;break;
              case 7:color="1d2023";smooth=.38f;break;
              case 8:color="242426";smooth=.19f;break;
              case 10:color="c8c7c4";smooth=.885f;metal=.93f;break;
              case 11:color="292828";smooth=.08f;break;
              case 12:color="292b30";metal=.33f;smooth=.72f;break;
              case 13:color="222124";smooth=.36f;break;
              case 14:color="a91a17";smooth=.89f;metal=.43f;break;
              case 16:color="ca910d";smooth=.81f;break;
              case 17:color="c5c3bf";smooth=.69f;metal=.83f;break;
              case 18:color="af2215";smooth=.7f;metal=.5f;break;
              case 19:color="141419";smooth=.4f;break;
            }
            var m=new Material(Resources.Load<Material>("TownSurface"));
            ColorUtility.TryParseHtmlString("#"+color,out var albedo);
            m.SetColor("_BaseColor",albedo);m.SetFloat("_Metallic",metal);m.SetFloat("_Smoothness",smooth);
            if(k==4||k==5)m.SetColor("_EmissiveColor",new Color(1670,1710,1850));
            coachwork.Add(k,m);return m;
        }
        void BuildGarage(){
            car=new GameObject("Afterhours").transform;
            concept=BuildRoadster();concept.SetParent(car,false);
            coupe=new GameObject("458").transform;coupe.SetParent(car,false);
            parkedModel=new GameObject("458 at distance").transform;parkedModel.SetParent(car,false);
            for(int i=0;i<4;i++){
                var hub=coupeWheels[i]=new GameObject("Hub "+i).transform;
                hub.SetParent(coupe,false);hub.localPosition=sockets[i];
            }
            foreach(bool low in new[]{false,true}){
                var body=low?parkedModel:coupe;
                foreach(var part in ImportMesh.Read(low?"Afterhours/Parked":"Afterhours/Coupe")){
                    int assembly=part.id/100;
                    var obj=new GameObject(part.mesh.name){layer=8};
                    obj.AddComponent<MeshFilter>().sharedMesh=part.mesh;
                    obj.AddComponent<MeshRenderer>().sharedMaterial=CoupeFinish(part.id%100);
                    part.mesh.UploadMeshData(true);fascia.Add(part.mesh);
                    obj.transform.SetParent(body,false);
                    if(assembly!=0&&!low)obj.transform.SetParent(coupeWheels[assembly-1],true);
                }
                town.Plate(body);
                var plate=body.GetChild(body.childCount-1);
                plate.localPosition=new Vector3(0,.565f,-2.092f);
                plate.localRotation=Quaternion.Euler(-9,0,0);
            }
            CreateChassis();SelectVehicle(true);
        }
        void SelectVehicle(bool useCoupe){
            ParkPhysics();wheelAngle=0;steering=0;touring=useCoupe;
            concept.gameObject.SetActive(!touring);coupe.gameObject.SetActive(touring);parkedModel.gameObject.SetActive(false);
            for(int i=0;i<4;i++){
                tires[i].transform.localPosition=(touring?sockets[i]:Original(i))+Vector3.up*.155f;
                tires[i].radius=touring?.359f:.3837f;
            }
            var shell=chassis.GetComponent<BoxCollider>();
            shell.size=touring?new Vector3(1.93f,.76f,4.32f):new Vector3(1.98f,.74f,4.09f);
            shell.center=new Vector3(0,.64f,touring?.17f:.075f);
            enamel=touring?0:1;Coat();
        }
        void GarageControls(){
            if(Tap(Key.N)){NextTraveler();Tell("Traveler   /   "+(traveler+1)+" of 3");}
            if(Tap(Key.B)){
                if(Mathf.Abs(speed)>.2f||cruise)Tell("Stop first to switch cars");
                else{SelectVehicle(!touring);Tell(touring?"458 Italia":"Valley GT");}
            }
            if(Tap(Key.K)){enamel=(enamel+1)%finishes.Length;Coat();}
        }
        void CoupePose(float dt){
            float dist=walking?(parked-player).sqrMagnitude:0;
            bool far=dist>(parkedModel.gameObject.activeSelf?49f*49f:57f*57f);
            if(parkedModel.gameObject.activeSelf!=far){parkedModel.gameObject.SetActive(far);coupe.gameObject.SetActive(!far);}
            if(far)return;
            wheelAngle=(wheelAngle+speed*dt*159.6f)%360;
            for(int i=0;i<4;i++){
                var hub=coupeWheels[i];
                if(motoring){
                    tires[i].GetWorldPose(out var wheel,out var rotation);hub.SetPositionAndRotation(wheel,rotation);
                }else{
                    hub.localPosition=sockets[i];hub.localRotation=Quaternion.Euler(0,i<2?steering*22:0,0)*Quaternion.AngleAxis(wheelAngle,Vector3.right);
                }
            }
            coachwork[20].SetColor("_EmissiveColor",braking?new Color(12400,86,8):new Color(755,8,2));
        }
    }
}
