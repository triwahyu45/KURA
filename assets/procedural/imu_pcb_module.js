/**
 * KURA Procedural Asset: imu_pcb_module
 * Blue IMU breakout PCB with gold headers, QFN MEMS chip, and XYZ axis pins.
 */
export function buildAsset(THREE, options = {}) {
  const root = new THREE.Group();
  root.name = "imu_pcb_module";

  const pcbMat = new THREE.MeshStandardMaterial({ color: 0x2563eb, roughness: 0.35, metalness: 0.15 });
  const goldMat = new THREE.MeshStandardMaterial({ color: 0xfbbf24, roughness: 0.25, metalness: 0.9 });
  const chipMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.5, metalness: 0.1 });

  const board = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.014, 0.14), pcbMat);
  board.castShadow = true;
  root.add(board);

  const ic = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.012, 0.045), chipMat);
  ic.position.set(0, 0.013, 0);
  root.add(ic);

  // 8 gold header pins
  const pinGeo = new THREE.CylinderGeometry(0.004, 0.004, 0.032, 8);
  for (let i = 0; i < 8; i++) {
    const pin = new THREE.Mesh(pinGeo, goldMat);
    pin.position.set(-0.07 + i * 0.02, -0.01, 0.055);
    root.add(pin);
  }

  // RGB axis gizmo group
  const axes = new THREE.Group();
  axes.name = "imu_axes";
  const axisColors = [[0xef4444, [0.06, 0, 0], [0, 0, -Math.PI / 2]], [0x22c55e, [0, 0.06, 0], [0, 0, 0]], [0x38bdf8, [0, 0, 0.06], [Math.PI / 2, 0, 0]]];
  for (const [col, pos, rot] of axisColors) {
    const rod = new THREE.Mesh(
      new THREE.CylinderGeometry(0.003, 0.003, 0.1, 8),
      new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.6 })
    );
    rod.position.set(...pos);
    rod.rotation.set(...rot);
    axes.add(rod);
  }
  axes.position.set(0, 0.02, 0);
  root.add(axes);

  return root;
}
