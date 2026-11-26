/**
 * KURA Procedural Asset: cooling_tower_cutaway
 * Cutaway data-center cooling tower with fin pack, water basin, and top fan.
 */
export function buildAsset(THREE, options = {}) {
  const root = new THREE.Group();
  root.name = "cooling_tower_cutaway";

  const frameMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.5, metalness: 0.65 });
  const finMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.85, metalness: 0.05 });
  const waterMat = new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.15, metalness: 0.1, transparent: true, opacity: 0.82 });
  const pipeMat = new THREE.MeshStandardMaterial({ color: 0xd97706, roughness: 0.25, metalness: 0.85 });

  // Outer frame (open front cutaway)
  const backWall = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.8, 0.04), frameMat);
  backWall.position.set(0, 0.4, -0.33);
  root.add(backWall);

  for (const sx of [-0.33, 0.33]) {
    const side = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.8, 0.7), frameMat);
    side.position.set(sx, 0.4, 0);
    root.add(side);
  }

  // Water basin
  const basin = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.12, 0.62), waterMat);
  basin.position.set(0, 0.08, 0);
  root.add(basin);

  // Cooling fin pack
  const finGeo = new THREE.BoxGeometry(0.015, 0.34, 0.52);
  for (let i = -5; i <= 5; i++) {
    const fin = new THREE.Mesh(finGeo, finMat);
    fin.position.set(i * 0.05, 0.42, 0);
    root.add(fin);
  }

  // Spray header pipes
  for (const pz of [-0.14, 0.14]) {
    const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.6, 16), pipeMat);
    pipe.rotation.z = Math.PI / 2;
    pipe.position.set(0, 0.65, pz);
    root.add(pipe);
  }

  // Top fan group
  const fan = new THREE.Group();
  fan.name = "top_fan";
  fan.position.set(0, 0.84, 0);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.04, 16), frameMat);
  fan.add(hub);
  for (let b = 0; b < 4; b++) {
    const blade = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.01, 0.06), finMat);
    blade.rotation.y = (b * Math.PI) / 2;
    blade.position.set(Math.cos(blade.rotation.y) * 0.14, 0, -Math.sin(blade.rotation.y) * 0.14);
    fan.add(blade);
  }
  root.add(fan);

  return root;
}
