import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const P = new URLSearchParams(location.search);
const LOOK = await (await fetch(P.get('look'))).json();
const W = LOOK.format.width, H = LOOK.format.height;
const BEATS = (LOOK.beats && LOOK.beats.length) ? LOOK.beats
  : [{ t0: 0, t1: LOOK.format.dur || 1, text: '' }];
const DUR = LOOK.format.dur || BEATS[BEATS.length - 1].t1;
const QUAL = LOOK.quality || {};
const SHADOWS = QUAL.shadows !== false && !LOOK.draft;
const ENV = LOOK.env || null;
const POST = LOOK.post || {};

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({
  canvas, antialias: QUAL.antialias !== false, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = LOOK.exposure ?? (ENV ? 1.0 : 1.08);
renderer.shadowMap.enabled = SHADOWS;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(36, W / H, 0.05, 500);

let envMap = null;
const loader = new GLTFLoader();
if (ENV && ENV.hdri) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const hdr = await new RGBELoader().loadAsync(ENV.hdri);
  hdr.mapping = THREE.EquirectangularReflectionMapping;
  envMap = pmrem.fromEquirectangular(hdr).texture;
  scene.environment = envMap;
  scene.environmentIntensity = ENV.strength ?? 1.0;
  if (ENV.background !== false) {
    scene.background = envMap;
    scene.backgroundIntensity = ENV.backgroundIntensity ?? 0.55;
    scene.backgroundBlurriness = ENV.blur ?? 0.25;
  }
  hdr.dispose();
  pmrem.dispose();
}
if (!scene.background) {
  const bgc = document.createElement('canvas');
  bgc.width = 8; bgc.height = 256;
  const bgx = bgc.getContext('2d');
  const bgg = bgx.createLinearGradient(0, 0, 0, 256);
  bgg.addColorStop(0.00, LOOK.bgTop || '#141d2e');
  bgg.addColorStop(0.55, LOOK.bgMid || '#0d1523');
  bgg.addColorStop(1.00, LOOK.bgBot || '#080d16');
  bgx.fillStyle = bgg; bgx.fillRect(0, 0, 8, 256);
  const bgTex = new THREE.CanvasTexture(bgc);
  bgTex.colorSpace = THREE.SRGBColorSpace;
  scene.background = bgTex;
}

const L = LOOK.light || {};
const hemi = new THREE.HemisphereLight(0xc9dbff, 0x141a28, ENV ? (L.hemi ?? 0.25) : (L.hemi ?? 1.05));
scene.add(hemi);
const key = new THREE.DirectionalLight(0xfff1df, L.key ?? 2.9);
key.position.set(4.0, 7.0, 4.5);
key.castShadow = SHADOWS;
key.shadow.mapSize.set(2048, 2048);
key.shadow.bias = -0.0007;
key.shadow.radius = 2;
scene.add(key);
const fill = new THREE.DirectionalLight(0x9fb8e8, L.fill ?? (ENV ? 0.35 : 0.95));
fill.position.set(-5.0, 3.0, 2.4);
scene.add(fill);
const rim = new THREE.DirectionalLight(0xa9c9ff, L.rim ?? 1.9);
rim.position.set(-2.0, 4.0, -6.0);
scene.add(rim);

const texCache = new Map();
const texLoader = new THREE.TextureLoader();
function tex(path, srgb = false, rep = null) {
  const key = path + '|' + srgb + '|' + (rep ? rep.join(',') : '');
  if (texCache.has(key)) return texCache.get(key);
  const t = texLoader.load(path);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  if (rep) t.repeat.set(rep[0], rep[1]);
  texCache.set(key, t);
  return t;
}

const MAT = (c, r = 0.72, m = 0.0) => new THREE.MeshStandardMaterial(
  { color: new THREE.Color(c), roughness: r, metalness: m });

function box(w, h, d, c, r) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), MAT(c, r));
  m.castShadow = SHADOWS; m.receiveShadow = SHADOWS;
  return m;
}
function cyl(r0, r1, h, seg, c, rough) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), MAT(c, rough));
  m.castShadow = SHADOWS; m.receiveShadow = SHADOWS;
  return m;
}

