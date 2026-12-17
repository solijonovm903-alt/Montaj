import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut } from './engine.js';
import { box, cyl } from './shapes.js';
import { paintCan, roll, chandelier } from './video_c.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));
const W = 2.4, D = 1.5, H = 1.5;
const NS = 16;

function roomG() {
  const g = new THREE.Group();
  const floor = box(W, .04, D, 0x9c7552, { roughness: .7 }); floor.position.y = .02; g.add(floor);
  const back = box(W, H, .04, 0x8d8a84, { roughness: .95 }); back.position.set(0, H / 2 + .04, -D / 2); g.add(back);
  const left = box(.04, H, D, 0x8d8a84, { roughness: .95 }); left.position.set(-W / 2, H / 2 + .04, 0); g.add(left);
  const sofa = new THREE.Group(); const s1 = box(1.0, .2, .38, 0x34465f); s1.position.y = .14; sofa.add(s1); const s2 = box(1.0, .34, .1, 0x34465f); s2.position.set(0, .33, -.15); sofa.add(s2);
  for (const x of [-.52, .52]) { const a = box(.08, .26, .38, 0x2c3b52); a.position.set(x, .17, 0); sofa.add(a); }
  sofa.position.set(0, 0, -D / 2 + .32); g.add(sofa);
  // dim bare bulb
  const cord = cyl(.006, .006, .35, 0x222222); cord.position.set(0, H + .04 - .175, 0); g.add(cord);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.05, 16, 12), new THREE.MeshStandardMaterial({ color: 0xfff2c4, emissive: 0xffd27a, emissiveIntensity: .25 })); bulb.position.set(0, H + .04 - .38, 0); g.add(bulb);
  // reyka: backing + slats
  const backing = box(1.6, 1.3, .02, 0x2b2622, { roughness: .8 }); backing.position.set(0, .7, -D / 2 + .03); g.add(backing);
  const slats = []; for (let i = 0; i < NS; i++) { const s = box(.055, 1.3, .035, 0xb5824d, { roughness: .6 }); s.geometry.translate(0, .65, 0); s.position.set(-.75 + i * .1, .05, -D / 2 + .055); g.add(s); slats.push(s); }
  // dekor plast: frames on sides + cornice + skirting
  const dek = [];
  const frame = (cx, cy, fw, fh) => { const parts = [[0, fh / 2, fw, .025], [0, -fh / 2, fw, .025], [-fw / 2, 0, .025, fh], [fw / 2, 0, .025, fh]]; parts.forEach(([x, y, w, h]) => { const p = box(w, h, .02, 0xf6f1e4, { roughness: .4 }); p.position.set(cx + x, cy + y, -D / 2 + .04); g.add(p); dek.push(p); }); };
  for (const sx of [-1, 1]) { frame(sx * 1.0, 1.05, .28, .5); frame(sx * 1.0, .45, .28, .5); }
  const cornice = box(W, .06, .05, 0xf6f1e4, { roughness: .4 }); cornice.position.set(0, H + .01, -D / 2 + .05); g.add(cornice); dek.push(cornice);
  const skirt = box(W, .07, .03, 0xf6f1e4, { roughness: .4 }); skirt.position.set(0, .075, -D / 2 + .04); g.add(skirt); dek.push(skirt);
  const led = box(1.6, .015, .015, 0xffe2a8, { emissive: 0xffc46a, emissiveIntensity: 0 }); led.position.set(0, 1.37, -D / 2 + .07); g.add(led);
  // lyustra
  const ch = chandelier(.3); ch.scale.setScalar(1.25); g.add(ch);
  const warm = new THREE.PointLight(0xffd59a, 0, 6, 1.4); warm.position.set(0, 1.0, .3); g.add(warm);
  const wash = new THREE.PointLight(0xffc46a, 0, 3, 2); wash.position.set(0, 1.2, -D / 2 + .4); g.add(wash);
  g.userData = { slats, backing, dek, led, ch, warm, wash, bulb, cord };
  return g;
}
// r: reyka 0..1, d: dekor 0..1, l: lyustra 0..1
function setG(g, { r = 0, d = 0, l = 0 }) {
  const u = g.userData;
  u.backing.visible = r > 0; u.backing.scale.x = Math.max(.001, clamp(r * 3));
  u.slats.forEach((s, i) => { const q = easeOut(clamp(r * NS * .6 - i * .5)); s.scale.y = Math.max(.001, q); s.visible = q > 0; });
  u.dek.forEach((p, i) => { const q = backOut(clamp(d * 6 - i * .25)); S(p, q); p.visible = q > .001; });
  u.led.material.emissiveIntensity = 1.6 * clamp(d * 2 - 1); u.wash.intensity = 1.2 * clamp(d * 2 - 1);
  const ld = easeOut(clamp(l * 1.5));
  u.ch.visible = l > 0; u.ch.position.set(0, lerp(H + .8, H - .15, ld), .05);
  u.cord.visible = u.bulb.visible = l <= 0;
  u.ch.userData.bulbs.forEach(b => b.material.emissiveIntensity = 1.5 * clamp(l * 2 - 1));
  u.warm.intensity = 2.0 * clamp(l * 2 - 1);
}
const ALL = { r: 1, d: 1, l: 1 };

