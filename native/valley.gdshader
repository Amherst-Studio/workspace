shader_type sky;
uniform vec3 solar = vec3(-.68,.24,-.69);
uniform float daylight = 0.0;
float hash(vec2 v) {
    vec3 q = fract(vec3(v.xyx) * .1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
float noise(vec2 v){
    vec2 a=floor(v),b=fract(v);
    b=b*b*(3.0-2.0*b);
    return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.0),b.x),b.y);
}
void sky(){
    vec3 d=EYEDIR;
    float y=max(0.,d.y);
    float light=max(0.,dot(d,normalize(solar)));
    vec3 high=mix(vec3(.08,.24,.54),vec3(.035,.25,.65),daylight);
    vec3 low=mix(vec3(1.37,.49,.25),vec3(.66,.87,1.),daylight);
    vec3 c=mix(low,high,smoothstep(.05,.65,y));
    vec2 p=d.xz/(y+.02)*vec2(1.5,3.);
    float f=noise(p)*.55+noise(p*2.3)*.28+noise(p*5.)*.12+noise(p*11.)*.05;
    c=mix(c,mix(vec3(1.62,.86,.58),vec3(1.4),daylight),smoothstep(.48,.72,f)*smoothstep(.01,.22,y)*.84);
    c+=vec3(1.,.73,.43)*(.45*pow(light,6.)+1.5*pow(light,52.)+4.*pow(light,330.)+20.*smoothstep(.99865,.99895,light));
    for(int i=0;i<4;i++){
        float n=float(i);
        float ridge=noise(d.xz*6.+n)*.085+noise(d.xz*27.+n)*.018+noise(d.xz*160.+n)*.007+.052-n*.027;
        if(d.y<ridge)c=mix(vec3(.45,.26,.31),vec3(.135,.159,.195),n/3.)+daylight*.13;
    }
    COLOR=c;
}
