/**
 * KURA Procedural Asset: studio_workbench
 * Persistent moody dark studio workbench with desk lamp and wall monitor.
 */
export function buildAsset(THREE, options = {}) {
  const group = new THREE.Group();
  group.name = "studio_workbench";

  const deskMat = new THREE.MeshStandardMaterial({
    color: options.deskColor ?? 0x2b211a,
    roughness: 0.65,
    metalness: 0.05,
  });
  const floorMat = new THREE.MeshStandardMaterial({
    color: options.floorColor ?? 0x11151c,
    roughness: 0.9,
    metalness: 0.05,
  });
  const metalMat = new THREE.MeshStandardMaterial({
    color: 0x202630,
    roughness: 0.35,
    metalness: 0.85,
  });
  const screenMat = new THREE.MeshStandardMaterial({
    color: 0x0f172a,
    emissive: 0x1e3a5f,
    emissiveIntensity: 0.45,
    roughness: 0.2,
  });

  // Floor plane
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  group.add(floor);

  // Tabletop
  const top = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.08, 1.3), deskMat);
  top.position.set(0, 0.78, 0);
  top.castShadow = true;
  top.receiveShadow = true;
  group.add(top);

  // 4 Steel legs
  const legGeo = new THREE.BoxGeometry(0.06, 0.74, 0.06);
  for (const [lx, lz] of [[-1.18, -0.54], [1.18, -0.54], [-1.18, 0.54], [1.18, 0.54]]) {
    const leg = new THREE.Mesh(legGeo, metalMat);
    leg.position.set(lx, 0.37, lz);
    leg.castShadow = true;
    group.add(leg);
  }

  // Desk lamp
  const lampBase = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.1, 0.03, 24), metalMat);
  lampBase.position.set(-0.95, 0.835, -0.35);
  group.add(lampBase);

  const lampArm = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.48, 12), metalMat);
  lampArm.position.set(-0.95, 1.07, -0.35);
  lampArm.rotation.z = -0.22;
  group.add(lampArm);

  const lampShade = new THREE.Mesh(
    new THREE.ConeGeometry(0.11, 0.14, 24),
    new THREE.MeshStandardMaterial({ color: 0x166534, roughness: 0.4, metalness: 0.3 })
  );
  lampShade.position.set(-0.84, 1.28, -0.35);
  lampShade.rotation.z = -0.55;
  group.add(lampShade);

  // Studio wall monitor
  const monitor = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.65, 0.04), metalMat);
  monitor.position.set(0, 1.48, -0.58);
  group.add(monitor);

  const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.07, 0.57), screenMat);
  screen.position.set(0, 1.48, -0.558);
  screen.name = "monitor_screen";
  group.add(screen);

  return group;
}
