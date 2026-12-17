import { THREE, seg, clamp, lerp, easeOut, easeIO, backOut, canvasTex } from './engine.js';
import { box, cyl } from './shapes.js';

let _sd = 9; const rnd = () => (_sd = (_sd * 16807) % 2147483647) / 2147483647;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const S = (m, x) => m.scale.setScalar(Math.max(.001, x));
const KINDS = {
  grey: { col: '#c9ccd1', print: '#3f5f9c', code: 'GKL' },
  green: { col: '#7fbf86', print: '#1f3f9c', code: 'GKLV' },
  pink: { col: '#eaa3b4', print: '#1f3f9c', code: 'GKLO' },
};
function board(kind, w = .8, h = 1.4, segs = 1) {
  const K = KINDS[kind];
  const face = canvasTex(256, 448, (g, W, H) => {
    g.fillStyle = K.col; g.fillRect(0, 0, W, H);
    g.globalAlpha = .08; for (let i = 0; i < 400; i++) { g.fillStyle = i % 2 ? '#000' : '#fff'; g.fillRect(rnd() * W, rnd() * H, 2, 2); }
    g.globalAlpha = 1; g.fillStyle = K.print; g.font = 'bold 54px Osw'; g.textAlign = 'center';
    g.fillText(K.code, W / 2, 120); g.font = '500 22px Osw'; g.fillText('12.5 MM', W / 2, 160);
    g.fillRect(30, 200, W - 60, 4); g.fillRect(30, 380, W - 60, 4);
  });
  const side = new THREE.MeshStandardMaterial({ color: 0xf3efe6, roughness: .9 });
  const fm = new THREE.MeshStandardMaterial({ map: face, roughness: .85 });
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, .035, 1, segs, 1), [side, side, side, side, fm, fm]);
  m.castShadow = true; m.receiveShadow = true;
  m.userData.base = m.geometry.attributes.position.array.slice(); m.userData.h = h;
  return m;
}
function bulge(m, a) {
  const p = m.geometry.attributes.position, b = m.userData.base, H = m.userData.h;
  for (let i = 0; i < p.count; i++) p.array[i * 3 + 2] = b[i * 3 + 2] + a * Math.max(0, Math.cos(Math.PI * b[i * 3 + 1] / H)) * (b[i * 3 + 2] > 0 ? 1 : .6);
  p.needsUpdate = true; m.geometry.computeVertexNormals();
}
function dropM() { const m = new THREE.Mesh(new THREE.SphereGeometry(.03, 16, 12), new THREE.MeshStandardMaterial({ color: 0x7cc8ff, roughness: .05, transparent: true, opacity: .9 })); return m; }

