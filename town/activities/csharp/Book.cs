// What an activity is: the data classes, and the loader that reads places.json, cast.json and the activity files and refuses anything that cannot work.
// Everything here is made once at load and never changed afterwards.
using System;
using System.Collections.Generic;
namespace Amherst.Activities {
    /// <summary>Kinds of condition. DATA.md explains each with its fields.</summary>
    public enum Is:byte{At,Away,Time,Speed,Lean,In,Drive,Foot,Near,Arrived,Aboard,Talk,Photo,Cargo,Hits,Weather,Hour,Heard,Answer,Collect,Search}
    /// <summary>What an actor is told to do. The game carries it out.</summary>
    public enum Order:byte{Gone,Stand,Ride,Follow,Walk,Drive}
    public enum Stuff:byte{Person,Vehicle,Thing}
    public enum Bark:byte{Hit,Lean,Late,Again,Wrong,Found}
    public sealed class Place{public string Id,Label,Kind;public float X,Y,Heading,StandX,StandY,Room;public bool OnFoot=>Kind=="foot"||Kind=="sight";}
    /// <summary>A line to walk along, in map metres: x0, y0, x1, y1 ...</summary>
    public sealed class Way{public string Id;public float[] Points;}
    public sealed class Person{public string Id,Name,Look,About;}
    public sealed class ActorDef{public string Id,Model;public Stuff Is;public int Who=-1,Place=-1,OnlyAfter=-1;public Order First=Order.Stand;}
    public sealed class Line{public int Who,Text,OnlyAfter=-1;public float After=-1;}
    public struct Command{public int Actor,Place,Way;public Order Order;public float Pace;}
    public sealed class Condition{
        public Is Is;public bool Not,Stop,Total,Ordered,Keep,Photo;
        public int Place=int.MinValue,Actor=-1,Count,Right=-1,Text=-1,Warn=-1,Since;
        public float Radius,Hold,Min=float.NegativeInfinity,Max=float.PositiveInfinity,Hint=-1;
        public int[] Places,Options;public uint Types;public int Weather;          // Types and Weather are bit sets
        internal bool OneShot=>Is==Is.Talk||Is==Is.Photo||Is==Is.Answer||Is==Is.Collect||Is==Is.Search;
    }
    public sealed class Step{
        public string Id;public int Goal,Weather=-1,Cargo;public bool Checkpoint;public float Timer=-1;   // Cargo: 1 load, -1 unload. Timer: seconds, 0 stops it
        public Condition[] Need,Fail;public Line[] Lines;public Command[] Commands;
    }
    public sealed class CargoDef{public string Id;public int Name;public float BumpFrom,BumpCost,LeanFrom,LeanCost,Cooling;}
    public sealed class Bonus{public int Text;public float Seconds=-1,Cargo=-1;public int Hits=-1,Fails=-1;}
    public sealed class Pick{public string Id;public int First;public int[] From;public int Count;}
    public sealed class Activity{
        public string Id,Kind,By;public int Index,Title,Blurb,Giver,OfferPlace=-1,Message=-1,Yes=-1,No=-1,TimerText=-1,HurtText=-1,WreckText=-1;
        public float From=-1,To=-1,StartHour=-1,Again=-1,DayPace=.25f;public int OfferWeather=0xF,StartWeather=-1,AfterCount;public int[] After;
        public string[] Needs;public ActorDef[] Actors;public CargoDef Cargo;public Step[] Steps;public Condition[] Always;public Line[][] Barks;
        public Bonus[] Bonus;public Pick[] Picks;public int PickCount;public int Cash,Tip;public string[] Unlock;public string[] Texts;
        public Line[] Ending;
    }
    public sealed class Book {
        public const int MaxActors=12,MaxConditions=8,MaxPlaces=16,MaxPicks=12,MaxSteps=48;
        public static readonly string[] Vehicles={"coupe","roadster","sedan","hatchback","suv","pickup","van","taxi","police","ambulance","fire_engine","bus","bicycle","motorcycle","scooter"};
        public static readonly string[] Skies={"fair","overcast","rain","fog"};
        const uint Cars=(1u<<12)-1-(1u<<11);
        public readonly List<Place> Places=new List<Place>();public readonly List<Way> Ways=new List<Way>();public readonly List<Person> People=new List<Person>();public Activity[] Activities;
        readonly Dictionary<string,int> placeAt=new Dictionary<string,int>(),wayAt=new Dictionary<string,int>(),personAt=new Dictionary<string,int>(),activityAt=new Dictionary<string,int>();
        public string HurtText="",WreckText="",TimerText="";
        public int Find(string id)=>activityAt.TryGetValue(id,out int i)?i:-1;
        public int FindPlace(string id)=>placeAt.TryGetValue(id,out int i)?i:-1;
        public static int Vehicle(string name)=>Array.IndexOf(Vehicles,name);