const S = LOOK.set || {};
const G = S.ground || null;
const MS = (S.mat && S.mat.size) || (G && G.size) || [18, 26];
if (S.fog) {
  scene.fog = new THREE.Fog(new THREE.Color(S.fog.colour || '#b9c9d6'),
                             S.fog.near ?? 18, S.fog.far ?? 70);
}

if (G && G.tex) {
  const base = '/assets/tex/' + G.tex + '/' + G.tex;
  const rep = G.repeat || [10, 10];
  const mat = new THREE.MeshStandardMaterial({
    map: tex(base + '_diff_1k.jpg', true, rep),
    normalMap: tex(base + '_nor_1k.jpg', false, rep),
    roughness: G.roughness ?? 0.95,
    metalness: 0.0,
    metalness: G.metalness ?? 0.0,
    color: new THREE.Color(G.colour || '#ffffff'),
  });
  mat.normalScale.set(G.normal ?? 1.0, G.normal ?? 1.0);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(MS[0], MS[1], 1, 1), mat);
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  ground.position.y = 0;
  scene.add(ground);
} else {
  const MATC = (S.mat && S.mat.colour) || '#1b2e49';
  const GRIDC = (S.mat && S.mat.grid) || '#3a608c';
  const CELL = (S.mat && S.mat.cell) || 1.0;
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g2 = c.getContext('2d');
  g2.fillStyle = MATC; g2.fillRect(0, 0, 256, 256);
  g2.strokeStyle = GRIDC; g2.globalAlpha = 0.95; g2.lineWidth = 5;
  g2.strokeRect(0, 0, 256, 256);
  g2.globalAlpha = 0.26; g2.lineWidth = 1.2;
  for (let i = 1; i < 4; i++) {
    const p = (256 * i) / 4;
    g2.beginPath(); g2.moveTo(p, 0); g2.lineTo(p, 256); g2.stroke();
    g2.beginPath(); g2.moveTo(0, p); g2.lineTo(256, p); g2.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(MS[0] / CELL, MS[1] / CELL);
  const matTop = new THREE.Mesh(new THREE.PlaneGeometry(MS[0], MS[1]),
    new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 }));
  matTop.rotation.x = -Math.PI / 2;
  matTop.receiveShadow = true;
  matTop.position.y = 0.006;
  scene.add(matTop);
  const slab = box(MS[0] + 0.5, 0.22, MS[1] + 0.5, '#0e1626', 0.95);
  slab.position.set(0, -0.12, 0);
  scene.add(slab);
}

for (const w of (S.walls || [])) {
  const height = w.height ?? 1.0, thick = w.thick ?? 0.24, len = w.len ?? 4;
  let m;
  if (w.tex) {
    const base = '/assets/tex/' + w.tex + '/' + w.tex;
    const rep = w.repeat || [1, 1];
    m = new THREE.Mesh(new THREE.BoxGeometry(thick, height, len),
      new THREE.MeshStandardMaterial({
        map: tex(base + '_diff_1k.jpg', true, rep),
        normalMap: tex(base + '_nor_1k.jpg', false, rep),
        roughnessMap: tex(base + '_arm_1k.jpg', false, rep),
        roughness: 1.0, color: new THREE.Color(w.colour || '#ffffff') }));
  } else {
    m = box(thick, height, len, w.colour || '#8f98a8', 0.78);
  }
  const [x, z] = w.at || [0, 0];
  m.position.set(x, height / 2, z);
  m.rotation.y = w.rot || 0;
  m.castShadow = SHADOWS; m.receiveShadow = SHADOWS;
  scene.add(m);
}

