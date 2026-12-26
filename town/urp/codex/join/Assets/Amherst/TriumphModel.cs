using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using Newtonsoft.Json.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

namespace Amherst {
    // Parked Triumph Bonneville. On by default, -notriumph switches it off (TriumphDriver.Wanted).
    public sealed class TriumphModel:MonoBehaviour {
        const int TriumphStride=48,TriumphLevels=3;
        static readonly string[] TriumphPartNames={
            "body","fork","wheel_front","swingarm","wheel_rear","sidestand","crashbar","throttle","needle_speed","needle_rev"};
        static readonly Vector2 TriumphHome=new Vector2(662,-1016);
        static readonly Vector2Int TriumphCell=new Vector2Int(4,-8);
        const float TriumphHouseAngle=-2.851f;
        static TriumphModel triumphLive;
        Task<TriumphPack> triumphLoad;
        GameObject triumphRoot;
        readonly List<Object> triumphOwned=new List<Object>();
        bool triumphFailed,triumphReady,triumphLogged;
        int triumphWait;
        string triumphFault;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void TriumphBoot(){
            if(!TriumphDriver.Wanted)return;
            if(triumphLive!=null)return;
            var go=new GameObject("Triumph driver");
            DontDestroyOnLoad(go);
            triumphLive=go.AddComponent<TriumphModel>();
        }

        void Awake(){
            triumphLoad=Task.Run(TriumphRead);
        }

        void Update(){
            if(triumphFailed)return;
            if(triumphReady){
                if(Homecoming.Game==null)TriumphDispose();
                return;
            }
            try{TriumphTick();}
            catch(Exception e){TriumphFail(e.GetType().Name+": "+e.Message);}
        }

        void OnDestroy(){
            TriumphDispose();
            if(triumphLive==this)triumphLive=null;
        }

        void TriumphTick(){
            if(triumphLoad==null)return;
            if(!triumphLoad.IsCompleted)return;
            if(triumphLoad.IsFaulted){
                var e=triumphLoad.Exception!=null?triumphLoad.Exception.GetBaseException():null;
                TriumphFail(e!=null?e.Message:"load fault");
                return;
            }
            var pack=triumphLoad.Result;
            if(pack==null||pack.fault!=null){TriumphFail(pack!=null?pack.fault:"empty pack");return;}
            var game=Homecoming.Game;
            if(game==null||game.TownData==null||game.TownView==null)return;
            var town=game.TownView;
            if(!town.Resident(TriumphCell)||town.Tile(TriumphHome)==null)return;
            if(!TriumphPlace(game,town,out var map,out var heading)){
                if(++triumphWait==180)Debug.Log("AMHERST triumph waiting: no clear verge beside the 175 Cherry Lane driveway");
                return;
            }
            TriumphBuild(pack,game,map,heading);
            triumphReady=true;
            if(!triumphLogged){
                triumphLogged=true;
                Debug.Log(FormattableString.Invariant($"AMHERST triumph ready: lods {TriumphLevels} at {map.x:F2},{map.y:F2}"));
            }
        }

        void TriumphFail(string reason){
            if(triumphFailed)return;
            triumphFailed=true;
            triumphFault=reason??"unknown";
            Debug.Log("AMHERST triumph failed: "+triumphFault);
            TriumphDispose();
        }

        void TriumphDispose(){
            if(triumphRoot!=null){Destroy(triumphRoot);triumphRoot=null;}
            for(int i=0;i<triumphOwned.Count;i++)if(triumphOwned[i]!=null)Destroy(triumphOwned[i]);
            triumphOwned.Clear();
        }

        T TriumphKeep<T>(T asset) where T:Object {triumphOwned.Add(asset);return asset;}

        static bool TriumphPlace(Homecoming game,Neighborhood town,out Vector2 map,out float heading){
            map=default;heading=TriumphHouseAngle;
            var start=game.TownData.stops!=null&&game.TownData.stops.Length>0?game.TownData.stops[0].position:TriumphHome;
            float best=float.PositiveInfinity;bool found=false;
            // Drive 1077 sits near local u=-8.9. Search the verge on both sides, off the drive, the lane and the walls.
            for(int iv=0;iv<17;iv++){
                float v=11.2f+iv*.55f;
                for(int iu=0;iu<15;iu++){
                    float u=-13.4f+iu*.55f;
                    if(u>-11.35f&&u<-6.85f)continue;
                    var p=TriumphAt(u,v);
                    if(!TriumphClear(town,p,start))continue;
                    float score=(u+8.9f)*(u+8.9f)+(v-16.4f)*(v-16.4f)*.35f;
                    if(score<best){best=score;map=p;found=true;}
                }
            }
            return found;
        }

