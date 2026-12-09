# papercraft (vendored)

- Upstream: https://github.com/xikhar/papercraft (MIT, Copyright (c) 2026 Shikhar). `LICENSE` here is upstream's.
- Commit: `30e9aaf` (2026-11-28), skill version 0.7.0.
- Copied: `skills/papercraft/` (everything), plus upstream `README.md` as `README.upstream.md`. Not copied: `tests/`.
- three.js r187 (`three.module.js`, `three.core.js`, MIT, `assets/three/LICENSE`) from the npm package `three@0.187.0`.

## Local changes

1. `SKILL.md` → `PAPERCRAFT.md`, so no agent registers it as a second skill; its `compatibility` line says three is local.
2. `assets/templates/popup-3d/index.html`, `structures.html`: import map points `three` at `../../three/three.module.js` instead of the jsDelivr CDN.
3. `assets/templates/popup-3d/harness.js`: `window.__papercraft` gains `advance(frames, fps)` (exact 1/fps steps, no drawing) and `draw()`. Marked `[video-ai patch]`. Used by `styles/papercraft-diorama/template/papercraft/lemo-bridge.js`.

## Updating

```sh
git clone --depth 1 https://github.com/xikhar/papercraft /tmp/papercraft
diff -r /tmp/papercraft/skills/papercraft vendor/papercraft   # read the upstream changes first
```
Copy what you take, re-apply the three local changes, update the commit above, then run `node scripts/papercraft.mjs init <scratch dir>` and render stills through lemo (`still.mjs … --size 1080x1920`) before committing. Films keep their own copy in `<film>/papercraft/`; `papercraft.mjs check <film>` says whether a film's copy differs from the skill's.
