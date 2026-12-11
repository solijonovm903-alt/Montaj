import { THREE } from './engine.js';
import { room, setRoom } from './video_d.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
export default {
  duration: 1, words: 'd', hideCaption: () => true,
  scenes: [{ start: 0, end: 1, build(c) {
    const A = room(1.3, 1.2, 1.1); A.position.set(-.75, 0, 0); c.root.add(A); setRoom(A, {});
    const B = room(1.3, 1.2, 1.1); B.position.set(.75, 0, 0); c.root.add(B); setRoom(B, { p: 1, v: 1, l: 1 });
    A.scale.set(.85, 1, .85);
    c.el(`TOR XONANI<br><span style="color:#FFC531">KATTA</span> KO'RSATISH`, 'title', 'top:230px;font-size:120px;line-height:1.02');
    c.el('DEVORNI BUZMASDAN · 3 USUL', 'title', 'top:540px;font-size:62px;color:#fff');
    const l1 = c.el('OLDIN', 'lab pill red', 'font-size:66px');
    const l2 = c.el('KEYIN', 'lab pill green', 'font-size:66px');
    c.el('<span class="b1">STROY GRAND</span><span class="b2">KRASKA · OBOY · LYUSTRA</span>', 'brandbar', 'top:1420px');
    return { update() {
      c.look([.35, 2.3, 6.3], [0, .45, 0]);
      c.place(l1, V(-.75, .05, .75), 50); c.place(l2, V(.75, .05, .75), 50);
    } };
  } }],
};
