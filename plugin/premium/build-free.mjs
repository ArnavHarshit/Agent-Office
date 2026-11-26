#!/usr/bin/env node
// Builds the premium office from FREE CC0 packs instead of the paid Synty POLYGON Office pack:
//   Kenney Furniture Kit        https://kenney.nl/assets/furniture-kit            (furniture, walls, floors)
//   Quaternius Ultimate Modular Men + Women  https://quaternius.com               (people; the "Humanoid Rig" folders)
//   Mixamo clips (optional)     https://www.mixamo.com                            (same 11 clips as the Synty build)
//   node build-free.mjs [--assets <folder>] [--mixamo <folder>] [--blender <path>]
// --assets: holds kenney-furniture/ (the unzipped kit), quaternius-men/ and quaternius-women/ (the Humanoid Rig folders).
//           Default: ~/.agent-office/free-assets
// Output goes to ~/.agent-office/premium/models, the same place and file names as the Synty build.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PREMIUM_DIR = process.env.AGENT_OFFICE_PREMIUM_DIR || path.join(os.homedir(), '.agent-office', 'premium');
const OUT = path.join(PREMIUM_DIR, 'models');
const CLIPS = ['Breathing Idle', 'Typing', 'Sitting Idle', 'Sitting Talking', 'Walking', 'Running', 'Talking', 'Waving', 'Drinking', 'Clapping', 'Jumping'];
const CHARACTERS = [
  'Boss_Female_01', 'Boss_Male_01', 'Business_Female_01', 'Business_Female_02', 'Business_Female_03', 'Business_Female_04',
  'Business_Male_01', 'Business_Male_02', 'Business_Male_03', 'Business_Male_04', 'Cleaner_Female_01', 'Cleaner_Male_01',
  'Developer_Female_01', 'Developer_Female_02', 'Developer_Male_01', 'Developer_Male_02', 'Security_Female_01', 'Security_Male_01',
].map((n) => `SK_Chr_${n}`);

const args = process.argv.slice(2);
const flag = (name) => { const i = args.indexOf(name); return i >= 0 ? args.splice(i, 2)[1] : null; };
const expand = (p) => path.resolve(p.replace(/^~(?=$|[\/\\])/, os.homedir()));
const ASSETS = expand(flag('--assets') || path.join(os.homedir(), '.agent-office', 'free-assets'));
const mixamoArg = flag('--mixamo');
const blenderArg = flag('--blender');

const ok = (m) => console.log(`✔ ${m}`);
const fail = (m, hint) => { console.log(`✖ ${m}`); if (hint) console.log(`  → ${hint}`); process.exit(1); };

// ---------- 1. the free packs ----------
function findDir(root, test, depth = 0) {
  if (!fs.existsSync(root) || depth > 4) return null;
  if (test(root)) return root;
  for (const e of fs.readdirSync(root, { withFileTypes: true })) {
    if (!e.isDirectory()) continue;
    const hit = findDir(path.join(root, e.name), test, depth + 1);
    if (hit) return hit;
  }
  return null;
}
const KENNEY = findDir(path.join(ASSETS, 'kenney-furniture'), (d) => fs.existsSync(path.join(d, 'desk.glb')) && fs.existsSync(path.join(d, 'wall.glb')));
if (!KENNEY) fail(`Kenney Furniture Kit not found under ${path.join(ASSETS, 'kenney-furniture')}.`, 'Download it free from https://kenney.nl/assets/furniture-kit and unzip it there.');
ok(`Kenney Furniture Kit: ${KENNEY}`);
for (const who of ['men', 'women']) {
  const f = path.join(ASSETS, `quaternius-${who}`, 'Individual Characters', 'FBX');
  if (!fs.existsSync(f)) fail(`Quaternius ${who} characters not found in ${f}.`, `Download the "Humanoid Rig" folder of Ultimate Modular ${who === 'men' ? 'Men' : 'Women'} from https://quaternius.com into ${path.join(ASSETS, `quaternius-${who}`)}.`);
}
// free_to_gltf.py expects <root>/men and <root>/women: give it a folder of links to the two packs.
const QROOT = path.join(PREMIUM_DIR, 'quaternius');
fs.rmSync(QROOT, { recursive: true, force: true });
fs.mkdirSync(QROOT, { recursive: true });
for (const who of ['men', 'women']) fs.symlinkSync(path.join(ASSETS, `quaternius-${who}`), path.join(QROOT, who), 'junction');
ok('Quaternius Ultimate Modular Men + Women');

