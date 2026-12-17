import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut } from './engine.js';
import { makeSheet, box, cyl, house } from './shapes.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));
const DARK = 0x2a2c31, LIGHT = 0xe9e6dc;

function roofMeshes(h) { const r = []; for (const k of ['roof-1', 'roof1']) h.userData[k].traverse(o => { if (o.isMesh) { o.material = o.material.clone(); r.push(o); } }); return r; }
function setRoofCol(h, col, glow = 0) { h.userData.rm.forEach(m => { m.material.color.setHex(col); m.material.emissive = new THREE.Color(0xff3a00); m.material.emissiveIntensity = glow; }); }
function mkHouse(col) { const h = house(col); h.userData.rm = roofMeshes(h); setRoofCol(h, col); return h; }
function sun() {
  const g = new THREE.Group();
  const core = new THREE.Mesh(new THREE.SphereGeometry(.32, 32, 24), new THREE.MeshBasicMaterial({ color: 0xffd34d })); g.add(core);
  const halo = new THREE.Mesh(new THREE.SphereGeometry(.5, 32, 24), new THREE.MeshBasicMaterial({ color: 0xffb000, transparent: true, opacity: .25 })); g.add(halo);
  g.userData.halo = halo; return g;
}
function thermo() {
  const g = new THREE.Group();
  const glass = cyl(.06, .06, .9, 0xffffff, { transparent: true, opacity: .35, roughness: .1 }); glass.position.y = .55; g.add(glass);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.1, 20, 16), new THREE.MeshStandardMaterial({ color: 0xe2412f, emissive: 0xe2412f, emissiveIntensity: .4 })); bulb.position.y = .1; g.add(bulb);
  const fill = cyl(.035, .035, .8, 0xe2412f, { emissive: 0xe2412f, emissiveIntensity: .4 }); fill.geometry.translate(0, .4, 0); fill.position.y = .12; g.add(fill);
  g.userData.fill = fill; g.userData.set = v => { fill.scale.y = Math.max(.02, v); }; return g;
}
// moving dots along segments
function stream(n, col) {
  const im = new THREE.InstancedMesh(new THREE.SphereGeometry(.03, 8, 8), new THREE.MeshBasicMaterial({ color: col }), n);
  const M = new THREE.Matrix4(), P = new THREE.Vector3();
  im.userData.run = (t, paths, speed = .6) => {
    for (let i = 0; i < n; i++) {
      const [a, b] = paths[i % paths.length]; const k = ((t * speed + i / n * 3.1) % 1);
      if (!a) { M.makeTranslation(0, -9, 0); } else { P.lerpVectors(a, b, k); M.makeTranslation(P.x, P.y, P.z); }
      im.setMatrixAt(i, M);
    }
    im.instanceMatrix.needsUpdate = true;
  };
  return im;
}
const K = .6;
const look = (c, p, t) => { c.root.scale.setScalar(K); c.look(p.map(x => x * K), t.map(x => x * K)); };
const PV = (x, y, z) => new THREE.Vector3(x * K, y * K, z * K);
const BRAND = '<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>';

