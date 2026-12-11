import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut, canvasTex } from './engine.js';
import { box, cyl } from './shapes.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));
const GOLD = { color: 0xd4a853, metalness: .9, roughness: .25 };

export function paintCan(col = 0x2f8f83) {
  const tex = canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#f4f6fa'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1f2f5c'; g.fillRect(0, 30, w, 34); g.fillRect(0, h - 64, w, 34);
    g.font = 'bold 110px Osw'; g.textBaseline = 'middle';
    for (let i = 0; i < 3; i++) g.fillText('KRASKA', 40 + i * 340, h / 2 + 4);
  });
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(.3, .3, .42, 48, 1, true), new THREE.MeshStandardMaterial({ map: tex, roughness: .4, metalness: .2, side: THREE.DoubleSide }));
  body.castShadow = true; g.add(body);
  const rim = cyl(.305, .305, .03, 0xc8ccd2, { metalness: .9, roughness: .25 }); rim.position.y = .21; g.add(rim);
  const paint = cyl(.29, .29, .01, col, { roughness: .2 }); paint.position.y = .205; g.add(paint);
  const bottom = cyl(.3, .3, .01, 0xc8ccd2, { metalness: .9 }); bottom.position.y = -.205; g.add(bottom);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(.3, .008, 8, 48, Math.PI), new THREE.MeshStandardMaterial({ color: 0xc8ccd2, metalness: .9, roughness: .3 }));
  handle.position.y = .21; g.add(handle);
  g.position.y = .21; const w = new THREE.Group(); w.add(g); return w;
}
export function wpTexture(base = '#efe3c8', dot = '#c9a46a', rx = 3, ry = 2) {
  const t = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h); g.fillStyle = dot;
    for (let y = 0; y < 8; y++) for (let x = 0; x < 6; x++) { g.save(); g.translate(20 + x * 44 + (y % 2) * 22, 16 + y * 32); g.rotate(.8); g.fillRect(-6, -6, 12, 12); g.restore(); }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); return t;
}
export function roll(batchText = 'PARTIYA 0425') {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.CylinderGeometry(.075, .075, .55, 32), new THREE.MeshStandardMaterial({ map: wpTexture('#efe3c8', '#c9a46a', 1, 2), roughness: .8 }));
  m.castShadow = true; m.position.y = .275; g.add(m);
  const lt = canvasTex(256, 64, (c, w, h) => { c.fillStyle = '#F28C28'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = 'bold 34px Osw'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(batchText, w / 2, h / 2 + 2); });
  const band = new THREE.Mesh(new THREE.CylinderGeometry(.077, .077, .1, 32, 1, true), new THREE.MeshStandardMaterial({ map: lt, roughness: .6 }));
  band.position.y = .3; g.add(band);
  return g;
}
export function chandelier(cord = .5) {
  const g = new THREE.Group();
  const c = cyl(.008, .008, cord, 0x222222); c.position.y = cord / 2; g.add(c);
  const hub = new THREE.Mesh(new THREE.SphereGeometry(.06, 24, 24), new THREE.MeshStandardMaterial(GOLD)); g.add(hub);
  const bulbs = [];
  for (let i = 0; i < 5; i++) {
    const a = i / 5 * Math.PI * 2;
    const arm = cyl(.01, .01, .26, 0xd4a853, GOLD, 8); arm.rotation.z = Math.PI / 2; arm.position.set(Math.cos(a) * .13, 0, Math.sin(a) * .13); arm.rotation.y = -a; g.add(arm);
    const shade = new THREE.Mesh(new THREE.CylinderGeometry(.045, .075, .1, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0xfff6e6, roughness: .6, side: THREE.DoubleSide, emissive: 0xffd79a, emissiveIntensity: 0 }));
    shade.position.set(Math.cos(a) * .26, .05, Math.sin(a) * .26); g.add(shade); bulbs.push(shade);
  }
  g.userData.bulbs = bulbs; return g;
}
export function flushLamp() {
  const g = new THREE.Group();
  const d = new THREE.Mesh(new THREE.CylinderGeometry(.32, .28, .07, 48), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .4, emissive: 0xfff1d6, emissiveIntensity: 0 }));
  g.add(d);
  const r = new THREE.Mesh(new THREE.TorusGeometry(.3, .015, 8, 48), new THREE.MeshStandardMaterial(GOLD)); r.rotation.x = Math.PI / 2; r.position.y = -.02; g.add(r);
  g.userData.disc = d; return g;
}
export function numCube(n) {
  const tex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#F28C28'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = 'bold 190px Osw'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(n), w / 2, h / 2 + 10); });
  const m = new THREE.Mesh(new THREE.BoxGeometry(.5, .5, .5), new THREE.MeshStandardMaterial({ map: tex, roughness: .5 }));
  m.castShadow = true; return m;
}
export function pin() {
  const g = new THREE.Group();
  const s = new THREE.Mesh(new THREE.SphereGeometry(.18, 32, 32), new THREE.MeshStandardMaterial({ color: 0xF28C28, roughness: .35 })); s.position.y = .55; s.castShadow = true; g.add(s);
  const c = new THREE.Mesh(new THREE.ConeGeometry(.16, .4, 32), new THREE.MeshStandardMaterial({ color: 0xF28C28, roughness: .35 })); c.rotation.x = Math.PI; c.position.y = .3; g.add(c);
  return g;
}
// cutaway room: floor + back wall + left wall; returns parts
function room({ w = 1.8, d = 1.5, h = 1.3 } = {}) {
  const g = new THREE.Group();
  const floor = box(w, .04, d, 0xb98a5e, { roughness: .7 }); floor.position.y = .02; g.add(floor);
  const back = box(w, h, .04, 0x9a9a96, { roughness: .95 }); back.position.set(0, h / 2 + .04, -d / 2); g.add(back);
  const left = box(.04, h, d, 0x8f8f8b, { roughness: .95 }); left.position.set(-w / 2, h / 2 + .04, 0); g.add(left);
  // paint layer on left wall (sweeps front->back)
  const paint = new THREE.Mesh(new THREE.PlaneGeometry(d - .04, h - .02), new THREE.MeshStandardMaterial({ color: 0x2f8f83, roughness: .6 }));
  paint.geometry.translate((d - .04) / 2, 0, 0); paint.rotation.y = Math.PI / 2; paint.position.set(-w / 2 + .025, h / 2 + .04, d / 2 - .02); g.add(paint);
  // wallpaper on back wall (sweeps left->right)
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(w - .06, h - .02), new THREE.MeshStandardMaterial({ map: wpTexture('#f1e4c9', '#c9a46a', 4, 3), roughness: .8 }));
  paper.geometry.translate((w - .06) / 2, 0, 0); paper.position.set(-w / 2 + .03, h / 2 + .04, -d / 2 + .025); g.add(paper);
  // sofa
  const sofa = new THREE.Group(); const s1 = box(.8, .18, .32, 0x34465f); s1.position.y = .13; sofa.add(s1); const s2 = box(.8, .3, .08, 0x34465f); s2.position.set(0, .3, -.13); sofa.add(s2);
  sofa.position.set(.15, 0, -.45); g.add(sofa);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.04, 16, 16), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff3c4, emissiveIntensity: .4 }));
  const cord = cyl(.006, .006, .35, 0x222222); cord.position.y = h + .04 - .175; bulb.position.y = h + .04 - .37; g.add(cord, bulb);
  const ch = chandelier(.3); ch.position.set(0, h + .04 - .32, 0); g.add(ch);
  const light = new THREE.PointLight(0xffd8a0, 0, 4, 1.5); light.position.set(0, h - .4, 0); g.add(light);
  Object.assign(g.userData, { paint, paper, bulb, cord, ch, light, h });
  return g;
}
function setRoom(r, p, q, l) {
  const u = r.userData;
  u.paint.scale.x = Math.max(.001, p); u.paint.visible = p > 0;
  u.paper.scale.x = Math.max(.001, q); u.paper.visible = q > 0;
  u.ch.visible = l > 0; u.ch.position.y = u.h + .04 - .32 + (1 - easeOut(l)) * 1.2;
  u.ch.userData.bulbs.forEach(b => b.material.emissiveIntensity = 1.2 * l);
  u.bulb.visible = u.cord.visible = l <= 0;
  u.light.intensity = 2.2 * l;
}

