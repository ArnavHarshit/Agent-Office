---
description: Build the premium 3D Agent Office from FREE CC0 packs (Kenney Furniture Kit + Quaternius Ultimate Modular Men/Women + optional Mixamo clips) instead of the paid Synty pack, then open it
argument-hint: "[--assets <folder>] [--mixamo <folder>]"
allowed-tools: Bash(node:*)
---
Build the premium Agent Office from free packs instead of the paid Synty POLYGON Office pack. Arguments: $ARGUMENTS

The packs live in `~/.agent-office/free-assets` unless the user gave `--assets <folder>`:
- `kenney-furniture/`: the unzipped Kenney Furniture Kit (https://kenney.nl/assets/furniture-kit, CC0)
- `quaternius-men/` and `quaternius-women/`: the "Humanoid Rig" folders of Quaternius Ultimate Modular Men and Ultimate Modular Women (https://quaternius.com, CC0)
- `mixamo/` (optional): the 11 Mixamo clips listed in PREMIUM.md, FBX Binary, Without Skin, 30 fps; Walking and Running "In Place"

Run exactly this (a few minutes; Blender converts everything on this computer):

```
node "${CLAUDE_PLUGIN_ROOT}/premium/build-free.mjs" $ARGUMENTS
```

Then:
- If it ended with "Free premium office built": run `node "${CLAUDE_PLUGIN_ROOT}/office/ctl.mjs" start --open` and tell the user in two short lines that the premium office is open (free models; small desk clutter is left out), and that `/agent-office:setup` gives their project a team if it has none.
- If it printed ✖ lines: tell the user what failed and the fix from the → line (usually: download a pack into the folder it names).
- If it printed that no Mixamo clips were found: mention in one line that people use simple poses until the free Mixamo clips are in `~/.agent-office/free-assets/mixamo`.

Never download or use the paid Synty pack from anywhere other than the user's own Synty account.
