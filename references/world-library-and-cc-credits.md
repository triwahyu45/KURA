# Series World Library & Open-License Attribution Credits

Patterns for reusing real-scale 3D assets, style-matched skies/materials, and keeping **CC BY / ODbL** credits airtight across episodes.

---

## 1. Persistent World Library (Build Once, Reuse Every Episode)
Organize reusable series assets by **World / Stage** rather than duplicating props per shot:
- **Real-Scale Props Pack:** store food, carts, furniture, pots, plates, bottles, jars, tools, and vehicles at **consistent real-world meters** (`y = 0` grounded pivot) so reused sets never look comically oversized or floating.
- **Skies & Surface Materials:** keep a shared sky + PBR/grain material library (e.g., paper grain, plaster, worn wood, tile, wet asphalt) and **re-tint / redraw skies to match each episode's art style** (ink, low-poly, diorama, cel-shaded).
- **World Save-Back on Export:** after exporting a finished episode, offer/auto-register newly built cast rigs, places, and props into the series world manifest so episode 2+ loads instantly.
- **Custom User Library (`My library`):** keep user-supplied SFX, music, fonts, and brand kits tagged locally so channel defaults can restrict music/SFX strictly to user-owned files.

---

## 2. Open-Collection Sourcing & Auto-Attribution Template
Whenever pulling free assets from open collections (Sketchfab, Polyfork, Poly Haven, Solar System Scope, OpenStreetMap):
1. **Verify Exact License First:** *"Downloadable"* ≠ `CC0`. Record `title`, `author`, `source`, `license`, `url`, and `modified: true|false` in the asset manifest.
2. **Keep Raw Binaries Out of Git:** store fetched `.glb`, HDRI, and texture packs inside gitignored `assets/cc0_cache/` — commit only lightweight manifests and credit files.
3. **Auto-Emit Post-Ready Credits:** generate one copy-pasteable credit block for video descriptions / READMEs whenever any `CC BY` or `ODbL` asset is used:

```text
3D / Texture Credits:
- "<Asset Title>" by <Author>, <Source> (<License>, modified)
- Map data © OpenStreetMap contributors, ODbL 1.0
```

4. **Real-City Map Attribution:** any map-derived city flyover (buildings, roads, traffic) built from OpenStreetMap **must** retain `Map data © OpenStreetMap contributors, ODbL 1.0` (cross-reference `ATELIER`'s `real-city-osm-overture-pipeline.md`).
