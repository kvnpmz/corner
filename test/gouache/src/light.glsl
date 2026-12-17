#version 330
uniform sampler2D tex;
uniform vec3 eye, lamp;
uniform float time, flick;
in vec3 pos, nor, col;
in vec2 uv;
in float tag;
out vec3 result;
out vec4 geom;

vec3 mapAt(vec2 coord) {
    return textureGrad(tex, coord, dFdx(coord), dFdy(coord)).rgb * 2.0;
}

float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void main() {
    int id = int(round(tag));
    vec3 v = normalize(eye - pos);
    vec3 n = normalize(nor);
    if (dot(n, v) < 0.0) n = -n;
    vec3 c = mapAt(uv) * col;
    geom = vec4(n, length(eye - pos));

    if (id == 4) {
        // additive steam puffs: the map is an alpha mask
        float a = mapAt(uv).r * col.r;
        result = vec3(1.0, 0.93, 0.82) * a;
        geom = vec4(0.0, 0.0, 1.0, 0.0);
        return;
    }

    if (id == 6) {
        // snowy night through the glass, with two layers of drifting flakes
        vec3 snow = vec3(0.0);
        for (int L = 0; L < 2; L++) {
            float sc = L == 0 ? 8.0 : 4.6;
            vec2 p = uv * vec2(sc, sc * 1.55);
            p.y += time * (L == 0 ? 0.80 : 0.42);
            p.x += time * (L == 0 ? 0.16 : -0.09) + sin(p.y * 1.4) * 0.18;
            vec2 cell = floor(p);
            vec2 f = fract(p) - 0.5;
            float rnd = hash(cell + float(L) * 17.0);
            if (rnd > 0.42) {
                vec2 off = vec2(hash(cell + 3.1), hash(cell + 7.7)) - 0.5;
                float d = length(f - off * 0.55);
                float sz = 0.045 + 0.05 * fract(rnd * 7.3);
                snow += vec3(0.72, 0.80, 0.90) * smoothstep(sz, sz * 0.2, d) * (L == 0 ? 0.85 : 1.15);
            }
        }
        result = c * vec3(0.92, 0.98, 1.06) + snow;
        return;
    }

    if (id == 2) {
        // emissive fire, flame and lamp glass with a slow flicker
        float f = 0.93 + 0.05 * sin(time * 8.3 + pos.x * 27.0) * flick
                      + 0.035 * flick * sin(time * 21.0 + pos.y * 61.0);
        result = c * f;
        geom = vec4(0.0, 0.0, 1.0, 0.0);
        return;
    }

    if (id == 1) {
        // face: the map is already painted; add only a whisper of dynamic light
        c = mapAt(uv);
        vec3 l = normalize(lamp - pos);
        c *= 1.0 + 0.085 * dot(n, l);
        c *= mix(vec3(0.92, 0.90, 0.98), vec3(1.06, 1.01, 0.93),
                 0.5 + 0.5 * dot(n, normalize(vec3(0.78, 0.22, 0.58))));
        result = c;
        return;
    }

    if (id == 5) {
        // eyes
        result = c * (0.93 + 0.12 * dot(n, normalize(lamp - pos)));
        return;
    }

    // painted diffuse surfaces: a very small directional term only
    vec3 l = normalize(lamp - pos);
    c *= 1.0 + 0.06 * dot(n, l);
    vec3 dl = lamp - pos;
    float d2 = dot(dl, dl);
    float warm = max(dot(n, dl * inversesqrt(d2)), 0.0) / (1.0 + 10.0 * d2);
    c += c * vec3(1.0, 0.58, 0.22) * warm * 0.09 * flick;
    result = c;
}
