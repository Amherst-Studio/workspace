using System.Collections;
using UnityEngine;
namespace Amherst {
    public sealed partial class Homecoming {
        IEnumerator CastTest(){
            Require(testing && auditTarget!=null,"Afterhours test isolated");
            clearDay=true;LightingPreset();Jump(0);yield return Settle(24);
            cleanFrame=true;
            IEnumerator Look(string name,Transform anchor,Vector3 pos,Vector3 aim,float fov){
                lens.transform.position=anchor.TransformPoint(pos);
                lens.transform.LookAt(anchor.TransformPoint(aim));lens.fieldOfView=fov;
                yield return Settle(7);yield return Shot(name);
            }
            for(int c=0;c<2;c++){
                SelectVehicle(c==0);Pose(1);
                yield return Settle(10);yield return Shot("drive"+c);
                yield return Look("front"+c,car,new Vector3(-3.72f,1.22f,4.58f),new Vector3(0,.62f,.17f),34);
                yield return Look("cabin"+c,car,new Vector3(-2.18f,1.42f,.54f),new Vector3(-.18f,.803f,.12f),36);
                yield return Look("rear"+c,car,new Vector3(-4,1.27f,-4.18f),new Vector3(0,.61f,.12f),34);
            }
            SelectVehicle(true);ToggleCar();Require(walking,"step outside");Pose(1);
            float baseAngle=heading;
            for(int i=0;i<3;i++){
                ChooseTraveler(i);bodyAngle=baseAngle;gaze=0;pace=0;Pose(.01f);
                yield return Settle(6);yield return Shot("walkview"+i);
                yield return Look("standing"+i,walker,new Vector3(-.58f,1.26f,3.22f),Vector3.up*.94f,39);
                yield return Look("close"+i,walker,new Vector3(-.5f,1.61f,1.53f),Vector3.up*1.46f,32);
                for(int j=0;j<2;j++){
                    pace=1;runWeight=j;stride=j==0?.9f:3.8f;Pose(.01f);
                    yield return Look("stride"+i+"-"+j,walker,new Vector3(-3.8f,1.15f,1.29f),Vector3.up*.94f,32);
                }
                Debug.Log("CAST inspected traveler "+i+" "+walker.position+" rig "+walker.GetComponentsInChildren<SkinnedMeshRenderer>().Length);
            }
            ChooseTraveler(0);pace=runWeight=0;bodyAngle=heading;Pose(.01f);
            yield return Look("home",car,new Vector3(-4.6f,1.48f,5.35f),new Vector3(-.41f,.87f,.08f),37);
            ToggleCar();Require(!walking,"get back in");cleanFrame=false;Pose(1);
            float original=chassis.position.y;
            var start=player;
            for(int n=0;n<48;n++){Motor(1/60f,1,0,false);Pose(1/60f);yield return null;}
            Debug.Log("CAST movement "+(player-start).magnitude+" speed "+speed+" steering "+steering);
            Require((player-start).magnitude>.2f,"drive test");
            yield return Shot("departure");
            Debug.Log("CAST success");
        }
    }
}
