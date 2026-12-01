import * as THREE from 'three';

/* ============================================================================
   tank3d · how a tank's dead zone works
   deterministic: every frame is a pure function of t
   ========================================================================== */

const W = 1080, H = 1920;
const INK = '#F2F6FF', DIM = '#8B99B4', FAINT = '#5A6780';
const CYAN = '#4CD7F0', AMBER = '#FFC24B', WARN = '#FF7A57';

/* ---- geometry constants (also reported by __audit) ---- */
const TRUN = 2.28;                          // trunnion height, m
const DEPR = 10.0 * Math.PI / 180;          // max gun depression
const SLOPE = 7.82 * Math.PI / 180;          // hill the tank sits on, shot 8-9
const CREST_Z = -3.6;                       // where the plateau ends
const deadR = TRUN / Math.tan(DEPR);        // ~12.93 m on flat ground
const crestR = TRUN / Math.tan(DEPR - SLOPE); // ~59.9 m down the slope

/* ---- deterministic rng ---- */
function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

const glc = document.getElementById('gl');
const uic = document.getElementById('ui');
const renderer = new THREE.WebGLRenderer({ canvas: glc, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.22;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const TL = await (await fetch('./timeline.json')).json();
const SHOTS = TL.shots;

const ctx = uic.getContext('2d');
uic.width = W; uic.height = H;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x060a12);
scene.fog = new THREE.FogExp2(0x060a12, 0.0125);

const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 600);

const hemi = new THREE.HemisphereLight(0xa8c6ff, 0x1a1712, 1.9); scene.add(hemi);
const key = new THREE.DirectionalLight(0xffeccd, 3.9);
key.position.set(9, 14, 7); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -26; key.shadow.camera.right = 26;
key.shadow.camera.top = 26; key.shadow.camera.bottom = -26;
key.shadow.camera.near = 1; key.shadow.camera.far = 70;
key.shadow.bias = -0.0006;
key.shadow.normalBias = 0.02;
scene.add(key);
const rim = new THREE.DirectionalLight(0x5ab8ff, 2.0); rim.position.set(-10, 5, -12); scene.add(rim);
const fill = new THREE.DirectionalLight(0xffb070, 0.55); fill.position.set(-4, 2, 12); scene.add(fill);

/* ---------------- helpers ---------------- */
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = {
  out: t => 1 - Math.pow(1 - t, 3),
  inOut: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  soft: t => 1 - Math.pow(1 - t, 2),
};
const pr = (u, a, b, fn = ease.out) => fn(clamp((u - a) / (b - a)));

/* ---------------- materials ---------------- */
const matHull = new THREE.MeshStandardMaterial({ color: 0x6d7252, roughness: 0.72, metalness: 0.22 });
const matHullDark = new THREE.MeshStandardMaterial({ color: 0x565b41, roughness: 0.8, metalness: 0.2 });
const matTrack = new THREE.MeshStandardMaterial({ color: 0x24261f, roughness: 0.95, metalness: 0.35 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0x3a3d35, roughness: 0.45, metalness: 0.8 });
const matGun = new THREE.MeshStandardMaterial({ color: 0x45483a, roughness: 0.55, metalness: 0.6 });

