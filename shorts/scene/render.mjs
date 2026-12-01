import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const params = new URLSearchParams(location.search);
const LOOK_URL = params.get('look');
const LOOK = await (await fetch(LOOK_URL)).json();
const W = LOOK.format.width, H = LOOK.format.height;
const DRAFT = !!LOOK.draft;
const QUAL = LOOK.quality || {};
const SHADOWS = QUAL.shadows !== false && !DRAFT;

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas,
  antialias: QUAL.antialias !== false && !DRAFT, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
renderer.shadowMap.enabled = SHADOWS;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
const bg = document.createElement('canvas'); bg.width = 8; bg.height = 256;
const g2 = bg.getContext('2d');
const grad = g2.createLinearGradient(0, 0, 0, 256);
grad.addColorStop(0.0, '#101827'); grad.addColorStop(0.25, '#0d1422');
grad.addColorStop(0.45, '#0b1220'); grad.addColorStop(1.0, '#0b1220');
g2.fillStyle = grad; g2.fillRect(0, 0, 8, 256);
const bgTex = new THREE.CanvasTexture(bg); bgTex.colorSpace = THREE.SRGBColorSpace;
scene.background = bgTex;

const camera = new THREE.PerspectiveCamera(36, W / H, 0.02, 200);

const L = LOOK.light;
const hemi = new THREE.HemisphereLight(0xc6d8ff, 0x161c2e, L.hemi); scene.add(hemi);
const key = new THREE.DirectionalLight(0xfff2e2, L.key);
key.position.set(2.6, 4.2, 3.0); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0006;
scene.add(key);
const fill = new THREE.DirectionalLight(0xa4bcff, L.fill);
fill.position.set(-3.4, 2.0, 1.4); scene.add(fill);
const rim = new THREE.DirectionalLight(0xa8c8ff, L.rim);
rim.position.set(-1.2, 2.4, -3.6); scene.add(rim);