for (const p of (S.props || [])) {
  const [x, z] = p.at || [0, 0];
  const col = p.colour || '#cfd6e2';
  if (p.kind === 'mound') {
    const r = p.r ?? 1.2, h = p.h ?? 0.18;
    const m = cyl(r, r * 1.02, h, 64, col, 0.95);
    m.position.set(x, h / 2, z); scene.add(m);
  } else if (p.kind === 'plate') {
    const m = box(p.w ?? 0.44, 0.016, p.d ?? 0.44, col, 0.4);
    m.position.set(x, 0.01, z); scene.add(m);
  } else if (p.kind === 'batter_box') {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(p.w ?? 1.3, p.d ?? 1.9),
      new THREE.MeshStandardMaterial({ color: new THREE.Color(col), roughness: 0.95,
        transparent: true, opacity: p.alpha ?? 0.22, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; m.position.set(x, 0.006, z); scene.add(m);
  } else if (p.kind === 'marker') {
    const m = cyl(p.r ?? 0.16, p.r ?? 0.16, 0.02, 32, col, 0.6);
    m.position.set(x, 0.012, z); scene.add(m);
  } else if (p.kind === 'target') {
    const m = new THREE.Mesh(new THREE.TorusGeometry(p.r ?? 0.5, 0.028, 12, 64), MAT(col, 0.5));
    m.rotation.x = -Math.PI / 2; m.position.set(x, 0.02, z); scene.add(m);
  } else {
    const sz = p.size || [1.2, 1.0, 0.3];
    const m = box(sz[0], sz[1], sz[2], col, 0.8);
    m.position.set(x, sz[1] / 2, z);
    m.rotation.y = p.rot || 0;
    scene.add(m);
  }
}

const easeInOut = (u) => u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
const EASE = { linear: (u) => u, smooth: easeInOut,
  hold: () => 0, in: (u) => u * u, out: (u) => 1 - Math.pow(1 - u, 2) };
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

function human(colour) {
  const g = new THREE.Group();
  const r = {};
  const cloth = new THREE.MeshStandardMaterial({ color: new THREE.Color(colour), roughness: 0.85 });
  const skin = new THREE.MeshStandardMaterial({ color: new THREE.Color('#d9a884'), roughness: 0.75 });
  r.chest = new THREE.Mesh(new THREE.CapsuleGeometry(0.19, 0.40, 6, 12), cloth);
  r.chest.position.y = 1.00; r.chest.castShadow = true; g.add(r.chest);
  const shoulders = new THREE.Mesh(new THREE.CapsuleGeometry(0.10, 0.40, 4, 10), cloth);
  shoulders.rotation.z = Math.PI / 2; shoulders.position.y = 1.22;
  shoulders.castShadow = true; g.add(shoulders);
  r.head = new THREE.Mesh(new THREE.SphereGeometry(0.135, 18, 14),
    new THREE.MeshStandardMaterial({ color: new THREE.Color('#d9a884'), roughness: 0.7 }));
  r.head.position.y = 1.50; r.head.castShadow = true; g.add(r.head);
  const limb = (px, py, len, radius, mat) => {
    const piv = new THREE.Group(); piv.position.set(px, py, 0);
    const seg = new THREE.Mesh(new THREE.CapsuleGeometry(radius, len, 4, 10), mat);
    seg.position.y = -len / 2 - radius * 0.5; seg.castShadow = true;
    piv.add(seg); g.add(piv); return piv;
  };
  r.armL = limb(-0.26, 1.22, 0.34, 0.062, cloth);
  r.armR = limb(0.26, 1.22, 0.34, 0.062, cloth);
  const pants = new THREE.MeshStandardMaterial({ color: new THREE.Color('#2b3446'), roughness: 0.9 });
  r.legL = limb(-0.10, 0.80, 0.42, 0.075, pants);
  r.legR = limb(0.10, 0.80, 0.42, 0.075, pants);
  return { g, r };
}

const POSE = {
  stand:    { armL: [0, 0, 0.10], armR: [0, 0, -0.10], legL: [0, 0, 0], legR: [0, 0, 0] },
  crouch:   { armL: [-0.5, 0, 0.2], armR: [-0.5, 0, -0.2], legL: [0.7, 0, 0], legR: [0.7, 0, 0] },
  aim_up:   { armL: [-1.7, 0, 0.25], armR: [-1.7, 0, -0.25], legL: [0.1, 0, 0], legR: [-0.1, 0, 0] },
  shoot:    { armL: [-2.5, 0, 0.2], armR: [-0.2, 0, -0.2], legL: [0.2, 0, 0], legR: [-0.15, 0, 0] },
  kneel:    { armL: [-0.9, 0, 0.2], armR: [-0.9, 0, -0.2], legL: [1.4, 0, 0], legR: [1.4, 0, 0] },
  swing:    { armL: [-1.2, 0.9, 0.1], armR: [-1.2, -0.9, -0.1], legL: [0.15, 0, 0], legR: [-0.2, 0, 0] },
  windup:   { armL: [-2.9, 0, 0.35], armR: [0.7, 0, -0.15], legL: [0.25, 0, 0], legR: [-0.2, 0, 0] }
};
function setPose(rig, name) {
  const p = POSE[name] || POSE.stand;
  rig.armL.rotation.set(p.armL[0], p.armL[1], p.armL[2]);
  rig.armR.rotation.set(p.armR[0], p.armR[1], p.armR[2]);
  rig.legL.rotation.set(p.legL[0], p.legL[1], p.legL[2]);
  rig.legR.rotation.set(p.legR[0], p.legR[1], p.legR[2]);
}

function ballTexture() {
  const n = 512, c = document.createElement('canvas');
  c.width = c.height = n;
  const g = c.getContext('2d');
  g.fillStyle = '#f6f4ef'; g.fillRect(0, 0, n, n);
  for (let i = 0; i < 9000; i++) {
    const v = 220 + Math.random() * 35;
    g.fillStyle = 'rgba(' + v + ',' + (v - 4) + ',' + (v - 10) + ',0.5)';
    g.fillRect(Math.random() * n, Math.random() * n, 2, 2);
  }
  g.strokeStyle = '#c0303f'; g.lineWidth = n * 0.035;
  for (const off of [0.25, 0.75]) {
    g.beginPath();
    g.moveTo(0, n * off);
    g.bezierCurveTo(n * 0.3, n * (off - 0.12), n * 0.7, n * (off + 0.12), n, n * off);
    g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function buildActor(a) {
  const g = new THREE.Group();
  const inner = new THREE.Group();
  g.add(inner);
  const A = { a, g, inner, rig: null, kind: a.kind || 'block' };
  const col = a.colour || '#dfe4ee';
  if (A.kind === 'sphere') {
    const r = a.radius ?? 0.14;
    const mat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(col), roughness: a.roughness ?? 0.42, metalness: 0.0 });
    const ball = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), mat);
    ball.castShadow = SHADOWS; ball.receiveShadow = SHADOWS;
    inner.add(ball);
    if (a.seams === true) {
      const seamMat = new THREE.MeshStandardMaterial({
        color: new THREE.Color(a.seamColour || '#c0303f'), roughness: 0.55 });
      for (const rot of [0.62, -0.62]) {
        const seam = new THREE.Mesh(
          new THREE.TorusGeometry(r * 0.995, r * 0.055, 10, 96), seamMat);
        seam.rotation.set(Math.PI / 2, rot, 0);
        seam.castShadow = SHADOWS;
        inner.add(seam);
      }
    }
  } else if (A.kind === 'human') {
    const h = human(col);
    inner.add(h.g);
    A.rig = h.r;
    setPose(A.rig, a.pose || 'stand');
  } else if (A.kind === 'model') {
    A.pending = loader.loadAsync(a.gltf).then((gltf) => {
      const m = gltf.scene;
      const bb = new THREE.Box3().setFromObject(m);
      const size = bb.getSize(new THREE.Vector3());
      const target = a.height ?? 1.0;
      const s = target / Math.max(size.y, 1e-4);
      m.scale.setScalar(s);
      const c2 = new THREE.Box3().setFromObject(m).getCenter(new THREE.Vector3());
      m.position.set(-c2.x, -new THREE.Box3().setFromObject(m).min.y, -c2.z);
      m.traverse((o) => { if (o.isMesh) { o.castShadow = SHADOWS; o.receiveShadow = SHADOWS; } });
      inner.add(m);
    });
  } else if (A.kind === 'bat') {
    const len = a.len ?? 0.85;
    const shaft = cyl(0.022, 0.042, len, 16, col, 0.5);
    shaft.position.y = len / 2;
    inner.add(shaft);
  } else if (A.kind === 'arrow') {
    const len = a.len ?? 0.6;
    const shaft = cyl(0.014, 0.014, len, 10, col, 0.5);
    shaft.rotation.z = -Math.PI / 2; shaft.position.x = len / 2;
    inner.add(shaft);
    const head = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.14, 12), MAT(col, 0.5));
    head.rotation.z = -Math.PI / 2; head.position.x = len + 0.07;
    inner.add(head);
  } else if (A.kind === 'cone') {
    const m = new THREE.Mesh(new THREE.ConeGeometry(a.r ?? 0.2, a.h ?? 0.5, 24), MAT(col, 0.6));
    m.castShadow = SHADOWS; inner.add(m);
  } else {
    const sz = a.size || [0.3, 0.5, 0.3];
    const m = box(sz[0], sz[1], sz[2], col, 0.8);
    m.position.y = sz[1] / 2;
    inner.add(m);
  }
  inner.scale.setScalar(a.scale ?? 1);
  if (a.yaw != null) inner.rotation.y = a.yaw;
  scene.add(g);

  const pts = (a.path && a.path.length > 1)
    ? a.path.map((p) => new THREE.Vector3(p[0], p[1] ?? 0, p[2] ?? 0))
    : [new THREE.Vector3(a.at ? a.at[0] : 0, a.at ? (a.at[1] ?? 0) : 0, a.at ? (a.at[2] ?? 0) : 0)];
  A.static = pts.length < 2;
  A.at = pts[0];
  A.curve = new THREE.CatmullRomCurve3(
    A.static ? [pts[0], pts[0].clone().add(new THREE.Vector3(0.001, 0, 0))] : pts,
    !!a.closed, 'catmullrom', 0.15);
  A.t0 = a.t0 ?? 0;
  A.t1 = a.t1 ?? DUR;
  A.ease = a.ease || 'smooth';
  A.face = a.face !== false;
  A.loop = a.loop === true;
  A.spin = a.spin || [0, 0, 0];
  A.bob = a.bob || 0;
  return A;
}

