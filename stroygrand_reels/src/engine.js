import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export { THREE };

export const W = 1080, H = 1920;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const easeOut = x => 1 - Math.pow(1 - x, 3);
export const easeIn = x => x * x * x;
export const easeIO = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
export const backOut = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
export const lerp = (a, b, x) => a + (b - a) * x;
export const pop = (t, a, d = .35) => backOut(seg(t, a, a + d));

let renderer, scene, camera, cfg, uiRoot, capEl, flash, built = [];

function woodTexture() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 1024;
  const g = c.getContext('2d');
  g.fillStyle = '#b9824f'; g.fillRect(0, 0, 1024, 1024);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 260; i++) {
    const y = rnd() * 1024, a = .04 + rnd() * .1;
    g.strokeStyle = rnd() > .5 ? `rgba(90,50,20,${a})` : `rgba(255,220,170,${a})`;
    g.lineWidth = 1 + rnd() * 5; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= 1024; x += 64) g.lineTo(x, y + Math.sin(x * .01 + i) * 6);
    g.stroke();
  }
  for (let i = 0; i < 4; i++) { g.fillStyle = 'rgba(60,30,10,.18)'; g.fillRect(0, i * 256 + 254, 1024, 3); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export function init(config) {
  cfg = config;
  const stage = document.getElementById('stage');
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  stage.insertBefore(renderer.domElement, stage.firstChild);
  scene = new THREE.Scene();
  scene.background = new THREE.Color(cfg.bg || '#1c2541');
  scene.fog = new THREE.Fog(cfg.bg || '#1c2541', 14, 30);
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture;
  camera = new THREE.PerspectiveCamera(40, W / H, .05, 100);
  const hemi = new THREE.HemisphereLight(0xdfe8ff, 0x3a2a1a, .55); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1dd, 2.4);
  sun.position.set(4, 9, 5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = -6; sc.right = 6; sc.top = 6; sc.bottom = -6; sc.near = 1; sc.far = 30;
  sun.shadow.bias = -.0004; sun.shadow.radius = 4; scene.add(sun);
  // table
  const table = new THREE.Mesh(new THREE.BoxGeometry(9, .3, 6),
    new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: .65, metalness: 0 }));
  table.position.y = -.15; table.receiveShadow = true; scene.add(table);
  uiRoot = document.getElementById('ui');
  capEl = document.createElement('div'); capEl.className = 'cap'; uiRoot.appendChild(capEl);
  flash = document.getElementById('flash');
  // captions
  buildCaptions();
  // scenes
  for (const s of cfg.scenes) {
    const ui = document.createElement('div'); ui.style.cssText = 'position:absolute;inset:0;display:none';
    uiRoot.insertBefore(ui, capEl);
    const root = new THREE.Group(); root.visible = false; scene.add(root);
    const ctx = makeCtx(root, ui);
    const inst = s.build(ctx);
    built.push({ s, root, ui, inst, ctx });
  }
  window.renderFrame = renderFrame;
}

function makeCtx(root, ui) {
  const v = new THREE.Vector3();
  return {
    THREE, root, ui, camera, scene,
    el(html, cls = 'lab', style = '') { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; d.style.cssText += style; ui.appendChild(d); return d; },
    place(el, p, dy = 0, dx = 0) { v.copy(p).project(camera); el.style.left = ((v.x + 1) / 2 * W + dx) + 'px'; el.style.top = ((1 - v.y) / 2 * H + dy) + 'px'; },
    show(el, x, scaleFrom = .6) { el.style.opacity = clamp(x); const tr = el.classList.contains('lab') ? 'translate(-50%,-50%) ' : ''; el.style.transform = tr + `scale(${lerp(scaleFrom, 1, backOut(clamp(x)))})`; },
    look(pos, target) { camera.position.set(...pos); camera.lookAt(new THREE.Vector3(...target)); camera.updateMatrixWorld(true); },
  };
}

let chunks = [];
function buildCaptions() {
  let words = window.WORDS[cfg.words].filter(w => w.w !== '—');
  for (const [seq, rep] of (cfg.merge || [])) {
    for (let i = 0; i + seq.length <= words.length; i++) {
      if (seq.every((s, j) => words[i + j].w.toLowerCase() === s)) {
        words.splice(i, seq.length, { w: rep, s: words[i].s, e: words[i + seq.length - 1].e, k: true });
      }
    }
  }
  const KW = cfg.keywords || [];
  let cur = [];
  const push = () => { if (cur.length) chunks.push(cur); cur = []; };
  words.forEach((w, i) => {
    cur.push(w);
    const endP = /[.,:?!]$/.test(w.w) || w.k;
    const len = cur.map(x => x.w).join(' ').length;
    if (endP || cur.length >= 3 || len > 14) push();
  });
  push();
  chunks.forEach((c, i) => {
    c.start = c[0].s; c.end = i < chunks.length - 1 ? chunks[i + 1][0].s : c[c.length - 1].e + .6;
    c.html = c.map(w => {
      const clean = w.w.replace(/[.,:?!]$/, '');
      const low = clean.toLowerCase();
      const k = w.k || KW.some(x => low.startsWith(x));
      return { clean, k, w };
    });
  });
}

function renderCaption(t) {
  const c = chunks.find(c => t >= c.start - .02 && t < c.end);
  if (!c || (cfg.hideCaption && cfg.hideCaption(t))) { capEl.innerHTML = ''; return; }
  const p = seg(t, c.start - .02, c.start + .12);
  capEl.style.transform = `scale(${lerp(.85, 1, backOut(p))})`;
  capEl.style.opacity = p;
  capEl.innerHTML = c.html.map(x => {
    const active = t >= x.w.s && t < x.w.e + .05;
    const st = active ? 'transform:scale(1.12);' : '';
    return `<span class="${x.k ? 'k' : ''}" style="${st}">${x.clean}</span>`;
  }).join(' ');
}

function renderFrame(t) {
  let flashA = 0;
  for (const b of built) {
    const on = t >= b.s.start && t < b.s.end;
    b.root.visible = on; b.ui.style.display = on ? 'block' : 'none';
    if (on) { b.inst.update(t - b.s.start, b.s.end - b.s.start, t); }
    // cut flash
    const d = Math.abs(t - b.s.start);
    if (b.s.start > 0 && d < .1) flashA = Math.max(flashA, 1 - d / .1);
  }
  flash.style.opacity = flashA * .85;
  renderCaption(t);
  renderer.render(scene, camera);
  return true;
}
