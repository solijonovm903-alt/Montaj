import { THREE } from './engine.js';
import { makeSheet, sag, box, snowSystem } from './shapes.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const support = (x, z, w = .9) => { const b = box(w + .1, .36, .14, 0x7a5532, { roughness: .8 }); b.position.set(x, .18, z); return b; };

export default {
  duration: 1,
  words: 'a',
  hideCaption: () => true,
  scenes: [{ start: 0, end: 1, build(c) {
    const A = makeSheet(0x2f5d8a, { width: .9, length: 2.2, waves: 5, h: .06, thick: .012, seg: 24 });
    const B = makeSheet(0x2f5d8a, { width: .9, length: 2.2, waves: 5, h: .06, thick: .012, seg: 24 });
    A.position.set(-.6, .38, 0); B.position.set(.6, .38, 0); c.root.add(A, B);
    for (const x of [-.6, .6]) for (const z of [-1, 1]) c.root.add(support(x, z));
    const snow = snowSystem(200, [1.1, 2.2], 1.9); snow.position.x = .6; c.root.add(snow);
    const capS = new THREE.Mesh(new THREE.BoxGeometry(.9, .06, 1.6), new THREE.MeshStandardMaterial({ color: 0xf6fbff, roughness: .95 }));
    c.root.add(capS);
    c.el(`TOMINGIZ<br><span style="color:#FFC531">2-QISHDA</span><br>EGILADIMI?`, 'title', 'top:250px;font-size:150px;line-height:1.02');
    const l1 = c.el('0.45 MM ✓', 'lab pill green', 'font-size:72px');
    const l2 = c.el('0.30 MM ✕', 'lab pill red', 'font-size:72px');
    c.el('<span class="b1">STROY GRAND</span><span class="b2">TUNUKAFON</span>', 'brandbar', 'top:1420px');
    c.el('TUNUKA TANLASH SIRI', 'title', 'top:1600px;font-size:64px;color:#fff;opacity:.9');
    return { update() {
      c.look([.15, 3.1, 5.9], [0, .85, 0]);
      sag(B, .2);
      capS.position.set(.6, .1, 0); capS.visible = false;
      snow.userData.update(1.7, (x, z) => .48 - .2 * Math.max(0, Math.cos(Math.PI * z / 2.2)));
      c.place(l1, V(-.6, .7, .9), 0, 30); c.place(l2, V(.6, .7, .9), 0, -30);
    } };
  } }],
};
