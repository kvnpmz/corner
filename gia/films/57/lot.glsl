int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==62){
        float k=max(0.,dot(n,stageSun));
        c*=stageCool*1.06+stageWarm*k*1.06;
        c+=vec3(.27,.24,.19)*pow(max(0.,dot(reflect(-v,n),stageSun)),16.);
        return -1;
    }
    return stagePaint(id,c,n,v,loc);
}
