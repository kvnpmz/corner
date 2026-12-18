// Finishing pass of the V4 look, on the graphics card: glow from a small bright map, edge
// falloff, a little desaturation and lift, a soft focus, a shoulder for the highlights and the
// reduction to delivery size.  look.py builds one program per STAGE from this file and supplies
// the #version line.  Rows run bottom first here; every step is symmetric about that except
// the edge falloff, which counts its rows from the top.
uniform sampler2D src;
uniform ivec2 full;                      // size of the lit frame
const ivec2 CELLS=ivec2(144,256);        // the glow and falloff grid
int mirror(int i,int n){return i<0?-i:(i>=n?2*n-2-i:i);}

#if STAGE==0
// Bright map: what exceeds .71, averaged over the area of each grid cell.
out vec4 rgba;
void main(){
    ivec2 d=ivec2(gl_FragCoord.xy);
    ivec2 lo=d*full,hi=lo+full;
    ivec2 a=lo/CELLS,b=(hi+CELLS-1)/CELLS;
    vec3 sum=vec3(0.);
    for(int y=a.y;y<b.y;y++){
        vec3 row=vec3(0.);
        for(int x=a.x;x<b.x;x++){
            float wx=float(min((x+1)*CELLS.x,hi.x)-max(x*CELLS.x,lo.x));
            row+=wx*max(texelFetch(src,ivec2(x,y),0).rgb-.71,0.);
        }
        sum+=float(min((y+1)*CELLS.y,hi.y)-max(y*CELLS.y,lo.y))*row;
    }
    rgba=vec4(sum/(float(full.x)*float(full.y)),1.);
}
#endif

#if STAGE==1
// Glow, across: a narrow and a wide Gaussian in one go.  Kernels are halves, centre first.
uniform float narrow[64],wide[64];
uniform ivec2 reach;
layout(location=0)out vec4 tight;
layout(location=1)out vec4 broad;
void main(){
    ivec2 d=ivec2(gl_FragCoord.xy);
    vec3 here=texelFetch(src,d,0).rgb;
    vec3 a=narrow[0]*here,b=wide[0]*here;
    for(int k=1;k<=reach.y;k++){
        vec3 pair=texelFetch(src,ivec2(mirror(d.x-k,CELLS.x),d.y),0).rgb
                 +texelFetch(src,ivec2(mirror(d.x+k,CELLS.x),d.y),0).rgb;
        if(k<=reach.x)a+=narrow[k]*pair;
        b+=wide[k]*pair;
    }
    tight=vec4(a,1.);
    broad=vec4(b,1.);
}
#endif

#if STAGE==2
// Glow, down, and the mix of the two.
uniform sampler2D other;
uniform float narrow[64],wide[64];
uniform ivec2 reach;
out vec4 rgba;
void main(){
    ivec2 d=ivec2(gl_FragCoord.xy);
    vec3 a=narrow[0]*texelFetch(src,d,0).rgb,b=wide[0]*texelFetch(other,d,0).rgb;
    for(int k=1;k<=reach.y;k++){
        ivec2 up=ivec2(d.x,mirror(d.y-k,CELLS.y)),down=ivec2(d.x,mirror(d.y+k,CELLS.y));
        if(k<=reach.x)a+=narrow[k]*(texelFetch(src,up,0).rgb+texelFetch(src,down,0).rgb);
        b+=wide[k]*(texelFetch(other,up,0).rgb+texelFetch(other,down,0).rgb);
    }
    rgba=vec4(.38*a+.61*b,1.);
}
#endif

#if STAGE==5 || defined(TILE)
vec4 shoulder(vec3 a){
    a=min(a,.87)+.13*(1.-exp(-7.7*max(vec3(0.),a-.87)));
    return vec4(floor(clamp(a,0.,1.)*255.+.5)/255.,1.);
}
#endif

