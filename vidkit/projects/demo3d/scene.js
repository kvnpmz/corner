// scene.js — the only file that knows the subject. Replace the geometry, the
// cameras and `presence`; leave the engine alone.
//
// Contract (see ../engine/boot.js):
//   mode = '3d'
//   build({THREE, W, H, theme, rig, viz}) -> {scene, camera, cam, update, presence, facts}
import * as THREE from 'three';

export const mode = '3d';

// one number the film keeps claiming, computed once, checked by check.py
const APEX = [0, 2.4, 0];
const DEP = 15 * Math.PI / 180;
const RING_R = APEX[1] / Math.tan(DEP);

export function build({ W, H, theme, rig, viz }) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x060a12);
  scene.fog = new THREE.FogExp2(0x060a12, 0.012);

  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 600);

  scene.add(viz.skyDome());
  scene.add(new THREE.HemisphereLight(0xa8c6ff, 0x1a1712, 1.9));
  const key = new THREE.DirectionalLight(0xffeccd, 3.6);
  key.position.set(9, 14, 7);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -26; key.shadow.camera.right = 26;
  key.shadow.camera.top = 26; key.shadow.camera.bottom = -26;
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x5ab8ff, 1.8);
  rim.position.set(-10, 5, -12);
  scene.add(rim);

  // ---- ground ----
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(900, 900),
    new THREE.MeshStandardMaterial({ color: 0x121a26, roughness: 0.97 }));
  plane.rotation.x = -Math.PI / 2;
  plane.receiveShadow = true;
  scene.add(plane);
  const grid = new THREE.GridHelper(900, 360, 0x27415f, 0x18293c);
  grid.position.y = 0.012;
  grid.material.transparent = true;
  grid.material.opacity = 0.45;
  scene.add(grid);

  // ---- subject: a monolith and a mast. Swap this block. ----
  const subject = new THREE.Group();
  const mono = new THREE.Mesh(new THREE.BoxGeometry(3.2, 5.0, 3.2),
    new THREE.MeshStandardMaterial({ color: 0x6d7252, roughness: 0.68, metalness: 0.25 }));
  mono.position.y = 2.5;
  mono.castShadow = true; mono.receiveShadow = true;
  subject.add(mono);
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.13, APEX[1], 12),
    new THREE.MeshStandardMaterial({ color: 0x45483a, roughness: 0.5, metalness: 0.6 }));
  mast.position.y = APEX[1] / 2;
  mast.castShadow = true;
  subject.add(mast);
  scene.add(subject);

  // ---- engine-drawn ring: apex + angle + ground ----
  const groundY = () => 0;
  const loop = viz.limitLoop(APEX, DEP, groundY, 160);
  const ring = new THREE.Group();
  const tube = viz.loopTube(loop, theme.color.accent);
  const fill = viz.loopFill(loop, groundY, theme.color.accent, 0.07);
  const shell = viz.apexShell(APEX, loop, theme.color.accent, 0.12);
  const rays = viz.radials(APEX, loop, theme.color.accent, 0.28);
  ring.add(tube, fill, shell, rays);
  scene.add(ring);

  // ---- cameras: distances come from rig.distForWidth, not from guessing ----
  // distances come from rig.distFor*, not from guessing. A 9 m wide subject at
  // 40° needs ~26 m; take the larger of the width and height answers.
  const D = Math.max(rig.distForWidth(9, 40), rig.distForHeight(6, 40) * 1.4);
  const cameras = {
    // wide: whole subject, eye level — reads as "where we are"
    wide: (u) => ({ pos: [9 + Math.sin(u) * 2, D * 0.34, D * 1.15], look: [0, 2.0, 0], fov: 40 }),
    // close: inside the ring, on the subject — reads as "look at this part"
    close: (u) => ({ pos: [2.4, 3.2, 4.4], look: [0, 3.0, 0], fov: 46 }),
    // top: plan view — reads as "here is the whole geometry"
    top: (u) => ({ pos: [1.5 + u * 1.2, 17.5, 6.5], look: [0, 0.5, 0], fov: 52 }),
  };

  return {
    scene, camera,

    // where the camera is for this shot
    cam(shot, u, t) {
      const c = (cameras[shot.cam] || cameras.wide)(u, t);
      const d = rig.drift(t, 0.4);
      const pos = [c.pos[0] + d[0], c.pos[1] + d[1], c.pos[2]];
      return { pos, look: rig.lift(pos, c.look), fov: c.fov };
    },

    // what is animating for this shot
    update(shot, u, t) {
      subject.rotation.y = t * 0.12;
      ring.visible = true;
      const k = Math.min(rig.pr(u, 0, 0.25), 1 - rig.pr(u, 0.95, 1) * 0.6);
      tube.material.opacity = 0.95 * k;
      fill.material.opacity = 0.07 * k;
      shell.material.opacity = shot.cam === 'top' ? 0.16 * k : 0.08 * k;
      rays.material.opacity = 0.28 * k;
    },

    // used by the claim–picture gate: which object keys are on screen
    presence(shot) {
      return { ring: true, cone: shot.cam !== 'high', mast: true, subject: true };
    },

    facts() {
      return { ringR: +RING_R.toFixed(2), apex: APEX[1], depDeg: +(DEP * 180 / Math.PI).toFixed(1) };
    },
  };
}
