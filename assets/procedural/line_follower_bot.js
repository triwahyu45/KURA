/**
 * KURA Procedural Asset: line_follower_bot
 * Differential-drive fast line follower with configurable sensor boom length.
 */
export function buildAsset(THREE, options = {}) {
  const root = new THREE.Group();
  root.name = "line_follower_bot";

  const boomLen = options.boomLength ?? 0.18;
  const trackW = options.trackWidth ?? 0.14;

  const pcbMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.45, metalness: 0.2 });
  const tireMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.9 });
  const rimMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.35, metalness: 0.7 });
  const battMat = new THREE.MeshStandardMaterial({ color: 0x2563eb, roughness: 0.4 });
  const ledMat = new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x38bdf8, emissiveIntensity: 1.5 });

  // Main rear chassis plate
  const plate = new THREE.Mesh(new THREE.BoxGeometry(trackW, 0.012, 0.12), pcbMat);
  plate.position.set(0, 0.032, 0);
  plate.castShadow = true;
  root.add(plate);

  // Low-CG battery pack
  const batt = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.022, 0.07), battMat);
  batt.position.set(0, 0.049, 0.01);
  root.add(batt);

  // Front sensor boom + 14-sensor LED array
  const boom = new THREE.Mesh(new THREE.BoxGeometry(0.026, 0.008, boomLen), pcbMat);
  boom.position.set(0, 0.03, -0.06 - boomLen / 2);
  root.add(boom);

  const sensorBar = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.01, 0.022), pcbMat);
  sensorBar.position.set(0, 0.024, -0.06 - boomLen);
  root.add(sensorBar);

  const glow = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.004, 0.006), ledMat);
  glow.position.set(0, 0.018, -0.06 - boomLen);
  root.add(glow);

  // Rear differential wheels
  const wheelGeo = new THREE.CylinderGeometry(0.028, 0.028, 0.018, 24);
  for (const [name, side] of [["leftWheel", -1], ["rightWheel", 1]]) {
    const w = new THREE.Mesh(wheelGeo, tireMat);
    w.name = name;
    w.rotation.z = Math.PI / 2;
    w.position.set(side * (trackW / 2 + 0.012), 0.028, 0.02);
    w.castShadow = true;
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.02, 16), rimMat);
    w.add(hub);
    root.add(w);
  }

  return root;
}
