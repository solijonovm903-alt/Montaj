import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut } from './engine.js';
import { makeSheet, box, cyl } from './shapes.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));
// 1 m = .2 units
const WX = 2.0, DZ = 1.6, WH = .6, SV = .1;
const A = 20 * Math.PI / 180, HALF = DZ / 2 + SV, RISE = (DZ / 2) * Math.tan(A), L = HALF / Math.cos(A);
const COLS = 10, CW = (WX + 2 * SV) / COLS, ROWS = 3, RL = .34;
const COL = 0x2f5d8a;

function home() {
  const g = new THREE.Group();
  const walls = box(WX, WH, DZ, 0xf1e6d2, { roughness: .9 }); walls.position.y = WH / 2; g.add(walls);
  const tri = new THREE.Shape(); tri.moveTo(-DZ / 2, 0); tri.lineTo(DZ / 2, 0); tri.lineTo(0, RISE); tri.closePath();
  for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: .02, bevelEnabled: false }), new THREE.MeshStandardMaterial({ color: 0xf1e6d2, roughness: .9 })); m.rotation.y = Math.PI / 2; m.position.set(s * WX / 2 - (s > 0 ? .02 : 0), WH, 0); g.add(m); }
  const door = box(.2, .36, .01, 0x6b4426); door.position.set(0, .18, DZ / 2 + .005); g.add(door);
  for (const x of [-.6, .6]) { const w = box(.22, .18, .01, 0x9fd3ff, { metalness: .3, roughness: .1 }); w.position.set(x, .36, DZ / 2 + .005); g.add(w); }
  const sheets = [[], []];
  [-1, 1].forEach((s, si) => {
    const sl = new THREE.Group(); sl.position.set(0, WH + RISE, 0); sl.rotation.x = s * A; g.add(sl);
    for (let k = 0; k < 4; k++) { const b = box(WX + 2 * SV, .015, .03, 0xb5824d); b.position.set(0, -.015, s * (.06 + k * (L - .1) / 3)); sl.add(b); }
    for (let cI = 0; cI < COLS; cI++) for (let r = 0; r < ROWS; r++) {
      const u = L - RL / 2 - r * ((L - RL) / (ROWS - 1));
      const m = makeSheet(COL, { width: CW + .012, length: RL, waves: 3, h: .016, thick: .005, seg: 1 });
      m.position.set(-WX / 2 - SV + CW / 2 + cI * CW, .002 + r * .004, s * u); sl.add(m);
      m.userData.base = m.position.clone(); m.userData.idx = cI * ROWS + r; sheets[si].push(m);
    }
  });
  g.userData.sheets = sheets; return g;
}
// fill: n sheets of slope si shown
function fill(g, si, n, t0 = 0) {
  g.userData.sheets[si].forEach(m => { const q = easeOut(clamp(n - m.userData.idx)); m.visible = q > 0; m.position.set(m.userData.base.x, m.userData.base.y + (1 - q) * .6, m.userData.base.z); });
}
function dimLine(a, b, col = 0xffc531) {
  const g = new THREE.Group(); const d = b.clone().sub(a), len = d.length();
  const line = cyl(.008, .008, len, col, { emissive: col, emissiveIntensity: .6 }, 8); line.position.copy(a).add(b).multiplyScalar(.5);
  line.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); g.add(line);
  for (const p of [a, b]) { const e = new THREE.Mesh(new THREE.SphereGeometry(.02, 10, 8), new THREE.MeshBasicMaterial({ color: col })); e.position.copy(p); g.add(e); }
  return g;
}
const LK = (c, p, t, k = 2.1) => c.look(p.map((x, i) => t[i] + (x - t[i]) * k), t);
const BRAND = '<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>';
const NOTE = "List: 2 m, foydali eni 1.1 m · qiyalik ≈20°";