const F = LOOK.floor;
const fc = document.createElement('canvas'); fc.width = fc.height = 512;
const fx = fc.getContext('2d');
const fg = fx.createRadialGradient(256, 256, 0, 256, 256, 256);
fg.addColorStop(0.00, '#2a334d'); fg.addColorStop(0.22, '#212a41');
fg.addColorStop(0.45, '#182034'); fg.addColorStop(0.70, '#111828');
fg.addColorStop(1.00, '#0b1220');
fx.fillStyle = fg; fx.fillRect(0, 0, 512, 512);
const floorTex = new THREE.CanvasTexture(fc); floorTex.colorSpace = THREE.SRGBColorSpace;
const floor = new THREE.Mesh(new THREE.CircleGeometry(60, 128),
  new THREE.MeshStandardMaterial({ map: floorTex, color: new THREE.Color(F.colour),
    roughness: F.roughness ?? 0.85, metalness: F.metalness ?? 0.0 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const grid = new THREE.GridHelper(20, 20, 0x2c3a5c, 0x1a2338);
grid.material.transparent = true; grid.material.opacity = 0.38;
grid.position.y = 0.004; scene.add(grid);
scene.fog = new THREE.Fog(0x0b1220, 5.0, 12.0);

let U = 1, K = 1, heroH = 1, supTop = 1;
let ACTORS = [];
const heroT = new THREE.Vector3(0, 0.5, 0);
const supT = new THREE.Vector3(-2.45, 0.7, -0.95);
const midT = new THREE.Vector3(-0.6, 0.55, -0.3);

const loader = new GLTFLoader();
const load = (u) => new Promise((res, rej) => loader.load(u, res, undefined, (e) => rej(String(e))));
function seat(obj) {
  const box = new THREE.Box3().setFromObject(obj);
  const size = box.getSize(new THREE.Vector3());
  const c = box.getCenter(new THREE.Vector3());
  obj.position.set(-c.x, -box.min.y, -c.z);
  return { size };
}

let hs = { size: new THREE.Vector3(1.6, 1.6, 1.6) };
window.__ready = (async () => {
  if (LOOK.models.hero) {
    const heroG = await load('/assets/' + LOOK.models.hero + '/' + LOOK.models.hero + '.gltf');
    const hero = heroG.scene;
    hs = seat(hero);
    U = Math.max(hs.size.x, hs.size.y, hs.size.z) || 1;
    heroH = hs.size.y;
    hero.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    scene.add(hero);
    heroT.set(0, heroH * 0.5, 0);
    K = U;
  } else {
    const pts = (LOOK.actors || []).flatMap((a) => a.path || []);
    const c = pts.reduce((v, p2) => v.add(new THREE.Vector3(p2[0], 0, p2[2])),
                         new THREE.Vector3()).multiplyScalar(1 / Math.max(pts.length, 1));
    const R = pts.reduce((m, p2) => Math.max(m, Math.hypot(p2[0] - c.x, p2[2] - c.z)), 1);
    K = Math.max(0.5, R / 3);
    window.__sceneR = R;
    heroH = 1.6;
    heroT.set(c.x, 0.8, c.z);
  }

  if (LOOK.models.support) {
    const supG = await load('/assets/' + LOOK.models.support + '/' + LOOK.models.support + '.gltf');
    const sup = supG.scene;
    const ss = seat(sup);
    const wantH = heroH * 1.18;
    sup.scale.setScalar(wantH / (ss.size.y || 1));
    sup.position.set(supT.x, 0, supT.z);
    sup.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    scene.add(sup);
    supTop = wantH;
    supT.set(-2.45, wantH * 0.6, -0.95);
  }
  midT.copy(heroT).lerp(supT, 0.4);

  key.target.position.copy(midT); scene.add(key.target);
  const sc = key.shadow.camera;
  sc.left = -3 * U; sc.right = 3 * U; sc.top = 3 * U; sc.bottom = -3 * U;
  sc.near = 0.1; sc.far = 16 * U; sc.updateProjectionMatrix();
  scene.fog.near = 5.0 * U; scene.fog.far = 12.0 * U;
  floor.scale.setScalar(U);
  grid.scale.setScalar(Math.max(0.5, U * 0.5));

  if (LOOK.road) {
    const rw = LOOK.road.width || 6.0, rl = (window.__sceneR || U) * 14;
    const road = new THREE.Mesh(new THREE.PlaneGeometry(rw, rl),
      new THREE.MeshStandardMaterial({ color: LOOK.road.colour || 0x33383f, roughness: 0.95 }));
    road.rotation.x = -Math.PI / 2;
    if (LOOK.road.angle) road.rotation.z = LOOK.road.angle;
    road.position.y = 0.003;
    road.receiveShadow = true;
    scene.add(road);
  }
  buildProps(LOOK.props || []);
  ACTORS = [];
  for (const a of (LOOK.actors || [])) ACTORS.push(await buildActor(a));
  const R = window.__sceneR || U;
  if (!LOOK.models.hero) {
    floor.scale.setScalar(R * 6);
    const sc2 = key.shadow.camera;
    sc2.left = -3 * R; sc2.right = 3 * R; sc2.top = 3 * R; sc2.bottom = -3 * R;
    sc2.near = 0.1; sc2.far = 60 * R; sc2.updateProjectionMatrix();
  }
  if (!LOOK.models.hero && ACTORS.length) {
    const c = new THREE.Vector3();
    ACTORS.forEach((A) => { c.add(A.holder.position); });
    c.multiplyScalar(1 / ACTORS.length);
    heroT.set(c.x, 0.9, c.z);
    supT.copy(heroT); midT.copy(heroT);
  }
  return { r: U, size: [hs.size.x, hs.size.y, hs.size.z], w: W, h: H };
})();

function MAT(c, r = 0.75) {
  return new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0.05, flatShading: true });
}

function part(g, w, h, d, c, x = 0, y = 0, z = 0, r = 0.75) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), MAT(c, r));
  m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true;
  g.add(m);
  return m;
}

function wheel(g, r, w, x, y, z) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, w, 10), MAT(0x14161a, 0.9));
  m.rotation.z = Math.PI / 2;
  m.position.set(x, y, z);
  m.castShadow = true;
  g.add(m);
}

