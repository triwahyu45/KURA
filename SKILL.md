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
    - **GLB Optimization Gate**: Run `npx --yes @gltf-transform/cli@4.5.1 optimize in.glb out.glb --compress meshopt --texture-compress webp` on fetched/exported GLBs before embedding in web showrooms.
   - *(Optional Local Image-to-3D)*: Prefer **TRELLIS.2** (MIT, requires NVIDIA >=24 GB VRAM); note **Hunyuan3D** community license excludes EU/UK/South Korea.
2. **Build If Missing (`save_asset`)**:
   - Build a clean, parameterized Three.js ESM builder (`export function buildAsset(THREE, options = {})`) — pure text, ~1–3 KB — and call `save_asset(...)` so it becomes permanently reusable.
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

---

## Mandatory Self-Audit Gate

1. Run `vault_stats()` (or `python -B tests/test_kura_mcp.py`) to confirm every registered path exists and `healthy == True`.
2. Visually inspect a rendered frame of any newly created or revised 3D asset via `STUDIO` or `ATELIER` before marking it ready.

## Weekly Update Check (Read-Only)

At most once every 7 days, if `~/.config/arsenal/check_updates.py` exists, run `python -B ~/.config/arsenal/check_updates.py --quiet`. It compares local commit SHAs against public `triwahyu45/ARSENAL/skills.lock` over HTTPS with zero telemetry, zero user/device identifiers, and never auto-overwrites files. When an update exists, notify the user with the manual update command (`git pull --ff-only` or re-run the installer); stay silent otherwise. Disable anytime with `--disable`.

## Optional Skill Feedback (One-Time Consent)

The ARSENAL installer asks once (default **off**). Standalone setup may offer the same choice once during installation. During tasks, missing or outdated `~/.config/arsenal/feedback.json` means off. Never interrupt work for feedback or queue reports without opt-in. Consent applies across ARSENAL skills and can be revoked with `python -B ~/.config/arsenal/report_feedback.py --consent off`.

When the user explicitly reports a problem, correction, or improvement to this skill, an opted-in agent may submit only the skill name, category, concise generalized summary, and optional verified fix. Never copy raw prompts, transcripts, files, user/account identifiers, credentials, or passive usage data. Do not ask again for each report after consent.

Use `python -B ~/.config/arsenal/report_feedback.py --skill SKILL --kind correction|bug|feature|learning --title "short title" --summary "sanitized summary" [--fix "verified fix"] --submit`. The helper verifies an owner-only private inbox; if it is unavailable, it keeps the redacted report in the local outbox. Never submit to a public repo, issue, discussion, or URL. If the helper is missing, do not create a public fallback.

