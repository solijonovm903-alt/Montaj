import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

export const W = 1080, H = 1920, DURATION = 34.7;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const lerp = (a, b, x) => a + (b - a) * x;
const easeIO = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const easeOut = x => 1 - Math.pow(1 - x, 3);
const backOut = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
let seed = 12345; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V = (x, y, z) => new THREE.Vector3(x, y, z);

let renderer, scene, camera, sun, ui, capEl, flashEl;
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .85, metalness: 0, ...o });

// ---------- geometry helpers ----------
function colorize(g, color) {
  g = g.index ? g.toNonIndexed() : g;
  const c = new THREE.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3));
  if (g.attributes.uv) g.deleteAttribute('uv');
  return g;
}
function bx(w, h, d, color, x, y, z, rx = 0, ry = 0, rz = 0) {
  const g = new THREE.BoxGeometry(w, h, d);
  g.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)));
  g.translate(x, y, z); return colorize(g, color);
}
function fluffy(r, detail = 4, amp = .035) {
  let g = new THREE.IcosahedronGeometry(r, detail); g.deleteAttribute('normal'); g.deleteAttribute('uv'); g = mergeVertices(g); const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); const n = v.clone().normalize();
    const k = Math.sin(v.x * 61) * Math.sin(v.y * 57 + 1.3) * Math.sin(v.z * 67 + .7);
    v.addScaledVector(n, k * amp * r); p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
}

// ---------- fox ----------
const OR = 0xd5621f, WH = 0xf3ece2, DK = 0x2a1a12, BK = 0x141010;
function foxBody(simple) {
  const p = [
    bx(.5, .5, 1.15, OR, 0, .85, 0),
    bx(.36, .42, .36, OR, 0, 1.12, .52, -.5),
    bx(.5, .42, .46, OR, 0, 1.36, .7),
    bx(.26, .2, .3, WH, 0, 1.26, 1.0),
    bx(.12, .16, .2, OR, -.16, 1.66, .62, 0, 0, .15),
    bx(.12, .16, .2, OR, .16, 1.66, .62, 0, 0, -.15),
    bx(.3, .3, .8, OR, 0, .95, -.85, .5),
  ];
  if (!simple) p.push(
    bx(.42, .3, .55, WH, 0, .7, .32),
    bx(.54, .2, .32, WH, 0, 1.22, .76),
    bx(.1, .08, .06, BK, 0, 1.33, 1.16),
    bx(.07, .07, .04, BK, -.14, 1.44, .93), bx(.07, .07, .04, BK, .14, 1.44, .93),
    bx(.1, .08, .2, BK, -.17, 1.78, .62, 0, 0, .15), bx(.1, .08, .2, BK, .17, 1.78, .62, 0, 0, -.15),
    bx(.24, .24, .28, WH, 0, 1.17, -1.25, .5),
  );
  return p;
}
function legG(x, z, h = .62) { const g = mergeGeometries([bx(.15, h * .55, .15, OR, 0, -h * .27, 0), bx(.13, h * .5, .13, DK, 0, -h * .75, 0)]); g.translate(x, 0, z); return g; }
function foxGeo(simple) {
  const parts = foxBody(simple);
  if (!simple) for (const [x, z] of [[-.17, .42], [.17, .42], [-.17, -.4], [.17, -.4]]) { const g = legG(0, 0); g.translate(x, .62, z); parts.push(g); }
  else parts.push(bx(.42, .6, 1.0, DK, 0, .3, 0));
  return mergeGeometries(parts);
}
const vcMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, flatShading: true });
function heroFox() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(mergeGeometries(foxBody(false)), vcMat); body.castShadow = true; g.add(body);
  g.userData.legs = [];
  for (const [x, z, ph] of [[-.17, .42, 0], [.17, .42, Math.PI], [-.17, -.4, Math.PI], [.17, -.4, 0]]) {
    const l = new THREE.Mesh(legG(0, 0), vcMat); l.position.set(x, .62, z); l.castShadow = true; l.userData.ph = ph; g.add(l); g.userData.legs.push(l);
  }
  g.userData.body = body; return g;
}
function animFox(f, phase, walk) {
  for (const l of f.userData.legs) l.rotation.x = Math.sin(phase + l.userData.ph) * .55 * walk;
  f.userData.body.position.y = Math.abs(Math.sin(phase)) * .06 * walk;
}

