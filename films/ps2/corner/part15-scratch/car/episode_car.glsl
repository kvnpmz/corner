// Car lane episode for the Part 15 V4 look.
//
// The body and greenhouse are one 3D ring loft; every piece of 2D livery --
// windscreen, side and rear glass, round headlamps with DRL rings, front
// intakes, hood and fender vents, door seams, handle, fuel cap, rear-quarter
// intake, deck slats and the red tail strip -- is painted onto that 3D form
// here in world coordinates.  Shading is the painterly night-courtyard
// treatment of the Fragtoons / Amberlift / Stella studies: mottled painted
// maps, warm lantern pools against a cool key, stylised reflections, ink
// contours and glowing practicals.
//
//   20 turquoise painted body (with livery)   41 fender lips (paint only)
//   21 glass   22 tyre   23 black trim   24 chrome   27 caliper
//   28 rim     29 steel disc   25/26 spare lamps
//   30 flagstones  31 stucco wall  32 plank doors  33 timber eave
//   34 lantern glass  35 foliage  36 pots  37 ironwork  38 bulbs
//   39 night sky  40 stone plinth

uniform sampler2D wash, stucco, cobble, wood, leaf;
uniform vec3 lampA, lampB, lampC;
uniform vec3 coolDir;
uniform float envRot;

const vec3 WARM = vec3(1.00, .55, .24);
const vec3 HOT = vec3(1.00, .74, .44);
const vec3 COOLK = vec3(.52, .68, .96);
const vec3 TURQ = vec3(.055, .56, .74);

float sat(float x) { return clamp(x, 0., 1.); }
float lum(vec3 c) { return dot(c, vec3(.30, .55, .15)); }