export default {
  duration: 42.2,
  words: 'c',
  keywords: ['kraska', 'oboy', 'lyustra', 'xato', 'qatlam', 'ikki', 'baravar', 'partiya', 'rang', 'farqi', 'shift', 'yopishgan', 'balandroq', 'stroy', 'grand', 'shahrixon', 'andijon', 'direkt', 'bepul', 'saqlab'],
  merge: [[['bir', 'litr'], '1 LITR'], [["o'n", 'kvadrat', 'metrni'], '10 M²']],
  scenes: [
    // 1. HOOK: old room -> new room
    { start: 0, end: 7.4, build(c) {
      const r = room(); c.root.add(r);
      const t1 = c.el("KATTA TA'MIR<br>SHART EMAS", 'title', 'top:200px;font-size:120px;line-height:1.05');
      const t2 = c.el('3 TA NARSA YETADI', 'title', 'top:230px;font-size:110px;color:#FFC531');
      const p1 = c.el('KRASKA', 'lab pill', 'font-size:58px');
      const p2 = c.el('OBOY', 'lab pill', 'font-size:58px');
      const p3 = c.el('LYUSTRA', 'lab pill', 'font-size:58px');
      const old = c.el('OLDIN', 'lab pill dark', 'font-size:50px');
      return { update(t) {
        c.look([lerp(1.7, 2.2, easeIO(seg(t, 0, 7.4))), 2.1, lerp(4.3, 4.9, seg(t, 0, 7.4))], [-.05, .55, 0]);
        setRoom(r, easeIO(seg(t, 4.88, 5.7)), easeIO(seg(t, 5.72, 6.5)), seg(t, 6.48, 7.1));
        c.show(t1, seg(t, .05, .35)); t1.style.opacity = clamp(seg(t, .05, .35) - seg(t, 3.5, 3.7));
        c.show(t2, seg(t, 3.72, 4.0));
        c.show(old, seg(t, .3, .6) - seg(t, 4.6, 4.8)); c.place(old, V(.15, .75, -.45));
        c.show(p1, seg(t, 4.88, 5.1)); c.place(p1, V(-.9, .7, .3), 0, 90);
        c.show(p2, seg(t, 5.72, 5.95)); c.place(p2, V(.35, 1.0, -.75));
        c.show(p3, seg(t, 6.48, 6.7)); c.place(p3, V(0, 1.4, 0), 70, 220);
      } };
    } },
    // 2. ONE MISTAKE EACH
    { start: 7.4, end: 10.56, build(c) {
      const can = paintCan(); can.position.set(-.62, 0, 0); c.root.add(can);
      const rl = roll(); rl.position.set(0, 0, 0); c.root.add(rl);
      const ch = chandelier(0); ch.position.set(.62, .2, 0); c.root.add(ch);
      const t1 = c.el('HAR BIRIDA<br><span style="color:#FFC531">1 TA XATO</span>', 'title', 'top:220px;font-size:120px;line-height:1.05');
      const xs = [-.75, 0, .75].map(x => c.el('✕', 'lab pill red', 'font-size:70px;padding:4px 30px'));
      return { update(t, d, T) {
        c.look([0, 1.6, 4.6], [0, .35, 0]);
        [can, rl, ch].forEach((m, i) => { S(m, backOut(seg(T, 7.45 + i * .15, 7.8 + i * .15))); m.rotation.y = T * .5 + i; });
        c.show(t1, seg(T, 7.42, 7.7));
        xs.forEach((x, i) => { c.show(x, seg(T, 9.4 + i * .1, 9.6 + i * .1)); c.place(x, V([-.62, 0, .62][i], .85, 0)); });
      } };
    } },
    // 3. KRASKA: 1 L = 10 m2, two coats = x2
    { start: 10.56, end: 17.76, build(c) {
      const wall = box(1.5, 1.2, .05, 0xf3efe6, { roughness: .9 }); wall.position.set(-.2, .6, -.2); c.root.add(wall);
      const mk = (col, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.1), new THREE.MeshStandardMaterial({ color: col, roughness: .5 })); m.geometry.translate(.7, 0, 0); m.position.set(-.9, .6, z); c.root.add(m); return m; };
      const coat1 = mk(0x6fc2b6, -.17), coat2 = mk(0x2f8f83, -.165);
      const can = paintCan(); can.position.set(.35, 0, .6); c.root.add(can);
      const can2 = paintCan(); can2.position.set(.95, 0, .45); c.root.add(can2);
      const n = numCube(1); c.root.add(n);
      const p1 = c.el('1 L ≈ 10 M²', 'lab pill', 'font-size:96px');
      const p2 = c.el('1 QATLAM', 'lab pill dark', 'font-size:50px');
      const p3 = c.el('2 QATLAM = ×2', 'lab pill green', 'font-size:74px');
      return { update(t, d, T) {
        c.look([.6, 1.7, 4.7], [.05, .6, 0]);
        S(can, backOut(seg(T, 10.7, 11.1)));
        const a = easeIO(seg(T, 12.0, 14.4)), b = easeIO(seg(T, 15.3, 17.0));
        coat1.scale.x = Math.max(.001, a); coat1.visible = a > 0;
        coat2.scale.x = Math.max(.001, b); coat2.visible = b > 0;
        can2.visible = T > 16.4; S(can2, backOut(seg(T, 16.48, 16.85)));
        n.position.set(-.6, 1.4, 0); n.rotation.y = Math.sin(T) * .3; S(n, .5 * backOut(seg(T, 10.6, 10.95)));
        c.show(p1, seg(T, 12.68, 12.95)); c.place(p1, V(-.2, 1.55, 0), -40, 120);
        c.show(p2, seg(T, 13.92, 14.15) - seg(T, 15.2, 15.3)); c.place(p2, V(-.2, .6, 0));
        c.show(p3, seg(T, 16.48, 16.75)); c.place(p3, V(-.2, .6, 0));
      } };
    } },
    // 4. OBOY: same batch
    { start: 17.76, end: 23.2, build(c) {
      const wall = box(1.6, 1.25, .05, 0xf3efe6, { roughness: .9 }); wall.position.set(0, .625, -.4); c.root.add(wall);
      const strips = Array.from({ length: 5 }, (_, i) => {
        const odd = i === 3;
        const m = new THREE.Mesh(new THREE.PlaneGeometry(.3, 1.2), new THREE.MeshStandardMaterial({ map: wpTexture(odd ? '#c9a26a' : '#f1e4c9', odd ? '#8a6430' : '#c9a46a', 1, 4), roughness: .8 }));
        m.geometry.translate(0, -.6, 0); m.position.set(-.62 + i * .31, 1.23, -.37); c.root.add(m); return m;
      });
      const rolls = [0, 1, 2, 3].map(i => { const r = roll(i === 3 ? 'PARTIYA 0611' : 'PARTIYA 0425'); r.position.set(-.45 + i * .3, 0, .45); c.root.add(r); return r; });
      const n = numCube(2); c.root.add(n);
      const p1 = c.el('BITTA PARTIYA ✓', 'lab pill green', 'font-size:66px');
      const p2 = c.el('RANG FARQI!', 'lab pill red', 'font-size:70px');
      return { update(t, d, T) {
        c.look([.3, 1.7, 4.9], [0, .6, 0]);
        rolls.forEach((r, i) => { const p = seg(T, 17.9 + i * .12, 18.2 + i * .12); r.visible = p > 0; r.position.y = (1 - easeOut(p)) * 1.2; });
        strips.forEach((s, i) => { const p = easeOut(seg(T, 20.6 + i * .12, 21.0 + i * .12)); s.visible = p > 0; s.scale.y = Math.max(.001, p); });
        const pulse = T > 21.8 ? .5 + .5 * Math.sin((T - 21.8) * 8) : 0;
        strips[3].material.emissive = new THREE.Color(0xff3b2f); strips[3].material.emissiveIntensity = .25 * pulse;
        rolls[3].children[0].material.emissive = new THREE.Color(0xff3b2f); rolls[3].children[0].material.emissiveIntensity = T > 21.8 ? .2 * pulse : 0;
        n.position.set(-.75, 1.55, -.2); n.rotation.y = Math.sin(T) * .3; S(n, .5 * backOut(seg(T, 17.8, 18.15)));
        c.show(p1, seg(T, 19.6, 19.85) - seg(T, 20.9, 21.1)); c.place(p1, V(0, .9, .45));
        c.show(p2, seg(T, 21.8, 22.05)); c.place(p2, V(.31, 1.45, -.37));
      } };
    } },
    // 5. LYUSTRA: low ceiling -> flush mount
    { start: 23.2, end: 29.68, build(c) {
      const r = room({ w: 1.8, d: 1.5, h: 1.0 }); c.root.add(r); setRoom(r, 1, 1, 0);
      r.userData.bulb.visible = r.userData.cord.visible = false; r.userData.ch.visible = false;
      const ceil = box(1.8, .04, 1.5, 0xf4f1ea, { roughness: .9 }); c.root.add(ceil);
      const pend = chandelier(.45); c.root.add(pend);
      const flush = flushLamp(); c.root.add(flush);
      const light = new THREE.PointLight(0xffd8a0, 2, 4, 1.5); c.root.add(light);
      const n = numCube(3); c.root.add(n);
      const p0 = c.el('PAST SHIFT', 'lab pill dark', 'font-size:50px');
      const p1 = c.el('OSMA ✕', 'lab pill red', 'font-size:66px');
      const p2 = c.el('SHIFTGA YOPISHGAN ✓', 'lab pill green', 'font-size:60px');
      const p3 = c.el("XONA BALANDROQ KO'RINADI", 'lab pill', 'font-size:52px');
      return { update(t, d, T) {
        c.look([1.5, .75, 3.6], [-.05, .6, 0]);
        const up = easeIO(seg(T, 27.9, 28.6)) * .15;
        const H = 1.04 + up;
        ceil.position.set(0, H + .02, 0);
        r.userData.paint.scale.y = r.userData.paper.scale.y = 1 + up / 1.0;
        r.children[1].scale.y = r.children[2].scale.y = 1 + up;
        const sw = seg(T, 26.24, 26.7);
        pend.visible = sw < 1; pend.position.set(0, H - .45 + easeIO(sw) * .6, 0);
        pend.userData.bulbs.forEach(b => b.material.emissiveIntensity = 1.2 * (1 - sw));
        flush.visible = sw > 0; flush.position.set(0, H - .035 - (1 - easeOut(sw)) * .3, 0);
        flush.userData.disc.material.emissiveIntensity = 1.1 * sw;
        light.position.set(0, H - .3, 0);
        n.position.set(-.3, .35, .7); n.rotation.y = Math.sin(T) * .3; S(n, .45 * backOut(seg(T, 23.25, 23.6)));
        c.show(p0, seg(T, 24.16, 24.4) - seg(T, 25.2, 25.3)); c.place(p0, V(.6, H, .5), -40);
        c.show(p1, seg(T, 25.28, 25.5) - seg(T, 26.2, 26.3)); c.place(p1, V(0, H - .55, .2), 120);
        c.show(p2, seg(T, 26.5, 26.75)); c.place(p2, V(0, H - .55, .2), 120);
        c.show(p3, seg(T, 28.24, 28.5)); c.place(p3, V(0, .1, .6), -60);
      } };
    } },
    // 6. BRAND
    { start: 29.68, end: 34.96, build(c) {
      const can1 = paintCan(); can1.position.set(-.7, 0, .1); c.root.add(can1);
      const can2 = paintCan(0xd9774a); can2.position.set(-.35, 0, -.45); c.root.add(can2);
      const rolls = new THREE.Group(); for (let i = 0; i < 3; i++) { const r = roll(); r.position.x = i * .17; rolls.add(r); } rolls.position.set(.05, 0, .35); c.root.add(rolls);
      const ch = chandelier(0); ch.position.set(.65, .55, -.2); c.root.add(ch);
      const stand = cyl(.02, .02, .45, 0xd4a853, GOLD, 8); stand.position.set(.65, .26, -.2); c.root.add(stand);
      const fl = flushLamp(); fl.position.set(.35, .04, -.65); c.root.add(fl);
      ch.userData.bulbs.forEach(b => b.material.emissiveIntensity = 1); fl.userData.disc.material.emissiveIntensity = .6;
      const p = pin(); c.root.add(p);
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">KRASKA · OBOY · LYUSTRA</span>', 'brandbar', 'top:200px');
      const ps = ['KRASKA', 'OBOY', 'LYUSTRA'].map(x => c.el(x, 'lab pill', 'font-size:56px'));
      const loc = c.el('📍 SHAHRIXON', 'lab pill dark', 'font-size:64px');
      return { update(t, d, T) {
        const o = .3 + t * .1;
        c.look([Math.sin(o) * 3.6, 2.2, Math.cos(o) * 3.6], [0, .35, 0]);
        S(can1, backOut(seg(T, 29.68, 30.0))); S(can2, backOut(seg(T, 29.8, 30.1)));
        S(rolls, backOut(seg(T, 30.32, 30.65)));
        S(ch, backOut(seg(T, 30.88, 31.2))); S(stand, seg(T, 30.88, 31.0)); S(fl, backOut(seg(T, 31.0, 31.3)));
        [V(-.6, .75, .1), V(.15, .85, .35), V(.65, 1.0, -.2)].forEach((v, i) => { c.show(ps[i], seg(T, [29.68, 30.32, 30.88][i], [29.9, 30.55, 31.1][i]) - seg(T, 32.0, 32.1)); c.place(ps[i], v); });
        brand.style.opacity = seg(T, 32.08, 32.4); brand.style.transform = `scale(${lerp(.7, 1, backOut(seg(T, 32.08, 32.5)))})`;
        const pp = seg(T, 33.04, 33.5); p.visible = pp > 0; p.position.set(-.1, .1 + (1 - easeOut(pp)) * 2, 1.2); p.scale.setScalar(.7); p.rotation.y = T * 2;
        c.show(loc, seg(T, 33.04, 33.3)); loc.style.left = '540px'; loc.style.top = '1330px';
      } };
    } },
    // 7. CTA
    { start: 34.96, end: 42.2, build(c) {
      const r = room(); c.root.add(r); setRoom(r, 1, 1, 1);
      const card = c.el(`<div style="font-size:66px;font-weight:700;line-height:1.1">XONA O'LCHAMINI<br><span style="color:#FFC531">DIRECT'GA</span> YUBORING</div>
        <div style="font-size:44px;font-weight:500;margin-top:18px">Qancha kerakligini <b style="color:#7CF0A6">BEPUL</b> hisoblab beramiz</div>`, 'card', 'top:200px');
      const save = c.el("🔖 SAQLAB QO'YING", 'lab pill', 'font-size:72px');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">@STROYGRANDUZ</span>', 'brandbar', 'top:1290px');
      return { update(t, d, T) {
        const o = .6 + t * .08;
        c.look([Math.sin(o) * 3.6, 1.6, Math.cos(o) * 3.6], [-.1, .45, 0]);
        card.style.opacity = seg(T, 35.0, 35.3); card.style.transform = `translateY(${(1 - easeOut(seg(T, 35.0, 35.4))) * -60}px)`;
        c.show(save, seg(T, 39.44, 39.7)); save.style.left = '540px'; save.style.top = '1180px';
        brand.style.opacity = seg(T, 40.8, 41.1);
      } };
    } },
  ],
  hideCaption: t => t > 40.9,
};
