// Neutral clay lighting for car/preview.py only. Not part of the film look.
uniform sampler2D key;

int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id == 60) {
        vec3 keyDir = normalize(vec3(-.38, .82, .55));
        vec3 fillDir = normalize(vec3(.62, .25, .42));
        float k = max(0., dot(n, keyDir));
        float f = max(0., dot(n, fillDir));
        vec3 h = normalize(keyDir + v);
        c *= .30 + .62 * k + .16 * f;
        c += .07 * pow(max(0., dot(n, h)), 24.);
        return -1;
    }
    return 0;
}
