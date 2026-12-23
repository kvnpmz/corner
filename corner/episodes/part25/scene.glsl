// Part 25 lighting. place 1: Marv's bedroom and the hall. place 2: the stakeout street and the
// coupe at blue hour. Cast tags 20..29 are painted by fabric() and lit here; set tags are -10 and
// below. Everything returns a final colour.
uniform int place;
uniform float flicker;          // laptop screen output, 0 when the lid is shut
uniform vec3 screenTint;        // its colour this frame
uniform vec3 screenPos, screenDir;
uniform vec3 lampPos;
uniform vec3 candle;            // candle flame, world
uniform float candleOn;
uniform float hallOpen;         // the door's opening, 0..1
uniform vec3 hallPos;
uniform vec3 shade0, shade1, shade2, shade3, shade4, shade5;   // contact shadows: xz centre, radius in z
uniform vec4 body0;             // a soft shadow under the body: x, z, half width x, half length z
uniform vec3 windowPos;         // the client's window, street space
uniform float windowGlow;
uniform vec3 carPos;
uniform mat3 carInv;
uniform float stock;
uniform float travel;
uniform vec3 lamp0, lamp1, lamp2, lamp3;   // the street's wall lanterns
uniform vec3 porch;                        // the lantern over the client's door
uniform vec3 lampIn;                       // the lamp in the client's room, behind the curtain

float soft(vec3 p, vec3 s) {
    // A contact blot around s.xz of radius s.z on a horizontal surface at height p.y.
    vec2 d = (p.xz - s.xy) / max(s.z, 1e-3);
    return exp(-dot(d, d));
}

vec3 bedroomLight(vec3 p, vec3 n, int id) {
    // Night room: a low warm ambient, the bedside lamp, the cool screen from below, the hall and candle.
    vec3 l = vec3(.17, .14, .155) + vec3(.04, .04, .05) * max(0., n.y);
    vec3 dl = lampPos - p;
    float r2 = dot(dl, dl);
    float lam = max(0., dot(n, normalize(dl)));
    l += vec3(1.05, .62, .30) * (.25 + .75 * lam) * 1.7 / (1. + 1.1 * r2);
    vec3 ds = screenPos - p;
    float s2 = dot(ds, ds);
    vec3 sd = normalize(ds);
    float facing = max(0., dot(-sd, screenDir));
    l += screenTint * flicker * max(0., dot(n, sd)) * facing * .62 / (.04 + s2);
    if (p.z > 2.33) {
        // The hall: its own two warm wall lights, whatever the door is doing.
        vec3 dh = hallPos - p;
        l = vec3(.30, .21, .14) + vec3(1.0, .70, .40) * (.3 + .7 * max(0., dot(n, normalize(dh)))) * 1.5 / (1. + .7 * dot(dh, dh));
    } else if (hallOpen > 0.) {
        vec3 dh = hallPos - p;
        float h2 = dot(dh, dh);
        float through = smoothstep(2.6, 2.2, p.z) * (.35 + .65 * max(0., dot(n, normalize(dh))));
        float beam = smoothstep(.95, .2, abs(p.x - hallPos.x) - .15 * (hallPos.z - p.z));
        l += vec3(1.0, .70, .40) * hallOpen * through * (.25 + .75 * beam) * 2.2 / (1. + .45 * h2);
    }
    if (candleOn > 0.) {
        vec3 dc = candle - p;
        float c2 = dot(dc, dc);
        float k = max(0., dot(n, normalize(dc)));
        float wob = .92 + .08 * sin(time * 23.) + .05 * sin(time * 37. + 1.);
        l += vec3(1.2, .72, .34) * candleOn * wob * (.15 + .85 * k) * .05 / (.03 + c2);
    }
    return l;
}

vec3 pool(vec3 p, vec3 n, vec3 at, float power) {
    vec3 d = at - p;
    return vec3(1.0, .64, .32) * (.15 + .85 * max(0., dot(n, normalize(d)))) * power / (1. + .3 * dot(d, d));
}

vec3 streetLight(vec3 p, vec3 n, int id) {
    // Blue hour: a cold sky from above, warm pools under the wall lanterns, a little of the window.
    float up = .5 + .5 * n.y;
    vec3 l = mix(vec3(.20, .25, .40), vec3(.42, .50, .74), up);
    // Inside the coupe the roof and doors keep most of the sky off; the windscreen lets it in.
    vec3 q = p - carPos;
    float cabin = (1. - smoothstep(.72, .95, abs(q.x))) * (1. - smoothstep(1.25, 1.45, q.y))
                * (1. - smoothstep(1.15, 1.6, abs(q.z + .1)));
    l *= 1. - .4 * cabin;
    l += cabin * vec3(.34, .38, .52) * (.3 + .7 * max(0., dot(n, normalize(vec3(.15, .35, 1.)))));
    vec3 dw = windowPos - p;
    l += vec3(1.0, .66, .34) * windowGlow * max(0., dot(n, normalize(dw))) * 1.6 / (1. + .35 * dot(dw, dw));
    l += pool(p, n, lamp0, 2.6) + pool(p, n, lamp1, 2.6) + pool(p, n, lamp2, 2.6) + pool(p, n, lamp3, 2.6);
    l += pool(p, n, porch, 1.4);
    return l;
}

vec3 studioLight(vec3 p, vec3 n, int id) {
    // The trainer's promo photo: a big soft key from the front left, a fill and a rim.
    vec3 k = normalize(vec3(.55, .45, .7));
    vec3 l = vec3(.55, .53, .52) + vec3(.62, .58, .52) * max(0., dot(n, k));
    l += vec3(.18, .2, .22) * max(0., dot(n, normalize(vec3(-.8, .2, .4))));
    return l;
}

