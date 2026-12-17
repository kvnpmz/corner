// Style test: one painted tag (20), stock Part 15 map `tex`, soft warm key + cool shade.
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id == 20) {
        vec3 m = mapAt(tex, uv * 1.35);
        vec3 l = normalize(vec3(-.46, .72, .52));
        vec3 f = normalize(vec3(.62, .30, -.58));
        float key = clamp(dot(n, l) * .62 + .38, 0., 1.);
        float fill = clamp(dot(n, f) * .50 + .50, 0., 1.);
        vec3 base = c * (.72 + .56 * m);
        vec3 light = vec3(1.02, .72, .46) * key * 1.20
                   + vec3(.24, .27, .44) * fill * .78
                   + vec3(.11, .095, .12);
        vec3 h = normalize(l + v);
        float sp = pow(max(dot(n, h), 0.), 13.);
        c = base * light + vec3(1., .80, .54) * sp * .22 * (.35 + key);
        return -1;
    }
    return 0;
}