export default {
  duration: 37.4,
  words: 'j',
  keywords: ['nechta', 'list', 'uch', 'taxmin', '10', '8', '11', '9', '5', '2', '3ta', '30', '60', 'ikki', 'qiyalik', 'javob', 'hisoblaymiz', 'chetlari', 'ustun', 'topdingizmi', 'izohda', "o'lchamini", 'stroy', 'grand', 'tunukafon', 'obuna'],
  scenes: [
    // 1-2. HOOK + dimensions + countdown
    { start: 0, end: 9.68, build(c) {
      const h = home(); c.root.add(h); fill(h, 0, 0); fill(h, 1, 0);
      const d1 = dimLine(V(-WX / 2, .02, DZ / 2 + .25), V(WX / 2, .02, DZ / 2 + .25)), d2 = dimLine(V(WX / 2 + .25, .02, DZ / 2), V(WX / 2 + .25, .02, -DZ / 2));
      c.root.add(d1, d2);
      const t1 = c.el('BU TOMGA<br><span style="color:#FFC531">NECHTA LIST</span> KETADI?', 'title', 'top:200px;font-size:110px;line-height:1.05');
      const l1 = c.el('10 M', 'lab pill', 'font-size:64px'), l2 = c.el('8 M', 'lab pill', 'font-size:64px'), l3 = c.el('2 QIYALIK', 'lab pill dark', 'font-size:56px');
      const cd = c.el('', 'title', 'top:520px;font-size:260px;color:#FFC531');
      const p1 = c.el('⏱ TAXMIN QILING', 'lab pill red', 'font-size:64px');
      return { update(t) {
        LK(c, [lerp(-1.2, 1.4, easeIO(seg(t, 0, 9.6))), 1.9, 3.4], [0, .35, 0]);
        d1.visible = t > 4.3; d2.visible = t > 5.0;
        c.show(t1, seg(t, .05, .35));
        c.show(p1, seg(t, 2.1, 2.4) - seg(t, 4.0, 4.2)); p1.style.left = '540px'; p1.style.top = '1250px';
        c.show(l1, seg(t, 4.3, 4.6)); c.place(l1, V(0, .02, DZ / 2 + .35), 30);
        c.show(l2, seg(t, 5.0, 5.3)); c.place(l2, V(WX / 2 + .35, .02, 0), 30);
        c.show(l3, seg(t, 6.6, 6.9)); l3.style.left = '540px'; l3.style.top = '1130px';
        const k = t - 7.0; const n = k < 0 ? '' : k < 1 ? '3' : k < 2 ? '2' : k < 2.68 ? '1' : '';
        cd.innerHTML = n; cd.style.opacity = n ? 1 : 0; cd.style.transform = `scale(${n ? 1.25 - .25 * easeOut((k % 1)) : 1})`;
      } };
    } },
    // 3. + overhang -> 11 x 9
    { start: 9.68, end: 14.72, build(c) {
      const h = home(); c.root.add(h); fill(h, 0, 0); fill(h, 1, 0);
      const d1 = dimLine(V(-WX / 2 - SV, .02, DZ / 2 + SV + .2), V(WX / 2 + SV, .02, DZ / 2 + SV + .2)), d2 = dimLine(V(WX / 2 + SV + .2, .02, DZ / 2 + SV), V(WX / 2 + SV + .2, .02, -DZ / 2 - SV));
      c.root.add(d1, d2);
      const t1 = c.el('HISOBLAYMIZ', 'title', 'top:200px;font-size:110px;color:#FFC531');
      const l0 = c.el('+ CHETLARI (0.5 M)', 'lab pill dark', 'font-size:54px');
      const l1 = c.el('11 M', 'lab pill', 'font-size:66px'), l2 = c.el('9 M', 'lab pill', 'font-size:66px');
      return { update(t, d, T) {
        LK(c, [1.4, 2.3, 3.0], [0, .35, 0]);
        c.show(t1, seg(t, 0, .3));
        c.show(l0, seg(T, 11.2, 11.5)); l0.style.left = '540px'; l0.style.top = '400px';
        c.show(l1, seg(T, 12.4, 12.7)); c.place(l1, V(0, .02, DZ / 2 + SV + .3), 30);
        c.show(l2, seg(T, 13.28, 13.58)); c.place(l2, V(WX / 2 + SV + .3, .02, 0), 30);
      } };
    } },
    // 4. slope length
    { start: 14.72, end: 17.6, build(c) {
      const h = home(); c.root.add(h); fill(h, 0, 0); fill(h, 1, 0);
      const a = V(WX / 2 + SV + .02, WH + RISE + .03, 0), b = V(WX / 2 + SV + .02, WH + RISE - Math.sin(A) * L + .03, Math.cos(A) * L);
      const dl = dimLine(a, b); c.root.add(dl);
      const l1 = c.el('≈ 5 M', 'lab pill', 'font-size:80px');
      const t1 = c.el('1 QIYALIK UZUNLIGI', 'title', 'top:200px;font-size:96px');
      return { update(t, d, T) {
        LK(c, [2.0, 1.6, 2.2], [0, .45, 0]);
        dl.scale.setScalar(1); dl.visible = T > 15.5;
        c.show(t1, seg(t, 0, .3));
        c.show(l1, seg(T, 16.5, 16.8)); c.place(l1, a.clone().add(b).multiplyScalar(.5), -70);
      } };
    } },
    // 5-7. fill sheets
    { start: 17.6, end: 26.9, build(c) {
      const h = home(); c.root.add(h);
      const note = c.el(NOTE, 'title', 'top:350px;font-size:40px;font-weight:500;color:#cfd6e4;text-transform:none;background:rgba(13,18,38,.85);padding:8px 0');
      const t1 = c.el('', 'title', 'top:200px;font-size:110px;background:rgba(13,18,38,.85);padding:6px 0');
      const big = c.el('', 'title', 'top:560px;font-size:160px;color:#FFC531;background:rgba(13,18,38,.85);padding:10px 0');
      const l1 = c.el('3 TA', 'lab pill', 'font-size:62px');
      return { update(t, d, T) {
        const n0 = T < 19.5 ? 0 : T < 20.8 ? 3 * easeOut(seg(T, 19.5, 20.3)) : 3 + 27 * seg(T, 20.8, 22.2);
        const n1 = 30 * seg(T, 24.5, 25.7);
        fill(h, 1, n0); fill(h, 0, n1);
        const o = easeIO(seg(T, 23.8, 24.6));
        LK(c, [lerp(.6, 0, o), lerp(2.2, 3.6, o), lerp(3.0, 1.0, o)], [0, .45, lerp(.2, 0, o)]);
        c.show(note, seg(T, 17.7, 18.0));
        t1.innerHTML = T < 20.8 ? '1 USTUN' : T < 24.4 ? `${Math.round(clamp((T - 20.8) / 1.4) * 9) + 1} USTUN` : '2 QIYALIK';
        c.show(t1, seg(T, 18.0, 18.3));
        c.show(l1, seg(T, 19.7, 20.0) - seg(T, 20.9, 21.1)); c.place(l1, V(-WX / 2 - SV + CW / 2, WH + .1, DZ / 2 + .2), 50);
        let txt = '';
        if (T > 22.5 && T < 24.5) txt = '3 × 10 = 30';
        if (T > 25.5) txt = '<span style="color:#7CF0A6">30 × 2 = 60</span>';
        big.innerHTML = txt; big.style.opacity = txt ? 1 : 0;
        big.style.transform = `scale(${T > 25.5 ? lerp(.6, 1, backOut(seg(T, 25.5, 25.9))) : lerp(.6, 1, backOut(seg(T, 22.5, 22.9)))})`;
      } };
    } },
    // 8. answer card
    { start: 26.9, end: 33.92, build(c) {
      const h = home(); c.root.add(h); fill(h, 0, 30); fill(h, 1, 30);
      const card = c.el(`<div style="font-size:150px;font-weight:700;line-height:1;color:#7CF0A6">60 LIST</div>
        <div style="font-size:66px;font-weight:700;margin-top:14px">TOPDINGIZMI? 🤔</div>
        <div style="font-size:46px;font-weight:500;margin-top:16px">Javobingizni izohda yozing</div>`, 'card', 'top:180px');
      const p1 = c.el("💬 TOMINGIZ O'LCHAMINI YOZING —<br>NECHTA LIST KETISHINI AYTAMIZ", 'title', 'top:1150px;font-size:54px;line-height:1.2;color:#FFC531;background:rgba(13,18,38,.85);padding:14px 0');
      return { update(t, d, T) {
        h.rotation.y = -.5 + t * .12;
        LK(c, [0, 1.7, 3.2], [0, .3, 0]);
        card.style.opacity = seg(T, 26.95, 27.25); card.style.transform = `scale(${lerp(.7, 1, backOut(seg(T, 26.95, 27.4)))})`;
        c.show(p1, seg(T, 29.8, 30.1));
      } };
    } },
    // 9. brand + subscribe
    { start: 33.92, end: 37.4, build(c) {
      const h = home(); c.root.add(h); fill(h, 0, 30); fill(h, 1, 30);
      const brand = c.el(BRAND, 'brandbar', 'top:220px');
      const sub = c.el("🔔 OBUNA BO'LING", 'lab pill', 'font-size:76px');
      return { update(t, d, T) {
        h.rotation.y = .3 + t * .15;
        LK(c, [0, 1.7, 3.2], [0, .3, 0]);
        brand.style.opacity = seg(T, 33.95, 34.25); brand.style.transform = `scale(${lerp(.8, 1, backOut(seg(T, 33.95, 34.35)))})`;
        c.show(sub, seg(T, 35.8, 36.05)); sub.style.left = '540px'; sub.style.top = '1180px';
      } };
    } },
  ],
  hideCaption: t => t > 36.9,
};
