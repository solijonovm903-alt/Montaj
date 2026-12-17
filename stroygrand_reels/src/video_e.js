import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut } from './engine.js';
import { makeSheet, box, cyl, house } from './shapes.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const BLUE = 0x2f5d8a;

// falling rain / drops
function rain(n, area, top, speed = 3.2) {
  const im = new THREE.InstancedMesh(new THREE.CylinderGeometry(.006, .006, .14, 5),
    new THREE.MeshStandardMaterial({ color: 0x9fd3ff, roughness: .1, transparent: true, opacity: .7 }), n);
  let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const d = []; for (let i = 0; i < n; i++) d.push([(r() - .5) * area[0], r() * top, (r() - .5) * area[1], .8 + r() * .4]);
  const M = new THREE.Matrix4();
  im.userData.update = (t, floor = () => 0) => {
    for (let i = 0; i < n; i++) {
      const [x, y0, z, sp] = d[i];
      let y = top - ((t * speed * sp + y0) % top);
      if (y < floor(x, z)) y = -5;
      M.makeTranslation(x, y, z); im.setMatrixAt(i, M);
    }
    im.instanceMatrix.needsUpdate = true;
  };
  return im;
}
function drop() {
  const m = new THREE.Mesh(new THREE.SphereGeometry(.035, 16, 12), new THREE.MeshStandardMaterial({ color: 0x6ec3ff, roughness: .05, metalness: .1, transparent: true, opacity: .9 }));
  m.scale.y = 1.3; return m;
}
function screw() {
  const g = new THREE.Group(); const steel = { metalness: .9, roughness: .25 };
  const shaft = cyl(.03, .02, .5, 0xc9ced6, steel, 16); shaft.position.y = -.25; g.add(shaft);
  for (let i = 0; i < 8; i++) { const th = new THREE.Mesh(new THREE.TorusGeometry(.032, .008, 6, 16), new THREE.MeshStandardMaterial({ color: 0xc9ced6, ...steel })); th.rotation.x = Math.PI / 2; th.position.y = -.08 - i * .05; g.add(th); }
  const washerM = cyl(.085, .085, .02, 0xb9bec5, steel); washerM.position.y = .03; g.add(washerM);
  const rubber = cyl(.09, .09, .03, 0x141414, { roughness: .9 }); rubber.position.y = .005; g.add(rubber);
  const head = cyl(.06, .06, .07, 0xd8dde4, steel, 6); head.position.y = .08; g.add(head);
  g.userData.rubber = rubber; return g;
}