/* ---------------- sky dome ---------------- */
{
  const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 24),
    new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      vertexShader: `varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
      fragmentShader: `varying vec3 vP;
        void main(){
          float h = normalize(vP).y;
          vec3 top = vec3(0.013, 0.021, 0.036);
          vec3 mid = vec3(0.034, 0.052, 0.078);
          vec3 low = vec3(0.019, 0.027, 0.041);
          vec3 c = mix(mid, top, smoothstep(0.02, 0.55, h));
          c = mix(c, low, smoothstep(0.09, -0.06, h));
          gl_FragColor = vec4(c, 1.0);
        }`,
    }));
  scene.add(sky);
}

/* ---------------- starfield / dust ---------------- */
{
  const rnd = mulberry32(20261130);
  const g = new THREE.BufferGeometry();
  const n = 700, p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const r = 90 + rnd() * 90;
    const th = rnd() * Math.PI * 2, ph = Math.acos(2 * rnd() - 1);
    p[i * 3] = r * Math.sin(ph) * Math.cos(th);
    p[i * 3 + 1] = Math.abs(r * Math.cos(ph)) * 0.5;
    p[i * 3 + 2] = r * Math.sin(ph) * Math.sin(th);
  }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  scene.add(new THREE.Points(g, new THREE.PointsMaterial({
    color: 0x93aacf, size: 0.9, sizeAttenuation: true, transparent: true, opacity: 0.5, fog: false })));
}

/* ================= TANK ================= */
function profile(pts, width, mat) {
  // pts: [[z,y], ...] side silhouette, forward = -z. Extruded across x.
  const shape = new THREE.Shape();
  pts.forEach(([z, y], i) => { const u = -z; i ? shape.lineTo(u, y) : shape.moveTo(u, y); });
  shape.closePath();
  const g = new THREE.ExtrudeGeometry(shape, { depth: width, bevelEnabled: false });
  g.translate(0, 0, -width / 2);
  g.rotateY(Math.PI / 2);
  const m = new THREE.Mesh(g, mat);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

function makeTank() {
  const tank = new THREE.Group();

  // ---- hull ----
  const hull = profile([
    [3.22, 0.86], [-2.80, 0.86], [-3.30, 1.30], [-2.34, 1.86], [2.36, 1.95], [3.22, 1.60],
  ], 3.02, matHull);
  tank.add(hull);

  // hull side strips (skirt) + fenders
  for (const sx of [-1, 1]) {
    const skirt = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.62, 6.2), matHullDark);
    skirt.position.set(sx * 2.19, 1.16, 0.1); skirt.castShadow = true; tank.add(skirt);
    const fender = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.06, 6.9), matHullDark);
    fender.position.set(sx * 1.86, 1.5, 0); fender.castShadow = true; tank.add(fender);
    // track
    const belt = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.94, 6.9), matTrack);
    belt.position.set(sx * 1.86, 0.47, 0); belt.castShadow = true; belt.receiveShadow = true; tank.add(belt);
    // road wheels
    for (let i = 0; i < 6; i++) {
      const z = -2.55 + i * 1.02;
      const r = i === 0 || i === 5 ? 0.44 : 0.39;
      const w = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.14, 20), matSteel);
      w.rotation.z = Math.PI / 2;
      w.position.set(sx * 2.2, r, z); w.castShadow = true; tank.add(w);
      const hub = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.42, r * 0.42, 0.17, 14), matHullDark);
      hub.rotation.z = Math.PI / 2; hub.position.set(sx * 2.22, r, z); tank.add(hub);
    }
    // return rollers
    for (let i = 0; i < 2; i++) {
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.12, 12), matSteel);
      w.rotation.z = Math.PI / 2;
      w.position.set(sx * 2.2, 0.92, -0.5 + i * 1.4); tank.add(w);
    }
  }

  // rear plate details
  const exh = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.34, 0.3), matSteel);
  exh.position.set(0, 1.42, 3.24); exh.castShadow = true; tank.add(exh);
  const tow = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.1, 0.16), matSteel);
  tow.position.set(0, 0.92, 3.2); tank.add(tow);

  // headlights
  for (const sx of [-1, 1]) {
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.1, 12),
      new THREE.MeshStandardMaterial({ color: 0xb9c7d8, emissive: 0x24303f, roughness: 0.3 }));
    l.rotation.x = Math.PI / 2; l.position.set(sx * 1.05, 1.62, -3.2); tank.add(l);
  }

  // ---- turret ----
  const turret = new THREE.Group();
  const tbody = profile([
    [1.58, 1.95], [-1.14, 1.95], [-1.62, 2.30], [-1.20, 2.86], [1.12, 2.86], [1.62, 2.56],
  ], 2.48, matHull);
  turret.add(tbody);

  // bustle rack
  const rack = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.5, 0.42), matHullDark);
  rack.position.set(0, 2.62, 1.72); rack.castShadow = true; turret.add(rack);

  // cupola + hatches
  const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.40, 0.26, 18), matHullDark);
  cup.position.set(0.52, 2.98, 0.5); cup.castShadow = true; turret.add(cup);
  const hatch1 = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.06, 18), matSteel);
  hatch1.position.set(0.52, 3.13, 0.5); turret.add(hatch1);
  const hatch2 = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.29, 0.06, 18), matSteel);
  hatch2.position.set(-0.58, 2.9, 0.42); turret.add(hatch2);

  // smoke launchers
  for (const sx of [-1, 1]) {
    for (let i = 0; i < 3; i++) {
      const s = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.3, 8), matSteel);
      s.rotation.x = 1.2;
      s.position.set(sx * 1.06, 2.5 + i * 0.02, -0.5 - i * 0.13); turret.add(s);
    }
  }

  // antenna
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.008, 1.5, 5), matSteel);
  ant.position.set(1.0, 3.6, 1.2); ant.rotation.z = 0.08; turret.add(ant);

  // ---- gun ----
  const gun = new THREE.Group();
  gun.position.set(0, TRUN, -1.28);

  const mantlet = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.74, 0.62), matHullDark);
  mantlet.position.set(0, 0, 0.16); mantlet.castShadow = true; gun.add(mantlet);

  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.115, 4.4, 16), matGun);
  barrel.rotation.x = Math.PI / 2; barrel.position.set(0, 0, -2.05);
  barrel.castShadow = true; gun.add(barrel);

  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.165, 1.7, 16), matHullDark);
  sleeve.rotation.x = Math.PI / 2; sleeve.position.set(0, 0, -1.35);
  sleeve.castShadow = true; gun.add(sleeve);

  const brake = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.30, 0.55), matGun);
  brake.position.set(0, 0, -4.05); brake.castShadow = true; gun.add(brake);
  const bore = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.04, 12),
    new THREE.MeshBasicMaterial({ color: 0x05070c }));
  bore.rotation.x = Math.PI / 2; bore.position.set(0, 0, -4.33); gun.add(bore);

  turret.add(gun);
  turret.position.set(0, 0, -0.2);
  tank.add(turret);
  tank.userData = { turret, gun };
  return tank;
}

/* ================= GROUND ================= */
function flatGround() {
  const g = new THREE.Group();
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(900, 900),
    new THREE.MeshStandardMaterial({ color: 0x121a26, roughness: 0.97, metalness: 0.05 }));
  plane.rotation.x = -Math.PI / 2; plane.receiveShadow = true;
  g.add(plane);
  const grid = new THREE.GridHelper(900, 360, 0x27415f, 0x18293c);
  grid.position.y = 0.012;
  grid.material.transparent = true; grid.material.opacity = 0.45;
  g.add(grid);
  // coarse 10 m grid, brighter
  const grid2 = new THREE.GridHelper(200, 20, 0x3a6c96, 0x2b4d6c);
  grid2.position.y = 0.02;
  grid2.material.transparent = true; grid2.material.opacity = 0.5;
  g.add(grid2);
  return g;
}

const groundYFlat = () => 0;
const groundYCrest = (z) => (z >= CREST_Z ? 0 : (z - CREST_Z) * Math.tan(SLOPE));

function crestGround() {
  const g = new THREE.Group();
  const geo = new THREE.PlaneGeometry(700, 700, 200, 200);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const z = -pos.getY(i);                 // plane local y -> world -z after rotation
    pos.setZ(i, groundYCrest(z));
  }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
    color: 0x121a26, roughness: 0.97, metalness: 0.05 }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true;
  g.add(m);

  // grid that follows the slope: lines along z, and rings
  const lineMat = new THREE.LineBasicMaterial({ color: 0x2b4d6c, transparent: true, opacity: 0.45 });
  for (let x = -60; x <= 60; x += 5) {
    const pts = [];
    for (let z = -90; z <= 30; z += 2) pts.push(new THREE.Vector3(x, groundYCrest(z) + 0.02, z));
    g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), lineMat));
  }
  for (let z = -90; z <= 30; z += 5) {
    const pts = [];
    for (let x = -60; x <= 60; x += 2) pts.push(new THREE.Vector3(x, groundYCrest(z) + 0.02, z));
    g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), lineMat));
  }
  // crest edge: the line where the plateau breaks into the slope
  const edge = [];
  for (let x = -70; x <= 70; x += 1) edge.push(new THREE.Vector3(x, 0.03, CREST_Z));
  const edgeLine = new THREE.Line(new THREE.BufferGeometry().setFromPoints(edge),
    new THREE.LineBasicMaterial({ color: 0x6fd6f0, transparent: true, opacity: 0.4 }));
  g.add(edgeLine);
  const edgeGlow = new THREE.Mesh(new THREE.PlaneGeometry(140, 0.7),
    new THREE.MeshBasicMaterial({ color: 0x6fd6f0, transparent: true, opacity: 0.10,
      depthWrite: false, blending: THREE.AdditiveBlending }));
  edgeGlow.rotation.x = -Math.PI / 2;
  edgeGlow.position.set(0, 0.02, CREST_Z);
  g.add(edgeGlow);
  return g;
}

/* ================= DEAD-ZONE VISUAL ================= */
function shootRay(phi, dep, gy) {
  const dx = Math.sin(phi) * Math.cos(dep);
  const dy = -Math.sin(dep);
  const dz = -Math.cos(phi) * Math.cos(dep);
  for (let s = 0.4; s < 260; s += 0.12) {
    const y = TRUN + dy * s, z = dz * s;
    if (y <= gy(z)) return new THREE.Vector3(dx * s, TRUN + dy * s, z);
  }
  return new THREE.Vector3(dx * 260, TRUN + dy * 260, dz * 260);
}

function makeViz(gy, n = 168) {
  const g = new THREE.Group();
  const pts = [];
  for (let i = 0; i < n; i++) pts.push(shootRay((i / n) * Math.PI * 2, DEPR, gy));

  // ring: tube through the marched loop
  const curve = new THREE.CatmullRomCurve3(pts, true, 'catmullrom', 0.5);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 320, 0.11, 8, true),
    new THREE.MeshBasicMaterial({ color: AMBER, transparent: true, opacity: 0.95 }));
  g.add(tube);

  // ground fill (flat sets only)
  const fillPos = [];
  const cy = gy(0) + 0.03;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    fillPos.push(0, cy, 0, a.x, gy(a.z) + 0.03, a.z, b.x, gy(b.z) + 0.03, b.z);
  }
  const fg = new THREE.BufferGeometry();
  fg.setAttribute('position', new THREE.Float32BufferAttribute(fillPos, 3));
  const fillMesh = new THREE.Mesh(fg, new THREE.MeshBasicMaterial({
    color: AMBER, transparent: true, opacity: 0.07, side: THREE.DoubleSide,
    depthWrite: false, blending: THREE.AdditiveBlending }));
  g.add(fillMesh);

  // cone shell: apex at the trunnion, out to the limit loop
  const conePos = [];
  const apex = new THREE.Vector3(0, TRUN, 0);
  const inner = (q, k) => new THREE.Vector3().lerpVectors(apex, q, k);
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const ia = inner(a, 0.20), ib = inner(b, 0.20);   // start the shell outside the hull
    conePos.push(ia.x, ia.y, ia.z, a.x, a.y, a.z, b.x, b.y, b.z);
    conePos.push(ia.x, ia.y, ia.z, b.x, b.y, b.z, ib.x, ib.y, ib.z);
  }
  const cg = new THREE.BufferGeometry();
  cg.setAttribute('position', new THREE.Float32BufferAttribute(conePos, 3));
  const cone = new THREE.Mesh(cg, new THREE.MeshBasicMaterial({
    color: AMBER, transparent: true, opacity: 0.10, side: THREE.DoubleSide,
    depthWrite: false, blending: THREE.AdditiveBlending }));
  g.add(cone);

  // radial rays every 15 deg
  const rayPts = [];
  for (let i = 0; i < n; i += 7) {
    const p = pts[i];
    rayPts.push(apex.clone(), new THREE.Vector3(p.x, p.y, p.z));
  }
  const rays = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(rayPts),
    new THREE.LineBasicMaterial({ color: AMBER, transparent: true, opacity: 0.30 }));
  g.add(rays);

  g.userData = { tube, fillMesh, cone, rays };
  return g;
}

/* ================= WORLDS ================= */
const worlds = {};

{
  // flat world (field + ring sets)
  const w = new THREE.Group();
  w.add(flatGround());
  const tank = makeTank();
  w.add(tank);
  const viz = makeViz(groundYFlat);
  w.add(viz);

  // impact marker on the gun's own azimuth
  const marker = new THREE.Group();
  const mr = new THREE.Mesh(new THREE.RingGeometry(1.05, 1.45, 56),
    new THREE.MeshBasicMaterial({ color: AMBER, transparent: true, opacity: 0.9, side: THREE.DoubleSide }));
  mr.rotation.x = -Math.PI / 2; mr.position.y = 0.04; marker.add(mr);
  const md = new THREE.Mesh(new THREE.CircleGeometry(0.2, 20),
    new THREE.MeshBasicMaterial({ color: 0xFFF0C8 }));
  md.rotation.x = -Math.PI / 2; md.position.y = 0.05; marker.add(md);
  const mbeam = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 2.2, 8),
    new THREE.MeshBasicMaterial({ color: AMBER, transparent: true, opacity: 0.22, depthWrite: false }));
  mbeam.position.y = 1.1; marker.add(mbeam);
  const mdot = new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 10),
    new THREE.MeshBasicMaterial({ color: 0xFFE7B0 }));
  mdot.position.y = 2.2; marker.add(mdot);
  // ground shadow of the marker beam
  const mshadow = new THREE.Mesh(new THREE.CircleGeometry(1.9, 40),
    new THREE.MeshBasicMaterial({ color: 0x2a1f0a, transparent: true, opacity: 0.0 }));
  marker.add(mshadow);
  marker.position.set(0, 0, -deadR);
  marker.visible = false;
  w.add(marker);

  // the gun's own line of sight, from the muzzle to where it meets the ground
  const trace = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(0, TRUN - Math.sin(DEPR) * 5.55, -1.28 - Math.cos(DEPR) * 5.55),
      new THREE.Vector3(0, 0.03, -deadR)]),
    new THREE.LineDashedMaterial({ color: AMBER, transparent: true, opacity: 0.5,
      dashSize: 0.35, gapSize: 0.28 }));
  trace.computeLineDistances();
  trace.visible = false;
  w.add(trace);

  // a close-in target for the hook: an object inside the dead ring the gun
  // cannot bear on
  const target = new THREE.Group();
  const crateMat = new THREE.MeshStandardMaterial({ color: 0x7d7f76, roughness: 0.92, metalness: 0.05 });
  const crate = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.95, 1.15), crateMat);
  crate.position.y = 0.475; crate.castShadow = true; crate.receiveShadow = true; target.add(crate);
  const lid = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.1, 1.25), matHullDark);
  lid.position.y = 0.99; lid.castShadow = true; target.add(lid);
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.5, 8),
    new THREE.MeshBasicMaterial({ color: AMBER, transparent: true, opacity: 0.55 }));
  post.position.y = 1.75; target.add(post);
  const dotT = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 10),
    new THREE.MeshBasicMaterial({ color: 0xFFE7B0 }));
  dotT.position.y = 2.5; target.add(dotT);
  target.position.set(4.6, 0, -1.4);
  target.rotation.y = 0.35;
  target.visible = false;
  w.add(target);

  // level reference line from the trunnion (shot 2)
  const levelGroup = new THREE.Group();
  const level = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(0, TRUN, 0), new THREE.Vector3(0, TRUN, -9.5)]),
    new THREE.LineDashedMaterial({ color: CYAN, transparent: true, opacity: 0.55,
      dashSize: 0.42, gapSize: 0.3 }));
  level.computeLineDistances();
  levelGroup.add(level);
  const arc = new THREE.Mesh(new THREE.TorusGeometry(4.0, 0.035, 6, 40, DEPR),
    new THREE.MeshBasicMaterial({ color: CYAN, transparent: true, opacity: 0.7 }));
  arc.rotation.y = Math.PI / 2;
  arc.rotation.z = -Math.PI / 2;
  arc.position.set(0, TRUN, 0);
  levelGroup.add(arc);
  levelGroup.visible = false;
  w.add(levelGroup);

  w.userData = { tank, viz, marker, levelGroup, trace, target };
  worlds.field = w;
  worlds.ring = w;
  scene.add(w);
}

{
  // crest world
  const w = new THREE.Group();
  w.add(crestGround());
  const tank = makeTank();
  tank.position.y = 0;
  w.add(tank);
  const viz = makeViz(groundYCrest);
  w.add(viz);
  w.userData = { tank, viz };
  w.visible = false;
  worlds.crest = w;
  scene.add(w);
}

/* ---------------- camera presets ---------------- */
function shotCamera(sh, u, t) {
  const wob = (f = 1, sp = 0.4) => [Math.sin(t * sp + 1.3) * 0.20 * f, Math.sin(t * sp * 0.77) * 0.10 * f];
  let pos, look, fov = 36;
  switch (sh.cam) {
    case 'intro_low': {
      const a = 0.55 + u * 0.28;
      pos = [Math.sin(a) * 31, 2.3 + Math.sin(a * 2) * 0.3, Math.cos(a) * 31];
      look = [0, 1.05, -0.3]; fov = 38; break;
    }
    case 'gun_side': {
      const k = pr(u, 0, 1);
      pos = [lerp(44.0, 42.0, k), 2.4, lerp(1.0, -1.0, k)];
      look = [0, 2.05, lerp(-2.0, -2.4, k)]; fov = 26; break;
    }
    case 'cone_side': {
      const a = -0.62 + u * 0.20;
      pos = [Math.sin(a) * 30, 7.6, Math.cos(a) * 30];
      look = [0, 0.9, -4.5]; fov = 40; break;
    }
    case 'impact_orbit': {
      const a = 0.95 + u * 0.26;
      const rr = lerp(16.6, 15.0, pr(u, 0, 1, ease.inOut));
      pos = [Math.sin(a) * rr, 11.5 - u * 0.9, Math.cos(a) * rr + 8.0];
      look = [0, 0.2, -6.0]; fov = 46; break;
    }
    case 'ring_high': {
      const a = 2.3 + u * 0.18;
      pos = [Math.sin(a) * 5.0, 38.0, Math.cos(a) * 5.0 + 4.0];
      look = [0, -0.6, -1.0]; fov = 54; break;
    }
    case 'ring_orbit': {
      const a = 0.4 + u * 1.55;
      pos = [Math.sin(a) * 27, 11.0, Math.cos(a) * 27];
      look = [0, 0.1, 0]; fov = 44; break;
    }
    case 'turret_turn': {
      const a = -1.75 + u * 0.45;
      pos = [Math.sin(a) * 29, 6.0, Math.cos(a) * 29];
      look = [0, 1.8, -1.5]; fov = 42; break;
    }
    case 'crest_side': {
      const k = pr(u, 0, 1);
      pos = [lerp(26.5, 25.0, k), 3.4, lerp(-22.0, -20.5, k)];
      look = [0, 2.55, 0]; fov = 32; break;
    }
    case 'crest_orbit': {
      const a = 0.18 + u * 0.34;
      pos = [Math.sin(a) * 33.0, 19.0, Math.cos(a) * 33.0];
      look = [0, -9.0, -20.0]; fov = 52; break;
    }
    case 'payoff_push': {
      const k = pr(u, 0, 1, ease.inOut);
      pos = [lerp(14.0, 7.0, k), lerp(16.0, 9.5, k), lerp(-30.0, -19.0, k)];
      look = [0, lerp(1.3, 1.6, k), -2.0]; fov = lerp(44, 40, k); break;
    }
    default: pos = [0, 3, 8]; look = [0, 0, 0];
  }
  const d = wob(sh.set === 'field' ? 0.5 : 0.9, 0.33);
  pos = [pos[0] + d[0], pos[1] + d[1], pos[2]];
  // compositional lift: aim a little under the subject so it sits above the captions
  const dist = Math.hypot(pos[0] - look[0], pos[1] - look[1], pos[2] - look[2]);
  look = [look[0], look[1] - 0.05 * dist, look[2]];
  return { pos, look, fov };
}

/* ---------------- per-shot update ---------------- */
const VIS = {
  //                ring  fill   cone  rays   level  marker
  intro_low:        [0,    0,     0,    0,     0,     0],
  gun_side:         [0,    0,     0,    0,     1,     0],
  cone_side:        [0.7,  0,     1,    1,     0,     0],
  impact_orbit:     [0.9,  0.7,   0.5,  0.5,   0,     1],
  ring_high:        [1,    1,     0.25, 0.4,   0,     0],
  ring_orbit:       [1,    1,     0.35, 0.6,   0,     0],
  turret_turn:      [1,    1,     0.25, 0.0,   0,     0],
  crest_side:       [0.9,  0,     0.7,  1,     0,     0],
  crest_orbit:      [1,    0,     0.5,  1,     0,     0],
  payoff_push:      [0.8,  0.5,   0.3,  0.3,   0,     0],
};

function updateShot(sh, u, t) {
  const isCrest = sh.set === 'crest';
  worlds.field.visible = !isCrest;
  worlds.crest.visible = isCrest;
  const w = isCrest ? worlds.crest : worlds.field;
  const { tank, viz } = w.userData;

  // prop: gun held at max depression everywhere except the intro beat
  const dep = sh.cam === 'intro_low' ? 0.02 : DEPR;
  tank.userData.gun.rotation.x = -dep;

  // turret traverse in the traverse shot
  tank.userData.turret.rotation.y = sh.cam === 'turret_turn' ? -pr(u, 0.05, 0.95, ease.inOut) * Math.PI : 0;

  const v = (VIS[sh.cam] || [0, 0, 0, 0, 0, 0]).slice();
  if (sh.cam === 'intro_low') v[0] = pr(u, 0.50, 0.92) * 0.9;
  const fade = Math.min(pr(u, 0, 0.22), 1 - pr(u, 0.95, 1.0) * 0.6);
  viz.userData.tube.material.opacity = 0.95 * v[0] * fade;
  viz.userData.tube.visible = v[0] > 0;
  viz.userData.fillMesh.material.opacity = 0.075 * v[1] * fade;
  viz.userData.fillMesh.visible = v[1] > 0;
  viz.userData.cone.material.opacity = 0.13 * v[2] * fade;
  viz.userData.cone.visible = v[2] > 0;
  viz.userData.rays.material.opacity = 0.32 * v[3] * fade;
  viz.userData.rays.visible = v[3] > 0;

  if (w === worlds.field) {
    w.userData.marker.visible = v[5] > 0;
    w.userData.trace.visible = v[5] > 0;
    w.userData.marker.scale.setScalar(1 + 0.06 * Math.sin(t * 4));
    w.userData.target.visible = sh.cam === 'intro_low';
    w.userData.levelGroup.visible = v[4] > 0;
    if (v[4] > 0) {
      const k = pr(u, 0.02, 0.5);
      w.userData.levelGroup.children[1].scale.setScalar(lerp(0.8, 1.0, k));
    }
  }
}

/* ---------------- overlay ---------------- */
const T = (s, x, y, o = {}) => {
  const { size = 40, w = 500, color = INK, align = 'left', base = 'alphabetic',
          track = 0, alpha = 1, fam = 'Inter', style = '' } = o;
  if (alpha <= 0.002) return;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.fillStyle = color;
  ctx.textAlign = align;
  ctx.textBaseline = base;
  ctx.letterSpacing = track + 'px';
  ctx.font = `${style} ${w} ${size}px "${fam}"`.trim();
  ctx.fillText(s, x, y);
  ctx.restore();
};
const measure = (s, o = {}) => {
  const { size = 40, w = 500, track = 0, fam = 'Inter' } = o;
  ctx.save(); ctx.letterSpacing = track + 'px';
  ctx.font = `${w} ${size}px "${fam}"`;
  const r = ctx.measureText(s).width; ctx.restore(); return r;
};
const fitSize = (s, maxW, size, o = {}) => {
  const wd = measure(s, { ...o, size });
  return wd > maxW ? Math.floor(size * maxW / wd) : size;
};

const CAP = { size: 112, maxW: 1005, y: 1268, fam: 'Inter Display', weight: 800 };

let grainTile = null;
function buildGrain() {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d');
  const img = g.createImageData(256, 256);
  const rnd = mulberry32(778899);
  for (let i = 0; i < img.data.length; i += 4) {
    const v = 118 + rnd() * 132;
    img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
    img.data[i + 3] = 13 + rnd() * 15;
  }
  g.putImageData(img, 0, 0);
  grainTile = c;
}
buildGrain();

function drawOverlay(sh, u, idx, t) {
  ctx.clearRect(0, 0, W, H);

  // top chrome
  ctx.fillStyle = 'rgba(140,165,210,0.16)';
  ctx.fillRect(84, 150, W - 168, 1);
  ctx.fillStyle = AMBER;
  ctx.beginPath(); ctx.arc(96, 118, 5, 0, Math.PI * 2); ctx.fill();
  T('TANK', 112, 126, { size: 26, w: 700, color: DIM, track: 5 });
  T('HOW THE DEAD ZONE WORKS', 112 + measure('TANK', { size: 26, w: 700, track: 5 }) + 16, 126,
    { size: 26, w: 500, color: FAINT, track: 5 });
  T(String(idx + 1).padStart(2, '0') + ' / ' + String(SHOTS.length).padStart(2, '0'),
    W - 96, 126, { size: 26, w: 500, color: FAINT, fam: 'DejaVu Sans Mono', align: 'right', track: 2 });

  {
    const n = SHOTS.length, y = 176, x0 = 84, x1 = W - 84, gap = 8;
    const wSeg = (x1 - x0 - gap * (n - 1)) / n;
    for (let i = 0; i < n; i++) {
      ctx.fillStyle = i < idx ? 'rgba(255,194,75,0.55)'
        : i === idx ? 'rgba(255,194,75,0.95)' : 'rgba(140,165,210,0.20)';
      ctx.fillRect(x0 + i * (wSeg + gap), y, wSeg, 3);
    }
  }

  // shot label
  if (sh.label) {
    const a = pr(u, 0.04, 0.30);
    const size = fitSize(sh.label, 700, 66, { w: 800, track: 1 });
    T(sh.label, 84, 288 + (1 - a) * 18, { size, w: 800, color: AMBER, alpha: a, track: 1 });
  }

  // readout strip (lower third)
  if (sh.ro && sh.ro.length) {
    const a = pr(u, 0.10, 0.40);
    ctx.save();
    ctx.globalAlpha = a;
    const scrim = ctx.createLinearGradient(0, 1320, 0, 1580);
    scrim.addColorStop(0, 'rgba(5,9,16,0)');
    scrim.addColorStop(0.45, 'rgba(5,9,16,0.52)');
    scrim.addColorStop(1, 'rgba(5,9,16,0.28)');
    ctx.fillStyle = scrim;
    ctx.fillRect(0, 1320, W, 260);
    ctx.fillStyle = 'rgba(140,165,210,0.16)';
    ctx.fillRect(84, 1372, W - 168, 1);
    ctx.fillRect(W / 2 - 1, 1386, 1, 130);
    sh.ro.slice(0, 2).forEach(([lab, val], i) => {
      const x = i === 0 ? 84 : W / 2 + 28;
      T(lab, x, 1414, { size: 22, w: 600, color: FAINT, track: 4 });
      T(val, x, 1484, { size: 54, w: 700, color: i === 0 ? INK : AMBER, fam: 'DejaVu Sans Mono', track: 0 });
    });
    ctx.restore();
  }

  // caption pool: a soft elliptical shade under the words, so white type keeps
  // its contrast over lit ground and over the amber ring alike
  ctx.save();
  ctx.translate(W / 2, CAP.y - 30);
  ctx.scale(1, 0.25);
  const pool = ctx.createRadialGradient(0, 0, 60, 0, 0, 720);
  pool.addColorStop(0, 'rgba(3,6,11,0.80)');
  pool.addColorStop(0.60, 'rgba(3,6,11,0.72)');
  pool.addColorStop(0.86, 'rgba(3,6,11,0.30)');
  pool.addColorStop(1, 'rgba(3,6,11,0)');
  ctx.fillStyle = pool;
  ctx.fillRect(-W, -900, 2 * W, 1800);
  ctx.restore();

  // captions: 2-4 words, white, shadow not outline
  const capY = CAP.y;
  for (const c of sh.chunks) {
    if (t >= c.t0 - 0.02 && t <= c.t1 + 0.06) {
      const size = fitSize(c.w, CAP.maxW, CAP.size, { w: CAP.weight, fam: CAP.fam });
      ctx.save();
      ctx.font = `${CAP.weight} ${size}px "${CAP.fam}"`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'alphabetic';
      ctx.shadowColor = 'rgba(2,4,9,0.92)';
      ctx.shadowBlur = 26;
      ctx.shadowOffsetY = 4;
      ctx.fillStyle = INK;
      ctx.fillText(c.w, W / 2, capY);
      ctx.shadowBlur = 12;
      ctx.fillText(c.w, W / 2, capY);
      ctx.restore();
      break;
    }
  }

  // footer strip
  ctx.save();
  ctx.fillStyle = 'rgba(140,165,210,0.16)';
  ctx.fillRect(84, 1596, W - 168, 1);
  T('DEAD ZONE  ·  GUN DEPRESSION', 84, 1640, { size: 20, w: 600, color: FAINT, track: 4 });
  const tc = Math.floor(t);
  const tt = 'T+ 00:' + String(tc).padStart(2, '0') + '.' + String(Math.floor((t - tc) * 10));
  T(tt, W - 96, 1640, { size: 20, w: 500, color: FAINT, fam: 'DejaVu Sans Mono', align: 'right', track: 2 });
  ctx.restore();

  // footer
  ctx.fillStyle = 'rgba(140,165,210,0.18)';
  ctx.fillRect(0, H - 8, W, 8);
  ctx.fillStyle = AMBER;
  ctx.fillRect(0, H - 8, W * clamp(t / TL.total), 8);

  // grain
  if (grainTile) {
    const pat = ctx.createPattern(grainTile, 'repeat');
    ctx.save();
    ctx.globalAlpha = 0.5;
    ctx.translate(-(t * 61) % 256, -(t * 97) % 256);
    ctx.fillStyle = pat;
    ctx.fillRect(0, 0, W + 256, H + 256);
    ctx.restore();
  }

  // vignette
  const vg = ctx.createRadialGradient(W / 2, H * 0.46, H * 0.26, W / 2, H * 0.5, H * 0.8);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(3,5,10,0.62)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);
}

/* ---------------- frame ---------------- */
function shotAt(t) {
  let i = 0;
  for (let k = 0; k < SHOTS.length; k++) if (t >= SHOTS[k].start - 1e-6) i = k;
  const sh = SHOTS[i];
  const u = clamp((t - sh.start) / sh.dur);
  return { sh, u, i };
}

const Q = new URLSearchParams(location.search);
const QCAM = Q.get('cam') ? Q.get('cam').split(',').map(Number) : null;
const QLOOK = Q.get('look') ? Q.get('look').split(',').map(Number) : null;
const QFOV = Q.get('fov') ? Number(Q.get('fov')) : null;

function shoot(t) {
  const { sh, u, i } = shotAt(t);
  updateShot(sh, u, t);
  const c = shotCamera(sh, u, t);
  if (QCAM) c.pos = QCAM;
  if (QLOOK) c.look = QLOOK;
  if (QFOV) c.fov = QFOV;
  camera.position.set(c.pos[0], c.pos[1], c.pos[2]);
  camera.fov = c.fov; camera.updateProjectionMatrix();
  camera.lookAt(c.look[0], c.look[1], c.look[2]);
  renderer.render(scene, camera);
  drawOverlay(sh, u, i, t);
}

/* ---------------- audit (gate input) ---------------- */
window.__audit = () => {
  const out = {
    w: W, h: H, total: TL.total, fps: TL.fps, speed: TL.speed,
    geom: { trun: TRUN, depDeg: +(DEPR * 180 / Math.PI).toFixed(2),
            slopeDeg: +(SLOPE * 180 / Math.PI).toFixed(2),
            deadR: +deadR.toFixed(2), crestR: +crestR.toFixed(2) },
    shots: [], contrast: [], words: 0,
  };
  // caption metrics (font is loaded by now)
  for (const sh of SHOTS) {
    const vis = VIS[sh.cam] || [0, 0, 0, 0, 0, 0];
    const rec = { id: sh.id, dur: sh.dur, set: sh.set, label: sh.label, cam: sh.cam,
                  words: sh.text.trim().split(/\s+/).length, chunks: [],
                  objects: { tank: true, turret: true, gun: true, ring: vis[0] > 0,
                             cone: vis[2] > 0, marker: vis[5] > 0,
                             slope: sh.set === 'crest' } };
    out.words += rec.words;
    for (const c of sh.chunks) {
      const size = fitSize(c.w, CAP.maxW, CAP.size, { w: CAP.weight, fam: CAP.fam });
      ctx.save();
      ctx.font = `${CAP.weight} ${size}px "${CAP.fam}"`;
      const m = ctx.measureText(c.w);
      const capH = ctx.measureText('H').actualBoundingBoxAscent;
      ctx.restore();
      rec.chunks.push({
        w: c.w, nwords: c.w.trim().split(/\s+/).length,
        size, width: +m.width.toFixed(1),
        capH: +capH.toFixed(1), capPct: +(100 * capH / H).toFixed(2),
        x0: +((W - m.width) / 2).toFixed(1), x1: +((W + m.width) / 2).toFixed(1),
        dur: +(c.t1 - c.t0).toFixed(3),
      });
    }
    out.shots.push(rec);
  }
  // caption contrast: composite both canvases, then sample the background that
  // actually sits next to each visible caption card
  const lum = (r, g, b) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const comp = document.createElement('canvas');
  comp.width = W; comp.height = H;
  const cc = comp.getContext('2d', { willReadFrequently: true });
  const inkLum = lum(0xF2, 0xF6, 0xFF);
  for (let i = 0; i < SHOTS.length; i++) {
    const sh = SHOTS[i];
    const tMid = sh.start + sh.dur * 0.55;
    shoot(tMid);
    cc.clearRect(0, 0, W, H);
    cc.drawImage(glc, 0, 0);
    cc.drawImage(uic, 0, 0);
    // the card on screen at this instant
    const vis = sh.chunks.find(c => tMid >= c.t0 && tMid <= c.t1) || sh.chunks[0];
    const size = fitSize(vis.w, CAP.maxW, CAP.size, { w: CAP.weight, fam: CAP.fam });
    ctx.save(); ctx.font = `${CAP.weight} ${size}px "${CAP.fam}"`;
    const wid = ctx.measureText(vis.w).width; ctx.restore();
    const x0 = (W - wid) / 2 - 18, x1 = (W + wid) / 2 + 18;
    let worst = 0;
    for (let y = CAP.y - 78; y <= CAP.y + 14; y += 6) {
      for (let x = 60; x <= W - 60; x += 11) {
        if (x > x0 && x < x1) continue;
        const d = cc.getImageData(x, y, 1, 1).data;
        worst = Math.max(worst, lum(d[0], d[1], d[2]));
      }
    }
    out.contrast.push({ id: sh.id, card: vis.w, bgLum: +worst.toFixed(4),
                        contrast: +((inkLum + 0.05) / (worst + 0.05)).toFixed(2) });
  }
  return out;
};

window.__ready = { w: W, h: H, shots: SHOTS.length, total: TL.total,
                  deadR: +deadR.toFixed(2), crestR: +crestR.toFixed(2) };
window.__shoot = shoot;
shoot(0);
