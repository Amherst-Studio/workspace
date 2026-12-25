// Drives the unchanged code of today's two cars through fixed key sequences and writes one row per 10 ms step.
//   dotnet run -c Release -- <out folder>
using System.Globalization;using System.IO;using System.Text;using Amherst;using UnityEngine;
static class Today {
    static string F(float v)=>v.ToString("R",CultureInfo.InvariantCulture);
    static void Main(string[] a){
        CultureInfo.DefaultThreadCurrentCulture=CultureInfo.InvariantCulture;Directory.CreateDirectory(a[0]);
        foreach(var line in File.ReadAllLines(a[1])){                           // name car push surface wet; then seconds gas turn hand, ...
            if(line.Length==0||line[0]=='#')continue;var p=line.Split(';');var h=p[0].Split(' ',System.StringSplitOptions.RemoveEmptyEntries);
            var car=new Homecoming(h[1]=="coupe");for(int i=0;i<120;i++)car.Keys(0,0,false,-1,0);
            float push=float.Parse(h[2],CultureInfo.InvariantCulture),wet=float.Parse(h[4],CultureInfo.InvariantCulture);int surface=int.Parse(h[3]);if(push!=0)car.Push(push);
            var s=new StringBuilder("t,px,py,pz,qx,qy,qz,qw,vx,vy,vz,wx,wy,wz,steer,gear,rpm,throttle");for(int i=0;i<4;i++)s.Append($",load{i},omega{i},sx{i},sy{i},fx{i},fy{i}");s.Append('\n');int n=0;
            for(int k=1;k<p.Length;k++){
                var c=p[k].Split(' ',System.StringSplitOptions.RemoveEmptyEntries);if(c.Length<4)continue;int steps=(int)System.MathF.Round(float.Parse(c[0],CultureInfo.InvariantCulture)*100);
                for(int j=0;j<steps;j++){
                    car.Keys(float.Parse(c[1],CultureInfo.InvariantCulture),float.Parse(c[2],CultureInfo.InvariantCulture),c[3]=="1",surface,wet);n++;var b=car.Body;var w=car.Wheel(0);
                    s.Append(F(n*.01f)).Append(',');foreach(var v in new[]{b.position.x,b.position.y,b.position.z,b.rotation.x,b.rotation.y,b.rotation.z,b.rotation.w,b.linearVelocity.x,b.linearVelocity.y,b.linearVelocity.z,b.angularVelocity.x,b.angularVelocity.y,b.angularVelocity.z,w.steer,w.gear,w.rpm})s.Append(F(v)).Append(',');s.Append(F(w.throttle));
                    for(int i=0;i<4;i++){w=car.Wheel(i);foreach(var v in new[]{w.load,w.omega,w.sx,w.sy,w.fx,w.fy})s.Append(',').Append(F(v));}
                    s.Append('\n');
                }
            }
            File.WriteAllText(Path.Combine(a[0],h[0]+"-"+h[1]+".csv"),s.ToString());
        }
    }
}