export default {
  duration: 40.2,
  words: 'e',
  keywords: ['tom', 'yomg', 'oqdimi', 'tunuka', "o'rnatish", 'uchta', 'xato', 'samorez', 'qiyshiq', 'qattiq', 'rezina', 'shayba', 'suv', 'ustma-ust', 'kam', 'bitta', "to'lqin", 'bolgarka', 'rux', 'kuydir', 'zang', 'stroy', 'grand', 'ustalar', 'butun', "o'zbekiston", 'shahrixon', 'bepul', 'izohda', 'list'],
  scenes: [
    // 1. HOOK: leaking roof in the rain
    { start: 0, end: 7.7, build(c) {
      const h = house(0x2f5d8a); h.scale.setScalar(1.5); c.root.add(h);
      const R = rain(500, [4, 3], 4.5, 3.4); c.root.add(R);
      const drops = [0, 1, 2].map(() => { const d = drop(); c.root.add(d); return d; });
      const puddle = new THREE.Mesh(new THREE.CircleGeometry(.4, 40), new THREE.MeshStandardMaterial({ color: 0x5fb4f0, roughness: .05, metalness: .2, transparent: true, opacity: .75 }));
      puddle.rotation.x = -Math.PI / 2; puddle.position.set(.25, .011, 1.4); c.root.add(puddle);
      const t1 = c.el('YANGI TOM<br><span style="color:#FFC531">OQYAPTIMI?</span>', 'title', 'top:220px;font-size:120px;line-height:1.02');
      const p1 = c.el('✕ TUNUKADA EMAS', 'lab pill dark', 'font-size:60px');
      const p2 = c.el("AYB — O'RNATISHDA", 'lab pill red', 'font-size:66px');
      const p3 = c.el('3 TA XATO', 'title', 'top:1230px;font-size:110px;color:#FFC531');
      return { update(t) {
        const z = easeIO(seg(t, 0, 7.7));
        c.look([lerp(-1.4, 1.2, z), lerp(2.6, 2.2, z), lerp(7.6, 6.4, z)], [0, .8, 0]);
        R.userData.update(t, (x, zz) => (Math.abs(x) < 1.35 && Math.abs(zz) < 1.05) ? 2.1 - Math.abs(x) * .55 : 0);
        drops.forEach((d, i) => { const k = ((t * .9 + i * .33) % 1); d.position.set(.25, lerp(1.25, .03, k * k), 1.4); d.visible = t > 1 && k < .97; });
        puddle.scale.setScalar(.2 + .8 * easeOut(seg(t, 1, 6)));
        c.show(t1, seg(t, .1, .4)); t1.style.opacity = clamp(seg(t, .1, .4) - seg(t, 3.7, 3.9));
        c.show(p1, seg(t, 3.9, 4.2)); p1.style.left='540px'; p1.style.top='300px';
        c.show(p2, seg(t, 5.0, 5.3)); p2.style.left='540px'; p2.style.top='430px';
        c.show(p3, seg(t, 6.6, 6.9));
      } };
    } },
    // 2. MISTAKE 1: screw
    { start: 7.7, end: 15.4, build(c) {
      const mk = x => { const s = makeSheet(BLUE, { width: .78, length: 1.0, waves: 4, h: .09, thick: .016, seg: 1 }); s.position.set(x, .4, 0); c.root.add(s); const b = box(.78, .12, .14, 0x7a5532, { roughness: .8 }); b.position.set(x, .28, 0); c.root.add(b); return s; };
      mk(-.42); mk(.42);
      const bad = screw(), good = screw(); c.root.add(bad, good);
      const d = drop(); c.root.add(d);
      const t1 = c.el('1-XATO: SAMOREZ', 'title', 'top:220px;font-size:104px;color:#FFC531');
      const l1 = c.el('✕ QIYSHIQ / QATTIQ', 'lab pill red', 'font-size:52px');
      const l2 = c.el("✓ TIK, ME'YORIDA", 'lab pill green', 'font-size:52px');
      const l3 = c.el('SHAYBA EZILDI', 'lab pill dark', 'font-size:48px');
      const l4 = c.el('SUV O\'TADI', 'lab', 'font-size:56px;color:#9fd3ff');
      return { update(t, dd, T) {
        const o = Math.sin(t * .35) * .25;
        c.look([o*.6, 2.1, 3.8], [0, .45, 0]);
        // screws come down spinning
        const pb = easeOut(seg(T, 8.6, 9.6)), pg = easeOut(seg(T, 9.0, 10.0));
        const tilt = .38 * easeOut(seg(T, 9.3, 9.9));
        bad.position.set(-.42 + .03, lerp(1.6, .5, pb), .05); bad.rotation.set(0, T * 6 * (1 - pb), tilt);
        good.position.set(.42 + .03, lerp(1.6, .53, pg), .05); good.rotation.set(0, T * 6 * (1 - pg), 0);
        const squash = easeOut(seg(T, 10.8, 11.4));
        bad.userData.rubber.scale.set(1 + squash * .5, 1 - squash * .7, 1 + squash * .5);
        const k = T > 13.8 ? ((T - 13.8) * .8) % 1 : 0;
        d.visible = T > 13.8; d.position.set(-.39, lerp(.48, .0, k), .05);
        c.show(t1, seg(T, 7.75, 8.1));
        c.show(l1, seg(T, 9.3, 9.6)); c.place(l1, V(-.42, .95, 0), -40);
        c.show(l2, seg(T, 10.0, 10.3)); c.place(l2, V(.42, .95, 0), 40);
        c.show(l3, seg(T, 12.7, 13.0)); c.place(l3, V(-.42, .5, .3), 90);
        c.show(l4, seg(T, 14.3, 14.6)); c.place(l4, V(-.42, .1, .3), 60);
      } };
    } },
    // 3. MISTAKE 2: overlap
    { start: 15.4, end: 22.0, build(c) {
      const A = makeSheet(BLUE, { width: 1.2, length: 1.8, waves: 5, h: .08, thick: .014, seg: 1 });
      const B = makeSheet(0x3a6fa3, { width: 1.2, length: 1.8, waves: 5, h: .08, thick: .014, seg: 1 });
      A.position.set(-.55, .2, 0); c.root.add(A, B);
      for (const z of [-.7, .7]) { const b = box(2.6, .1, .12, 0x7a5532, { roughness: .8 }); b.position.set(0, .14, z); c.root.add(b); }
      const ds = [0, 1, 2].map(() => { const d = drop(); c.root.add(d); return d; });
      const t1 = c.el("2-XATO: USTMA-UST KAM", 'title', 'top:200px;font-size:96px;color:#FFC531;background:rgba(13,18,38,.85);padding:14px 0');
      const l1 = c.el('✕ OCHIQ JOY', 'lab pill red', 'font-size:56px');
      const l2 = c.el("✓ KAMIDA 1 TO'LQIN", 'lab pill green', 'font-size:60px');
      return { update(t, dd, T) {
        c.look([-.07, 4.4, 4.0], [-.07, .2, 0]);
        // B slides in: first leaves gap, then overlaps 1 wave (wave = 0.24)
        const gapX = .55 + 1.2 + .06, okX = -.55 + 1.2 - .24;
        const s1 = easeOut(seg(T, 16.3, 17.2)), s2 = easeIO(seg(T, 18.6, 19.6));
        B.position.set(lerp(2.6, gapX, s1) + (okX - gapX) * s2, .2 + .016 * s2, 0);
        const gapOn = T > 17.2 && T < 18.6;
        ds.forEach((d, i) => { const k = ((T * 1.1 + i * .33) % 1); d.visible = gapOn; d.position.set(.08, lerp(1.2, .02, k), -.5 + i * .5); });
        c.show(t1, seg(T, 15.45, 15.8));
        c.show(l1, seg(T, 17.5, 17.8) - seg(T, 18.5, 18.7)); c.place(l1, V(.08, .7, 0));
        c.show(l2, seg(T, 19.8, 20.1)); c.place(l2, V(.35, .7, 0));
      } };
    } },
    // 4. MISTAKE 3: grinder
    { start: 22.0, end: 28.84, build(c) {
      const S = makeSheet(BLUE, { width: 1.4, length: 1.6, waves: 6, h: .07, thick: .014, seg: 1 });
      S.position.set(0, .3, 0); c.root.add(S);
      const st = box(1.4, .24, 1.2, 0x7a5532, { roughness: .8 }); st.position.set(0, .12, 0); c.root.add(st);
      const rust = box(1.42, .09, .06, 0x8a3b12, { roughness: 1 }); rust.position.set(0, .34, .8); c.root.add(rust);
      const gr = new THREE.Group();
      const body = cyl(.11, .11, .7, 0x1f6fb8, { roughness: .5 }); body.rotation.z = Math.PI / 2; body.position.x = .35; gr.add(body);
      const disk = cyl(.3, .3, .02, 0x777b82, { metalness: .6, roughness: .5 }); disk.rotation.x = Math.PI / 2; gr.add(disk);
      const guard = cyl(.32, .32, .06, 0x2a2a2a, {}, 32); guard.rotation.x = Math.PI / 2; guard.scale.set(1, 1, 1); guard.position.set(0, .14, -.05); guard.scale.y = .5; gr.add(guard);
      c.root.add(gr);
      const N = 90, sp = new THREE.InstancedMesh(new THREE.SphereGeometry(.012, 6, 6), new THREE.MeshBasicMaterial({ color: 0xffb030 }), N); c.root.add(sp);
      let sd = 5; const r = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      const P = []; for (let i = 0; i < N; i++) P.push([r(), (r() - .5) * 1.4, r() * 1.2 + .6, r() * 1.6 + .8]);
      const M = new THREE.Matrix4();
      const t1 = c.el('3-XATO: BOLGARKA', 'title', 'top:220px;font-size:104px;color:#FFC531');
      const l1 = c.el('RUX KUYADI', 'lab pill red', 'font-size:58px');
      const l2 = c.el('✕ CHET ZANGLAYDI', 'lab pill red', 'font-size:56px');
      const l3 = c.el("✓ TUNUKA QAYCHISI BILAN KESING", 'title', 'top:1240px;font-size:64px;color:#7CF0A6;background:rgba(13,18,38,.85);padding:12px 0');
      return { update(t, dd, T) {
        c.look([2.0, 2.4, 3.9], [0, .3, .3]);
        const on = T > 23.3 && T < 26.6;
        const p = easeIO(seg(T, 23.3, 26.4));
        gr.visible = T < 26.9; gr.position.set(lerp(-.75, .75, p), .3 + .0, .8 + (T < 23.3 ? (1 - seg(T, 22.4, 23.3)) * 1.2 : 0) + (T > 26.4 ? seg(T, 26.4, 26.9) * 1.5 : 0));
        disk.rotation.y = T * 40;
        for (let i = 0; i < N; i++) {
          const [ph, dx, vy, vz] = P[i]; const k = ((T * 2 + ph) % 1);
          if (!on) { M.makeTranslation(0, -5, 0); } else M.makeTranslation(gr.position.x - .1 + dx * k * .4, .32 + vy * k * .5 - k * k * .9, .82 + vz * k * .7);
          sp.setMatrixAt(i, M);
        }
        sp.instanceMatrix.needsUpdate = true;
        // rust grows behind grinder
        const rx = clamp((T - 26.9) / 1.2);
        rust.visible = T > 23.4; const cut = clamp((gr.position.x + .7) / 1.4);
        rust.scale.x = Math.max(.001, cut); rust.position.x = -.7 + .7 * cut;
        rust.material.color.setHex(T > 27.2 ? 0x8a3b12 : 0x4a4a4a);
        rust.material.color.lerp(new THREE.Color(0xb5521b), rx);
        c.show(t1, seg(T, 22.05, 22.4));
        c.show(l1, seg(T, 25.6, 25.9)); c.place(l1, V(0, .95, .6));
        c.show(l2, seg(T, 27.3, 27.6)); c.place(l2, V(0, .62, .85), 40);
        c.show(l3, seg(T, 27.9, 28.2));
      } };
    } },
    // 5. BRAND: masters install
    { start: 28.84, end: 36.06, build(c) {
      const h = house(0x2f5d8a); h.scale.setScalar(1.45); c.root.add(h);
      const r1 = h.userData['roof-1'], r2 = h.userData['roof1'];
      const truck = new THREE.Group();
      const cab = box(.32, .3, .36, 0xF28C28); cab.position.set(.45, .2, 0); truck.add(cab);
      const bed = box(.6, .08, .4, 0x2d2f36); bed.position.set(0, .1, 0); truck.add(bed);
      const load = box(.56, .12, .34, 0x3a6fa3, { metalness: .5, roughness: .3 }); load.position.set(0, .2, 0); truck.add(load);
      for (const x of [-.2, .45]) for (const z of [-.2, .2]) { const w = cyl(.07, .07, .05, 0x111111, {}, 20); w.rotation.x = Math.PI / 2; w.position.set(x, .07, z); truck.add(w); }
      truck.scale.setScalar(1.3); c.root.add(truck);
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>', 'brandbar', 'top:200px');
      const p1 = c.el("🔧 USTALAR O'RNATIB BERADI", 'lab pill', 'font-size:56px');
      const p2 = c.el("BUTUN O'ZBEKISTON BO'YLAB", 'lab pill dark', 'font-size:52px');
      const p3 = c.el("🚚 SHAHRIXON BO'YLAB YETKAZISH <b style='color:#FFC531'>BEPUL</b>", 'lab pill green', 'font-size:48px');
      return { update(t, dd, T) {
        const o = -.5 + t * .1;
        c.look([Math.sin(o) * 7.6, 3.0, Math.cos(o) * 7.6], [0, 1.0, 0]);
        // roof sheets land
        const a = easeOut(seg(T, 30.0, 30.6)), b = easeOut(seg(T, 30.4, 31.0));
        r1.position.y = r1.userData.y0 ??= r1.position.y; r2.userData.y0 ??= r2.position.y;
        r1.position.y = r1.userData.y0 + (1 - a) * 1.5; r2.position.y = r2.userData.y0 + (1 - b) * 1.5;
        r1.visible = T > 30.0; r2.visible = T > 30.4;
        const tr = easeOut(seg(T, 33.5, 34.6));
        truck.visible = T > 33.4; truck.position.set(lerp(-4.5, -1.4, tr), 0, 1.3);
        brand.style.opacity = seg(T, 28.9, 29.2); brand.style.transform = `scale(${lerp(.8, 1, backOut(seg(T, 28.9, 29.3)))})`;
        c.show(p1, seg(T, 30.1, 30.4)); p1.style.left = '540px'; p1.style.top = '520px';
        c.show(p2, seg(T, 31.5, 31.8)); p2.style.left = '540px'; p2.style.top = '640px';
        c.show(p3, seg(T, 33.6, 33.9)); p3.style.left = '540px'; p3.style.top = '1290px';
      } };
    } },
    // 6. CTA: comment with roof size
    { start: 36.06, end: 40.2, build(c) {
      const h = house(0x2f5d8a); h.scale.setScalar(1.2); c.root.add(h);
      const card = c.el(`<div style="font-size:68px;font-weight:700;line-height:1.1">TOM O'LCHAMINI<br><span style="color:#FFC531">IZOHDA</span> YOZING</div>
        <div style="margin:26px auto 0;display:inline-block;background:#fff;color:#111;border-radius:22px;padding:14px 30px;font-size:52px;font-weight:700;text-shadow:none">💬 16.20 × 15.80</div>
        <div style="font-size:46px;font-weight:500;margin-top:22px">Nechta list ketishini aytamiz</div>`, 'card', 'top:200px');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>', 'brandbar', 'top:1290px');
      return { update(t, dd, T) {
        h.rotation.y = -.6 + t * .18;
        c.look([0, 2.0, 5.2], [0, .6, 0]);
        card.style.opacity = seg(T, 36.1, 36.4); card.style.transform = `translateY(${(1 - easeOut(seg(T, 36.1, 36.5))) * -60}px)`;
        brand.style.opacity = seg(T, 39.4, 39.7);
      } };
    } },
  ],
  hideCaption: t => t > 39.6,
};
