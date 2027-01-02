"""Builds episode.json for Odamlar nima deydi ep21 "Odamlar nima dedi" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep21'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.6), ('l', 'l1', 0), ('p', 'clap', 1.6), ('p', 'cnt', 2.4),
       ('p', 'dar', 0.8), ('l', 'l2', 0), ('l', 'l3', 0.3), ('l', 'l4', 0.3), ('p', 'p4', 0.5),
       ('p', 'uy', 0.6), ('l', 'l5', 0), ('p', 'sp', 2.4), ('l', 'l6', 0), ('p', 'p6', 0.8),
       ('p', 'tong', 1.4), ('p', 'win', 2.4), ('l', 'l7', 0.2), ('p', 'p7', 0.6),
       ('p', 'n1in', 0.4), ('l', 'l8', 0), ('p', 'n1out', 1.0), ('p', 'zikr', 3.0),
       ('p', 'xush', 0.6), ('l', 'l9', 0), ('l', 'l10', 0.3), ('p', 'p10', 0.5),
       ('p', 'gate', 0.5), ('l', 'l11', 0), ('p', 'bsh', 1.4), ('p', 'frz', 0.4), ('p', 'hold', 1.2), ('p', 'end', 4.0)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l8",)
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
DAY = {"mode": "day"}
LIT = {"mode": "eve", "worn": 0.0, "lights_t": -10}
# ---------------- HOOK: the downpour
h0 = S('h0')
fam = [dict(char='rustam', x=130, y=1630, facing=1, expr=[[h0, 'worried'], [S('l3'), 'sad'], [S('l4'), 'serious'], [S('l5'), 'warm']],
            arms=[[h0, 'rest'], [S('l4') + 1.5, 'phone']]),
       dict(char='gulnora', x=340, y=1630, facing=1, expr=[[h0, 'scared'], [S('l2'), 'crying'], [S('l4'), 'surprised'], [S('l5'), 'warm']],
            arms=[[h0, 'rest'], [S('l2'), 'forehead'], [E('l2'), 'rest']], turn=[[h0, 0], [S('l3'), -0.6]]),
       dict(char='bekzod', x=560, y=1630, facing=-1, expr=[[h0, 'worried'], [S('l4') + 1.0, 'proud']], arms='rest'),
       dict(char='shahzoda', x=780, y=1630, facing=-1, expr=[[h0, 'crying'], [S('l4') + 1.0, 'surprised'], [S('l5'), 'warm']], arms=[[h0, 'forehead'], [S('l4'), 'rest']])]
# ---------------- HOOK: Muqaddas opa at the microphone (continues ep20)
h0 = S('h0')
shot(h0, S('cnt'), 'hovlitamir',
     [dict(char='rustam', x=110, y=1630, facing=1, expr=[[h0, 'worried'], [S('l1') + 5.5, 'surprised'], [S('clap'), 'shy']], arms=[[h0, 'rest'], [S('clap') + 0.2, 'chest']], turn=[[h0, 0.6]]),
      dict(char='gulnora', x=290, y=1630, facing=1, expr=[[h0, 'scared'], [S('l1') + 3.0, 'surprised'], [S('clap'), 'happy']], arms=[[h0, 'chest'], [S('clap'), 'cheer']], turn=[[h0, 0.6]]),
      dict(char='muqaddas', x=560, y=1630, facing=1, hold='mic', arms='mic', expr=[[h0, 'shy'], [S('l1') + 3.0, 'crying'], [E('l1'), 'happy']], turn=[[h0, 0], [S('l1') + 5.5, -0.6]]),
      dict(char='bekzod', x=800, y=1630, facing=-1, expr=[[h0, 'worried'], [S('l1') + 3.0, 'surprised'], [S('clap'), 'happy']], arms=[[h0, 'rest'], [S('clap'), 'cheer']]),
      dict(char='hasan', x=990, y=1630, facing=-1, expr=[[h0, 'surprised'], [S('clap'), 'laughing']], arms=[[h0, 'rest'], [S('clap'), 'cheer']])],
     [], cam((h0, 1.5, 560, 1240), (S('l1') + 5.0, 1.5, 560, 1240), (S('l1') + 5.8, 1.35, 300, 1220), (E('clap'), 1.0, 540, 1120)),
     bgo=LIT, fade_in=0.2)
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "34 000 000", "roll": 0.4, "big": True, "y": 560},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "21-qism · Odamlar nima dedi · Final"}])
# ---------------- NEXT DAY: neighbours ask "how?"
d0 = S('dar')
shot(d0, S('uy'), 'darvoza',
     [dict(char='rustam', x=250, y=1630, facing=1, hold='daftar', arms=[[d0, 'hold'], [S('l3'), 'read'], [E('l3'), 'hold']], expr=[[d0, 'warm'], [S('l3'), 'proud']]),
      dict(char='sardor', x=560, y=1630, facing=-1, expr=[[d0, 'shy'], [S('l2'), 'serious'], [S('l3'), 'happy']], arms=[[d0, 'rest'], [S('l2'), 'chest'], [E('l2'), 'rest']]),
      dict(char='nilufar', x=760, y=1630, facing=-1, expr=[[d0, 'shy'], [S('l3'), 'happy']], arms='chest'),
      dict(char='qoshni1', x=960, y=1630, facing=-1, expr=[[d0, 'neutral'], [S('l3'), 'happy']], arms='rest')],
     [], cam((d0, 1.0, 540, 1150), (S('l2') - 0.1, 1.35, 560, 1230), (E('l2'), 1.35, 560, 1230), (S('l3') - 0.1, 1.35, 300, 1230), (E('l3'), 1.35, 300, 1230),
             (S('l4'), 1.0, 540, 1150), (E('p4'), 1.0, 540, 1150)),
     bgo=DAY, fade_in=0.2, ov=[cap(d0 + 0.05, d0 + 1.4, "Ertasi kuni")])
# ---------------- HOME: debt 34 -> 18
u0 = S('uy')
shot(u0, S('tong'), 'dining',
     [dict(char='buvi', x=120, y=1630, facing=1, expr='warm', arms='rest'),
      dict(char='rustam', x=310, y=1630, facing=1, expr=[[u0, 'serious'], [S('sp'), 'proud']], arms='rest'),
      dict(char='gulnora', x=500, y=1630, facing=1, expr=[[u0, 'serious'], [S('sp'), 'happy']], arms='chest'),
      dict(char='madina', x=720, y=1630, facing=-1, expr=[[u0, 'warm'], [S('sp'), 'happy']], arms='rest'),
      dict(char='bekzod', x=920, y=1630, facing=-1, expr=[[u0, 'serious'], [S('l6'), 'proud']], arms='rest')],
     [dict(type='xontaxta', x=540, y=1660, w=1040), dict(type='dasturxon', x=540, y=1660)],
     cam((u0, 1.0, 540, 1150), (E('p6'), 1.0, 540, 1150)), fade_in=0.2,
     ov=[{"type": "counter3", "t0": S('l5'), "t1": S('tong'), "value": "34 000 000", "big": True, "y": 150,
          "steps": [[0.6, "18 000 000", "−16 000 000"]]},
         {"type": "rules3", "t0": S('sp'), "t1": S('tong'), "y": 520, "title": "ENDI QANDAY",
          "items": ["To'yonadan: qarzga", "Qo'shimcha ishdan: har oy", "Yangi qarz: 0 so'm"], "times": [0.2, 0.8, 1.4]}])
# ---------------- DAWN: the windows are empty
t0 = S('tong')
RUST = lambda e: dict(char='rustam', x=540, y=1630, facing=1, expr=e, arms='rest')
shot(t0, S('win'), 'hovlitamir', [RUST([[t0, 'worried']])], [],
     cam((t0, 1.0, 540, 1150), (S('win'), 1.35, 540, 1200)), bgo={"mode": "dawn", "worn": 0.0}, fade_in=0.3,
     ov=[cap(t0 + 0.05, t0 + 1.3, "Tong")])
shot(S('win'), S('l7'), 'qoshnilar', [], [dict(type='facade', x=540, y=9999)],
     cam((S('win'), 1.0, 540, 960), (S('l7'), 1.08, 540, 960)), fade_in=0.15)
shot(S('l7'), S('n1in'), 'hovlitamir', [RUST([[S('l7'), 'surprised'], [S('l7') + 1.2, 'happy']])], [],
     cam((S('l7'), 1.4, 540, 1220), (E('p7'), 1.4, 540, 1220)), bgo={"mode": "dawn", "worn": 0.0})
shot(S('n1in'), E('n1out'), 'hovlitamir', [RUST('happy')], [],
     cam((S('n1in'), 1.4, 540, 1220)), bgo={"mode": "dawn", "worn": 0.0},
     ov=[dark(0.45), nur(S('n1in'), E('n1out'), "HADIS",
             "“Albatta, Alloh sizlarning suratlaringizga va mol-mulklaringizga qaramaydi. Lekin qalblaringizga va amallaringizga qaraydi.”",
             "Abu Hurayra (r.a.) rivoyati · Imom Muslim, 2564", size=48, y=660)])
z0 = S('zikr')
shot(z0, S('xush'), 'masjid_tash',
     [dict(char='rustam', x=540, y=1630, facing=1, hold='tasbeh', arms='chest', expr='warm')],
     [], cam((z0, 1.0, 540, 1150), (E('zikr'), 1.3, 540, 1220)), bgo=DAY, fade_in=0.3, ov=[cap(z0 + 0.05, z0 + 1.6, "Bomdoddan keyin")])
# ---------------- GOOD NEWS + season 2 hook
x0 = S('xush')
fam2 = [dict(char='buvi', x=110, y=1630, facing=1, expr=[[x0, 'warm'], [S('l9') + 2.2, 'laughing'], [S('l11'), 'surprised']], arms=[[x0, 'rest'], [S('l10'), 'cheer'], [E('p10'), 'rest']]),
        dict(char='gulnora', x=300, y=1630, facing=1, expr=[[x0, 'warm'], [S('l9') + 2.2, 'surprised'], [S('l10'), 'happy'], [S('l11') + 1.0, 'worried']], arms=[[x0, 'rest'], [S('l10'), 'cheer'], [E('p10'), 'chest']]),
        dict(char='madina', x=530, y=1630, facing=-1, expr=[[x0, 'shy'], [E('l9'), 'happy'], [S('l11') + 1.0, 'surprised']], arms='chest'),
        dict(char='bekzod', x=740, y=1630, facing=-1, expr=[[x0, 'warm'], [S('l9') + 2.2, 'surprised'], [S('l10'), 'happy'], [S('l11') + 1.0, 'worried']], arms=[[x0, 'rest'], [S('l10'), 'cheer'], [E('p10'), 'rest']]),
        dict(char='rustam', x=940, y=1630, facing=-1, expr=[[x0, 'warm'], [S('l10'), 'happy'], [S('l11') + 1.0, 'surprised']], arms='rest')]
shot(x0, S('gate'), 'dining', fam2, [],
     cam((x0, 1.0, 540, 1150), (S('l9') - 0.1, 1.4, 530, 1230), (E('l9'), 1.4, 530, 1230), (S('l10') - 0.1, 1.35, 320, 1230), (E('p10'), 1.0, 540, 1150)),
     fade_in=0.2)
g0 = S('gate')
shot(g0, S('bsh'), 'darvoza',
     [dict(char='muqaddas', x=540, y=1630, facing=1, expr='happy', arms=[[g0, 'rest'], [S('l11'), 'cheer'], [E('l11'), 'rest']],
           move=[[g0, [1250, 1630]], [g0 + 0.5, [540, 1630]]])],
     [], cam((g0, 1.35, 540, 1220), (E('l11'), 1.35, 540, 1220)), bgo=DAY, fade_in=0.1)
b0 = S('bsh')
shot(b0, E('hold'), 'dining', [dict(d, expr=([[b0, 'surprised']] if d['char'] != 'madina' else [[b0, 'shy']])) for d in fam2], [],
     cam((b0, 1.0, 540, 1150), (S('frz'), 1.15, 540, 1180), (E('hold'), 1.15, 540, 1180)), fade_in=0.1,
     ov=[{"type": "beshik", "t0": b0 + 0.3, "t1": E('hold'), "y": 330, "days": 270},
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "1-mavsum tugadi · 2-mavsumda davomi",
          "lines": ["Serial sizga", "nima o'rgatdi?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'rustam', 'gulnora', 'madina', 'buvi', 'muqaddas', 'hasan', 'sardor', 'nilufar', 'qoshni1', 'domla']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 21-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
