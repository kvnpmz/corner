// Part 15 scratch car look: painted materials and the dusk compound light rig.
// Tags 20..35 are the car; tags -20..-23 are the look-test stage (never part of the film).
uniform sampler2D key;

#define KD normalize(vec3(-0.54, 0.60, 0.59))
#define FD normalize(vec3(0.62, 0.30, -0.55))
#define WARM vec3(1.07, 0.725, 0.445)
#define COOL vec3(0.255, 0.295, 0.575)
#define LANT vec3(-3.21, 2.28, 3.85)

float _lan(vec3 p, vec3 n) {
    vec3 d = LANT - p;
    return max(dot(n, normalize(d)), 0.0) * 7.5 / (7.5 + dot(d, d));
}

vec3 _mot(vec3 p, float s) {
    return mapAt(tex, (vec2(p.x * 0.82 + p.z * 0.47, p.y * 1.08 + p.z * 0.21)) * s);
}

vec3 _rig(vec3 n, vec3 v, float gloss, float specAmt) {
    float k = smoothstep(-0.22, 0.96, dot(n, KD));
    float f = clamp(dot(n, FD) * 0.5 + 0.5, 0., 1.);
    vec3 light = WARM * (0.32 + 0.94 * k) + COOL * (0.30 + 0.44 * f) + vec3(0.070, 0.074, 0.112);
    float sp = pow(max(dot(n, normalize(KD + v)), 0.), gloss);
    return light + vec3(1.02, 0.80, 0.54) * sp * specAmt;
}

