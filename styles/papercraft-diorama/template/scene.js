// scene.js: the STARTER of a papercraft-diorama film. It runs as is (a placeholder valley) so the pipeline can be
// tested; replace every piece with the episode's own world (vendor/papercraft/PAPERCRAFT.md §1, procedural-art.md).
// Keep: the harness options, the cue timeline, the camera controller, lemoBridge() and the subtitle overlay.
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { createHarness } from 'papercraft/harness.js';
import { lemoBridge } from 'papercraft/lemo-bridge.js';

const DUR = 10, FPS = 30;                               // FPS must match the render's --fps

const H = createHarness({
  ground: '#cdbf9a', autoOpen: false, roam: true,       // a film: nothing rises until a cue; full prints for a moving camera
  view: { pitch: 34, dist: 34, target: [0, 3, 0] },
});

// ---- the world (placeholder) ------------------------------------------------------------------------------------
const R = P2.rng(7);
const flat = (base, accent) => (P) => {                 // a two-ink print: base sheet + one contrasting cut layer
  P.fill(base); P.felt(0.35);
  P.layer((g) => { g.beginPath(); g.ellipse(0, 0.35, 0.9, 0.35, 0, 0, Math.PI * 2); g.fill(); }, accent, { rim: 0.5 });
};
const hills = [];
for (let i = 0; i < 4; i++) {                           // nested sails, stepped in value, back to front
  const v = ['#8f9f6a', '#869760', '#7b8e57', '#70844e'][i];
  hills.push(H.popup(P2.shape.hill(R, { w: 34 - i * 4, h: 6 - i, bumps: 3 }), flat(v, '#a8b27a'), { x: (i % 2 ? 3 : -3), z: -14 + i * 3.2 }));
}
const trees = [];
for (let i = 0; i < 9; i++) {
  const x = -12 + i * 3 + R() * 1.2, z = -2 + (i % 3) * 3.5;
  const crown = P2.shape.radial(R, { rx: 1.1, ry: 1.4, cy: 2.5, lobes: 7, stalk: { w: 0.35, base: 0 } });
  trees.push(H.popup(crown, flat('#5f7d45', '#c8763a'), { x, z, cross: true }));
}
const houses = [];
for (let i = 0; i < 3; i++) {
  const body = [[-1.5, 0], [1.5, 0], [1.5, 2.4], [1.8, 2.4], [0, 4.0], [-1.8, 2.4], [-1.5, 2.4]];   // the cut includes the roof
  houses.push(H.popup(body, (P) => {
    P.fill('#e8d9b8'); P.felt(0.3);
    P.layer([[-1.8, 2.4], [1.8, 2.4], [0, 4.0]], '#b5342b', { rim: 0.6 });               // roof
    P.layer(P2.shape.roundedRect(0.8, 1.2, 0.1).map(([x, y]) => [x - 0.6, y + 0.2]), '#6b4a2e');  // door
  }, { x: -4 + i * 4.5, z: 5 + (i % 2) * 1.5 }));
}
H.lamp(0, 2, 6, 1, 10);

// ---- the timeline ----------------------------------------------------------------------------------------------
H.cue(0.8, () => H.setOpen(true));                      // 0.8 s of flat print first: it already shows what will rise

const ease = (x) => x * x * (3 - 2 * x), clamp01 = (x) => Math.min(1, Math.max(0, x));
H.setCameraController((t, dt, ctx) => {                 // one slow move per shot: a gentle push-in with drift
  const k = ease(clamp01(t / DUR)), az = -0.25 + 0.18 * k, pitch = (36 - 4 * k) * Math.PI / 180, d = 36 - 8 * k;
  ctx.target.set(0, 3, 1);
  ctx.camera.position.set(Math.sin(az) * Math.cos(pitch) * d, 3 + Math.sin(pitch) * d, Math.cos(az) * Math.cos(pitch) * d);
  ctx.camera.lookAt(ctx.target);
  ctx.fitShadow(ctx.lights, ctx.target);
});
H.start();

// ---- subtitles: channel band (branding/NHAN-DIEN-KENH.md), drawn over the WebGL canvas ---------------------------
// lemo's video.mjs takes page screenshots, so this overlay is in the frame. Replace SUBS with the episode's timing
// (vo.js / plan-vo output). Band bottom at y = 1500 of 1920 on 9:16, scaled with the frame height.
const SUBS = [{ t0: 1.2, t1: 4.6, text: 'Thung lũng giấy dựng lên từ một trang in phẳng.' },
              { t0: 5.0, t1: 9.4, text: 'Thay cảnh này bằng thế giới của tập phim.' }];
const sub = document.getElementById('subs'), sg = sub.getContext('2d');
function drawSubs(t) {
  const W = innerWidth, Hh = innerHeight; if (sub.width !== W || sub.height !== Hh) { sub.width = W; sub.height = Hh; }
  sg.clearRect(0, 0, W, Hh);
  const s = SUBS.find((c) => t >= c.t0 && t < c.t1); if (!s) return;
  const k = Hh / 1920, size = Math.round(48 * k * (W < Hh ? 1 : 0.75)), bottom = W < Hh ? 1500 * k : Hh * 0.93;
  sg.font = `600 ${size}px "Be Vietnam Pro", "Segoe UI", sans-serif`; sg.textAlign = 'center'; sg.textBaseline = 'alphabetic';
  const lines = [], max = W * 0.82; let line = '';                       // wrap to at most ~82 % of the width
  for (const word of s.text.split(' ')) { const tryL = line ? line + ' ' + word : word; if (sg.measureText(tryL).width > max && line) { lines.push(line); line = word; } else line = tryL; }
  lines.push(line);
  const lh = size * 1.3, pad = size * 0.4, w = Math.max(...lines.map((l) => sg.measureText(l).width)) + pad * 3, h = lines.length * lh + pad * 2, x = W / 2;
  sg.fillStyle = 'rgba(42,34,30,0.82)'; sg.beginPath(); sg.roundRect(x - w / 2, bottom - h, w, h, size * 0.25); sg.fill();
  sg.fillStyle = '#fff3dc'; lines.forEach((l, i) => sg.fillText(l, x, bottom - h + pad + lh * (i + 0.78)));
}
const TEXTS = (t) => {                                   // readcheck: burned-in text other than subtitles goes here
  return [];
};

lemoBridge({ dur: DUR, fps: FPS, overlay: drawSubs, texts: TEXTS });