#if STAGE==3
// Grade: add the glow, darken toward the edges, pull a sixth of the colour out, lift.
uniform sampler2D glow;
#ifndef TILE
out vec4 rgba;
#endif
float edge(int x,int y){
    float u=float(x)/144.-.489,w=float(CELLS.y-1-y)/256.-.48;
    return 1.-.176*(u*u+w*w)*2.22;
}
vec3 graded(ivec2 p){
    // Cell centres line up with pixel centres; the position is kept exact in integers.
    ivec2 num=(2*p+1)*CELLS-full,den=2*full;
    ivec2 s=ivec2(num.x<0?-((den.x-1-num.x)/den.x):num.x/den.x,num.y<0?-((den.y-1-num.y)/den.y):num.y/den.y);
    vec2 t=vec2(num-s*den)/vec2(den);
    ivec2 a=clamp(s,ivec2(0),CELLS-1),b=clamp(s+1,ivec2(0),CELLS-1);
    vec3 g=mix(mix(texelFetch(glow,a,0).rgb,texelFetch(glow,ivec2(b.x,a.y),0).rgb,t.x),
               mix(texelFetch(glow,ivec2(a.x,b.y),0).rgb,texelFetch(glow,b,0).rgb,t.x),t.y);
    float e=mix(mix(edge(a.x,a.y),edge(b.x,a.y),t.x),mix(edge(a.x,b.y),edge(b.x,b.y),t.x),t.y);
    vec3 c=(texelFetch(src,p,0).rgb+g)*e;
    c=.836*c+.164*dot(c,vec3(.299,.587,.114));
    return c*.957+vec3(.012,.008,.015);
}
#ifdef TILE
// look.py defines ROWS (rows one workgroup writes), LOCAL (rows each invocation takes) and
// REACH (the soft-focus radius, kept as a border on every side): 30, 10 and 5 at 1080 x 1920,
// 32, 8 and 4 at 720 x 1280.
layout(local_size_x=40,local_size_y=LOCAL) in;
layout(binding=0,rgba8) writeonly uniform image2D dest;
uniform float kernel[REACH+1];
uniform int radius;
shared vec3 tile[ROWS+2*REACH][40+2*REACH];
void main(){
    int x=int(gl_LocalInvocationID.x), row=int(gl_LocalInvocationID.y);
    ivec2 origin=ivec2(gl_WorkGroupID.xy)*ivec2(40,ROWS);
    for(int y=row;y<ROWS+2*REACH;y+=LOCAL){
        int py=mirror(origin.y+y-REACH,full.y);
        tile[y][x+REACH]=graded(ivec2(origin.x+x,py));
        if(x<2*REACH){
            int i=x<REACH?x:x+40;
            tile[y][i]=graded(ivec2(mirror(origin.x+i-REACH,full.x),py));
        }
    }
    barrier();
    vec3 across[(ROWS+2*REACH)/LOCAL];
    for(int y=row;y<ROWS+2*REACH;y+=LOCAL){
        vec3 a=kernel[0]*tile[y][x+REACH];
        for(int k=1;k<=radius;k++)
            a+=kernel[k]*(tile[y][x+REACH-k]+tile[y][x+REACH+k]);
        across[y/LOCAL]=a;
    }
    barrier();
    for(int y=row;y<ROWS+2*REACH;y+=LOCAL)tile[y][x]=across[y/LOCAL];
    barrier();
    for(int y=row;y<ROWS;y+=LOCAL){
        vec3 a=kernel[0]*tile[y+REACH][x];
        for(int k=1;k<=radius;k++)
            a+=kernel[k]*(tile[y+REACH-k][x]+tile[y+REACH+k][x]);
        imageStore(dest,origin+ivec2(x,y),shoulder(a));
    }
}
#else
void main(){
    rgba=vec4(graded(ivec2(gl_FragCoord.xy)),1.);
}
#endif
#endif

#if STAGE==4
// Soft focus, across.
uniform float kernel[64];
uniform int radius;
out vec4 rgba;
void main(){
    ivec2 d=ivec2(gl_FragCoord.xy);
    vec3 a=kernel[0]*texelFetch(src,d,0).rgb;
    for(int k=1;k<=radius;k++)
        a+=kernel[k]*(texelFetch(src,ivec2(mirror(d.x-k,full.x),d.y),0).rgb
                     +texelFetch(src,ivec2(mirror(d.x+k,full.x),d.y),0).rgb);
    rgba=vec4(a,1.);
}
#endif

#if STAGE==5
// Soft focus, down, then the shoulder above .87 and eight bits.
uniform float kernel[64];
uniform int radius;
out vec4 rgba;
void main(){
    ivec2 d=ivec2(gl_FragCoord.xy);
    vec3 a=kernel[0]*texelFetch(src,d,0).rgb;
    for(int k=1;k<=radius;k++)
        a+=kernel[k]*(texelFetch(src,ivec2(d.x,mirror(d.y-k,full.y)),0).rgb
                     +texelFetch(src,ivec2(d.x,mirror(d.y+k,full.y)),0).rgb);
    rgba=shoulder(a);
}
#endif

#if STAGE==6
// Delivery size: the area average of the finished eight-bit frame, in whole numbers.
uniform ivec2 small;
out vec4 rgba;
void main(){
    ivec2 d=ivec2(gl_FragCoord.xy);
    ivec2 lo=d*full,hi=lo+full;
    ivec2 a=lo/small,b=(hi+small-1)/small;
    ivec3 sum=ivec3(0);
    for(int y=a.y;y<b.y;y++){
        int wy=min((y+1)*small.y,hi.y)-max(y*small.y,lo.y);
        for(int x=a.x;x<b.x;x++){
            int wx=min((x+1)*small.x,hi.x)-max(x*small.x,lo.x);
            sum+=wx*wy*ivec3(round(texelFetch(src,ivec2(x,y),0).rgb*255.));
        }
    }
    int whole=full.x*full.y;
    rgba=vec4(vec3((2*sum+whole)/(2*whole))/255.,1.);
}
#endif
