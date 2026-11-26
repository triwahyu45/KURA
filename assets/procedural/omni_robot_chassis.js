/**
 * KURA Procedural Asset: omni_robot_chassis
 * 4-wheel 45-degree omnidirectional robot chassis with electronics deck.
 */
export function buildAsset(THREE, options = {}) {
  const root = new THREE.Group();
  root.name = "omni_robot_chassis";

  const radius = options.radius ?? 0.22;
  const deckMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.45, metalness: 0.6 });
  const accentMat = new THREE.MeshStandardMaterial({ color: 0x38bdf8, roughness: 0.3, metalness: 0.5 });
  const wheelMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.85 });

  const baseDeck = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, 0.018, 32), deckMat);
  baseDeck.position.y = 0.06;
  baseDeck.castShadow = true;
  root.add(baseDeck);

  const upperDeck = new THREE.Mesh(new THREE.CylinderGeometry(radius * 0.85, radius * 0.85, 0.014, 32), deckMat);
  upperDeck.position.y = 0.16;
  upperDeck.castShadow = true;
  root.add(upperDeck);

  const bumper = new THREE.Mesh(new THREE.TorusGeometry(radius + 0.01, 0.008, 12, 48), accentMat);
  bumper.rotation.x = Math.PI / 2;
  bumper.position.y = 0.06;
  root.add(bumper);

  // 4x 45-deg omni wheels
  const wheelGeo = new THREE.CylinderGeometry(0.05, 0.05, 0.028, 24);
  const angles = [Math.PI / 4, (3 * Math.PI) / 4, (5 * Math.PI) / 4, (7 * Math.PI) / 4];
  angles.forEach((ang, idx) => {
    const wg = new THREE.Group();
    wg.name = `wheel_${idx + 1}`;
    wg.position.set(Math.cos(ang) * radius, 0.05, Math.sin(ang) * radius);
    wg.rotation.y = -ang;
    const wm = new THREE.Mesh(wheelGeo, wheelMat);
    wm.rotation.z = Math.PI / 2;
    wm.castShadow = true;
    wg.add(wm);
    root.add(wg);
  });

  return root;
}