        static bool TriumphClear(Neighborhood town,Vector2 p,Vector2 start){
            if(town.Tile(p)==null)return false;
            if(town.Blocked(p,.72f)||town.InBuilding(p))return false;
            if((p-start).sqrMagnitude<9f*9f)return false;
            if((p-TriumphHome).sqrMagnitude<7.5f*7.5f)return false;
            var street=town.Street(p);
            if(street.name!=null&&street.distance<street.width+1.6f)return false;
            float lift=town.WalkLift(p);
            // Drive 1077 carries a 26 mm walk lift; stay off that strip.
            if(lift>.02f&&lift<.032f){
                var local=TriumphLocal(p);
                if(local.x<-7.05f)return false;
            }
            for(int i=0;i<8;i++){
                float a=i*Mathf.PI*.25f;
                var q=p+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*.7f;
                if(town.Blocked(q,.28f)||town.InBuilding(q))return false;
            }
            return true;
        }

        static Vector2 TriumphAt(float u,float v){
            float c=Mathf.Cos(TriumphHouseAngle),s=Mathf.Sin(TriumphHouseAngle);
            return new Vector2(TriumphHome.x+u*c-v*s,TriumphHome.y+u*s+v*c);
        }

        static Vector2 TriumphLocal(Vector2 p){
            float c=Mathf.Cos(TriumphHouseAngle),s=Mathf.Sin(TriumphHouseAngle);
            var d=p-TriumphHome;
            return new Vector2(d.x*c+d.y*s,-d.x*s+d.y*c);
        }

        void TriumphBuild(TriumphPack pack,Homecoming game,Vector2 map,float heading){
            var color=Resources.Load<Texture2D>("Triumph/motorcycle_color");
            var normal=Resources.Load<Texture2D>("Triumph/motorcycle_normal");
            if(color==null||normal==null)throw new InvalidDataException("missing Triumph atlas");
            var slots=pack.slots;
            var mats=new Material[slots.Length];
            for(int i=0;i<slots.Length;i++)mats[i]=TriumphMaterial(slots[i],color,normal,pack.slotGlass[i]);
            triumphRoot=new GameObject("Triumph");
            var root=triumphRoot.transform;
            var parts=new Transform[TriumphPartNames.Length];
            for(int i=0;i<TriumphPartNames.Length;i++){
                var t=new GameObject(TriumphPartNames[i]).transform;
                t.SetParent(i==0?root:parts[pack.parent[i]],false);
                t.localPosition=TriumphSwap(pack.pivot[i]-(pack.parent[i]<0?Vector3.zero:pack.pivot[pack.parent[i]]));
                t.localRotation=Quaternion.identity;
                t.localScale=Vector3.one;
                parts[i]=t;
            }
            var lodRender=new List<Renderer>[TriumphLevels];
            for(int l=0;l<TriumphLevels;l++)lodRender[l]=new List<Renderer>();
            for(int l=0;l<TriumphLevels;l++){
                var lod=pack.lods[l];
                for(int s=0;s<lod.pieces.Length;s++){
                    var piece=lod.pieces[s];
                    var mesh=TriumphMesh(lod,piece,"Triumph "+TriumphPartNames[piece.part]+" "+slots[piece.slot].name+" "+l);
                    TriumphKeep(mesh);
                    var child=new GameObject(slots[piece.slot].name+" lod"+l);
                    child.transform.SetParent(parts[piece.part],false);
                    child.AddComponent<MeshFilter>().sharedMesh=mesh;
                    var renderer=child.AddComponent<MeshRenderer>();
                    renderer.sharedMaterial=!pack.slotGlass[piece.slot]&&TriumphSolid(lod,piece)?TriumphSolidMaterial(mats[piece.slot],lod,piece):mats[piece.slot];
                    renderer.shadowCastingMode=pack.slotGlass[piece.slot]?ShadowCastingMode.Off:ShadowCastingMode.On;
                    lodRender[l].Add(renderer);
                }
            }
            var group=triumphRoot.AddComponent<LODGroup>();
            group.SetLODs(new[]{
                new LOD(.42f,lodRender[0].ToArray()),
                new LOD(.16f,lodRender[1].ToArray()),
                new LOD(.04f,lodRender[2].ToArray())
            });
            group.RecalculateBounds();
            // Rest pose is identity. Park on the stand: drop the peg, then lean left about the contact line.
            int stand=Array.IndexOf(TriumphPartNames,"sidestand");
            parts[stand].localRotation=Quaternion.AngleAxis(-pack.standDown,TriumphSwap(pack.standAxis).normalized);
            var ground=game.StandingPoint(map);
            var forward=game.TownData.World(map+WorldData.Direction(heading))-game.TownData.World(map-WorldData.Direction(heading));
            if(forward.sqrMagnitude<1e-8f)forward=new Vector3(WorldData.Direction(heading).x,0,-WorldData.Direction(heading).y);
            root.SetPositionAndRotation(ground,Quaternion.LookRotation(forward.normalized,Vector3.up)*Quaternion.AngleAxis(-pack.leanDeg,Vector3.forward));
        }