export default {
  duration: 33.6,
  words: 'f',
  keywords: ['gipsokarton', 'rang', 'belgi', 'kulrang', 'oddiy', 'quruq', 'yashil', 'namga', 'hammom', 'oshxona', 'pushti', 'qizil', 'olovga', 'pech', 'qozonxona', 'shishib', 'buziladi', 'reyka', 'dekor', 'plast', 'stroy', 'grand', 'shahrixon', 'obuna', 'sir'],
  scenes: [
    // 1. HOOK: three colours
    { start: 0, end: 6.0, build(c) {
      const B = ['grey', 'green', 'pink'].map((k, i) => { const b = board(k); c.root.add(b); return b; });
      const t1 = c.el('GIPSOKARTON<br>NEGA <span style="color:#FFC531">HAR XIL</span><br>RANGDA?', 'title', 'top:190px;font-size:112px;line-height:1.02');
      const p1 = c.el('RANG = BELGI', 'lab pill', 'font-size:84px');
      return { update(t) {
        c.look([0, 1.5, 6.2 - .5 * easeIO(seg(t, 0, 6))], [0, .55, 0]);
        B.forEach((b, i) => {
          const p = backOut(seg(t, .1 + i * .25, .6 + i * .25));
          b.position.set((i - 1) * .92, .72 + (1 - p) * 2.4, 0); b.rotation.y = (i - 1) * -.18 + Math.sin(t * 1.2 + i) * .05;
          b.visible = p > 0;
        });
        c.show(t1, seg(t, .05, .35));
        c.show(p1, seg(t, 4.4, 4.7)); p1.style.left = '540px'; p1.style.top = '1260px';
      } };
    } },
    // 2..4: one board each
    ...[
      ['grey', 6.0, 11.32, 'KULRANG = ODDIY', '🛏 YOTOQXONA · MEHMONXONA', 'QURUQ XONALAR UCHUN', 8.04, 9.9],
      ['green', 11.32, 15.8, 'YASHIL = NAMGA CHIDAMLI', '🛁 HAMMOM · OSHXONA', '', 13.24, 0],
      ['pink', 15.8, 20.6, 'PUSHTI = OLOVGA CHIDAMLI', '🔥 PECH · QOZONXONA YONI', '', 18.66, 0],
    ].map(([k, A, Bn, title, room, extra, tRoom, tExtra]) => ({ start: A, end: Bn, build(c) {
      const b = board(k); c.root.add(b);
      const fx = new THREE.Group(); c.root.add(fx);
      const drops = [], flames = [];
      if (k === 'green') for (let i = 0; i < 14; i++) { const d = dropM(); fx.add(d); drops.push([d, rnd(), (rnd() - .5) * .7, rnd() * 1.2 + .15]); }
      if (k === 'pink') for (let i = 0; i < 7; i++) {
        const f = new THREE.Mesh(new THREE.ConeGeometry(.09, .4, 16), new THREE.MeshStandardMaterial({ color: 0xff4a00, emissive: 0xff3a00, emissiveIntensity: .7, transparent: true, opacity: .9 }));
        f.position.set((i - 3) * .12, .2, .2); fx.add(f); flames.push(f);
      }
      const col = { grey: '#cfd3da', green: '#7CF0A6', pink: '#ff9fb6' }[k];
      const t1 = c.el(title.replace('=', '<br><span style="color:' + col + '">') + '</span>', 'title', 'top:200px;font-size:100px;line-height:1.05');
      const p1 = c.el(room, 'lab pill', 'font-size:56px');
      const p2 = c.el(extra || ' ', 'lab pill dark', 'font-size:48px');
      const code = c.el(KINDS[k].code, 'lab pill dark', 'font-size:52px');
      return { update(t, d, T) {
        const o = Math.sin(t * .5) * .35;
        c.look([o, 1.3, 4.2], [0, .6, 0]);
        b.position.set(0, .72 + (1 - easeOut(seg(t, 0, .45))) * 1.5, 0); b.rotation.y = -.15 + Math.sin(t * .8) * .06;
        drops.forEach(([m, ph, x, y]) => { const q = (t * .7 + ph) % 1; m.position.set(x, .72 + .7 - q * 1.6, .1 + (q > .45 ? (q - .45) * .9 : 0)); m.visible = t > .6 && m.position.y > .05; });
        flames.forEach((f, i) => { f.scale.set(1, .7 + .4 * Math.abs(Math.sin(t * 9 + i * 1.7)), 1); f.position.y = .2 * f.scale.y; f.visible = t > .6; });
        c.show(t1, seg(t, 0, .3));
        c.show(code, seg(t, .5, .8)); c.place(code, V(.28, 1.25, .1));
        c.show(p1, seg(T, tRoom, tRoom + .3)); p1.style.left = '540px'; p1.style.top = '1250px';
        p2.style.display = extra ? '' : 'none';
        if (extra) { c.show(p2, seg(T, tExtra, tExtra + .3)); p2.style.left = '540px'; p2.style.top = '1360px'; }
      } };
    } })),
    // 5. WARNING: grey board in bathroom swells
    { start: 20.6, end: 24.16, build(c) {
      const b = board('grey', .8, 1.4, 24); c.root.add(b); b.position.set(0, .72, 0);
      const tiles = canvasTex(256, 256, (g, W, H) => { g.fillStyle = '#d8eef5'; g.fillRect(0, 0, W, H); g.strokeStyle = '#9cc4d2'; g.lineWidth = 6; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, H); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(W, i * 64); g.stroke(); } });
      tiles.wrapS = tiles.wrapT = THREE.RepeatWrapping; tiles.repeat.set(3, 2);
      const wall = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2.2), new THREE.MeshStandardMaterial({ map: tiles, roughness: .3 })); wall.position.set(0, 1.1, -.3); c.root.add(wall);
      const steam = []; for (let i = 0; i < 16; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(.12, 12, 10), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .25, roughness: 1 })); c.root.add(s); steam.push([s, rnd(), (rnd() - .5) * 1.6]); }
      const t1 = c.el('HAMMOMGA ODDIYSI?', 'title', 'top:200px;font-size:100px;color:#ff8a7a;background:rgba(13,18,38,.85);padding:12px 0');
      const p1 = c.el('✕ NAMDAN SHISHIB, BUZILADI', 'lab pill red', 'font-size:58px');
      return { update(t, d, T) {
        c.look([.9, 1.3, 4.0], [0, .6, 0]);
        steam.forEach(([s, ph, x]) => { const q = (t * .35 + ph) % 1; s.position.set(x, .2 + q * 1.8, .35); s.material.opacity = .14 * Math.sin(q * Math.PI); S(s, .6 + q); });
        const sw = easeIO(seg(T, 22.3, 23.6));
        bulge(b, .14 * sw); b.material[4].color.setRGB(1 - .25 * sw, 1 - .3 * sw, 1 - .35 * sw); b.rotation.z = .05 * sw;
        c.show(t1, seg(t, 0, .3));
        c.show(p1, seg(T, 22.6, 22.9)); p1.style.left = '540px'; p1.style.top = '1250px';
      } };
    } },
    // 6. BRAND
    { start: 24.16, end: 28.93, build(c) {
      const items = [];
      ['grey', 'green', 'pink'].forEach((k, i) => { const b = board(k, .7, 1.2); b.rotation.x = -Math.PI / 2; c.root.add(b); items.push([b, V(-.55, .03 + i * .04, 0), 24.2 + i * .12]); });
      const reyka = new THREE.Group(); for (let i = 0; i < 6; i++) { const r = box(.05, .05, 1.3, 0xb5824d, { roughness: .7 }); r.position.set((i - 2.5) * .07, .025 + (i % 2) * .05, 0); reyka.add(r); } c.root.add(reyka); items.push([reyka, V(.35, 0, 0), 25.25]);
      const dek = new THREE.Group(); for (let i = 0; i < 4; i++) { const p = box(.5, .04, .12, 0xf3efe6, { roughness: .4 }); p.position.set(0, .02 + i * .045, 0); dek.add(p); const r = box(.5, .02, .03, 0xd4a853, { metalness: .8, roughness: .3 }); r.position.set(0, .05 + i * .045, .04); dek.add(r); } c.root.add(dek); items.push([dek, V(.85, 0, .2), 25.85]);
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">@STROYGRANDUZ</span>', 'brandbar', 'top:200px');
      const l1 = c.el('GIPSOKARTON', 'lab pill', 'font-size:50px'), l2 = c.el('REYKA', 'lab pill', 'font-size:50px'), l3 = c.el('DEKOR PLAST', 'lab pill', 'font-size:50px');
      const pin = c.el('📍 SHAHRIXON', 'lab pill green', 'font-size:70px');
      return { update(t, d, T) {
        c.look([Math.sin(t * .1) * .6, 3.0, 4.4], [.15, .25, 0]);
        items.forEach(([m, p, a]) => { const q = easeOut(seg(T, a, a + .45)); m.position.copy(p); m.position.y += (1 - q) * 2; m.visible = q > 0; });
        brand.style.opacity = seg(T, 24.2, 24.5);
        c.show(l1, seg(T, 24.3, 24.6)); c.place(l1, V(-.55, .35, .3));
        c.show(l2, seg(T, 25.3, 25.6)); c.place(l2, V(.35, .3, .5));
        c.show(l3, seg(T, 25.9, 26.2)); c.place(l3, V(.85, .4, .3), -60);
        c.show(pin, seg(T, 27.9, 28.2)); pin.style.left = '540px'; pin.style.top = '1250px';
      } };
    } },
    // 7. CTA
    { start: 28.93, end: 33.6, build(c) {
      const B = ['grey', 'green', 'pink'].map((k, i) => { const b = board(k); b.position.set((i - 1) * .92, .72, 0); c.root.add(b); return b; });
      const card = c.el(`<div style="font-size:66px;font-weight:700;line-height:1.1">FOYDALI BO'LSA<br><span style="color:#FFC531">OBUNA BO'LING</span></div>
        <div style="font-size:48px;font-weight:500;margin-top:22px">Keyingi videoda yana bitta sir 🔒</div>`, 'card', 'top:200px');
      const brand = c.el('<span class="b1">STROY GRAND</span><span class="b2">@STROYGRANDUZ</span>', 'brandbar', 'top:1290px');
      return { update(t, d, T) {
        c.look([Math.sin(t * .2) * .8, 1.6, 6.2], [0, .45, 0]);
        B.forEach((b, i) => b.rotation.y = Math.sin(t * 1.2 + i) * .15);
        card.style.opacity = seg(T, 28.95, 29.25); card.style.transform = `translateY(${(1 - easeOut(seg(T, 28.95, 29.35))) * -60}px)`;
        brand.style.opacity = seg(T, 30.8, 31.1);
      } };
    } },
  ],
  hideCaption: t => t > 32.95,
};