function makeTank(color = 0x6f7d3f) {
  const g = new THREE.Group();
  part(g, 1.9, 0.55, 3.4, color, 0, 0.62, 0);
  part(g, 0.42, 0.42, 3.5, 0x232323, -0.74, 0.21, 0);
  part(g, 0.42, 0.42, 3.5, 0x232323, 0.74, 0.21, 0);
  part(g, 1.25, 0.42, 1.55, color, 0, 1.10, 0.1);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.11, 2.1, 10), MAT(0x5c6634, 0.6));
  bar.rotation.x = Math.PI / 2;
  bar.position.set(0, 1.14, 1.55);
  bar.castShadow = true;
  g.add(bar);
  part(g, 0.2, 0.34, 0.2, 0x3a3f24, -0.45, 1.44, -0.5);
  return g;
}

function makeCar(color = 0xb43a2f) {
  const g = new THREE.Group();
  part(g, 1.85, 0.5, 3.9, color, 0, 0.62, 0, 0.55);
  part(g, 1.6, 0.44, 1.9, 0x1d2733, 0, 1.05, -0.15, 0.3);
  part(g, 1.5, 0.12, 0.14, 0xffe9b0, 0, 0.66, 1.96, 0.4);
  part(g, 1.5, 0.10, 0.12, 0x8a1d1d, 0, 0.66, -1.96, 0.4);
  for (const sx of [-1, 1]) for (const sz of [-1.28, 1.28]) wheel(g, 0.34, 0.24, sx * 0.86, 0.34, sz);
  return g;
}

function makeHuman(color = 0x2f6f9f, skin = 0xd9a884) {
  const g = new THREE.Group();
  const rig = {};
  const hips = new THREE.Group(); hips.position.y = 0.92; g.add(hips); rig.hips = hips;
  const torso = new THREE.Group(); torso.position.y = 0.12; hips.add(torso); rig.torso = torso;
  const chest = new THREE.Mesh(new THREE.CapsuleGeometry(0.23, 0.46, 4, 8), MAT(color, 0.8));
  chest.position.y = 0.18; chest.castShadow = true; torso.add(chest);
  const head = new THREE.Group(); head.position.y = 0.64; torso.add(head); rig.head = head;
  const skull = new THREE.Mesh(new THREE.IcosahedronGeometry(0.17, 0), MAT(skin, 0.85));
  skull.position.y = 0.06; skull.castShadow = true; head.add(skull);

  function limb(parent, y, x, radius, len, mat) {
    const root = new THREE.Group(); root.position.set(x, y, 0); parent.add(root);
    const upper = new THREE.Mesh(new THREE.CapsuleGeometry(radius, len, 4, 8), mat);
    upper.position.y = -len * 0.5; upper.castShadow = true; root.add(upper);
    const mid = new THREE.Group(); mid.position.y = -len; root.add(mid);
    const lower = new THREE.Mesh(new THREE.CapsuleGeometry(radius * 0.88, len, 4, 8), mat);
    lower.position.y = -len * 0.5; lower.castShadow = true; mid.add(lower);
    const tip = new THREE.Group(); tip.position.y = -len; mid.add(tip);
    return { root, mid, tip };
  }
  const armL = limb(torso, 0.5, -0.3, 0.065, 0.26, MAT(color, 0.8));
  const armR = limb(torso, 0.5, 0.3, 0.065, 0.26, MAT(color, 0.8));
  rig.armL = armL.root; rig.elbowL = armL.mid;
  rig.armR = armR.root; rig.elbowR = armR.mid;
  const hand = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.12, 0.1), MAT(skin, 0.85));
  hand.castShadow = true; armR.tip.add(hand);
  const legL = limb(hips, -0.02, -0.13, 0.08, 0.34, MAT(0x232733, 0.85));
  const legR = limb(hips, -0.02, 0.13, 0.08, 0.34, MAT(0x232733, 0.85));
  rig.legL = legL.root; rig.kneeL = legL.mid;
  rig.legR = legR.root; rig.kneeR = legR.mid;
  for (const foot of [legL.tip, legR.tip]) {
    const f = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.09, 0.28), MAT(0x1b1f29, 0.9));
    f.position.z = 0.06; f.castShadow = true; foot.add(f);
  }

  const rifle = new THREE.Group(); rifle.position.y = 0.02; armR.tip.add(rifle);
  const stock = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.1, 0.42), MAT(0x3a3f2a, 0.7));
  stock.position.z = 0.12; rifle.add(stock);
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.026, 0.62, 8), MAT(0x22262b, 0.6));
  barrel.rotation.x = Math.PI / 2; barrel.position.z = 0.62; rifle.add(barrel);
  const flash = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.28, 8),
    new THREE.MeshBasicMaterial({ color: 0xffd46a }));
  flash.rotation.x = Math.PI / 2; flash.position.z = 0.98; flash.visible = false;
  rifle.add(flash);
  rig.rifle = rifle; rig.flash = flash;
  g.userData.rig = rig;
  return g;
}

