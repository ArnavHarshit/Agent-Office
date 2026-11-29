#!/usr/bin/env node
// Puts the free packs and the prebuilt free office back in place, so the premium office works without rebuilding.
//   node assets/restore.mjs [--mixamo <folder with the 11 clips and/or synty_anims.glb>]
// Copies assets/free/* -> ~/.agent-office/free-assets and assets/prebuilt-free/* -> ~/.agent-office/premium/models.
// With --mixamo, also copies the clips (to free-assets/mixamo) and synty_anims.glb (to the models folder).
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.join(os.homedir(), '.agent-office');
const args = process.argv.slice(2);
const i = args.indexOf('--mixamo');
const mixamo = i >= 0 ? path.resolve(args[i + 1].replace(/^~(?=$|[\/\\])/, os.homedir())) : null;

const copy = (from, to) => { fs.cpSync(from, to, { recursive: true, force: true }); console.log(`✔ ${from} -> ${to}`); };
copy(path.join(HERE, 'free'), path.join(ROOT, 'free-assets'));
copy(path.join(HERE, 'prebuilt-free'), path.join(ROOT, 'premium', 'models'));
if (mixamo) {
  for (const f of fs.readdirSync(mixamo)) {
    const src = path.join(mixamo, f);
    if (f === 'synty_anims.glb') copy(src, path.join(ROOT, 'premium', 'models', f));
    else if (f.toLowerCase().endsWith('.fbx')) copy(src, path.join(ROOT, 'free-assets', 'mixamo', f));
  }
}
console.log(mixamo ? 'Done. The premium office has animations.' : 'Done. Add --mixamo <folder> for animations (people use simple poses without them).');