int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id == -20) {
        // Dusk sky and distant compound silhouette behind the car.
        float m = mapAt(tex, vec2(loc.x * 0.035, loc.y * 0.045)).r;
        float m2 = mapAt(tex, vec2(loc.x * 0.13 + 0.2, loc.y * 0.17)).g;
        float h = clamp(loc.y / 7.5, 0.0, 1.0);
        vec3 sky = mix(vec3(0.95, 0.50, 0.29), vec3(0.47, 0.27, 0.41), smoothstep(0.0, 0.36, h));
        sky = mix(sky, vec3(0.11, 0.10, 0.25), smoothstep(0.30, 0.82, h));
        sky *= 0.86 + 0.24 * m;
        float band = sin(loc.x * 0.23 + sin(loc.y * 0.8) * 1.4 + m2 * 2.2) * 0.5 + 0.5;
        float clouds = smoothstep(0.42, 0.95, band) * smoothstep(0.25, 0.6, h) * (1.0 - smoothstep(0.75, 1.0, h));
        sky = mix(sky, vec3(0.63, 0.39, 0.48), clouds * 0.42);
        float gl = exp(-pow((loc.x + 1.2) / 4.6, 2.0) - pow((loc.y - 1.5) / 1.45, 2.0));
        sky += vec3(0.50, 0.23, 0.07) * gl * 0.55;
        float ridge = 1.10 + 0.62 * sin(loc.x * 0.42 + 0.6) + 0.30 * sin(loc.x * 1.13 + 2.0)
                    + 0.42 * smoothstep(0.9, 1.25, sin(loc.x * 0.68 + 1.3));
        float silhouette = 1.0 - smoothstep(ridge - 0.35, ridge + 0.25, loc.y);
        vec3 dark = vec3(0.060, 0.052, 0.095) * (0.8 + 0.4 * m);
        float win = smoothstep(0.86, 0.98, sin(loc.x * 2.7) * sin(loc.y * 3.1 + 0.7) * 0.5 + 0.5)
                  * (1.0 - smoothstep(ridge - 1.1, ridge - 0.4, loc.y));
        dark += vec3(0.85, 0.42, 0.14) * win * 0.8;
        c = mix(sky, dark, silhouette);
        return -1;
    }
    if (id == -21) {
        // Painted stone concourse, warm pool under the lantern, violet night away from it.
        float m = mapAt(tex, loc.xz * vec2(0.55, 0.55)).r;
        float m2 = mapAt(tex, loc.xz * vec2(1.7, 1.7) + 0.3).g;
        vec3 base = mix(vec3(0.135, 0.125, 0.160), vec3(0.215, 0.185, 0.190), m * 0.6) * (0.72 + 0.42 * m2);
        float d = length(loc.xz - vec2(-2.85, 3.0));
        float pool = exp(-d * d / 15.0);
        vec3 light = vec3(0.115, 0.125, 0.215)
                   + vec3(1.05, 0.62, 0.30) * pool * 1.35
                   + vec3(0.28, 0.22, 0.30) * 0.12;
        c = base * light;
        float under = exp(-(loc.x * loc.x) / 2.3 - pow(loc.z / 2.6, 2.0));
        c += vec3(0.020, 0.090, 0.125) * under * 0.75;
        float sheen = pow(1.0 - max(dot(n, v), 0.0), 3.0);
        c += vec3(0.24, 0.25, 0.36) * sheen * (0.16 + 0.55 * pool);
        return -1;
    }
    if (id == -22) {
        float glow = 0.86 + 0.28 * pow(max(dot(n, v), 0.), 2.);
        c = vec3(1.62, 0.98, 0.46) * glow;
        return -1;
    }
    if (id == -23) {
        vec3 light = vec3(0.18, 0.19, 0.30) + vec3(0.95, 0.58, 0.30) * 0.50;
        c = vec3(0.055, 0.050, 0.062) * light;
        return -1;
    }

    vec3 p = loc;
    if (id == 20) {
        // Turquoise metallic paint: mottled, warm lantern key, violet-cool shade.
        float m = _mot(p, 1.35).r;
        float m2 = _mot(p + 0.3, 4.3).g;
        vec3 base = vec3(0.026, 0.470, 0.745) * (0.78 + 0.24 * m + 0.10 * m2);
        vec3 light = _rig(n, v, 30., 0.0) + WARM * _lan(p, n) * 2.8;
        light *= mix(0.74, 1.0, smoothstep(0.14, 0.95, p.y));
        c = base * light;
        float sp = pow(max(dot(n, normalize(KD + v)), 0.), 24.);
        float sp2 = pow(max(dot(n, normalize(FD + v)), 0.), 16.);
        float fres = pow(1. - max(dot(n, v), 0.), 3.0);
        c += vec3(1.00, 0.80, 0.54) * sp * 0.75;
        c += vec3(0.30, 0.38, 0.70) * sp2 * 0.26;
        c += vec3(0.20, 0.28, 0.42) * fres * 0.42;
        return -1;
    }
    if (id == 21) {
        // Dark tinted glass painting the dusk sky and the lantern in reflection.
        vec3 R = reflect(-v, n);
        vec3 sky = mix(vec3(0.95, 0.50, 0.30), vec3(0.45, 0.26, 0.42), smoothstep(0.02, 0.28, R.y));
        sky = mix(sky, vec3(0.15, 0.14, 0.33), smoothstep(0.28, 0.85, R.y));
        float band = sin(R.x * 6.0 + R.y * 9.0 + _mot(p, 1.7).r * 3.0) * 0.5 + 0.5;
        sky *= 0.80 + 0.35 * band;
        vec3 env = sky;
        float sun = pow(max(dot(R, KD), 0.), 60.0);
        env += vec3(1.00, 0.72, 0.44) * sun * 0.30;
        env += vec3(1.00, 0.74, 0.46) * _lan(p, R) * 0.50;
        float fres = pow(1. - max(dot(n, v), 0.), 1.7);
        float m = _mot(p, 2.2).r;
        vec3 base = vec3(0.014, 0.028, 0.050) * (0.8 + 0.35 * m);
        c = base * (0.7 + 0.4 * smoothstep(-0.1, 0.8, R.y)) + env * (0.30 + 0.70 * fres) * 0.56;
        c += vec3(1.00, 0.88, 0.70) * pow(max(dot(n, normalize(KD + v)), 0.), 700.) * 0.60;
        return -1;
    }
    if (id == 22) {
        float m = _mot(p, 3.0).r;
        vec3 base = vec3(0.040, 0.043, 0.056) * (0.72 + 0.42 * m);
        c = base * _rig(n, v, 12., 0.10);
        return -1;
    }
    if (id == 23) {
        float m = _mot(p, 2.4).r;
        vec3 base = vec3(0.032, 0.033, 0.041) * (0.72 + 0.45 * m);
        c = base * _rig(n, v, 9., 0.06);
        return -1;
    }
    if (id == 24) {
        // Gloss black forged rims and mirror caps.
        float m = _mot(p, 3.4).r;
        vec3 base = vec3(0.034, 0.037, 0.050) * (0.72 + 0.45 * m);
        c = base * _rig(n, v, 40., 0.0);
        c += vec3(1.00, 0.80, 0.54) * pow(max(dot(n, normalize(KD + v)), 0.), 26.) * 0.95;
        c += vec3(0.34, 0.40, 0.70) * pow(max(dot(n, normalize(FD + v)), 0.), 20.) * 0.42;
        c += vec3(1.00, 0.78, 0.52) * _lan(p, reflect(-v, n)) * 0.7;
        return -1;
    }
    if (id == 25) {
        float m = _mot(p, 3.2).r;
        vec3 base = vec3(0.95, 0.60, 0.055) * (0.86 + 0.20 * m);
        c = base * _rig(n, v, 22., 0.26);
        return -1;
    }
    if (id == 26) {
        // Dark tinted headlamp lens with painted sky reflection and lantern glint.
        vec3 R = reflect(-v, n);
        float sky = smoothstep(-0.10, 0.90, R.y);
        vec3 env = mix(vec3(0.14, 0.16, 0.28), vec3(0.46, 0.54, 0.74), sky);
        float fres = pow(1. - max(dot(n, v), 0.), 2.0);
        vec3 base = vec3(0.032, 0.055, 0.085) * (0.85 + 0.25 * _mot(p, 4.).r);
        c = base * _rig(n, v, 40., 0.08) + env * (0.16 + 0.84 * fres) * 0.85;
        c += vec3(1.00, 0.84, 0.60) * pow(max(dot(R, KD), 0.), 26.) * 1.15;
        return -1;
    }
    if (id == 27) {
        float m = _mot(p, 3.0).r;
        vec3 base = vec3(0.82, 0.055, 0.035) * (0.85 + 0.25 * m);
        c = base * _rig(n, v, 26., 0.30) + vec3(0.44, 0.036, 0.020);
        return -1;
    }
    if (id == 28) {
        float m = _mot(p, 4.0).r;
        vec3 base = vec3(0.36, 0.38, 0.42) * (0.80 + 0.30 * m);
        c = base * _rig(n, v, 46., 0.45);
        c += vec3(1.00, 0.88, 0.68) * pow(max(dot(n, normalize(KD + v)), 0.), 60.) * 0.60;
        return -1;
    }
    if (id == 29) {
        vec3 base = vec3(0.95, 0.42, 0.045);
        c = base * _rig(n, v, 24., 0.30) + vec3(0.10, 0.03, 0.0);
        return -1;
    }
    if (id == 30) {
        float m = _mot(p, 5.0).r;
        vec3 base = vec3(0.23, 0.24, 0.27) * (0.78 + 0.34 * m);
        c = base * _rig(n, v, 28., 0.22);
        return -1;
    }
    if (id == 31) {
        float m = _mot(p, 2.6).r;
        vec3 base = vec3(0.024, 0.026, 0.034) * (0.7 + 0.4 * m);
        c = base * _rig(n, v, 8., 0.02) + vec3(0.005, 0.004, 0.007);
        return -1;
    }
    if (id == 32) {
        c = vec3(1.30, 1.12, 0.86);
        return -1;
    }
    if (id == 33) {
        float m = _mot(p, 4.4).r;
        vec3 base = vec3(0.028, 0.031, 0.046) * (0.8 + 0.3 * m);
        c = base * _rig(n, v, 16., 0.09);
        return -1;
    }
    if (id == 34) {
        vec3 base = vec3(0.74, 0.48, 0.11);
        c = base * _rig(n, v, 20., 0.32);
        return -1;
    }
    if (id == 35) {
        c = vec3(0.020, 0.021, 0.026);
        return -1;
    }
    return 0;
}
