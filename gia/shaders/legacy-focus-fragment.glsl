#version 330
        uniform sampler2D pic;
        uniform float radius;
        in vec2 uv;
        out vec4 color;
        void main(){
         vec3 c=texture(pic,uv).rgb;
         for(int i=0;i<12;i++){
           float a=float(i)*2.39996;
           vec2 p=vec2(cos(a),sin(a)*.5625)*radius*sqrt(float(i+1)/12.);
           vec3 sampleCol=texture(pic,uv+p).rgb;
           c+=sampleCol*(1.+.135*smoothstep(.76,1.,sampleCol.r));
         }
         color=vec4(c/13.*(1.-.26*dot(uv-.5,uv-.5)),1.);
        }