float hast(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

vec3 rotYInv(vec3 p, float a) {
    float c = cos(a), s = sin(a);
    return vec3(c * p.x - s * p.z, p.y, s * p.x + c * p.z);
}

float boxSd(vec2 p, vec2 b, float r) {
    vec2 d = abs(p) - b + r;
    return length(max(d, 0.)) + min(max(d.x, d.y), 0.) - r;
}

float softBox(vec2 p, vec2 b, float r, float s) {
    return 1. - smoothstep(-s, s, boxSd(p, b, r));
}

vec3 triMap(sampler2D t, vec3 p, vec3 n, float sc) {
    vec3 w = pow(abs(n), vec3(4.0));
    w /= (w.x + w.y + w.z + 1e-5);
    return texture(t, p.yz * sc).rgb * w.x
         + texture(t, p.xz * sc).rgb * w.y
         + texture(t, p.xy * sc).rgb * w.z;
}

// ---------------------------------------------------------------- lighting --
float wrapD(vec3 n, vec3 l, float w) {
    return clamp((dot(n, l) + w) / (1. + w), 0., 1.);
}

vec3 warmTerm(vec3 n, vec3 p, vec3 v, vec3 lp, float shin, float gain) {
    vec3 d = lp - p;
    float r2 = dot(d, d);
    vec3 l = d * inversesqrt(r2);
    float a = gain / (1. + .045 * r2);
    float df = wrapD(n, l, .55);
    vec3 h = normalize(l + v);
    float sp = pow(max(dot(n, h), 0.), shin);
    float sp2 = pow(max(dot(n, h), 0.), shin * 3.5);
    return a * (WARM * df + HOT * sp * .9 + vec3(1., .88, .70) * sp2 * 1.25);
}

vec3 warmAll(vec3 n, vec3 p, vec3 v, float shin, float gain) {
    return warmTerm(n, p, v, lampA, shin, gain)
         + warmTerm(n, p, v, lampB, shin, gain)
         + warmTerm(n, p, v, lampC, shin, gain * .78);
}

vec3 specTerm(vec3 n, vec3 p, vec3 v, vec3 lp, float shin, float gain) {
    vec3 d = lp - p;
    float r2 = dot(d, d);
    vec3 l = d * inversesqrt(r2);
    vec3 h = normalize(l + v);
    float a = gain / (1. + .045 * r2);
    return a * HOT * pow(max(dot(n, h), 0.), shin) * 1.6;
}

vec3 warmSpec(vec3 n, vec3 p, vec3 v, float shin, float gain) {
    return specTerm(n, p, v, lampA, shin, gain)
         + specTerm(n, p, v, lampB, shin, gain)
         + specTerm(n, p, v, lampC, shin, gain * .72);
}

vec3 coolAll(vec3 n, vec3 v, float shin, float gloss) {
    vec3 l = normalize(coolDir);
    float df = wrapD(n, l, .45);
    vec3 h = normalize(l + v);
    float sp = pow(max(dot(n, h), 0.), shin);
    float sp2 = pow(max(dot(n, h), 0.), shin * 3.0);
    return COOLK * df * .75 + vec3(.68, .82, 1.0) * sp * gloss * .85
         + vec3(.85, .94, 1.0) * sp2 * gloss * 1.05;
}

vec3 skyRefl(vec3 r, float wv) {
    vec3 base = mix(vec3(.045, .06, .16), vec3(.12, .17, .38), sat(r.y));
    base += vec3(.62, .28, .24) * exp(-pow((r.y - .06) * 3.6, 2.)) * .6;
    base *= .60 + 1.0 * wv;
    base += vec3(.8, .9, 1.0) * smoothstep(.62, .95, wv) * .30 * (.35 + .65 * sat(r.y));
    return base;
}

// ---------------------------------------------------------------- materials --
vec3 paintShader(vec3 base, vec3 n, vec3 p, vec3 v, float gloss, float outline) {
    vec3 ws = triMap(wash, p, n, .40);
    vec3 wf = triMap(wash, p, n, 1.6);
    float wl = sat(lum(ws) * 2.5 - .75);
    float wf2 = lum(wf) * 2.0;
    vec3 alb = mix(base * .56, base * 1.12 + vec3(0., .05, .03), wl);
    alb *= .66 + .58 * wf2;
    alb += (ws - .5) * vec3(.11, .075, .02);
    vec3 amb = mix(vec3(.09, .12, .22), vec3(.26, .33, .51), sat(n.y * .55 + .45));
    vec3 c = alb * (amb + warmAll(n, p, v, 24., 2.25) + coolAll(n, v, 55., gloss * .8) * .82);
    c += alb * .30 * warmSpec(n, p, v, 70., 1.5);
    float ndv = max(dot(n, v), 0.);
    vec3 r = reflect(-v, n);
    float rw = lum(triMap(wash, r * 1.7 + vec3(.3), abs(r), 1.0)) * 2.0;
    c += skyRefl(r, rw) * gloss * (.06 + .62 * pow(1. - ndv, 3.0));
    c += alb * WARM * .20 * sat(1. - n.y) * smoothstep(.95, .25, p.y);
    float rim = pow(1. - ndv, 3.2);
    c += (COOLK * .36 + WARM * .52) * rim * .58;
    float ink = smoothstep(.45, .88, 1. - ndv);
    c = mix(c, c * .30 + vec3(.006, .015, .04), ink * outline);
    c *= mix(.52, 1., smoothstep(.10, .40, p.y));
    return c;
}

vec3 glassShader(vec3 p, vec3 n, vec3 v, float tint) {
    float ndv = max(dot(n, v), 0.);
    vec3 ws = triMap(wash, p, n, 1.15);
    float wv = lum(ws) * 2.0;
    vec3 r = reflect(-v, n);
    vec3 c = vec3(.012, .028, .055) * (.7 + .5 * wv);
    c += skyRefl(r, wv) * (.18 + .52 * pow(1. - ndv, 2.0));
    float u = p.x * .80 + p.y * .42 + p.z * .55;
    float bands = sin(u * 5.4 + wv * 3.2 + sin(p.y * 7.) * .8);
    c += vec3(.95, .60, .30) * smoothstep(.42, 1.0, bands) * .20 * wv * smoothstep(.2, .6, n.y + .2);
    float st = sin((p.x + p.z * 1.4) * 3.3 + p.y * 2.1 + wv * 2.0);
    c += vec3(.35, .52, .82) * smoothstep(.78, 1.0, st) * .26;
    c += warmSpec(n, p, v, 140., 2.6) * .55;
    vec3 hc = normalize(normalize(coolDir) + v);
    c += vec3(.82, .92, 1.0) * pow(max(dot(n, hc), 0.), 160.) * .42;
    return c;
}

vec3 trimShader(vec3 n, vec3 p, vec3 v, float rough) {
    vec3 ws = triMap(wash, p, n, 2.1);
    float wv = lum(ws) * 2.0;
    vec3 base = vec3(.034, .038, .048) * (.65 + .75 * wv);
    vec3 c = base * (.9 + .9 * warmAll(n, p, v, 14., 1.4) + .7 * coolAll(n, v, 22., .25));
    c += HOT * warmSpec(n, p, v, 36., 1.4) * (.35 + .5 * rough);
    float ndv = max(dot(n, v), 0.);
    vec3 hc2 = normalize(normalize(coolDir) + v);
    c += vec3(.16, .20, .28) * pow(max(dot(n, hc2), 0.), 20.) * .8;
    c += skyRefl(reflect(-v, n), wv) * (.10 + .40 * pow(1. - ndv, 2.)) * .55;
    c += (COOLK * .25 + WARM * .25) * pow(1. - ndv, 3.) * .4;
    c *= mix(.55, 1., smoothstep(.08, .35, p.y));
    return c;
}

vec3 chromeShader(vec3 base, vec3 n, vec3 p, vec3 v) {
    vec3 ws = triMap(wash, p, n, 2.0);
    float wv = lum(ws) * 2.0;
    vec3 r = reflect(-v, n);
    float ndv = max(dot(n, v), 0.);
    vec3 c = base * (.22 + .35 * wv);
    c += skyRefl(r, wv) * (.55 + .4 * pow(1. - ndv, 2.));
    c += vec3(.95, .95, 1.0) * warmSpec(n, p, v, 90., 2.0) * .8;
    vec3 hc = normalize(normalize(coolDir) + v);
    c += vec3(.8, .9, 1.) * pow(max(dot(n, hc), 0.), 120.) * 1.2;
    return c;
}

vec3 rubberShader(vec3 base, vec3 n, vec3 p, vec3 v) {
    vec3 amb = mix(vec3(.14, .15, .22), vec3(.30, .32, .42), sat(n.y * .5 + .5));
    vec3 c = base * (amb + warmAll(n, p, v, 8., 1.3) + coolAll(n, v, 16., .12));
    c += vec3(.25, .25, .28) * warmSpec(n, p, v, 18., 1.2) * .5;
    float ndv = max(dot(n, v), 0.);
    c += (vec3(.25, .28, .36) + WARM * .2) * pow(1. - ndv, 2.5) * .35;
    return c;
}

// -------------------------------------------------------------- car livery --
float sdWS(vec3 p) {
    float hw = mix(.435, .495, sat((p.z - .08) / .31));
    return min(min(hw - abs(p.x), .402 - p.z), p.z - .078);
}

float sdRW(vec3 p) {
    float hw = mix(.455, .335, sat((-.63 - p.z) / .71));
    return min(min(hw - abs(p.x), p.z + 1.34), -.63 - p.z);
}

float sdSG(vec3 p) {
    float front = (.335 - .56 * (p.y - .90)) - p.z;
    float bottom = p.y - (.885 - .03 * p.z + .026);
    float yr = 1.238 - .84 * max(p.z - .10, 0.) - .05 * max(.10 - p.z, 0.);
    float top = (yr - .020) - p.y;
    float rear = p.z - (-1.0 + 1.6 * (p.y - .93));
    return min(min(front, bottom), min(top, rear));
}

vec3 carBody(vec3 n, vec3 v) {
    vec3 p = pos;
    float ax = abs(p.x);
    float sideC = smoothstep(.25, .50, abs(n.x));
    float topC = smoothstep(.18, .34, n.y);
    vec3 c = paintShader(TURQ, n, p, v, 1.0, 1.0);

    // --- black rocker / bumper line ----------------------------------------
    float low = 1. - smoothstep(.195, .238, p.y);
    c = mix(c, trimShader(n, p, v, .2), low);

    // --- dark wheel bays behind the arch lips ------------------------------
    float dF = length(vec2(p.z - 1.40, p.y - .350));
    float dR = length(vec2(p.z + 1.05, p.y - .365));
    float arch = (1. - smoothstep(.412, .438, dF)) + (1. - smoothstep(.432, .458, dR));
    c = mix(c, trimShader(n, p, v, .15) * .5, sat(arch) * sideC);

    // --- door seams, handle, fuel cap (left) --------------------------------
    float seamF = 1. - smoothstep(.004, .012, abs(p.z - (.565 - .05 * (p.y - .25))));
    float seamR = 1. - smoothstep(.004, .012, abs(p.z - (-.355 + .05 * (p.y - .25))));
    float seamM = smoothstep(.235, .26, p.y) * (1. - smoothstep(.86, .90, p.y)) * sideC;
    c = mix(c, vec3(.02, .15, .20), max(seamF, seamR) * seamM * .85);
    float handle = softBox(vec2(p.z + .105, p.y - .795), vec2(.070, .017), .014, .006) * sideC;
    c = mix(c, trimShader(n, p, v, .3), handle);
    float fcr = length(vec2(p.z + .545, p.y - .705));
    float capRing = smoothstep(.038, .042, fcr) * (1. - smoothstep(.048, .054, fcr)) * sideC * step(0., p.x);
    c = mix(c, vec3(.03, .18, .23), capRing * .8);

    // --- rear-quarter intake and front fender vent --------------------------
    float intake = softBox(vec2(p.z + .595 + .10 * (p.y - .54), p.y - .54), vec2(.138, .138), .06, .008) * sideC;
    vec3 ic = trimShader(n, p, v, .18);
    float slI = fract((p.y - .54) * 13.0);
    ic += vec3(.035, .05, .06) * smoothstep(.45, .55, slI) * (1. - smoothstep(.70, .80, slI));
    c = mix(c, ic, intake);

    float fvent = softBox(vec2(p.z - .855, p.y - .425), vec2(.072, .096), .032, .007) * sideC;
    vec3 fvc = trimShader(n, p, v, .18);
    float slF = fract((p.y - .425) * 15.0);
    fvc += vec3(.035, .05, .06) * smoothstep(.45, .55, slF) * (1. - smoothstep(.70, .80, slF));
    c = mix(c, fvc, fvent);

    // --- hood vents with crisp louvres --------------------------------------
    float hoodV = softBox(vec2(ax - .290, p.z - 1.84), vec2(.082, .118), .040, .004) * topC;
    vec3 hvc = trimShader(n, p, v, .25);
    float slH = fract((p.z - 1.84) * 23.0 + (ax - .290) * 1.2);
    hvc += vec3(.075, .105, .125) * (.6 + .5 * lum(triMap(wash, p, n, 2.5)) * 2.) * smoothstep(.32, .42, slH) * (1. - smoothstep(.56, .66, slH));
    c = mix(c, hvc, hoodV);

    // --- small fender-top vents by the screen base --------------------------
    float ftop = softBox(vec2(ax - .600, p.z - 1.055), vec2(.052, .064), .022, .005) * smoothstep(.20, .38, n.y);
    vec3 tvc = trimShader(n, p, v, .22);
    float slT = fract((p.z - 1.055) * 28.0);
    tvc += vec3(.040, .055, .07) * smoothstep(.34, .44, slT) * (1. - smoothstep(.58, .68, slT));
    c = mix(c, tvc, ftop);

    // --- rear deck louvres ---------------------------------------------------
    float deck = softBox(vec2(ax - .170, p.z + 1.66), vec2(.075, .105), .032, .006) * topC;
    vec3 dkc = trimShader(n, p, v, .22) * 1.15;
    float slD = fract((p.z + 1.66) * 26.0);
    dkc += vec3(.045, .065, .08) * smoothstep(.34, .44, slD) * (1. - smoothstep(.58, .68, slD));
    c = mix(c, dkc, deck);

    // --- glass: frames then panes -------------------------------------------
    float fW = clamp(smoothstep(-.005, .007, sdWS(p) + .018) - smoothstep(-.005, .007, sdWS(p)), 0., 1.) * topC;
    float iW = smoothstep(-.005, .007, sdWS(p)) * topC;
    c = mix(c, trimShader(n, p, v, .3), fW);
    c = mix(c, glassShader(p, n, v, 0.), iW);

    float fR = clamp(smoothstep(-.005, .007, sdRW(p) + .018) - smoothstep(-.005, .007, sdRW(p)), 0., 1.) * smoothstep(.12, .30, n.y);
    float iR = smoothstep(-.005, .007, sdRW(p)) * smoothstep(.12, .30, n.y);
    c = mix(c, trimShader(n, p, v, .3), fR);
    c = mix(c, glassShader(p, n, v, 1.), iR);

    float sg = sdSG(p);
    float iS = smoothstep(-.006, .007, sg) * sideC;
    float fS = clamp(smoothstep(-.006, .007, sg + .018) - iS, 0., 1.) * sideC;
    c = mix(c, trimShader(n, p, v, .3), fS);
    c = mix(c, glassShader(p, n, v, 0.), iS);
    float bpill = (1. - smoothstep(.010, .021, abs(p.z + .405 + .05 * (p.y - .93)))) * iS;
    c = mix(c, trimShader(n, p, v, .5), bpill);

    // --- round headlamps with DRL ring + projector --------------------------
    if (p.z > 1.84 && ax > .42) {
        vec3 hc = vec3(ax - .585, p.y - .655, p.z - 1.955);
        float q = length(vec3(hc.x / .118, hc.y / .105, hc.z / .112));
        float house = 1. - smoothstep(.95, 1.04, q);
        float lens = 1. - smoothstep(.74, .84, q);
        float drl = smoothstep(.42, .48, q) * (1. - smoothstep(.60, .68, q));
        float proj = 1. - smoothstep(.22, .40, q);
        if (house > .001) {
            c = mix(c, trimShader(n, p, v, .4), house);
            vec3 gl = glassShader(p, n, v, 0.) * 1.35 + vec3(.07, .09, .12) * (.6 + .5 * sin(hc.x * 180.));
            gl += vec3(.20, .23, .25) * smoothstep(.62, .70, q) * (1. - smoothstep(.74, .80, q));
            c = mix(c, gl, lens);
            float ang = atan(hc.y, hc.x);
            c = mix(c, vec3(1.08, 1.04, .92) * (1.22 + .16 * sin(ang * 14.)), drl * .95);
            c = mix(c, vec3(1.32, 1.24, 1.04), proj * .95);
        }
    }

    // --- front intakes -------------------------------------------------------
    float fr = smoothstep(.32, .55, n.z) * smoothstep(2.02, 2.05, p.z);
    if (fr > .001) {
        float ic1 = softBox(vec2(p.x, p.y - .305), vec2(.29, .085), .040, .005);
        float ic2 = softBox(vec2(ax - .555, p.y - .292), vec2(.095, .070), .030, .005);
        float icm = max(ic1, ic2) * fr;
        vec3 b = trimShader(n, p, v, .25);
        float sl = fract(p.y * 26.);
        b += vec3(.035, .05, .06) * smoothstep(.48, .55, sl) * (1. - smoothstep(.66, .73, sl));
        c = mix(c, b, icm);
    }

    // --- tail strip, housing and bumper vents --------------------------------
    float rearF = smoothstep(.15, .45, -n.z) * (1. - smoothstep(-2.12, -2.05, p.z));
    if (rearF > .001) {
        float th = softBox(vec2(p.x, p.y - .738), vec2(.655, .058), .035, .008);
        float ts = softBox(vec2(p.x, p.y - .738), vec2(.600, .027), .020, .006);
        vec3 red = vec3(1.28, .15, .10) * (.78 + .15 * sin(p.x * 55.));
        red += vec3(.5, .25, .15) * exp(-pow((p.y - .738) * 28., 2.)) * .8;
        c = mix(c, trimShader(n, p, v, .35), th * rearF);
        c = mix(c, red, ts * rearF);
        float rv = softBox(vec2(ax - .34, p.y - .33), vec2(.115, .050), .022, .006);
        vec3 rvc = trimShader(n, p, v, .2);
        float slR = fract((p.y - .33) * 30.);
        rvc += vec3(.03, .045, .055) * smoothstep(.45, .55, slR) * (1. - smoothstep(.68, .78, slR));
        c = mix(c, rvc, rv * rearF);
        // deck seam and rear bumper shut line
        float dseam2 = (1. - smoothstep(.004, .010, abs(p.z + 1.385))) * topC;
        float pseam = (1. - smoothstep(.004, .010, abs(p.y - .485))) * rearF;
        c = mix(c, vec3(.02, .15, .20), max(dseam2, pseam) * .55);

        // subtle warm/cool sheen strokes on the deck and tail panel
        c += vec3(.02, .05, .06) * smoothstep(.55, .9, texture(wash, p.xz * .6).g) * rearF * .6;
    }

    return c;
}

// ------------------------------------------------------------ environment --
vec3 envFloor(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    vec3 cb = texture(cobble, z.xz * .40).rgb;
    vec3 w = texture(wash, z.xz * .60).rgb;
    vec3 lit = vec3(.28, .32, .48);
    vec2 fc = pos.xz;
    vec2 dA = fc - lampA.xz; float r2A = dot(dA, dA) + lampA.y * lampA.y;
    vec2 dB = fc - lampB.xz; float r2B = dot(dB, dB) + lampB.y * lampB.y;
    vec2 dC = fc - lampC.xz; float r2C = dot(dC, dC) + lampC.y * lampC.y;
    lit += WARM * (2.8 / (1. + .12 * r2A) + 2.8 / (1. + .12 * r2B) + 1.6 / (1. + .10 * r2C));
    // painterly reflections of the lanterns streaking across the cobbles
    float refA = exp(-pow((fc.x - lampA.x) * 1.9, 2.)) * exp(-abs(fc.y - lampA.z) * .16);
    float refB = exp(-pow((fc.x - lampB.x) * 1.9, 2.)) * exp(-abs(fc.y - lampB.z) * .16);
    lit += WARM * (.85 * refA + .85 * refB);
    // car contact shadow and soft spread in world space
    float sd = length(vec2(pos.x / 1.06, (pos.z - .03) / 2.38));
    float sh = 1. - .80 * smoothstep(1.32, .60, sd);
    float spr = 1. - .28 * smoothstep(1.95, .5, length(vec2((pos.x - .22) / 1.5, (pos.z + .1) / 2.8)));
    lit *= sh * spr;
    vec3 c = cb * lit * (.80 + .42 * w.b) * (.82 + .32 * lum(w) * 2. - .16);
    c += vec3(.02, .15, .19) * exp(-sd * sd * 1.5) * .45 * (1. - .6 * exp(-pow((pos.x / .6), 2.)));
    c += vec3(.20, .29, .46) * smoothstep(.55, .92, w.g) * .30;
    return c;
}

float winSd(vec2 q) {
    float x = q.x, y = q.y;
    float wx = abs(x);
    if (y < 2.02) return min(.42 - wx, y - 1.26);
    return .42 - length(vec2(x, y - 2.02));
}

vec3 envWall(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    float x = z.x, y = z.y;
    vec3 st = texture(stucco, vec2(x * .115, y * .13)).rgb;
    vec3 w = texture(wash, vec2(x * .07, y * .07)).rgb;
    float p1 = 1. / (1. + .55 * (pow(x - 1.30, 2.) + pow(y - 2.16, 2.)));
    float p2 = 1. / (1. + .55 * (pow(x + 1.30, 2.) + pow(y - 2.16, 2.)));
    vec3 lit = vec3(.30, .32, .50) + WARM * (2.1 * p1 + 2.1 * p2);
    lit *= mix(1., .60, smoothstep(2.6, 3.36, y));
    lit *= mix(.68, 1., smoothstep(0., .55, y));
    vec3 c = st * lit * (.82 + .36 * lum(w) * 2. - .16);

    // glowing arched window in the central pier
    float ws = winSd(z.xy);
    float wIn = smoothstep(-.008, .008, ws);
    float wOut = smoothstep(-.008, .008, ws + .055);
    float wFrame = clamp(wOut - wIn, 0., 1.);
    vec3 fr = vec3(.11, .065, .042) * (.5 + lit * 1.1);
    c = mix(c, fr, wFrame);
    vec3 wm = texture(wash, vec2(x * .9, y * .6) + .2).rgb;
    vec3 pane = mix(vec3(1.16, .62, .25), vec3(1.46, 1.05, .56), sat(.22 + .74 * exp(-(x * x * .9 + (y - 1.74) * (y - 1.74) * .50))));
    pane *= .66 + .58 * wm.r;
    // small potted plants silhouetted on the sill
    float vase = 1. - smoothstep(.070, .102, length(vec2(abs(x) - .255, (y - 1.46) * 1.12)));
    vase += .7 * (1. - smoothstep(.045, .075, length(vec2(abs(x) - .33, (y - 1.38) * 1.2))));
    float vmask = sat(vase) * wIn * smoothstep(1.54, 1.40, y) * (.55 + .45 * wm.g);
    pane = mix(pane, vec3(.15, .28, .10) * (.55 + 1.6 * wm.g), vmask * .88);
    float mull = max(1. - smoothstep(.006, .015, abs(x)),
                 max(1. - smoothstep(.006, .015, abs(y - 1.66)),
                     1. - smoothstep(.006, .015, abs(y - 2.02))));
    pane = mix(pane, vec3(.22, .11, .05), mull * .85);
    c = mix(c, pane, wIn);
    // warm spill around the window
    c += WARM * .36 * exp(-max(-ws, 0.) * 2.4) * smoothstep(1.2, 0., abs(x));

    // painted ivy: dense clusters at the corners and over the door posts
    vec3 lv = texture(leaf, vec2(x * .19, y * .20)).rgb;
    float cluster = 0.;
    cluster += 1. - smoothstep(0., 1.7, length(vec2(x + 6.4, (y - 2.3) * .9)));
    cluster += 1. - smoothstep(0., 1.5, length(vec2(x - 6.6, (y - 2.5) * .9)));
    cluster += .85 * (1. - smoothstep(0., 1.05, length(vec2(x + 1.12, (y - 3.05) * .8))));
    cluster += .85 * (1. - smoothstep(0., 1.05, length(vec2(x - 1.12, (y - 3.05) * .8))));
    cluster += 1.1 * (1. - smoothstep(0., 1.7, length(vec2(x + 8.0, (y - 1.3) * .7))));
    cluster += .8 * (1. - smoothstep(0., 1.3, length(vec2(x - 8.2, (y - 1.7) * .7))));
    float ivy = smoothstep(.19, .40, lv.g) * sat(cluster * 1.5) * (1. - wIn);
    vec3 leafC = lv * (.45 + .95 * lit) * (.8 + .4 * lum(w) * 2. - .16);
    c = mix(c, leafC, sat(ivy) * .92);
    return c;
}

vec3 envDoor(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    float x = z.x, y = z.y;
    vec3 wd = texture(wood, vec2(x * .25, y * .115)).rgb;
    vec3 w = texture(wash, vec2(x * .11, y * .11)).rgb;
    float p1 = 1. / (1. + .50 * (pow(x - 1.30, 2.) + pow(y - 2.16, 2.)));
    float p2 = 1. / (1. + .50 * (pow(x + 1.30, 2.) + pow(y - 2.16, 2.)));
    vec3 lit = vec3(.26, .26, .40) + WARM * (1.55 * p1 + 1.55 * p2);
    lit *= mix(.72, 1., smoothstep(.24, .95, y));
    vec3 c = wd * lit * (.85 + .45 * lum(w) * 2. - .15) * 1.15;
    float s = sign(x);
    float seam = 1. - smoothstep(.010, .024, abs(x - s * 3.085));
    float rail1 = 1. - smoothstep(.016, .032, abs(y - .72 + .015 * sin(x * 2.)));
    float rail2 = 1. - smoothstep(.016, .032, abs(y - 1.92));
    float kick = 1. - smoothstep(.30, .37, y);
    float ironm = max(max(seam, rail1), rail2);
    c = mix(c, vec3(.055, .048, .06) * (.7 + lit * 1.1), ironm * .85);
    c = mix(c, vec3(.06, .052, .065) * (.6 + lit * .9), kick * .82);
    // little warm rivets along the rails
    vec2 g = vec2(x * 9.0, y * 9.0);
    float riv = smoothstep(.16, .05, length(fract(g) - .5)) * (1. - smoothstep(.02, .09, abs(fract(y * 0.56 + .1) - .5)));
    c += HOT * .35 * riv * (lit.r);
    return c;
}

vec3 envBeam(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    vec3 wd = texture(wood, z.xz * .35 + z.y * .2).rgb;
    vec3 w = texture(wash, z.xz * .3 + z.y * .25).rgb;
    vec3 lit = vec3(.32, .27, .38)
             + WARM * (.55 / (1. + .5 * (pow(z.x - 1.3, 2.) + pow(z.y - 2.16, 2.)))
                     + .55 / (1. + .5 * (pow(z.x + 1.3, 2.) + pow(z.y - 2.16, 2.))));
    return wd * lit * (.8 + .5 * lum(w) * 2. - .15) * 1.5 + vec3(.06, .035, .02) * lum(w) * 1.2;
}

vec3 envLantern(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    float cx = z.x > 0. ? 1.30 : -1.30;
    vec3 d = z - vec3(cx, 2.16, -4.15);
    float core = exp(-dot(d.xz, d.xz) * 26.);
    vec3 c = mix(vec3(1.16, .60, .24), vec3(1.42, 1.08, .60), sat(.30 + .70 * core));
    c *= .88 + .24 * sat(.5 + d.y * 1.2);
    float mull = 1. - smoothstep(.005, .015, abs(d.y));
    c = mix(c, vec3(.16, .07, .03), mull * .85);
    c += vec3(.35, .25, .12) * core;
    return c;
}

vec3 envLeaf(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    vec3 nz = rotYInv(n, envRot);
    vec3 lv = triMap(leaf, z, nz, .85);
    vec3 w = triMap(wash, z, nz, .7);
    vec3 nn = normalize(n);
    vec3 lit = vec3(.25, .30, .44);
    vec3 acc = vec3(0.);
    vec3 ds = lampA - pos; float a2 = dot(ds, ds);
    acc += WARM * clamp((dot(nn, ds * inversesqrt(a2)) + .5) / 1.5, 0., 1.) * (2.2 / (1. + .09 * a2));
    ds = lampB - pos; a2 = dot(ds, ds);
    acc += WARM * clamp((dot(nn, ds * inversesqrt(a2)) + .5) / 1.5, 0., 1.) * (2.2 / (1. + .09 * a2));
    ds = lampC - pos; a2 = dot(ds, ds);
    acc += WARM * clamp((dot(nn, ds * inversesqrt(a2)) + .5) / 1.5, 0., 1.) * (1.6 / (1. + .09 * a2));
    lit += acc;
    vec3 c = lv * lit * (.75 + .5 * lum(w) * 2. - .15) * 1.35;
    c *= mix(.5, 1., smoothstep(.05, .22, lv.g));
    return c;
}

vec3 envPot(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    vec3 w = texture(wash, z.xz * .9 + z.y * .7).rgb;
    vec3 base = mix(vec3(.42, .16, .08), vec3(.78, .36, .19), sat(.25 + lum(w) * 1.2));
    vec2 d1 = z.xy - vec2(1.30, 2.16), d2 = z.xy - vec2(-1.30, 2.16);
    vec3 lit = vec3(.34, .28, .40) + WARM * (1.3 / (1. + .6 * dot(d1, d1)) + 1.3 / (1. + .6 * dot(d2, d2)));
    return base * lit * (.72 + .45 * smoothstep(0., .42, z.y));
}

vec3 envSky(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    float x = z.x, y = z.y;
    float h = sat(y / 12.);
    vec3 sky = mix(vec3(.44, .20, .26), vec3(.07, .075, .20), smoothstep(0., .30, h));
    sky = mix(sky, vec3(.018, .028, .085), smoothstep(.22, .75, h));
    vec3 w = texture(wash, vec2(x * .032 + .2, y * .045 + .1)).rgb;
    sky += (w - .5) * vec3(.24, .17, .20);
    sky += vec3(.42, .20, .13) * exp(-pow((y - 2.7) * .32, 2.)) * .5;

    vec2 g = vec2(x, y) * 1.35;
    vec2 gi = floor(g), gf = fract(g) - .5;
    float hh = hast(gi);
    float star = step(.978, hh) * smoothstep(.20, .02, length(gf)) * smoothstep(3.9, 5.2, y);
    sky += vec3(.95, .95, 1.0) * star * 1.5;

    vec2 mq = vec2(3.2, 6.6);
    float md = length((vec2(x, y) - mq) * vec2(1., 1.06));
    sky += vec3(.34, .30, .36) * exp(-md * md * .22) * .55;
    vec3 m2 = texture(wash, vec2(x, y) * .13 + vec2(.37, .21)).rgb;
    vec3 moon = mix(vec3(.98, .94, .82), vec3(.76, .70, .58), sat((w.g - .34) * 2.2)) * (.86 + .22 * m2.g);
    sky = mix(sky, moon, smoothstep(.56, .51, md));
    // a thin dark crescent shadow and two soft craters keep the moon painted
    sky -= vec3(.16, .14, .12) * smoothstep(.56, .51, md) * smoothstep(.42, .12, length((vec2(x, y) - mq - vec2(.16, .10)) * vec2(1., 1.3)));

    float hill = 3.55 + .45 * sin(x * .55 + .8) + .28 * sin(x * 1.9 - 1.1)
               + .55 * exp(-pow((x - 6.2) / .9, 2.)) + .75 * exp(-pow((x + 2.2) / .55, 2.))
               + .50 * exp(-pow((x - 9.0) / .7, 2.));
    float sil = smoothstep(hill + .18, hill - .18, y);
    vec2 wg = vec2(x * .55, y * .75);
    vec2 wi = floor(wg);
    float wh = hast(wi + vec2(7., 3.));
    float wdot = smoothstep(.45, .1, length(fract(wg) - .5)) * step(.90, wh) * sil * smoothstep(.15, .4, hill - y);
    sky = mix(sky, vec3(.035, .040, .085), sil * .92);
    sky += vec3(1.1, .66, .30) * wdot * .9;
    return sky;
}

vec3 envStone(vec3 n, vec3 v) {
    vec3 z = rotYInv(pos, envRot);
    vec3 cb = texture(cobble, vec2(z.x * .42, z.y * .30)).rgb;
    float p1 = 1. / (1. + .6 * (pow(z.x - 1.3, 2.) + pow(z.y - 1.8, 2.)));
    float p2 = 1. / (1. + .6 * (pow(z.x + 1.3, 2.) + pow(z.y - 1.8, 2.)));
    vec3 lit = vec3(.28, .28, .42) + WARM * (1.2 * p1 + 1.2 * p2);
    return cb * lit * (.7 + .4 * smoothstep(0., .28, z.y));
}

// ------------------------------------------------------------------- entry --
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id == 20) { c = carBody(n, v); return -1; }
    if (id == 21) { c = glassShader(pos, n, v, 0.); return -1; }
    if (id == 22) { c = rubberShader(c, n, pos, v); return -1; }
    if (id == 23) { c = trimShader(n, pos, v, .35); return -1; }
    if (id == 24) { c = chromeShader(c, n, pos, v); return -1; }
    if (id == 25) { c = vec3(1.20, 1.10, .90); return -1; }
    if (id == 26) { c = vec3(1.30, .15, .10); return -1; }
    if (id == 27) { c = paintShader(vec3(.95, .62, .05), n, pos, v, .85, 1.0); return -1; }
    if (id == 28) { c = paintShader(vec3(.085, .090, .105), n, pos, v, .9, .8); return -1; }
    if (id == 29) { c = chromeShader(vec3(.50, .53, .58), n, pos, v) * .85; return -1; }
    if (id == 41) { c = paintShader(TURQ, n, pos, v, 1.0, 1.0); return -1; }

    if (id == 30) { c = envFloor(n, v); return -1; }
    if (id == 31) { c = envWall(n, v); return -1; }
    if (id == 32) { c = envDoor(n, v); return -1; }
    if (id == 33) { c = envBeam(n, v); return -1; }
    if (id == 34) { c = envLantern(n, v); return -1; }
    if (id == 35) { c = envLeaf(n, v); return -1; }
    if (id == 36) { c = envPot(n, v); return -1; }
    if (id == 37) {
        vec3 z = rotYInv(pos, envRot);
        float gl = 1. / (1. + 1.2 * (pow(z.x - 1.30, 2.) + pow(z.y - 2.10, 2.)))
                 + 1. / (1. + 1.2 * (pow(z.x + 1.30, 2.) + pow(z.y - 2.10, 2.)));
        c = trimShader(n, pos, v, .35) * 1.3 + WARM * .16 * gl;
        return -1;
    }
    if (id == 38) { c = vec3(1.36, 1.10, .68) * (.9 + .25 * sat(n.y * .5 + .5)); return -1; }
    if (id == 39) { c = envSky(n, v); return -1; }
    if (id == 40) { c = envStone(n, v); return -1; }
    return 0;
}
