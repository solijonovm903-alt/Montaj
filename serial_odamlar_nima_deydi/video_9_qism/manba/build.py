"""Builds episode.json for Odamlar nima deydi ep9 "Ota va o'g'il" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep9'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.6), ('l', 'l1', 0), ('p', 'rise', 0.9), ('l', 'l2', 0.1), ('p', 'h2', 0.3), ('p', 'cnt', 1.8),
       ('p', 'slam', 0.8), ('l', 'l3', 0), ('l', 'l4', 0.2), ('l', 'l5', 0.2), ('p', 'p5', 0.6), ('l', 'l6', 0),
       ('p', 'p6', 1.0), ('l', 'l7', 0.2),
       ('p', 'mas', 0.5), ('l', 'l8', 0), ('l', 'l9', 0.3), ('l', 'l10', 0.3), ('p', 'n1in', 0.5), ('l', 'l11', 0),
       ('p', 'n1out', 1.0), ('l', 'l12', 0.2), ('l', 'l13', 0.3), ('p', 'rul', 1.0), ('l', 'l14', 0.2), ('p', 'p14', 0.6),
       ('p', 'tong', 1.0), ('l', 'l15', 0), ('p', 'p15', 0.6),
       ('p', 'uy', 0.9), ('l', 'l16', 0), ('p', 'bosh', 1.2), ('p', 'xat', 0.5), ('l', 'l17', 0), ('p', 'p17', 0.6),
       ('l', 'l18', 0.2), ('p', 'hold', 1.4), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l11",)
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
NIGHTK = {"mode": "eve", "plan": True}
DAYK = {"mode": "day", "plan": True}
TBL = [dict(type='kitchen_table', x=540, y=1660, w=560, items=['tea'])]

# ================= HOOK: the receipt on the table, the raised hand
h0 = S('h0')
RISE = E('l1') + 0.1
FRZ = S('rise') + 0.75
shot(h0, E('h2'), 'kitchen3',
     [dict(char='rustam', x=380, y=1540, facing=1, pose=[[h0, 'sit'], [RISE, 'stand']],
           arms=[[h0, 'lap'], [RISE + 0.3, "raise"]],
           expr=[[h0, 'surprised'], [S('l1') + 1.5, 'ashamed'], [RISE, 'angry']]),
      dict(char='bekzod', x=760, y=1620, facing=-1, hold='qogoz',
           arms=[[h0, 'give'], [h0 + 0.35, 'table'], [E('l1'), 'give']],
           expr=[[h0, 'angry'], [RISE + 0.4, 'scared']])],
     TBL, cam((h0, 1.3, 570, 1250), (RISE, 1.3, 570, 1250), (FRZ, 1.45, 520, 1180), (E('h2'), 1.45, 520, 1180)),
     bgo=NIGHTK, ov=[{"type": "freeze", "t0": FRZ, "t1": E('h2')}, {"type": "flash", "t0": FRZ, "t1": FRZ + 0.15, "a": 0.25}])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "89 000 000", "roll": 0.4, "big": True, "y": 480},
         {"type": "counter3", "t0": c0 + 0.3, "t1": E('cnt'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "?", "roll": 0.4, "y": 1000, "color": "#ffc94a"},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "9-qism · Ota va o'g'il"}])

# ================= PAIN: the quarrel
p0 = S('slam')
KP = dict(rustam=380, bekzod=760, gulnora=980, buvi=130)
shot(p0, E('p6'), 'kitchen3',
     [dict(char='rustam', x=KP['rustam'], y=1540, facing=1, arms=[[p0, "raise"], [p0 + 0.3, 'table'], [S('l3') + 1.0, 'point'],
                                                                   [E('l3'), 'hips'], [S('l6'), 'rest']],
           expr=[[p0, 'angry'], [S('l4') + 2.0, 'surprised'], [S('l6'), 'ashamed']], turn=[[p0, 0.5], [S('l6'), -0.6]]),
      dict(char='bekzod', x=KP['bekzod'], y=1620, facing=-1, hold=[[p0, 'qogoz'], [S('l6'), None]], arms=[[p0, 'give'], [S('l4'), 'shrug'], [E('l4'), 'rest']],
           expr=[[p0, 'scared'], [S('l3') + 1.5, 'angry'], [S('l5'), 'ashamed'], [S('l6') + 1.5, 'sad']],
           move=[[p0, [KP['bekzod'], 1620]], [S('p6') + 0.1, [KP['bekzod'], 1620]], [E('p6'), [1350, 1620]]]),
      dict(char='gulnora', x=KP['gulnora'], y=1620, facing=-1, arms=[[p0, 'rest'], [S('l5'), 'point'], [E('l5'), 'chest']],
           expr=[[p0, 'scared'], [S('l5'), 'angry'], [E('l5') + 0.4, 'worried']],
           move=[[p0, [1350, 1620]], [S('l4') + 2.0, [1350, 1620]], [S('l5') - 0.1, [KP['gulnora'], 1620]]]),
      dict(char='buvi', x=KP['buvi'], y=1540, facing=1, pose='sit', hold='tasbeh', arms='lap',
           expr=[[p0, 'worried'], [S('l6'), 'sad']])],
     TBL, cam((p0, 1.3, 570, 1250), (S('l3') - 0.1, 1.55, KP['rustam'] + 60, 1230), (E('l3'), 1.55, KP['rustam'] + 60, 1230),
              (S('l4') - 0.1, 1.55, KP['bekzod'] - 40, 1230), (E('l4'), 1.55, KP['bekzod'] - 40, 1230),
              (S('l5') - 0.1, 1.4, 840, 1240), (E('p5'), 1.4, 840, 1240),
              (S('l6') - 0.1, 1.55, KP['buvi'] + 160, 1280), (E('l6'), 1.55, KP['buvi'] + 160, 1280),
              (S('p6') + 0.1, 1.15, 640, 1200), (E('p6'), 1.15, 640, 1200)),
     bgo=NIGHTK, ov=[{"type": "flash", "t0": p0 + 0.3, "t1": p0 + 0.4, "a": 0.12}])

# ================= NIGHT: the street, the mosque
s0 = S('l7') - 0.2
SW = S('l7') + 3.2
shot(s0, SW, 'night_street',
     [dict(char='bekzod', x=540, y=1640, facing=1, expr='sad', move=[[s0, [-150, 1640]], [SW, [1250, 1640]]])],
     [], cam((s0, 1.1, 540, 1150)), ov=[cap(s0 + 0.1, s0 + 1.4, "O'sha kecha")])
m0 = SW
MP = dict(bekzod=330, domla=730)
MAS = [dict(char='bekzod', x=MP['bekzod'], y=1640, facing=1,
            expr=[[m0, 'sad'], [S('l9'), 'angry'], [S('l10') + 2.0, 'ashamed'], [S('l12'), 'sad'], [S('l13') + 3.0, 'thinking'],
                  [S('l14'), 'warm']],
            arms=[[m0, 'rest'], [S('l9'), 'shrug'], [E('l9'), 'rest']], gesture=[[E('l13') + 0.3, 'nod'], [E('l14') + 0.1, 'nod']],
            move=[[m0, [-150, 1640]], [S('mas') + 0.3, [MP['bekzod'], 1640]]]),
       dict(char='domla', x=MP['domla'], y=1640, facing=-1, hold='kalit', arms=[[m0, 'give'], [S('l10'), 'rest']],
            expr=[[m0, 'neutral'], [S('l8'), 'surprised'], [E('l8'), 'warm'], [S('l10'), 'serious'], [S('l13'), 'warm']])]
mk = cam((m0, 1.0, 540, 1150), (S('l8') - 0.1, 1.3, 560, 1250), (E('l10'), 1.3, 560, 1250))
shot(m0, S('n1in'), 'masjid_tun', MAS, [], mk, ov=[cap(S('mas') - 0.4, S('mas') + 1.2, "Masjid oldi")])
shot(S('n1in'), E('n1out'), 'masjid_tun', MAS, [], cam((0, 1.3, 560, 1250)),
     ov=[dark(0.5), nur(S('n1in'), E('n1out'), "HADIS",
                        "“Kuchli odam kurashda yiqituvchi emas. Kuchli odam g'azab paytida o'zini tuta oladigan kishidir.”",
                        "Abu Hurayra (r.a.) rivoyati · Imom Buxoriy, Imom Muslim", pre="Payg'ambarimiz alayhissalom aytganlar:",
                        size=50)])
T13 = L['l13'][3]
LT = E('l13') - S('l13')
rt = [T13.index(w) / len(T13) * LT for w in ('Birinchi', 'Ikkinchi', 'Uchinchi')]
shot(E('n1out'), E('p14'), 'masjid_tun', MAS, [],
     cam((E('n1out'), 1.3, 560, 1250), (S('l13') + 0.2, 1.0, 540, 1150), (E('rul'), 1.0, 540, 1150),
         (S('l14'), 1.3, 560, 1250), (E('p14'), 1.3, 560, 1250)),
     ov=[{"type": "rules3", "t0": S('l13') + rt[0] - 0.3, "t1": E('rul'), "y": 110, "title": "HURMAT BILAN «YO'Q»",
          "items": ["Sokin paytda gapiring", "Ayblamang, qo'rquvingizni ayting", "Yechim bilan boring"],
          "times": [0.3, rt[1] - rt[0] + 0.3, rt[2] - rt[0] + 0.3]}])

# ================= DAWN: the plan
t0 = S('tong')
TM = t0 + 1.9
shot(t0, TM, 'masjid', [dict(char='bekzod', x=540, y=1640, pose='sit', floor=True, facing=1, arms='lap', expr='warm')],
     [dict(type='joynamoz', x=540, y=1640)], cam((t0, 1.2, 540, 1200)), ov=[cap(t0 + 0.1, t0 + 1.6, "Bomdod")], fade_in=0.3)
shot(TM, E('p15'), 'masjid', [dict(char='bekzod', x=480, y=1640, pose='sit', floor=True, facing=1, hold='daftar', arms='read',
                                   expr=[[TM, 'thinking'], [TM + 1.6, 'warm']], gesture=[[E('l15') - 0.3, 'nod']])],
     [dict(type='joynamoz', x=480, y=1640)], cam((TM, 1.35, 520, 1260)))

# ================= CLIFFHANGER: the empty room, the note, the table
u0 = S('uy')
TABLE = [dict(type='kitchen_table', x=760, y=1660, w=440, items=['daftar_open', 'tea'])]
shot(u0, E('hold'), 'living_room',
     [dict(char='bekzod', x=330, y=1620, facing=1, hold=[[u0, 'daftar'], [S('xat'), None]], arms=[[u0, 'hold'], [S('xat'), 'rest']],
           expr=[[u0, 'worried'], [S('l16') + 1.5, 'warm'], [S('bosh'), 'surprised'], [S('l17'), 'thinking'],
                 [S('l18') + 1.5, 'crying']],
           move=[[u0, [-150, 1620]], [u0 + 0.8, [330, 1620]]], turn=[[u0, 0], [S('bosh') + 0.2, 0.3]])],
     TABLE, cam((u0, 1.25, 460, 1220), (E('l16'), 1.25, 460, 1220), (S('bosh') + 0.9, 1.2, 560, 1220),
                (E('l18'), 1.2, 560, 1220), (E('l18') + 0.6, 1.7, 360, 1180), (E('hold'), 1.75, 360, 1180)),
     bgo=DAYK, fade_in=0.2,
     ov=[cap(u0 + 0.1, u0 + 1.2, "Ertalab"),
         {"type": "xat", "t0": S('xat'), "t1": E('p17'), "y": 640},
         {"type": "jadval", "t0": S('l18') - 0.1, "t1": E('l18') + 0.4, "y": 220, "times": [0.5, 1.4, 2.4, 3.6]},
         {"type": "freeze", "t0": E('l18') + 0.3, "t1": E('hold') + 0.05}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 9-qism",
          "lines": ["Siz ota-onangizga hurmat bilan", "qanday «yo'q» deysiz?", "Izohda yozing!"]}])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'buvi', 'domla']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 9-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
