import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut } from './engine.js';
import { makeSheet, box, cyl } from './shapes.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));
const WX = 2.4, DZ = 1.8, WH = 1.1, RH = .7;
const A = Math.atan2(RH, DZ / 2), L = Math.hypot(DZ / 2, RH) + .15;
const COLS = 4, CW = 2.7 / COLS, ROWS = 2, RL = .75;
const NEW = 0x9a2a22, OLD = 0x6e3418;

function rustMat() {
  return new THREE.MeshStandardMaterial({ color: OLD, roughness: 1, metalness: .1 });
}
export function home() {
  const g = new THREE.Group();
  const walls = box(WX, WH, DZ, 0xf1e6d2, { roughness: .9 }); walls.position.y = WH / 2; g.add(walls);
  const tri = new THREE.Shape(); tri.moveTo(-DZ / 2, 0); tri.lineTo(DZ / 2, 0); tri.lineTo(0, RH); tri.closePath();
  for (const s of [-1, 1]) {
    const m = new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: .04, bevelEnabled: false }), new THREE.MeshStandardMaterial({ color: 0xf1e6d2, roughness: .9 }));
    m.rotation.y = Math.PI / 2; m.position.set(s * WX / 2 - (s > 0 ? .04 : 0), WH, 0); m.castShadow = true; g.add(m);
  }
  const door = box(.36, .62, .02, 0x6b4426); door.position.set(0, .31, DZ / 2 + .01); g.add(door);
  for (const x of [-.75, .75]) { const w = box(.36, .32, .02, 0x9fd3ff, { metalness: .3, roughness: .1 }); w.position.set(x, .62, DZ / 2 + .01); g.add(w); }
  const slopes = [], battens = [], olds = [], news = [], screws = [];
  for (const s of [-1, 1]) {
    const sl = new THREE.Group(); sl.position.set(0, WH + RH, 0); sl.rotation.x = s * A; g.add(sl); slopes.push(sl);
    for (let k = 0; k < 5; k++) { const b = box(2.7, .035, .06, 0xb5824d, { roughness: .7 }); b.position.set(0, -.03, s * (.08 + k * (L - .16) / 4)); sl.add(b); battens.push(b); }
    for (let r = 0; r < ROWS; r++) for (let cI = 0; cI < COLS; cI++) {
      const u = r === 0 ? L - RL / 2 : RL / 2; // r=0 bottom row
      const x = -1.35 + CW / 2 + cI * CW;
      const o = makeSheet(OLD, { width: CW + .04, length: RL, waves: 4, h: .035, thick: .01, seg: 1, mat: { color: OLD, roughness: 1, metalness: .1 } });
      o.position.set(x, .005 + r * .012, s * u); sl.add(o); olds.push({ m: o, s, r, cI, base: o.position.clone() });
      const n = makeSheet(NEW, { width: CW + .04, length: RL, waves: 4, h: .035, thick: .01, seg: 1 });
      n.position.set(x, .006 + r * .014, s * u); sl.add(n); news.push({ m: n, s, r, cI, base: n.position.clone() });
      for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) {
        const sc = new THREE.Group();
        const hd = cyl(.022, .022, .02, 0x3a3f46, { metalness: .8, roughness: .3 }, 6); hd.position.y = .02; sc.add(hd);
        const wa = cyl(.03, .03, .012, 0x111111, { roughness: .9 }, 16); sc.add(wa);
        sc.position.set(x + (a ? .2 : -.2), .015 + r * .014, s * (u + (b ? .22 : -.22))); sl.add(sc); screws.push({ m: sc, i: screws.length });
      }
    }
  }
  const ridge = new THREE.Group();
  for (const s of [-1, 1]) { const p = box(2.8, .014, .24, NEW, { metalness: .55, roughness: .32 }); p.position.set(0, -.04, s * .1); p.rotation.x = s * A; ridge.add(p); }
  ridge.position.set(0, WH + RH + .05, 0); g.add(ridge);
  g.userData = { battens, olds, news, screws, ridge };
  return g;
}
// old: 1 = old roof on; strip 0..1 removing; lay 0..1; scr 0..1; rid 0..1
export function setRoof(g, { strip = 0, lay = 0, scr = 0, rid = 0 }) {
  const u = g.userData;
  u.olds.forEach(({ m, s, r, cI, base }, i) => {
    const q = easeIO(clamp(strip * 1.6 - i / u.olds.length * .6));
    m.position.set(base.x + q * (cI - 1.5) * .3, base.y + q * 1.6, base.z + s * q * .6); m.rotation.z = q * (i % 2 ? .6 : -.6);
    m.visible = q < .99;
  });
  const N = u.news.length;
  // lay order: bottom row first, column by column, both slopes together
  u.news.forEach(({ m, s, r, cI, base }) => {
    const order = r * COLS + cI; const q = easeOut(clamp(lay * (ROWS * COLS) - order));
    m.position.set(base.x, base.y + (1 - q) * .9, base.z); m.visible = q > 0;
  });
  u.screws.forEach(({ m, i }) => { const q = backOut(clamp(scr * u.screws.length * .25 - i * .25)); S(m, q); m.visible = q > .01; });
  const qr = easeOut(clamp(rid)); u.ridge.position.y = WH + RH + .05 + (1 - qr) * 1.2; u.ridge.visible = rid > 0;
}
const NEWROOF = { strip: 1, lay: 1, scr: 1, rid: 1 };
const dust = n => { const im = new THREE.InstancedMesh(new THREE.SphereGeometry(.02, 6, 6), new THREE.MeshBasicMaterial({ color: 0xffe07a }), n); return im; };