export default {
  duration: 36.2,
  words: 'g',
  keywords: ['bitta', 'devor', 'natija', 'oxirida', 'oddiy', "bo'sh", 'xira', 'birinchi', 'reyka', "yog'och", 'issiq', 'zamonaviy', 'ikkinchi', 'dekor', 'plast', 'uchinchi', 'yorug', 'lyustra', 'boshqacha', 'kraska', 'oboy', 'stroy', 'grand', 'shahrixon', 'oldingisi', 'keyingisi', 'izohda', 'obuna'],
  scenes: [
    // 1. HOOK: teaser of result, then rewind
    { start: 0, end: 4.0, build(c) {
      const r = roomG(); c.root.add(r);
      const t1 = c.el('FAQAT <span style="color:#FFC531">BITTA</span><br>DEVOR', 'title', 'top:200px;font-size:124px;line-height:1.02');
      const p1 = c.el('⏪ NATIJA OXIRIDA 👀', 'lab pill', 'font-size:66px');
      return { update(t) {
        const rw = seg(t, 2.1, 2.6);
        setG(r, rw <= 0 ? ALL : { r: 1 - rw, d: 1 - rw, l: 1 - rw });
        c.look([lerp(1.4, .5, easeIO(seg(t, 0, 4))), 1.5, lerp(4.6, 5.4, seg(t, 0, 4))], [0, .65, 0]);
        c.show(t1, seg(t, .05, .3));
        c.show(p1, seg(t, 2.3, 2.6)); p1.style.left = '540px'; p1.style.top = '1250px';
      } };
    } },
    // 2. PLAIN
    { start: 4.0, end: 7.44, build(c) {
      const r = roomG(); c.root.add(r); setG(r, {});
      const t1 = c.el('ODDIY XONA', 'title', 'top:200px;font-size:110px');
      const p1 = c.el("✕ BO'SH DEVOR", 'lab pill dark', 'font-size:56px'), p2 = c.el('✕ XIRA CHIROQ', 'lab pill dark', 'font-size:56px');
      return { update(t, d, T) {
        c.look([.3 + t * .1, 1.5, 5.3], [0, .65, 0]);
        c.show(t1, seg(t, 0, .3));
        c.show(p1, seg(T, 5.5, 5.8)); c.place(p1, V(.6, 1.1, -D / 2));
        c.show(p2, seg(T, 6.4, 6.7)); c.place(p2, V(0, H - .2, 0), -70);
      } };
    } },
    // 3-5. steps
    ...[
      [7.44, 13.44, '1', "YOG'OCH REYKA", 'ISSIQ VA ZAMONAVIY', 10.08, { k: 'r', a: 8.4, b: 10.4 }, {}],
      [13.44, 16.96, '2', 'DEKOR PLAST', '', 0, { k: 'd', a: 14.4, b: 16.0 }, { r: 1 }],
      [16.96, 20.36, '3', 'YORUG\' LYUSTRA', '', 0, { k: 'l', a: 17.6, b: 19.2 }, { r: 1, d: 1 }],
    ].map(([A, B, n, name, sub, tSub, anim, base]) => ({ start: A, end: B, build(c) {
      const r = roomG(); c.root.add(r);
      const t1 = c.el(`<span style="display:inline-block;background:#F28C28;border-radius:22px;padding:0 34px;margin-right:18px">${n}</span>${name}`, 'title', 'top:200px;font-size:100px');
      const p1 = c.el(sub || ' ', 'lab pill green', 'font-size:58px');
      return { update(t, d, T) {
        const st = { ...base }; st[anim.k] = seg(T, anim.a, anim.b); setG(r, st);
        const o = Math.sin(t * .4) * .5;
        c.look([o, 1.5, 5.2 - t * .06], [0, .65, 0]);
        c.show(t1, seg(t, 0, .3));
        p1.style.display = sub ? '' : 'none';
        if (sub) { c.show(p1, seg(T, tSub, tSub + .3)); p1.style.left = '540px'; p1.style.top = '1250px'; }
      } };
    } })),
    // 6. RESULT: before / after
    { start: 20.36, end: 24.08, build(c) {
      const A = roomG(), B = roomG(); A.scale.setScalar(.52); B.scale.setScalar(.52);
      A.position.set(-.66, 0, 0); B.position.set(.66, 0, 0); c.root.add(A, B); setG(A, {});
      const t1 = c.el('BITTA DEVOR —<br><span style="color:#FFC531">BUTUN XONA BOSHQACHA</span>', 'title', 'top:200px;font-size:84px;line-height:1.08');
      const l1 = c.el('OLDIN', 'lab pill red', 'font-size:62px'), l2 = c.el('KEYIN', 'lab pill green', 'font-size:62px');
      return { update(t, d, T) {
        setG(B, ALL);
        c.look([0, 1.6, 5.2 - t * .1], [0, .35, 0]);
        c.show(t1, seg(T, 21.44, 21.74));
        c.show(l1, seg(t, .1, .4)); c.place(l1, V(-.66, .05, .5), 40);
        c.show(l2, seg(t, .3, .6)); c.place(l2, V(.66, .05, .5), 40);
      } };
    } },
    // 7. BRAND: products
    { start: 24.08, end: 31.52, build(c) {
      const reyka = new THREE.Group(); for (let i = 0; i < 6; i++) { const r = box(.06, 1.0, .04, 0xb5824d, { roughness: .6 }); r.position.set((i - 2.5) * .075, .5, 0); reyka.add(r); }
      const dek = new THREE.Group(); for (let i = 0; i < 4; i++) { const p = box(.6, .05, .12, 0xf6f1e4, { roughness: .4 }); p.position.set(0, .025 + i * .055, 0); dek.add(p); }
      const ch = chandelier(.0); ch.scale.setScalar(1.2); ch.userData.bulbs.forEach(b => b.material.emissiveIntensity = 1.2);
      const can = paintCan(0xF28C28); can.scale.setScalar(.75);
      const rl = roll('OBOY');
      const items = [[reyka, V(-.62, 0, -.45), 24.1, 'REYKA'], [dek, V(-.12, 0, .35), 24.8, 'DEKOR PLAST'], [ch, V(0, 1.05, -.3), 25.85, 'LYUSTRA'], [can, V(.42, 0, .3), 26.65, 'KRASKA'], [rl, V(.72, 0, -.15), 27.3, 'OBOY']];
      const labs = items.map(([m, p, a, n]) => { c.root.add(m); return c.el(n, 'lab pill', 'font-size:46px'); });
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">HAMMASI BITTA JOYDA</span>', 'brandbar', 'top:200px');
      const pin = c.el('📍 SHAHRIXON', 'lab pill green', 'font-size:72px');
      return { update(t, d, T) {
        c.look([Math.sin(t * .12) * .4, 1.5, 3.6], [.05, .55, 0]);
        items.forEach(([m, p, a], i) => { const q = backOut(seg(T, a, a + .4)); m.position.copy(p); S(m, q * (m === can ? .75 : m === ch ? 1.2 : m === reyka ? .75 : 1)); m.visible = q > 0; m.rotation.y = t * .3;
          c.show(labs[i], seg(T, a + .15, a + .45)); c.place(labs[i], p.clone().add(V(0, i === 2 ? .3 : i === 0 ? 1.1 : .6, 0)), 0); });
        brand.style.opacity = seg(T, 29.5, 29.8); brand.style.transform = `scale(${lerp(.8, 1, backOut(seg(T, 29.5, 29.9)))})`;
        c.show(pin, seg(T, 30.5, 30.8)); pin.style.left = '540px'; pin.style.top = '420px';
      } };
    } },
    // 8. CTA
    { start: 31.52, end: 36.2, build(c) {
      const r = roomG(); c.root.add(r); setG(r, ALL);
      const card = c.el(`<div style="font-size:70px;font-weight:700;line-height:1.1">QAYSI <span style="color:#FFC531">YAXSHI?</span></div>
        <div style="margin-top:22px;display:flex;gap:22px;justify-content:center;font-size:54px;font-weight:700">
          <span style="background:#E2412F;border-radius:16px;padding:6px 26px">OLDIN</span><span style="background:#22A35A;border-radius:16px;padding:6px 26px">KEYIN</span></div>
        <div style="font-size:46px;font-weight:500;margin-top:20px">Izohda yozing 👇</div>`, 'card', 'top:180px');
      const sub = c.el("🔔 OBUNA BO'LING", 'lab pill', 'font-size:72px');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">@STROYGRANDUZ</span>', 'brandbar', 'top:1290px');
      return { update(t, d, T) {
        const o = .6 + t * .08;
        c.look([Math.sin(o) * 5.0, 1.6, Math.cos(o) * 5.0], [0, .55, 0]);
        card.style.opacity = seg(T, 31.55, 31.85); card.style.transform = `translateY(${(1 - easeOut(seg(T, 31.55, 31.95))) * -60}px)`;
        c.show(sub, seg(T, 34.9, 35.15)); sub.style.left = '540px'; sub.style.top = '1180px';
        brand.style.opacity = seg(T, 35.4, 35.7);
      } };
    } },
  ],
  hideCaption: t => t > 35.95,
};