const ACTORS = (LOOK.actors || []).map(buildActor);
const BY_ID = Object.fromEntries(ACTORS.map((A) => [A.a.id, A]));

function actorPos(A, t) {
  if (A.static) return A.at.clone();
  const u = cl((t - A.t0) / Math.max(A.t1 - A.t0, 1e-6));
  let e = (EASE[A.ease] || easeInOut)(u);
  if (A.loop) e = ((e % 1) + 1) % 1;
  return A.curve.getPointAt(cl(e));
}
function applyActors(t) {
  for (const A of ACTORS) {
    const p = actorPos(A, t);
    A.g.position.set(p.x, p.y + (A.bob ? Math.sin(t * 7.0) * A.bob : 0), p.z);
    if (A.face && !A.static) {
      const tan = A.curve.getTangentAt(cl((t - A.t0) / Math.max(A.t1 - A.t0, 1e-6)));
      if (Math.hypot(tan.x, tan.z) > 1e-3) A.g.rotation.y = Math.atan2(tan.x, tan.z);
    }
    A.g.rotation.y += A.a.yawOffset || 0;
    const sp = A.spin;
    if (sp[0] || sp[1] || sp[2]) A.inner.quaternion.setFromEuler(
      new THREE.Euler(sp[0] * t, sp[1] * t, sp[2] * t));
    if (A.rig) {
      let name = A.a.pose || 'stand';
      if (A.a.poses && A.a.poses.length) {
        for (const q of A.a.poses) if (t >= q.t) name = q.pose;
      } else if (A.a.followPose) {
        name = poseAt(beatAt(t), t).pose;
      }
      setPose(A.rig, name);
    }
  }
}

