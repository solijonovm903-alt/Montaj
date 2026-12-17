import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut } from './engine.js';
import { box, cyl } from './shapes.js';
import { home, setRoof } from './video_h.js';
import { rain, drop } from './video_e.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));
const NEW = { strip: 1, lay: 1, scr: 1, rid: 1 };
const K = .62;
const look = (c, p, t) => { c.root.scale.setScalar(K); c.look(p.map((x, i) => (t[i] + (x - t[i]) * 1.45) * K), t.map(x => x * K)); };
const BRAND = '<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>';
const SOFT = 'font-weight:500;text-transform:none;letter-spacing:1px';

function glowWindows(h, k) {
  if (!h.userData.win) { h.userData.win = []; h.traverse(o => { if (o.isMesh && o.material.color && o.material.color.getHex() === 0x9fd3ff) { o.material = o.material.clone(); h.userData.win.push(o); } }); }
  h.userData.win.forEach(w => { w.material.color.setHex(0xffd28a); w.material.emissive = new THREE.Color(0xffb347); w.material.emissiveIntensity = k; });
}
// interior cutaway room with bucket
function interior() {
  const g = new THREE.Group();
  const floor = box(2.2, .04, 1.6, 0x9c7552, { roughness: .8 }); floor.position.y = .02; g.add(floor);
  const back = box(2.2, 1.4, .04, 0xe9dcc4, { roughness: .95 }); back.position.set(0, .72, -.8); g.add(back);
  const left = box(.04, 1.4, 1.6, 0xe3d4ba, { roughness: .95 }); left.position.set(-1.1, .72, 0); g.add(left);
  const ceil = box(2.2, .04, 1.6, 0xefe6d6, { roughness: .95 }); ceil.position.set(0, 1.42, 0); g.add(ceil);
  const stain = new THREE.Mesh(new THREE.CircleGeometry(.22, 32), new THREE.MeshStandardMaterial({ color: 0x8a6a45, transparent: true, opacity: .55, roughness: 1 }));
  stain.rotation.x = Math.PI / 2; stain.position.set(.2, 1.395, .1); g.add(stain);
  const rug = box(1.0, .01, .6, 0x8b2e2e, { roughness: 1 }); rug.position.set(-.3, .045, .2); g.add(rug);
  const chair = new THREE.Group(); const cs = box(.3, .05, .3, 0x6b4426); cs.position.y = .25; chair.add(cs); const cb = box(.3, .35, .04, 0x6b4426); cb.position.set(0, .45, -.13); chair.add(cb);
  for (const x of [-.12, .12]) for (const z of [-.12, .12]) { const l = box(.03, .25, .03, 0x6b4426); l.position.set(x, .125, z); chair.add(l); }
  chair.position.set(-.7, 0, -.3); g.add(chair);
  const bucket = new THREE.Group();
  const bb = new THREE.Mesh(new THREE.CylinderGeometry(.16, .12, .26, 32, 1, true), new THREE.MeshStandardMaterial({ color: 0x8fa3b5, metalness: .7, roughness: .35, side: THREE.DoubleSide })); bb.position.y = .13; bucket.add(bb);
  const bot = cyl(.12, .12, .01, 0x8fa3b5, { metalness: .7 }); bot.position.y = .005; bucket.add(bot);
  const water = cyl(.15, .15, .01, 0x5fa8e0, { roughness: .05, transparent: true, opacity: .85 }); bucket.add(water);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(.16, .006, 6, 32, Math.PI), new THREE.MeshStandardMaterial({ color: 0x666666, metalness: .8 })); handle.position.y = .26; bucket.add(handle);
  bucket.position.set(.2, .04, .1); g.add(bucket);
  const lamp = new THREE.PointLight(0xffc98a, 1.2, 4, 1.5); lamp.position.set(-.6, 1.1, .3); g.add(lamp);
  const drops = [0, 1, 2].map(() => { const d = drop(); g.add(d); return d; });
  g.userData = { stain, bucket, water, drops };
  return g;
}
function setInterior(g, t, { leak = true, level = 0, stain = 1, bucketX = .2 }) {
  const u = g.userData;
  u.stain.material.opacity = .55 * stain;
  u.bucket.position.x = bucketX;
  u.water.position.y = .01 + .2 * level; u.water.visible = level > 0.01;
  u.drops.forEach((d, i) => { const k = ((t * .8 + i * .33) % 1); d.position.set(.2, lerp(1.38, .06 + .2 * level, k * k), .1); d.visible = leak; });
}