vec3 light(vec3 p, vec3 n, int id) {
    if (place == 3) return studioLight(p, n, id);
    if (place == 2) return streetLight(p, n, id);
    return bedroomLight(p, n, id);
}

int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    float rim = pow(1. - clamp(dot(n, v), 0., 1.), 3.);
    if (id >= 10 && id < 30) {
        int mat = fabric(id, c, n, v, loc);
        // At night a soft bounce on Gus, as a gaffer would add for his darker skin under blue light.
        float bounce = (place == 2 && artist == 1) ? 1.45 : 1.;   // artist: the coupe's cast index, 1 is Gus
        if (id == 15) {
            // The series paints its eyes unlit; only the blue-hour street dims them with its light.
            if (place == 2) c *= min(vec3(1.), light(pos, n, id) * 1.3 * bounce);
            return mat;
        }
        if (id == 21) c *= .77 + .23 * mapAt(skin, (col.xy + .25 * col.z) * .019).r;
        vec3 l = light(pos, n, id) * bounce;
        c = c * l * vec3(1.06, 1.02, 1.0);
        if (place == 1) c += rim * flicker * screenTint * .05;
        else if (place == 3) c += rim * vec3(.12, .12, .11);
        else c += rim * vec3(.07, .09, .15);
        return -1;
    }
    if (id >= 40 && id <= 59) {
        int mat = coupePaint(id, c, n, v);
        if (id == 40) {
            // Brushed and grainy, painted like the cloth: a coarse cell pattern under the brush.
            vec2 u = uv * vec2(30., 104.);
            float brush = mapAt(tex, uv * 6.7).r;
            vec2 cell = floor(u + vec2(.67, .94) * brush);
            vec3 p3 = fract(vec3(cell.xyx) * vec3(.1031, .103, .0973));
            p3 += dot(p3, p3.yzx + 33.33);
            float a = fract((p3.x + p3.y) * p3.z);
            float k = smoothstep(.13, .8, a + .75 * (brush - 1.));
            vec3 tone = mix(vec3(.95, .826, .97), vec3(1.025, 1.063, .917), k);
            c *= tone * (.70 + .30 * brush);
            c = mix(c, vec3(.43, .27, .235), .32 * (1. - smoothstep(.16, .58, pos.y - carPos.y + .068 * brush)));
            c += .045 * smoothstep(.73, .94, a) * smoothstep(.5, .88, n.y);
        }
        if (mat < 0) return mat;
        c *= streetLight(pos, n, id) * 1.05;
        return -1;
    }
    if (id == -35) { c = vec3(1.6, 1.25, .62) * (.9 + .1 * sin(time * 31.)); return -1; }      // flame
    if (id == -31) {                                                                            // screen
        c = mix(vec3(.05, .06, .08), screenTint * (.35 + .65 * flicker), step(.01, flicker));
        return -1;
    }
    if (id == -37) { c = c * 1.15; return -1; }                                                 // photo
    if (id == -38) { c *= studioLight(pos, n, id) * 1.1; return -1; }                            // photo backdrop
    if (id == -26) { c *= vec3(1.6, 1.25, .8); return -1; }                                     // lamp shade glow
    if (id == -40) {                                                                            // lit windows, lanterns
        float g = dot(c, vec3(.3, .59, .11));
        c = vec3(1.22, .84, .47) * (.5 + .62 * g);
        return -1;
    }
    if (id == -39) {                                                                            // blue-hour sky
        vec3 d = normalize(pos - eye);
        float h = clamp(d.y, -.1, 1.);
        c = mix(vec3(.47, .5, .68), vec3(.08, .14, .34), smoothstep(.0, .6, h));
        float west = pow(max(0., normalize(vec3(d.x, 0., d.z)).z), 3.);
        c += vec3(.5, .27, .2) * west * exp(-max(h, 0.) * 8.);
        c *= .97 + .05 * mapAt(tex, uv * 7.).r;
        return -1;
    }
    if (id == -48) {                                                                            // the lit curtain
        float fold = .5 + .5 * sin(uv.x * 6.2831 * 13. + 1.7 * sin(uv.x * 9.));
        float glow = exp(-pow((uv.x - .56) * 1.5, 2.) - pow((uv.y - .58) * 1.2, 2.));
        c = vec3(1.32, .84, .45) * (.5 + .22 * fold + .5 * glow) * windowGlow;
        c *= .93 + .09 * mapAt(tex, uv * vec2(6., 4.)).r;
        return -1;
    }
    if (id == -49) { c = vec3(.30, .16, .09) * windowGlow; return -1; }                         // shadows on it
    vec3 l = light(pos, n, id);
    if (id == -21 && place == 1) {
        float dim = .62 * soft(pos, shade0) + .62 * soft(pos, shade1) + .55 * soft(pos, shade2) + .55 * soft(pos, shade3)
                  + .5 * soft(pos, shade4) + .5 * soft(pos, shade5);
        vec2 b = (pos.xz - body0.xy) / max(body0.zw, vec2(1e-3));
        dim += .45 * exp(-dot(b, b));
        l *= 1. - clamp(dim, 0., .8);
    }
    c *= l;
    if (id == -42) c = c * .5 + vec3(.04, .06, .12);                                            // dark glazing
    if (id == -50) c += .07 * rim;                                                              // the pistol
    if (id == -30 || id == -36) c += .05 * rim;
    if (place == 2) c = mix(c, vec3(.20, .25, .38), .35 * smoothstep(8., 60., length(eye - pos)));
    return -1;
}
