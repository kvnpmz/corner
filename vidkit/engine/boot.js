// boot.js — loads the timeline, the theme and the project's scene.js, runs the
// clock, and exposes the three functions the outside world needs:
//   window.__shoot(t)   render frame t
//   window.__ready      present once the page can render
//   window.__audit()    every number the gates need
//
// scene.js contract
//   3D: export const mode = '3d'
//       export function build({THREE, W, H, theme, rig, viz}) -> {
//         scene, camera,
//         cam(shot, u, t) -> {pos:[x,y,z], look:[x,y,z], fov},
//         update(shot, u, t, tAbs),
//         presence(shot) -> {objectKey: bool},   // for the claim–picture gate
//         facts() -> {name: number},             // for the numbers gate
//       }
//   2D: export const mode = '2d'
//       export function build({W, H, theme, rig}) -> {
//         draw(g, shot, u, t), presence(shot), facts()
//       }
import * as THREE from 'three';
import * as rig from './rig.js';
import * as viz from './viz.js';
import { makeOverlay } from './overlay.js';

const W = 1080, H = 1920;
const here = document.baseURI;                     // the project directory
const TL = await (await fetch(new URL('timeline.json', here))).json();
const THEME = await (await fetch(new URL('theme.json', here))).json();
THEME.width = W; THEME.height = H; THEME.total = TL.total;
const sceneMod = await import(new URL('scene.js', here).href);

const glc = document.getElementById('gl');
const uic = document.getElementById('ui');
uic.width = W; uic.height = H;
const uctx = uic.getContext('2d');
const overlay = makeOverlay(uctx, THEME);

let renderer = null, scene = null, camera = null, draw2d = null, gctx = null, built = null;

if (sceneMod.mode === '2d') {
  glc.width = W; glc.height = H;
  gctx = glc.getContext('2d');
} else {
  renderer = new THREE.WebGLRenderer({ canvas: glc, antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  renderer.setPixelRatio(1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.2;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
}

built = sceneMod.build({ THREE, W, H, theme: THEME, rig, viz });
if (sceneMod.mode === '2d') draw2d = built.draw;
else { scene = built.scene; camera = built.camera; }

const SHOTS = TL.shots;

function shotAt(t) {
  let i = 0;
  for (let k = 0; k < SHOTS.length; k++) if (t >= SHOTS[k].start - 1e-6) i = k;
  const sh = SHOTS[i];
  return { sh, u: rig.clamp((t - sh.start) / sh.dur), i };
}

function shoot(t) {
  const { sh, u, i } = shotAt(t);
  if (draw2d) {
    gctx.clearRect(0, 0, W, H);
    draw2d(gctx, sh, u, t);
  } else {
    built.update(sh, u, t, t);
    const c = built.cam(sh, u, t);
    camera.position.set(c.pos[0], c.pos[1], c.pos[2]);
    camera.fov = c.fov; camera.updateProjectionMatrix();
    camera.lookAt(c.look[0], c.look[1], c.look[2]);
    renderer.render(scene, camera);
  }
  overlay.draw(sh, u, t, i, SHOTS);
}

window.__ready = {
  w: W, h: H, shots: SHOTS.length, total: TL.total, mode: sceneMod.mode,
  facts: built.facts ? built.facts() : {},
};

window.__audit = () => {
  const cap = overlay.cap;
  const out = {
    w: W, h: H, total: TL.total, fps: TL.fps, mode: sceneMod.mode,
    facts: built.facts ? built.facts() : {},
    shots: [], contrast: [], words: 0,
  };
  for (const sh of SHOTS) {
    const rec = {
      id: sh.id, dur: sh.dur, set: sh.set, cam: sh.cam, label: sh.label, camDist: null,
      words: sh.text.trim().split(/\s+/).length,
      need: sh.need || [], chunks: [],
      objects: built.presence ? built.presence(sh) : {},
    };
    out.words += rec.words;
    if (!draw2d) {                       // where the camera really stands, for the plan gate
      const tMid = sh.start + sh.dur * 0.55;
      const c = built.cam(sh, rig.clamp((tMid - sh.start) / sh.dur), tMid);
      rec.camDist = +Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]).toFixed(2);
    }
    for (const c of sh.chunks) {
      const size = overlay.fitSize(c.w, cap.maxW, cap.size, { w: cap.weight, fam: cap.family });
      uctx.save();
      uctx.font = `${cap.weight} ${size}px "${cap.family}"`;
      const m = uctx.measureText(c.w);
      const capH = uctx.measureText('H').actualBoundingBoxAscent;
      uctx.restore();
      rec.chunks.push({
        w: c.w, nwords: c.w.trim().split(/\s+/).length, size,
        width: +m.width.toFixed(1), capH: +capH.toFixed(1),
        capPct: +(100 * capH / H).toFixed(2),
        x0: +((W - m.width) / 2).toFixed(1), x1: +((W + m.width) / 2).toFixed(1),
        dur: +(c.t1 - c.t0).toFixed(3),
      });
    }
    out.shots.push(rec);
  }

  // contrast: composite both layers, sample the background next to the live card
  const comp = document.createElement('canvas');
  comp.width = W; comp.height = H;
  const cc = comp.getContext('2d', { willReadFrequently: true });
  const lum = (r, g, b) => {
    const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const inkLum = lum(0xF2, 0xF6, 0xFF);
  for (const sh of SHOTS) {
    const tMid = sh.start + sh.dur * 0.55;
    shoot(tMid);
    cc.clearRect(0, 0, W, H);
    cc.drawImage(glc, 0, 0);
    cc.drawImage(uic, 0, 0);
    const vis = sh.chunks.find(c => tMid >= c.t0 && tMid <= c.t1) || sh.chunks[0];
    const size = overlay.fitSize(vis.w, cap.maxW, cap.size, { w: cap.weight, fam: cap.family });
    uctx.save(); uctx.font = `${cap.weight} ${size}px "${cap.family}"`;
    const wid = uctx.measureText(vis.w).width; uctx.restore();
    const x0 = (W - wid) / 2 - 18, x1 = (W + wid) / 2 + 18;
    let worst = 0;
    for (let y = cap.y - 78; y <= cap.y + 14; y += 6) {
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

window.__shoot = shoot;
shoot(0);
