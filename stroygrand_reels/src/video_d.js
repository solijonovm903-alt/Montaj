import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut, canvasTex } from './engine.js';
import { box, cyl } from './shapes.js';
import { paintCan, chandelier, flushLamp, numCube, pin } from './video_c.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));

export function stripes(vertical, a = '#efe6d2', b = '#c9b48a', rx = 4, ry = 3) {
  const t = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = a; g.fillRect(0, 0, w, h); g.fillStyle = b;
    for (let i = 0; i < 4; i++) vertical ? g.fillRect(i * 64 + 22, 0, 18, h) : g.fillRect(0, i * 64 + 22, w, 18);
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); return t;
}
export function stripeRoll() {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.CylinderGeometry(.075, .075, .55, 32), new THREE.MeshStandardMaterial({ map: stripes(true, '#efe6d2', '#c9b48a', 2, 1), roughness: .8 }));
  m.castShadow = true; m.position.y = .275; g.add(m); return g;
}
const DARK = 0x4a4038, LIGHT = 0xf2ede2;
// small room: floor, back, left, optional ceiling
export function room(W = 1.6, D = 1.4, H = 1.2) {
  const g = new THREE.Group();
  const floor = box(W, .04, D, 0xa47a52, { roughness: .7 }); floor.position.y = .02; g.add(floor);
  const back = box(W, H, .04, DARK, { roughness: .95 }); back.position.set(0, H / 2 + .04, -D / 2); g.add(back);
  const left = box(.04, H, D, DARK, { roughness: .95 }); left.position.set(-W / 2, H / 2 + .04, 0); g.add(left);
  // left wall light paint (sweeps)
  const paint = new THREE.Mesh(new THREE.PlaneGeometry(D - .04, H - .02), new THREE.MeshStandardMaterial({ color: LIGHT, roughness: .6 }));
  paint.geometry.translate((D - .04) / 2, 0, 0); paint.rotation.y = Math.PI / 2; paint.position.set(-W / 2 + .025, H / 2 + .04, D / 2 - .02); g.add(paint);
  // back wall: horizontal dark stripes, then vertical light stripes sweep
  const horiz = new THREE.Mesh(new THREE.PlaneGeometry(W - .06, H - .02), new THREE.MeshStandardMaterial({ map: stripes(false, '#6b5a48', '#4a3d30', 4, 3), roughness: .8 }));
  horiz.position.set(0, H / 2 + .04, -D / 2 + .024); g.add(horiz);
  const vert = new THREE.Mesh(new THREE.PlaneGeometry(W - .06, H - .02), new THREE.MeshStandardMaterial({ map: stripes(true), roughness: .8 }));
  vert.geometry.translate((W - .06) / 2, 0, 0); vert.position.set(-W / 2 + .03, H / 2 + .04, -D / 2 + .027); g.add(vert);
  const sofa = new THREE.Group(); const s1 = box(.7, .17, .3, 0x34465f); s1.position.y = .12; sofa.add(s1); const s2 = box(.7, .28, .08, 0x34465f); s2.position.set(0, .28, -.12); sofa.add(s2);
  sofa.position.set(.15, 0, -.4); g.add(sofa);
  const big = chandelier(.15); big.scale.setScalar(1.5); big.position.set(0, H - .2, 0); g.add(big);
  big.traverse(o => { if (o.isMesh && o.material.color && !o.material.emissive?.getHex?.()) o.material = o.material.clone(); });
  big.userData.bulbs.forEach(b => { b.material.color.set(0x3b3027); });
  const small = chandelier(.12); small.scale.setScalar(.8); small.position.set(0, H - .12, 0); g.add(small);
  const light = new THREE.PointLight(0xffe2b0, .6, 4, 1.5); light.position.set(0, H - .45, .1); g.add(light);
  Object.assign(g.userData, { paint, horiz, vert, big, small, light, H, back, left });
  return g;
}
export function setRoom(r, { p = 0, v = 0, l = 0 }) {
  const u = r.userData;
  u.paint.visible = p > 0; u.paint.scale.x = Math.max(.001, p);
  u.vert.visible = v > 0; u.vert.scale.x = Math.max(.001, v);
  u.big.visible = l < .5; u.small.visible = l >= .5;
  u.small.userData.bulbs.forEach(b => b.material.emissiveIntensity = 1.4 * clamp(l * 2 - 1));
  u.light.intensity = .6 + p * 1.0 + clamp(l * 2 - 1) * 1.2;
}