const POSE_SET = {
  stand: {hips: 0.92, torso: 0.0, head: 0.0, armL: 0.02, armR: 0.02,
          elbowL: -0.18, elbowR: -0.18, legL: 0.0, legR: 0.0,
          kneeL: 0.06, kneeR: 0.06},
  crouch: {hips: 0.6, torso: 0.34, head: -0.2, armL: -0.25, armR: 0.15,
           elbowL: -0.5, elbowR: -0.45, legL: 1.05, legR: 1.0,
           kneeL: -1.9, kneeR: -1.85},
  kneel: {hips: 0.48, torso: 0.22, head: -0.12, armL: -0.2, armR: 0.1,
          elbowL: -0.5, elbowR: -0.45, legL: 1.35, legR: -0.35,
          kneeL: -2.25, kneeR: -1.45},
  aim_up: {hips: 0.9, torso: -0.06, head: 0.06, armL: -1.28, armR: -1.45,
           elbowL: -1.05, elbowR: -0.16, legL: 0.12, legR: -0.08,
           kneeL: -0.16, kneeR: -0.08},
  shoot: {hips: 0.88, torso: -0.16, head: 0.1, armL: -1.24, armR: -1.56,
          elbowL: -1.0, elbowR: -0.08, legL: 0.16, legR: -0.1,
          kneeL: -0.2, kneeR: -0.1}
};

function setPose(rig, pose, flashOn = false) {
  if (!rig) return;
  const p = POSE_SET[pose] || POSE_SET.stand;
  rig.hips.position.y = p.hips;
  rig.torso.rotation.x = p.torso;
  rig.head.rotation.x = p.head;
  rig.armL.rotation.x = p.armL; rig.armL.rotation.z = 0.07;
  rig.armR.rotation.x = p.armR; rig.armR.rotation.z = -0.07;
  rig.elbowL.rotation.x = p.elbowL;
  rig.elbowR.rotation.x = p.elbowR;
  rig.legL.rotation.x = p.legL; rig.legR.rotation.x = p.legR;
  rig.kneeL.rotation.x = p.kneeL; rig.kneeR.rotation.x = p.kneeR;
  rig.flash.visible = !!flashOn;
}

async function buildActor(a) {
  let g;
  if (a.kind === 'glb') {
    const id = a.id || a.model;
    if (!id) throw new Error('actor glb needs id');
    const gltf = await load('/assets/' + id + '/' + id + '.gltf');
    g = gltf.scene;
    const s = seat(g);
    const want = (a.height || 2.0) / (s.size.y || 1);
    g.scale.multiplyScalar(want);
    g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  } else if (a.kind === 'tank') g = makeTank(a.color);
  else if (a.kind === 'car') g = makeCar(a.color);
  else if (a.kind === 'human') g = makeHuman(a.color);
  else throw new Error('unknown actor kind ' + a.kind);
  const pts = (a.path || []).map((p) => new THREE.Vector3(p[0], p[1], p[2]));
  if (pts.length < 2) throw new Error('actor path needs 2 points');
  const curve = new THREE.CatmullRomCurve3(pts, !!a.loop, 'centripetal', 0.5);
  const holder = new THREE.Group();
  holder.add(g);
  if (a.scale) holder.scale.setScalar(a.scale);
  scene.add(holder);
  return { holder, curve, a, rig: g.userData.rig || null };
}