export default {
  duration: 37.2,
  words: 'i',
  keywords: ['yozda', "o'choqdek", 'qiziydi', 'rang', 'bir', 'xil', 'quyosh', 'boshqa', "to'q", 'yutadi', 'issiqlik', 'xonaga', 'och', 'qaytaradi', 'salqin', 'konditsioner', 'kamayadi', 'issiq', 'tunuka', 'stroy', 'grand', 'tunukafon', 'ustalari', 'butun', "o'zbekiston", 'izohda', 'obuna'],
  scenes: [
    // 1. HOOK: hot house
    { start: 0, end: 5.6, build(c) {
      const h = mkHouse(DARK); h.scale.setScalar(1.3); c.root.add(h);
      const s = sun(); s.position.set(1.4, 3.4, -1); c.root.add(s);
      const th = thermo(); th.position.set(1.35, 0, .7); c.root.add(th);
      const heat = stream(60, 0xff5a1f); c.root.add(heat);
      const paths = []; for (let i = 0; i < 6; i++) { const x = -.8 + i * .32; paths.push([V(x, 1.7, 0), V(x, .3, 0)]); }
      const t1 = c.el('YOZDA UYINGIZ<br><span style="color:#ff7a4a">O\'CHOQDEK</span> QIZIYDIMI?', 'title', 'top:200px;font-size:100px;line-height:1.05');
      const p1 = c.el('🌡 SABABI — TOM RANGI?', 'lab pill red', 'font-size:64px');
      return { update(t) {
        look(c, [lerp(-.8, .8, easeIO(seg(t, 0, 5.6))), 3.0, 9.6 - t * .15], [.2, 1.5, 0]);
        setRoofCol(h, DARK, .25 + .2 * Math.sin(t * 5));
        s.userData.halo.scale.setScalar(1 + .1 * Math.sin(t * 4));
        th.userData.set(lerp(.4, 1, easeOut(seg(t, .3, 3))));
        heat.userData.run(t, paths, .5);
        c.show(t1, seg(t, .05, .35));
        c.show(p1, seg(t, 2.9, 3.2)); p1.style.left = '540px'; p1.style.top = '1250px';
      } };
    } },
    // 2. TWO HOUSES
    { start: 5.6, end: 10.4, build(c) {
      const A = mkHouse(0x9a9da3), B = mkHouse(0x9a9da3); A.position.x = -1.25; B.position.x = 1.25; c.root.add(A, B);
      const s = sun(); s.position.set(0, 4.2, -1.2); c.root.add(s);
      const p1 = c.el('BIR XIL UY', 'lab pill dark', 'font-size:58px'), p2 = c.el('BIR XIL QUYOSH ☀', 'lab pill dark', 'font-size:58px');
      const p3 = c.el('FAQAT TOM RANGI BOSHQA', 'title', 'top:1240px;font-size:76px;color:#FFC531;background:rgba(13,18,38,.85);padding:12px 0');
      const l1 = c.el("TO'Q", 'lab pill', 'font-size:58px;background:#2a2c31'), l2 = c.el('OCH', 'lab pill', 'font-size:58px;background:#e9e6dc;color:#222');
      return { update(t, d, T) {
        look(c, [0, 3.0, 10.0], [0, 1.6, 0]);
        const k = easeIO(seg(T, 8.6, 9.4));
        const ca = new THREE.Color(0x9a9da3).lerp(new THREE.Color(DARK), k), cb = new THREE.Color(0x9a9da3).lerp(new THREE.Color(LIGHT), k);
        setRoofCol(A, ca.getHex()); setRoofCol(B, cb.getHex());
        c.show(p1, seg(T, 5.65, 5.95)); p1.style.left = '540px'; p1.style.top = '230px';
        c.show(p2, seg(T, 7.45, 7.75)); p2.style.left = '540px'; p2.style.top = '340px';
        c.show(p3, seg(T, 8.55, 8.85));
        c.show(l1, seg(T, 9.4, 9.7)); c.place(l1, PV(-1.25, .2, 1.2));
        c.show(l2, seg(T, 9.5, 9.8)); c.place(l2, PV(1.25, .2, 1.2));
      } };
    } },
    // 3. DARK absorbs, 4. LIGHT reflects
    ...[[10.4, 16.8, DARK, true], [16.8, 23.2, LIGHT, false]].map(([A0, B0, col, dark]) => ({ start: A0, end: B0, build(c) {
      const h = mkHouse(col); h.scale.setScalar(1.3); c.root.add(h);
      const s = sun(); s.position.set(-1.6, 3.4, .6); c.root.add(s);
      const th = thermo(); th.position.set(1.25, 0, .8); c.root.add(th);
      const rays = stream(48, 0xffd34d); c.root.add(rays);
      const heat = stream(40, 0xff5a1f); c.root.add(heat);
      const inP = [], outP = [], hP = [];
      for (let i = 0; i < 6; i++) { const z = -.6 + i * .24, hit = V(-.5 + (i % 3) * .2, 1.55 - (i % 3) * .2, z); inP.push([V(-1.6, 3.4, .6), hit]); outP.push([hit, V(-.2 + (i % 3) * .3, 3.6, z + .4)]); hP.push([V(-.6 + i * .24, 1.4, .2), V(-.6 + i * .24, .3, .2)]); }
      const ac = new THREE.Group(); const acb = box(.42, .26, .16, 0xf3f4f6, { roughness: .4 }); ac.add(acb); const fan = cyl(.09, .09, .02, 0x4a5568, {}, 16); fan.rotation.x = Math.PI / 2; fan.position.z = .085; ac.add(fan);
      ac.position.set(-1.35, .9, .55); ac.visible = !dark; c.root.add(ac);
      const t1 = c.el(dark ? "TO'Q TOM" : 'OCH TOM', 'title', `top:200px;font-size:110px;color:${dark ? '#ff7a4a' : '#9fe3ff'}`);
      const p1 = c.el(dark ? '☀ NURNI YUTADI' : '☀ NURNI QAYTARADI', 'lab pill', 'font-size:60px');
      const p2 = c.el(dark ? '🔥 ISSIQ XONAGA O\'TADI' : '❄ UY SALQINROQ', 'lab pill ' + (dark ? 'red' : 'green'), 'font-size:58px');
      const p3 = c.el('KONDITSIONERGA YUK KAMAYADI', 'lab pill dark', 'font-size:50px');
      return { update(t, d, T) {
        look(c, [.3 + Math.sin(t * .4) * .4, 3.0, 9.2], [-.2, 1.6, 0]);
        rays.userData.run(t, t > .4 ? inP.concat(dark ? [] : outP) : [[null, null]], .7);
        const hk = dark ? easeOut(seg(t, 1.8, 4)) : 0;
        heat.visible = dark && t > 2.6; heat.userData.run(t, hP, .5);
        setRoofCol(h, col, dark ? .45 * hk : 0);
        th.userData.set(dark ? lerp(.45, 1, hk) : lerp(.45, .3, easeOut(seg(t, 2.5, 4))));
        fan.rotation.z = t * 8;
        c.show(t1, seg(t, 0, .3));
        c.show(p1, seg(t, dark ? 1.8 : 2.0, dark ? 2.1 : 2.3)); p1.style.left = '540px'; p1.style.top = '400px';
        c.show(p2, seg(t, dark ? 3.6 : 3.2, dark ? 3.9 : 3.5)); p2.style.left = '540px'; p2.style.top = '1250px';
        p3.style.display = dark ? 'none' : '';
        if (!dark) { c.show(p3, seg(T, 21.2, 21.5)); p3.style.left = '540px'; p3.style.top = '1140px'; }
      } };
    } })),
    // 5. TIP: swatches
    { start: 23.2, end: 27.5, build(c) {
      const cols = [0xf2f0ea, 0xd9d6cc, 0xb9c3cc, 0x8f949a, 0x5a3b2e, 0x2a2c31];
      const sw = cols.map((col, i) => { const s = makeSheet(col, { width: .5, length: 1.4, waves: 3, h: .04, thick: .01, seg: 1 }); c.root.add(s); return s; });
      const t1 = c.el('ISSIQ HUDUDDA', 'title', 'top:200px;font-size:100px');
      const t2 = c.el('TUNUKA RANGIGA QARANG', 'title', 'top:320px;font-size:80px;color:#FFC531');
      const g1 = c.el('✓ SALQINROQ', 'lab pill green', 'font-size:54px'), g2 = c.el('✕ ISSIQROQ', 'lab pill red', 'font-size:54px');
      return { update(t, d, T) {
        c.look([0, 3.4, 4.0], [0, .1, .2]);
        sw.forEach((s, i) => { const q = backOut(seg(t, i * .12, .4 + i * .12)); s.position.set((i - 2.5) * .5, .03 + (1 - q) * 1.5, 0); s.rotation.y = (i - 2.5) * -.06; s.visible = q > 0; });
        c.show(t1, seg(t, 0, .3)); c.show(t2, seg(T, 24.8, 25.1));
        c.show(g1, seg(T, 25.4, 25.7)); c.place(g1, V(-.75, .2, .9), 60);
        c.show(g2, seg(T, 25.8, 26.1)); c.place(g2, V(1.0, .2, .9), 60);
      } };
    } },
    // 6. BRAND
    { start: 27.5, end: 32.56, build(c) {
      const h = mkHouse(LIGHT); h.scale.setScalar(1.35); c.root.add(h);
      const s = sun(); s.position.set(-1.6, 3.4, -.6); c.root.add(s);
      const brand = c.el(BRAND, 'brandbar', 'top:200px');
      const p1 = c.el("🔧 USTALAR O'RNATIB BERADI", 'lab pill', 'font-size:58px');
      const p2 = c.el("🇺🇿 BUTUN O'ZBEKISTON BO'YLAB", 'lab pill dark', 'font-size:54px');
      return { update(t, d, T) {
        const o = -.5 + t * .12; look(c, [Math.sin(o) * 9.6, 3.2, Math.cos(o) * 9.6], [0, 1.3, 0]);
        brand.style.opacity = seg(T, 27.55, 27.85); brand.style.transform = `scale(${lerp(.8, 1, backOut(seg(T, 27.55, 27.95)))})`;
        c.show(p1, seg(T, 28.7, 29.0)); p1.style.left = '540px'; p1.style.top = '520px';
        c.show(p2, seg(T, 30.1, 30.4)); p2.style.left = '540px'; p2.style.top = '640px';
      } };
    } },
    // 7. CTA
    { start: 32.56, end: 37.2, build(c) {
      const A = mkHouse(DARK), B = mkHouse(LIGHT); A.position.x = -1.0; B.position.x = 1.0; c.root.add(A, B);
      const dot = col => `<span style="display:inline-block;width:70px;height:70px;border-radius:50%;background:${col};border:4px solid #fff;margin:0 10px;vertical-align:middle"></span>`;
      const card = c.el(`<div style="font-size:64px;font-weight:700;line-height:1.1">SIZNING TOMINGIZ<br><span style="color:#FFC531">QAYSI RANGDA?</span></div>
        <div style="margin-top:24px">${dot('#2a2c31')}${dot('#9a2a22')}${dot('#2f5d8a')}${dot('#2e6b4a')}${dot('#e9e6dc')}</div>
        <div style="font-size:46px;font-weight:500;margin-top:20px">Izohda yozing 👇</div>`, 'card', 'top:180px');
      const sub = c.el("🔔 OBUNA BO'LING", 'lab pill', 'font-size:72px');
      const brand = c.el(BRAND, 'brandbar', 'top:1290px');
      return { update(t, d, T) {
        look(c, [Math.sin(t * .2) * .6, 3.0, 10.4], [0, 1.0, 0]);
        card.style.opacity = seg(T, 32.6, 32.9); card.style.transform = `translateY(${(1 - easeOut(seg(T, 32.6, 33.0))) * -60}px)`;
        c.show(sub, seg(T, 35.5, 35.75)); sub.style.left = '540px'; sub.style.top = '1180px';
        brand.style.opacity = seg(T, 36.3, 36.6);
      } };
    } },
  ],
  hideCaption: t => t > 36.6,
};