// ---------- 2. Blender ----------
function findBlender() {
  const tries = [blenderArg, process.env.BLENDER];
  if (process.platform === 'darwin') tries.push('/Applications/Blender.app/Contents/MacOS/Blender', path.join(os.homedir(), 'Applications/Blender.app/Contents/MacOS/Blender'));
  if (process.platform === 'win32') {
    const root = 'C:\\Program Files\\Blender Foundation';
    if (fs.existsSync(root)) for (const d of fs.readdirSync(root).sort().reverse()) tries.push(path.join(root, d, 'blender.exe'));
  }
  for (const t of tries) if (t && fs.existsSync(t)) return t;
  const which = spawnSync(process.platform === 'win32' ? 'where' : 'which', ['blender'], { encoding: 'utf8' });
  return which.status === 0 ? which.stdout.split(/\r?\n/)[0].trim() : null;
}
const BLENDER = findBlender();
if (!BLENDER) fail('Blender was not found.', 'Install Blender 4.2 or newer (free, blender.org), or pass --blender <path>.');
ok(spawnSync(BLENDER, ['--version'], { encoding: 'utf8' }).stdout?.split('\n')[0] ?? 'Blender');

// ---------- 3. Mixamo clips (optional) ----------
function findClips() {
  const home = ['Downloads', 'Desktop', 'Documents'].map((d) => path.join(os.homedir(), d));
  const dirs = [mixamoArg && expand(mixamoArg), path.join(PREMIUM_DIR, 'mixamo'), path.join(ASSETS, 'mixamo'), ...home.map((h) => path.join(h, 'mixamo'))];
  for (const d of dirs) {
    if (!d || !fs.existsSync(d) || !fs.statSync(d).isDirectory()) continue;
    const files = fs.readdirSync(d).filter((f) => f.toLowerCase().endsWith('.fbx'));
    const found = CLIPS.map((c) => files.find((f) => f.toLowerCase().replace(/[_-]/g, ' ').startsWith(c.toLowerCase())));
    if (found.some(Boolean)) return { dir: d, files: found.filter(Boolean).map((f) => path.join(d, f)), missing: CLIPS.filter((_, i) => !found[i]) };
  }
  return null;
}
const clips = findClips();
if (clips) ok(`Animations: ${clips.files.length} of ${CLIPS.length} clips in ${clips.dir}${clips.missing.length ? ` (missing: ${clips.missing.join(', ')})` : ''}`);
else console.log(`• No Mixamo clips found. People will use simple built-in poses.\n  For real animation, put these Mixamo clips (FBX Binary, Without Skin, 30 fps) in ${path.join(ASSETS, 'mixamo')}: ${CLIPS.join(', ')}`);

// ---------- 4. convert ----------
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });
function blender(script, extra, label) {
  return new Promise((resolve) => {
    const t0 = Date.now();
    process.stdout.write(`… ${label}`);
    const p = spawn(BLENDER, ['-b', '--factory-startup', '-P', path.join(HERE, script), '--', ...extra], { stdio: ['ignore', 'pipe', 'pipe'] });
    let log = '';
    p.stdout.on('data', (d) => { log += d; });
    p.stderr.on('data', (d) => { log += d; });
    p.on('close', (code) => {
      const done = /DONE/.test(log);
      process.stdout.write(`\r${done ? '✔' : '✖'} ${label} (${Math.round((Date.now() - t0) / 1000)} s)\n`);
      fs.writeFileSync(path.join(PREMIUM_DIR, 'build.log'), log);
      if (!done) fail(`${label} failed (exit ${code}).`, `Details: ${path.join(PREMIUM_DIR, 'build.log')}`);
      resolve(log);
    });
  });
}
const props = fs.readFileSync(path.join(HERE, 'free_props.txt'), 'utf8').trim().split(/\s+/);
const propLog = await blender('free_to_gltf.py', ['props', KENNEY, OUT, ...props], 'Furniture, walls and floors (Kenney)');
const built = Number(/DONE props (\d+)/.exec(propLog)?.[1] ?? 0);
await blender('free_to_gltf.py', ['chars', QROOT, OUT, ...CHARACTERS], `${CHARACTERS.length} people (Quaternius)`);
if (clips?.files.length) await blender('mixamo_to_synty.py', [path.join(OUT, 'rig.blend'), path.join(OUT, 'synty_anims.glb'), ...clips.files], `${clips.files.length} animations (Mixamo)`);
fs.rmSync(path.join(OUT, 'rig.blend'), { force: true });
fs.rmSync(path.join(OUT, 'rig.blend1'), { force: true });

fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify({ builtAt: new Date().toISOString(), kit: 'free', source: ASSETS, props: built, characters: CHARACTERS.length, clips: clips?.files.length ?? 0 }, null, 1));
ok(`Free premium office built in ${OUT} (${built} pieces; small desk clutter is left out)`);
console.log('  Open it with /agent-office:office, then add /premium/ to the address.');
