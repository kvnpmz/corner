#version 330
uniform mat4 vp; uniform float breeze; uniform int mode;
uniform vec3 offset; uniform float bend;
in vec3 p,n,c;
in vec2 uv;
out vec3 P,N,C;
out vec2 U;
void main(){float a=cos(bend),b=sin(bend); mat3 turn=mat3(a,0,b,0,1,0,-b,0,a); P=turn*(p+offset); if(mode==27)P.x+=.012*sin(breeze+P.z*3.+P.x)*uv.y;
 N=turn*n; C=c; U=uv; gl_Position=vp*vec4(P,1);}
