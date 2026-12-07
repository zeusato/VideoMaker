// papercraft.mjs: set up a film folder for the papercraft-diorama style (vendor/papercraft, bundled in this skill).
//
//   node "$SKILL/scripts/papercraft.mjs" init <film-code-dir> [--force]
//     copies into <dir>/papercraft/: lib/, three/ (three.js r187, local), harness.js (with the video-ai advance()/draw()
//     patch), lemo-bridge.js; and, only if they are missing, the starter index.html + scene.js.
//     --force also refreshes papercraft/ when it exists (never overwrites index.html / scene.js).
//   node "$SKILL/scripts/papercraft.mjs" check <film-code-dir>
//     says whether <dir>/papercraft/ matches the skill's vendored copy (after updating the skill).
//
// lemo-opuscar serves the film folder at /@film/, so everything the page imports must live inside it: that is why the
// kit is copied, not linked. Render with lemo as usual: node core/render/still.mjs <dir> 1 5 9 --size 1080x1920.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

const SKILL = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const VENDOR = path.join(SKILL, 'vendor/papercraft/assets');
const STYLE = path.join(SKILL, 'styles/papercraft-diorama/template');
const [cmd, dirArg, ...rest] = process.argv.slice(2);
if (!['init', 'check'].includes(cmd) || !dirArg) {
  console.error('usage: node papercraft.mjs init|check <film-code-dir> [--force]'); process.exit(2);
}
const dir = path.resolve(dirArg), kit = path.join(dir, 'papercraft'), force = rest.includes('--force');

// what goes into <dir>/papercraft/: [source, destination name]
const parts = [
  [path.join(VENDOR, 'lib'), 'lib'],
  [path.join(VENDOR, 'three'), 'three'],
  [path.join(VENDOR, 'templates/popup-3d/harness.js'), 'harness.js'],
  [path.join(STYLE, 'papercraft/lemo-bridge.js'), 'lemo-bridge.js'],
];

const files = (p) => statSync(p).isDirectory() ? readdirSync(p).flatMap((f) => files(path.join(p, f))) : [p];
const digest = (p) => createHash('sha256').update(files(p).sort().map((f) => path.relative(p, f) + ':' + readFileSync(f).toString('base64')).join('\n')).digest('hex').slice(0, 12);

if (cmd === 'check') {
  if (!existsSync(kit)) { console.log(`no ${kit}: run init`); process.exit(1); }
  let stale = 0;
  for (const [src, name] of parts) {
    const dst = path.join(kit, name), same = existsSync(dst) && digest(src) === digest(dst);
    if (!same) stale++;
    console.log(`${same ? '✓' : '✗'} ${name}`);
  }
  if (stale) console.log('differs from the skill: `init --force` refreshes it (re-render stills before a final)');
  process.exit(stale ? 1 : 0);
}

mkdirSync(dir, { recursive: true });
if (existsSync(kit) && !force) console.log(`${kit} exists: kept (pass --force to refresh it from the skill)`);
else {
  for (const [src, name] of parts) cpSync(src, path.join(kit, name), { recursive: true, force: true });
  console.log(`copied papercraft kit → ${kit}`);
}
for (const f of ['index.html', 'scene.js']) {
  const dst = path.join(dir, f);
  if (existsSync(dst)) console.log(`${f} exists: kept`);
  else { cpSync(path.join(STYLE, f), dst); console.log(`starter ${f} → ${dst}`); }
}
console.log(`next: read ${path.join(SKILL, 'styles/papercraft-diorama/STYLE.md')}, then write the world in scene.js`);
