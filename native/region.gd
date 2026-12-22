extends Node3D
# Local X points east. Local Z points south. One world unit equals one meter.
const SIZE := 144
const RES := 288
const GROUND = preload("res://ground.gdshader")
var index: Dictionary
var heights: PackedByteArray
var routes: Dictionary
var street_graph := AStar2D.new()
var kit: Array[ArrayMesh] = []
var live := {}
var loading := {}
var current := Vector2i(9999,9999)
var surface := StandardMaterial3D.new()
var font = preload("res://barlow800.ttf")
var active := {}
var file: FileAccess

func _ready():
    index=JSON.parse_string(FileAccess.get_file_as_string("res://data/index.bin"))
    routes=JSON.parse_string(FileAccess.get_file_as_string("res://data/routes.bin"))
    heights=FileAccess.get_file_as_bytes("res://data/survey.bin")
    file=FileAccess.open("res://data/world.bin",FileAccess.READ)
    surface.vertex_color_use_as_albedo=true
    surface.cull_mode=BaseMaterial3D.CULL_DISABLED
    surface.roughness=0.83
    var lib=FileAccess.open("res://data/kit.bin",FileAccess.READ)
    while lib.get_position()<lib.get_length():
        kit.append(decode_mesh(lib.get_buffer(lib.get_32())))
    var ns=routes.nodes
    street_graph.reserve_space(ns.size())
    for i in ns.size():
        var n=ns[i]
        street_graph.add_point(i,Vector2(n[0],n[1]))
    for i in ns.size():
        var n=ns[i]
        for j in range(2,n.size()):
            if n[j]>i:street_graph.connect_points(i,int(n[j]))

func decode_mesh(raw:PackedByteArray)->ArrayMesh:
    var count=int(raw.size()/24)
    var pos=PackedVector3Array()
    var colors=PackedColorArray()
    var normals=PackedVector3Array()
    pos.resize(count)
    colors.resize(count)
    normals.resize(count)
    var data=raw.to_float32_array()
    for i in count:
        var a=i*3
        pos[i]=Vector3(data[a],data[a+1],data[a+2])
        a+=count*3
        colors[i]=Color(data[a],data[a+1],data[a+2])
        if i%3==2:
            var normal=(pos[i]-pos[i-2]).cross(pos[i-1]-pos[i-2]).normalized()
            normals[i]=normal
            normals[i-1]=normal
            normals[i-2]=normal
    var arrays=[]
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX]=pos
    arrays[Mesh.ARRAY_NORMAL]=normals
    arrays[Mesh.ARRAY_COLOR]=colors
    var mesh=ArrayMesh.new()
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    mesh.surface_set_material(0,surface)
    return mesh

func altitude(p:Vector2)->float:
    var u=clampf((p.x+10800.)/6.,0,5498.99)
    var v=clampf((p.y+9300.)/6.,0,3898.99)
    var k=(int(v)*5500+int(u))*2
    var top=lerpf(heights.decode_s16(k),heights.decode_s16(k+2),u-int(u))
    var bottom=lerpf(heights.decode_s16(k+11000),heights.decode_s16(k+11002),u-int(u))
    return lerpf(top,bottom,v-int(v))*.05-95.

func world(p:Vector2)->Vector3:
    return Vector3(p.x,altitude(p),p.y)

func coord(p:Vector2)->Vector2i:
    return Vector2i((p/SIZE).floor())

func local_roads(p:Vector2)->Array:
    var k=coord(p)
    return live[k].roads if live.has(k) else []

func nearest(p:Vector2)->Array:
    var nearest_point=p
    var distance=INF
    var name=""
    var yaw=0.
    var width=0.
    for id in local_roads(p):
        var road=routes.roads[id]
        var points=road[2]
        for i in range(2,points.size(),2):
            var a=Vector2(points[i-2],points[i-1])
            var b=Vector2(points[i],points[i+1])
            var q=Geometry2D.get_closest_point_to_segment(p,a,b)
            var d=p.distance_squared_to(q)
            if d<distance:
                nearest_point=q
                distance=d
                name=road[0]
                yaw=atan2(b.x-a.x,a.y-b.y)
                width=[2.85,4.3,5.,5.9,7.][int(road[1])]
    return [nearest_point,sqrt(distance),name,yaw,width]