function beatAt(t) {
  for (const b of BEATS) if (t >= b.t0 && t < b.t1) return b;
  return BEATS[BEATS.length - 1];
}
function poseAt(b, t) {
  const list = b.poses || [];
  let cur = null;
  for (const q of list) { if (t >= q.t) cur = q; else break; }
  return cur || { t: b.t0, pose: b.pose || 'stand' };
}

const box3 = new THREE.Box3();
let R = 4;
const tmpV = new THREE.Vector3();
let sceneCenter = new THREE.Vector3(0, 0.55, 0);
function sceneRadius() {
  const pts = [];
  for (const A of ACTORS) A.curve.getPoints(16).forEach((p) => pts.push(p));
  for (const p of (S.props || [])) pts.push(new THREE.Vector3(p.at ? p.at[0] : 0, 0, p.at ? p.at[1] : 0));
  box3.setFromPoints(pts.length ? pts : [new THREE.Vector3(0, 0, 0)]);
  const c = box3.getCenter(new THREE.Vector3());
  let r = 1;
  for (const p of pts) r = Math.max(r, Math.hypot(p.x - c.x, p.z - c.z));
  return { c, r: Math.max(r, 2.2) };
}

const CAMP = {
  tactical:      { az: 0.50, dyK: 0.95, fov: 34, radK: 1.85 },
  three_quarter: { az: 0.85, dyK: 0.30, fov: 36, radK: 1.45 },
  over_shoulder: { az: 0.12, dyK: 0.14, fov: 30, radK: 1.05 },
  cut_in:        { az: 0.60, dyK: 0.26, fov: 44, radK: 0.55 },
  arc:           { az: 0.00, dyK: 0.22, fov: 38, radK: 1.15, sweep: 0.55 },
  follow:        { az: 0.45, dyK: 0.18, fov: 34, radK: 0.95 }
};