function buildProps(specs) {
  for (const p of specs || []) {
    const kind = p.kind || 'marker';
    const at = p.at || [0, 0];
    const sz = p.size || [1, 1, 1];
    let node;
    if (kind === 'cover' || kind === 'barrier') {
      node = new THREE.Mesh(new THREE.BoxGeometry(sz[0], sz[1], sz[2]),
        MAT(kind === 'cover' ? 0x4a5266 : 0x3b4356, 0.9));
      node.position.set(at[0], sz[1] * 0.5, at[1]);
    } else if (kind === 'target') {
      node = new THREE.Group();
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, sz[1], 8),
        MAT(0x6b6250, 0.85));
      post.position.y = sz[1] * 0.5;
      const board = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.07, 20),
        MAT(0xb8a98a, 0.8));
      board.rotation.x = Math.PI / 2;
      board.position.y = sz[1] * 0.78;
      const dot = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.075, 16),
        MAT(0xa23a2f, 0.7));
      dot.rotation.x = Math.PI / 2;
      dot.position.set(0, sz[1] * 0.78, 0.01);
      node.add(post, board, dot);
      node.position.set(at[0], 0.004, at[1]);
    } else {
      node = new THREE.Mesh(new THREE.RingGeometry(sz[0] * 0.7, sz[0], 32),
        new THREE.MeshBasicMaterial({ color: 0x3f7fbf, side: THREE.DoubleSide,
          transparent: true, opacity: 0.55 }));
      node.rotation.x = -Math.PI / 2;
      node.position.set(at[0], 0.006, at[1]);
    }
    node.traverse((o) => { if (o.isMesh) { o.castShadow = SHADOWS; o.receiveShadow = true; } });
    scene.add(node);
  }
}

const easeInOut = (u) => (u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2);
const pivotOf = (n) => (n === 'support' ? supT : n === 'mid' ? midT : heroT);

const EASE = {
  smooth: easeInOut,
  linear: (u) => u,
  hold: () => 0,
  snap: (u) => 1 - Math.pow(2, -10 * u),
  impact: (u) => u * u
};

function beatActor(b) {
  return String((b.subject || {}).actor || (b.motion || {}).actor || "scene");
}

function curveAt(curve, e) {
  if (typeof curve === "number") return curve;
  if (!Array.isArray(curve) || !curve.length) return 1;
  if (curve.length === 1) return Number(curve[0]) || 1;
  const x = Math.min(1, Math.max(0, e)) * (curve.length - 1);
  const i = Math.floor(x), f = x - i;
  const a = Number(curve[i]) || 0, z = Number(curve[Math.min(i + 1, curve.length - 1)]) || 0;
  return a + (z - a) * f;
}

function beatFactor(b, A) {
  const actor = beatActor(b);
  const own = actor === "scene" || actor === "auto" || actor === A.a.kind || actor === A.a.id;
  if (!own) return 1;
  const curve = (b.subject || {}).speed_curve || (b.motion || {}).speed_curve;
  return Math.max(0, curveAt(curve, 0.5));
}

function progressAt(t, A) {
  let sum = 0;
  for (const b of LOOK.beats) {
    const f = beatFactor(b, A);
    if (t >= b.t1) sum += (b.t1 - b.t0) * f;
    else if (t >= b.t0) {
      const e = (t - b.t0) / Math.max(b.t1 - b.t0, 1e-6);
      sum += (t - b.t0) * Math.max(0, curveAt(
        (b.subject || {}).speed_curve || (b.motion || {}).speed_curve, e));
      break;
    } else break;
  }
  return sum * (A.a.speed ?? 0.08);
}

function poseAt(b, t) {
  const list = b.poses || [];
  let cur = null;
  for (const q of list) {
    if (t >= q.t) cur = q;
    else break;
  }
  return cur || { t: b.t0, pose: b.pose || 'stand', action: null };
}

function cueVal(b, t, key, base) {
  const cc = b.camera_cue;
  if (!cc || cc[key] == null) return base;
  if (t >= cc.t) return Number(cc[key]);
  const k = Math.max(0, Math.min(1, (t - (cc.t - 0.2)) / 0.2));
  return base + (Number(cc[key]) - base) * k;
}

const ui = document.getElementById('ui');
const ux = ui ? ui.getContext('2d') : null;
if (ui) {
  ui.width = W; ui.height = H;
  ui.style.width = W + 'px'; ui.style.height = H + 'px';
}