// ---------- chick ----------
const CHICK_COLORS = { yellow: 0xffd21f, white: 0xf7f4ee, black: 0x3a3330, brown: 0xb0703c, blue: 0x8fc8f0, pink: 0xf3a9c8, orange: 0xf29a4a, grey: 0xb8b8b8 };
function chick(colorName = 'yellow', scarf = false) {
  const col = CHICK_COLORS[colorName];
  const g = new THREE.Group(), inner = new THREE.Group(); g.add(inner);
  const fm = std(col, { roughness: 1 });
  const body = new THREE.Mesh(fluffy(.34), fm); body.scale.set(1, .95, 1.02); body.position.y = .52; inner.add(body);
  const head = new THREE.Mesh(fluffy(.27), fm); head.position.set(0, .93, .04); inner.add(head);
  const eyeM = std(0x0b0b0b, { roughness: .2 }), hiM = new THREE.MeshBasicMaterial({ color: 0xffffff });
  for (const s of [-1, 1]) {
    const e = new THREE.Mesh(new THREE.SphereGeometry(.058, 16, 12), eyeM); e.position.set(s * .1, .98, .26); e.scale.z = .6; inner.add(e);
    const h = new THREE.Mesh(new THREE.SphereGeometry(.018, 8, 6), hiM); h.position.set(s * .1 + .018, 1.0, .295); inner.add(h);
    const w = new THREE.Mesh(fluffy(.16, 3), fm); w.scale.set(.45, .85, 1.1); w.position.set(s * .33, .55, -.02); w.rotation.z = s * .25; inner.add(w); g.userData['wing' + s] = w;
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(.025, .025, .24, 8), std(0xf08a1c)); leg.position.set(s * .12, .12, 0); inner.add(leg);
    const foot = new THREE.Mesh(new THREE.BoxGeometry(.1, .03, .14), std(0xf08a1c)); foot.position.set(s * .12, .015, .04); inner.add(foot);
  }
  const beak = new THREE.Mesh(new THREE.ConeGeometry(.075, .16, 4), std(0xf28a14, { flatShading: true })); beak.rotation.x = Math.PI / 2; beak.position.set(0, .9, .32); inner.add(beak);
  for (const [x, rz, h] of [[0, 0, .14], [-.05, .4, .11], [.05, -.4, .11]]) {
    const c = new THREE.Mesh(new THREE.ConeGeometry(.04, h, 6), fm); c.position.set(x, 1.22, .02); c.rotation.z = rz; inner.add(c);
  }
  if (scarf) {
    const sm = std(0xd81e22, { roughness: .9 });
    const t = new THREE.Mesh(new THREE.TorusGeometry(.25, .065, 10, 28), sm); t.rotation.x = Math.PI / 2; t.position.y = .74; inner.add(t);
    const tail = new THREE.Mesh(new THREE.BoxGeometry(.09, .32, .04), sm); tail.position.set(.13, .58, .24); tail.rotation.z = .2; inner.add(tail);
    const tail2 = new THREE.Mesh(new THREE.BoxGeometry(.09, .26, .04), sm); tail2.position.set(.2, .6, .22); tail2.rotation.z = -.15; inner.add(tail2);
  }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; } });
  g.userData.inner = inner; return g;
}
function animChick(c, t, o = {}) {
  const i = c.userData.inner, ph = o.ph || 0;
  const tremble = o.tremble || 0;
  i.position.x = Math.sin(t * 61 + ph) * .012 * tremble;
  i.position.y = Math.abs(Math.sin(t * 4 + ph)) * .02 * (o.idle ?? 1) + (o.hop || 0);
  i.rotation.z = Math.sin(t * 2 + ph) * .03 + Math.sin(t * 53) * .02 * tremble;
  const f = (o.flap || 0) * Math.max(0, Math.sin(t * 22 + ph));
  c.userData['wing-1'].rotation.z = -.25 - f * .7; c.userData['wing1'].rotation.z = .25 + f * .7;
}

// ---------- world ----------
let armyNear, armyFar, nearBase = [], farBase = [], heroes = [], hero, army = [], egg, patch, plusLayer;
const dummy = new THREE.Object3D();

