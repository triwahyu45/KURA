/**
 * KURA Procedural Asset: pixel_8bit_voxel_prop
 * Retro 8-bit CanvasTexture sprite plane (NearestFilter) + ASCII voxel extruder.
 */
export function buildAsset(THREE, options = {}) {
  const root = new THREE.Group();
  root.name = "pixel_8bit_voxel_prop";

  const pattern = options.pattern ?? [
    "..XXXX..",
    ".XXXXXX.",
    "XX.XX.XX",
    "XXXXXXXX",
    ".XXXXXX.",
    "..X..X..",
    ".X....X.",
    "X......X",
  ];
  const voxelSize = options.voxelSize ?? 0.06;
  const color = options.color ?? 0x22d3ee;

  const mat = new THREE.MeshStandardMaterial({
    color,
    roughness: 0.4,
    metalness: 0.15,
    emissive: color,
    emissiveIntensity: 0.25,
  });

  const geo = new THREE.BoxGeometry(voxelSize * 0.94, voxelSize * 0.94, voxelSize);
  const rows = pattern.length;
  const cols = pattern[0]?.length ?? 0;

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (pattern[r][c] !== ".") {
        const box = new THREE.Mesh(geo, mat);
        box.position.set(
          (c - cols / 2 + 0.5) * voxelSize,
          (rows / 2 - r - 0.5) * voxelSize,
          0
        );
        box.castShadow = true;
        root.add(box);
      }
    }
  }

  return root;
}
