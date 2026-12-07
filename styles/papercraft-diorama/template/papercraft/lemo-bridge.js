// lemo-bridge.js: a papercraft popup-3d film (harness.js) exposed through lemo-opuscar's page contract.
//
//   window.DUR        the film's length in seconds
//   window.render(t)  deterministic: the same t gives the same frame, in any order, in any worker
//   window.EV         the paper sounds (flaps, steps) of the whole film, for events.mjs and mix.py
//   window.TEXTS(t)   passed through from opts.texts, for readcheck
//   window.READY      true once the bridge is installed
//
// papercraft is a fixed-step simulation (restart(), then step forward), not a pure function of t. The bridge counts
// frames: render(t) advances from the last frame it drew; a t behind it restarts and replays from 0. Every frame is
// reached through the same exact 1/fps steps (the harness's advance(), a video-ai patch), so a chunked render
// (video.mjs workers, a per-chunk retry) gives the same pixels as one long run. Replaying only simulates; nothing is
// drawn until the asked frame. Keep fps equal to the render's --fps.
//
// Usage, after H.start():
//   import { lemoBridge } from './papercraft/lemo-bridge.js';
//   lemoBridge({ dur: 10, fps: 30, overlay: (t) => drawSubs(t), texts: (t) => [...] });
export function lemoBridge({ dur, fps = 30, overlay = null, texts = null, events = true } = {}) {
  const pc = window.__papercraft;
  if (!pc) throw new Error('lemoBridge: call it after H.start() (window.__papercraft is missing)');
  if (typeof pc.advance !== 'function') throw new Error('lemoBridge: harness.js lacks advance(): copy the video-ai vendored harness, not upstream');
  if (!(dur > 0)) throw new Error('lemoBridge: dur must be a positive number of seconds');
  window.DUR = dur;

  // one pass over the whole film collects its paper sounds; then back to the start
  pc.restart();
  window.EV = [];
  if (events) {
    pc.advance(Math.round(dur * fps), fps);
    window.EV = pc.flapEvents.map((e) => ({ ...e, type: 'paper-' + e.kind }));
    pc.restart();
  }

  let frame = 0;
  pc.advance(0, fps); pc.draw();         // stops the real-time loop; frame 0 drawn
  window.render = (t) => {
    const want = Math.max(0, Math.round(t * fps));
    if (want < frame) { pc.restart(); frame = 0; }
    pc.advance(want - frame, fps);
    frame = want;
    pc.draw();
    if (overlay) overlay(want / fps);
  };
  if (texts) window.TEXTS = texts;
  window.READY = true;
  return { fps, get frame() { return frame; } };
}
