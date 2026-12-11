import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut, canvasTex } from './engine.js';
import { box, cyl, house } from './shapes.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));

function bill() {
  const tex = canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#3f8f5a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d9f2c4'; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = '#d9f2c4'; g.font = 'bold 60px Osw'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText("SO'M", w / 2, h / 2 + 3);
  });
  const m = new THREE.Mesh(new THREE.BoxGeometry(.42, .006, .2), [0, 0, new THREE.MeshStandardMaterial({ map: tex, roughness: .8 }), 0, 0, 0].map(x => x || new THREE.MeshStandardMaterial({ color: 0x3f8f5a })));
  m.castShadow = true; return m;
}
function calculator() {
  const g = new THREE.Group();
  const body = box(.7, 1.0, .1, 0x1f2633, { roughness: .4 }); g.add(body);
  const scr = box(.56, .2, .02, 0xbfe3c0, { emissive: 0x6fbf73, emissiveIntensity: .25 }); scr.position.set(0, .33, .055); g.add(scr);
  for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) {
    const b = box(.11, .1, .03, k === 3 ? 0xF28C28 : 0x3b4458, { roughness: .5 }); b.position.set(-.21 + k * .14, .1 - r * .14, .06); g.add(b);
  }
  return g;
}
const BR = 0xb5553a;
function brick(col = BR) { return box(.24, .11, .11, col, { roughness: .85 }); }
function paintCan() {
  const tex = canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#f4f6fa'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1f2f5c'; g.fillRect(0, 30, w, 34); g.fillRect(0, h - 64, w, 34);
    g.fillStyle = '#1f2f5c'; g.font = 'bold 110px Osw'; g.textBaseline = 'middle';
    for (let i = 0; i < 3; i++) g.fillText('KRASKA', 40 + i * 340, h / 2 + 4);
  });
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(.3, .3, .42, 48, 1, true), new THREE.MeshStandardMaterial({ map: tex, roughness: .4, metalness: .2, side: THREE.DoubleSide }));
  body.castShadow = true; g.add(body);
  const rim = cyl(.305, .305, .03, 0xc8ccd2, { metalness: .9, roughness: .25 }); rim.position.y = .21; g.add(rim);
  const paint = cyl(.29, .29, .01, 0x3b82d6, { roughness: .2 }); paint.position.y = .205; g.add(paint);
  const bottom = cyl(.3, .3, .01, 0xc8ccd2, { metalness: .9 }); bottom.position.y = -.205; g.add(bottom);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(.3, .008, 8, 48, Math.PI), new THREE.MeshStandardMaterial({ color: 0xc8ccd2, metalness: .9, roughness: .3 }));
  handle.position.y = .21; g.add(handle);
  g.position.y = .21; const w = new THREE.Group(); w.add(g); return w;
}
function numCube(n) {
  const tex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#F28C28'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = 'bold 190px Osw'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(n), w / 2, h / 2 + 10); });
  const m = new THREE.Mesh(new THREE.BoxGeometry(.5, .5, .5), new THREE.MeshStandardMaterial({ map: tex, roughness: .5 }));
  m.castShadow = true; return m;
}
function roll(col = 0xe9d8b4) {
  const tex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#efe3c8'; g.fillRect(0, 0, w, h); g.fillStyle = '#c9a46a'; for (let y = 0; y < 8; y++) for (let x = 0; x < 6; x++) { g.beginPath(); g.arc(20 + x * 44 + (y % 2) * 22, 16 + y * 32, 7, 0, 7); g.fill(); } });
  const m = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, .55, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: .8 }));
  m.castShadow = true; m.position.y = .275; return m;
}
function bag(col = 0xd8d2c4, text = 'SEMENT') {
  const tex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e8e2d4'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f2f5c'; g.fillRect(0, 90, w, 76); g.fillStyle = '#fff'; g.font = 'bold 60px Osw'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, w / 2, 130); });
  const mats = Array.from({ length: 6 }, (_, i) => new THREE.MeshStandardMaterial(i === 4 ? { map: tex, roughness: .9 } : { color: 0xe8e2d4, roughness: .9 }));
  const m = new THREE.Mesh(new THREE.BoxGeometry(.4, .12, .55), mats); m.castShadow = true; m.receiveShadow = true; return m;
}
function pin() {
  const g = new THREE.Group();
  const s = new THREE.Mesh(new THREE.SphereGeometry(.18, 32, 32), new THREE.MeshStandardMaterial({ color: 0xF28C28, roughness: .35 }));
  s.position.y = .55; s.castShadow = true; g.add(s);
  const c = new THREE.Mesh(new THREE.ConeGeometry(.16, .4, 32), new THREE.MeshStandardMaterial({ color: 0xF28C28, roughness: .35 }));
  c.rotation.x = Math.PI; c.position.y = .3; c.castShadow = true; g.add(c);
  const d = new THREE.Mesh(new THREE.SphereGeometry(.07, 16, 16), new THREE.MeshStandardMaterial({ color: 0xffffff })); d.position.set(0, .56, .14); g.add(d);
  return g;
}

