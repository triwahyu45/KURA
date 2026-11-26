---
name: KURA
description: 3D Asset Vault & MCP server combining reusable Three.js ESM procedural builders, a searchable 2,500+ CC0 3D model/HDRI index (Poly Haven + ToxSam), and a Pick -> Build-if-Missing -> Revise-and-Persist workflow for rapid Zack D / 8-bit / engineering 3D videos.
---

# Kura — 3D Asset Vault & MCP Server

Your central 3D asset library and versioned MCP server (`kura`). Eliminates rebuilding common 3D props from scratch by enforcing a **Pick → Build if Missing → Revise & Persist** loop.

---

## Core Workflow (`kura` MCP Tools)

1. **Pick First (`search_assets` / `list_assets` / `get_asset`)**:
   - Before writing any 3D mesh code, query `kura` (`search_assets(query)`).
   - If a local procedural `.js` or cached `.glb` asset exists in `registry/catalog.json`, call `get_asset(asset_id)` and drop it straight into your Three.js / Remotion / Blender scene.
   - If a match exists in the **2,500+ CC0 index** (`registry/cc0_index.json` from Poly Haven & ToxSam), call `fetch_cc0_asset(source, remote_id)` to cache it locally in `assets/cc0_cache/`.
2. **Build If Missing (`save_asset`)**:
   - If no suitable asset exists, build a clean, parameterized Three.js ESM builder (`export function buildAsset(THREE, options = {})`) or export a `.glb` from `FORGE` / `ATELIER`, then call `save_asset(...)` so it becomes permanently reusable.
3. **Revise & Persist (`revise_asset`)**:
   - Whenever the user asks to fix proportions, colors, joints, or materials on an asset, call `revise_asset(asset_id, change_summary, code=...)` to bump its semver (`1.0.0 → 1.1.0`) and save the improved version for all future projects.

---

## Mandatory Self-Audit & Revise-Before-Delivery Gate

Before finishing any 3D asset build or revision:
1. Run `vault_stats()` (or `tests/test_kura_mcp.py`) to confirm every registered catalog path exists and JSON metadata is valid.
2. Visually inspect a rendered frame of any newly created or revised 3D asset via `STUDIO` or `ATELIER` before marking it ready.