function groundTex() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  g.fillStyle = '#5aa833'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) { const s = rnd(); g.fillStyle = s > .5 ? `rgba(120,200,70,${.15 + rnd() * .2})` : `rgba(40,110,25,${.15 + rnd() * .2})`; g.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 6, 2 + rnd() * 10); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(160, 160); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function skyTex() {
  const c = document.createElement('canvas'); c.width = 4; c.height = 512; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#6fa6d8'); gr.addColorStop(.55, '#bfd8ea'); gr.addColorStop(1, '#dde9ee');
  g.fillStyle = gr; g.fillRect(0, 0, 4, 512); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function patchTex() {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d');
  const gr = g.createRadialGradient(512, 512, 200, 512, 512, 510); gr.addColorStop(0, '#9a6b3e'); gr.addColorStop(.85, '#8a5d34'); gr.addColorStop(1, 'rgba(138,93,52,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(60,35,15,${rnd() * .25})`; const a = rnd() * 6.28, r = rnd() * 420; g.fillRect(512 + Math.cos(a) * r, 512 + Math.sin(a) * r, 4, 4); }
  g.strokeStyle = '#3d2410'; g.lineWidth = 16; g.lineCap = 'round'; g.lineJoin = 'round';
  // fox line (X marks) at top
  for (let i = 0; i < 9; i++) { const x = 260 + i * 63, y = 230; g.beginPath(); g.moveTo(x - 18, y - 18); g.lineTo(x + 18, y + 18); g.moveTo(x + 18, y - 18); g.lineTo(x - 18, y + 18); g.stroke(); }
  // chicks (circles) at bottom with arrows going up
  const arrow = (x0, y0, x1, y1, cx, cy) => {
    g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(cx, cy, x1, y1); g.stroke();
    const a = Math.atan2(y1 - cy, x1 - cx); g.beginPath(); g.moveTo(x1, y1); g.lineTo(x1 - 40 * Math.cos(a - .5), y1 - 40 * Math.sin(a - .5));
    g.moveTo(x1, y1); g.lineTo(x1 - 40 * Math.cos(a + .5), y1 - 40 * Math.sin(a + .5)); g.stroke();
  };
  for (const x of [320, 512, 704]) { g.beginPath(); g.arc(x, 790, 34, 0, 7); g.stroke(); }
  arrow(320, 750, 270, 330, 200, 560); arrow(512, 750, 512, 330, 512, 540); arrow(704, 750, 754, 330, 824, 560);
  g.setLineDash([30, 26]); g.beginPath(); g.moveTo(440, 700); g.lineTo(580, 700); g.stroke();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function eggTex() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  g.fillStyle = '#fbf7ee'; g.fillRect(0, 0, 1024, 512);
  const zig = (y, col, w) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); for (let x = 0; x <= 1024; x += 40) g.lineTo(x, y + ((x / 40) % 2 ? -26 : 26)); g.stroke(); };
  g.fillStyle = '#3a7ad9'; g.fillRect(0, 150, 1024, 22); g.fillRect(0, 340, 1024, 22);
  zig(256, '#e03a2a', 18); g.fillStyle = '#f2c21c'; for (let x = 20; x < 1024; x += 80) { g.beginPath(); g.arc(x, 110, 12, 0, 7); g.fill(); g.beginPath(); g.arc(x + 40, 400, 12, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

function buildWorld() {
  scene.background = skyTex();
  scene.fog = new THREE.Fog(0xd2e3ec, 70, 380);
  scene.add(new THREE.HemisphereLight(0xe6f2ff, 0x4f7a2a, 1.25));
  sun = new THREE.DirectionalLight(0xfff3dc, 2.4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = -16; sc.right = 16; sc.top = 16; sc.bottom = -16; sc.near = 1; sc.far = 80; sun.shadow.bias = -.0005; sun.shadow.normalBias = .02;
  scene.add(sun, sun.target);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600), new THREE.MeshStandardMaterial({ map: groundTex(), roughness: 1 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  // mountains
  const mm = new THREE.MeshBasicMaterial({ color: 0xc9d3dd, fog: false });
  for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), mm); m.scale.set(140 + rnd() * 120, 55 + rnd() * 45, 60); m.position.set(-560 + i * 140, -4, -620 - rnd() * 60); scene.add(m); }
  const mm2 = new THREE.MeshBasicMaterial({ color: 0xa9bccb, fog: false });
  for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), mm2); m.scale.set(160, 40 + rnd() * 30, 50); m.position.set(-500 + i * 170, -4, 560); scene.add(m); }
  // forests (instanced)
  const coneG = mergeGeometries([colorize(new THREE.ConeGeometry(1.6, 4.2, 7), 0x2f6b34).translate(0, 3.4, 0), colorize(new THREE.CylinderGeometry(.25, .3, 1.4, 6), 0x5b3a22).translate(0, .7, 0)]);
  const ballG = mergeGeometries([colorize(new THREE.IcosahedronGeometry(2, 1), 0x4c9a3a).translate(0, 3.4, 0), colorize(new THREE.CylinderGeometry(.25, .3, 1.8, 6), 0x5b3a22).translate(0, .9, 0)]);
  const treeM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, flatShading: true });
  const trees = [];
  for (let i = 0; i < 700; i++) { const a = rnd(); trees.push([(rnd() - .5) * 700, -330 - rnd() * 60, a]); }
  for (let i = 0; i < 260; i++) { const x = (rnd() - .5) * 120, z = 14 + rnd() * 70; if (Math.abs(x + 3) < 6 && z < 16) continue; trees.push([x, z, rnd()]); }
  for (let i = 0; i < 160; i++) { const s = rnd() > .5 ? 1 : -1; trees.push([s * (14 + rnd() * 40), -4 + rnd() * 20, rnd()]); }
  for (const [geo, pick] of [[coneG, a => a < .5], [ballG, a => a >= .5]]) {
    const L = trees.filter(t => pick(t[2])); const im = new THREE.InstancedMesh(geo, treeM, L.length);
    L.forEach((t, i) => { const s = .8 + rnd() * .7; dummy.position.set(t[0], 0, t[1]); dummy.rotation.set(0, rnd() * 6, 0); dummy.scale.set(s, s * (.9 + rnd() * .4), s); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); });
    im.castShadow = true; scene.add(im);
  }
  // grass blades
  const bl = new THREE.BufferGeometry(); bl.setAttribute('position', new THREE.Float32BufferAttribute([-.03, 0, 0, .03, 0, 0, 0, .2, 0], 3)); bl.computeVertexNormals();
  const N = 42000, gm = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide });
  const grass = new THREE.InstancedMesh(bl, gm, N); const col = new THREE.Color();
  let gi = 0;
  for (let n = 0; n < N; n++) {
    const x = (rnd() - .5) * 44, z = -40 + rnd() * 54; if (Math.hypot(x, z - 3) < 2.3) continue; const i = gi++;
    dummy.position.set(x, 0, z); dummy.rotation.set((rnd() - .5) * .5, rnd() * 6.28, (rnd() - .5) * .4); const s = .6 + rnd() * .9; dummy.scale.set(s, s, s); dummy.updateMatrix();
    grass.setMatrixAt(i, dummy.matrix); col.setHSL(.26 + rnd() * .05, .6, .3 + rnd() * .14); grass.setColorAt(i, col);
  }
  grass.count = gi; scene.add(grass);
  // stones
  const stM = std(0x9a9a98, { flatShading: true });
  for (let i = 0; i < 70; i++) { const s = new THREE.Mesh(new THREE.DodecahedronGeometry(.1 + rnd() * .35, 0), stM); s.position.set((rnd() - .5) * 50, .05, -38 + rnd() * 50); s.scale.y = .6; s.rotation.set(rnd(), rnd(), rnd()); s.castShadow = true; scene.add(s); }
  const big = new THREE.Mesh(new THREE.DodecahedronGeometry(1.1, 0), stM); big.position.set(4.5, .4, -3); big.scale.y = .7; big.castShadow = true; scene.add(big);
  // house
  const house = new THREE.Group(); house.position.set(-3.2, 0, 9); house.rotation.y = .25; scene.add(house);
  const wall = new THREE.Mesh(new THREE.BoxGeometry(4, 2.6, 3.4), std(0xf1e8d2)); wall.position.y = 1.3; house.add(wall);
  const roofShape = new THREE.Shape(); roofShape.moveTo(-2.4, 0); roofShape.lineTo(0, 1.8); roofShape.lineTo(2.4, 0); roofShape.lineTo(-2.4, 0);
  const roof = new THREE.Mesh(new THREE.ExtrudeGeometry(roofShape, { depth: 3.9, bevelEnabled: false }), std(0xc6372b, { flatShading: true })); roof.position.set(0, 2.6, -1.95); house.add(roof);
  const ch = new THREE.Mesh(new THREE.BoxGeometry(.5, 1.2, .5), std(0x9c3b2b)); ch.position.set(1.1, 3.8, .3); house.add(ch);
  const door = new THREE.Mesh(new THREE.BoxGeometry(.9, 1.6, .06), std(0x7a4a2a)); door.position.set(.6, .8, -1.72); house.add(door);
  for (const x of [-1.1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(.9, .8, .06), std(0x8fd0f0, { roughness: .2 })); w.position.set(x, 1.5, -1.72); house.add(w); const fr = new THREE.Mesh(new THREE.BoxGeometry(1.05, .95, .04), std(0xffffff)); fr.position.set(x, 1.5, -1.7); house.add(fr); }
  house.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
  // fence
  const fm = std(0xffffff);
  for (let i = 0; i < 34; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(.12, .9, .06), fm); p.position.set(-8 + i * .4, .45, 6.2); p.castShadow = true; scene.add(p); }
  for (const y of [.35, .7]) { const r = new THREE.Mesh(new THREE.BoxGeometry(13.6, .08, .05), fm); r.position.set(-1.4, y, 6.24); scene.add(r); }
  // bushes & flowers
  const bm = std(0x5bb043, { flatShading: true });
  for (const [x, z, s] of [[-6, 5.5, 1], [1.8, 6.8, 1.2], [3.2, 6.5, .8], [-0.5, 7.5, .9], [6, 8, 1.3], [-9, 7, 1.1]]) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 1), bm); b.position.set(x, s * .55, z); b.castShadow = true; scene.add(b); }
  const fl = new THREE.InstancedMesh(new THREE.SphereGeometry(.035, 6, 4), new THREE.MeshLambertMaterial(), 900);
  const fc = [0xff6fa8, 0xffffff, 0xffd23a, 0xb07cff, 0xff8a3a];
  for (let i = 0; i < 900; i++) { const cl = i < 500; const x = cl ? -7 + rnd() * 12 : (rnd() - .5) * 40, z = cl ? 5 + rnd() * 1.1 : 4 + rnd() * 10; dummy.position.set(x, .12 + rnd() * .1, z); dummy.rotation.set(0, 0, 0); dummy.scale.setScalar(1); dummy.updateMatrix(); fl.setMatrixAt(i, dummy.matrix); fl.setColorAt(i, new THREE.Color(fc[i % 5])); }
  scene.add(fl);
  // fox army
  const nearG = foxGeo(false), farG = foxGeo(true);
  for (let z = 0; z < 26; z++) for (let x = -36; x <= 36; x++) nearBase.push([x * 1.7 + (rnd() - .5) * .5, -z * 2.3 + (rnd() - .5) * .6, (rnd() - .5) * .3, .92 + rnd() * .18, rnd() * 6.28]);
  for (let z = 0; z < 110; z++) for (let x = -55; x <= 55; x++) farBase.push([x * 1.7 + (rnd() - .5) * .5, -60 - z * 2.3 + (rnd() - .5) * .6, (rnd() - .5) * .3, .92 + rnd() * .18, rnd() * 6.28]);
  armyNear = new THREE.InstancedMesh(nearG, vcMat, nearBase.length); armyNear.castShadow = true; armyNear.receiveShadow = true; scene.add(armyNear);
  armyFar = new THREE.InstancedMesh(farG, vcMat, farBase.length); scene.add(armyFar);
  armyNear.frustumCulled = armyFar.frustumCulled = false;
  for (let i = 0; i < 7; i++) { const f = heroFox(); f.userData.ph = rnd() * 6; scene.add(f); heroes.push(f); }
  // hero chick + army
  hero = chick('yellow', true); scene.add(hero);
  const cols = ['white', 'black', 'brown', 'white', 'yellow', 'blue', 'pink', 'white', 'orange', 'blue', 'black', 'yellow', 'grey', 'pink', 'brown', 'white'];
  cols.forEach((c, i) => { const k = chick(c); k.visible = false; k.userData.ph = rnd() * 6; scene.add(k); army.push(k); });
  // plan patch
  patch = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 4.6), new THREE.MeshStandardMaterial({ map: patchTex(), transparent: true, roughness: 1, depthWrite: false }));
  patch.rotation.x = -Math.PI / 2; patch.position.set(0, .03, 3); patch.receiveShadow = true; scene.add(patch);
  // egg
  egg = new THREE.Mesh(new THREE.SphereGeometry(.7, 40, 30), std(0xffffff, { map: eggTex(), roughness: .5 })); egg.scale.set(1, 1.3, 1); egg.castShadow = true; scene.add(egg);
}