export default {
  duration: 35.2,
  words: 'd',
  keywords: ['tor', 'kattaroq', 'uchta', 'usul', 'birinchi', 'och', 'kraska', 'kengroq', 'ikkinchi', 'tik', 'oboy', 'shift', 'balandroq', 'uchinchi', 'ixcham', 'yorug', 'lyustra', 'stroy', 'grand', 'shahrixon', 'izohda', 'saqlab'],
  scenes: [
    // 1. HOOK: cramped dark room
    { start: 0, end: 5.76, build(c) {
      const r = room(); c.root.add(r); setRoom(r, {});
      const t1 = c.el('XONANGIZ<br>TOR KO\'RINADIMI?', 'title', 'top:200px;font-size:116px;line-height:1.05');
      const t2 = c.el('DEVORNI BUZMASDAN', 'title', 'top:230px;font-size:96px');
      const p1 = c.el('3 USUL', 'lab pill', 'font-size:110px');
      return { update(t) {
        const breathe = Math.sin(t * 3) * .03;
        c.look([lerp(.9, 1.7, easeIO(seg(t, 0, 5.7))), lerp(1.2, 1.8, seg(t, 0, 5.7)), lerp(2.3, 4.0, easeIO(seg(t, 0, 5.7)))], [-.05, .55, 0]);
        r.scale.set(1 - breathe, 1, 1 - breathe);
        c.show(t1, seg(t, .05, .3)); t1.style.opacity = clamp(seg(t, .05, .3) - seg(t, 1.8, 1.92));
        c.show(t2, seg(t, 1.92, 2.15));
        c.show(p1, seg(t, 4.6, 4.85)); p1.style.left = '540px'; p1.style.top = '1230px';
      } };
    } },
    // 2. USUL 1: light paint
    { start: 5.76, end: 12.88, build(c) {
      const r = room(); c.root.add(r);
      const can = paintCan(LIGHT); can.position.set(.55, 0, .85); can.scale.setScalar(.7); c.root.add(can);
      const n = numCube(1); c.root.add(n);
      const p1 = c.el('OCH RANG', 'lab pill', 'font-size:64px');
      const p2 = c.el('YORUG\'LIKNI QAYTARADI', 'lab pill dark', 'font-size:48px');
      const p3 = c.el('KENGROQ ✓', 'lab pill green', 'font-size:80px');
      const arrows = c.el('⟵ &nbsp; &nbsp; ⟶', 'lab', 'font-size:120px;color:#FFC531');
      return { update(t, d, T) {
        c.look([1.8, 1.9, 4.2], [-.05, .5, 0]);
        const p = easeIO(seg(T, 6.56, 8.4));
        setRoom(r, { p });
        const wide = easeIO(seg(T, 11.5, 12.3));
        r.scale.set(1 + wide * .12, 1, 1 + wide * .08);
        S(can, .7 * backOut(seg(T, 6.6, 7.0)));
        n.position.set(.75, 1.55, .3); n.rotation.y = Math.sin(T) * .3; S(n, .5 * backOut(seg(T, 5.8, 6.15)));
        c.show(p1, seg(T, 7.2, 7.45)); c.place(p1, V(-.8, 1.0, .2), 0, 110);
        c.show(p2, seg(T, 9.52, 9.8) - seg(T, 11.4, 11.5)); c.place(p2, V(-.4, 1.3, -.2), -10);
        c.show(p3, seg(T, 11.52, 11.8)); c.place(p3, V(0, 1.3, 0), -20);
        c.show(arrows, seg(T, 11.6, 11.9)); c.place(arrows, V(0, .1, .6), 0);
      } };
    } },
    // 3. USUL 2: vertical stripes, ceiling rises
    { start: 12.88, end: 19.08, build(c) {
      const r = room(1.6, 1.4, 1.0); c.root.add(r); setRoom(r, { p: 1 });
      const ceil = box(1.6, .04, 1.4, 0xf4f1ea, { roughness: .9 }); c.root.add(ceil);
      const n = numCube(2); c.root.add(n);
      const x1 = c.el('YOTIQ ✕', 'lab pill red', 'font-size:62px');
      const x2 = c.el('TIK ✓', 'lab pill green', 'font-size:72px');
      const up = c.el('⬆', 'lab', 'font-size:200px;color:#FFC531');
      const p3 = c.el('SHIFT BALANDROQ', 'lab pill', 'font-size:58px');
      return { update(t, d, T) {
        c.look([1.0, .62, 3.3], [-.05, .62, 0]); r.userData.big.visible = false; r.userData.small.visible = false;
        const v = easeIO(seg(T, 13.72, 15.0));
        setRoom(r, { p: 1, v }); r.userData.big.visible = false; r.userData.small.visible = false;
        const rise = easeIO(seg(T, 17.28, 18.2)) * .22;
        ceil.position.set(0, 1.06 + rise, 0);
        const u = r.userData;
        u.back.scale.y = u.left.scale.y = 1 + rise / 1.0; u.back.position.y = u.left.position.y = (1.0 + rise) / 2 + .04;
        u.vert.scale.y = u.horiz.scale.y = u.paint.scale.y = 1 + rise / .98; u.vert.position.y = u.horiz.position.y = u.paint.position.y = (1.0 + rise) / 2 + .04;
        u.big.position.y = u.small.position.y = 1.0 - .2 + rise;
        n.position.set(-.3, .55, .5); n.rotation.y = Math.sin(T) * .3; S(n, .4 * backOut(seg(T, 12.92, 13.25)));
        c.show(x1, seg(T, 12.95, 13.2) - seg(T, 13.72, 13.85)); c.place(x1, V(0, .6, -.66));
        c.show(x2, seg(T, 14.0, 14.25)); c.place(x2, V(.2, .35, -.66));
        const a = seg(T, 15.6, 16.9); c.show(up, seg(T, 15.6, 15.8)); c.place(up, V(-.35, .55 + a * .35, -.6));
        c.show(p3, seg(T, 17.68, 17.95)); c.place(p3, V(0, .2, .2), 40);
      } };
    } },
    // 4. USUL 3: big heavy chandelier -> compact bright
    { start: 19.08, end: 25.2, build(c) {
      const r = room(); c.root.add(r); setRoom(r, { p: 1, v: 1 });
      const n = numCube(3); c.root.add(n);
      const x1 = c.el("KATTA, OG'IR ✕", 'lab pill red', 'font-size:62px');
      const x2 = c.el("IXCHAM, YORUG' ✓", 'lab pill green', 'font-size:62px');
      return { update(t, d, T) {
        c.look([1.4, 1.3, 3.3], [-.05, .75, 0]);
        const l = seg(T, 22.6, 23.4);
        setRoom(r, { p: 1, v: 1, l });
        const u = r.userData;
        u.big.rotation.y = T * .3; u.small.rotation.y = T * .3;
        if (l < .5) S(u.big, 1.5 + .4 * Math.sin(Math.PI * seg(T, 20.6, 21.2)));
        n.position.set(-.3, .55, .5); n.rotation.y = Math.sin(T) * .3; S(n, .4 * backOut(seg(T, 19.12, 19.45)));
        c.show(x1, seg(T, 20.64, 20.9) - seg(T, 22.5, 22.6)); c.place(x1, V(0, .55, 0), 60);
        c.show(x2, seg(T, 22.92, 23.2)); c.place(x2, V(0, .55, 0), 60);
      } };
    } },
    // 5. BRAND
    { start: 25.2, end: 29.84, build(c) {
      const can1 = paintCan(LIGHT); can1.position.set(-.65, 0, .1); c.root.add(can1);
      const can2 = paintCan(0xcfe3e8); can2.position.set(-.3, 0, -.45); c.root.add(can2);
      const rolls = new THREE.Group(); for (let i = 0; i < 3; i++) { const r = stripeRoll(); r.position.x = i * .17; rolls.add(r); } rolls.position.set(.0, 0, .35); c.root.add(rolls);
      const ch = chandelier(0); ch.position.set(.6, .55, -.2); c.root.add(ch);
      const stand = cyl(.02, .02, .45, 0xd4a853, { metalness: .9, roughness: .25 }, 8); stand.position.set(.6, .26, -.2); c.root.add(stand);
      ch.userData.bulbs.forEach(b => b.material.emissiveIntensity = 1);
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">KRASKA · OBOY · LYUSTRA</span>', 'brandbar', 'top:200px');
      const ps = ['KRASKA', 'OBOY', 'LYUSTRA'].map(x => c.el(x, 'lab pill', 'font-size:56px'));
      const loc = c.el('📍 SHAHRIXON', 'lab pill dark', 'font-size:70px');
      return { update(t, d, T) {
        const o = .3 + t * .12;
        c.look([Math.sin(o) * 3.6, 2.2, Math.cos(o) * 3.6], [0, .35, 0]);
        S(can1, backOut(seg(T, 25.2, 25.5))); S(can2, backOut(seg(T, 25.3, 25.6)));
        S(rolls, backOut(seg(T, 25.96, 26.3)));
        S(ch, backOut(seg(T, 26.48, 26.8))); S(stand, seg(T, 26.48, 26.6));
        [V(-.55, .75, .1), V(.15, .85, .35), V(.6, 1.0, -.2)].forEach((v, i) => { c.show(ps[i], seg(T, [25.2, 25.96, 26.48][i], [25.42, 26.2, 26.7][i]) - seg(T, 27.6, 27.7)); c.place(ps[i], v); });
        brand.style.opacity = seg(T, 27.68, 28.0); brand.style.transform = `scale(${lerp(.7, 1, backOut(seg(T, 27.68, 28.1)))})`;
        c.show(loc, seg(T, 28.8, 29.05)); loc.style.left = '540px'; loc.style.top = '1330px';
      } };
    } },
    // 6. CTA: comment
    { start: 29.84, end: 35.2, build(c) {
      const r = room(); c.root.add(r); setRoom(r, { p: 1, v: 1, l: 1 });
      const card = c.el(`<div style="font-size:70px;font-weight:700;line-height:1.1">QAYSI USUL<br><span style="color:#FFC531">YOQDI?</span></div>
        <div style="margin-top:22px;display:flex;gap:18px;justify-content:center;font-size:50px;font-weight:700">
          <span style="background:#F28C28;border-radius:16px;padding:6px 26px">1</span><span style="background:#F28C28;border-radius:16px;padding:6px 26px">2</span><span style="background:#F28C28;border-radius:16px;padding:6px 26px">3</span></div>
        <div style="font-size:46px;font-weight:500;margin-top:20px">Izohda yozing 👇</div>`, 'card', 'top:180px');
      const save = c.el("🔖 SAQLAB QO'YING", 'lab pill', 'font-size:72px');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">@STROYGRANDUZ</span>', 'brandbar', 'top:1290px');
      return { update(t, d, T) {
        const o = .7 + t * .08;
        c.look([Math.sin(o) * 3.7, 1.6, Math.cos(o) * 3.7], [-.1, .45, 0]);
        card.style.opacity = seg(T, 29.9, 30.2); card.style.transform = `translateY(${(1 - easeOut(seg(T, 29.9, 30.3))) * -60}px)`;
        c.show(save, seg(T, 32.4, 32.65)); save.style.left = '540px'; save.style.top = '1180px';
        brand.style.opacity = seg(T, 33.7, 34.0);
      } };
    } },
  ],
  hideCaption: t => t > 33.9,
};
