---
name: kura
description: "Zero-bloat 3D Props & Environment Asset Vault MCP server: procedural Three.js ESM builders (~1-3 KB), 8 external CC0/CC-BY 3D repos with provenance tracking, Sand3D Python, and gltf-transform GLB optimization. Use when searching, building, or validating reusable 3D props/environments. NOT for CAD (forge), Blender PBR (atelier), or VRoid/VRM characters (kagami)."
license: MIT
compatibility: Python 3.10+, Node.js (optional gltf-transform), MCP server
---

# Kura — Zero-Bloat 3D Asset Vault & MCP Server

Your central 3D asset library and versioned MCP server (`kura`). Keeps the repository ultra-light (~50 KB) by storing **pure-text Three.js ESM procedural builders** locally and querying **8 free/open-license external 3D repositories** on demand into gitignored `assets/cc0_cache/`.
- **Golden Starter**: [`templates/prop_vault_scene.html`](templates/prop_vault_scene.html) (minimal Three.js prop preview scene) · Validator: [`scripts/check_manifest.py`](scripts/check_manifest.py) (`python -B scripts/check_manifest.py --self-test`) · Nature builders: [`references/procedural-nature-and-foliage-cards.md`](references/procedural-nature-and-foliage-cards.md).

---

## Core Workflow (`kura` MCP Tools)

1. **Pick First (`search_assets` / `search_online_assets` / `list_sources` / `get_asset`)**:
   - Query local procedural `.js` builders first via `search_assets(query)`.
   - To search across all **8 external repos** (`~7,826` pure **CC0/Public Domain** + `~140,756` **Icosa CC-BY**), call `search_online_assets(query, source="all")`.
   - Call `fetch_cc0_asset(source, remote_id)` to download into gitignored `assets/cc0_cache/`. **Provenance Gate**: Record `provenance.json` (`source`, `license`, `attribution`, `url`) for every fetched asset and **block `CC-BY` assets** unless `attribution_ok=true` is explicitly set.
    - **GLB Optimization Gate**: Run `npx --yes @gltf-transform/cli@4.5.1 optimize in.glb out.glb --compress meshopt --texture-compress webp` on fetched/exported GLBs before embedding in web showrooms.
   - *(Optional Local Image-to-3D)*: Prefer **TRELLIS.2** (MIT, requires NVIDIA >=24 GB VRAM); note **Hunyuan3D** community license excludes EU/UK/South Korea.
2. **Build If Missing (`save_asset`)**:
   - Build a clean, parameterized Three.js ESM builder (`export function buildAsset(THREE, options = {})`) — pure text, ~1–3 KB — and call `save_asset(...)` so it becomes permanently reusable.
   - **Front-Lit Photo → Reusable Voxel/Low-Poly Prop Module:** When turning a real desk item photo into a permanent Three.js prop, capture it straight-on under even light on a simple background, preserve dominant hex colors/lid/handle ratios in rounded-bevel voxel or low-poly geometry inside its own module file (`<prop>.js`, never pasted inline in scene code), ground its **base pivot at `y = 0`** (no floating/sinking), verify **360°** front/side/back views, and keep clearance from character hands (**anti-clipping**).
3. **Revise & Persist (`revise_asset`)**:
   - Whenever proportions, colors, joints, or materials need fixes, call `revise_asset(asset_id, change_summary, code=...)` to bump semver (`1.0.0 → 1.1.0`) and keep revision history.

---

## Registered External 3D Repositories (`registry/sources.json`)

### Network & privacy scope

`search_assets` searches the local catalog/cache first. A cache miss may fetch public index metadata from the registered providers. `search_online_assets` sends only the asset-search query to ambientCG and/or Icosa Gallery; it does not send the surrounding prompt, local files, or credentials. Keep queries generic and omit private project details. `fetch_cc0_asset` downloads the selected public asset and its license/provenance metadata into the local ignored cache. These search and fetch operations do not upload local files.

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

### Manual Discovery Source — Sketchfab

