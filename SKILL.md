---
name: KURA
description: Zero-bloat 3D Asset Vault & MCP server combining pure-text Three.js ESM procedural builders (~1-3 KB each) with on-demand connectors to 8 free/open-license external 3D repositories (~148,500+ models, HDRIs, and PBR materials) via Pick -> Build-if-Missing -> Revise-and-Persist.
---

# Kura — Zero-Bloat 3D Asset Vault & MCP Server

Your central 3D asset library and versioned MCP server (`kura`). Keeps the repository ultra-light (~50 KB) by storing **pure-text Three.js ESM procedural builders** locally and querying **8 free/open-license external 3D repositories** on demand into gitignored `assets/cc0_cache/`.

---

## Core Workflow (`kura` MCP Tools)

1. **Pick First (`search_assets` / `search_online_assets` / `list_sources` / `get_asset`)**:
   - Query local procedural `.js` builders first via `search_assets(query)`.
   - To search across all **8 external repos (~148,500+ assets)**, call `search_online_assets(query, source="all")`.
   - Call `fetch_cc0_asset(source, remote_id)` to download and register an external asset locally inside gitignored `assets/cc0_cache/`. For `CC-BY` assets (e.g., `icosa`), preserve the returned `attribution` field.
2. **Build If Missing (`save_asset`)**:
   - Build a clean, parameterized Three.js ESM builder (`export function buildAsset(THREE, options = {})`) — pure text, ~1–3 KB — and call `save_asset(...)` so it becomes permanently reusable.
3. **Revise & Persist (`revise_asset`)**:
   - Whenever proportions, colors, joints, or materials need fixes, call `revise_asset(asset_id, change_summary, code=...)` to bump semver (`1.0.0 → 1.1.0`) and keep revision history.

---

## Registered External 3D Repositories (`registry/sources.json`)

| Source ID | Repository / API | License | Approx. Assets | Best For |
| :--- | :--- | :--- | :--- | :--- |
| `polyhaven` | Poly Haven API | `CC0` | ~2,393 | Photorealistic models, HDRIs, PBR textures |
| `ambientcg` | ambientCG API v2 | `CC0` | ~2,487 | PBR materials, HDRIs, 3D scans |
| `icosa` | Icosa Gallery (Google Poly) | `CC-BY` / `CC0` | ~140,756 | Low-poly/stylized GLTF2 & GLB models |
| `quaternius` | `trebeljahr/quaternius-showcase` | `CC0 / MIT` | ~1,545 | Stylized characters, RPG, vehicles, nature GLBs |
| `toxsam` | `ToxSam/open-source-3D-assets` | `CC0` | ~991 | Curated GLB props & electronics |
| `nasa` | `nasa/NASA-3D-Resources` | `Public Domain` | ~257 | Spacecraft, rovers, planetary GLBs |
| `khronos` | `KhronosGroup/glTF-Sample-Assets` | `CC0 / Sample` | ~123 | Reference PBR GLBs for Three.js/WebGPU QA |
| `kenney` | `KenneyNL/Starter-Kit-*` | `CC0 / MIT` | 30 | Modular platformer & city GLBs |
| `sand3d` *(HF / Python)* | `Sandflow-ai/sand3d` (`Sandflow/sand3d-*`) | Open | ~106,000+ | Compact declarative Python 3D programs (`bpy` -> `GLB`/`URDF`/`USDA`/`STL`, 2–6× fewer tokens; see [`references/sand3d-code-as-3d.md`](references/sand3d-code-as-3d.md)) |

---

## Mandatory Self-Audit Gate

1. Run `vault_stats()` (or `python -B tests/test_kura_mcp.py`) to confirm every registered path exists and `healthy == True`.
2. Visually inspect a rendered frame of any newly created or revised 3D asset via `STUDIO` or `ATELIER` before marking it ready.