        /// <summary>places, ways and cast are the three shared files; activities are the files in data/activities, in any order (each has a "rank").</summary>
        public static Book Load(string places,string ways,string cast,IList<string> activities,IList<string> names=null){
            var b=new Book();
            foreach(var kv in Object(Json.Read(places,"places.json"),"places.json").Map){
                var j=kv.Value;var p=new Place{Id=kv.Key,Label=Text(j,"label","places.json"),Kind=Text(j,"kind","places.json"),X=Num(j,"x","places.json"),Y=Num(j,"y","places.json"),Heading=Num(j,"heading","places.json")};
                p.StandX=p.X;p.StandY=p.Y;var at=j["at"];if(at!=null){p.StandX=(float)at.List[0].Number;p.StandY=(float)at.List[1].Number;p.Room=Num(j,"room","places.json");}
                b.placeAt[kv.Key]=b.Places.Count;b.Places.Add(p);
            }
            foreach(var kv in Object(Json.Read(ways,"ways.json"),"ways.json").Map){
                var l=kv.Value.List;if(l==null||l.Count<4||l.Count%2!=0)throw new BookError("ways.json "+kv.Key+": needs pairs of numbers");
                var w=new Way{Id=kv.Key,Points=new float[l.Count]};for(int i=0;i<l.Count;i++)w.Points[i]=(float)l[i].Number;b.wayAt[kv.Key]=b.Ways.Count;b.Ways.Add(w);
            }
            var c=Object(Json.Read(cast,"cast.json"),"cast.json");
            foreach(var kv in Object(c["people"],"cast.json people").Map){b.personAt[kv.Key]=b.People.Count;b.People.Add(new Person{Id=kv.Key,Name=Text(kv.Value,"name","cast.json"),Look=Text(kv.Value,"look","cast.json"),About=Text(kv.Value,"about","cast.json")});}
            b.HurtText=Text(c,"hurt","cast.json");b.WreckText=Text(c,"wreck","cast.json");b.TimerText=Text(c,"timer","cast.json");
            var raw=new List<(float rank,Json j,string file)>();
            for(int i=0;i<activities.Count;i++){string file=names!=null?names[i]:"activity "+i;var j=Object(Json.Read(activities[i],file),file);raw.Add((Num(j,"rank",file),j,file));}
            raw.Sort((x,y)=>x.rank!=y.rank?x.rank.CompareTo(y.rank):string.CompareOrdinal(x.file,y.file));
            for(int i=0;i<raw.Count;i++){string id=Text(raw[i].j,"id",raw[i].file);if(b.activityAt.ContainsKey(id))throw new BookError(raw[i].file+": a second activity called \""+id+"\"");b.activityAt[id]=i;}
            b.Activities=new Activity[raw.Count];
            for(int i=0;i<raw.Count;i++)b.Activities[i]=new Reader(b,raw[i].j,raw[i].file).Activity(i);
            return b;
        }
        static Json Object(Json j,string where){if(j==null||j.Map==null)throw new BookError(where+": expected { }");return j;}
        static string Text(Json j,string key,string where){var v=j[key];if(v==null||v.Text==null)throw new BookError(where+" line "+j.Line+": \""+key+"\" is missing or not a text");return v.Text;}
        static float Num(Json j,string key,string where){var v=j[key];if(v==null||!v.IsNumber)throw new BookError(where+" line "+j.Line+": \""+key+"\" is missing or not a number");return (float)v.Number;}

