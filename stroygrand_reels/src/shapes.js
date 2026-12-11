import { THREE, canvasTex } from './engine.js';

// corrugated roofing sheet: profile in XY, extruded along Z
export function sheetGeo({ width = 1.2, length = 2.4, waves = 6, h = .07, thick = .012, seg = 6 } = {}) {
  const pts = [];
  const per = width / waves;
  for (let i = 0; i < waves; i++) {
    const x0 = -width / 2 + i * per;
    pts.push([x0, 0], [x0 + per * .2, 0], [x0 + per * .35, h], [x0 + per * .65, h], [x0 + per * .8, 0]);
  }
  pts.push([width / 2, 0]);
  const s = new THREE.Shape();
  s.moveTo(pts[0][0], pts[0][1]);
  for (const p of pts.slice(1)) s.lineTo(p[0], p[1]);
  for (const p of pts.slice().reverse()) s.lineTo(p[0], p[1] - thick);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: length, bevelEnabled: false, steps: seg });
  g.translate(0, 0, -length / 2);
  g.computeVertexNormals();
  return g;
}

export function sheetMat(color, opts = {}) {
  return new THREE.MeshStandardMaterial({ color, metalness: .55, roughness: .32, envMapIntensity: 1.2, ...opts });
}

export function makeSheet(color, o = {}) {
  const m = new THREE.Mesh(sheetGeo(o), sheetMat(color, o.mat));
  m.castShadow = true; m.receiveShadow = true;
  m.userData.base = m.geometry.attributes.position.array.slice();
  m.userData.len = o.length || 2.4;
  return m;
}

// sag deformation along z (downwards)
export function sag(mesh, amount) {
  const pos = mesh.geometry.attributes.position, base = mesh.userData.base, L = mesh.userData.len;
  for (let i = 0; i < pos.count; i++) {
    const z = base[i * 3 + 2];
    const k = Math.cos(Math.PI * z / L);
    pos.array[i * 3 + 1] = base[i * 3 + 1] - amount * Math.max(0, k);
    pos.array[i * 3 + 0] = base[i * 3 + 0] * (1 + amount * .05 * k);
  }
  pos.needsUpdate = true; mesh.geometry.computeVertexNormals();
}

export function box(w, h, d, color, o = {}) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color, roughness: .6, metalness: 0, ...o }));
  m.castShadow = true; m.receiveShadow = true; return m;
}
export function cyl(rt, rb, h, color, o = {}, segs = 48) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, segs), new THREE.MeshStandardMaterial({ color, roughness: .5, metalness: 0, ...o }));
  m.castShadow = true; m.receiveShadow = true; return m;
}

// simple house with corrugated roof
export function house(roofColor = 0xb3261e, wallColor = 0xf1e6d2) {
  const g = new THREE.Group();
  const walls = box(1.6, .9, 1.2, wallColor, { roughness: .9 }); walls.position.y = .45; g.add(walls);
  // gable triangles
  const tri = new THREE.Shape(); tri.moveTo(-.8, 0); tri.lineTo(.8, 0); tri.lineTo(0, .55); tri.closePath();
  const tg = new THREE.ExtrudeGeometry(tri, { depth: 1.2, bevelEnabled: false });
  const gable = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ color: wallColor, roughness: .9 }));
  gable.position.set(0, .9, -.6); gable.castShadow = true; g.add(gable);
  const door = box(.3, .5, .02, 0x6b4426); door.position.set(0, .25, .61); g.add(door);
  for (const x of [-.5, .5]) { const w = box(.28, .26, .02, 0x9fd3ff, { metalness: .3, roughness: .1 }); w.position.set(x, .5, .61); g.add(w); }
  const slope = Math.atan2(.55, .8), rl = Math.hypot(.8, .55) + .12;
  for (const s of [-1, 1]) {
    const r = makeSheet(roofColor, { width: 1.45, length: rl, waves: 8, h: .035, thick: .01 });
    r.rotation.y = Math.PI / 2;
    const piv = new THREE.Group(); piv.add(r);
    piv.rotation.z = -s * slope; piv.position.set(s * (rl / 2) * Math.cos(slope) - s * .06, .9 + .55 - (rl / 2) * Math.sin(slope) + .03, 0);
    g.add(piv); g.userData['roof' + s] = piv;
  }
  return g;
}

export function snowSystem(n = 260, area = [3, 3], top = 4) {
  const geo = new THREE.SphereGeometry(.018, 6, 6);
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9 });
  const im = new THREE.InstancedMesh(geo, mat, n);
  const d = [];
  let s = 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) d.push([(r() - .5) * area[0], r() * top, (r() - .5) * area[1], .4 + r() * .5, r() * 6]);
  const M = new THREE.Matrix4();
  im.userData.update = (t, floorFn) => {
    for (let i = 0; i < n; i++) {
      const [x, y0, z, sp, ph] = d[i];
      let y = top - ((t * sp + y0) % top);
      const xx = x + Math.sin(t + ph) * .05;
      const f = floorFn ? floorFn(xx, z) : 0;
      if (y < f) y = f;
      M.makeTranslation(xx, y, z); im.setMatrixAt(i, M);
    }
    im.instanceMatrix.needsUpdate = true;
  };
  return im;
}

export function labelTex(text, bg = '#F28C28', fg = '#fff', w = 512, h = 128, font = 'bold 74px Osw') {
  return canvasTex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, w / 2, h / 2 + 4); });
}
