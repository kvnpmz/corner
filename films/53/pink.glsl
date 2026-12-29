int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    int mat=stagePaint(id,c,n,v,loc);
    if (cabin==2 && mat==1) {
        c*=artist==2?vec3(1.38,1.35,1.31):vec3(1.09,1.045,1.06);
        if(stageCool.g<.45)c*=vec3(1.04,.92,1.02);
    }
    if(cabin==2 && mat>0 && stageCool.g<.45){
        float rim=pow(1.-abs(dot(v,n)),2.)*max(.1,.77-n.z);
        c+=rim*vec3(.61,.11,.31);
    }
    if(id==30||id==31) {
        float wash=smoothstep(-.5,1.,-n.z)*max(.0,.98-.032*pos.y);
        if(stageCool.g==.4)c+=vec3(.143,.013,.051)*wash;
    }
    return mat;
}