export default {
  duration: 34.0,
  words: 'h',
  keywords: ['zanglagan', 'eski', 'tom', "to'rt", 'bosqich', 'yangi', 'birinchi', 'listlar', 'reykalar', 'tekshir', 'ikkinchi', 'pastki', 'ustma-ust', 'uchinchi', 'rezina', 'shaybali', 'samorez', "to'rtinchi", 'konyok', 'stroy', 'grand', 'tunukafon', 'ustalari', 'butun', "o'zbekiston", 'izohda', '«tom»', 'obuna'],
  scenes: [
    // 1. HOOK: old rusty roof -> flash of new
    { start: 0, end: 4.64, build(c) {
      const h = home(); c.root.add(h);
      const t1 = c.el('ESKI TOM <span style="color:#FFC531">→</span> YANGI TOM', 'title', 'top:200px;font-size:100px');
      const p1 = c.el('4 BOSQICH', 'lab pill', 'font-size:100px');
      const l1 = c.el('ZANGLAGAN', 'lab pill red', 'font-size:58px');
      return { update(t) {
        setRoof(h, {});
        c.look([lerp(-3.2, 2.6, easeIO(seg(t, 0, 4.64))), 3.4, 7.6], [0, .95, 0]);
        c.show(t1, seg(t, .05, .35));
        c.show(l1, seg(t, .4, .7)); c.place(l1, V(0, 2.2, .3));
        c.show(p1, seg(t, 1.5, 1.8)); p1.style.left = '540px'; p1.style.top = '1250px';
      } };
    } },
    // 2..5 steps
    ...[
      [4.64, 8.96, '1', "ESKI LISTLAR OLINADI", 'REYKALAR TEKSHIRILADI ✓', 7.28, t => ({ strip: seg(t, 5.6, 7.2) }), [3.4, 3.8, 6.4]],
      [8.96, 13.8, '2', 'PASTKI CHETDAN, USTMA-UST', '', 0, t => ({ strip: 1, lay: seg(t, 9.9, 13.2) }), [2.8, 3.4, 6.4]],
      [13.8, 18.44, '3', 'REZINA SHAYBALI SAMOREZ', '', 0, t => ({ strip: 1, lay: 1, scr: seg(t, 14.6, 17.8) }), [1.4, 3.6, 5.0]],
      [18.44, 21.92, '4', 'KONYOK BILAN YOPILADI', '', 0, t => ({ strip: 1, lay: 1, scr: 1, rid: seg(t, 19.9, 20.6) }), [2.4, 4.0, 6.0]],
    ].map(([A0, B0, n, name, sub, tSub, st, cam]) => ({ start: A0, end: B0, build(c) {
      const h = home(); c.root.add(h);
      const t1 = c.el(`<span style="display:inline-block;background:#F28C28;border-radius:22px;padding:0 30px;margin-right:16px">${n}</span>${name}`, 'title', 'top:200px;font-size:76px');
      const p1 = c.el(sub || ' ', 'lab pill green', 'font-size:56px');
      return { update(t, d, T) {
        setRoof(h, st(T));
        const o = Math.sin(t * .35) * .5;
        c.look([cam[0] + o, cam[1], cam[2]], [0, 1.05, 0]);
        c.show(t1, seg(t, 0, .3));
        p1.style.display = sub ? '' : 'none';
        if (sub) { c.show(p1, seg(T, tSub, tSub + .3)); p1.style.left = '540px'; p1.style.top = '1250px'; }
      } };
    } })),
    // 6. REVEAL
    { start: 21.92, end: 23.52, build(c) {
      const h = home(); c.root.add(h); setRoof(h, NEWROOF);
      const sp = dust(40); c.root.add(sp); const M = new THREE.Matrix4();
      const t1 = c.el('YANGI TOM ✨', 'title', 'top:200px;font-size:120px;color:#7CF0A6');
      return { update(t) {
        const o = -.8 + t * .5; c.look([Math.sin(o) * 7.2, 3.2, Math.cos(o) * 7.2], [0, .95, 0]);
        for (let i = 0; i < 40; i++) { const a = i * 2.4 + t * 2, r = 1.6 + (i % 5) * .15; M.makeTranslation(Math.cos(a) * r, 1.0 + ((i * .37 + t) % 1.2), Math.sin(a) * r); sp.setMatrixAt(i, M); }
        sp.instanceMatrix.needsUpdate = true;
        c.show(t1, seg(t, 0, .3));
      } };
    } },
    // 7. BRAND
    { start: 23.52, end: 28.64, build(c) {
      const h = home(); c.root.add(h); setRoof(h, NEWROOF);
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>', 'brandbar', 'top:200px');
      const p1 = c.el("🔧 USTALAR O'RNATIB BERADI", 'lab pill', 'font-size:58px');
      const p2 = c.el("🇺🇿 BUTUN O'ZBEKISTON BO'YLAB", 'lab pill dark', 'font-size:54px');
      return { update(t, d, T) {
        const o = .3 + t * .12; c.look([Math.sin(o) * 7.8, 3.4, Math.cos(o) * 7.8], [0, .9, 0]);
        brand.style.opacity = seg(T, 23.55, 23.85); brand.style.transform = `scale(${lerp(.8, 1, backOut(seg(T, 23.55, 23.95)))})`;
        c.show(p1, seg(T, 24.8, 25.1)); p1.style.left = '540px'; p1.style.top = '520px';
        c.show(p2, seg(T, 26.1, 26.4)); p2.style.left = '540px'; p2.style.top = '640px';
      } };
    } },
    // 8. CTA
    { start: 28.64, end: 34.0, build(c) {
      const h = home(); c.root.add(h); setRoof(h, NEWROOF);
      const card = c.el(`<div style="font-size:64px;font-weight:700;line-height:1.1">TOMINGIZNI<br><span style="color:#FFC531">YANGILAMOQCHIMISIZ?</span></div>
        <div style="margin:24px auto 0;display:inline-block;background:#fff;color:#111;border-radius:22px;padding:12px 34px;font-size:58px;font-weight:700;text-shadow:none">💬 TOM</div>
        <div style="font-size:46px;font-weight:500;margin-top:20px">Izohda shunday yozing</div>`, 'card', 'top:180px');
      const sub = c.el("🔔 OBUNA BO'LING", 'lab pill', 'font-size:72px');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>', 'brandbar', 'top:1290px');
      return { update(t, d, T) {
        h.rotation.y = -.5 + t * .15;
        c.look([0, 3.0, 7.6], [0, .8, 0]);
        card.style.opacity = seg(T, 28.66, 28.96); card.style.transform = `translateY(${(1 - easeOut(seg(T, 28.66, 29.06))) * -60}px)`;
        c.show(sub, seg(T, 32.4, 32.65)); sub.style.left = '540px'; sub.style.top = '1180px';
        brand.style.opacity = seg(T, 33.2, 33.5);
      } };
    } },
  ],
  hideCaption: t => t > 33.5,
};