func route(p:Vector2,stop:int)->PackedVector2Array:
    var s=routes.stops[stop]
    var start=street_graph.get_closest_point(p)
    var end=Vector2(s[0],s[1])
    var result=street_graph.get_point_path(start,int(s[6]))
    var other=street_graph.get_point_path(start,int(s[7]))
    result.append(end)
    other.append(end)
    if length(other,p)<length(result,p):result=other
    return result

func length(points:PackedVector2Array,p:Vector2)->float:
    var total=0.
    for q in points:
        total+=p.distance_to(q)
        p=q
    return total

func blocked(p:Vector2)->bool:
    var k=coord(p)
    if !live.has(k) or p.x < -10230 or p.x>20980 or p.y< -8375 or p.y>13070:return true
    var uv=Vector2i((p-Vector2(k)*SIZE)*2.)
    var img=live[k].img
    if img:
        var c=img.get_pixel(clampi(uv.x,0,287),clampi(uv.y,0,287))
        if c.b>c.r*1.7:return true
    for offset in [Vector2i.ZERO,Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN,Vector2i(1,1),Vector2i(1,-1),Vector2i(-1,1),Vector2i(-1,-1)]:
        if !live.has(k+offset):continue
        for b in live[k+offset].boxes:
            var d=(p-Vector2(b[0],b[1])).rotated(-b[4]).abs()
            if d.x<b[2]*.5+.6 and d.y<b[3]*.5+.6:
                if b[5].is_empty() or Geometry2D.is_point_in_polygon(p,b[5]):return true
    return false

func model(parent:Node3D,mesh:Mesh)->MeshInstance3D:
    var obj=MeshInstance3D.new()
    obj.mesh=mesh
    parent.add_child(obj)
    return obj

func prepare(k:Vector2i,compressed:PackedByteArray,raw_size:int)->Dictionary:
    var root=Node3D.new()
    var origin=Vector2(k)*SIZE
    var img:Image
    var meta=[[],[],[],[]]
    var tile=ShaderMaterial.new()
    tile.shader=GROUND
    if raw_size:
        var raw=compressed.decompress(raw_size,FileAccess.COMPRESSION_DEFLATE)
        var size=raw.decode_u32(0)
        meta=JSON.parse_string(raw.slice(4,size+4).get_string_from_utf8())
        var end=size+4+RES*RES*4
        img=Image.create_from_data(RES,RES,false,Image.FORMAT_RGBA8,raw.slice(size+4,end))
        if end<raw.size():model(root,decode_mesh(raw.slice(end)))
    else:
        img=Image.create(1,1,false,Image.FORMAT_RGBA8)
        img.fill(Color("929b43"))
    for b in meta[1]:
        var poly=PackedVector2Array()
        for i in range(0,b[5].size(),2):poly.append(Vector2(b[5][i],b[5][i+1]))
        b[5]=poly
    var grid=PlaneMesh.new()
    grid.size=Vector2(SIZE,SIZE)
    grid.subdivide_width=35
    grid.subdivide_depth=35
    var arr=grid.get_mesh_arrays()
    var vertices:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
    var center=origin+Vector2.ONE*72
    for i in vertices.size():
        vertices[i].y=altitude(Vector2(vertices[i].x,vertices[i].z)+center)
    arr[Mesh.ARRAY_VERTEX]=vertices
    var terrain=ArrayMesh.new()
    terrain.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
    var plane=model(root,terrain)
    plane.position=Vector3(center.x,0,center.y)
    plane.material_override=tile
    plane.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var batches={}
    for entry in meta[0]:
        var id=int(entry[0])
        if !batches.has(id):batches[id]=[]
        var basis=Basis(Vector3.UP,-entry[4])*Basis.from_scale(Vector3(entry[5],entry[6],entry[7]))
        batches[id].append(Transform3D(basis,Vector3(entry[1],entry[2],entry[3])))
    var rng=RandomNumberGenerator.new()
    rng.seed=hash(k)
    for j in 13:
        for i in 13:
            var d=Vector2(i+rng.randf_range(.15,.85),j+rng.randf_range(.15,.85))*SIZE/13.
            var p=origin+d
            if raw_size:
                var color=img.get_pixel(int(d.x*2),int(d.y*2))
                if color!=Color("929b43"):continue
            if p.distance_to(Vector2(-177,-2870))<44 or p.distance_to(Vector2(14404,11534))<42:continue
            if p.distance_to(Vector2(662,-1045))<16 or p.distance_to(Vector2(153,240))<16:continue
            var free=true
            for b in meta[1]:
                var dif=(p-Vector2(b[0],b[1])).rotated(-b[4]).abs()
                if dif.x<b[2]*.5+2.2 and dif.y<b[3]*.5+2.2:
                    free=false
                    break
            if !free:continue
            var id=rng.randi_range(6,23)
            if !batches.has(id):batches[id]=[]
            var scale_factor=rng.randf_range(.65,1.38)
            batches[id].append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*scale_factor),world(p)))
    for id in batches:
        var multi=MultiMesh.new()
        multi.transform_format=MultiMesh.TRANSFORM_3D
        multi.mesh=kit[id]
        multi.instance_count=batches[id].size()
        for i in multi.instance_count:multi.set_instance_transform(i,batches[id][i])
        var inst=MultiMeshInstance3D.new()
        inst.multimesh=multi
        root.add_child(inst)
    img.generate_mipmaps()
    return {"root":root,"boxes":meta[1],"labels":meta[2],"roads":meta[3],"img":img,"tile":tile,"has_map":raw_size>0}

