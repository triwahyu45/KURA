# Procedural Zero-Photo Nature & Foliage Card Builders (Three.js ESM)

Keep environment asset bundles tiny (`~1–3 KB` pure JS text per builder) while avoiding primitive lollipop trees and plastic boxes.

*(Pairs with `PRISM` `references/procedural-3d-nature-and-wipe.md` for scene lighting, water flow maps, and split-wipe demos.)*

---

## 1. Grounded Nature Builder Checklist

- **Base pivot at `y = 0`:** seat trunks, boulders, hut stilts, and bridge posts cleanly on terrain height `y = sampleHeight(x, z) - sinkMargin` (tiny `0.05–0.15 m` bury prevents floating gaps on slopes).
- **Fractal branching (never cones/spheres):** build woody trunks/branches with recursive tapered segments (`radius *= 0.65`, `len *= 0.74`, yaw spread `±28°–42°`, `maxDepth = 3–4`). Batch static branches with `mergeGeometries` or `InstancedMesh`.
- **Alpha-masked leaf cards:** paint 1 small seeded `256×256` canvas silhouette (palm frond, fern, or leaf cluster) with crisp green variation + **clean alpha mask** (`alphaTest: 0.45`, `THREE.DoubleSide`, `depthWrite: true` for fast sorting without transparency flicker).
- **Procedural `CanvasTexture` materials:** generate tileable wood plank grain, bamboo thatch straw, and mossy rock maps procedurally (zero external photo URLs, 100% offline-safe and CC0-clean).
- **Vertex-color AO cheat (free on mobile!):** multiply `vertexColor` darkness from `0.55` near the ground/inner crown up to `1.0` at sun-exposed outer tips so trees and huts look grounded with **zero post-processing cost**.
- **Color-coded LOD / low-end flag:** pass `{ detail: "low" | "high" }` into every `buildAsset(THREE, options)` builder so weak laptops and phones cut branch segments and foliage card counts automatically.