function setArmy(t, front, walking) {
  const bob = (b, i) => walking ? Math.abs(Math.sin(t * 7 + b[4])) * .07 : Math.sin(t * 1.5 + b[4]) * .01;
  nearBase.forEach((b, i) => { dummy.position.set(b[0], bob(b, i), front + b[1]); dummy.rotation.set(0, b[2], 0); dummy.scale.setScalar(b[3]); dummy.updateMatrix(); armyNear.setMatrixAt(i, dummy.matrix); });
  farBase.forEach((b, i) => { dummy.position.set(b[0], bob(b, i), front + b[1]); dummy.rotation.set(0, b[2], 0); dummy.scale.setScalar(b[3]); dummy.updateMatrix(); armyFar.setMatrixAt(i, dummy.matrix); });
  armyNear.instanceMatrix.needsUpdate = armyFar.instanceMatrix.needsUpdate = true;
}

// army front z over time (they slowly advance)
function armyFront(t) { return -34 + 1.2 * seg(t, 5.4, 8.2) + 5 * seg(t, 20.7, 26) + 1 * seg(t, 26, 70); }

// ---------- UI ----------
function el(html, cls, style = '') { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; d.style.cssText = style; ui.appendChild(d); return d; }
const UI = {};
function show(e, a, s0 = .6) { e.style.opacity = clamp(a); e.style.display = a > 0 ? '' : 'none'; e.style.transform = (e.classList.contains('bub') || e.classList.contains('plus') ? 'translate(-50%,-100%) ' : '') + `scale(${lerp(s0, 1, backOut(clamp(a)))})`; }
function place(e, p) { const v = p.clone().project(camera); e.style.left = clamp((v.x + 1) / 2 * W, 300, 760) + 'px'; e.style.top = ((1 - v.y) / 2 * H) + 'px'; }
const fmtT = s => { s = Math.max(0, Math.floor(s)); const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = s % 60; return [h, m, x].map(n => String(n).padStart(2, '0')).join(':'); };