function resolveTarget(tg, beat, t) {
  if (Array.isArray(tg)) return new THREE.Vector3(tg[0], tg[1] ?? 0.5, tg[2] ?? 0);
  if (tg && BY_ID[tg]) return actorPos(BY_ID[tg], t).add(new THREE.Vector3(0, BY_ID[tg].a.look ?? 0, 0));
  const b = beat || {};
  if (b.cam && Array.isArray(b.cam.target)) {
    const arr = b.cam.target;
    return new THREE.Vector3(arr[0], arr[1] ?? 0.5, arr[2] ?? 0);
  }
  return sceneCenter.clone();
}

const GradeShader = {
  uniforms: {
    tDiffuse: { value: null },
    uTime: { value: 0 },
    uGrain: { value: POST.grain ?? 0.055 },
    uVignette: { value: POST.vignette ?? 0.42 },
    uContrast: { value: POST.contrast ?? 1.06 },
    uSaturation: { value: POST.saturation ?? 0.94 },
    uTint: { value: new THREE.Color(POST.tint || '#ffeedd') },
    uTintMix: { value: POST.tintMix ?? 0.16 },
    uRes: { value: new THREE.Vector2(W, H) }
  },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uTime, uGrain, uVignette,
      uContrast, uSaturation, uTintMix; uniform vec3 uTint; uniform vec2 uRes;
    varying vec2 vUv;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    void main(){
      vec4 c = texture2D(tDiffuse, vUv);
      float l = dot(c.rgb, vec3(0.299, 0.587, 0.114));
      c.rgb = mix(vec3(l), c.rgb, uSaturation);
      c.rgb = (c.rgb - 0.5) * uContrast + 0.5;
      c.rgb = mix(c.rgb, c.rgb * uTint, uTintMix);
      vec2 d = vUv - 0.5;
      float v = smoothstep(0.85, 0.28, length(d * vec2(1.0, 0.92)));
      c.rgb *= mix(1.0, v, uVignette);
      float g = hash(vUv * uRes + uTime) - 0.5;
      c.rgb += g * uGrain;
      gl_FragColor = c;
    }`
};

const USE_POST = !!(LOOK.post && LOOK.post.composer === true);
if (LOOK.grade) canvas.style.filter = LOOK.grade;
const composer = new EffectComposer(renderer);
composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
let bokehPass = null;
if (POST.dof) {
  bokehPass = new BokehPass(scene, camera, {
    focus: POST.focus ?? 4.0, aperture: POST.aperture ?? 0.0012,
    maxblur: POST.maxblur ?? 0.008 });
  composer.addPass(bokehPass);
}
let bloomPass = null;
if (POST.bloom !== false) {
  bloomPass = new UnrealBloomPass(new THREE.Vector2(W, H), POST.bloomStrength ?? 0.22, 0.55, 0.9);
  composer.addPass(bloomPass);
}
composer.addPass(new OutputPass());
const gradePass = new ShaderPass(GradeShader);
composer.addPass(gradePass);

window.__ready = (async () => {
  const sr = sceneRadius();
  R = sr.r; sceneCenter = sr.c.setY(0.55);
  key.target.position.copy(sceneCenter);
  scene.add(key.target);
  const sc = key.shadow.camera;
  const ext = R * 2.2;
  sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext;
  sc.near = 0.1; sc.far = R * 16; sc.updateProjectionMatrix();
  await Promise.all(ACTORS.map((A) => A.pending).filter(Boolean));
  applyActors(0);
  return { r: R, w: W, h: H, actors: ACTORS.length, v: 2, env: !!envMap };
})();

function projectWorld(v) {
  tmpV.copy(v).project(camera);
  return { x: (tmpV.x * 0.5 + 0.5) * W, y: (-tmpV.y * 0.5 + 0.5) * H,
           depth: tmpV.z, vis: tmpV.z < 1 };
}

const total = BEATS[BEATS.length - 1].t1;
let OV = null;
try {
  const m = await import('./overlay2.mjs');
  OV = m.makeOverlay({ W, H, look: LOOK, project: projectWorld,
    anchor: (id) => (BY_ID[id] ? BY_ID[id].g.position : null) });
} catch (e) {  }

window.__shoot = (t) => {
  const b = beatAt(t);
  const c = b.cam || {};
  const type = c.type || 'three_quarter';
  const pr = CAMP[type] || CAMP.three_quarter;
  const u = cl((t - b.t0) / Math.max(b.t1 - b.t0, 1e-6));
  const e = (EASE[b.ease] || easeInOut)(u);

  const tg = resolveTarget(c.target, b, t);
  const rad0 = (c.rad ?? R * (pr.radK || 1.45));
  const rad1 = (c.rad1 ?? rad0);
  const az0 = (c.az ?? (pr.az + (pr.sweep ? -pr.sweep : 0)));
  const az1 = (c.az1 ?? (pr.sweep ? pr.az + pr.sweep : az0));
  const dy0 = (c.dy ?? rad0 * pr.dyK);
  const dy1 = (c.dy1 ?? rad1 * pr.dyK);
  const fov0 = (c.fov ?? pr.fov);
  const fov1 = (c.fov1 ?? fov0);

  const az = az0 + (az1 - az0) * e + Math.sin(t * 0.53) * 0.030;
  const rad = rad0 + (rad1 - rad0) * e;
  const dy = dy0 + (dy1 - dy0) * e;
  const fov = fov0 + (fov1 - fov0) * e;

  const sh = c.shake ?? b.shake ?? 0;
  const sx = sh ? Math.sin(t * 37.0) * sh * 0.02 * R : 0;
  const sy = sh ? Math.cos(t * 41.0) * sh * 0.02 * R : 0;

  camera.position.set(
    tg.x + Math.cos(az) * rad + sx,
    tg.y + dy + Math.cos(t * 0.41) * 0.003 * R + sy,
    tg.z + Math.sin(az) * rad);
  camera.fov = fov;
  camera.updateProjectionMatrix();
  camera.lookAt(tg.x, tg.y, tg.z);

  applyActors(t);
  if (bloomPass) bloomPass.strength = POST.bloomStrength ?? 0.22;
  if (bokehPass) bokehPass.uniforms.focus.value = camera.position.distanceTo(tg);
  if (bokehPass) bokehPass.uniforms.focus.value = camera.position.distanceTo(tg);
  gradePass.uniforms.uTime.value = t;
  if (USE_POST) composer.render(); else renderer.render(scene, camera);
  window.__cam = { p: camera.position.toArray().map((v) => +v.toFixed(2)),
                   tgt: [tg.x, tg.y, tg.z].map((v) => +v.toFixed(2)), fov: +fov.toFixed(1),
                   R: +R.toFixed(2) };
  if (OV) OV.draw({ t, beat: b, idx: BEATS.indexOf(b), n: BEATS.length, total });
  return renderer.info.render.triangles;
};

applyActors(0);
window.__shoot(0);
