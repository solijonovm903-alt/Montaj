"""Builds episode.json for Odamlar nima deydi ep14 "Faqat asl pul" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep14'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.5), ('l', 'l1', 0), ('l', 'l2', 0.2), ('l', 'l3', 0.2), ('p', 'p3', 0.6), ('p', 'cnt', 1.8),
       ('p', 'p4', 0.3), ('l', 'l4', 0), ('p', 'daf', 3.6), ('l', 'l5', 0), ('p', 'p5', 0.6),
       ('p', 'yur', 0.5), ('l', 'l6', 0), ('p', 'p6', 1.6), ('p', 'mas', 0.5), ('l', 'l7', 0), ('p', 'p7', 0.8),
       ('p', 'pay', 0.4), ('l', 'l8', 0), ('p', 'p8', 0.6), ('l', 'l9', 0), ('l', 'l10', 0.3), ('p', 'p10', 1.0), ('l', 'l11', 0),
       ('p', 'p11', 2.2), ('p', 'tun', 0.5), ('l', 'l12', 0), ('p', 'tik', 2.4), ('l', 'l13', 0), ('p', 'frz', 0.3),
       ('p', 'hold', 1.0), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ()
for kind, name, v in SEQ:
    if kind == 'p':
        T[name] = (t, t + v)
        lines.append({"id": name, "speaker": "off", "text": "", "start": round(t, 3), "end": round(t + v, 3), "nosub": True})
        t += v
    else:
        t += v
        d = dur(f'{EP}/proc/{name}.wav')
        r = L[name]
        ln = {"id": name, "speaker": SPK.get(r[1], r[1]), "text": r[3], "tags": r[2],
              "start": round(t, 3), "end": round(t + d, 3)}
        if name in NOSUB:
            ln['nosub'] = True
        lines.append(ln)
        T[name] = (t, t + d)
        t += d
TOTAL = t
S = lambda n: T[n][0]
E = lambda n: T[n][1]
json.dump({k: [round(a, 3), round(b, 3)] for k, (a, b) in T.items()}, open(f'{EP}/times.json', 'w'), indent=0)


def cam(*keys):
    out = []
    for tt, z, x, y in keys:
        vw, vh = 1080 / z, 1920 / z
        x = max(vw / 2, min(1080 - vw / 2, x))
        y = max(vh / 2, min(1920 - vh / 2, y))
        out.append([round(tt, 3), {"zoom": z, "x": x, "y": y}])
    return out


def rel(a, s0):
    return [[round(k[0] - s0, 3)] + list(k[1:]) for k in a]


shots = []


def shot(t0, t1, bg, actors=(), props=(), camera=None, ov=(), bgo=None, fade_in=0.0):
    sh = {"start": round(t0, 3), "end": round(t1, 3), "bg": bg, "actors": [], "props": [], "ov": list(ov)}
    if bgo:
        sh['bg_options'] = bgo
    for p in props:
        sh['props'].append(dict(p))
    for a in actors:
        a = dict(a)
        for key in ('expr', 'arms', 'hold', 'look', 'move', 'pose', 'turn', 'gesture'):
            if isinstance(a.get(key), list) and a[key] and isinstance(a[key][0], list):
                a[key] = rel(a[key], t0)
        sh['actors'].append(a)
    if camera:
        sh['camera'] = rel(camera, t0)
    if fade_in:
        sh['ov'].append({"type": "fade", "t0": round(t0, 3), "t1": round(t0 + fade_in, 3), "dir": "in"})
    shots.append(sh)


def nur(t0, t1, label, body, src, size=50, y=680, pre=None):
    ls = []
    if pre:
        ls.append([pre, 40, "#c9d2f0", True])
    ls += [[body, size, "#ffe6a0", False], [src, 36, "#c9d2f0", True]]
    return {"type": "nur", "t0": round(t0, 3), "t1": round(t1, 3), "label": label, "y": y, "lines": ls}


def follow(keys0, who, pos, z, y, lead=0.15):
    ks = list(keys0)
    for lid, c in who:
        ks.append((S(lid) - lead, z, pos[c], y))
        ks.append((E(lid), z, pos[c], y))
    return ks


dark = lambda a=0.3: {"type": "tint", "color": "#05061a", "a": a}
cap = lambda t0, t1, s: {"type": "caption", "t0": round(t0, 3), "t1": round(t1, 3), "text": s, "y": 230}
SC = 0.8
FY = 1640
DAY = {"mode": "day"}
# ---------------- HOOK: Ziyod measures the house
h0 = S('h0')
shot(h0, S('cnt'), 'hovli',
     [dict(char='rustam', x=170, y=1630, facing=1, expr=[[h0, 'worried'], [S('l2') + 2.5, 'scared']], arms='rest'),
      dict(char='gulnora', x=360, y=1630, facing=1, expr=[[h0, 'worried'], [S('l3'), 'scared']], arms=[[h0, 'rest'], [S('l3'), 'chest']]),
      dict(char='ziyod', x=800, y=1630, facing=-1, hold='ruletka', arms=[[h0, 'give'], [S('l2'), 'give']],
           expr=[[h0, 'smirk'], [S('l2'), 'happy'], [E('l2'), 'smirk']])],
     [], cam((h0, 1.0, 520, 1150), (S('l2'), 1.35, 700, 1240), (E('l2'), 1.35, 700, 1240), (S('l3') - 0.05, 1.45, 300, 1250), (E('p3'), 1.45, 300, 1250)),
     bgo=DAY, fade_in=0.2, ov=[cap(h0 + 0.05, h0 + 1.3, "Bir haftadan keyin")])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "75 000 000", "roll": 0.4, "big": True, "y": 620},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "14-qism · Faqat asl pul"}])
# ---------------- ROOM: Madina's notebook
r0 = E('cnt')
shot(r0, S('yur'), 'living_room',
     [dict(char='gulnora', x=170, y=FY, scale=SC, facing=1, expr=[[r0, 'worried'], [S('daf') + 2.5, 'surprised'], [S('l5'), 'thinking']], arms='rest', turn=[[r0, 0.5]]),
      dict(char='madina', x=400, y=FY, scale=SC, facing=1, hold='daftar', arms=[[r0, 'read'], [S('l4') + 1.2, 'give'], [E('l4'), 'read']],
           expr=[[r0, 'serious'], [S('l4'), 'warm'], [S('l4') + 2.0, 'serious']]),
      dict(char='bekzod', x=640, y=FY, scale=SC, facing=-1, expr=[[r0, 'worried'], [S('daf') + 2.5, 'surprised'], [S('l5'), 'serious']],
           arms=[[r0, 'rest'], [S('l5'), 'point'], [E('l5'), 'rest']], turn=[[r0, -0.4]]),
      dict(char='rustam', x=900, y=FY, scale=SC, facing=-1, pose='sit', expr=[[r0, 'ashamed'], [S('daf') + 2.5, 'surprised'], [S('l5'), 'thinking']],
           arms='lap', hold='tasbeh', turn=[[r0, -0.5]])],
     [dict(type='sofa', x=880, y=FY)],
     cam((r0, 1.4, 330, 1240), (E('l4') - 0.2, 1.4, 330, 1240), (S('daf'), 1.0, 540, 1150), (E('daf'), 1.0, 540, 1150), (S('l5'), 1.45, 640, 1250), (E('p5'), 1.45, 640, 1250)),
     bgo=DAY, ov=[{"type": "tolovlar", "t0": S('daf') - 0.3, "t1": E('daf'), "y": 110, "speed": 0.45}])
# ---------------- LAWYER
y0 = S('yur')
LT = E('l6') - S('l6')
shot(y0, S('mas'), 'idora',
     [dict(char='rustam', x=140, y=1630, facing=1, expr='worried', arms='rest', hold='tasbeh'),
      dict(char='bekzod', x=340, y=1630, facing=1, expr=[[y0, 'serious'], [S('l6') + 4.0, 'surprised'], [S('l6') + 6.0, 'thinking']], arms='rest'),
      dict(char='yurist', x=800, y=1630, facing=-1, expr=[[y0, 'warm'], [S('l6'), 'serious'], [E('l6'), 'warm']], hold=[[y0, 'qogoz']],
           arms=[[y0, 'read'], [S('l6') + 0.2, 'point'], [S('l6') + 4.0, 'give'], [S('l6') + 8.0, 'read']])],
     [], cam((y0, 1.0, 480, 1150), (S('l6'), 1.3, 650, 1220), (E('p6'), 1.3, 650, 1220)), fade_in=0.15,
     ov=[cap(y0 + 0.05, y0 + 1.2, "Yuridik maslahat"),
         {"type": "rules3", "t0": S('l6') + 1.0, "t1": E('p6'), "y": 110, "title": "ESLATMA",
          "items": ["Har bir to'lovni yozib boring", "Tilxat va cheklarni saqlang", "Aniq vaziyat uchun yuristga murojaat qiling"],
          "times": [1.0, 0.45 * LT, 0.75 * LT]}])
m0 = S('mas')
shot(m0, S('pay'), 'masjid_tash',
     [dict(char='bekzod', x=330, y=1630, facing=1, expr=[[m0, 'thinking'], [E('l7'), 'proud']], arms=[[m0, 'rest'], [E('l7') - 0.3, 'chest']]),
      dict(char='domla', x=740, y=1630, facing=-1, expr=[[m0, 'warm'], [S('l7') + 1.0, 'serious'], [S('l7') + 6.5, 'warm']],
           arms=[[m0, 'rest'], [S('l7') + 0.3, 'raise'], [S('l7') + 5.0, 'give'], [E('l7'), 'rest']])],
     [], cam((m0, 1.0, 540, 1150), (S('l7'), 1.35, 680, 1240), (E('p7'), 1.35, 680, 1240)), bgo=DAY, fade_in=0.1)
# ---------------- THE TALK
p0 = S('pay')
L8 = E('l8') - S('l8')
shot(p0, S('tun'), 'hovli',
     [dict(char='madina', x=110, y=1630, facing=1, hold='daftar', arms='read', expr=[[p0, 'serious'], [S('p11'), 'warm']]),
      dict(char='rustam', x=290, y=1630, facing=1, hold='tasbeh', arms='rest', expr=[[p0, 'serious'], [S('l10'), 'proud'], [S('p11'), 'warm']]),
      dict(char='bekzod', x=470, y=1630, facing=1, hold=[[p0, 'qogoz'], [S('l8') + 1.0, None]], arms=[[p0, 'hold'], [S('l8') + 0.5, 'give'], [S('l8') + 1.2, 'rest']],
           expr=[[p0, 'serious'], [S('p11'), 'happy']]),
      dict(char='ziyod', x=820, y=1630, facing=-1, hold=[[p0, None], [S('l8') + 1.0, 'qogoz']], arms=[[p0, 'rest'], [S('l8') + 0.5, 'give'], [S('l8') + 1.2, 'read'], [S('l9'), 'point'], [E('l9'), 'hips']],
           expr=[[p0, 'smirk'], [S('l8') + 4.0, 'surprised'], [S('l9'), 'angry'], [S('l11'), 'serious']])],
     [], cam((p0, 1.0, 470, 1150), (S('l9') - 0.1, 1.45, 760, 1240), (E('l9'), 1.45, 760, 1240), (S('l10') - 0.05, 1.45, 300, 1250),
             (E('p10') - 0.2, 1.45, 300, 1250), (S('l11') - 0.1, 1.45, 760, 1240), (E('l11'), 1.45, 760, 1240), (S('p11'), 1.0, 470, 1150)),
     bgo=DAY, fade_in=0.15,
     ov=[{"type": "rules3", "t0": S('l8') + 0.3, "t1": E('p8'), "y": 110, "title": "HISOB",
          "items": ["Asl qarz: 26 000 000", "«Foiz» deb to'langan: −16 000 000", "Qoldiq: 10 000 000"],
          "times": [0.15 * L8, 0.4 * L8, 0.65 * L8]},
         {"type": "counter3", "t0": S('p11'), "t1": S('tun'), "value": "75 000 000", "big": True, "y": 150,
          "steps": [[0.5, "59 000 000", "−16 000 000 · «foiz» deb to'langani"]]}])
# ---------------- NIGHT: the ticket
n0 = S('tun')
shot(n0, E('hold'), 'bedroom',
     [dict(char='rustam', x=420, y=1630, facing=1, hold=[[n0, 'sumka'], [S('tik'), None]], arms=[[n0, 'hold'], [S('tik'), 'phone']],
           expr=[[n0, 'sad'], [S('l13'), 'worried']])],
     [], cam((n0, 1.0, 540, 1150), (S('l13') - 0.2, 1.4, 460, 1180), (E('hold'), 1.45, 460, 1180)), fade_in=0.2,
     ov=[{"type": "chipta", "t0": S('tik') - 0.1, "t1": E('hold'), "x": 780, "y": 520, "sc": 0.62},
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 14-qism",
          "lines": ["Siz qarzingizdagi har bir", "to'lovni yozib borasizmi?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'domla', 'ziyod', 'yurist']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 14-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
