shader_type spatial;
render_mode cull_disabled;
uniform sampler2D tile : filter_linear_mipmap_anisotropic,repeat_disable;
varying vec3 p;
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
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
    vec3 c=texture(tile,UV).rgb;
    vec2 v=p.xz;
    float grain=noise(v*25.0)*.3+noise(v*4.)*.3+noise(v*.27)*.4;
    float fleck=hash(floor(v*50.));
    if(c.b>c.r*1.7){
        float rip=noise(v*vec2(1.,7.)+vec2(TIME*.4,TIME*.62));
        ALBEDO=mix(vec3(.017,.145,.19),vec3(.08,.32,.35),rip)+smoothstep(.74,.88,rip)*.36;
        ROUGHNESS=.19;
        NORMAL=normalize(NORMAL+vec3(.07*sin(rip*6.),.0,.14*cos(rip*8.)));
    }else{
        bool grass=c.g>c.b*1.22;
        ALBEDO=pow(c,vec3(2.2))*(.65+.55*grain+.13*fleck);
        if(grass)ALBEDO*=vec3(.73,.99,.8)*(.69+.53*noise(v*.071)+.2*noise(v*2.));
        else ALBEDO*=.84+.24*noise(v*2.);
        ROUGHNESS=grass?.97:.81;
    }
}