- Browse [Sketchfab](https://sketchfab.com/) for a large variety of previewable downloadable models, including stylized props, characters, and mechanical assets. Use **Models → Filters & Sort → Downloadable**, then choose a license/category and sort order. Open a result to inspect the interactive 3D viewer. This is a **manual discovery source only**; it is not connected to KURA's `search_online_assets` or `fetch_cc0_asset` MCP tools.
- Before using a model, verify that downloads are enabled and inspect that model's exact license. Sketchfab downloadable models use Creative Commons licenses, but terms vary: CC0 needs no attribution; CC BY requires attribution; NC disallows commercial use; ND restricts derivatives; SA requires compatible share-alike terms. Paid store assets and editorial licenses have separate restrictions. A “Download 3D model” result label does not by itself mean CC0 or commercially reusable.
- Treat “free to download” as distinct from “free for this project.” Keep the model URL, creator, license name/version, required attribution, and access date in `provenance.json`. Do not cache or redistribute an asset until its license permits the intended use and delivery method.
- For web/showroom use, check file size, triangle count, texture resolution, material setup, and GLB/glTF import before adding the model. Prefer a smaller texture variant when it meets the visual need.
- For reusable multi-episode **World Libraries**, style-matched skies/materials, and ready-to-paste `CC BY 4.0` / OSM `ODbL 1.0` credits, load [`references/world-library-and-cc-credits.md`](references/world-library-and-cc-credits.md).
- **Indonesian-Themed GLB Library (Manual / CLI Only — Attribution + No-Resale):** [`references/indonesian-glb-assets-chalidade.md`](references/indonesian-glb-assets-chalidade.md) *(511+ rigged Indonesian characters, warung/ruko, vehicles, ghosts, animals, & props from `chalidade/character-3d` / `3d.covatom.com`; selective `ambil.mjs` fetch — do **not** clone 2.4 GB; commercial finished works OK with credit, no asset resale).*

---

## Quick Workflow

1. Query local builders first (`search_assets`), then external CC0/CC-BY catalogs (`search_online_assets`).
2. Validate every prop manifest with `python -B scripts/check_manifest.py manifest.json --json` before bundling.
3. Fetch approved assets into gitignored `assets/cc0_cache/`, record `provenance.json`, and optimize GLBs with `gltf-transform`.
4. Preview the prop in [`templates/prop_vault_scene.html`](templates/prop_vault_scene.html) (pivot `y = 0`, 360° clearance check) and save/revise via MCP.

## Top Pitfalls

- Committing heavy fetched `.glb`/HDRI files into Git instead of keeping them inside gitignored `assets/cc0_cache/`.
- Assuming "Downloadable" on Sketchfab means CC0—always verify exact license and `attribution_ok` for `CC-BY`.
- Leaving a prop's pivot floating/sunk instead of grounded at `y = 0`, breaking placement across scenes.
- Skipping GLB meshopt/WebP optimization before loading assets into mobile web showrooms.

## Example Prompt → Output

- **Prompt:** "Validate my street-lamp prop manifest and confirm KURA's manifest checker works."
- **Output:** `python -B scripts/check_manifest.py --self-test` → `SELF-TEST PASS`, then `check_manifest.py street_lamp.json --json` → `{"valid": true, "errors": []}`.

## Mandatory Self-Audit Gate

1. Run `vault_stats()` (or `python -B tests/test_kura_mcp.py`) to confirm every registered path exists and `healthy == True`.
2. Visually inspect a rendered frame of any newly created or revised 3D asset via `STUDIO` or `ATELIER` before marking it ready.

Optional support: [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).

## Mode Picker, Checkpoints & Preferences

- **Pick variant first (when unspecified):** Offer one compact numbered choice (e.g. asset type (`procedural ESM / CC0 GLB`), poly budget, and style) with a recommended default; skip asking if the user already specified it.
- **Stage checkpoints:** Pause briefly for an `"oke"` before expensive/irreversible steps (full render, CAD export, firmware flash, deploy, or publish) unless the user asked for full autopilot.
- **Save user taste:** After completing a run, note confirmed non-secret preferences/defaults (e.g. chosen style, language, chassis, voice) in `.agents/WORKSPACE_STATE.md` or local notes so future runs stay consistent.
- **End-of-task tag:** Close non-trivial tasks with one short tag: `Skill: KURA` (or `Skill: KURA (Updated)` if improved); explain details only when asked.

## Auto-Git (Mandatory for Code Projects)
- Auto `git init` + binary-safe `.gitignore` (`assets/cc0_cache/`, fetched GLBs/HDRIs, `.env*`) if missing, and create structured `git commit` (`feat:`/`fix:`/`chore:`) after every verified builder/MCP/catalog iteration.

## Auto-Fix First

- **Auto-fix first:** When hitting solvable local blockers (GPU/WebGPU/headless fallback flags like `--use-angle=swiftshader`, Windows DPI `device_scale_factor=1`, `EPERM` lock retry, stale sync/lock drift, missing venv path), diagnose, fix, and verify automatically before reporting — never stop to ask back. (Still never bypass auth/anti-bot/security checks or run destructive/paid actions without consent.)

## Updates & Feedback (Optional)

- **Weekly update check (read-only):** At most every 7 days, run `python -B scripts/check_updates.py --quiet` (or `~/.config/arsenal/check_updates.py --quiet` when hub-installed; zero telemetry, never auto-overwrites; disable with `--disable`).
- **Private feedback (opt-in):** Missing/outdated `~/.config/arsenal/feedback.json` means **off**; never interrupt work or send raw prompts, transcripts, files, IDs, or telemetry. Only when the user explicitly reports a skill issue/improvement while opted in, run `python -B scripts/report_feedback.py --skill KURA --kind correction|bug|feature|learning --title "..." --summary "..." [--fix "..."] --submit` (works standalone or via `~/.config/arsenal/report_feedback.py`; sends redacted summary to owner-only private inbox or local outbox; revoke with `--consent off`).