const INK = '#F2F6FF', DIM = '#8B99B4', FAINT = '#5A6780';
const AMBER = '#FFC24B', CYAN = '#4CD7F0';
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const eOut = (t) => 1 - Math.pow(1 - t, 3);
const pr = (u, a, b) => eOut(cl((u - a) / (b - a)));
const BEATS = LOOK.beats || [];
const TOTAL = BEATS.length ? BEATS[BEATS.length - 1].t1 : 0;
const CHROME = LOOK.chrome !== false &&
  BEATS.some((b) => typeof b.text === 'string' && b.text.trim() !== '');
const BADGE_NO = String((String(LOOK.id || '').match(/\d+/) || ['00'])[0])
  .slice(-2).padStart(2, '0');

function oT(s, x, y, o = {}) {
  const { size = 40, w = 500, color = INK, align = 'left', alpha = 1,
          track = 0, fam = 'Inter' } = o;
  if (!ux || alpha <= 0.002) return;
  ux.save();
  ux.globalAlpha *= alpha;
  ux.fillStyle = color;
  ux.textAlign = align;
  ux.textBaseline = 'alphabetic';
  ux.letterSpacing = track + 'px';
  ux.font = `${w} ${size}px "${fam}"`;
  ux.fillText(s, x, y);
  ux.restore();
}
function oMeasure(s, o = {}) {
  const { size = 40, w = 500, track = 0, fam = 'Inter' } = o;
  if (!ux) return 0;
  ux.save();
  ux.letterSpacing = track + 'px';
  ux.font = `${w} ${size}px "${fam}"`;
  const r = ux.measureText(s).width;
  ux.restore();
  return r;
}
function oWrap(s, maxW, o = {}) {
  const out = [];
  let line = '';
  for (const word of String(s).split(' ')) {
    const test = line ? line + ' ' + word : word;
    if (oMeasure(test, o) > maxW && line) { out.push(line); line = word; }
    else line = test;
  }
  if (line) out.push(line);
  return out;
}
function oRise(s, x, baseY, o = {}, prr = 1, dist = 90) {
  if (!ux || prr <= 0.001) return;
  const size = o.size || 40;
  ux.save();
  ux.beginPath();
  ux.rect(x - 40, baseY - size * 1.05, W - x + 80, size * 1.42);
  ux.clip();
  oT(s, x, baseY + (1 - prr) * dist, { ...o, alpha: (o.alpha ?? 1) * cl(prr * 1.6) });
  ux.restore();
}
const fmtN = (v, dec) => v.toFixed(dec)
  .replace(/\B(?=(\d{3})+(?!\d))/g, ',');
function countText(s, u) {
  const m = String(s).match(/\d+(?:[.,]\d+)?/);
  if (!m) return s;
  const target = parseFloat(m[0].replace(',', ''));
  const dec = (m[0].split(',')[1] || m[0].split('.')[1] || '').length;
  const v = target * eOut(cl((u - 0.05) / 0.9));
  return String(s).replace(m[0], fmtN(v, dec));
}

const GRAIN = [];
function buildGrain() {
  for (let k = 0; k < 4; k++) {
    const c = document.createElement('canvas'); c.width = 360; c.height = 640;
    const g = c.getContext('2d');
    const img = g.createImageData(360, 640);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = 110 + Math.random() * 90;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
      img.data[i + 3] = 26;
    }
    g.putImageData(img, 0, 0);
    GRAIN.push(c);
  }
}
function oVignette() {
  const rg = ux.createRadialGradient(W / 2, H * 0.46, H * 0.18, W / 2, H * 0.5, H * 0.78);
  rg.addColorStop(0, 'rgba(0,0,0,0)');
  rg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ux.fillStyle = rg; ux.fillRect(0, 0, W, H);
}
function oGrain(t) {
  if (!GRAIN.length) return;
  const k = Math.floor(t * 30) % 4;
  ux.save();
  ux.globalAlpha = 0.30;
  ux.globalCompositeOperation = 'overlay';
  ux.drawImage(GRAIN[k], 0, 0, W, H);
  ux.restore();
}

