using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Amherst.TownSound
{
    // Reads the four small data files at load. Objects are Dictionary, lists are List, numbers double.
    public static class Json
    {
        public static object Read(string text){int i=0;var v=Value(text,ref i);return v;}
        public static Dictionary<string,object> Map(object o)=>(Dictionary<string,object>)o;
        public static List<object> List(object o)=>(List<object>)o;
        public static float Num(Dictionary<string,object> m,string key,float other=0)=>m.TryGetValue(key,out var v)&&v is double d?(float)d:other;
        public static string Str(Dictionary<string,object> m,string key,string other="")=>m.TryGetValue(key,out var v)&&v is string s?s:other;
        public static float[] Nums(Dictionary<string,object> m,string key){
            if(!m.TryGetValue(key,out var v)||!(v is List<object> l))return null;
            var a=new float[l.Count];for(int i=0;i<a.Length;i++)a[i]=(float)(double)l[i];return a;
        }
        static void Skip(string t,ref int i){while(i<t.Length&&t[i]<=' ')i++;}
        static object Value(string t,ref int i){
            Skip(t,ref i);
            char c=t[i];
            if(c=='{'){
                var m=new Dictionary<string,object>();i++;
                for(;;){
                    Skip(t,ref i);
                    if(t[i]=='}'){i++;return m;}
                    if(t[i]==','){i++;continue;}
                    string key=Text(t,ref i);Skip(t,ref i);
                    if(t[i++]!=':')throw new FormatException("json: ':' missing at "+i);
                    m[key]=Value(t,ref i);
                }
            }
            if(c=='['){
                var l=new List<object>();i++;
                for(;;){
                    Skip(t,ref i);
                    if(t[i]==']'){i++;return l;}
                    if(t[i]==','){i++;continue;}
                    l.Add(Value(t,ref i));
                }
            }
            if(c=='"')return Text(t,ref i);
            if(c=='t'){i+=4;return true;}
            if(c=='f'){i+=5;return false;}
            if(c=='n'){i+=4;return null;}
            int from=i;
            while(i<t.Length&&"+-.eE0123456789".IndexOf(t[i])>=0)i++;
            return double.Parse(t.Substring(from,i-from),CultureInfo.InvariantCulture);
        }
        static string Text(string t,ref int i){
            var b=new StringBuilder();
            for(i++;t[i]!='"';i++){
                if(t[i]!='\\'){b.Append(t[i]);continue;}
                i++;
                if(t[i]=='u'){b.Append((char)int.Parse(t.Substring(i+1,4),NumberStyles.HexNumber));i+=4;}
                else b.Append(t[i]=='n'?'\n':t[i]=='t'?'\t':t[i]);
            }
            i++;return b.ToString();
        }
    }
}
