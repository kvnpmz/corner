// viz.js — subject-agnostic graphics: a limit loop on any terrain, its shell,
// its fill, rays, dashed guides. Works for a tank's dead zone, a radar horizon,
// a signal cone, a searchlight — anything that is "apex + angle + ground".
import * as THREE from 'three';

export const additive = (color, opacity) => new THREE.MeshBasicMaterial({
  color, transparent: true, opacity, side: THREE.DoubleSide,
  depthWrite: false, blending: THREE.AdditiveBlending,
});

/* march one ray from apex along (azimuth, depression) until it meets the ground */
export function shootRay(apex, azimuth, dep, groundY, maxT = 400, step = 0.12) {
  const dx = Math.sin(azimuth) * Math.cos(dep);
  const dy = -Math.sin(dep);
  const dz = -Math.cos(azimuth) * Math.cos(dep);
  for (let s = 0.3; s < maxT; s += step) {
    const y = apex[1] + dy * s, z = apex[2] + dz * s;
    if (y <= groundY(z)) return new THREE.Vector3(apex[0] + dx * s, apex[1] + dy * s, apex[2] + dz * s);
  }
  return new THREE.Vector3(apex[0] + dx * maxT, apex[1] + dy * maxT, apex[2] + dz * maxT);
}

/* the closed limit loop for a full 360° of azimuth */
export function limitLoop(apex, dep, groundY, n = 168) {
  const pts = [];
  for (let i = 0; i < n; i++) pts.push(shootRay(apex, (i / n) * Math.PI * 2, dep, groundY));
  return pts;
}

/* tube through the loop — the boundary itself */
export function loopTube(pts, color, radius = 0.11) {
  const curve = new THREE.CatmullRomCurve3(pts, true, 'catmullrom', 0.5);
  return new THREE.Mesh(new THREE.TubeGeometry(curve, 320, radius, 8, true),
    new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.95 }));
}

/* filled area inside the loop, draped on the ground */
export function loopFill(pts, groundY, color, opacity = 0.07) {
  const pos = [], cy = groundY(0) + 0.03;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    pos.push(0, cy, 0, a.x, groundY(a.z) + 0.03, a.z, b.x, groundY(b.z) + 0.03, b.z);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return new THREE.Mesh(g, additive(color, opacity));
}

/* the shell from apex to loop, truncated so it does not veil the subject */
export function apexShell(apex, pts, color, opacity = 0.13, cut = 0.20) {
  const A = new THREE.Vector3(...apex);
  const inner = q => new THREE.Vector3().lerpVectors(A, q, cut);
  const pos = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    const ia = inner(a), ib = inner(b);
    pos.push(ia.x, ia.y, ia.z, a.x, a.y, a.z, b.x, b.y, b.z);
    pos.push(ia.x, ia.y, ia.z, b.x, b.y, b.z, ib.x, ib.y, ib.z);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return new THREE.Mesh(g, additive(color, opacity));
}

/* radial rays, every `step` points, from apex to loop */
export function radials(apex, pts, color, opacity = 0.3, step = 7) {
  const A = new THREE.Vector3(...apex), seg = [];
  for (let i = 0; i < pts.length; i += step) seg.push(A.clone(), pts[i].clone());
  return new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(seg),
    new THREE.LineBasicMaterial({ color, transparent: true, opacity }));
}

export function dashed(a, b, color, opacity = 0.5, dash = 0.35, gap = 0.28) {
  const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(...a), new THREE.Vector3(...b)]),
    new THREE.LineDashedMaterial({ color, transparent: true, opacity, dashSize: dash, gapSize: gap }));
  l.computeLineDistances();
  return l;
}

export function ringMarker(pos, color, radius = 1.2) {
  const g = new THREE.Group();
  const r = new THREE.Mesh(new THREE.RingGeometry(radius * 0.72, radius, 56),
    new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.9, side: THREE.DoubleSide }));
  r.rotation.x = -Math.PI / 2; r.position.y = 0.04; g.add(r);
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 2.2, 8),
    new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.22, depthWrite: false }));
  post.position.y = 1.1; g.add(post);
  g.position.set(...pos);
  return g;
}

export function skyDome(top = [0.013, 0.021, 0.036], mid = [0.034, 0.052, 0.078], low = [0.019, 0.027, 0.041]) {
  return new THREE.Mesh(new THREE.SphereGeometry(300, 32, 24),
    new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: `varying vec3 vP; void main(){
        float h = normalize(vP).y;
        vec3 c = mix(vec3(${mid.join(',')}), vec3(${top.join(',')}), smoothstep(0.02, 0.55, h));
        c = mix(c, vec3(${low.join(',')}), smoothstep(0.09, -0.06, h));
        gl_FragColor = vec4(c, 1.0); }`,
    }));
}