export default {
  duration: 46.5,
  words: 'b',
  keywords: ['pul', 'hisob', 'yetmay', 'ortib', 'uchta', 'qoida', 'bir:', 'kraska', 'ikki:', 'kafel', 'uch:', 'oboy', 'perimetr', 'shift', 'rulon', 'zaxira', 'stroy', 'grand', 'bepul', "g'isht", 'shahrixon', 'direkt', 'saqlab'],
  merge: [[['bir', 'litr'], '1 LITR'], [["o'n", 'kvadrat', 'metr'], '10 M²'], [["o'n", 'foiz'], '10%']],
  scenes: [
    // 1. HOOK: money flies away from a half-built house, then calculator
    { start: 0, end: 5.85, build(c) {
      const wall = new THREE.Group(); c.root.add(wall);
      const bricks = [];
      for (let r = 0; r < 7; r++) for (let k = 0; k < 6; k++) {
        if (r > 3 && k > 3 - (r - 4)) continue;
        const b = brick(); b.position.set(-.65 + k * .26 + (r % 2) * .13, .055 + r * .115, 0); wall.add(b); bricks.push(b);
      }
      const bills = Array.from({ length: 14 }, (_, i) => { const b = bill(); c.root.add(b); return b; });
      const calc = calculator(); c.root.add(calc);
      const t1 = c.el("PUL QAYERDA<br>YO'QOLADI?", 'title', 'top:200px;font-size:120px;line-height:1.05');
      const p1 = c.el("DO'KONDA EMAS ✕", 'lab pill dark', 'font-size:56px');
      const p2 = c.el('HISOB-KITOBDA!', 'lab pill', 'font-size:78px');
      return { update(t) {
        c.look([lerp(.6, 0, easeOut(seg(t, 0, 5))), 1.6, lerp(3.6, 4.2, seg(t, 0, 5))], [0, .55, 0]);
        bills.forEach((b, i) => {
          const tt = t * .55 + i / 14;
          const ph = tt % 1;
          b.position.set(Math.sin(i * 2.3) * .7 + ph * Math.cos(i) * .5, .3 + ph * 2.6, .25 + Math.cos(i * 1.7) * .3);
          b.rotation.set(ph * 6 + i, ph * 4 + i, ph * 3);
          b.visible = t < 3.6;
        });
        wall.visible = t < 3.6;
        calc.visible = t >= 3.4;
        S(calc, backOut(seg(t, 3.4, 3.8)));
        calc.position.set(0, .7, .4); calc.rotation.set(-.15, Math.sin(t * 2) * .15, 0);
        c.show(t1, seg(t, .05, .35));
        c.show(p1, seg(t, 3.45, 3.7) - seg(t, 4.5, 4.6)); c.place(p1, V(0, .05, .6), -70);
        c.show(p2, seg(t, 4.67, 4.9)); c.place(p2, V(0, .05, .6), -70);
      } };
    } },
    // 2. TOO LITTLE vs TOO MUCH
    { start: 5.85, end: 12.45, build(c) {
      const L = new THREE.Group(), R = new THREE.Group(); c.root.add(L, R);
      L.position.x = -.62; R.position.x = .62;
      const lb = [], rb = [];
      for (let r = 0; r < 6; r++) for (let k = 0; k < 3; k++) {
        const b = brick(); b.position.set(-.26 + k * .26 + (r % 2) * .06, .055 + r * .115, 0); L.add(b); lb.push({ b, r, k });
        const b2 = brick(); b2.position.copy(b.position); R.add(b2); rb.push(b2);
      }
      const extra = [];
      for (let i = 0; i < 9; i++) { const b = brick(); b.position.set(-.2 + (i % 3) * .25, .055 + Math.floor(i / 3) * .115, .45); b.rotation.y = .3; R.add(b); extra.push(b); }
      const p1 = c.el('YETMAY QOLADI', 'lab pill red', 'font-size:52px');
      const p2 = c.el('ORTIB QOLADI', 'lab pill red', 'font-size:52px');
      const t1 = c.el("KO'Z BILAN CHAMALASH", 'title', 'top:210px;font-size:92px');
      const t2 = c.el('IKKALASI HAM = <span style="color:#FFC531">PUL</span>', 'title', 'top:330px;font-size:92px');
      return { update(t, d, T) {
        c.look([0, 2.2, lerp(5.4, 5.0, seg(t, 0, 6))], [0, .35, .1]);
        lb.forEach(({ b, r, k }) => { const missing = r >= 3 && (r + k) % 2 === 0; b.visible = !(missing && T > 8.56); });
        extra.forEach((b, i) => { const p = easeOut(seg(T, 9.84 + i * .05, 10.15 + i * .05)); b.visible = p > 0; b.position.y = .055 + Math.floor(i / 3) * .115 + (1 - p) * 1.5; });
        c.show(t1, seg(T, 5.9, 6.2) - seg(T, 10.8, 10.9));
        c.show(p1, seg(T, 8.56, 8.8)); c.place(p1, V(-.62, .95, 0), 0, 40);
        c.show(p2, seg(T, 9.84, 10.1)); c.place(p2, V(.62, .95, 0), 0, -40);
        c.show(t2, seg(T, 10.88, 11.1));
      } };
    } },
    // 3. THREE RULES
    { start: 12.45, end: 14.6, build(c) {
      const cubes = [1, 2, 3].map((n, i) => { const m = numCube(n); m.position.x = (i - 1) * .62; c.root.add(m); return m; });
      const t1 = c.el('3 TA QOIDA', 'title', 'top:300px;font-size:160px;color:#FFC531');
      const t2 = c.el('ESLAB QOLING', 'title', 'top:500px;font-size:80px');
      return { update(t) {
        c.look([0, 1.7, 4.3], [0, .3, 0]);
        cubes.forEach((m, i) => { const p = seg(t, .1 + i * .15, .5 + i * .15); const b = p < 1 ? 1 - Math.abs(Math.cos(p * Math.PI * 1.5)) * (1 - p) : 1; m.position.y = .25 + (1 - easeOut(p)) * 2; m.rotation.y = (1 - p) * 2 + Math.sin(t * 2 + i) * .1; });
        c.show(t1, seg(t, .05, .3)); c.show(t2, seg(t, 1.3, 1.5));
      } };
    } },
    // 4. RULE 1 — paint
    { start: 14.6, end: 20.0, build(c) {
      const can = paintCan(); can.position.set(.35, 0, .6); c.root.add(can);
      const wallG = box(1.5, 1.2, .05, 0xf3efe6, { roughness: .9 }); wallG.position.set(-.2, .6, -.2); c.root.add(wallG);
      const paint = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.1), new THREE.MeshStandardMaterial({ color: 0x3b82d6, roughness: .5 }));
      paint.geometry.translate(.7, 0, 0); paint.position.set(-.9, .6, -.17); c.root.add(paint);
      const roller = new THREE.Group();
      const rc = cyl(.05, .05, .32, 0x3b82d6, { roughness: .9 }); rc.rotation.x = 0; roller.add(rc);
      const hd = box(.025, .5, .025, 0xF28C28); hd.position.set(0, -.3, .08); hd.rotation.x = .3; roller.add(hd);
      c.root.add(roller);
      const n = numCube(1); n.scale.setScalar(.5); c.root.add(n);
      const p1 = c.el('1 L ≈ 10 M²', 'lab pill', 'font-size:96px');
      const p2 = c.el('1 QATLAM', 'lab pill dark', 'font-size:50px');
      return { update(t, d, T) {
        c.look([.6, 1.7, 4.7], [0, .6, 0]);
        S(can, backOut(seg(T, 15.4, 15.8)));
        const pp = easeIO(seg(T, 16.2, 19.6));
        paint.scale.x = Math.max(.001, pp);
        roller.visible = T > 16.1;
        roller.position.set(-.9 + 1.4 * pp, .6 + Math.sin(T * 9) * .35, -.1);
        n.position.set(-.6, 1.4, 0); n.rotation.y = Math.sin(T) * .3; S(n, .5 * backOut(seg(T, 14.64, 15.0)));
        c.show(p1, seg(T, 16.92, 17.2)); c.place(p1, V(-.2, 1.55, 0), -40, 120);
        c.show(p2, seg(T, 18.48, 18.7)); c.place(p2, V(.35, .75, .6));
      } };
    } },
    // 5. RULE 2 — tiles +10%
    { start: 20.0, end: 25.15, build(c) {
      const tiles = [];
      const tm = { roughness: .2, metalness: .05 };
      for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) {
        const m = box(.3, .025, .3, (r + k) % 2 ? 0x8fb3c9 : 0x6f97b0, tm); m.position.set(-.48 + k * .32, .0125, -.3 + r * .32); c.root.add(m); tiles.push(m);
      }
      const stack = [0, 1, 2].map(i => { const m = box(.3, .025, .3, 0x8fb3c9, tm); m.position.set(.25, .0125 + i * .03, 1.05); c.root.add(m); return m; });
      const halves = [0, 1].map(i => { const m = box(.15, .025, .3, 0x8fb3c9, tm); c.root.add(m); return m; });
      const n = numCube(2); c.root.add(n);
      const p1 = c.el('+10%', 'lab pill', 'font-size:110px');
      const p2 = c.el('ZAXIRA', 'lab pill dark', 'font-size:48px');
      const p3 = c.el('SINADI!', 'lab pill red', 'font-size:52px');
      return { update(t, d, T) {
        c.look([.6, 3.3, 3.6], [.25, 0, .15]);
        tiles.forEach((m, i) => { const p = seg(T, 20.6 + i * .06, 20.9 + i * .06); m.visible = p > 0; m.position.y = .0125 + (1 - easeOut(p)) * .8; });
        stack.forEach((m, i) => { const p = seg(T, 22.0 + i * .12, 22.3 + i * .12); m.visible = p > 0; m.position.y = .0125 + i * .03 + (1 - easeOut(p)) * .8; m.position.x = .25; m.position.z = 1.05; });
        const cr = seg(T, 23.5, 23.9);
        tiles[15].visible = tiles[15].visible && T < 23.5;
        halves.forEach((h, i) => { h.visible = T >= 23.5; const s = i ? 1 : -1; h.position.set(.48 + s * (.08 + cr * .06), .0125 + cr * .05, .66); h.rotation.z = s * cr * .3; });
        n.position.set(-.55, .75, -.3); n.scale.setScalar(Math.max(.001, .5 * backOut(seg(T, 20.05, 20.4)))); n.rotation.y = Math.sin(T) * .3;
        c.show(p1, seg(T, 21.84, 22.1)); c.place(p1, V(.25, .05, 1.05), -50, -250);
        c.show(p2, seg(T, 22.4, 22.6)); c.place(p2, V(.25, .05, 1.05), 60, -250);
        c.show(p3, seg(T, 23.6, 23.8)); c.place(p3, V(.48, .25, .66), -60, 120);
      } };
    } },
    // 6. RULE 3 — wallpaper
    { start: 25.15, end: 31.55, build(c) {
      const floor = box(1.6, .04, 1.6, 0xcdb48e, { roughness: .8 }); floor.position.y = .02; c.root.add(floor);
      const wb = box(1.6, 1.0, .04, 0xf3efe6, { roughness: .9 }); wb.position.set(0, .54, -.78); c.root.add(wb);
      const wl = box(.04, 1.0, 1.6, 0xebe6dc, { roughness: .9 }); wl.position.set(-.78, .54, 0); c.root.add(wl);
      const wpTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#efe3c8'; g.fillRect(0, 0, w, h); g.fillStyle = '#c9a46a'; for (let y = 0; y < 8; y++) for (let x = 0; x < 6; x++) { g.beginPath(); g.arc(20 + x * 44 + (y % 2) * 22, 16 + y * 32, 7, 0, 7); g.fill(); } });
      wpTex.wrapS = wpTex.wrapT = THREE.RepeatWrapping; wpTex.repeat.set(3, 2);
      const paper = new THREE.Mesh(new THREE.PlaneGeometry(1.56, .96), new THREE.MeshStandardMaterial({ map: wpTex, roughness: .8 }));
      paper.geometry.translate(.78, 0, 0); paper.position.set(-.78, .54, -.755); c.root.add(paper);
      const per = [];
      const pm = { emissive: 0xF28C28, emissiveIntensity: .6 };
      const e1 = box(1.6, .03, .03, 0xF28C28, pm); e1.position.set(0, .06, .8); const e2 = box(.03, .03, 1.6, 0xF28C28, pm); e2.position.set(.8, .06, 0);
      const e3 = box(1.6, .03, .03, 0xF28C28, pm); e3.position.set(0, .06, -.74); const e4 = box(.03, .03, 1.6, 0xF28C28, pm); e4.position.set(-.74, .06, 0);
      per.push(e1, e2, e3, e4); per.forEach(e => c.root.add(e));
      const hgt = box(.03, 1.0, .03, 0xFFC531, { emissive: 0xFFC531, emissiveIntensity: .6 }); hgt.position.set(.8, .54, -.74); c.root.add(hgt);
      const rolls = Array.from({ length: 6 }, (_, i) => { const r = roll(); r.position.set(-.5 + i * .2, .275, .35); c.root.add(r); return r; });
      const extra = roll(); extra.position.set(.7, .275, .55); c.root.add(extra);
      const n = numCube(3); c.root.add(n);
      const p1 = c.el('PERIMETR', 'lab pill', 'font-size:54px');
      const p2 = c.el('BALANDLIK', 'lab pill', 'font-size:54px');
      const p3 = c.el('+1 RULON ZAXIRA', 'lab pill green', 'font-size:60px');
      return { update(t, d, T) {
        c.look([1.9, 2.4, 3.3], [0, .35, 0]);
        paper.scale.x = Math.max(.001, easeIO(seg(T, 25.4, 27.0)));
        per.forEach((e, i) => { const p = seg(T, 26.64 + i * .15, 26.9 + i * .15); e.visible = p > 0; e.scale.set(i % 2 ? 1 : Math.max(.001, p), 1, i % 2 ? Math.max(.001, p) : 1); });
        hgt.visible = T > 27.52; hgt.scale.y = Math.max(.001, easeOut(seg(T, 27.52, 28.0))); hgt.position.y = .04 + .5 * hgt.scale.y;
        rolls.forEach((r, i) => { const p = seg(T, 28.7 + i * .08, 29.0 + i * .08); r.visible = p > 0; r.position.y = .275 + (1 - easeOut(p)) * 1.2; });
        const pe = seg(T, 29.52, 29.9); extra.visible = pe > 0; extra.position.y = .275 + (1 - easeOut(pe)) * 1.4;
        extra.material.emissive = new THREE.Color(0x22A35A); extra.material.emissiveIntensity = .3 * (T > 29.9 ? .5 + .5 * Math.sin(T * 7) : 0);
        n.position.set(-.3, 1.35, -.3); n.scale.setScalar(Math.max(.001, .5 * backOut(seg(T, 25.2, 25.55)))); n.rotation.y = Math.sin(T) * .3;
        c.show(p1, seg(T, 26.64, 26.9) - seg(T, 28.6, 28.8)); c.place(p1, V(.1, .1, .85), 50);
        c.show(p2, seg(T, 27.84, 28.1) - seg(T, 29.4, 29.6)); c.place(p2, V(.8, 1.1, -.74), -10);
        c.show(p3, seg(T, 29.84, 30.1)); c.place(p3, V(.7, .75, .55));
      } };
    } },
    // 7. BRAND: products + pin
    { start: 31.55, end: 40.85, build(c) {
      const items = [];
      const g = new THREE.Group(); c.root.add(g);
      // brick pallet
      const pal = new THREE.Group(); const base = box(.7, .06, .5, 0x9a7148); base.position.y = .03; pal.add(base);
      for (let r = 0; r < 4; r++) for (let k = 0; k < 2; k++) for (let z = 0; z < 4; z++) { const b = box(.24, .11, .11, BR, { roughness: .85 }); b.position.set(-.13 + k * .26, .115 + r * .115, -.18 + z * .12); pal.add(b); }
      pal.position.set(-.75, 0, -.25); g.add(pal); items.push(pal);
      const bags = new THREE.Group(); for (let i = 0; i < 3; i++) { const b = bag(); b.position.y = .06 + i * .12; b.rotation.y = i * .15; bags.add(b); } bags.position.set(.05, 0, -.45); g.add(bags); items.push(bags);
      const can1 = paintCan(); can1.position.set(.75, 0, -.3); g.add(can1); items.push(can1);
      const can2 = paintCan(); can2.scale.setScalar(.7); can2.position.set(.95, 0, .2); g.add(can2); items.push(can2);
      const tiles = new THREE.Group(); for (let i = 0; i < 5; i++) { const t = box(.4, .025, .4, i % 2 ? 0xdfe6ee : 0xc9d3de, { roughness: .2 }); t.position.y = .0125 + i * .027; tiles.add(t); } tiles.position.set(-.25, 0, .4); g.add(tiles); items.push(tiles);
      const rolls = new THREE.Group(); for (let i = 0; i < 3; i++) { const r = roll(); r.position.x = i * .16; rolls.add(r); } rolls.position.set(.3, 0, .55); g.add(rolls); items.push(rolls);
      const p = pin(); p.position.set(0, .9, 0); c.root.add(p);
      const t1 = c.el("HISOBLASHGA<br>VAQT YO'QMI?", 'title', 'top:220px;font-size:110px;line-height:1.05');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">QURILISH MOLLARI</span>', 'brandbar', 'top:200px');
      const p1 = c.el('✓ BEPUL HISOB-KITOB', 'lab pill green', 'font-size:64px');
      const p2 = c.el("G'ISHTDAN OBOYGACHA", 'lab pill', 'font-size:64px');
      const p3 = c.el('📍 SHAHRIXON', 'lab pill dark', 'font-size:70px');
      return { update(t, d, T) {
        const o = .4 + t * .08;
        c.look([Math.sin(o) * 3.9, 2.5, Math.cos(o) * 3.9], [0, .3, 0]);
        items.forEach((it, i) => S(it, backOut(seg(T, 31.7 + i * .18, 32.1 + i * .18)) * (it === can2 ? .7 : 1)));
        c.show(t1, seg(T, 31.6, 31.9) - seg(T, 33.1, 33.3));
        brand.style.opacity = seg(T, 33.28, 33.6); brand.style.transform = `scale(${lerp(.7, 1, backOut(seg(T, 33.28, 33.7)))})`;
        c.show(p1, seg(T, 35.68, 35.95)); p1.style.top = '470px'; p1.style.left = '540px';
        c.show(p2, seg(T, 37.0, 37.3)); p2.style.top = '580px'; p2.style.left = '540px';
        const pp = seg(T, 39.8, 40.3); p.visible = pp > 0; p.position.y = .3 + (1 - easeOut(pp)) * 2; p.rotation.y = T * 2;
        p.position.x = 0; p.position.z = .75;
        c.show(p3, seg(T, 39.85, 40.1)); p3.style.left = '540px'; p3.style.top = '1340px';
      } };
    } },
    // 8. CTA
    { start: 40.85, end: 46.5, build(c) {
      const calc = calculator(); c.root.add(calc);
      const card = c.el(`<div style="font-size:66px;font-weight:700;line-height:1.1">XONA O'LCHAMINI<br><span style="color:#FFC531">DIRECT'GA</span> YUBORING</div>
        <div style="font-size:44px;font-weight:500;margin-top:18px">Material hisobini <b style="color:#7CF0A6">BEPUL</b> qilib beramiz</div>`, 'card', 'top:200px');
      const save = c.el('🔖 SAQLAB QO\'YING', 'lab pill', 'font-size:72px');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">@STROYGRANDUZ</span>', 'brandbar', 'top:1290px');
      return { update(t, d, T) {
        c.look([0, 1.3, 3.3], [0, .75, 0]);
        calc.position.set(0, .62, 0); calc.rotation.set(-.1, Math.sin(t * 1.4) * .35, 0); S(calc, .9 * backOut(seg(t, 0, .4)));
        card.style.opacity = seg(T, 40.9, 41.2); card.style.transform = `translateY(${(1 - easeOut(seg(T, 40.9, 41.3))) * -60}px)`;
        c.show(save, seg(T, 42.8, 43.05)); c.place(save, V(0, .1, .3), 0);
        save.style.top = '1080px';
        brand.style.opacity = seg(T, 45.0, 45.3);
      } };
    } },
  ],
  hideCaption: t => t > 45.1,
};