// captions
let chunks = [];
const KW = ['sariq', 'kichkina', 'kichkinasan', 'tulki', 'qochib', 'tuxum', 'qochmadi', "yolg'iz", 'sen', 'layk', 'izoh', 'obuna', "o'nta", 'izohga', 'davomi'];
function buildCaptions() {
  const words = window.WORDS.map(([w, s, e]) => ({ w, s, e }));
  let cur = [];
  const push = () => { if (cur.length) chunks.push(cur); cur = []; };
  words.forEach(w => { cur.push(w); const len = cur.map(x => x.w).join(' ').length; if (/[.,:?!]$/.test(w.w) || cur.length >= 3 || len > 15) push(); });
  push();
  chunks.forEach((c, i) => {
    c.start = c[0].s; c.end = Math.min(i < chunks.length - 1 ? chunks[i + 1][0].s : c[c.length - 1].e + 1.2, c[c.length - 1].e + .7);
    c.parts = c.map(w => { const clean = w.w.replace(/[.,:?!…]+$/, '').replace(/\.\.\.$/, ''); const low = clean.toLowerCase(); return { clean, k: KW.includes(low), w }; });
  });
}
function renderCaption(t) {
  const c = chunks.find(c => t >= c.start - .03 && t < c.end);
  if (!c) { capEl.innerHTML = ''; return; }
  const p = seg(t, c.start - .03, c.start + .1);
  capEl.style.transform = `scale(${lerp(.8, 1, backOut(p))})`; capEl.style.opacity = p;
  capEl.innerHTML = c.parts.map(x => `<span class="${x.k ? 'k' : ''}" style="${t >= x.w.s && t < x.w.e + .05 ? 'transform:scale(1.1)' : ''}">${x.clean}</span>`).join(' ');
}

