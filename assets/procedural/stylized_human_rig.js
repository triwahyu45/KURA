/**
 * KURA Procedural Asset: stylized_human_rig
 * Zack D-style matte-clay articulated 3D character with named pivot groups.
 */
export function buildAsset(THREE, options = {}) {
  const root = new THREE.Group();
  root.name = "stylized_human_rig";

  const skinMat = new THREE.MeshStandardMaterial({
    color: options.skinColor ?? 0xf3d2b3,
    roughness: 0.72,
    metalness: 0.02,
  });
  const shirtMat = new THREE.MeshStandardMaterial({
    color: options.shirtColor ?? 0x3b82f6,
    roughness: 0.75,
  });
  const pantsMat = new THREE.MeshStandardMaterial({
    color: options.pantsColor ?? 0x1e293b,
    roughness: 0.8,
  });

  // Torso pivot
  const torso = new THREE.Group();
  torso.name = "torso";
  torso.position.set(0, 0.95, 0);
  const torsoMesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.36, 8, 16), shirtMat);
  torsoMesh.castShadow = true;
  torso.add(torsoMesh);
  root.add(torso);

  // Head pivot
  const head = new THREE.Group();
  head.name = "head";
  head.position.set(0, 0.42, 0);
  const headMesh = new THREE.Mesh(new THREE.SphereGeometry(0.18, 24, 24), skinMat);
  headMesh.castShadow = true;
  head.add(headMesh);
  torso.add(head);

  // Arms
  const armGeo = new THREE.CapsuleGeometry(0.06, 0.34, 6, 12);
  for (const [name, side] of [["leftArm", -1], ["rightArm", 1]]) {
    const arm = new THREE.Group();
    arm.name = name;
    arm.position.set(side * 0.28, 0.2, 0);
    const armMesh = new THREE.Mesh(armGeo, skinMat);
    armMesh.position.set(0, -0.18, 0);
    armMesh.castShadow = true;
    arm.add(armMesh);
    torso.add(arm);
  }

  // Legs
  const legGeo = new THREE.CapsuleGeometry(0.075, 0.44, 6, 12);
  for (const [name, side] of [["leftLeg", -1], ["rightLeg", 1]]) {
    const leg = new THREE.Group();
    leg.name = name;
    leg.position.set(side * 0.11, 0.65, 0);
    const legMesh = new THREE.Mesh(legGeo, pantsMat);
    legMesh.position.set(0, -0.28, 0);
    legMesh.castShadow = true;
    leg.add(legMesh);
    root.add(leg);
  }

  return root;
}
