---
name: kura
description: "Zero-bloat 3D Props & Environment Asset Vault MCP server: procedural Three.js ESM builders (~1-3 KB), 8 external CC0/CC-BY 3D repos with provenance tracking, Sand3D Python, and gltf-transform GLB optimization. NOT for CAD (forge), Blender PBR (atelier), or VRoid/VRM characters (kagami)."
license: MIT
compatibility: Python 3.10+, Node.js (optional gltf-transform), MCP server
---

# Kura — Zero-Bloat 3D Asset Vault & MCP Server

Your central 3D asset library and versioned MCP server (`kura`). Keeps the repository ultra-light (~50 KB) by storing **pure-text Three.js ESM procedural builders** locally and querying **8 free/open-license external 3D repositories** on demand into gitignored `assets/cc0_cache/`.

---

## Core Workflow (`kura` MCP Tools)

1. **Pick First (`search_assets` / `search_online_assets` / `list_sources` / `get_asset`)**:
   - Query local procedural `.js` builders first via `search_assets(query)`.
   - To search across all **8 external repos** (`~7,826` pure **CC0/Public Domain** + `~140,756` **Icosa CC-BY**), call `search_online_assets(query, source="all")`.
   - Call `fetch_cc0_asset(source, remote_id)` to download into gitignored `assets/cc0_cache/`. **Provenance Gate**: Record `provenance.json` (`source`, `license`, `attribution`, `url`) for every fetched asset and **block `CC-BY` assets** unless `attribution_ok=true` is explicitly set.
   - **GLB Optimization Gate**: Run `npx @gltf-transform/cli optimize in.glb out.glb --compress meshopt --texture-compress webp` on fetched/exported GLBs before embedding in web showrooms.
   - *(Optional Local Image-to-3D)*: Prefer **TRELLIS.2** (MIT, requires NVIDIA >=24 GB VRAM); note **Hunyuan3D** community license excludes EU/UK/South Korea.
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

## Feedback & Learning (Opt-In)
- **One-Time Consent (`~/.config/arsenal/feedback.json`):** Default is OFF. On the first bug/gap or verified learning when this file does not exist yet, ask the user **once** (`[y/N]`) and save `{"enabled": true|false, "repo": "triwahyu45/ARSENAL"}` so standalone installs never nag twice.
- **When `"enabled": true` & User Approves Preview:** Redact all secrets, tokens, emails, private IPs, and user paths first (zero silent telemetry). Run `python -B ~/.config/arsenal/report_feedback.py --skill KURA --kind bug|learning --title "..." --summary "..." [--fix "..."] [--submit]` if present; otherwise (standalone) run `gh issue create --repo triwahyu45/ARSENAL --label "feedback,bug|learning" --title "[KURA] ..." --body "..."` or output a 1-click pre-filled `https://github.com/triwahyu45/ARSENAL/issues/new?...` URL.
