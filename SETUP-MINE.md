# Setting this fork up again

Everything needed is in this repository, except the Mixamo animations, which live in the private repository `ArnavHarshit/agent-office-mixamo` (Adobe's terms don't allow publishing them).

## 1. Install the plugin from this fork
```bash
claude plugin marketplace add ArnavHarshit/Agent-Office
claude plugin install agent-office@agent-office
```
Needs Node.js 18+. The simple office works right away: run `/agent-office:office`.

## 2. Premium office without rebuilding
```bash
git clone https://github.com/ArnavHarshit/Agent-Office
git clone https://github.com/ArnavHarshit/agent-office-mixamo      # private
node Agent-Office/assets/restore.mjs --mixamo agent-office-mixamo
```
Then open `http://127.0.0.1:4777/premium/`.

To rebuild instead (for example after changing `plugin/premium/free_map.py`): install Blender 4.2+, run the restore step above, then `/agent-office:premium-free`.

## 3. If it lags
- Windows: Settings → System → Display → Graphics → add your browser → **High performance**, so it uses the NVIDIA GPU instead of the integrated one.
- Close Blender and other heavy apps; on 8 GB RAM the browser runs out of room.
- The simple office at `http://127.0.0.1:4777` (without `/premium/`) is much lighter.

## What Agent Office is (and isn't)
It visualises Claude Code's sub-agents: each one gets a desk and its tool calls appear live. It does not plan or split work by itself. To have work split across agents, ask Claude Code directly ("plan this and split it across agents"); the office only shows it happening.
