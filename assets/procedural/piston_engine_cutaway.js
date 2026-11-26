/**
 * KURA Procedural Asset: piston_engine_cutaway
 * Cutaway single-cylinder engine with cooling fins, crank, and piston pivots.
 */
export function buildAsset(THREE, options = {}) {
  const root = new THREE.Group();
  root.name = "piston_engine_cutaway";

  const castMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.65, metalness: 0.7 });
  const steelMat = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.25, metalness: 0.92 });
  const glassMat = new THREE.MeshPhysicalMaterial({ color: 0x94a3b8, transmission: 0.85, roughness: 0.08, transparent: true, opacity: 0.45 });

  // Crankcase block
  const caseBlock = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.18, 0.22), castMat);
  caseBlock.position.y = 0.09;
  caseBlock.castShadow = true;
  root.add(caseBlock);

  // Cylinder sleeve (cutaway open-front look)
  const cyl = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.22, 24, 1, true, 0, Math.PI * 1.4), glassMat);
  cyl.position.y = 0.29;
  cyl.rotation.y = Math.PI * 0.3;
  root.add(cyl);

  // 5 cooling fins
  for (let i = 0; i < 5; i++) {
    const fin = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.008, 0.22), castMat);
    fin.position.y = 0.22 + i * 0.036;
    root.add(fin);
  }

  // Animated piston group
  const piston = new THREE.Group();
  piston.name = "piston";
  piston.position.y = 0.26;
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.068, 0.06, 24), steelMat);
  piston.add(head);
  root.add(piston);

  // Crank flywheel
  const crank = new THREE.Group();
  crank.name = "crank";
  crank.position.set(0, 0.09, 0.12);
  const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.024, 24), steelMat);
  wheel.rotation.x = Math.PI / 2;
  crank.add(wheel);
  root.add(crank);

  return root;
}
