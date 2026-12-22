from pathlib import Path
import shutil
base=Path('Unity/Assets/Amherst')
def change(f,pairs):
 p=base/(f+'.cs')
 s=p.read_text()
 for a,b in pairs:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 p.write_text(s)
s=(base/'Homecoming.cs').read_text()
change('Homecoming',[
 ('Transform[] limbs=new Transform[4];\n        Transform[] joints=new Transform[4];','float runWeight;'),
 (s[s.index('car=BuildRoadster();'):s.index('sound=gameObject.AddComponent<Soundscape>();')],'BuildGarage();CreateTravelers();\n            '),
 (s[s.index('for(int i=0;i<limbs.Length;i++){'):s.index('        // Local surface of the front')],'''runWeight=Mathf.MoveTowards(runWeight,moving&&running?1:0,dt*6);
        }
'''),
 ('amount*(running?2.06f:2.9f)','amount*(running?2.05f:3.72f)'),
 ('dt*(running?5.75f:2.85f)','dt*(running?4.65f:1.78f)'),
 ('deck+.013f-.044f*rise*rise),Quaternion.Euler(4*pace,bodyAngle*Mathf.Rad2Deg,1.8f*rise));','deck+.009f),Quaternion.Euler(0,bodyAngle*Mathf.Rad2Deg,0));\n            PosePerson(dt);'),
 ('if(Tap(Key.F))ToggleCar();','GarageControls();\n                if(Tap(Key.F))ToggleCar();'),
 ('amherst.homecoming.v1','amherst.afterhours.v1'),
 ('if(!testing&&PlayerPrefs.HasKey(SaveKey))','if(!testing&&PlayerPrefs.HasKey(SaveKey))'),
 ('public int visited,photos,goal,chapter,layer;','public int visited,photos,goal,chapter,layer,avatar,paint;public bool classic;'),
 ('goal=target,mute=mute,day=clearDay,weather=weather','goal=target,mute=mute,day=clearDay,weather=weather,avatar=traveler,classic=!touring,paint=enamel'),
 ('visited=save.visited;','ChooseTraveler(Mathf.Clamp(save.avatar,0,2));SelectVehicle(!save.classic);enamel=Mathf.Clamp(save.paint,0,finishes.Length-1);Coat();\n                visited=save.visited;'),
 ('H   Look home    /    G   Ride to Puffer’s Pond    /    M   Map','F   Step out    /    N   Traveler    /    B   Switch car    /    K   Paint'),
 ('Walk with WASD    /    Shift to run    /    F by the car to get in','WASD   Walk    /    Shift   Run    /    N   Traveler    /    F   Enter'),
 ('walking?4.3f:hood?-1.25f:7.45f','walking?3.44f:hood?-1.25f:6.92f'),
 ('walking?2.28f:hood?1.32f:3.02f','walking?1.87f:hood?1.32f:2.48f'),
 ('walking?4:hood?20:6','walking?2.55f:hood?20:6'),
 ('walking?1.22f:hood?.95f:1.12f','walking?.74f:hood?.95f:1.12f')
])
change('Roadster',[('RearLighting(root);SeatDriver(root);','RearLighting(root);CabinSky();'),('CabinPose();','CabinPose();if(touring){CoupePose(dt);return;}')])
s=(base/'Cabin.cs').read_text()
change('Cabin',[(s[s.index('        void SeatDriver('):s.index('        void CabinPose(')],'')])
change('RunningLights',[('foreach(var mat in finish.Values)Destroy(mat);','foreach(var mat in finish.Values)Destroy(mat);\n            foreach(var mat in coachwork.Values)Destroy(mat);')])
change('PlayCheck',[('IEnumerator DriveTest(){','''IEnumerator DriveTest(){
            if(Array.IndexOf(Environment.GetCommandLineArgs(),"-afterhours")>=0){
                Directory.CreateDirectory(TestFolder);yield return CastTest();Application.Quit();yield break;
            }''')])
change('../Editor/BuildAmherst',[('PlayerSettings.productName="Amherst";','PlayerSettings.productName="Amherst Afterhours";'),('local.amherst.homecoming','local.amherst.afterhours'),('"../Amherst Bridges.app":"../Amherst.app"','"../Amherst Preview.app":"../Amherst Afterhours.app"')])
for f in ['MotorPool','Travelers','CastTest','../Editor/ShapeRefine','../Editor/TravelBake']:
 src=Path('tools')/(Path(f).name+'.cs');dst=base/(f+'.cs')
 if src.exists() and not dst.exists():shutil.copyfile(src,dst)