export default {
  duration: 34.0,
  bg: '#141a2e',
  words: 'k',
  keywords: ['otamning', "o'ttiz", 'yomg', 'suv', 'onam', 'chelak', 'shikoyat', 'yangilatib', 'kerak', "bo'lmadi", 'ota-onangizning', 'aytmaydi', 'stroy', 'grand', 'tunukafon', 'ustalari', 'butun', "o'zbekiston", 'yuboring'],
  scenes: [
    // 1. father's house at dusk
    { start: 0, end: 4.32, build(c) {
      const h = home(); c.root.add(h); setRoof(h, {}); glowWindows(h, .9);
      const pov = c.el('POV', 'title', 'top:190px;font-size:54px;color:#FFC531;letter-spacing:8px');
      const t1 = c.el('OTAMNING UYI', 'title', 'top:260px;font-size:110px');
      const t2 = c.el('30 yil bizni yomg\'irdan asradi', 'title', `top:400px;font-size:58px;${SOFT}`);
      return { update(t) {
        look(c, [lerp(-1.2, 0, easeIO(seg(t, 0, 4.3))), 2.6, lerp(7.4, 6.6, seg(t, 0, 4.3))], [0, 1.0, 0]);
        c.show(pov, seg(t, .05, .4)); c.show(t1, seg(t, .2, .6)); c.show(t2, seg(t, 1.6, 2.0));
      } };
    } },
    // 2. spring rain leaks
    { start: 4.32, end: 7.92, build(c) {
      const h = home(); c.root.add(h); setRoof(h, {}); glowWindows(h, .7);
      const R = rain(600, [5, 4], 5, 3.4); c.root.add(R);
      const t1 = c.el('Har bahor...', 'title', `top:220px;font-size:80px;${SOFT}`);
      return { update(t) {
        look(c, [1.4, 2.4, 7.0 - t * .2], [0, 1.0, 0]);
        R.userData.update(t, (x, z) => (Math.abs(x) < 1.35 && Math.abs(z) < 1.05) ? 1.8 - Math.abs(z) * .7 : 0);
        c.show(t1, seg(t, .1, .5));
      } };
    } },
    // 3. mother's bucket
    { start: 7.92, end: 12.72, build(c) {
      const r = interior(); c.root.add(r);
      const t1 = c.el('Onam jimgina chelak qo\'yardi', 'title', `top:220px;font-size:66px;${SOFT}`);
      return { update(t) {
        setInterior(r, t, { leak: true, level: lerp(.2, .65, seg(t, 0, 4.8)) });
        c.look([lerp(1.6, 1.0, easeIO(seg(t, 0, 4.8))), 1.7, lerp(4.8, 4.2, seg(t, 0, 4.8))], [0, .6, 0]);
        c.show(t1, seg(t, .1, .5));
      } };
    } },
    // 4. this year: new roof
    { start: 12.72, end: 14.92, build(c) {
      const h = home(); c.root.add(h); glowWindows(h, .7);
      const t1 = c.el('Bu yil...', 'title', `top:220px;font-size:80px;${SOFT}`);
      return { update(t) {
        const k = seg(t, .2, 2.0);
        setRoof(h, { strip: clamp(k * 3), lay: clamp(k * 2 - .3), scr: clamp(k * 2.5 - 1.2), rid: clamp(k * 4 - 3) });
        look(c, [-1.6 + t * .6, 2.9, 7.0], [0, 1.0, 0]);
        c.show(t1, seg(t, .05, .4));
      } };
    } },
    // 5a. first rain on new roof
    { start: 14.92, end: 17.2, build(c) {
      const h = home(); c.root.add(h); setRoof(h, NEW); glowWindows(h, .9);
      const R = rain(600, [5, 4], 5, 3.4); c.root.add(R);
      const t1 = c.el('Birinchi yomg\'ir', 'title', `top:220px;font-size:80px;${SOFT}`);
      return { update(t) {
        look(c, [-1.0, 2.4, 6.8], [0, 1.0, 0]);
        R.userData.update(t + 3, (x, z) => (Math.abs(x) < 1.35 && Math.abs(z) < 1.05) ? 1.8 - Math.abs(z) * .7 : 0);
        c.show(t1, seg(t, .05, .4));
      } };
    } },
    // 5b. bucket brought out - not needed
    { start: 17.2, end: 21.4, build(c) {
      const r = interior(); c.root.add(r);
      const p1 = c.el("...KERAK BO'LMADI", 'title', 'top:240px;font-size:96px;color:#7CF0A6');
      return { update(t, d, T) {
        setInterior(r, t, { leak: false, level: 0, stain: 0, bucketX: lerp(1.4, .2, easeOut(seg(T, 17.3, 18.2))) });
        c.look([1.2, 1.6, 4.5 - t * .08], [0, .6, 0]);
        c.show(p1, seg(T, 20.0, 20.4));
      } };
    } },
    // 6. message
    { start: 21.4, end: 24.88, build(c) {
      const h = home(); c.root.add(h); setRoof(h, NEW); glowWindows(h, 1.1);
      const t1 = c.el('Ota-onangizning<br>tomiga bir qarang.', 'title', `top:220px;font-size:84px;line-height:1.15;${SOFT}`);
      const t2 = c.el('ULAR AYTMAYDI.', 'title', 'top:470px;font-size:96px;color:#FFC531');
      return { update(t, d, T) {
        look(c, [lerp(1.2, .4, seg(t, 0, 3.5)), 2.3, lerp(7.2, 6.4, seg(t, 0, 3.5))], [0, 1.0, 0]);
        c.show(t1, seg(T, 21.45, 21.9)); c.show(t2, seg(T, 23.6, 23.9));
      } };
    } },
    // 7. brand
    { start: 24.88, end: 29.9, build(c) {
      const h = home(); c.root.add(h); setRoof(h, NEW); glowWindows(h, 1.1);
      const brand = c.el(BRAND, 'brandbar', 'top:200px');
      const p1 = c.el("🔧 USTALAR O'RNATIB BERADI", 'lab pill', 'font-size:58px');
      const p2 = c.el("🇺🇿 BUTUN O'ZBEKISTON BO'YLAB", 'lab pill dark', 'font-size:54px');
      return { update(t, d, T) {
        const o = .2 + t * .1; look(c, [Math.sin(o) * 7.6, 3.0, Math.cos(o) * 7.6], [0, .9, 0]);
        brand.style.opacity = seg(T, 24.9, 25.2); brand.style.transform = `scale(${lerp(.8, 1, backOut(seg(T, 24.9, 25.3)))})`;
        c.show(p1, seg(T, 26.1, 26.4)); p1.style.left = '540px'; p1.style.top = '520px';
        c.show(p2, seg(T, 27.5, 27.8)); p2.style.left = '540px'; p2.style.top = '640px';
      } };
    } },
    // 8. share
    { start: 29.9, end: 34.0, build(c) {
      const h = home(); c.root.add(h); setRoof(h, NEW); glowWindows(h, 1.1);
      const card = c.el(`<div style="font-size:120px;line-height:1">➤</div>
        <div style="font-size:58px;font-weight:700;line-height:1.15;margin-top:12px">OTA-ONASINI<br><span style="color:#FFC531">YAXSHI KO'RADIGAN</span><br>ODAMGA YUBORING</div>`, 'card', 'top:180px');
      const brand = c.el(BRAND, 'brandbar', 'top:1290px');
      return { update(t, d, T) {
        look(c, [0, 2.6, 7.4], [0, .8, 0]); h.rotation.y = -.3 + t * .1;
        card.style.opacity = seg(T, 29.95, 30.25); card.style.transform = `translateY(${(1 - easeOut(seg(T, 29.95, 30.35))) * -60}px)`;
        brand.style.opacity = seg(T, 32.6, 32.9);
      } };
    } },
  ],
  hideCaption: t => t > 33.3,
};