// ---------- shots ----------
function look(p, tg, shake = 0, t = 0) {
  camera.position.set(p[0] + Math.sin(t * 37) * shake, p[1] + Math.sin(t * 43 + 1) * shake, p[2]);
  camera.lookAt(tg[0], tg[1], tg[2]); camera.updateMatrixWorld(true);
}
const L = (a, b, x) => a.map((v, i) => lerp(v, b[i], x));
function sunAt(x, z) { sun.position.set(x + 7, 18, z - 12); sun.target.position.set(x, 0, z); sun.target.updateMatrixWorld(); }


// ================= HIKOYA: "Sariq" =================
let fox, nestEgg, nest, laughers = [], friends = [];
const LPOS = [[-1.7, .2], [-1.25, -1.1], [1.25, -1.1], [1.7, .2], [0, 1.6]];
const LCOL = ['white', 'brown', 'black', 'orange', 'grey'];
const FARR = [22.3, 24.6, 27.25, 27.35, 27.45, 27.55, 27.65, 27.75, 27.85, 27.95, 28.05, 28.15];
const FPOS = [[-1.0, -.5], [1.0, -.5], [-1.9, -.2], [1.9, -.2], [-.5, -1.2], [.5, -1.2], [-1.45, -1.1], [1.45, -1.1], [-2.6, .4], [2.6, .4], [-1.3, .7], [1.3, .7]];
const FCOL = ['white', 'black', 'blue', 'pink', 'brown', 'white', 'orange', 'grey', 'blue', 'pink', 'yellow', 'white'];

function buildStory() {
  armyNear.visible = armyFar.visible = false; heroes.forEach(f => f.visible = false);
  army.forEach(c => c.visible = false); egg.visible = false; patch.visible = false;
  hero.scale.setScalar(.85);
  fox = heroFox(); fox.scale.setScalar(1.5); scene.add(fox);
  LCOL.forEach(c => { const k = chick(c); k.scale.setScalar(1.25); k.userData.ph = rnd() * 6; scene.add(k); laughers.push(k); });
  FCOL.forEach(c => { const k = chick(c); k.userData.ph = rnd() * 6; k.visible = false; scene.add(k); friends.push(k); });
  // nest + small egg
  nest = new THREE.Mesh(new THREE.TorusGeometry(.28, .1, 8, 20), std(0x8a5a2b, { flatShading: true })); nest.rotation.x = Math.PI / 2; nest.position.set(0, .08, .85); nest.castShadow = true; scene.add(nest);
  nestEgg = new THREE.Mesh(new THREE.SphereGeometry(.2, 24, 18), std(0xfbf3e4, { roughness: .5 })); nestEgg.scale.set(1, 1.3, 1); nestEgg.position.set(0, .26, .85); nestEgg.castShadow = true; scene.add(nestEgg);
}

function foxZ(t) {
  if (t < 6.2) return -30;
  if (t < 10.05) return lerp(-10, -6.8, seg(t, 6.2, 10.05));
  if (t < 14.94) return lerp(-6.8, -6.3, seg(t, 10.05, 14.94));
  if (t < 16.36) return lerp(-6.3, -3.3, easeOut(seg(t, 14.94, 16.2)));
  if (t < 27.6) return -3.3;
  return lerp(-3.3, -4.6, easeOut(seg(t, 27.6, 28.6))); // fox steps back when friends arrive
}

function updateStory(t) {
  if (t >= 31.5) { updateStory((t - 31.5) * .7); return; }
  // Sariq
  hero.position.set(0, 0, 0); hero.rotation.y = Math.PI;
  const sad = t > 2.6 && t < 6.2 ? 1 : 0;
  hero.userData.inner.rotation.x = .28 * sad;
  const tremble = (t > 14.9 && t < 16.9) || (t > 6.2 && t < 8.8) ? 1 : 0;
  animChick(hero, t, { tremble });
  if (t > 16.9) { const sp = t < 29 ? Math.min(1, seg(t, 16.9, 17.3)) : .4; hero.userData['wing-1'].rotation.z = -.25 - sp * 1.0; hero.userData['wing1'].rotation.z = .25 + sp * 1.0; }
  // fox
  const fz = foxZ(t); fox.visible = t >= 6.2; fox.position.set(0, 0, fz); fox.rotation.y = 0;
  const walking = (t > 6.2 && t < 10.05) || (t > 14.94 && t < 16.2) || (t > 27.6 && t < 28.6);
  animFox(fox, t * (t > 27.6 ? -8 : 6), walking ? 1 : .05);
  // laughers
  laughers.forEach((c, i) => {
    const [x, z] = LPOS[i];
    if (t < 8.82) {
      c.visible = t > 2.4; c.position.set(x, 0, z); c.rotation.y = Math.atan2(-x, -z);
      const laugh = t > 2.64 && t < 6.22;
      animChick(c, t, { ph: c.userData.ph, flap: laugh ? 1 : 0, hop: laugh ? Math.abs(Math.sin(t * 9 + i)) * .12 : 0, tremble: t > 7.6 ? 1 : 0 });
    } else {
      // run away: away from fox (+z) and outward
      const k = seg(t, 8.82, 10.05), d = V(x * 1.4, 0, (z + 2.5)).normalize();
      c.visible = t < 10.05; c.position.set(x + d.x * k * 9, 0, z + d.z * k * 9); c.rotation.y = Math.atan2(d.x, d.z);
      animChick(c, t, { ph: c.userData.ph, flap: 1, hop: Math.abs(Math.sin(t * 16 + i)) * .2 });
    }
  });
  nest.visible = nestEgg.visible = t >= 11.64;
  nestEgg.rotation.z = Math.sin(t * 3) * .04;
  // friends drop in
  friends.forEach((c, i) => {
    const a = FARR[i]; c.visible = t >= a - .5; if (!c.visible) return;
    const [x, z] = FPOS[i]; const d = seg(t, a - .5, a);
    let y = (1 - d * d) * 6; if (d >= 1) y = Math.abs(Math.sin(seg(t, a, a + .35) * Math.PI)) * .25 * (1 - seg(t, a, a + .35));
    c.position.set(x, y, z); c.rotation.y = Math.PI + Math.sin(i) * .2;
    animChick(c, t, { ph: c.userData.ph, flap: t < a + .4 ? 1 : 0 });
  });
}