func read_chunk(k:Vector2i)->Array:
    var key=str(k.x)+","+str(k.y)
    var bytes=PackedByteArray()
    var count=0
    if index.has(key):
        var spec=index[key]
        file.seek(int(spec[0]))
        bytes=file.get_buffer(int(spec[1]))
        count=int(spec[2])
    return [bytes,count]

func attach(k:Vector2i,data:Dictionary):
    data.tile.set_shader_parameter("tile",ImageTexture.create_from_image(data.img))
    if !data.has_map:data.img=null
    live[k]=data
    add_child(data.root)
    for row in data.labels:
        var label=Label3D.new()
        label.font=font
        label.font_size=64
        label.text=row[0]
        label.pixel_size=minf(.006,row[5]/maxf(1.,font.get_string_size(row[0],HORIZONTAL_ALIGNMENT_LEFT,-1,64).x)*.88)
        label.position=Vector3(row[1],row[2],row[3])
        label.rotation.y=row[4]
        label.double_sided=false
        label.visibility_range_end=89
        label.outline_size=2
        data.root.add_child(label)

func radius(a:Vector2i,b:Vector2i)->int:
    return maxi(absi(a.x-b.x),absi(a.y-b.y))

func stream(p:Vector2,instant:=false):
    var center=coord(p)
    if center!=current or instant:
        current=center
        for k in live.keys():
            if radius(k,center)>2:
                live[k].root.queue_free()
                live.erase(k)
        for r in range(3):
            for x in range(-r,r+1):
                for z in range(-r,r+1):
                    var k=center+Vector2i(x,z)
                    if radius(k,center)!=r or live.has(k) or loading.has(k):continue
                    var bytes=read_chunk(k)
                    if instant and r<2:
                        attach(k,prepare(k,bytes[0],bytes[1]))
                    else:
                        var result=[]
                        var task=WorkerThreadPool.add_task(func():result.append(prepare(k,bytes[0],bytes[1])))
                        loading[k]=[task,result]
    var added=0
    for k in loading.keys():
        var task=loading[k][0]
        if WorkerThreadPool.is_task_completed(task) or (instant and radius(k,current)<2):
            WorkerThreadPool.wait_for_task_completion(task)
            var data=loading[k][1][0]
            loading.erase(k)
            if radius(k,current)>2:data.root.free()
            else:attach(k,data)
            added+=1
            if added>=2 and !instant:break

func _exit_tree():
    for entry in loading.values():
        WorkerThreadPool.wait_for_task_completion(entry[0])
        entry[1][0].root.free()
