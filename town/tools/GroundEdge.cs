// Usage: tools/groundedge.sh <Assets folder> [fabric.bin]   (run after ground.bin, fabric.bin or paint.bin change)
// Writes StreamingAssets/Amherst/groundedge.bin: the surveyed ground pages (ground.bin) with lone specks of paving
// removed, lawn and paving corners rounded, and a concrete walk drawn from the bottom step of each house flight
// (fabric.bin, fabrickit.bin beside it) to the nearest surveyed walk or drive within 6 m.
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Text;
using System.Text.Json;

static class GroundEdge {
        
        const int Side=290,Cells=Side*Side;
        [ThreadStatic] static byte[] high,seen,peak,floor,lane;
        [ThreadStatic] static float[] sum,pass;
        [ThreadStatic] static List<int> blob;

        static void Page(byte[] page){
            if(high==null){
                high=new byte[Cells];seen=new byte[Cells];peak=new byte[Cells];floor=new byte[Cells];lane=new byte[Cells];
                sum=new float[Cells];pass=new float[Cells];blob=new List<int>(256);
            }
            for(int k=0;k<Cells;k++)high[k]=Math.Max(page[4*k],Math.Max(page[4*k+1],page[4*k+2]));
            Specks(page);
            Round(page);
        }
        // Paving of a square metre or two with nothing near it: a grey disc alone in a lawn.
        static void Specks(byte[] page){
            const int small=12;
            Array.Clear(seen,0,Cells);
            for(int start=0;start<Cells;start++){
                if(high[start]<128||seen[start]!=0)continue;
                blob.Clear();blob.Add(start);seen[start]=1;
                for(int n=0;n<blob.Count;n++){
                    int k=blob[n],x=k%Side,z=k/Side;
                    void Visit(int to){if(seen[to]==0&&high[to]>=128){seen[to]=1;blob.Add(to);}}
                    if(x>0)Visit(k-1);if(x<Side-1)Visit(k+1);if(z>0)Visit(k-Side);if(z<Side-1)Visit(k+Side);
                }
                if(blob.Count>small)continue;
                bool alone=true;
                foreach(int k in blob){
                    int x=k%Side,z=k/Side;
                    if(x<2||z<2||x>=Side-2||z>=Side-2||page[4*k+3]<128){alone=false;break;}
                    for(int j=-2;j<=2&&alone;j++)for(int i=-2;i<=2;i++){
                        int to=k+j*Side+i;
                        if(high[to]>=128&&!blob.Contains(to)){alone=false;break;}
                    }
                    if(!alone)break;
                }
                if(!alone)continue;
                foreach(int k in blob)for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){
                    int to=k+j*Side+i;
                    for(int c=0;c<3;c++)page[4*to+c]=Math.Min(page[4*to+c],(byte)104);
                    high[to]=Math.Min(high[to],(byte)104);
                }
            }
        }
        static void Blur(float[] from,float[] to,int step,int reach){
            for(int row=0;row<Side;row++){
                int first=step==1?row*Side:row;
                float total=0;
                for(int i=-reach;i<=reach;i++)total+=from[first+step*Math.Clamp(i,0,Side-1)];
                for(int i=0;i<Side;i++){
                    to[first+step*i]=total/(2*reach+1);
                    total+=from[first+step*Math.Min(Side-1,i+reach+1)]-from[first+step*Math.Max(0,i-reach)];
                }
            }
        }
        static void Spread(byte[] from,byte[] to,int step,int reach,bool most){
            for(int row=0;row<Side;row++){
                int first=step==1?row*Side:row;
                for(int i=0;i<Side;i++){
                    byte v=from[first+step*i];
                    for(int j=Math.Max(0,i-reach);j<=Math.Min(Side-1,i+reach);j++){
                        byte w=from[first+step*j];
                        if(most?w>v:w<v)v=w;
                    }
                    to[first+step*i]=v;
                }
            }
        }
        // Round the corners of lawns and paving by about half a metre. Straight edges do not move. Paving
        // under 2 m wide is never cut back, and verges under 1 m from kerb to walk are never filled.
        static void Round(byte[] page){
            const int move=26,broad=60,span=4;
            for(int k=0;k<Cells;k++)sum[k]=high[k];
            Blur(sum,pass,1,3);Blur(pass,sum,Side,3);Blur(sum,pass,1,2);Blur(pass,sum,Side,2);
            Spread(high,lane,1,span,true);Spread(lane,peak,Side,span,true);
            Spread(high,lane,1,span,false);Spread(lane,floor,Side,span,false);
            for(int z=6;z<Side-6;z++)for(int x=6;x<Side-6;x++){
                int k=z*Side+x,v=high[k];
                if(v<88||v>168)continue;
                // Leave the limit of the surveyed authority alone.
                if(page[4*k+3]<128||page[4*(k-6)+3]<128||page[4*(k+6)+3]<128||page[4*(k-6*Side)+3]<128||page[4*(k+6*Side)+3]<128)continue;
                int to=Math.Clamp((int)Math.Round(sum[k]),v-move,v+move);
                if(to<v-3&&peak[k]>=128+broad){
                    for(int c=0;c<3;c++)page[4*k+c]=(byte)Math.Min(page[4*k+c],to);
                }else if(to>v+3&&floor[k]<=128-broad){
                    int kind=page[4*k]>=page[4*k+1]?(page[4*k]>=page[4*k+2]?0:2):(page[4*k+1]>=page[4*k+2]?1:2);
                    page[4*k+kind]=(byte)to;
                }
            }
        }

    // ------------------------------------------------------------------ front paths
    const float Half=.55f,Reach=6,Blend=.6f,Step=.25f;
    readonly record struct V(float x,float y){
        public static V operator+(V a,V b)=>new(a.x+b.x,a.y+b.y);
        public static V operator-(V a,V b)=>new(a.x-b.x,a.y-b.y);
        public static V operator*(V a,float s)=>new(a.x*s,a.y*s);
        public float Dot(V o)=>x*o.x+y*o.y;
        public float Len=>MathF.Sqrt(x*x+y*y);
        public V Unit=>this*(1/MathF.Max(Len,1e-6f));
    }
    static float ToSegment(V p,V a,V b){
        V ab=b-a;float t=Math.Clamp((p-a).Dot(ab)/MathF.Max(ab.Dot(ab),1e-6f),0,1);
        return (a+ab*t-p).Len;
    }
    static bool InRing(V p,V[] r){
        bool inside=false;
        for(int i=0,j=r.Length-1;i<r.Length;j=i++)
            if((r[i].y>p.y)!=(r[j].y>p.y)&&p.x<(r[j].x-r[i].x)*(p.y-r[i].y)/(r[j].y-r[i].y)+r[i].x)inside=!inside;
        return inside;
    }
    static float ToRing(V p,V[] r){
        if(InRing(p,r))return 0;
        float best=1e9f;
        for(int i=0,j=r.Length-1;i<r.Length;j=i++)best=MathF.Min(best,ToSegment(p,r[j],r[i]));
        return best;
    }
    // Shapes in 8 m bins: building outlines, porch floors and flights (closed rings).
    sealed class Bins<T> {
        readonly Dictionary<(int,int),List<T>> all=new();
        static readonly List<T> none=new();
        public void Add(T item,float x0,float y0,float x1,float y1){
            for(int i=(int)MathF.Floor((x0-1)/8);i<=(int)MathF.Floor((x1+1)/8);i++)
                for(int j=(int)MathF.Floor((y0-1)/8);j<=(int)MathF.Floor((y1+1)/8);j++){
                    if(!all.TryGetValue((i,j),out var list))all[(i,j)]=list=new();
                    list.Add(item);
                }
        }
        public List<T> At(V p)=>all.TryGetValue(((int)MathF.Floor(p.x/8),(int)MathF.Floor(p.y/8)),out var l)?l:none;
    }
    static readonly Bins<V[]> buildings=new(),porches=new(),flights=new();
    static readonly Bins<(V a,V b,float ha,float hb)> roads=new();
    static void AddRing(Bins<V[]> to,V[] r)=>to.Add(r,r.Min(p=>p.x),r.Min(p=>p.y),r.Max(p=>p.x),r.Max(p=>p.y));
    static bool Near(Bins<V[]> set,V p,float margin){
        foreach(var r in set.At(p))if(ToRing(p,r)<=margin)return true;
        return false;
    }
    static bool OnRoad(V p,float margin){
        foreach(var s in roads.At(p)){
            V ab=s.b-s.a;float t=Math.Clamp((p-s.a).Dot(ab)/MathF.Max(ab.Dot(ab),1e-6f),0,1);
            if((s.a+ab*t-p).Len<s.ha+(s.hb-s.ha)*t+margin)return true;
        }
        return false;
    }
    // The hand-built home on Cherry Lane and its beds: nothing is drawn there.
    static bool HandBuilt(V p)=>p.x>640&&p.x<705&&p.y>-1065&&p.y<-995;

    static void LoadRoads(string assets){
        using var rules=JsonDocument.Parse(File.ReadAllText(Path.Combine(assets,"Resources/RoadRules.json")));
        using var routes=JsonDocument.Parse(File.ReadAllText(Path.Combine(assets,"StreamingAssets/Amherst/routes.bin")));
        var profile=rules.RootElement.GetProperty("profile");
        float[] half={2.85f,4.3f,5,5.9f,7};
        int id=0;
        foreach(var road in routes.RootElement.GetProperty("roads").EnumerateArray()){
            int kind=road[1].GetInt32();
            var p=road[2].EnumerateArray().Select(v=>v.GetSingle()).ToArray();
            JsonElement widths=default;
            bool has=id<profile.GetArrayLength()&&profile[id].GetArrayLength()>3&&profile[id][3].ValueKind==JsonValueKind.Array;
            if(has)widths=profile[id][3];
            for(int s=1;s<p.Length/2;s++){
                V a=new(p[2*s-2],p[2*s-1]),b=new(p[2*s],p[2*s+1]);
                float ha=has?.5f*widths[s-1].GetSingle():half[kind],hb=has?.5f*widths[s].GetSingle():ha;
                roads.Add((a,b,ha,hb),MathF.Min(a.x,b.x)-9,MathF.Min(a.y,b.y)-9,MathF.Max(a.x,b.x)+9,MathF.Max(a.y,b.y)+9);
            }
            id++;
        }
    }

    sealed class Piece { public V[] ring;public V foot,out_;public float y;public int building; }
    static byte[] Unpack(Stream from,int length){
        var raw=new byte[length];
        using(var stream=new DeflateStream(from,CompressionMode.Decompress))stream.ReadExactly(raw);
        return raw;
    }
    // The lowest piece of each flight, from the packed houses.
    static List<Piece> LoadFabric(string file){
        var kit=File.ReadAllBytes(Path.Combine(Path.GetDirectoryName(file),"fabrickit.bin"));
        var k=new BinaryReader(new MemoryStream(Unpack(new MemoryStream(kit,8,kit.Length-8),BitConverter.ToInt32(kit,4))));
        var names=new string[k.ReadUInt16()];var lo=new (float x,float z)[names.Length];var hi=new (float x,float z)[names.Length];
        for(int i=0;i<names.Length;i++){
            names[i]=Encoding.ASCII.GetString(k.ReadBytes(k.ReadByte()));k.ReadSingle();k.ReadSingle();k.ReadByte();
            lo[i]=(1e9f,1e9f);hi[i]=(-1e9f,-1e9f);
            for(int l=0;l<2;l++){
                int ns=k.ReadByte();
                for(int s=0;s<ns;s++){
                    k.ReadByte();int nv=k.ReadUInt16(),ni=k.ReadInt32();
                    for(int v=0;v<nv;v++){
                        float x=k.ReadSingle();k.ReadSingle();float z=k.ReadSingle();
                        if(l>0)continue;
                        lo[i]=(MathF.Min(lo[i].x,x),MathF.Min(lo[i].z,z));hi[i]=(MathF.Max(hi[i].x,x),MathF.Max(hi[i].z,z));
                    }
                    k.ReadBytes(nv*(3+2+8)+ni*2);
                }
            }
        }
        using var r=new BinaryReader(File.OpenRead(file));
        if(r.ReadUInt32()!=0x31424146||r.ReadUInt32()!=1)throw new InvalidDataException("Expected FAB1");
        int colours=r.ReadInt32();r.BaseStream.Position+=colours*3;
        var slots=new string[r.ReadByte()];
        for(int i=0;i<slots.Length;i++){slots[i]=Encoding.ASCII.GetString(r.ReadBytes(r.ReadByte()));r.ReadSingle();}
        r.BaseStream.Position+=48*2;
        int nb=r.ReadInt32(),nc=r.ReadInt32(),packed=r.ReadInt32(),rawLength=r.ReadInt32();
        var d=new BinaryReader(new MemoryStream(Unpack(new MemoryStream(r.ReadBytes(packed)),rawLength)));
        for(int i=0;i<nb;i++){
            float ox=d.ReadSingle(),oy=d.ReadSingle();
            var ring=new V[d.ReadUInt16()];
            for(int j=0;j<ring.Length;j++)ring[j]=new V(ox+d.ReadSingle(),oy+d.ReadSingle());
            d.ReadBytes(d.ReadByte()*8);
            AddRing(buildings,ring);
        }
        var cells=new (int x,int y,int first,uint at,int packed,int raw)[nc];
        for(int i=0;i<nc;i++){
            int x=d.ReadInt16(),y=d.ReadInt16(),first=d.ReadInt32();d.ReadUInt16();
            uint at=d.ReadUInt32();int p=(int)d.ReadUInt32(),n=(int)d.ReadUInt32();
            d.BaseStream.Position+=12;
            cells[i]=(x,y,first,at,p,n);
        }
        var lowest=new List<Piece>();
        foreach(var cell in cells){
            if(cell.packed==0)continue;
            r.BaseStream.Position=cell.at;
            var raw=Unpack(new MemoryStream(r.ReadBytes(cell.packed)),cell.raw);
            float step=BitConverter.ToSingle(raw,0),cx=cell.x*144+72,cy=cell.y*144+72;
            int ns=raw[4],o=5;
            var slot=new (int slot,int runs,int verts,int count)[ns];
            for(int s=0;s<ns;s++,o+=11)slot[s]=(raw[o],BitConverter.ToUInt16(raw,o+1),BitConverter.ToInt32(raw,o+3),BitConverter.ToInt32(raw,o+7));
            foreach(var s in slot){
                int table=o;o+=s.runs*8;
                int pos=o,nrm=pos+s.verts*6,col=nrm+s.verts*3,uv=col+s.verts*2,idx=uv+s.verts*4;
                o=idx+s.count*2;
                if(slots[s.slot]!="wood"&&slots[s.slot]!="stone")continue;
                // Porch floors and decks (the game's NoteFloor): level faces .12 to 2.2 m above the house's datum.
                int v=0,at=0;
                for(int run=0;run<s.runs;run++){
                    int rv=BitConverter.ToUInt16(raw,table+run*8+2),ri=BitConverter.ToInt32(raw,table+run*8+4);
                    for(int t=at;t+2<at+ri;t+=3){
                        int a=v+BitConverter.ToUInt16(raw,idx+t*2),b=v+BitConverter.ToUInt16(raw,idx+t*2+2),c=v+BitConverter.ToUInt16(raw,idx+t*2+4);
                        if((sbyte)raw[nrm+a*3+1]<100)continue;
                        float Y(int i)=>BitConverter.ToInt16(raw,pos+i*6+2)*step;
                        float h=Y(a);
                        if(h<.12f||h>2.2f||MathF.Abs(h-Y(b))>.01f||MathF.Abs(h-Y(c))>.01f)continue;
                        V P(int i)=>new(cx+BitConverter.ToInt16(raw,pos+i*6)*step,cy-BitConverter.ToInt16(raw,pos+i*6+4)*step);
                        V p=P(a),q=P(b),w=P(c);
                        if(MathF.Abs((q.x-p.x)*(w.y-p.y)-(q.y-p.y)*(w.x-p.x))>.04f)AddRing(porches,new[]{p,q,w});
                    }
                    v+=rv;at+=ri;
                }
            }
            int np=BitConverter.ToInt32(raw,o);o+=4;
            if(np==0)continue;
            int bld=o,kits=bld+np*2,x=kits+np*2+np+np,y=x+np*2,z=y+np*2,yaw=z+np*2,sx=yaw+np*2,sz=sx+np*2;
            var steps=new List<Piece>();
            for(int i=0;i<np;i++){
                int id=BitConverter.ToUInt16(raw,kits+i*2);
                if(!names[id].StartsWith("steps_",StringComparison.Ordinal))continue;
                // Unity pose to map metres: east = x, south = -z; the flight climbs toward its local +z.
                float X=cx+BitConverter.ToInt16(raw,x+i*2)*step,Z=-cy+BitConverter.ToInt16(raw,z+i*2)*step;
                float turn=BitConverter.ToUInt16(raw,yaw+i*2)*(MathF.Tau/65536),wide=BitConverter.ToUInt16(raw,sx+i*2)*.001f;
                float cos=MathF.Cos(turn),sin=MathF.Sin(turn);
                V M(float lx,float lz)=>new(X+lx*wide*cos+lz*sin,-(Z-lx*wide*sin+lz*cos));
                float a=lo[id].x,b=hi[id].x,c=lo[id].z,e=hi[id].z;
                steps.Add(new Piece{ring=new[]{M(a,c),M(b,c),M(b,e),M(a,e)},foot=M((a+b)*.5f,c),out_=new V(-sin,cos),
                    y=BitConverter.ToInt16(raw,y+i*2)*step,building=cell.first+BitConverter.ToUInt16(raw,bld+i*2)});
            }
            foreach(var p in steps)AddRing(flights,p.ring);
            // Pieces of one building that touch are one flight: keep the lowest, then the furthest out.
            foreach(var house in steps.GroupBy(p=>p.building)){
                var list=house.ToList();var group=Enumerable.Range(0,list.Count).ToArray();
                int Root(int i){while(group[i]!=i)i=group[i]=group[group[i]];return i;}
                bool Touch(Piece a,Piece b)=>a.ring.Any(p=>ToRing(p,b.ring)<.35f)||b.ring.Any(p=>ToRing(p,a.ring)<.35f);
                for(int i=0;i<list.Count;i++)for(int j=0;j<i;j++)if(Touch(list[i],list[j]))group[Root(i)]=Root(j);
                foreach(var one in Enumerable.Range(0,list.Count).GroupBy(Root)){
                    var members=one.Select(i=>list[i]).ToList();
                    var low=members.Min(p=>p.y);
                    lowest.Add(members.Where(p=>p.y<low+.05f).OrderByDescending(p=>p.foot.Dot(p.out_)).First());
                }
            }
        }
        return lowest;
    }

    // Mended pages of ground.bin, a few at a time.
    static byte[] ground;
    static readonly Dictionary<(int,int),(int at,int bytes)> index=new();
    static readonly Dictionary<(int,int),byte[]> cache=new();
    static readonly Queue<(int,int)> order=new();
    static void Buffers(){
        if(high!=null)return;
        high=new byte[Cells];seen=new byte[Cells];peak=new byte[Cells];floor=new byte[Cells];lane=new byte[Cells];
        sum=new float[Cells];pass=new float[Cells];blob=new List<int>(256);
    }
    static byte[] Mended((int,int) key){
        var page=new byte[Cells*4];
        var at=index[key];
        using(var stream=new DeflateStream(new MemoryStream(ground,at.at,at.bytes),CompressionMode.Decompress))stream.ReadExactly(page);
        Buffers();Page(page);
        return page;
    }
    static bool Paved(V p){
        var key=((int)MathF.Floor(p.x/144),(int)MathF.Floor(p.y/144));
        if(!cache.TryGetValue(key,out var page)){
            if(!index.ContainsKey(key))return false;
            if(order.Count>=96)cache.Remove(order.Dequeue());
            cache[key]=page=Mended(key);order.Enqueue(key);
        }
        int k=4*(((int)MathF.Floor((p.y-key.Item2*144)*2)+1)*Side+(int)MathF.Floor((p.x-key.Item1*144)*2)+1);
        return page[k+3]>=128&&(page[k]>=128||page[k+1]>=128||page[k+2]>=128);
    }

    // From the foot of the steps: straight out, then the shortest clear way to paving, eased into curves.
    static List<V> Route(Piece f,float margin){
        V start=default;bool open=false;
        foreach(float straight in new[]{.6f,.35f}){
            start=f.foot+f.out_*straight;
            if(!Near(buildings,start,margin-.1f)&&!OnRoad(start,.2f)){open=true;break;}
        }
        if(!open)return null;
        bool Blocked(V p){
            if(HandBuilt(p)||OnRoad(p,.3f))return true;
            if((p-start).Len<.55f)return Near(buildings,p,.2f);
            return Near(buildings,p,margin)||Near(porches,p,margin)||Near(flights,p,margin-.15f);
        }
        // Search over position and heading, turning at most 22.5 degrees a stride, so no walk has a corner:
        // strides of .4 m (bends of about 1 m radius), then .36 m if that finds no way.
        foreach(float stride in new[]{.4f,.36f}){
            var found=Search(f,start,stride,Blocked);
            if(found!=null)return found;
        }
        return null;
    }
    static List<V> Search(Piece f,V start,float stride,Func<V,bool> blocked){
        const int half=34,wide=2*half+1,turns=16;
        int Cell(V p)=>((int)MathF.Round((p.y-start.y)/Step)+half)*wide+(int)MathF.Round((p.x-start.x)/Step)+half;
        var state=new byte[wide*wide];
        bool Blocked(V p){
            int c=Cell(p);
            if(state[c]==0)state[c]=blocked(start+new V((c%wide-half)*Step,(c/wide-half)*Step))?(byte)2:(byte)1;
            return state[c]==2;
        }
        var cost=new float[wide*wide*turns];Array.Fill(cost,1e9f);
        var nodes=new List<(V p,int heading,int from,float length)>();
        var queue=new PriorityQueue<int,float>();
        int first=(int)MathF.Round(MathF.Atan2(f.out_.y,f.out_.x)/(MathF.Tau/turns));
        nodes.Add((start,(first+turns)%turns,-1,0));queue.Enqueue(0,0);
        int goal=-1;
        while(queue.TryDequeue(out int n,out float spent)){
            var at=nodes[n];
            if(spent>cost[Cell(at.p)*turns+at.heading]+.001f&&n>0)continue;
            if((at.p-f.foot).Len<=Reach&&Paved(at.p)&&!OnRoad(at.p,0)){goal=n;break;}
            if(at.length>8.5f)continue;
            for(int turn=-1;turn<=1;turn++){
                int heading=(at.heading+turn+turns)%turns;
                // The first stride leaves along the true line of the flight.
                V way=n==0&&turn==0?f.out_:new V(MathF.Cos(heading*MathF.Tau/turns),MathF.Sin(heading*MathF.Tau/turns));
                V p=at.p+way*stride;
                if((p-start).Len>Reach+1.5f||Blocked(at.p+way*(stride*.5f))||Blocked(p))continue;
                float next=spent+stride*(turn==0?1:1.12f);
                int key=Cell(p)*turns+heading;
                if(next>=cost[key])continue;
                cost[key]=next;nodes.Add((p,heading,n,at.length+stride));queue.Enqueue(nodes.Count-1,next);
            }
        }
        if(goal<0)return null;
        var coarse=new List<V>();
        for(int n=goal;n>=0;n=nodes[n].from)coarse.Add(nodes[n].p);
        coarse.Reverse();
        // The round end of the strip reaches half a width into the paving: no tongue beyond that.
        var line=new List<V>{f.foot-f.out_*.1f};
        void Run(V b){
            V a=line[^1];int n=Math.Max(1,(int)MathF.Ceiling((b-a).Len/.2f));
            for(int i=1;i<=n;i++)line.Add(a+(b-a)*(i/(float)n));
        }
        Run(f.foot);Run(start);
        int held=line.Count;
        foreach(var p in coarse.Skip(1))Run(p);
        // Take the facets out of the bends, holding the straight foot and the far end.
        for(int pass_=0;pass_<80;pass_++)
            for(int i=held;i<line.Count-1;i++){
                V q=line[i]*.5f+(line[i-1]+line[i+1])*.25f;
                if(!Blocked(q))line[i]=q;
            }
        return line;
    }

    // Either edge of the walk inside a footprint (the first .2 m tucks under the bottom tread).
    static bool Crosses(List<V> line){
        float length=0;
        for(int i=1;i<line.Count;i++){
            length+=(line[i]-line[i-1]).Len;
            V n=(line[i]-line[i-1]).Unit;n=new V(-n.y,n.x)*Half;
            if(Near(buildings,line[i],0)||length>.2f&&(Near(buildings,line[i]+n,0)||Near(buildings,line[i]-n,0)))return true;
        }
        return false;
    }
    // Largest change of heading, in degrees, over any metre of the walk.
    static float Bend(List<V> line){
        float most=0;
        for(int i=1;i<line.Count;i++){
            V a=(line[i]-line[i-1]).Unit;float run=0;
            for(int j=i+1;j<line.Count&&run<1;j++){
                run+=(line[j]-line[j-1]).Len;
                most=MathF.Max(most,MathF.Acos(Math.Clamp(a.Dot((line[j]-line[j-1]).Unit),-1,1))*180/MathF.PI);
            }
        }
        return most;
    }

    static int Main(string[] args){
        var clock=System.Diagnostics.Stopwatch.StartNew();
        string assets=args[0],folder=Path.Combine(assets,"StreamingAssets/Amherst/");
        string fabricFile=args.Length>1?args[1]:folder+"fabric.bin";
        ground=File.ReadAllBytes(folder+"ground.bin");
        int count=BitConverter.ToInt32(ground,4);
        for(int i=0;i<count;i++)index[(BitConverter.ToInt16(ground,8+12*i),BitConverter.ToInt16(ground,10+12*i))]=
            (BitConverter.ToInt32(ground,8+12*i+4),BitConverter.ToInt32(ground,8+12*i+8));
        LoadRoads(assets);
        var steps=LoadFabric(fabricFile);
        // Pages a path touches.
        var work=new Dictionary<(int,int),List<List<V>>>();
        var list=new StringBuilder("state,footx,footy,outx,outy,endx,endy,length\n");
        int joined=0,already=0,alone=0,hand=0,upper=0,crossing=0,sharp=0;
        foreach(var f in steps.OrderBy(p=>((int)MathF.Floor(p.foot.x/144),(int)MathF.Floor(p.foot.y/144))).ThenBy(p=>p.foot.x).ThenBy(p=>p.foot.y)){
            string state;List<V> line=null;
            if(f.y>1.5f){upper++;state="upper";}
            else if(HandBuilt(f.foot)){hand++;state="hand";}
            else if(Paved(f.foot+f.out_*.3f)){already++;state="paved";}
            else{
                bool near=false;
                for(float r=.5f;r<=Reach&&!near;r+=.4f)for(int a=0;a<48&&!near;a++){
                    V q=f.foot+new V(MathF.Cos(a*MathF.Tau/48),MathF.Sin(a*MathF.Tau/48))*r;
                    near=Paved(q)&&!OnRoad(q,.3f);
                }
                if(near)foreach(float margin in new[]{.6f,.8f,.45f}){
                    line=Route(f,margin);
                    if(line!=null&&Crosses(line))line=null;
                    if(line!=null)break;
                }
                if(line!=null){joined++;state="joined";}
                else{
                    alone++;
                    state=!near?"alone":Near(buildings,f.foot+f.out_*.6f,.3f)?"alone-wall":"alone-blocked";
                }
            }
            V end=line!=null?line[^1]:f.foot;
            float length=0;
            if(line!=null){
                for(int i=1;i<line.Count;i++)length+=(line[i]-line[i-1]).Len;
                if(Bend(line)>90)sharp++;
                if(Crosses(line))crossing++;
                float x0=line.Min(p=>p.x)-2,x1=line.Max(p=>p.x)+2,y0=line.Min(p=>p.y)-2,y1=line.Max(p=>p.y)+2;
                for(int i=(int)MathF.Floor((x0-1)/144);i<=(int)MathF.Floor((x1+1)/144);i++)
                    for(int j=(int)MathF.Floor((y0-1)/144);j<=(int)MathF.Floor((y1+1)/144);j++){
                        if(!index.ContainsKey((i,j)))continue;
                        if(!work.TryGetValue((i,j),out var l))work[(i,j)]=l=new();
                        l.Add(line);
                    }
            }
            list.Append(FormattableString.Invariant($"{state},{f.foot.x:F2},{f.foot.y:F2},{f.out_.x:F2},{f.out_.y:F2},{end.x:F2},{end.y:F2},{length:F2}\n"));
        }
        var keys=index.Keys.OrderBy(k=>index[k].at).ToArray();
        var pages=new byte[count][];
        System.Threading.Tasks.Parallel.For(0,count,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=4},i=>{
            var key=keys[i];
            var page=Mended(key);
            if(work.TryGetValue(key,out var paths))foreach(var line in paths)Draw(page,key,line);
            var packed=new MemoryStream();
            using(var stream=new DeflateStream(packed,CompressionLevel.SmallestSize))stream.Write(page);
            pages[i]=packed.ToArray();
        });
        using(var output=new BinaryWriter(File.Create(folder+"groundedge.bin"))){
            output.Write(ground,0,8);
            int cursor=8+12*count;
            for(int i=0;i<count;i++){
                output.Write((short)keys[i].Item1);output.Write((short)keys[i].Item2);output.Write(cursor);output.Write(pages[i].Length);
                cursor+=pages[i].Length;
            }
            foreach(var page in pages)output.Write(page);
            // Stamp: the sizes of the ground.bin and fabric.bin this was made from.
            output.Write(new FileInfo(fabricFile).Length);
            output.Write((long)ground.Length);
        }
        if(args.Length>2)File.WriteAllText(args[2],list.ToString());
        Console.WriteLine($"flights {steps.Count}: joined {joined}, already on paving {already}, left alone {alone}, upper {upper}, hand-built {hand}");
        Console.WriteLine($"walks with an edge or centre inside a building footprint: {crossing}; turning over 90 degrees within a metre: {sharp}");
        Console.WriteLine($"{count} pages, {clock.Elapsed.TotalSeconds:F0} s");
        return 0;
    }
    // Concrete, signed distance in channel 1, with a fillet where it meets what was there.
    static void Draw(byte[] page,(int,int) key,List<V> line){
        float ox=key.Item1*144,oy=key.Item2*144;
        int x0=Math.Max(0,(int)((line.Min(p=>p.x)-ox-2)*2)),x1=Math.Min(Side-1,(int)((line.Max(p=>p.x)-ox+2)*2)+1);
        int y0=Math.Max(0,(int)((line.Min(p=>p.y)-oy-2)*2)),y1=Math.Min(Side-1,(int)((line.Max(p=>p.y)-oy+2)*2)+1);
        for(int z=y0;z<=y1;z++)for(int x=x0;x<=x1;x++){
            V p=new(ox+(x-.5f)*.5f,oy+(z-.5f)*.5f);
            float near=1e9f;
            for(int i=1;i<line.Count;i++)near=MathF.Min(near,ToSegment(p,line[i-1],line[i]));
            float d=Half-near;
            if(d<-1.2f)continue;
            int k=4*(z*Side+x);
            bool owned=page[k+3]>=128;
            float old=owned?(Math.Max(page[k],Math.Max(page[k+1],page[k+2]))-128)/60f:-2.1f;
            if(d<old-.3f)continue;
            float h=MathF.Max(Blend-MathF.Abs(old-d),0)/Blend;
            byte to=(byte)Math.Clamp((int)MathF.Round(128+60*(MathF.Max(old,d)+h*h*Blend*.25f)),0,255);
            if(!owned){
                if(d<-.6f)continue;
                page[k]=page[k+2]=0;page[k+1]=to;page[k+3]=255;
            }else if(to>page[k+1])page[k+1]=to;
        }
    }
}
