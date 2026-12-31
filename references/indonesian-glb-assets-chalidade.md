# Indonesian 3D GLB Asset Catalog (`chalidade/character-3d`)

Manual / CLI-only external discovery source for **511+ Indonesian-themed GLB assets** (characters, buildings, vehicles, street stalls, animals, folklore ghosts, furniture, and props) previewable at `https://3d.covatom.com/` and hosted at `https://github.com/chalidade/character-3d`.

> **Manual / CLI Source Only:** Not wired into `kura`'s automated 8 CC0/CC-BY MCP endpoints (`registry/sources.json`). Do **not** clone the full repository (~2.4 GB).

## 1. Catalog Snapshot (Verified 2026-12-31)
- **88 Characters** (rigged, animated, facial expressions — MakeHuman/MPFB2 CC0 base + CMU mocap) + **11 Pemuda outfits**
- **33 Folklore Ghosts** (e.g., pocong, kuntilanak, rangda) & **39 Animals** (e.g., cat, cow, komodo)
- **45 Vehicles** (e.g., becak, angkot, motor matic, fire truck)
- **109 Buildings** (e.g., warung, ruko, school) & **43 Street Stalls / Signage**
- **27 Furniture**, **54 Props** (trees, poles, water gallons), & **62 Small Prop Sets**
- **Machine-readable index:** `https://raw.githubusercontent.com/chalidade/character-3d/main/katalog.json`
- **AI guide:** `https://raw.githubusercontent.com/chalidade/character-3d/main/AGENTS.md`

## 2. Zero-Bloat Selective Fetch (Node.js 18+)
Fetch only the exact IDs your project needs into a gitignored asset folder (never commit heavy binaries):

```sh
curl -O https://raw.githubusercontent.com/chalidade/character-3d/main/tools/ambil.mjs
node ambil.mjs --cari motor
node ambil.mjs pemuda motor-matic warung-bu-tini --ke public/aset-3d
```

- **Three.js runtime:** includes helper modules (`src/character.js`, `src/vehicle.js`) with actions (`wave()`, `jump()`, `dance()`, `sit()`, `talk()`, `express('happy')`, `ride(...)`).
- **Unity / Godot / Unreal / Blender:** import the `.glb` directly (rig, animations, expressions, and textures travel inside the GLB; JS helper code is Three.js-only).
- **Web optimization gate:** after fetching, optimize large GLBs with `npx --yes @gltf-transform/cli@4.5.1 optimize in.glb out.glb --compress meshopt --texture-compress webp` if needed.

## 3. License & Provenance Gate (Custom Attribution + No-Resale)
This collection is **NOT CC0 / MIT** — read `LICENSE.md` and `CREDITS.md` before bundling:
- **Allowed:** free personal, client, and **commercial finished works** (games, apps, videos, animations, websites, prints); modifiable; free redistribution with license & credit attached.
- **Forbidden:** **selling the 3D assets themselves** (standalone, in asset packs, paid templates, or paid downloads — modified or unmodified), claiming authorship, or reselling converted CMU motion-capture data directly.
- **Required credit line** (visible to end users in credits / About / description):

```text
Aset 3D oleh chalidade, https://github.com/chalidade/character-3d
```

*(Append a note such as `dimodifikasi` / `modified` if you edit the model, and log exact terms in `provenance.json`.)*
