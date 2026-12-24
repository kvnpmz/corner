int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id>=40 && id<=59 && cabin==0)return coupePaint(id,c,n,v);
    float keyLight=max(0.,dot(n,normalize(vec3(-.79,.48,.5))));
    float rim=pow(1.-abs(dot(n,v)),3.);
    if(id==28&&artist==1)c*=vec3(.56,.69,.79);
    if(id==17){
        vec2 chart=(uv-vec2(.5,.32))/vec2(.90,.488)+.5;
        vec3 clothDye=mapAt(tex,clamp(chart,.002,.998));
        float cotton=mapAt(cloth,col.xy).r;
        clothDye=mix(clothDye,mapAt(tex,vec2(.03,.04)),smoothstep(17.04,17.22,tag));
        c=clothDye*(.54+.46*cotton)*(.33+.72*col.z);
        c*=vec3(.78,.78,.86)+vec3(.41,.33,.18)*keyLight;
        c+=rim*vec3(.083,.091,.123);
        return -1;
    }
    if(id>=10 && id<30){
        int surface=seated(id,c,n,v,loc);
        if(artist==2 && id==11)c*=vec3(1.87,1.82,1.74);
        return surface;
    }
    if(id==-11 || id==-13){
        float wash=smoothstep(-.25,.53,sin(3.3*pos.x-1.64*pos.y+.9));
        c*=mix(vec3(.46,.45,.56),vec3(.99,.86,.69),wash)*(.95+.11*n.y);
        return -1;
    }
    if(id==-12){
        c=c*(.61+.53*keyLight)+rim*.21;
        c+=vec3(.57,.4,.18)*pow(max(0.,dot(n,normalize(v+vec3(-.62,.71,.1)))),11.);
        return -1;
    }
    if(id==-15){c*=.74+.46*keyLight;return -1;}
    return 5;
}
