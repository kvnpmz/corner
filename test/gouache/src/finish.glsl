#version 330
uniform sampler2D src, geo;
uniform vec3 dx, dy, front;
uniform float ink;
in vec2 uv;
out vec4 rgba;

vec3 ray(vec2 q) {
    return normalize(front + (q.x - .5) * dx + (q.y - .5) * dy);
}

void main() {
    vec3 color = texture(src, uv).rgb;
    vec4 g = texture(geo, uv);
    vec3 p = g.w * ray(uv);
    float ao = 1.0;
    if (g.w > 0.05 && g.w < 6.0) {
        float occ = 0.0;
        float w = 0.0;
        vec2 delta = vec2(0.0072, 0.0);
        for (int i = 0; i < 32; i++) {
            vec2 q = uv + delta * pow(1.0 + float(i) * 0.26, 1.4)
                          / vec2(length(dx), length(dy)) / max(g.w, 0.35);
            delta = mat2(-0.73737, 0.67549, -0.67549, -0.73737) * delta;
            vec3 d = texture(geo, q).w * ray(q) - p;
            float len = length(d);
            float dw = 1.0 - smoothstep(0.030, 0.185, len);
            occ += dw * clamp((dot(g.xyz, d) - 0.0016) / max(0.001, len) - 0.10, 0.0, 1.0);
            w += 1.0;
        }
        ao = max(0.48, 1.0 - occ / w * 1.45);
    }
    // contact shadows tint plum: red falls fastest, blue survives
    color *= vec3(ao * 0.97 + 0.03, ao * 0.93 + 0.07, ao * 0.87 + 0.13);

    // drawn contour: silhouette from depth jumps, soft crease from normal breaks
    vec2 px = 1.0 / vec2(textureSize(src, 0));
    float d0 = g.w;
    if (d0 > 0.05) {
        float e = 0.0;
        for (int k = 0; k < 8; k++) {
            vec2 dir = k < 4
                ? vec2(k < 2 ? 1.0 : -1.0, 0.0)
                : vec2(0.0, k < 6 ? 1.0 : -1.0);
            vec2 o = dir * px * (k % 2 == 0 ? 1.25 : 2.5);
            float dn = texture(geo, uv + o).w;
            if (dn > 0.05) e = max(e, abs(dn - d0) / d0);
        }
        float far = 1.0 - smoothstep(2.45, 3.15, d0);
        float line = smoothstep(0.016, 0.065, e) * far;
        vec3 n0 = g.xyz;
        float cr = 0.0;
        for (int k = 0; k < 4; k++) {
            vec2 o = (k == 0 ? vec2(1.0, 0.0) : k == 1 ? vec2(-1.0, 0.0)
                    : k == 2 ? vec2(0.0, 1.0) : vec2(0.0, -1.0)) * px * 1.6;
            vec4 gn = texture(geo, uv + o);
            if (gn.w > 0.05) cr = max(cr, 1.0 - dot(n0, gn.xyz));
        }
        float crease = smoothstep(0.22, 0.62, cr) * far;
        float amt = clamp(line * 0.78 + crease * 0.32, 0.0, 1.0) * ink;
        vec3 linecol = color * vec3(0.34, 0.27, 0.31) + vec3(0.010, 0.007, 0.016);
        color = mix(color, linecol, amt);
    }
    rgba = vec4(color, 1.0);
}