const DEVICE = {
  none: () => {},
  count_up: (u, dur, x, y, maxW, size) => {
    const k = pr(u, 0.0, 0.9);
    ux.save();
    ux.fillStyle = 'rgba(255,194,75,0.85)';
    ux.fillRect(x, y + size * 0.30, Math.max(2, maxW * 0.28 * k),
                Math.max(2, size * 0.07));
    ux.restore();
  },
  draw_path: (u, dur, x, y, maxW, size) => {
    const k = pr(u, 0.10, 0.95);
    const yy = y + size * 0.42;
    ux.save();
    ux.strokeStyle = 'rgba(76,215,240,0.80)';
    ux.lineWidth = Math.max(2, size * 0.045);
    ux.beginPath(); ux.moveTo(x, yy); ux.lineTo(x + maxW * k, yy); ux.stroke();
    ux.beginPath(); ux.arc(x + maxW * k, yy, size * 0.09, 0, Math.PI * 2);
    ux.fillStyle = CYAN; ux.fill();
    ux.restore();
  },
  sweep_cone: (u, dur, x, y, maxW, size) => {
    const k = cl(u / Math.max(dur, 1e-6));
    const cx = x + size * 0.3, cy = y + size * 0.05;
    const a0 = -1.15 + k * 2.3;
    ux.save();
    ux.beginPath();
    ux.moveTo(cx, cy);
    ux.arc(cx, cy, size * 2.4, a0 - 0.42, a0 + 0.42);
    ux.closePath();
    ux.fillStyle = 'rgba(255,194,75,0.16)'; ux.fill();
    ux.strokeStyle = 'rgba(255,194,75,0.70)';
    ux.lineWidth = Math.max(1.5, size * 0.03); ux.stroke();
    ux.restore();
  },
  cut_reveal: (u, dur, x, y, maxW, size) => {
    const k = pr(u, 0.02, 0.30);
    const w = Math.max(0, W * 0.34 * (1 - k));
    if (w < 1) return;
    ux.save();
    ux.fillStyle = 'rgba(255,194,75,0.90)';
    ux.fillRect(x, y + size * 0.45, w, Math.max(2, size * 0.05));
    ux.restore();
  }
};

function drawBeat(b, t) {
  if (!b) return;
  const dur = Math.max(b.t1 - b.t0, 1e-6);
  const u = t - b.t0;
  const dev = DEVICE[b.device] ? b.device : 'none';
  let text = typeof b.text === 'string' ? b.text.trim() : '';
  if (!text) return;
  if (dev === 'count_up') text = countText(text, u);
  const size = Math.max(24, Math.round(H * 0.044));
  const x = Math.round(W * 0.08);
  const maxW = Math.round(W * 0.84);
  const lines = oWrap(text, maxW, { size, w: 700, track: -1 });
  const bandY = Math.round(H * 0.80);
  const lh = Math.round(size * 1.16);
  const cut = dev === 'cut_reveal';
  lines.forEach((ln, i) => {
    const baseY = bandY - (lines.length - 1 - i) * lh;
    if (cut) {
      if (u > 0.10 + i * 0.06) {
        oT(ln, x, baseY, { size, w: 700, color: INK, track: -1 });
      }
    } else {
      oRise(ln, x, baseY, { size, w: 700, color: INK, track: -1 },
            pr(u, 0.05 + i * 0.10, 0.55 + i * 0.10), size * 0.9);
    }
  });
  DEVICE[dev](u, dur, x, bandY, maxW, size, b);
}

function drawChrome(t, idx, n) {
  const pad = Math.round(W * 0.075);
  const top = Math.round(H * 0.06);
  const bs = Math.max(16, Math.round(H * 0.019));
  ux.save();
  ux.fillStyle = AMBER;
  ux.beginPath(); ux.arc(pad + bs * 0.35, top - bs * 0.32, bs * 0.28, 0, Math.PI * 2);
  ux.fill();
  oT('SHORT #' + BADGE_NO, pad + bs * 1.05, top, { size: bs, w: 700, color: DIM, track: 3 });
  oT(String(idx + 1).padStart(2, '0') + ' / ' + String(n).padStart(2, '0'),
     W - pad, top, { size: bs, w: 500, color: FAINT,
                     fam: 'DejaVu Sans Mono', align: 'right', track: 1 });
  ux.fillStyle = 'rgba(140,165,210,0.16)';
  ux.fillRect(pad, top + bs * 0.80, W - pad * 2, 1);
  const bh = Math.max(4, Math.round(H * 0.0045));
  ux.fillStyle = 'rgba(140,165,210,0.18)';
  ux.fillRect(0, H - bh, W, bh);
  ux.fillStyle = AMBER;
  ux.fillRect(0, H - bh, W * cl(t / Math.max(TOTAL, 1e-6)), bh);
  ux.restore();
}

