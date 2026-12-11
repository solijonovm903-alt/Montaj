import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut, pop } from './engine.js';
import { makeSheet, sag, box, house, snowSystem, sheetGeo, sheetMat } from './shapes.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const support = (x, z, w = .9) => { const b = box(w + .1, .14, .12, 0x7a5532, { roughness: .8 }); b.position.set(x, .07, z); return b; };

export default {
  duration: 39,
  words: 'a',
  keywords: ['tunuka', "o'n", 'yillab', 'qishda', 'egilib', 'qalinli', 'nol', 'butun', "o'ttiz", 'millimetr', 'yupqa', 'qirq', 'besh', 'qor', 'bukilmaydi', 'rux', 'zang', 'kech', 'stroy', 'grand', 'tunukafon', 'kesamiz', 'direkt', 'bepul'],
  scenes: [
    // 1. HOOK: two identical sheets, one sags in snow
    { start: 0, end: 7.85, build(c) {
      const col = 0x2f5d8a;
      const A = makeSheet(col, { width: .9, length: 2.2, waves: 5, h: .06, thick: .012, seg: 24 });
      const B = makeSheet(col, { width: .9, length: 2.2, waves: 5, h: .06, thick: .012, seg: 24 });
      A.position.set(-.6, .16, 0); B.position.set(.6, .16, 0);
      c.root.add(A, B);
      for (const x of [-.6, .6]) for (const z of [-1, 1]) c.root.add(support(x, z));
      const snow = snowSystem(320, [1.1, 2.2], 3.2); snow.position.x = .6; c.root.add(snow);
      const vs = c.el('VS', 'lab', 'font-size:110px;color:#FFC531');
      const l1 = c.el('10+ YIL', 'lab pill green', 'font-size:64px');
      const l2 = c.el('2-QISHDA EGILADI', 'lab pill red', 'font-size:54px');
      const t1 = c.el('QAYSI BIRI?', 'title', 'top:230px;font-size:120px');
      return { update(t) {
        const zoom = easeIO(seg(t, 0, 7.8));
        c.look([lerp(0, .3, zoom), lerp(2.6, 3.4, zoom), lerp(4.5, 5.6, zoom)], [0, .2, 0]);
        const sn = seg(t, 4.6, 5.0);
        snow.visible = t > 4.6;
        const amt = .26 * easeIO(seg(t, 5.6, 7.4));
        sag(B, amt);
        snow.userData.update(t, (x, z) => .26 - amt * Math.max(0, Math.cos(Math.PI * z / 2.2)));
        B.rotation.z = 0;
        c.show(vs, seg(t, .9, 1.2)); c.place(vs, V(0, .5, .6));
        c.show(t1, seg(t, .2, .5)); t1.style.opacity = clamp(seg(t, .2, .5) - seg(t, 2.3, 2.5));
        c.show(l1, seg(t, 2.5, 2.8)); c.place(l1, V(-.6, .55, .7));
        c.show(l2, seg(t, 5.6, 5.9)); c.place(l2, V(.6, .55, .7));
      } };
    } },
    // 2. THICKNESS: cross-sections
    { start: 7.85, end: 17.3, build(c) {
      const thin = makeSheet(0x2f5d8a, { width: 1.1, length: 1.4, waves: 4, h: .14, thick: .02, seg: 2 });
      const thick = makeSheet(0x2f5d8a, { width: 1.1, length: 1.4, waves: 4, h: .14, thick: .034, seg: 2 });
      thin.position.set(0, 1.0, 0); thick.position.set(0, .32, 0);
      c.root.add(thin, thick);
      const st = box(.12, .25, 1.2, 0x7a5532); st.position.set(0, .125, 0); c.root.add(st);
      const p1 = c.el('0.30 MM', 'lab pill red', 'font-size:84px');
      const p2 = c.el('0.45 MM', 'lab pill green', 'font-size:84px');
      const x1 = c.el('✕ ARZON, YUPQA', 'lab', 'font-size:56px;color:#ff8a7a');
      const x2 = c.el('✓ TOM UCHUN', 'lab', 'font-size:56px;color:#7CF0A6');
      const t1 = c.el('FARQ — QALINLIKDA', 'title', 'top:230px;font-size:104px;color:#FFC531');
      return { update(t, d, T) {
        const z = easeOut(seg(t, 0, 1.2));
        c.look([lerp(1.4, .3, z), lerp(1.6, .8, z), lerp(5.6, 4.1, z) - .3 * seg(t, 1.2, 9)], [0, .62, 0]);
        // thin sheet flex
        const fl = T > 12.6 && T < 14.6 ? Math.sin((T - 12.6) * 14) * .05 * (1 - seg(T, 12.6, 14.6)) : 0;
        thin.rotation.z = fl;
        thick.visible = T > 14.6; thick.scale.setScalar(backOut(seg(T, 14.6, 15.0)) || .001);
        st.visible = false;
        c.show(t1, seg(T, 8.0, 8.4));
        c.show(p1, seg(T, 10.9, 11.2)); c.place(p1, V(0, .86, .7), 20);
        c.show(x1, seg(T, 12.7, 13.0)); c.place(x1, V(0, .86, .7), 110);
        c.show(p2, seg(T, 15.6, 15.9)); c.place(p2, V(0, .18, .7), 20);
        c.show(x2, seg(T, 16.5, 16.8)); c.place(x2, V(0, .18, .7), 110);
      } };
    } },
    // 3. SNOW + WEIGHT on thick sheet: doesn't bend
    { start: 17.3, end: 20.76, build(c) {
      const S = makeSheet(0x2f5d8a, { width: 1.0, length: 2.2, waves: 5, h: .06, thick: .016, seg: 24 });
      S.position.set(0, .16, 0); c.root.add(S);
      for (const z of [-1, 1]) c.root.add(support(0, z, 1));
      const snowCap = new THREE.Mesh(new THREE.BoxGeometry(1.0, .14, 2.0, 1, 1, 1), new THREE.MeshStandardMaterial({ color: 0xf6fbff, roughness: .95 }));
      snowCap.castShadow = true; snowCap.position.set(0, .29, 0); c.root.add(snowCap);
      const snow = snowSystem(260, [1.4, 2.4], 3); c.root.add(snow);
      const w = box(.42, .32, .42, 0x30343c, { metalness: .6, roughness: .35 }); c.root.add(w);
      const wl = c.el('100 KG', 'lab', 'font-size:58px');
      const ok = c.el('✓ BUKILMAYDI', 'lab pill green', 'font-size:70px');
      const t1 = c.el('QOR + YUK SINOVI', 'title', 'top:230px;font-size:96px');
      return { update(t, d, T) {
        c.look([3.0 - t * .25, 2.5, 4.2], [0, .35, 0]);
        snow.userData.update(T, () => .36);
        snowCap.scale.y = Math.max(.01, easeOut(seg(T, 17.3, 18.3)));
        snowCap.position.y = .23 + .07 * snowCap.scale.y;
        const drop = easeIn2(seg(T, 18.8, 19.25));
        const bounce = T > 19.25 ? Math.abs(Math.sin((T - 19.25) * 12)) * .03 * Math.max(0, 1 - (T - 19.25) * 2) : 0;
        w.position.set(0, lerp(2.6, .53, drop) + bounce, .1);
        sag(S, T > 19.25 ? .008 * (1 - seg(T, 19.25, 19.8)) : 0);
        c.show(t1, seg(T, 17.35, 17.7));
        c.show(wl, seg(T, 18.8, 19.0)); c.place(wl, w.position.clone().add(V(0, .3, 0)));
        c.show(ok, seg(T, 19.7, 20.0)); c.place(ok, V(0, 1.15, 0));
      } };
    } },
    // 4. LAYERS: zinc coating
    { start: 20.76, end: 26.12, build(c) {
      const layers = [
        { name: "PO'LAT ASOS", col: 0x5b616b, m: { metalness: .7, roughness: .45 } },
        { name: 'RUX (Zn)', col: 0xd9dde3, m: { metalness: 1, roughness: .18 } },
        { name: 'GRUNT', col: 0xe9dca2, m: { metalness: 0, roughness: .7 } },
        { name: "POLIMER BO'YOQ", col: 0x2f5d8a, m: { metalness: .35, roughness: .35 } },
      ];
      const meshes = layers.map((L, i) => {
        const m = new THREE.Mesh(sheetGeo({ width: 1.3, length: 1.1, waves: 4, h: .07, thick: .02, seg: 1 }), sheetMat(L.col, L.m));
        m.castShadow = true; m.receiveShadow = true; c.root.add(m); return m;
      });
      const labs = layers.map((L, i) => c.el(L.name, i === 1 ? 'lab pill' : 'lab pill dark', `font-size:${i === 1 ? 62 : 46}px`));
      const t1 = c.el('IKKINCHI SIR', 'title', 'top:200px;font-size:96px');
      const t2 = c.el('RUX QALIN = ZANG KECH', 'title', 'top:330px;font-size:84px;color:#FFC531');
      const zn = c.el('', 'lab', '');
      return { update(t, d, T) {
        c.look([2.0, 2.0, 4.6], [0, 1.0, 0]);
        const ex = easeIO(seg(T, 21.0, 22.4));
        meshes.forEach((m, i) => {
          m.position.set(0, .25 + i * lerp(.022, .34, ex), 0);
          m.rotation.y = .25 * Math.sin(T * .4);
          const L = labs[i];
          c.show(L, seg(T, 21.6 + i * .25, 21.9 + i * .25));
          c.place(L, m.position.clone().add(V(0, .1, .55)), 0, 250);
        });
        // zinc pulse
        const pulse = T > 21.76 ? .5 + .5 * Math.sin((T - 21.76) * 6) : 0;
        meshes[1].material.emissive = new THREE.Color(0xffc531); meshes[1].material.emissiveIntensity = .25 * pulse * (T < 26 ? 1 : 0);
        c.show(t1, seg(T, 20.8, 21.1));
        c.show(t2, seg(T, 22.9, 23.2));
      } };
    } },
    // 5. BRAND: measure + cut
    { start: 26.12, end: 32.5, build(c) {
      const cols = [0x6b7076, 0x7a3b2e, 0x2e6b4a, 0x2f5d8a, 0x9a2a22, 0xb9bec5];
      const stack = cols.map((col, i) => { const s = makeSheet(col, { width: 1.1, length: 2.2, waves: 5, h: .06, thick: .012, seg: 2 }); s.position.set(0, .03 + i * .075, 0); c.root.add(s); return s; });
      // top sheet split in two halves for cut
      const halves = [0, 1].map(k => { const s = makeSheet(0xb9bec5, { width: 1.1, length: 1.1, waves: 5, h: .06, thick: .012, seg: 2 }); c.root.add(s); return s; });
      stack[5].visible = false;
      // caliper
      const cal = new THREE.Group();
      const steel = { metalness: .9, roughness: .25 };
      const bar = box(.08, 1.1, .03, 0xd0d4da, steel); bar.position.y = .55; cal.add(bar);
      const j1 = box(.3, .05, .03, 0xd0d4da, steel); j1.position.set(.14, .02, 0); cal.add(j1);
      const j2 = box(.3, .05, .03, 0xd0d4da, steel); cal.add(j2);
      const disp = box(.26, .2, .05, 0xF28C28); disp.position.set(-.02, .62, .03); cal.add(disp); const scr = box(.18, .1, .01, 0x0f172a); scr.position.set(-.02, .64, .06); cal.add(scr);
      c.root.add(cal);
      const blade = box(1.3, .012, .02, 0xffb347, { emissive: 0xff8a00, emissiveIntensity: 2 }); c.root.add(blade);
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>', 'brandbar');
      const mm = c.el('0.00 MM', 'lab pill green', 'font-size:80px');
      const p2 = c.el("O'LCHAMINGIZGA KESAMIZ", 'lab pill', 'font-size:58px');
      return { update(t, d, T) {
        const orbit = t * .12;
        c.look([Math.sin(orbit + .5) * 4.2, 2.6, Math.cos(orbit + .5) * 4.2], [0, .3, 0]);
        brand.style.opacity = seg(T, 26.2, 26.5); brand.style.transform = `scale(${lerp(.8, 1, backOut(seg(T, 26.2, 26.6)))})`;
        stack.forEach((s, i) => { const p = easeOut(seg(T, 26.3 + i * .12, 26.7 + i * .12)); s.position.y = .03 + i * .075 + (1 - p) * 2; s.visible = i < 5 && p > 0; });
        const topY = .03 + 5 * .075, hp = easeOut(seg(T, 26.9, 27.3));
        const split = easeOut(seg(T, 31.3, 31.9)) * .25;
        halves[0].position.set(0, topY + (1 - hp) * 2, -.55 - split);
        halves[1].position.set(0, topY + (1 - hp) * 2, .55 + split);
        halves[1].rotation.y = split * .4;
        // caliper slides in to the edge at 28.2
        const ci = easeOut(seg(T, 28.0, 28.6)), co = easeIO(seg(T, 30.0, 30.4));
        cal.position.set(.62 + (1 - ci) * 1.5 + co * 2, topY - .05, .9);
        cal.rotation.y = 0; cal.visible = T < 30.15;
        j2.position.set(.14, lerp(.35, .1, easeOut(seg(T, 28.6, 29.0))), 0);
        const val = .45 * easeOut(seg(T, 28.6, 29.2));
        mm.innerHTML = val.toFixed(2) + ' MM ✓';
        c.show(mm, seg(T, 28.5, 28.7) - seg(T, 30.2, 30.4)); c.place(mm, V(.6, 1.25, .9));
        // blade cut 30.6 -> 31.3
        const bc = seg(T, 30.6, 31.3);
        blade.visible = T > 30.5 && T < 31.5;
        blade.position.set(lerp(1.6, 0, easeOut(bc)), topY + .1, 0);
        c.show(p2, seg(T, 31.0, 31.3)); c.place(p2, V(0, 1.3, 0));
      } };
    } },
    // 6. CTA
    { start: 32.5, end: 39, build(c) {
      const h = house(0x9a2a22); c.root.add(h);
      const card = c.el(`<div style="font-size:66px;font-weight:700;line-height:1.1">TOM O'LCHAMINI<br><span style="color:#FFC531">DIRECT'GA</span> YUBORING</div>
        <div style="font-size:44px;font-weight:500;margin-top:18px;opacity:.95">Nechta list kerakligini<br><b style="color:#7CF0A6">BEPUL</b> hisoblab beramiz</div>`, 'card', 'top:200px');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>', 'brandbar', 'top:1300px');
      return { update(t, d, T) {
        h.rotation.y = -.6 + t * .18;
        h.scale.setScalar(Math.max(.001, backOut(seg(t, 0, .5))));
        c.look([0, 2.0, 5.4], [0, .5, 0]);
        card.style.opacity = seg(T, 32.7, 33.0); card.style.transform = `translateY(${(1 - easeOut(seg(T, 32.7, 33.1))) * -60}px)`;
        brand.style.opacity = seg(T, 37.5, 37.9);
      } };
    } },
  ],
  hideCaption: t => t > 37.6,
  merge: [[['nol', 'butun', "o'ttiz", 'millimetr,'], '0.30 MM'], [['nol', 'butun', 'qirq', 'besh'], '0.45 MM']],
};
function easeIn2(x) { return x * x; }