function buildUI() {
  UI.name = el('🐥 SARIQ', 'title', 'top:300px;left:330px;right:330px;font-size:64px;background:#FFD23A;color:#111;-webkit-text-stroke:0;text-shadow:none;border:6px solid #111;border-radius:40px;padding:6px 0');
  UI.ha1 = el('HA-HA-HA! 😂', 'bub'); UI.ha2 = el('KICHKINTOY! 🤭', 'bub');
  UI.hud = el('<div class="pill c"></div>', 'hud');
  UI.rows = el([['👍', 'LAYK', '+1'], ['💬', 'IZOH', '+1'], ['🔔', "OBUNA BO'L", '+10']]
    .map(r => `<div class="row"><span class="ic">${r[0]}</span><span class="lb">${r[1]}</span><span class="v">${r[2]}</span></div>`).join(''), 'rows');
  UI.plus = el('', 'plus');
  UI.endTitle = el("SARIQ NIMA QILSIN?<br><span class=y>IZOHGA YOZ 👇</span>", 'title', 'top:230px;font-size:84px;line-height:1.15');
  UI.part = el('DAVOMI 2-QISMDA', 'title', 'top:470px;left:270px;right:270px;font-size:50px;background:#ff3b3b;border-radius:40px;padding:10px 0;-webkit-text-stroke:0;text-shadow:0 5px 0 rgba(0,0,0,.35);border:6px solid #111');
  capEl = el('', 'cap');
}
function placeC(e, p) { const v = p.clone().project(camera); e.style.left = ((v.x + 1) / 2 * W) + 'px'; e.style.top = ((1 - v.y) / 2 * H) + 'px'; }

function updateUI(t) {
  // name tag above Sariq in first shot
  const nOn = t < 2.62 ? seg(t, .4, .65) : 0;
  UI.name.style.display = nOn > 0 ? '' : 'none'; UI.name.style.opacity = nOn;
  UI.name.style.transform = `scale(${lerp(.5, 1, backOut(nOn))})`;
  const h1 = t > 3.0 && t < 6.22, h2 = t > 4.5 && t < 6.22;
  show(UI.ha1, h1 ? seg(t, 3.0, 3.2) : 0); show(UI.ha2, h2 ? seg(t, 4.5, 4.7) : 0);
  if (h1) place(UI.ha1, laughers[1].position.clone().add(V(0, 1.75, 0)));
  if (h2) place(UI.ha2, laughers[2].position.clone().add(V(0, 1.75, 0)));
  const hudOn = t >= 21.84 && t < 29;
  show(UI.hud, hudOn ? 1 : 0, 1);
  let n = 0; FARR.forEach(a => { if (t >= a) n++; });
  UI.hud.children[0].innerHTML = `🐥 DO'STLAR: ${n}`;
  const rowT = [21.84, 24.21, 26.16];
  [...UI.rows.children].forEach((r, i) => { const a = seg(t, rowT[i], rowT[i] + .25); r.style.opacity = a; r.style.transform = `scale(${lerp(.5, 1, backOut(a))})`; r.classList.toggle('on', t >= rowT[i] && t < (rowT[i + 1] ?? 29)); });
  show(UI.rows, t >= 21.84 && t < 29 ? 1 : 0, 1);
  const pops = [[22.3, "+1 DO'ST"], [24.6, "+1 DO'ST"], [27.3, "+10 DO'ST"]];
  const cur = pops.find(p => t >= p[0] && t < p[0] + 1.3);
  if (cur) { UI.plus.textContent = cur[1]; const a = seg(t, cur[0], cur[0] + .2) * (1 - seg(t, cur[0] + 1.0, cur[0] + 1.3)); show(UI.plus, a); UI.plus.style.left = '540px'; UI.plus.style.top = (900 - seg(t, cur[0], cur[0] + 1.3) * 90) + 'px'; } else show(UI.plus, 0);
  show(UI.endTitle, t >= 29 && t < 31.5 ? seg(t, 29, 29.3) : 0, .5);
  show(UI.part, t >= 30.2 && t < 31.5 ? seg(t, 30.2, 30.45) : 0, .5);
}

