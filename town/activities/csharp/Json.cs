// A small reader for the activity files: objects, arrays, strings, numbers, true, false, null. Used once at load; it allocates.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
namespace Amherst.Activities {
    public sealed class BookError:Exception{public BookError(string message):base(message){}}
    public sealed class Json {
        public Dictionary<string,Json> Map;public List<Json> List;public string Text;public double Number;public bool Truth;public int Line;
        public bool IsNumber,IsTruth;
        public Json this[string key]=>Map!=null&&Map.TryGetValue(key,out var v)?v:null;
        public static Json Read(string source,string file){
            int at=0,line=1;
            BookError Bad(string what)=>new BookError(file+" line "+line+": "+what);
            void Space(){while(at<source.Length&&(source[at]<=' '||source[at]=='\uFEFF')){if(source[at]=='\n')line++;at++;}}
            string Quoted(){
                var b=new StringBuilder();at++;
                while(true){
                    if(at>=source.Length||source[at]=='\n')throw Bad("text without a closing quote");
                    char c=source[at++];if(c=='"')return b.ToString();
                    if(c!='\\'){b.Append(c);continue;}
                    if(at>=source.Length)throw Bad("text without a closing quote");
                    c=source[at++];
                    switch(c){
                        case 'n':b.Append('\n');break;case 't':b.Append('\t');break;case 'r':b.Append('\r');break;
                        case '"':case '\\':case '/':b.Append(c);break;
                        case 'u':
                            if(at+4>source.Length||!int.TryParse(source.Substring(at,4),NumberStyles.HexNumber,CultureInfo.InvariantCulture,out int code))throw Bad("a \\u needs four digits");
                            b.Append((char)code);at+=4;break;
                        default:throw Bad("unknown escape \\"+c);
                    }
                }
            }
            Json Value(int depth){
                if(depth>40)throw Bad("nested too deeply");
                Space();if(at>=source.Length)throw Bad("ends too early");
                var v=new Json{Line=line};char c=source[at];
                if(c=='{'){
                    v.Map=new Dictionary<string,Json>();at++;Space();
                    if(at<source.Length&&source[at]=='}'){at++;return v;}
                    while(true){
                        Space();if(at>=source.Length||source[at]!='"')throw Bad("expected a name in quotes");
                        string key=Quoted();Space();if(at>=source.Length||source[at]!=':')throw Bad("expected : after \""+key+"\"");
                        at++;if(v.Map.ContainsKey(key))throw Bad("\""+key+"\" appears twice");
                        v.Map[key]=Value(depth+1);Space();if(at>=source.Length)throw Bad("ends too early");
                        c=source[at++];if(c=='}')return v;if(c!=',')throw Bad("expected , or }");
                    }
                }
                if(c=='['){
                    v.List=new List<Json>();at++;Space();
                    if(at<source.Length&&source[at]==']'){at++;return v;}
                    while(true){
                        v.List.Add(Value(depth+1));Space();if(at>=source.Length)throw Bad("ends too early");
                        c=source[at++];if(c==']')return v;if(c!=',')throw Bad("expected , or ]");
                    }
                }
                if(c=='"'){v.Text=Quoted();return v;}
                int from=at;while(at<source.Length&&(char.IsLetterOrDigit(source[at])||source[at]=='-'||source[at]=='+'||source[at]=='.'))at++;
                string word=source.Substring(from,at-from);
                if(word=="true"||word=="false"){v.IsTruth=true;v.Truth=word=="true";return v;}
                if(word=="null")return v;
                if(!double.TryParse(word,NumberStyles.Float,CultureInfo.InvariantCulture,out v.Number)||double.IsNaN(v.Number)||double.IsInfinity(v.Number))throw Bad("\""+word+"\" is not a value");
                v.IsNumber=true;return v;
            }
            var all=Value(0);Space();if(at<source.Length)throw Bad("something follows the end");return all;
        }
    }
}