function drawOverlay(t, b, idx, n) {
  if (!ux) return;
  ux.clearRect(0, 0, W, H);
  if (!CHROME) return;
  const g = ux.createLinearGradient(0, H * 0.56, 0, H);
  g.addColorStop(0, 'rgba(5,8,15,0)');
  g.addColorStop(1, 'rgba(5,8,15,0.62)');
  ux.fillStyle = g; ux.fillRect(0, H * 0.56, W, H * 0.44);
  drawChrome(t, idx, n);
  drawBeat(b, t);
  oVignette();
  oGrain(t);
}

window.__shoot = (t) => {
  const b = LOOK.beats.find((k) => t >= k.t0 && t < k.t1) || LOOK.beats[LOOK.beats.length - 1];
  const cam = b.camera || b;
  const e = (EASE[b.ease] || easeInOut)(Math.min(1, Math.max(0, (t - b.t0) / (b.t1 - b.t0))));
  const p = pivotOf(b.pivot);
  const azBase = cam.az0 + (cam.az1 - cam.az0) * e;
  const radBase = cam.rad0 + (cam.rad1 - cam.rad0) * e;
  const dyBase = cam.dy0 + (cam.dy1 - cam.dy0) * e;
  const fovBase = cam.fov0 + (cam.fov1 - cam.fov0) * e;
  const az = cueVal(b, t, 'az1', azBase);
  const rad = cueVal(b, t, 'rad1', radBase) * K;
  const dy = cueVal(b, t, 'dy1', dyBase) * K;
  const fov = cueVal(b, t, 'fov1', fovBase);
  const active = poseAt(b, t);
  const flash = active.pose === 'shoot' && (t - active.t) < 0.16;
  for (const A of ACTORS) {
    const a = A.a;
    let u = progressAt(t, A);
    u = a.loop === false ? Math.min(1, Math.max(0, u)) : ((u % 1) + 1) % 1;
    const pp = A.curve.getPointAt(u);
    const tan = A.curve.getTangentAt(u);
    A.holder.position.set(pp.x, pp.y + (a.bob ? Math.sin(t * 9) * a.bob : 0), pp.z);
    if (a.face !== false) A.holder.rotation.y = Math.atan2(tan.x, tan.z);
    if (A.rig) setPose(A.rig, active.pose, flash);
  }
  if (!LOOK.models.hero && ACTORS.length) {
    midT.set(0, 0, 0);
    ACTORS.forEach((A) => midT.add(A.holder.position));
    midT.multiplyScalar(1 / ACTORS.length);
    midT.y = 0.9;
    heroT.copy(midT);
  }
  const sh = cam.shake || b.shake || 0;
  const sx = sh ? Math.sin(t * 37.0) * sh * 0.02 * U : 0;
  const sy = sh ? Math.cos(t * 41.0) * sh * 0.02 * U : 0;
  const DRIFT = 0.12;
  const azD = az + Math.sin(t * 0.53) * DRIFT;
  const dyD = dy + Math.cos(t * 0.41) * DRIFT * K * 0.30;
  camera.position.set(p.x + Math.cos(azD) * rad + sx,
                      p.y + dyD + Math.cos(t * 0.51) * 0.004 * U + sy,
                      p.z + Math.sin(azD) * rad);

  camera.fov = fov;
  camera.updateProjectionMatrix();
  camera.lookAt(p.x, p.y, p.z);
  const dc = camera.position.distanceTo(p);
  scene.fog.near = dc * 1.15;
  scene.fog.far = dc * 3.2;
  rim.position.set(-1.2 * U + Math.sin(t * 0.25) * 0.7 * U, 2.4 * U, -3.6 * U);
  renderer.render(scene, camera);
  const bi = LOOK.beats.indexOf(b);
  drawOverlay(t, b, bi < 0 ? 0 : bi, LOOK.beats.length);
  return renderer.info.render.triangles;
};

buildGrain();
drawOverlay(0, BEATS[0], 0, BEATS.length);