const SHOTS = [
  [0, 2.62, (t, l) => { const x = easeOut(seg(l, 0, 2.6)); look(L([0.3, .8, -2.2], [0.15, .78, -1.7], x), [0, .7, 0]); sunAt(0, 0); }],
  [2.62, 6.22, (t, l) => { const x = seg(l, 0, 3.6); look(L([1.6, 2.1, -4.6], [1.2, 1.9, -4.0], x), [0, .5, -.2]); sunAt(0, 0); }],
  [6.22, 8.82, (t, l) => { const x = seg(l, 0, 2.6); look(L([.7, .35, -1.4], [.6, .33, -1.7], x), [0, 1.7, -12], .02 * Math.abs(Math.sin(t * 6)), t); sunAt(0, -6); }],
  [8.82, 10.05, (t, l) => { look([0, 4.2, -6.5], [0, .3, .6]); sunAt(0, 0); }],
  [10.05, 11.64, (t, l) => { const x = seg(l, 0, 1.6); look(L([0, 2.4, 5.2], [0, 2.1, 4.6], x), [0, .7, -8]); sunAt(0, -2); }],
  [11.64, 14.94, (t, l) => { const x = easeIO(seg(l, 0, 3.3)); const a = lerp(-1.1, 1.05, x); look([Math.sin(a) * 1.9 + .2, lerp(.7, .9, x), -Math.cos(a) * 1.9 + .4], [0, lerp(.65, .4, x), lerp(0, .5, x)]); sunAt(0, 0); }],
  [14.94, 16.36, (t, l) => { look([.45, .95, 1.7], [0, 1.6, -3.5], .03 * (l < 1.3 ? 1 : 0), t); sunAt(0, -2); }],
  [16.36, 18.16, (t, l) => { const x = easeOut(seg(l, 0, 1.8)); look(L([0, .5, -2.1], [0, .45, -1.6], x), [0, .8, 0]); sunAt(0, 0); }],
  [18.16, 21.84, (t, l) => { const x = seg(l, 0, 3.7); look(L([-9.5, 1.8, -1.5], [-8.3, 1.6, -1.6], x), [0, 1.1, -1.6]); sunAt(0, -1); }],
  [21.84, 29.0, (t, l) => { const x = seg(l, 0, 7.2); look(L([2.6, 2.6, 2.9], [3.1, 3.0, 3.6], x), [0, .7, -1.4]); sunAt(0, -1); }],
  [29.0, 31.5, (t, l) => { const x = seg(l, 0, 2.5); look(L([0, 1.6, 3.0], [0, 1.8, 3.5], x), [0, 1.0, -3]); sunAt(0, -1); }],
  // flashback: ends exactly on the first frame's camera, so the video loops
  [31.5, 99, (t, l) => { const x = easeIO(seg(l, 0, 3.2)); look(L([0.7, 1.05, -3.6], [0.3, .8, -2.2], x), [0, .7, 0]); sunAt(0, 0); }],
];

function renderFrame(t) {
  const s = SHOTS.find(s => t >= s[0] && t < s[1]) || SHOTS[SHOTS.length - 1];
  updateStory(t);
  s[2](t, t - s[0]);
  updateUI(t);
  let f = 0; for (const s of SHOTS) { const d = t - s[0]; if (s[0] > 0 && d >= 0 && d < .08) f = Math.max(f, (1 - d / .08) * .3); }
  f = Math.max(f, 1 - seg(t, 0, .25), seg(t, DURATION - .3, DURATION - 1 / 30));
  flashEl.style.opacity = f;
  renderCaption(t);
  renderer.render(scene, camera);
  return true;
}

function renderCover() {
  updateStory(17.6); fox.position.z = -3.6; friends.forEach(f => f.visible = false);
  hero.rotation.y = -.27; nest.visible = nestEgg.visible = false; look([-.55, .7, 2.1], [.35, 1.95, -4]); sunAt(0, -1); sun.position.set(-5, 14, 12);
  [...ui.children].forEach(e => e.style.display = 'none');
  el("KICHKINA JO'JA", 'title', 'top:90px;font-size:112px');
  el('VS', 'title', 'top:220px;font-size:96px;color:#ff3b3b;-webkit-text-stroke:16px #111');
  el('<span class=y>KATTA TULKI</span>', 'title', 'top:335px;font-size:112px');
  el('SEN YORDAM BERASANMI?', 'title', 'top:1660px;font-size:66px;-webkit-text-stroke:12px #111');
  flashEl.style.opacity = 0; renderer.render(scene, camera);
}

export function init() {
  const stage = document.getElementById('stage');
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  stage.insertBefore(renderer.domElement, stage.firstChild);
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(50, W / H, .05, 2000);
  ui = document.getElementById('ui'); flashEl = document.getElementById('flash');
  buildWorld(); buildStory(); buildUI(); buildCaptions();
  window.renderFrame = renderFrame; window.renderCover = renderCover; window.DURATION = DURATION;
}
