using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;

using Object=UnityEngine.Object;

namespace Amherst
{
    public sealed partial class Neighborhood : MonoBehaviour
    {
        public WorldData Data {get; private set;}
        public int LiveCount=>active.Count;
        public int Queued=>unfilled+retiring.Count;
        readonly Dictionary<Vector2Int,Block> active=new Dictionary<Vector2Int,Block>();
        readonly Dictionary<Vector2Int,Task<WorldData.Tile>> jobs=new Dictionary<Vector2Int,Task<WorldData.Tile>>();

        readonly Dictionary<int,List<Matrix4x4>> visible=new Dictionary<int,List<Matrix4x4>>();
        // Compact entrance variants use the original house siding.
        static bool SmallLanding(int id)=>id>=50&&id<64;
        readonly List<Mesh> models=new List<Mesh>();
        readonly Mesh[] hiker=new Mesh[9];
        void LoadHiker(){
            var asset=Resources.Load<TextAsset>("Traveler");
            using(var input=new System.IO.BinaryReader(new System.IO.MemoryStream(asset.bytes))){
                for(int j=0;j<hiker.Length;j++)hiker[j]=ToMesh(input.ReadBytes(input.ReadInt32()),-2);
            }
            Resources.UnloadAsset(asset);
        }
        public Transform BodyPart(string name,int id,Transform parent=null){
            return Make(parent,name,hiker[id],walls).transform;
        }
        readonly Matrix4x4[] buffer=new Matrix4x4[1023];
        readonly HashSet<Vector2Int> loopHomes=new HashSet<Vector2Int>();
        readonly Mesh[] localDetails=new Mesh[4];
        readonly GameObject[] sites=new GameObject[4];
        readonly GameObject[] schoolDistance=new GameObject[3];
        readonly Mesh[] schoolWings=new Mesh[3];
        Material brick,bark;
        Material[] fronts;
        void LoadPlaces(){
            brick=Lit(Resources.Load<Texture2D>("Brick"),.114f);
            var windows=Lit(Texture2D.whiteTexture,.83f);
            windows.SetFloat("_Metallic",.56f);windows.SetColor("_BaseColor",new Color(.18f,.25f,.29f));
            fronts=new[]{walls,brick,Lit(Resources.Load<Texture2D>("red_bricks_04"),.21f),
                Lit(Resources.Load<Texture2D>("red_sandstone_wall"),.22f),Lit(Resources.Load<Texture2D>("roof_slates_03"),.3f),windows,
                Lit(Resources.Load<Texture2D>("CampusConcrete"),.127f),siding,
                Lit(Resources.Load<Texture2D>("ApronBitumen"),.18f),Valley.NewMaterial("MarketGlass"),
                Valley.NewMaterial("MarketGlass"),Lit(Resources.Load<Texture2D>("PlaygroundBark"),.063f),
                Lit(Resources.Load<Texture2D>("ScoredConcrete"),.13f),Lit(Resources.Load<Texture2D>("CastWarning"),.27f),
                Valley.NewMaterial("MarketGlass"),
                Lit(Resources.Load<Texture2D>("ChapelStone"),.16f),
                Lit(Resources.Load<Texture2D>("roof_slates_03"),.28f),
                Lit(Resources.Load<Texture2D>("LibraryPavers"),.22f),
                Lit(Resources.Load<Texture2D>("leafy_grass"),.05f),
                Lit(Resources.Load<Texture2D>("CurbStone"),.17f),
                Lit(Resources.Load<Texture2D>("HallBrick"),.16f),Lit(Resources.Load<Texture2D>("HallTile"),.28f),
                Lit(Resources.Load<Texture2D>("CommonWalk"),.17f),
                Lit(Resources.Load<Texture2D>("DistrictSigns"),.26f),
                Lit(Resources.Load<Texture2D>("DistrictBrick"),.14f),
                Lit(Resources.Load<Texture2D>("HallBrick"),.14f),
                Lit(Resources.Load<Texture2D>("Membrane"),.21f),
                Lit(Resources.Load<Texture2D>("Membrane"),.24f),
                Lit(Resources.Load<Texture2D>("Membrane"),.15f),
                Lit(Resources.Load<Texture2D>("GraniteBand"),.21f),
                Lit(Resources.Load<Texture2D>("CommonBitumen"),.22f),
                Lit(Resources.Load<Texture2D>("SchoolRoute"),.26f)};
            var schoolSigns=fronts[31].GetTexture("_BaseMap");
            schoolSigns.wrapMode=TextureWrapMode.Clamp;
            schoolSigns.filterMode=FilterMode.Trilinear;schoolSigns.anisoLevel=8;
            fronts[27].SetColor("_BaseColor",new Color(.753f,.763f,.782f));
            fronts[28].SetColor("_BaseColor",new Color(.403f,.428f,.457f));
            fronts[25].SetColor("_BaseColor",new Color(.75f,.68f,.60f));
            var lettering=fronts[23].GetTexture("_BaseMap");
            lettering.wrapMode=TextureWrapMode.Clamp;
            lettering.filterMode=FilterMode.Trilinear;lettering.anisoLevel=8;
            var stone=fronts[19].GetTexture("_BaseMap");
            stone.wrapMode=TextureWrapMode.Clamp;stone.filterMode=FilterMode.Trilinear;stone.anisoLevel=8;
            fronts[18].SetColor("_BaseColor",new Color(.81f,.91f,.76f));
            foreach(int i in new[]{15,16,17,20,21,22,24,26,29,30}){
                var t=fronts[i].GetTexture("_BaseMap");t.wrapMode=TextureWrapMode.Repeat;
                t.filterMode=FilterMode.Trilinear;t.anisoLevel=8;
            }
            fronts[16].SetColor("_BaseColor",new Color(.55f,.50f,.56f));
            fronts[14].SetFloat("_House",1);
            for(int k=12;k<=13;k++){
                var texture=fronts[k].GetTexture("_BaseMap");
                texture.filterMode=FilterMode.Trilinear;texture.anisoLevel=8;
            }
            fronts[10].SetFloat("_Classroom",1);
            var mulch=fronts[11].GetTexture("_BaseMap");
            mulch.wrapMode=TextureWrapMode.Repeat;mulch.filterMode=FilterMode.Trilinear;mulch.anisoLevel=8;
            fronts[4].SetColor("_BaseColor",new Color(.92f,.54f,.435f));
            fronts[3].SetColor("_BaseColor",new Color(.95f,.86f,.78f));
            for(int t=2;t<=4;t++){
                var tex=fronts[t].GetTexture("_BaseMap");
                tex.filterMode=FilterMode.Trilinear;tex.anisoLevel=8;
            }
            var walkTexture=fronts[6].GetTexture("_BaseMap");
            walkTexture.filterMode=FilterMode.Trilinear;walkTexture.anisoLevel=8;
            bark=Lit(Resources.Load<Texture2D>("Bark"),.098f);
            var file=Resources.Load<TextAsset>("Places");
            using(var reader=new System.IO.BinaryReader(new System.IO.MemoryStream(file.bytes))){
                for(int j=0;j<4;j++){
                    var packed=reader.ReadBytes(reader.ReadInt32());
                    if(j==3){
                        // Retain the authored offset of shore stones, picnic tables
                        // and reeds. Match their roots to the finished bank.
                        int end=packed.Length/2;
                        var values=new float[end/4];
                        Buffer.BlockCopy(packed,0,values,0,end);
                        for(int k=0;k<values.Length;k+=3){
                            var pt=new Vector2(values[k],values[k+2]);
                            if(pt.y> -2942&&pt.y< -2895&&(pt.x< -142&&pt.x> -203)){
                                float bed=Data.Height(pt),survey=Data.Survey(pt);
                                values[k+1]=bed+Mathf.Clamp(values[k+1]-survey,-.4f,2.1f);
                            }
                        }
                        // Cull legacy cattails and stones inside the deck approach.
                        int remain=0;
                        for(int k=0;k<end;k+=36){
                            int v=k/4;
                            if(values[v]>-153&&values[v]<-144&&values[v+2]<-2918)continue;
                            Buffer.BlockCopy(values,k,packed,remain,36);
                            Buffer.BlockCopy(packed,end+k,packed,end+remain,36);
                            remain+=36;
                        }
                        Buffer.BlockCopy(packed,end,packed,remain,remain);
                        Array.Resize(ref packed,2*remain);
                    }
                    Solid8Raw(packed);
                    localDetails[j]=j==0?FieldCampus(packed):ToMesh(packed,j<3?-4:-1);
                    sites[j]=Make(transform,"Local scenery",localDetails[j],walls);
                    if(j==0)AttachFieldLines();
                    if(localDetails[j].subMeshCount>1){
                        var mats=new Material[localDetails[j].subMeshCount];
                        Array.Copy(fronts,mats,mats.Length);
                        sites[j].GetComponent<MeshRenderer>().sharedMaterials=mats;
                    }
                }
            }
            Resources.UnloadAsset(file);
            file=Resources.Load<TextAsset>("SchoolDistance");
            using(var reader=new System.IO.BinaryReader(new System.IO.MemoryStream(file.bytes))){
                for(int j=0;j<schoolWings.Length;j++){
                    schoolWings[j]=ToMesh(reader.ReadBytes(reader.ReadInt32()));
                    schoolDistance[j]=Make(transform,"Campus roofline",schoolWings[j],walls);
                }
            }
            Resources.UnloadAsset(file);
        }
        readonly List<Mesh> loopMeshes=new List<Mesh>();
        GameObject cherry;
        static Vector2Int Address(float x,float z)=>new Vector2Int(Mathf.RoundToInt(x*10),Mathf.RoundToInt(z*10));
        void MakeLoop(){
            var asset=Resources.Load<TextAsset>("Cherry");
            var raw=asset.bytes;
            LoadBendLeaves(raw);
            int n=BitConverter.ToInt32(raw,0);
            for(int i=0;i<n;i++)loopHomes.Add(Address(BitConverter.ToSingle(raw,4+i*8),BitConverter.ToSingle(raw,8+i*8)));
            // Independent bounds let Unity cull a lot without discarding its
            // neighbors. Each range preserves the raw vertices and UV tags.
            cherry=new GameObject("Cherry Lane · nine homes and the loop");
            cherry.transform.SetParent(transform,false);
            InitPorch();
            LoadHearth();
            int header=n*8+4,half=(raw.Length-header)/2;
            var groups=Resources.Load<TextAsset>("LoopPackets");
            using(var stream=new System.IO.MemoryStream(groups.bytes))
            using(var input=new System.IO.BinaryReader(stream)){
                if(input.ReadInt32()!=0x3148434c||input.ReadInt32()*36!=half||input.ReadInt32()!=n+1)
                    throw new System.IO.InvalidDataException("Cherry Lane index mismatch");
                int count=0;
                for(int i=0;i<=n;i++){
                    int runs=input.ReadInt32(),bytes=0,firstRun=0;
                    long from=stream.Position;
                    for(int j=0;j<runs;j++){input.ReadInt32();bytes+=input.ReadInt32()*36;}
                    var faces=new byte[bytes*2];
                    stream.Position=from;
                    int at=0;
                    for(int j=0;j<runs;j++){
                        int offset=input.ReadInt32()*36,size=input.ReadInt32()*36;
                        if(j==0)firstRun=size/36;
                        Buffer.BlockCopy(raw,header+offset,faces,at,size);
                        Buffer.BlockCopy(raw,header+half+offset,faces,bytes+at,size);
                        at+=size;
                    }
                    count+=at;
                    if(!Valley.Has("-noCrackTrim"))TrimCrackSeals(faces);
                    Solid8Raw(faces);
                    var buffers=DecodeSurface(faces,-3);
                    if(i==8)ReadGablesApproach(faces);
                    ReadApproach(buffers);
                    if(i==0&&BitConverter.ToSingle(raw,4)==705.4f)ReadEastApproach(buffers);
                    DressSiding(i,buffers);
                    if(i==0)buffers=SplitEast(faces);
                    if(i==2)buffers=SplitPorch(buffers,firstRun);
                    TransferStones(i,buffers);
                    TransferBendFronts(i,buffers);
                    TransferBendLeaves(i,buffers);
                    TakeBendHouse(i,firstRun,raw,buffers);
                    TransferGablesGarden(i,buffers);
                    var materials=new List<Material>();
                    for(int j=0;j<buffers.groupCount;j++){
                        if(buffers.groups[j].Count==0)continue;
                        buffers.groups[materials.Count]=buffers.groups[j];
                        materials.Add(j==14?hearthGlass:fronts[j]);
                    }
                    buffers.groupCount=materials.Count;
                    var part=UploadSurface(buffers,-3);
                    loopMeshes.Add(part);
                    string label=i==n?"Loop island":"Cherry lot "+(i+1);
                    var house=Make(cherry.transform,label,part,materials[0]);
                    house.GetComponent<MeshRenderer>().sharedMaterials=materials.ToArray();
                }
                if(count!=half||stream.Position!=stream.Length)
                    throw new System.IO.InvalidDataException("Incomplete Cherry Lane packets");
            }
            Resources.UnloadAsset(groups);
            LoadStroll(false);LoadStroll(true);
            LoadBendFronts();
            LoadWalkMargins();
            Resources.UnloadAsset(asset);
        }
        readonly Plane[] planes=new Plane[6];
        Vector2Int previous=new Vector2Int(int.MaxValue,0);
        Material walls,groundMix,foliage,lake;
        public void Sky(Texture sky,bool day,int weather,Vector3 sun){
            LampSky(day);
            if(hearthGlass){
                hearthGlass.SetTexture("_SkyLayer",sky);
                hearthGlass.SetFloat("_Grey",weather==0?0:1);
                hearthGlass.SetFloat("_Mist",weather==3?1:weather==2?.31f:0);
                hearthGlass.SetFloat("_Evening",day?0:1);
            }
            for(int i=9;i<=14;i++){
                if(i>10&&i!=14)continue;
                fronts[i].SetTexture("_SkyLayer",sky);
                fronts[i].SetFloat("_Grey",weather==0?0:1);
                fronts[i].SetFloat("_Mist",weather==3?1:weather==2?.31f:0);
                fronts[i].SetFloat("_Evening",day?0:1);
            }
        }
        int highResWood,highResLeaves;
        readonly List<Matrix4x4>[] closeTrees=new List<Matrix4x4>[18];
        readonly Dictionary<Vector2Int,byte[]> crowns=new Dictionary<Vector2Int,byte[]>();
        void LoadCrowns(){
            var file=Resources.Load<TextAsset>("Crowns");
            using(var input=new System.IO.BinaryReader(new System.IO.MemoryStream(file.bytes))){
                if(input.ReadUInt32()!=0x314D4C45)throw new System.IO.InvalidDataException("Unexpected crown survey");
                int tiles=input.ReadInt32();
                for(int i=0;i<tiles;i++){
                    var cell=new Vector2Int(input.ReadInt16(),input.ReadInt16());
                    crowns.Add(cell,input.ReadBytes(1200));
                }
            }
            Resources.UnloadAsset(file);
        }
        Material enamel,siding,sashGlass;
        readonly Dictionary<string,Mesh> labels=new Dictionary<string,Mesh>();
        Dictionary<string,int> signIndex;
        Texture2D swatches;
        // Cache LOD thresholds once per placement. Keep the exact stagger
        // and size of the original trunk and foliage transitions.
        internal readonly struct Tree {
            public readonly Matrix4x4 pose;
            public readonly int species;
            public readonly int trim;
            public readonly float close2,middle2,brushRange;
            public readonly bool treeWell,yardRoot;
            public readonly byte model13;           // the new plant drawn for it (Flora13.cs), 0: none
            public Tree(in Tree from,byte model){this=from;model13=model;}
            public Tree(int id,Matrix4x4 m,bool planted=false,int trim=0,bool yardRoot=false,int shrub=0){
                this.yardRoot=yardRoot;
                treeWell=planted;this.trim=trim;
                pose=m;species=id-6;
                float offset=m.m03*4.5f+m.m23*7.17f;
                float a=134+Mathf.Repeat(offset,37),b=231+Mathf.Repeat(offset,65);
                close2=a*a;middle2=b*b;
                bool bank=m.m03> -390&&m.m03<0&&m.m23>2800&&m.m23<3150;
                // A short surveyed tree (e.g. 7327 at 5.03 m) still needs
                // its trunk mesh. The brush substitution has no trunk.
                brushRange=(id>=24||(!yardRoot&&m.m11<.35f))?(bank?355:157):0;
                model13=shrub>0?Shrub13(shrub,m.m03,m.m23):brushRange==0?Street13(Pick13(species,m.m03,m.m23,trim),species,planted):(byte)0;
            }
        }
        class Block {
            public Vector2 lower,upper;
            public GameObject root;
            public WorldData.Tile tile;
            public Material mat;
            public Mesh ground,details,striping,water,bridgeContact,repairs;
            public List<Mesh> bridgeMeshes;
            public List<(int shape,Matrix4x4[] poses)> shingle;
            public List<Vector3> walks;
            public HomeLight[] shops;    // shop windows of the landmark mesh
            public readonly List<Indicator> indicators=new List<Indicator>();
            public readonly List<SignalLamp> lights=new List<SignalLamp>();
            public RenderTexture baked,mask;
            public byte[] condition,frontage,mown;
            public GameObject surface;
            public MeshCollider contact;
            public readonly Dictionary<int,List<Matrix4x4>> elements=new Dictionary<int,List<Matrix4x4>>();
            // Allocated only on tiles carrying explicit parked paint.
            public List<(int type,Matrix4x4 pose,int paint)> fixedCars;
            public List<Tree> grove;
            public Texture2D groundLayerPage;
            public Bounds bounds;
            public void Frond(int variant,Matrix4x4 pose){
                grove.Add(new Tree(24+variant,pose));
            }
            public void Add(int id,Matrix4x4 pose){
                if(id>=6&&id<24){grove.Add(new Tree(id,pose));return;}
                if(!elements.TryGetValue(id,out var group))elements[id]=group=new List<Matrix4x4>();
                group.Add(pose);
            }
            public void Release(){
                if(repairs!=null)Object.Destroy(repairs);
                if(bridgeContact!=null)Object.Destroy(bridgeContact);
                if(mask!=null){mask.Release();Object.Destroy(mask);}
                if(groundLayerPage!=null)Object.Destroy(groundLayerPage);
                if(baked!=null){baked.Release();Object.Destroy(baked);}
                if(bridgeMeshes!=null)foreach(var piece in bridgeMeshes)Object.Destroy(piece);
                Object.Destroy(mat);Object.Destroy(ground);Object.Destroy(details);Object.Destroy(striping);Object.Destroy(water);Object.Destroy(root);
            }
        }
        public void Initialize(WorldData geo)
        {
            InitStream();Data=geo;FabricInit();HomesInit();lake=new Material(Resources.Load<Material>("Fx/StillWater"));Plants();InitHorizon();ReservoirSurfaces();
            signIndex=Newtonsoft.Json.JsonConvert.DeserializeObject<Dictionary<string,int>>(Resources.Load<TextAsset>("streetSignsIndex").text);
            enamel=Lit(Resources.Load<Texture2D>("streetSigns"),.27f);
            var palette=new Color32[256*128];
            for(int i=0;i<palette.Length;i++)palette[i]=new Color32((byte)((i&31)*255/31),(byte)((i>>5&31)*255/31),(byte)((i>>10&31)*255/31),255);
            swatches=new Texture2D(256,128,TextureFormat.RGBA32,false,false){filterMode=FilterMode.Point};
            swatches.SetPixels32(palette);swatches.Apply(false,true);
            walls=Lit(swatches,.23f);
            fleet=new StreetFleet();
            groundMix=new Material(Resources.Load<Shader>("GroundMix"));
            groundMix.SetTexture("_Grass",Resources.Load<Texture2D>("leafy_grass"));
            groundMix.SetTexture("_Asphalt",Resources.Load<Texture2D>("worn_asphalt_Diffuse"));
            siding=Lit(Resources.Load<Texture2D>("facades"),.13f);
            sashGlass=Lit(Resources.Load<Texture2D>("Sashes"),.59f);
            foreach(var data in geo.models)
                models.Add(models.Count>=44&&models.Count<50?null:ToMesh(data,SmallLanding(models.Count)?models.Count-26:models.Count));
            foliage=LeafMaterial();
            foreach(var tex in new[]{foliage.GetTexture("_BaseMap"),siding.GetTexture("_BaseMap"),enamel.GetTexture("_BaseMap")}){
                if(tex==null)continue;
                tex.filterMode=FilterMode.Trilinear;tex.anisoLevel=8;tex.mipMapBias=-.24f;
            }
            InitRoads();InitPavement();InitGroundLayers();
            LoadHiker();LoadPlaces();MakeLoop();InitSkyline();LoadCollege();LoadFields();ReadGreen();ReadNorth();BuildCrest();RockKit();LoadRiver();ReadPondLand();LoadTrail();LoadCrowns();LoadWoodland();
            AddGardenKit(geo);
            stepModel=models.Count;models.Add(ToMesh(geo.landings.step));
            LoadWayside();
            LoadTransit();
            highResWood=models.Count;highResLeaves=highResWood+18;
            for(int i=0;i<90;i++)models.Add(null);
            for(int i=0;i<18;i++){
                var tree=Canopy.Grow(i);
                models[highResWood+i]=tree.wood;models[highResLeaves+i]=tree.leaves;
                var distant=Canopy.Grow(i,true);
                Destroy(models[6+i]);models[6+i]=distant.wood;
                models[highResLeaves+18+i]=distant.leaves;
                visible[6+i]=visible[highResLeaves+18+i]=new List<Matrix4x4>();
                var far=Canopy.Grow(i,true,true);
                models[highResLeaves+36+i]=far.wood;models[highResLeaves+54+i]=far.leaves;
                visible[highResLeaves+36+i]=visible[highResLeaves+54+i]=new List<Matrix4x4>();
                closeTrees[i]=new List<Matrix4x4>();
                visible[highResWood+i]=visible[highResLeaves+i]=closeTrees[i];
            }
            brushStart=models.Count;
            for(int i=0;i<3;i++){
                models.Add(Brush(i));visible[brushStart+i]=new List<Matrix4x4>();
            }
            frondStart=models.Count;
            fronds=new Material(foliage);
            fronds.SetTexture("_BaseMap",Resources.Load<Texture2D>("Fronds"));
            fronds.SetFloat("_Cutoff",.38f);
            for(int i=0;i<6;i++){
                models.Add(FrondGroup(i));visible[frondStart+i]=new List<Matrix4x4>();
            }
            LoadTrimmed();
            LoadFlora13();
            localBoxes=new Bounds[models.Count];
            for(int i=0;i<models.Count;i++)if(models[i]!=null)localBoxes[i]=models[i].bounds;
        }
        static Material Lit(Texture tex,float smoothness)
        {
            var mat=new Material(Resources.Load<Material>("TownSurface")){enableInstancing=true};
            mat.SetTexture("_BaseMap",tex);
            mat.SetFloat("_Smoothness",smoothness);
            mat.SetColor("_BaseColor",Color.white);
            return mat;
        }
        static int Component(float c)=>Mathf.Clamp(Mathf.RoundToInt(Mathf.LinearToGammaSpace(c)*31),0,31);
        // Worker jobs own the arrays until Data.Read finishes. No Mesh,
        // Material, Transform or renderer is touched during this phase.
        internal sealed class SurfaceBuffers
        {
            public BlockUpload upload;
            public Vector3[] vertices,normals;
            public Vector2[] uv;
            public int[] order;
            public List<int>[] groups;
            public int groupCount,vertexCount;
            public List<Vector3> walks;
        }
        // The world-to-Unity Z reflection changes winding from 012 to 021.
        static int FlipIndex(int first,int v)=>v==first?first:v==first+1?first+2:first+1;
        internal static SurfaceBuffers DecodeSurface(byte[] raw,int id)=>DecodeSurface(raw,id,raw.Length,null);
        internal static SurfaceBuffers DecodeSurface(byte[] raw,int id,int bytes,MeshStaging staging){
            if(bytes%72!=0||bytes>raw.Length)throw new System.IO.InvalidDataException("Incomplete surface triangle");
            // Slice to the actual payload. A previous, larger tile may still
            // occupy the rest of these arrays. Walk surfaces outlive the loan.
            var f=System.Runtime.InteropServices.MemoryMarshal.Cast<byte,float>(raw.AsSpan(0,bytes));
            int n=bytes/24;
            var vertices=staging?.positions??new Vector3[n];
            var uv=staging?.uv??new Vector2[n];
            bool grouped=id==-4||id==-3||(id>=40&&id<=43);
            var order=grouped?null:new int[n];
            for(int i=0;i<n;i+=3){
                int a=(n+i)*3;
                int color=Component((f[a]+f[a+3]+f[a+6])/3)+32*Component((f[a+1]+f[a+4]+f[a+7])/3)+1024*Component((f[a+2]+f[a+5]+f[a+8])/3);
                var swatch=new Vector2(((color&255)+.5f)/256,((color>>8)+.5f)/128);
                for(int j=i;j<i+3;j++){
                    vertices[j]=new Vector3(f[j*3],f[j*3+1],-f[j*3+2]);
                    uv[j]=swatch;
                }
                if(!grouped){order[i]=i;order[i+1]=i+2;order[i+2]=i+1;}
            }
            Site13.Settle(vertices,n);
            var result=new SurfaceBuffers{vertices=vertices,uv=uv,vertexCount=n};
            if(id==-3)result.normals=staging?.normals??new Vector3[n];
            if(grouped){
                // The encoder reserves saturated RGB markers for masonry, slate and windows.
                var layers=staging?.layers??new List<int>[id==-3?32:id==-4?12:6];int last=0;
                if(staging==null)for(int k=0;k<layers.Length;k++)layers[k]=new List<int>();
                for(int i=0;i<n;i+=3){
                    int at=(n+i)*3;
                    // Fixed geometry has independent vertices per triangle.
                    // Match the reversed winding used in the index buffer.
                    var normal=Vector3.Cross(vertices[i+2]-vertices[i],vertices[i+1]-vertices[i]).normalized;
                    if(result.normals!=null)
                        result.normals[i]=result.normals[i+1]=result.normals[i+2]=normal;
                    // Baked neighborhood faces carry (-material,u,v) in place
                    // of an RGB triplet. All other faces retain the swatch format.
                    int surface=-1;
                    if(id==-4&&f[at]==-5f)surface=10;
                    if(id==-3)surface=f[at] switch {
                        -1f=>7,-2f=>8,-3f=>6,-4f=>9,-6f=>12,-7f=>13,-8f=>14,
                        -9f=>15,-10f=>16,-11f=>17,-12f=>18,-13f=>6,-14f=>19,
                        -15f=>20,-16f=>21,-17f=>22,-18f=>17,-19f=>12,
                        -20f=>23,-21f=>24,-22f=>25,-23f=>26,-24f=>27,-25f=>28,-26f=>29,-27f=>11,-28f=>30,-29f=>31,-30f=>8,-31f=>29,-32f=>30,_=>-1
                    };
                    if(surface>=0){
                        if(surface==12||surface==22||surface==30||f[at]==-30f||f[at]==-18f||
                           (f[at]==-2f&&RidgeDrive(vertices[i],vertices[i+1],vertices[i+2]))){
                            if(result.walks==null)result.walks=new List<Vector3>();
                            for(int v=i;v<i+3;v++)result.walks.Add(vertices[v]);
                        }
                        last=Math.Max(last,surface);
                        for(int j=i;j<i+3;j++){
                            int v=(n+j)*3;
                            layers[surface].Add(FlipIndex(i,j));
                            uv[j]=new Vector2(f[v+1],f[v+2]);
                        }
                        continue;
                    }
                    int r=Component(f[at]),g=Component(f[at+1]),b=Component(f[at+2]);
                    // Blue denotes textured campus concrete only on school meshes.
                    int layer=id==-4&&r==31&&g==0&&b==0?11:id==-4&&r==0&&g==0&&b==31?6:r==23&&g==14&&b==10?1:r==31&&g==0&&b==31?2:r==0&&g==31&&b==0?3:r==0&&g==31&&b==31?4:r==31&&g==31&&b==0?5:0;
                    last=Math.Max(last,layer);
                    // A consistent dominant projection keeps both halves of each quad connected.
                    for(int j=i;j<i+3;j++){
                        layers[layer].Add(FlipIndex(i,j));
                        if(layer==0)continue;
                        var p=vertices[j];
                        var coord=Mathf.Abs(normal.y)>.72f?new Vector2(p.x,p.z):new Vector2(Mathf.Abs(normal.x)>Mathf.Abs(normal.z)?p.z:p.x,p.y);
                        uv[j]=layer==1?new Vector2(coord.x/3.52f,coord.y/2.62f):coord/(layer==2?2.48f:layer==3?2.02f:3.24f);
                    }
                }
                result.groupCount=last+1;result.groups=layers;
            }else if(id>=24&&id<40){
                // Split painted trim from cladding without duplicating vertices.
                var flat=new List<int>();var textured=new List<int>();var glass=new List<int>();
                var corner=new Vector2(id%4,3-(id-24)/4);
                var wallUV=uv[36];var roofUV=uv[75];
                for(int i=0;i<n;i+=3){
                    if(f[(n+i)*3]==-1){
                        for(int j=i;j<i+3;j++){
                            int src=(n+j)*3;
                            glass.Add(order[j]);uv[j]=new Vector2(f[src+1],f[src+2]);
                        }
                        continue;
                    }
                    bool wall=uv[i]==wallUV,roof=uv[i]==roofUV;
                    var list=wall||roof?textured:flat;
                    bool side=Mathf.Abs(vertices[i].x-vertices[i+1].x)<.01f&&Mathf.Abs(vertices[i].x-vertices[i+2].x)<.01f;
                    for(int j=i;j<i+3;j++){
                        list.Add(order[j]);
                        if(wall||roof){
                            var v=vertices[j];
                            float x=.5f+(side?v.z:v.x)/18f;
                            float y=roof?.48f-Mathf.Abs(v.z)*.076f:.52f+v.y*.045f;
                            uv[j]=(corner+new Vector2(x,y))*.25f;
                        }
                    }
                }
                result.groupCount=glass.Count==0?2:3;
                result.groups=glass.Count==0?new[]{flat,textured}:new[]{flat,textured,glass};
            }else result.order=order;
            return result;
        }
        static Mesh ToMesh(byte[] raw,int id=-1)=>UploadSurface(DecodeSurface(raw,id),id);
        static Mesh UploadSurface(SurfaceBuffers buffers,int id){
            var vertices=buffers.vertices;var uv=buffers.uv;int n=buffers.vertexCount;
            var mesh=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,indexFormat=n>65535?IndexFormat.UInt32:IndexFormat.UInt16};
            mesh.SetVertices(vertices,0,n);
            if(buffers.groups!=null){
                mesh.subMeshCount=buffers.groupCount;
                for(int k=0;k<buffers.groupCount;k++)mesh.SetTriangles(buffers.groups[k],k,false);
            }else mesh.SetTriangles(buffers.order,0,false);
            mesh.SetUVs(0,uv,0,n);
            if(buffers.normals==null)mesh.RecalculateNormals();
            else mesh.SetNormals(buffers.normals,0,n);
            if(id==-2){
                // Merge normal directions within each continuous fabric surface.
                var dirs=new Dictionary<(Vector3,Vector2),Vector3>();
                var normals=mesh.normals;
                for(int j=0;j<n;j++){
                    var key=(vertices[j],uv[j]);
                    dirs.TryGetValue(key,out var prev);
                    dirs[key]=prev+normals[j];
                }
                for(int j=0;j<n;j++)normals[j]=dirs[(vertices[j],uv[j])].normalized;
                mesh.normals=normals;
            }
            mesh.RecalculateBounds();mesh.UploadMeshData(true);
            return mesh;
        }
        static GameObject Make(Transform parent,string title,Mesh mesh,Material mat){
            var go=new GameObject(title);
            go.transform.SetParent(parent,false);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial=mat;
            return go;
        }
        Transform Label(string title,Transform parent,float width,float height){
            if(!labels.TryGetValue(title,out var mesh)){
                int index=signIndex[title];
                float x=(index%16)/16f,y=1-(index/16+1)/64f;
                float l=x+.00055f,r=x+1/16f-.00055f,b=y+.00055f,t=y+1/64f-.00055f;
                mesh=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices,
                    vertices=new[]{new Vector3(-.5f,-.5f,0),new Vector3(-.5f,.5f,0),new Vector3(.5f,.5f,0),new Vector3(.5f,-.5f,0)},
                    uv=new[]{new Vector2(l,b),new Vector2(l,t),new Vector2(r,t),new Vector2(r,b)},
                    triangles=new[]{0,1,2,0,2,3}
                };
                mesh.RecalculateNormals();mesh.RecalculateTangents();mesh.RecalculateBounds();
                labels[title]=mesh;
            }
            var sign=Make(parent,title,mesh,enamel);
            sign.GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.Off;
            sign.transform.localScale=new Vector3(width,height,1);
            return sign.transform;
        }
        public void Plate(Transform parent){
            var badge=Label("AMHERST",parent,.351f,.108f);
            badge.localPosition=new Vector3(0,.313f,-1.924f);
        }
        public WorldData.Tile Tile(Vector2 p)=>active.TryGetValue(WorldData.Cell(p),out var b)?b.tile:null;
        public IEnumerable<WorldData.Tile> VisibleTiles(){foreach(var b in active.Values)yield return b.tile;}
        public WorldData.Match Street(Vector2 p,Overpasses.Deck above=null)=>Data.Nearest(Tile(p),p,above,true);
        // Only the panel triangles survive upload. Check adjacent cells near a
        // seam because the owning tile is determined by the curb midpoint.
        public float WalkLift(Vector2 p){
            if(p.y>=-2859.7f&&p.y<=-2833.5f){
                float d=p.x-MillX(p.y);
                if(d>=1.89f&&d<=4.53f||d<=-1.33f&&d>=-2.44f)
                    return .137f+Data.Height(new Vector2(MillX(p.y),p.y))-Data.Height(p);
            }
            float ground=Data.Height(p),top=ground;
            top=HearthFloor(p,YardFloor(p,ShelterFloor(p,top+GarageWalk(p))));
            top=EastSurface(p,ground,top);
            top=GablesSurface(p,ground,top);
            if(deck.Contains(p,0))return Mathf.Max(0,deckLevel-ground);
            if(AtFootbridge(p)&&BridgeFloor(p,0,out float above)==0)return Mathf.Max(0,above-ground);
            if(p.x> -1074&&p.x< -1053&&p.y>114&&p.y<134){
                Vector2 delta=p-new Vector2(-1066.9f,113);
                float u=delta.x*.95533649f-delta.y*.29552021f,v=delta.x*.29552021f+delta.y*.95533649f;
                if(Mathf.Abs(u-.06f)<5.08f&&v>=13.2f&&v<=15.46f)
                    top=Mathf.Max(top,-22.27f+.1015f+.109f*Mathf.Clamp(Mathf.Floor((15.46f-v)/.36f),0,3));
                if(Mathf.Abs(v-8.32f)<1.755f&&u>10.9f&&u<=12.34f)
                    top=Mathf.Max(top,-22.27f+.118f+.117f*Mathf.Clamp(Mathf.Floor((12.34f-u)/.31f),0,2));
            }
            if(p.x> -1132&&p.x< -1032&&p.y> -21&&p.y<96){
                Vector2 d=p-new Vector2(-1081.8f,37.4f);
                float u=d.x*.95533649f-d.y*.29552021f,v=d.x*.29552021f+d.y*.95533649f;
                if(Mathf.Abs(u)<=32.6f&&Mathf.Abs(v)<=49.3f&&
                   (u< -19.1f||u>12.4f||v<5.6f||v>36.9f))return Mathf.Max(0,-23.05f-ground);
            }
            var first=WorldData.Cell(p-Vector2.one*7);
            var last=WorldData.Cell(p+Vector2.one*7);
            if(!Move10Walks(p,ref top))for(int i=first.x;i<=last.x;i++)for(int j=first.y;j<=last.y;j++){
                if(!active.TryGetValue(new Vector2Int(i,j),out var block)||block.walks==null)continue;
                var list=block.walks;
                for(int k=0;k<list.Count;k+=3){
                    var a=list[k];
                    float dx=p.x-a.x,dz=-p.y-a.z;
                    if(Mathf.Abs(dx)>7||Mathf.Abs(dz)>7)continue;
                    var b=list[k+1]-a;var c=list[k+2]-a;
                    float det=b.x*c.z-b.z*c.x;
                    if(Mathf.Abs(det)<1e-7f)continue;
                    float u=(dx*c.z-dz*c.x)/det,v=(dz*b.x-dx*b.z)/det;
                    if(u>=-.0001f&&v>=-.0001f&&u+v<=1.0001f)top=Mathf.Max(top,a.y+u*b.y+v*c.y);
                }
            }
            return FabricFloor(p,RidgeSurface(p,ground,Lots10Walk(p,ground,top)))-ground;
        }
        public bool InBuilding(Vector2 p){
            foreach(var b in active.Values){
                if(p.x<b.lower.x-.22f||p.x>b.upper.x+.22f||p.y<b.lower.y-.22f||p.y>b.upper.y+.22f)continue;
                foreach(var h in b.tile.houses)if(h.Contains(p,.15f,true))return true;
            }
            return false;
        }
        public bool Blocked(Vector2 p,float margin){
            if(Campus10.Blocked(Data,p,margin))return true;
            if(YardBarrier(p,margin)||TransitBlocked(p,margin)||Winsor.Barrier(p,margin)||RiverBlocked(p,margin)||NorthBlocked(p,margin)||FieldBlocked(p,margin)||ShoreObstacle(p,margin))return true;
            if(Data.controls.Button(p) is Streets.Station post && (p-post.pos).sqrMagnitude<(margin+.17f)*(margin+.17f))return true;
            if(p.x< -10245||p.y< -8390||p.x>20995||p.y>13095)return true;
            var tile=Tile(p);if(tile==null)return true;
            if(AtFootbridge(p)){
                int state=BridgeFloor(p,margin,out _);
                if(state>=0)return state>0||margin>=.6f;
            }
            Color32 c=tile.At(p);
            if(Data.lakes.Nearby(tile.cell)){
                float shore=Data.lakes.Distance(p);
                if(shore>-.45f-margin){
                    var roadway=Data.Nearest(tile,p);
                    if(roadway.distance>roadway.width+margin)return true;
                }
                if(!Reservoirs.AtIslets(p.x,p.y)&&shore<=-12.6f&&c.b>c.r*1.7f&&c.a!=9&&c.a!=10)return true;
            }else if(c.b>c.r*1.7f)return true;
            foreach(var b in active.Values)foreach(var house in b.tile.houses){
                if(house.Contains(p,margin))return true;
            }
            return false;
        }
        float damp=-1;
        internal bool StrollDampReady()=>damp==1f && Mathf.Abs(fronts[30].GetFloat("_Smoothness")-.63f)<.0001f && Mathf.Abs(fronts[19].GetFloat("_Smoothness")-.52f)<.0001f;
        static void SetWet(Material mat,float wet){
            // The wider range in rain separates standing water (the low spots baked into the mask) from damp asphalt.
            bool streets=!Valley.Off("wetstreets");
            mat.SetFloat("_SmoothnessRemapMin",.29f-wet*(streets?.6f:.17f));
            mat.SetFloat("_SmoothnessRemapMax",.32f+wet*(streets?.95f:.62f));
            mat.SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.66f,.70f,.74f),wet));
        }
        public void Rain(float wet){
            // Lit samples its normal through the base map transform. Scroll even in dry weather.
            float time=Time.time;
            lake.SetTextureOffset("_BaseMap",new Vector2(.009f,.027f)*time);
            MoveCascade(time);
            if(wet==damp)return;
            lake.SetFloat("_BumpScale",Mathf.Lerp(.15f,.38f,wet));
            damp=wet;
            foreach(var b in active.Values)SetWet(b.mat,wet);
            if(slope!=null){
                slope.SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.66f,.70f,.74f),wet));
                slope.SetFloat("_Smoothness",.08f+wet*.18f);
                bendSlope.SetColor("_BaseColor",slope.GetColor("_BaseColor"));
                bendSlope.SetFloat("_Smoothness",.08f+wet*.18f);
            }
            FieldsWet(wet);
            asphaltWork.SetFloat("_Smoothness",.275f+.412f*wet);
            asphaltWork.SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.58f,.61f,.65f),wet));
            if(boards!=null)boards.SetFloat("_Smoothness",.175f+.345f*wet);
            stripeFinish.SetFloat("_Smoothness",.31f+wet*.32f);
            fronts[29].SetFloat("_Smoothness",.21f+.41f*wet);
            fronts[29].SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.66f,.67f,.69f),wet));
            fronts[22].SetFloat("_Smoothness",.17f+wet*.43f);
            fronts[22].SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.51f,.56f,.6f),wet));
            fronts[19].SetFloat("_Smoothness",.17f+wet*.35f);
            fronts[19].SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.56f,.59f,.64f),wet));
            fronts[17].SetFloat("_Smoothness",.22f+.39f*wet);
            fronts[17].SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.61f,.65f,.72f),wet));
            fronts[30].SetFloat("_Smoothness",.20f+.43f*wet);
            fronts[30].SetColor("_BaseColor",new Color(.98f,.99f,1.024f)*(1.08f-.48f*wet));
            fronts[8].SetFloat("_Smoothness",.18f+.43f*wet);
            fronts[8].SetColor("_BaseColor",new Color(.86f,.98f,1.13f)*(1.12f-.47f*wet));
            for(int k=12;k<=13;k++){
                fronts[k].SetFloat("_Smoothness",(k==12?.13f:.27f)+wet*.32f);
                fronts[k].SetColor("_BaseColor",Color.Lerp(Color.white,new Color(.58f,.62f,.67f),wet));
            }
            // Walks and hand-built paving go glossier still.
            if(wet>0&&!Valley.Off("wetstreets"))foreach(int k in new[]{8,12,13,17,19,22,29,30})
                fronts[k].SetFloat("_Smoothness",Mathf.Min(.82f,fronts[k].GetFloat("_Smoothness")+.16f*wet));
            RainWalks(wet);
        }
        // Same footprint as pleasant-fronts.py. Surveyed plantings already
        // live in the streamed tile. Only suppress the extra random grove.
        static bool PleasantSurvey(Vector2 p){
            float z=p.y;
            if(z<=-1690 || z>=-1004 || p.x< -96 || p.x>50)return false;
            float x=z< -1629 ? 17-7*(z+1690)/61 :
                    z< -1371 ? 10-39*(z+1629)/258 :
                    z< -1165 ? -29-30*(z+1371)/206 :
                    z< -1090 ? -59-4*(z+1165)/75 : -63+2*(z+1090)/86;
            return Mathf.Abs(p.x-x)<33;
        }

        static WorldData.Footprint CarFootprint(Newtonsoft.Json.Linq.JToken entry,int id,Vector2 center,float a)=>
            new WorldData.Footprint{low=true,center=center,half=new Vector2((float)entry[5],(id==47?2.53f:2.43f)*(float)entry[7]),
                        cos=Mathf.Cos(a),sin=Mathf.Sin(a),poly=Array.Empty<Vector2>()};

        void Attach(WorldData.Tile tile,Vector2 player){
            Vector2Int cell=tile.cell;
            var block=new Block{tile=tile,grove=TakeGrove(),root=new GameObject("Neighborhood "+cell)};
            active.Add(cell,block);block.root.transform.SetParent(transform,false);
            var origin=WorldData.Origin(cell);
            block.bounds=new Bounds(Data.World(origin+Vector2.one*72),new Vector3(248,230,248));
            BankPlants(block,origin);PlantGreen(block);PlantNorth(block);
            var texture=Valley.Headless?null:UploadTile(tile);
            var rt=Valley.Headless?null:TakePage(DetailNeeded(tile,player)?1024:512);
            groundMix.SetVector("_Tile",new Vector4(cell.x,cell.y,0,0));
            WallProfile(origin);
            var depths=tile.bank;
            var bankTex=BankMask(depths);
            block.mat=new Material(weatherbed);
            var vertices=tile.scratch.terrain;
            var indices=gridIndices;
            BridgeBed(block,vertices,indices);
            var ground=PublishGrid(tile.scratch,block.bridgeContact!=null);
            block.ground=ground;
            var surface=Make(block.root.transform,"Surface",ground,block.mat);
            surface.GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.Off;
            block.surface=surface;
            if(Distance(previous,cell)<=1)EnableContact(block);
            bool reservoir=depths!=null&&depths[0].y>0;
            if(reservoir){Lakeside(block,origin,depths);RockBank(block,origin,depths);}
            else if(depths!=null){
                var bed=new List<Vector3>(vertices.Length);
                Shoreline(block,origin,depths);
                var tris=new List<int>();
                for(int k=0;k<vertices.Length;k++){
                    var pt=vertices[k];
                    bed.Add(new Vector3(pt.x,origin.x< -860?-29.08f:-28.96f,pt.z));
                }
                for(int k=0;k<indices.Length;k+=3){
                    int a=indices[k],b=indices[k+1],c=indices[k+2];
                    if(depths[a].x<0&&depths[b].x<0&&depths[c].x<0)continue;
                    WaterTriangle(bed,tris,a,b,c);
                }
                if(tris.Count>0){
                    block.water=new Mesh{vertexBufferTarget=LitMesh.Vertices,indexBufferTarget=LitMesh.Indices};
                    block.water.SetVertices(bed);
                    block.water.SetTriangles(tris,0);
                    WaterFrame(block.water,bed);
                    block.water.RecalculateBounds();
                    var pond=Make(block.root.transform,origin.x< -860?"Campus Pond · surface":"Puffer’s Pond · surface",block.water,lake);
                    pond.GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.Off;
                }
            }
            AttachOverpasses(block);AttachRoads(block);AttachPavement(block);
            var pits=FindTreePits(tile); // before the landmark mesh is published
            if(tile.surfaces!=null){
                block.walks=tile.surfaces.walks;
                ShopsRead(block,tile.surfaces);
                block.details=tile.surfaces.upload.Publish(tile.surfaces);
                var landmark=Make(block.root.transform,"Landmarks",block.details,walls);
                if(block.details.subMeshCount>1){
                    var mats=new Material[block.details.subMeshCount];Array.Copy(fronts,mats,mats.Length);
                    landmark.GetComponent<MeshRenderer>().sharedMaterials=mats;
                }
                tile.surfaces=null;
            }
            if(cell==new Vector2Int(1,7)){
                block.walks??=new List<Vector3>();
                block.walks.AddRange(schoolWalk);
            }
            foreach(var entry in tile.instances){
                int id=(int)entry[0];
                if(id>=6&&id<24){
                    NotePitTree(pits,cell,reservoir,entry);
                    var p=new Vector2((float)entry[1],(float)entry[3]);
                    if(RiverOpening(p)||InsideIsland(p)||NorthGround(p)||(reservoir&&Data.lakes.Distance(p)>-1.5f))continue;
                    if(FabricOccupies(cell,p,.8f))continue;
                    // Intentional tree wells in a paved square survive the
                    // same walkway mask that removes stray procedural trees.
                    if(entry is Newtonsoft.Json.Linq.JArray well&&well.Count==10&&(int)entry[9]==1){
                        var pose=Matrix4x4.TRS(new Vector3(p.x,(float)entry[2],-p.y),
                            Quaternion.Euler(0,(float)entry[4]*Mathf.Rad2Deg,0),
                            new Vector3((float)entry[5],(float)entry[6],(float)entry[7]));
                        block.grove.Add(new Tree(id,pose,true));continue;
                    }
                    // Optional ninth value gives crown height in metres.
                    if(entry is Newtonsoft.Json.Linq.JArray plant&&plant.Count==9){
                        var treeScale=new Vector3((float)entry[5],(float)entry[8]/Canopy.Heights[id-6],(float)entry[7]);
                        block.Add(id,Matrix4x4.TRS(new Vector3(p.x,(float)entry[2],-p.y),
                            Quaternion.Euler(0,(float)entry[4]*Mathf.Rad2Deg,0),treeScale));
                        continue;
                    }
                }
                if(id>=44&&id<50){
                    float a=(float)entry[4];
                    var center=new Vector2((float)entry[1],(float)entry[3]);
                    if(Street13Gone(center))continue;   // taken (Street13Cars.cs)
                    tile.houses.Add(CarFootprint(entry,id,center,a));
                    var carSeat=Data.World(center,.012f);
                    // The 3528 lot packs four-tire fits on its sloped asphalt.
                    // Keep the normal drape if this grade has since changed.
                    if(cell.x==1&&cell.y==-4&&center.x>=160&&center.x<178&&center.y>=-468&&center.y<=-451){
                        float fitted=(float)entry[2];
                        if(Mathf.Abs(fitted-carSeat.y)<=.04f)carSeat.y=fitted;
                    }
                    var parkedPose=Matrix4x4.TRS(carSeat,Data.Orientation(center,a),new Vector3((float)entry[5],(float)entry[6],(float)entry[7]));
                    if(entry is Newtonsoft.Json.Linq.JArray parked&&parked.Count==9){
                        block.fixedCars??=new List<(int,Matrix4x4,int)>(5);
                        block.fixedCars.Add((id-44,parkedPose,(int)parked[8]));
                    }else block.Add(id,parkedPose);
                    continue;
                }
                if(id==39){
                    var home=new Vector2((float)entry[1],(float)entry[3]);
                    float a=(float)entry[4];
                    var position=home+new Vector2(-Mathf.Sin(a),Mathf.Cos(a))*7.481f+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*2.7f;
                    var label=Label("175",block.root.transform,.805f,.185f);
                    label.position=new Vector3(position.x,(float)entry[2]+2.976f,-position.y);
                    label.rotation=Quaternion.Euler(0,a*Mathf.Rad2Deg,0);
                }
                var anchor=Address((float)entry[1],(float)entry[3]);
                if(loopHomes.Contains(anchor))continue;
                if((id>=24&&id<44||SmallLanding(id))&&FabricOwns(anchor))continue;
                if(id>=40&&id<=43&&stackedShops.TryGetValue(anchor,out var selected)&&id!=selected)continue;
                var instance=Matrix4x4.TRS(new Vector3((float)entry[1],(float)entry[2],-(float)entry[3]),
                    Quaternion.Euler(0,(float)entry[4]*Mathf.Rad2Deg,0),new Vector3((float)entry[5],(float)entry[6],(float)entry[7]));
                if((id>=24&&id<38)||SmallLanding(id))Landing(block,id,ref instance);
                block.Add(id,instance);
                if((id>=24&&id<40)||SmallLanding(id))FoundationPlants(block,id,instance);
            }
            foreach(var row in tile.signs){
                float signWidth=(float)row[5];
                var label=Label((string)row[0],block.root.transform,signWidth,signWidth==3.8f?.53f:signWidth*.18f);
                label.position=new Vector3((float)row[1],(float)row[2],-(float)row[3]);
                label.rotation=Quaternion.Euler(0,-(float)row[4]*Mathf.Rad2Deg,0);
            }
            // JToken children retain their parent array and all its siblings.
            // Keep just transforms, compiled footprints and the road IDs.
            tile.instances=null;tile.signs=null;
            PitStage(block,pits,null);
            CollectStand(block,origin,false);
            int orchardStart=tile.houses.Count;
            OuterTrees(block);
            int orchardEnd=tile.houses.Count;
            PlantCollege(block);
            CollectStand(block,origin,true);KeepWalkOpen(block);ClearPondTrail(block);BeachLot(block);
            SetAprons(block,origin);PitStage(block,pits,"apron mask");
            GroundworkTrees(block,origin);PitStage(block,pits,"groundwork walk mask");
            BindGroundwork(block);FitGarden(block);
            RestoreTreePits(block,pits);
            PlaceWayside(block);PitStage(block,pits,"wire clearance");
            SettleTreePits(block,pits);
            StampRoots(block,origin);PitStage(block,pits,"curb margin mask");
            PitReport(block,pits);
            YardRules(block);
            Lots10Trees(block);
            // Wild crowns over a sidewalk can be culled by StampMargins.
            // Keep placement order and geometry unchanged. Reconcile only
            // the orchard footprints appended above, after all filtering.
            for(int i=orchardEnd-1;i>=orchardStart;--i){
                var p=tile.houses[i].center;

                var local=(p-origin)*2;
                int at=4*(1+Mathf.FloorToInt(local.x)+290*(1+Mathf.FloorToInt(local.y)));
                var mask=tile.walkField;
                if((mask==null||(mask[at+1]&1)==0&&mask[at+2]<65&&mask[at+3]<65)&&!GroundworkRoot(tile.ground,p-origin))continue;
                bool present=false;
                foreach(var tree in block.grove){
                    if(tree.pose.m03!=p.x||tree.pose.m23!=-p.y)continue;
                    present=true;break;
                }
                if(!present)tile.houses.RemoveAt(i);
            }
            IndexCollisions(block);GroundLayerPage(block,origin);
            if(Valley.Headless){
                if(bankTex!=null)Destroy(bankTex);
                ReturnPacket(tile);
                AttachHooks(block);
                return;
            }
            var old=RenderTexture.active;
            Graphics.Blit(texture,rt,groundMix,0);
            block.mask=TakePage(288);
            Graphics.Blit(texture,block.mask,groundMix,1);
            RenderTexture.active=old;
            if(bankTex!=null)Destroy(bankTex);
            block.baked=rt;
            block.mat.SetTexture("_MaskMap",block.mask);
            SetWet(block.mat,Mathf.Max(0,damp));
            block.mat.SetTexture("_BaseMap",rt);
            ReturnPacket(tile);
            StandBlock(block);
            AttachHooks(block);
        }
        // In long: "previous" is int.MinValue until the player has a cell.
        static int Distance(Vector2Int a,Vector2Int b)=>(int)System.Math.Min(int.MaxValue,System.Math.Max(System.Math.Abs((long)a.x-b.x),System.Math.Abs((long)a.y-b.y)));
        public void Stream(Vector2 player,bool immediate=false){
            CollegeRange(player);FieldRange(player);ShoreRange(player);
            bool showRiver=(player-new Vector2(-296,-2851)).sqrMagnitude<785*785;
            if(river.activeSelf!=showRiver)river.SetActive(showRiver);
            for(int j=0;j<sites.Length;j++){
                float distance=(player-Data.stops[j==3?1:j+2].position).sqrMagnitude;
                bool nearby=distance<795*795;
                if(j<3){
                    // Hysteresis avoids rapid changes while coasting near the switch.
                    float cut=sites[j].activeSelf?625:570;
                    nearby=distance<cut*cut;
                    bool distant=!nearby&&distance<1500*1500;
                    if(schoolDistance[j].activeSelf!=distant)schoolDistance[j].SetActive(distant);
                }
                if(sites[j].activeSelf!=nearby)sites[j].SetActive(nearby);
            }
            bool onLoop=(player-new Vector2(674,-1075)).sqrMagnitude<795*795;
            if(cherry.activeSelf!=onLoop)cherry.SetActive(onLoop);
            Vector2Int center=WorldData.Cell(player);
            StreamRing(player,center,immediate);
            UpdateEast();
            UpdatePorch();
            UpdateStroll();
            UpdateBendHouses();
        }
        // Same AABB as before, centred ten metres above a trunk with
        // half-extents (14,20,14). Expand the six planes once per camera.
        readonly Vector4[] canopyPlanes=new Vector4[6];
        readonly Vector4[] shadePlanes=new Vector4[6];
        readonly Vector4[] objectPlanes=new Vector4[6];
        Bounds[] localBoxes;
        void PrepareGrove(){
            // The late afternoon sun can project a shadow far in front
            // of a tree behind the player. Sweep toward the light rather
            // than culling shadow casters against the camera alone.
            var sun=RenderSettings.sun;
            var ray=sun==null?Vector3.down:sun.transform.forward;
            var sweep=ray*(45f/Mathf.Max(.1f,-ray.y));
            ResetCasters(sweep);
            Flora13Clear();
            for(int i=0;i<6;i++){
                Vector3 v=planes[i].normal;
                float w=planes[i].distance+10*v.y+14*(Mathf.Abs(v.x)+Mathf.Abs(v.z))+20*Mathf.Abs(v.y);
                canopyPlanes[i]=new Vector4(v.x,v.y,v.z,w+.01f);
                float cast=Mathf.Max(0,Vector3.Dot(v,sweep))+2;
                shadePlanes[i]=new Vector4(v.x,v.y,v.z,w+cast);
                objectPlanes[i]=new Vector4(v.x,v.y,v.z,planes[i].distance+cast);
            }
        }
        static bool Inside(Vector4[] clip,float x,float y,float z,float radius=0){
            for(int i=0;i<6;i++){
                ref var p=ref clip[i];
                if(p.x*x+p.y*y+p.z*z+p.w+radius<0)return false;
            }
            return true;
        }
        // RenderMeshInstanced culls the bounds of the entire submission.
        // Reject individual placements before combining the visible tiles.
        // Sum transformed half-axes to enclose even nonuniform scaled lots.
        bool InView(Bounds box,in Matrix4x4 m){
            var c=m.MultiplyPoint3x4(box.center);
            var r=box.extents;
            float x=Mathf.Abs(m.m00)*r.x+Mathf.Abs(m.m01)*r.y+Mathf.Abs(m.m02)*r.z;
            float y=Mathf.Abs(m.m10)*r.x+Mathf.Abs(m.m11)*r.y+Mathf.Abs(m.m12)*r.z;
            float z=Mathf.Abs(m.m20)*r.x+Mathf.Abs(m.m21)*r.y+Mathf.Abs(m.m22)*r.z;
            return Inside(objectPlanes,c.x,c.y,c.z,Mathf.Sqrt(x*x+y*y+z*z));
        }
        void GatherGrove(List<Tree> grove,Vector3 eye){
            foreach(var tree in grove){
                var m=tree.pose;
                float dx=m.m03-eye.x,dy=m.m13-eye.y,dz=m.m23-eye.z;
                float range=dx*dx+dz*dz,d=range+dy*dy,level=d*gfx15Leaf;
                if(range>=FullWood*FullWood||tree.brushRange>0&&d>=tree.brushRange*tree.brushRange)continue;
                // Retain nearby off-camera shadow casters.
                if(!Inside(d>105*105?canopyPlanes:shadePlanes,m.m03,m.m13,m.m23))continue;
                // The valley forest reaches full size at 429 m. Match its
                // horizontal distance and let it take over before a streamed
                // block can retire (432 m from the player on a straight road).
                // Keep the near stand full through the start of the overlap.
                if(range>FirstWood*FirstWood&&tree.brushRange==0){
                    float fade=(Mathf.Sqrt(range)-FirstWood)/(FullWood-FirstWood);
                    float taper=1-Mathf.SmoothStep(0,1,fade*fade);
                    if(taper<.025f)continue;
                    m.m00*=taper;m.m02*=taper;m.m20*=taper;m.m22*=taper;m.m11*=taper;
                }
                int id=tree.species;
                if(tree.model13!=0){
                    Flora13Add(tree,m,level,dx,dz,range);
                }else if(tree.brushRange>0){
                    m.m11*=Mathf.Clamp01((tree.brushRange-Mathf.Sqrt(d))/49);
                    visible[id>=18?frondStart+id-18:brushStart+id%3].Add(m);
                }else if(tree.trim!=0){
                    int slot=trimStart+6*(tree.trim-1)+(level<tree.close2?0:level<tree.middle2?2:4);
                    visible[slot].Add(m);
                }else{
                    if(level<tree.middle2)AddCaster(id,m,dx,dz,range);
                    if(!Inside(canopyPlanes,m.m03,m.m13,m.m23))continue;
                    if(level<tree.close2)closeTrees[id].Add(m);
                    else visible[level<tree.middle2?6+id:highResLeaves+36+id].Add(m);
                }
            }
        }
        public Matrix4x4 Contact;
        internal bool testHideTrees,testHideDistance;
        public void Draw(Camera cam){
            if(Valley.Headless)return;
            LitGlow.Tick();
            GeometryUtility.CalculateFrustumPlanes(cam,planes);
            PrepareGrove();RenderPlants(cam);
            if(!testHideTrees&&!testHideDistance)DrawForest(cam.transform.position);
            DrawNorth(cam.transform.position);
            foreach(var batch in visible.Values)batch.Clear();
            var eye=cam.transform.position;
            StandHomes(eye);
            if(!testHideDistance)DrawSkyline(eye);
            fleet.Reset();
            DrawGarageParking(eye);
            DrawTransit(eye);
            if(car10Feed!=null){passing.Clear();passing.AddRange(car10Feed);}
            foreach(var car in passing)if(car.own)fleet.Under14(car.pose,Body14.Named(model14.name));else fleet.Add(car.type,car.pose,car.paint,!car.parked,car.braking,car.travel,eye,planes,car.dent);
            Lots10Draw(eye);
            foreach(var kv in active){
                if(!GeometryUtility.TestPlanesAABB(planes,kv.Value.bounds))continue;
                if(!testHideTrees)GatherGrove(kv.Value.grove,eye);
                GatherWayside(kv.Value,eye);
                if(kv.Value.shingle!=null)DrawRocks(kv.Value,eye);
                foreach(var post in kv.Value.indicators)DrawWalk(post);
                foreach(var l in kv.Value.lights)
                    visible[l.color==l.approach.Aspect(RoadTime)?-6-l.color:-5].Add(l.pose);
                if(kv.Value.fixedCars!=null)
                    foreach(var car in kv.Value.fixedCars)
                        fleet.Add(car.type,car.pose,car.paint,false,false,0,eye,planes);
                foreach(var batch in kv.Value.elements){
                    if(SharedHouse(batch.Key)||StandsInBlock(batch.Key))continue;
                    if(batch.Key>=44&&batch.Key<50){
                        foreach(var pose in batch.Value)Parked(batch.Key-44,pose,eye);
                        continue;
                    }
                    if(!visible.TryGetValue(batch.Key,out var elements))visible.Add(batch.Key,elements=new List<Matrix4x4>());
                    if(batch.Key<0)elements.AddRange(batch.Value);
                    else{
                        var box=localBoxes[batch.Key];
                        foreach(var m in batch.Value)if(InView(box,m))elements.Add(m);
                    }
                }
            }
            fleet.Draw(Contact);
            DrawTreeShadows();
            HomesBegin();
            DrawHooks(cam);
            FabricDraw(cam);
            HomesDraw(cam);
            WetDraw(cam);
            Flora13Draw();
            foreach(var batch in visible){
                int start=0;
                while(start<batch.Value.Count){
                    int count=Mathf.Min(buffer.Length,batch.Value.Count-start);
                    batch.Value.CopyTo(start,buffer,0,count);
                    if(batch.Key<0){DrawHardware(batch.Key,count);start+=count;continue;}
                    if(batch.Key>=firstPole&&batch.Key<firstPole+10){RenderWayside(batch.Key,count);start+=count;continue;}
                    if(batch.Key>=trimStart){RenderTrimmed(batch.Key,count);start+=count;continue;}
                    bool horizonTree=batch.Key>=highResLeaves+36&&batch.Key<brushStart;
                    bool trunk=(horizonTree&&batch.Key<highResLeaves+54)||(batch.Key>=6&&batch.Key<24)||(batch.Key>=highResWood&&batch.Key<highResLeaves);
                    bool canopy=(batch.Key>=6&&batch.Key<24)||(batch.Key>=highResWood&&batch.Key<brushStart);
                    var args=new RenderParams(trunk?bark:batch.Key>=frondStart?fronds:batch.Key>=highResLeaves?foliage:walls){shadowCastingMode=canopy?ShadowCastingMode.Off:ShadowCastingMode.On,receiveShadows=true};
                    if(batch.Key>=postKit&&batch.Key<postKit+3&&rainPost!=null)args.material=rainPost;
                    Graphics.RenderMeshInstanced(args,models[batch.Key],0,buffer,count);
                    if(batch.Key>=40&&batch.Key<=43){
                        for(int k=1;k<models[batch.Key].subMeshCount;k++){
                            if(models[batch.Key].GetIndexCount(k)==0)continue;
                            args.material=fronts[k];
                            Graphics.RenderMeshInstanced(args,models[batch.Key],k,buffer,count);
                        }
                    }
                    if((batch.Key>=24&&batch.Key<40)||SmallLanding(batch.Key)){
                        args.material=siding;
                        Graphics.RenderMeshInstanced(args,models[batch.Key],1,buffer,count);
                        if(models[batch.Key].subMeshCount==3){
                            args.material=sashGlass;
                            Graphics.RenderMeshInstanced(args,models[batch.Key],2,buffer,count);
                        }
                    }
                    start+=count;
                }
            }
        }
        void OnDestroy(){
            Flora13Release();
            HomesRelease();
            NightRelease();
            NightTownRelease();
            YardRelease();
            FabricRelease();
            ReleaseStream();
            ReleaseTransit();
            Destroy(streetLens);
            if(groundContact!=null)Destroy(groundContact);
            if(roadEdge!=null)Destroy(roadEdge);
            if(curbShade!=null)Destroy(curbShade);
            ReleaseRiver();ReleaseFields();ReleaseTrail();Destroy(pondCover);
            Destroy(sashGlass);Destroy(lawnTexture);Destroy(apronTexture);Destroy(pavementField);Destroy(yardField);Destroy(asphaltWork);
            ReleaseRoads();ReleaseHorizon();ReleaseHomes();foreach(var mesh in silhouette)Destroy(mesh);
            foreach(var block in ridgeBlocks)Destroy(block.Value);
            foreach(var scatter in wild)if(scatter!=null){Destroy(scatter.mat);Destroy(scatter.mesh);}
            foreach(var b in active.Values)b.Release();
            foreach(var m in models)Destroy(m);
            foreach(var m in hiker)Destroy(m);
            foreach(var m in collegeMeshes)Destroy(m);
            foreach(var m in localDetails)Destroy(m);
            if(filteredLines)Destroy(filteredLines);
            foreach(var m in schoolWings)Destroy(m);
            foreach(var mesh in openWater)Destroy(mesh);
            foreach(var mesh in wallParts)Destroy(mesh);
            foreach(var mesh in stones)Destroy(mesh);
            Destroy(mineral);
            Destroy(fronds);Destroy(brick);Destroy(bark);Destroy(lake);if(fronts!=null)for(int k=2;k<fronts.Length;k++)Destroy(fronts[k]);
            foreach(var mesh in labels.Values)Destroy(mesh);
            foreach(var mesh in loopMeshes)Destroy(mesh);
            foreach(var mesh in strollMeshes)Destroy(mesh);
            foreach(var mesh in eastPaving)if(mesh)Destroy(mesh);
            Destroy(hearthGlass);ReleaseSiding();
            Destroy(yardSurface);Destroy(enamel);Destroy(swatches);Destroy(walls);fleet?.Release();Destroy(groundMix);
        }
    }
}