        Material TriumphMaterial(TriumphSlot slot,Texture2D color,Texture2D normal,bool glass){
            Material mat=glass?Valley.NewMaterial("LitTransparent"):Valley.NewMaterial("Lit");
            if(mat==null)mat=Valley.NewMaterial("Lit");
            TriumphKeep(mat);
            mat.name="Triumph "+slot.name;
            mat.SetTexture("_BaseMap",color);
            mat.SetColor("_BaseColor",glass?new Color(.78f,.86f,.84f,.28f):Color.white);
            mat.SetFloat("_Metallic",slot.metallic);
            mat.SetFloat("_Smoothness",slot.smoothness);
            if(slot.normal!=0){
                mat.SetTexture("_BumpMap",normal);
                mat.SetFloat("_BumpScale",slot.normal);
                mat.EnableKeyword("_NORMALMAP");
            }
            if(glass)mat.SetFloat("_Cull",(float)CullMode.Off);
            return mat;
        }

        // Lit templates do not read mesh COLOR. Pieces that sit on one atlas swatch
        // take their colour from the vertices, so bake that average into _BaseColor.
        static bool TriumphSolid(TriumphLod lod,TriumphPiece piece){
            var uv0=lod.uv[piece.vertexStart];
            for(int i=1;i<piece.vertexCount;i++){
                var d=lod.uv[piece.vertexStart+i]-uv0;
                if(d.sqrMagnitude>2.5e-5f)return false;
            }
            return true;
        }

        Material TriumphSolidMaterial(Material source,TriumphLod lod,TriumphPiece piece){
            var mat=TriumphKeep(new Material(source){enableInstancing=true});
            Color sum=Color.black;
            for(int i=0;i<piece.vertexCount;i++)sum+=lod.col[piece.vertexStart+i];
            var avg=sum/Mathf.Max(1,piece.vertexCount);
            mat.SetTexture("_BaseMap",Texture2D.whiteTexture);
            mat.SetColor("_BaseColor",avg);
            return mat;
        }

        static Mesh TriumphMesh(TriumphLod lod,TriumphPiece piece,string name){
            int n=piece.vertexCount;
            var pos=new Vector3[n];var nrm=new Vector3[n];var uv=new Vector2[n];var col=new Color[n];
            for(int i=0;i<n;i++){
                int s=piece.vertexStart+i;
                pos[i]=TriumphSwap(lod.pos[s]);
                nrm[i]=TriumphSwap(lod.nrm[s]).normalized;
                uv[i]=lod.uv[s];
                col[i]=lod.col[s];
            }
            var idx=new int[piece.indexCount];
            for(int i=0;i<piece.indexCount;i+=3){
                int a=lod.idx[piece.indexStart+i]-piece.vertexStart;
                int b=lod.idx[piece.indexStart+i+1]-piece.vertexStart;
                int c=lod.idx[piece.indexStart+i+2]-piece.vertexStart;
                // (x,z,y) mirrors the source space, so the winding is reversed.
                idx[i]=a;idx[i+1]=c;idx[i+2]=b;
            }
            var mesh=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,name=name,indexFormat=n>65535?IndexFormat.UInt32:IndexFormat.UInt16};
            mesh.vertices=pos;mesh.normals=nrm;mesh.uv=uv;mesh.colors=col;mesh.triangles=idx;
            mesh.RecalculateBounds();mesh.RecalculateTangents();
            return mesh;
        }