        sealed class Reader {
            readonly Book book;readonly Json root;readonly string file;readonly List<string> texts=new List<string>();readonly Activity A=new Activity();
            readonly Dictionary<string,int> actorAt=new Dictionary<string,int>(),pickAt=new Dictionary<string,int>();string where;
            public Reader(Book b,Json j,string f){book=b;root=j;file=f;where=f;}
            BookError Bad(Json j,string what)=>new BookError(where+(j!=null?" line "+j.Line:"")+": "+what);
            void Known(Json j,string names){if(j==null||j.Map==null)throw Bad(j,"expected { }");foreach(var k in j.Map.Keys)if((" "+names+" ").IndexOf(" "+k+" ",StringComparison.Ordinal)<0)throw Bad(j,"unknown field \""+k+"\"");}
            int Words(string s){if(string.IsNullOrEmpty(s))throw new BookError(where+": a text is missing");int i=texts.IndexOf(s);if(i<0){i=texts.Count;texts.Add(s);}return i;}
            int Words(Json j,string key,bool must){var v=j[key];if(v==null){if(must)throw Bad(j,"\""+key+"\" is missing");return -1;}if(string.IsNullOrEmpty(v.Text))throw Bad(v,"\""+key+"\" is not a text");return Words(v.Text);}
            string Name(Json j,string key){var v=j[key];if(v==null)return null;if(string.IsNullOrEmpty(v.Text))throw Bad(v,"\""+key+"\" is not a text");return v.Text;}
            float F(Json j,string key,float otherwise){var v=j[key];if(v==null)return otherwise;if(!v.IsNumber)throw Bad(v,"\""+key+"\" is not a number");return (float)v.Number;}
            bool B(Json j,string key){var v=j[key];if(v==null)return false;if(!v.IsTruth)throw Bad(v,"\""+key+"\" is not true or false");return v.Truth;}
            List<Json> L(Json j,string key){var v=j[key];if(v==null)return new List<Json>();if(v.List==null)throw Bad(v,"\""+key+"\" is not a list");return v.List;}
            int Place(Json at,string name){
                if(name.StartsWith("@",StringComparison.Ordinal)){            // @door.2: the second place drawn by the pick "door"; stored as a negative number
                    int dot=name.IndexOf('.');string id=dot<0?name.Substring(1):name.Substring(1,dot-1);int n=1;
                    if(!pickAt.TryGetValue(id,out int p)||dot>=0&&!int.TryParse(name.Substring(dot+1),out n)||n<1||n>A.Picks[p].Count)throw Bad(at,"unknown pick \""+name+"\"");
                    return -1-(A.Picks[p].First+n-1);
                }
                int i=book.FindPlace(name);if(i<0)throw Bad(at,"unknown place \""+name+"\"");return i;
            }
            int Actor(Json at,string name){if(!actorAt.TryGetValue(name,out int i))throw Bad(at,"unknown actor \""+name+"\"");return i;}
            int Person(Json at,string name){if(name==null||!book.personAt.TryGetValue(name,out int i))throw Bad(at,"unknown person \""+name+"\"");return i;}
            int After(Json at,string id){int i=book.Find(id??"");if(i<0)throw Bad(at,"unknown activity \""+id+"\"");return i;}
            int Sky(Json at,string name){int i=name==null?-1:Array.IndexOf(Skies,name);if(i<0)throw Bad(at,"unknown weather \""+name+"\"");return i;}
            Line[] Lines(List<Json> l){if(l==null)throw new BookError(where+": expected a list of lines");
                var o=new Line[l.Count];
                for(int i=0;i<o.Length;i++){                                                   // ["marnie", "words"], or with the earliest second as third, or an activity that must have been done as fourth
                    var j=l[i].List;if(j==null||j.Count<2||j.Count>4||j[0].Text==null||string.IsNullOrEmpty(j[1].Text))throw Bad(l[i],"a line is [who, words] or [who, words, seconds]");
                    o[i]=new Line{Who=Person(l[i],j[0].Text),Text=Words(j[1].Text)};
                    if(j.Count>2&&j[2].IsNumber)o[i].After=(float)j[2].Number;if(j.Count>3)o[i].OnlyAfter=After(l[i],j[3].Text);
                    if(i>0&&o[i].After>=0&&o[i].After<o[i-1].After)throw Bad(l[i],"lines must be in order of their seconds");
                    if(i>0&&o[i].After<0&&o[i-1].After>=0)throw Bad(l[i],"lines without seconds come first");
                }
                return o;
            }
            Condition Cond(Json j,bool fail,bool always=false){
                if(j.Map==null)throw Bad(j,"a condition is { }");
                string kind=Name(j,"is");Is what;
                if(kind==null||!Enum.TryParse(kind.Length>0?char.ToUpperInvariant(kind[0])+kind.Substring(1):kind,out what)||char.IsUpper(kind[0])||char.IsDigit(kind[0]))throw Bad(j,"unknown condition \""+kind+"\"");
                var c=new Condition{Is=what,Not=B(j,"not"),Hold=F(j,"hold",0)};if(c.Hold<0)throw Bad(j,"hold is below 0");
                const string all="is not hold text warn since ";if(!always&&j["since"]!=null)throw Bad(j,"only conditions in \"always\" have \"since\"");
                void Where(float r){string p=Name(j,"place");if(p==null)throw Bad(j,"\"place\" is missing");c.Place=Place(j,p);c.Radius=F(j,"radius",r);if(!(c.Radius>0))throw Bad(j,"radius must be above 0");}
                void Who(){string a=Name(j,"actor");if(a==null)throw Bad(j,"\"actor\" is missing");c.Actor=Actor(j,a);}
                void Range(float scale){c.Min=j["min"]!=null?F(j,"min",0)*scale:float.NegativeInfinity;c.Max=j["max"]!=null?F(j,"max",0)*scale:float.PositiveInfinity;if(j["min"]==null&&j["max"]==null)throw Bad(j,"needs \"min\" or \"max\"");if(c.Min>c.Max)throw Bad(j,"min is above max");}
                switch(what){
                    case Is.At:Known(j,all+"place radius stop");Where(7);c.Stop=B(j,"stop");break;
                    case Is.Away:Known(j,all+"place radius");Where(60);break;
                    case Is.Time:Known(j,all+"seconds total");c.Min=F(j,"seconds",-1);c.Total=B(j,"total");if(c.Min<=0)throw Bad(j,"\"seconds\" must be above 0");break;
                    case Is.Speed:Known(j,all+"min max");Range(.44704f);break;                      // written in miles an hour, kept in metres a second
                    case Is.Lean:Known(j,all+"min max");Range(1);break;
                    case Is.In:Known(j,all+"actor");Who();if(A.Actors[c.Actor].Is!=Stuff.Vehicle)throw Bad(j,"\"in\" needs a vehicle");break;
                    case Is.Drive:
                        Known(j,all+"types");foreach(var t in L(j,"types")){if(t.Text=="car"){c.Types|=Cars;continue;}int v=Vehicle(t.Text);if(v<0)throw Bad(t,"unknown vehicle \""+t.Text+"\"");c.Types|=1u<<v;}
                        if(c.Types==0)throw Bad(j,"\"types\" is empty");break;
                    case Is.Foot:case Is.Heard:Known(j,all);break;
                    case Is.Near:Known(j,all+"actor min max");Who();Range(1);break;
                    case Is.Arrived:case Is.Aboard:case Is.Talk:Known(j,all+"actor");Who();if(what==Is.Talk&&A.Actors[c.Actor].Is!=Stuff.Person)throw Bad(j,"only people can be talked to");break;
                    case Is.Photo:Known(j,all+"place actor range hint");c.Hint=F(j,"hint",-1);
                        if(j["actor"]!=null){Who();c.Radius=F(j,"range",40);}else{string p=Name(j,"place");if(p==null)throw Bad(j,"a photo needs a \"place\" or an \"actor\"");c.Place=Place(j,p);Sight(j,c.Place);}break;
                    case Is.Cargo:Known(j,all+"below above");if(A.Cargo==null)throw Bad(j,"this activity has no cargo");c.Max=F(j,"below",float.PositiveInfinity);c.Min=F(j,"above",float.NegativeInfinity);if(j["below"]==null==(j["above"]==null))throw Bad(j,"needs \"below\" or \"above\"");break;
                    case Is.Hits:Known(j,all+"count");c.Count=(int)F(j,"count",0);if(c.Count<1)throw Bad(j,"\"count\" must be 1 or more");break;
                    case Is.Weather:Known(j,all+"any");foreach(var s in L(j,"any"))c.Weather|=1<<Sky(s,s.Text);if(c.Weather==0)throw Bad(j,"\"any\" is empty");break;
                    case Is.Hour:Known(j,all+"from to");c.Min=F(j,"from",-1);c.Max=F(j,"to",-1);if(c.Min<0||c.Max<0||c.Min>24||c.Max>24)throw Bad(j,"needs \"from\" and \"to\", 0 to 24");break;
                    case Is.Answer:
                        Known(j,all+"options right");var o=L(j,"options");c.Options=new int[o.Count];for(int i=0;i<o.Count;i++)c.Options[i]=Words(o[i].Text);
                        c.Right=(int)F(j,"right",0)-1;if(o.Count<2||o.Count>4||c.Right>=o.Count)throw Bad(j,"2 to 4 options, and \"right\" is one of them, or left out if all are");break;
                    case Is.Collect:case Is.Search:
                        Known(j,all+"places radius stop order keep photo count right hint");var ps=L(j,"places");if(ps.Count<1||ps.Count>MaxPlaces)throw Bad(j,"1 to "+MaxPlaces+" places");
                        c.Places=new int[ps.Count];c.Radius=F(j,"radius",7);c.Stop=B(j,"stop");c.Ordered=B(j,"order");c.Keep=B(j,"keep");c.Photo=B(j,"photo");c.Hint=F(j,"hint",-1);
                        for(int i=0;i<ps.Count;i++){c.Places[i]=Place(ps[i],ps[i].Text??"");if(c.Photo)Sight(ps[i],c.Places[i]);}
                        c.Count=(int)F(j,"count",ps.Count);if(c.Count<1||c.Count>ps.Count)throw Bad(j,"\"count\" is outside the list");
                        if(what==Is.Search){string r=Name(j,"right");if(r==null)throw Bad(j,"\"right\" is missing");c.Place=Place(j,r);if(c.Photo||c.Ordered)throw Bad(j,"a search has no photo and no order");}else if(j["right"]!=null)throw Bad(j,"only a search has \"right\"");
                        break;
                }
                if(fail){c.Text=Words(j,"text",true);c.Warn=Words(j,"warn",false);if(c.OneShot)throw Bad(j,"\""+kind+"\" cannot be a way to fail");if(c.Warn>=0&&c.Hold<=0)throw Bad(j,"a warning needs \"hold\"");}
                else if(j["text"]!=null||j["warn"]!=null)throw Bad(j,"only ways to fail have \"text\" and \"warn\"");
                if(c.OneShot&&(c.Not||c.Hold>0&&what!=Is.Collect&&what!=Is.Search))throw Bad(j,"\""+kind+"\" has no \"not\" or \"hold\"");
                return c;
            }
            void Sight(Json j,int place){if(place>=0&&book.Places[place].Kind!="sight")throw Bad(j,"\""+book.Places[place].Id+"\" is not a sight");}
            Condition[] Conds(Json j,string key,bool fail,bool always=false){var l=L(j,key);if(l.Count>MaxConditions)throw Bad(j,"at most "+MaxConditions+" conditions");var o=new Condition[l.Count];for(int i=0;i<o.Length;i++)o[i]=Cond(l[i],fail,always);return o;}
            Command Command(Json at,string actor,string words){                                 // "gone", "stand:place", "ride", "follow", "walk:way", "walk:@place", "drive:place", "drive:place:0.8"
                var part=words.Split(':');var c=new Command{Actor=Actor(at,actor),Place=int.MinValue,Way=-1,Pace=1};var def=A.Actors[c.Actor];
                switch(part[0]){
                    case "gone":c.Order=Order.Gone;break;case "ride":c.Order=Order.Ride;break;case "follow":c.Order=Order.Follow;break;
                    case "stand":c.Order=Order.Stand;if(part.Length>1)c.Place=Place(at,part[1]);break;
                    case "walk":c.Order=Order.Walk;if(part.Length<2)throw Bad(at,"walk where?");if(book.wayAt.TryGetValue(part[1],out int w))c.Way=w;else c.Place=Place(at,part[1]);break;
                    case "drive":c.Order=Order.Drive;if(part.Length<2)throw Bad(at,"drive where?");c.Place=Place(at,part[1]);
                        if(part.Length>2&&(!float.TryParse(part[2],System.Globalization.NumberStyles.Float,System.Globalization.CultureInfo.InvariantCulture,out c.Pace)||c.Pace<.3f||c.Pace>1.5f))throw Bad(at,"pace is .3 to 1.5");break;
                    default:throw Bad(at,"unknown order \""+words+"\"");
                }
                if((c.Order==Order.Walk||c.Order==Order.Ride)&&def.Is!=Stuff.Person||c.Order==Order.Drive&&(def.Is!=Stuff.Vehicle||def.Who<0)||c.Order==Order.Follow&&(def.Is==Stuff.Thing||def.Is==Stuff.Vehicle&&def.Who<0))throw Bad(at,"\""+actor+"\" cannot "+part[0]);
                return c;
            }
            public Activity Activity(int index){
                Known(root,"id rank title kind blurb giver offer hours hour weather needs actors cargo pick steps always barks bonus cash tip unlock again ending hurt wreck timer notes day");
                A.Id=Name(root,"id");A.Index=index;A.Title=Words(root,"title",true);A.Blurb=Words(root,"blurb",true);A.Kind=Name(root,"kind")??"";
                if(A.Kind!="favour"&&A.Kind!="job"&&A.Kind!="race"&&A.Kind!="mission")throw Bad(root,"\"kind\" is favour, job, race or mission");
                A.Giver=Person(root,Name(root,"giver")??"");A.TimerText=Words(root,"timer",false);A.HurtText=Words(root,"hurt",false);A.WreckText=Words(root,"wreck",false);
                if(A.TimerText<0)A.TimerText=Words(book.TimerText);if(A.HurtText<0)A.HurtText=Words(book.HurtText);if(A.WreckText<0)A.WreckText=Words(book.WreckText);
                A.Again=F(root,"again",-1);A.DayPace=F(root,"day",.25f);if(!(A.DayPace>=0&&A.DayPace<=1))throw Bad(root,"\"day\" is 0 to 1");A.StartHour=F(root,"hour",-1);if(root["weather"]!=null)A.StartWeather=Sky(root,Name(root,"weather"));
                var h=L(root,"hours");if(h.Count!=0){if(h.Count!=2||!h[0].IsNumber||!h[1].IsNumber)throw Bad(root,"\"hours\" is [from, to]");A.From=(float)h[0].Number;A.To=(float)h[1].Number;if(A.StartHour<0||!Engine.HourIn(A.StartHour,A.From,A.To))throw Bad(root,"with \"hours\" there must be an \"hour\" inside them to start at");}
                else if(A.StartHour>=0)throw Bad(root,"\"hour\" needs \"hours\"");
                var needs=L(root,"needs");A.Needs=new string[needs.Count];for(int i=0;i<needs.Count;i++)A.Needs[i]=needs[i].Text;
                // places drawn at the start
                var picks=new List<Pick>();
                if(root["pick"]!=null)foreach(var kv in Object(root["pick"],where+" pick").Map){
                    var from=L(kv.Value,"from");var p=new Pick{Id=kv.Key,Count=(int)F(kv.Value,"count",1),First=A.PickCount,From=new int[from.Count]};Known(kv.Value,"from count");
                    for(int i=0;i<from.Count;i++){p.From[i]=book.FindPlace(from[i].Text??"");if(p.From[i]<0)throw Bad(from[i],"unknown place \""+from[i].Text+"\"");if(Array.IndexOf(p.From,p.From[i])!=i)throw Bad(from[i],"twice in the list");}
                    if(p.Count<1||p.Count>p.From.Length)throw Bad(kv.Value,"cannot draw "+p.Count+" of "+p.From.Length);
                    A.PickCount+=p.Count;pickAt[kv.Key]=picks.Count;picks.Add(p);
                }
                A.Picks=picks.ToArray();if(A.PickCount>MaxPicks)throw Bad(root,"at most "+MaxPicks+" drawn places");
                var offer=Object(root["offer"],where+" offer");Known(offer,"by at message yes no after count weather");
                A.By=Name(offer,"by");if(A.By!="phone"&&A.By!="person")throw Bad(offer,"\"by\" is phone or person");
                if(A.By=="person"){A.OfferPlace=Place(offer,Name(offer,"at")??"");if(A.OfferPlace<0)throw Bad(offer,"the giver needs a fixed place");}
                A.Message=Words(offer,"message",true);A.Yes=Words(offer,"yes",true);A.No=Words(offer,"no",true);A.AfterCount=(int)F(offer,"count",0);
                var after=L(offer,"after");A.After=new int[after.Count];for(int i=0;i<after.Count;i++){A.After[i]=After(after[i],after[i].Text??"");if(A.After[i]==index)throw Bad(after[i],"an activity cannot wait for itself");}
                if(offer["weather"]!=null){A.OfferWeather=0;foreach(var s in L(offer,"weather"))A.OfferWeather|=1<<Sky(s,s.Text);}
                // actors
                var actors=L(root,"actors");if(actors.Count>MaxActors)throw Bad(root,"at most "+MaxActors+" actors");A.Actors=new ActorDef[actors.Count];
                for(int i=0;i<actors.Count;i++){
                    var j=actors[i];Known(j,"id person vehicle thing driver at gone after");var d=new ActorDef{Id=Name(j,"id")};if(d.Id==null||actorAt.ContainsKey(d.Id))throw Bad(j,"an actor needs its own \"id\"");
                    if(j["person"]!=null){d.Is=Stuff.Person;d.Who=Person(j,Name(j,"person"));d.Model=book.People[d.Who].Look;}
                    else if(j["vehicle"]!=null){d.Is=Stuff.Vehicle;d.Model=Name(j,"vehicle");if(Vehicle(d.Model)<0)throw Bad(j,"unknown vehicle \""+d.Model+"\"");if(j["driver"]!=null)d.Who=Person(j,Name(j,"driver"));}
                    else if(j["thing"]!=null){d.Is=Stuff.Thing;d.Model=Name(j,"thing");}else throw Bad(j,"an actor is a person, a vehicle or a thing");
                    if(B(j,"gone"))d.First=Order.Gone;string at=Name(j,"at");if(at!=null)d.Place=Place(j,at);else if(d.First!=Order.Gone)throw Bad(j,"\"at\" is missing");else d.Place=int.MinValue;
                    if(j["after"]!=null)d.OnlyAfter=After(j,Name(j,"after"));actorAt[d.Id]=i;A.Actors[i]=d;
                }
                if(root["cargo"]!=null){
                    var j=root["cargo"];Known(j,"id name bump lean cooling");A.Cargo=new CargoDef{Id=Name(j,"id"),Name=Words(j,"name",true),Cooling=F(j,"cooling",0)};var bump=L(j,"bump");var lean=L(j,"lean");
                    if(A.Cargo.Id==null||bump.Count!=2||lean.Count!=2)throw Bad(j,"cargo needs id, bump [from, cost] and lean [from, cost]");
                    A.Cargo.BumpFrom=(float)bump[0].Number;A.Cargo.BumpCost=(float)bump[1].Number;A.Cargo.LeanFrom=(float)lean[0].Number;A.Cargo.LeanCost=(float)lean[1].Number;
                }
                A.Always=Conds(root,"always",true,true);
                A.Barks=new Line[6][];for(int i=0;i<6;i++)A.Barks[i]=new Line[0];
                if(root["barks"]!=null)foreach(var kv in Object(root["barks"],where+" barks").Map){int i=Array.IndexOf(new[]{"hit","lean","late","again","wrong","found"},kv.Key);if(i<0)throw Bad(kv.Value,"unknown bark \""+kv.Key+"\"");A.Barks[i]=Lines(kv.Value.List);foreach(var l in A.Barks[i])if(l.After>=0)throw Bad(kv.Value,"barks have no seconds");}
                var steps=L(root,"steps");if(steps.Count<2||steps.Count>MaxSteps)throw Bad(root,"2 to "+MaxSteps+" steps");A.Steps=new Step[steps.Count];
                bool timer=false,loaded=false,moving=false;var seen=new HashSet<string>();
                for(int i=0;i<steps.Count;i++){
                    var j=steps[i];where=file+" step "+(i+1)+" ("+Name(j,"id")+")";Known(j,"id goal need fail say set cargo timer weather checkpoint");
                    var s=new Step{Id=Name(j,"id"),Goal=Words(j,"goal",true),Checkpoint=i==0||B(j,"checkpoint"),Need=Conds(j,"need",false),Fail=Conds(j,"fail",true),Lines=Lines(L(j,"say")),Timer=F(j,"timer",-1)};
                    if(s.Id==null||!seen.Add(s.Id))throw Bad(j,"a step needs its own \"id\"");if(s.Id.IndexOf(' ')>=0)throw Bad(j,"no blanks in a step's id");
                    if(s.Need.Length==0)throw Bad(j,"nothing to do in this step");
                    if(j["weather"]!=null)s.Weather=Sky(j,Name(j,"weather"));
                    string load=Name(j,"cargo");if(load!=null){if(A.Cargo==null||load!="load"&&load!="unload")throw Bad(j,"\"cargo\" is load or unload, and the activity needs a cargo");s.Cargo=load=="load"?1:-1;loaded=s.Cargo>0;}
                    var cmds=new List<Command>();if(j["set"]!=null)foreach(var kv in Object(j["set"],where+" set").Map)cmds.Add(Command(j,kv.Key,kv.Value.Text??""));s.Commands=cmds.ToArray();
                    // what a checkpoint must not cut in two
                    int collects=0;bool keep=false;foreach(var c in s.Need)if(c.Is==Is.Collect||c.Is==Is.Search){collects++;keep|=c.Keep;}if(collects>1)throw Bad(j,"one collect or search per step");
                    if(s.Checkpoint&&timer&&s.Timer<0)throw Bad(j,"a checkpoint while the timer runs must set the timer again, or a retry could start with one second left");
                    if(s.Timer>0)timer=true;else if(s.Timer==0)timer=false;if(keep&&timer)throw Bad(j,"\"keep\" makes a checkpoint: not while a timer runs");
                    if(s.Checkpoint&&moving)foreach(int a in walking)if(!cmds.Exists(c=>c.Actor==a))throw Bad(j,"a checkpoint while \""+A.Actors[a].Id+"\" is under way: give it a new order here");
                    foreach(var c in cmds){walking.Remove(c.Actor);if(c.Order==Order.Walk&&c.Way>=0||c.Order==Order.Drive)walking.Add(c.Actor);}
                    foreach(var c in s.Need)if(c.Is==Is.Arrived)walking.Remove(c.Actor);moving=walking.Count>0;
                    foreach(var c in s.Need)if(c.Is==Is.Cargo&&!loaded)throw Bad(j,"no cargo is loaded here");foreach(var c in s.Fail)if(c.Is==Is.Cargo&&!loaded)throw Bad(j,"no cargo is loaded here");
                    A.Steps[i]=s;
                }
                where=file;
                foreach(var c in A.Always)if(c.Is==Is.Time&&!c.Total)throw Bad(root,"a time in \"always\" needs \"total\"");
                for(int i=0;i<A.Always.Length;i++){var j=L(root,"always")[i];string since=Name(j,"since");if(since!=null&&(A.Always[i].Since=Array.FindIndex(A.Steps,s=>s.Id==since))<0)throw Bad(j,"unknown step \""+since+"\"");}
                var bonus=L(root,"bonus");if(bonus.Count!=2)throw Bad(root,"exactly two \"bonus\" goals: they are the second and third star");A.Bonus=new Bonus[2];
                for(int i=0;i<2;i++){var j=bonus[i];Known(j,"text seconds cargo hits fails");A.Bonus[i]=new Bonus{Text=Words(j,"text",true),Seconds=F(j,"seconds",-1),Cargo=F(j,"cargo",-1),Hits=(int)F(j,"hits",-1),Fails=(int)F(j,"fails",-1)};if(j.Map.Count!=2)throw Bad(j,"a bonus has a text and one measure");if(A.Bonus[i].Cargo>=0&&A.Cargo==null)throw Bad(j,"this activity has no cargo");}
                A.Cash=(int)F(root,"cash",0);A.Tip=(int)F(root,"tip",0);if(A.Cash<0||A.Tip<0||A.Tip>0&&A.Cargo==null)throw Bad(root,"\"tip\" is paid by the state of the cargo, so it needs one");
                var unlock=L(root,"unlock");A.Unlock=new string[unlock.Count];for(int i=0;i<unlock.Count;i++){A.Unlock[i]=unlock[i].Text;if(string.IsNullOrEmpty(A.Unlock[i])||A.Unlock[i].IndexOf(' ')>=0)throw Bad(unlock[i],"an unlock is one word");}
                A.Ending=Lines(L(root,"ending"));foreach(var l in A.Ending)if(l.After>=0)throw Bad(root,"the ending has no seconds");
                A.Texts=texts.ToArray();
                foreach(var t in A.Texts)for(int i=t.IndexOf('{');i>=0;i=t.IndexOf('{',i+1)){int e=t.IndexOf('}',i);if(e<0)throw Bad(root,"a { without } in \""+t+"\"");Place(root,"@"+t.Substring(i+1,e-i-1));}
                return A;
            }
            readonly HashSet<int> walking=new HashSet<int>();
        }
    }
}
