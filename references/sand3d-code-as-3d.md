# Sand3D (`Sandflow-ai/sand3d`) — Token-Compact Declarative Python 3D & 106K+ Code-as-3D Dataset

Declarative Python substrate built on top of headless Blender (`bpy`) that represents 3D objects, named topology, relative parent frames, and kinematic joints in **2–6× fewer tokens** than raw `bpy` or CadQuery (~3.6k-token full API surface), exporting deterministically to **`GLB`**, **`URDF`**, **`USDA`**, **`OBJ`**, and **`STL`**.

---

## 1. Core Authoring Principles (Why It Beats Raw `bpy` for AI Generation)
- **Named Topology & Relative Parent Frames**: Address parts, edges, and faces by semantic name and place children relative to parent frames (eliminates brittle raw XYZ coordinate math and Blender active-selection side effects).
- **Native Kinematic Joints in Code**: Declare hinges, sliders, and continuous rotations directly on named groups (`s3d.group(...)` + `s3d.joint("door_hinge", door, hinge, axis="-Z", range=(0, 143))` or `kind="continuous"`), ready for **`URDF`/`MuJoCo` (`TITAN`)**, **`Three.js` (`PRISM`/`STUDIO`)**, or **Blender (`ATELIER`)**.
- **Deterministic Bit-for-Bit Rebuild**: Running the same `.py` script in headless Blender reproduces the exact geometry and hierarchy every time — ideal for iterative AI revisions.

---

## 2. 106,000+ Open Code-as-3D Datasets (Hugging Face `Sandflow/sand3d-*`)
Each entry ships with its compact `sand3d` Python program, OpenUSD (`.usda`) asset, and preview render:

| Dataset (`Hugging Face`) | Approx. Objects | Best Used For |
| :--- | :--- | :--- |
| `Sandflow/sand3d-objaverse` | ~66,887 | General everyday props, furniture, electronics, appliances |
| `Sandflow/sand3d-cad` | ~24,495 | Mechanical & industrial CAD parts (Zero-To-CAD / CADFS) |
| `Sandflow/sand3d-nature` | ~10,100 | Procedural rocks, trees, grass, moss, water terrains |
| `Sandflow/sand3d-articraft` | ~9,209 | Articulated mechanisms with moving joints/hinges |
| `Sandflow/sand3d-automate` | ~3,169 | Multi-part mechanical assemblies |
| `Sandflow/sand3d-simready` | ~2,334 | Simulation-ready assets (NVIDIA SimReady conventions) |

---

### External robot assets
- [Sloyd robot models](https://www.sloyd.ai/free-3d-models/tag/robot) are visual meshes for previews and web use. Check the individual asset and [export terms](https://www.sloyd.ai/terms-of-use), record license and attribution, and author separate colliders, joints, mass and inertia before physics use. For assets with profile and validation evidence, search [NVIDIA SimReady Central](https://huggingface.co/blog/nvidia/simready-central-assets-robotics-ai-factories).

## 3. When to Pick `sand3d` vs `KURA` Three.js ESM vs `FORGE` (`build123d`)
- **Three.js Web / `STUDIO` / `PRISM` lightweight props (`~1–3 KB`)**: Keep using native `KURA` Three.js ESM builders (`save_asset`).
- **Articulated 3D Assets, Blender (`ATELIER`), USD, or URDF/SimReady Exports**: Use **`sand3d`** (`Sandflow-ai/sand3d`, `sand3d.sandflow.ai`) for 2–6× lower token cost than raw `bpy`, then inspect rendered stills before delivery (never trust one-shot output without visual QA).
- **Precision Engineering B-Rep `.step` & Manufacturing Tolerances**: Use **`FORGE`** (`build123d` / `cadgen` / FreeCAD + 6-Gate STEP Interference QA).