        static Vector3 TriumphSwap(Vector3 v)=>new Vector3(v.x,v.z,v.y);

        static TriumphPack TriumphRead(){
            var pack=new TriumphPack();
            try{
                string folder=Path.Combine(Application.streamingAssetsPath,"Triumph");
                string jsonPath=Path.Combine(folder,"motorcycle.json");
                string binPath=Path.Combine(folder,"motorcycle.bin");
                if(!File.Exists(jsonPath)||!File.Exists(binPath)){pack.fault="missing Triumph files";return pack;}
                var json=JObject.Parse(File.ReadAllText(jsonPath));
                byte[] blob=File.ReadAllBytes(binPath);
                pack.fault=TriumphParse(json,blob,pack);
            }catch(Exception e){pack.fault=e.GetType().Name+": "+e.Message;}
            return pack;
        }

        static string TriumphParse(JObject json,byte[] blob,TriumphPack pack){
            int expect=json.Value<int?>("bytes")??-1;
            if(expect>0&&blob.Length!=expect)return "byte length "+blob.Length+" != "+expect;
            if(blob.Length<16)return "truncated header";
            if(blob[0]!=(byte)'A'||blob[1]!=(byte)'C'||blob[2]!=(byte)'A'||blob[3]!=(byte)'R')return "bad magic";
            if(BitConverter.ToUInt32(blob,4)!=1)return "bad version";
            if(BitConverter.ToUInt32(blob,8)!=TriumphLevels)return "bad level count";
            if(BitConverter.ToUInt32(blob,12)!=TriumphStride)return "bad stride";
            var parts=json["parts"] as JArray;
            if(parts==null||parts.Count!=TriumphPartNames.Length)return "bad parts";
            pack.pivot=new Vector3[parts.Count];
            pack.parent=new int[parts.Count];
            pack.standAxis=new Vector3(.5715f,-.0963f,-.8149f);
            pack.standDown=93.38f;pack.leanDeg=5.46f;
            for(int i=0;i<parts.Count;i++){
                var p=(JObject)parts[i];
                string name=p.Value<string>("name");
                if(name!=TriumphPartNames[i])return "part name "+name;
                pack.pivot[i]=TriumphVec(p["pivot"]);
                string parent=p.Value<string>("parent");
                pack.parent[i]=string.IsNullOrEmpty(parent)?-1:Array.IndexOf(TriumphPartNames,parent);
                if(i>0&&pack.parent[i]<0)return "bad parent of "+name;
                if(name=="sidestand"){
                    if(p["axis"]!=null)pack.standAxis=TriumphVec(p["axis"]);
                    pack.standDown=p.Value<float?>("down_deg")??pack.standDown;
                }
            }
            var stand=json["stand"] as JObject;
            if(stand!=null)pack.leanDeg=stand.Value<float?>("lean_deg")??pack.leanDeg;
            var slotNames=json["slots"] as JArray;
            var slotValues=json["slot_values"] as JArray;
            if(slotNames==null||slotValues==null||slotNames.Count!=slotValues.Count)return "bad slots";
            pack.slots=new TriumphSlot[slotNames.Count];
            pack.slotGlass=new bool[slotNames.Count];
            var transparent=json["transparent"] as JArray;
            for(int i=0;i<slotNames.Count;i++){
                string name=(string)slotNames[i];
                var sv=(JObject)slotValues[i];
                pack.slots[i]=new TriumphSlot{
                    name=name,
                    metallic=sv.Value<float?>("metallic")??0,
                    smoothness=sv.Value<float?>("smoothness")??.5f,
                    coat=sv.Value<float?>("coat")??0,
                    normal=sv.Value<float?>("normal")??0
                };
                if(transparent!=null)foreach(var t in transparent)if((string)t==name)pack.slotGlass[i]=true;
            }
            var lods=json["lods"] as JArray;
            if(lods==null||lods.Count!=TriumphLevels)return "bad lods";
            pack.lods=new TriumphLod[TriumphLevels];
            int cursor=16;
            for(int l=0;l<TriumphLevels;l++){
                var src=(JObject)lods[l];
                int vo=src.Value<int>("vertexOffset"),vc=src.Value<int>("vertexCount");
                int io=src.Value<int>("indexOffset"),ic=src.Value<int>("indexCount");
                if(vo<cursor||vc<3||ic<3||ic%3!=0)return "lod "+l+" range";
                long vend=(long)vo+(long)vc*TriumphStride,iend=(long)io+(long)ic*4;
                if(vend>blob.Length||iend>blob.Length||io<vend)return "lod "+l+" overrun";
                var lod=pack.lods[l]=new TriumphLod{
                    pos=new Vector3[vc],nrm=new Vector3[vc],uv=new Vector2[vc],col=new Color[vc],idx=new int[ic]
                };
                for(int i=0;i<vc;i++){
                    int o=vo+i*TriumphStride;
                    lod.pos[i]=new Vector3(BitConverter.ToSingle(blob,o),BitConverter.ToSingle(blob,o+4),BitConverter.ToSingle(blob,o+8));
                    lod.nrm[i]=new Vector3(BitConverter.ToSingle(blob,o+12),BitConverter.ToSingle(blob,o+16),BitConverter.ToSingle(blob,o+20));
                    lod.uv[i]=new Vector2(BitConverter.ToSingle(blob,o+24),BitConverter.ToSingle(blob,o+28));
                    lod.col[i]=new Color(BitConverter.ToSingle(blob,o+32),BitConverter.ToSingle(blob,o+36),BitConverter.ToSingle(blob,o+40),1);
                }
                Buffer.BlockCopy(blob,io,lod.idx,0,ic*4);
                for(int i=0;i<ic;i++)if((uint)lod.idx[i]>=(uint)vc)return "lod "+l+" index";
                var subs=src["submeshes"] as JArray;
                if(subs==null||subs.Count==0)return "lod "+l+" submeshes";
                lod.pieces=new TriumphPiece[subs.Count];
                for(int s=0;s<subs.Count;s++){
                    var sm=(JObject)subs[s];
                    var piece=lod.pieces[s]=new TriumphPiece{
                        part=Array.IndexOf(TriumphPartNames,sm.Value<string>("part")),
                        slot=TriumphSlotIndex(pack.slots,sm.Value<string>("slot")),
                        vertexStart=sm.Value<int>("vertexStart"),
                        vertexCount=sm.Value<int>("vertexCount"),
                        indexStart=sm.Value<int>("indexStart"),
                        indexCount=sm.Value<int>("indexCount")
                    };
                    if(piece.part<0||piece.slot<0)return "lod "+l+" piece name";
                    if(piece.vertexStart<0||piece.vertexCount<3||piece.vertexStart+piece.vertexCount>vc)return "lod "+l+" piece verts";
                    if(piece.indexStart<0||piece.indexCount<3||piece.indexCount%3!=0||piece.indexStart+piece.indexCount>ic)return "lod "+l+" piece idx";
                    int vmax=piece.vertexStart+piece.vertexCount;
                    for(int k=0;k<piece.indexCount;k++){
                        int id=lod.idx[piece.indexStart+k];
                        if(id<piece.vertexStart||id>=vmax)return "lod "+l+" piece index window";
                    }
                }
                cursor=(int)iend;
            }
            return null;
        }

        static int TriumphSlotIndex(TriumphSlot[] slots,string name){
            for(int i=0;i<slots.Length;i++)if(slots[i].name==name)return i;
            return -1;
        }

        static Vector3 TriumphVec(JToken t){
            var a=(JArray)t;
            return new Vector3((float)a[0],(float)a[1],(float)a[2]);
        }

        sealed class TriumphPack {
            public string fault;
            public Vector3[] pivot;public int[] parent;
            public Vector3 standAxis;public float standDown,leanDeg;
            public TriumphSlot[] slots;public bool[] slotGlass;
            public TriumphLod[] lods;
        }
        struct TriumphSlot { public string name;public float metallic,smoothness,coat,normal; }
        sealed class TriumphLod {
            public Vector3[] pos,nrm;public Vector2[] uv;public Color[] col;public int[] idx;public TriumphPiece[] pieces;
        }
        struct TriumphPiece { public int part,slot,vertexStart,vertexCount,indexStart,indexCount; }
    }
}
