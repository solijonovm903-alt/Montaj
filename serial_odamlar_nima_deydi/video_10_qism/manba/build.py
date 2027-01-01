"""Builds episode.json for Odamlar nima deydi ep10 "Buvining to'yi" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep10'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 1.0), ('l', 'l1', 0), ('p', 'h1', 0.5), ('l', 'l2', 0.1), ('p', 'cnt', 1.8),
       ('p', 'talk', 0.5), ('l', 'l3', 0), ('l', 'l4', 0.3), ('l', 'l5', 0.3), ('l', 'l6', 0.2), ('p', 'p6', 0.5),
       ('l', 'l7', 0), ('l', 'l8', 0.3), ('p', 'p8', 0.8), ('l', 'l9', 0.2), ('l', 'l10', 0.3),
       ('p', 'n1in', 0.5), ('l', 'l11', 0), ('p', 'n1out', 1.0), ('l', 'l12', 0.2), ('l', 'l13', 0.3), ('p', 'p13', 0.8),
       ('p', 'osh', 0.5), ('l', 'l14', 0), ('p', 'osh2', 1.5),
       ('p', 'gate', 0.6), ('l', 'l15', 0), ('p', 'tak', 2.8), ('l', 'l16', 0), ('p', 'frz', 0.5), ('l', 'l17', 0.1),
       ('p', 'hold', 0.8), ('p', 'end', 3.4)]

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
DAYK = {"mode": "day", "plan": True}
NIGHTK = {"mode": "eve", "plan": True}
FY = 1500
DPOS = {'buvi': 100, 'gulnora': 270, 'shahzoda': 440, 'madina': 610, 'bekzod': 790, 'rustam': 985}


def fam(over):
    out = []
    for c, x in DPOS.items():
        a = dict(char=c, x=x, y=FY, scale=0.62, facing=1 if x < 540 else -1, floor=True, expr='neutral')
        if c == 'rustam':
            a.update(dict(floor=False, scale=0.72, y=1560, pose='sit'))
        a.update(over.get(c, {}))
        out.append(a)
    return out


xon = [dict(type='xontaxta', x=540, y=1660, w=1040)]

# ================= HOOK + TALK: one continuous evening scene in the guest room
h0 = S('h0')
T1 = E('p13')
F = {'buvi': dict(hold=[[h0, None], [h0 + 0.3, 'book'], [S('l2'), None], [S('l6'), None]], arms=[[h0, 'lap'], [h0 + 0.3, 'give'], [S('l2'), 'lap'], [S('l10'), 'chest'], [E('l10'), 'lap']],
             expr=[[h0, 'serious'], [S('l1') + 1.0, 'proud'], [E('l1') - 1.0, 'warm'], [S('l6'), 'laughing'], [E('l6'), 'warm'],
                   [S('l10'), 'serious'], [E('n1out'), 'warm']]),
     'gulnora': dict(expr=[[h0, 'worried'], [S('l1') + 2.0, 'surprised'], [S('l5'), 'serious'], [S('l6') + 1.0, 'shy'],
                           [S('l9'), 'warm'], [S('l13'), 'happy']], arms=[[h0, 'rest'], [S('l5'), 'shrug'], [E('l5'), 'rest']]),
     'shahzoda': dict(hold=[[h0, 'phone'], [S('l1') + 1.5, None]], arms=[[h0, 'phone'], [S('l1') + 1.5, 'rest']],
                      expr=[[h0, 'neutral'], [S('l1') + 1.5, 'surprised'], [S('l8'), 'thinking'], [S('l12') + 2.5, 'shy'],
                            [E('l13'), 'warm']]),
     'madina': dict(expr=[[h0, 'worried'], [S('l3'), 'warm'], [S('l9'), 'happy']]),
     'bekzod': dict(hold=[[h0, None], [S('l7'), 'daftar']], arms=[[h0, 'lap'], [S('l7'), 'read']],
                    expr=[[h0, 'sad'], [S('l3'), 'warm'], [S('l4') + 2.0, 'thinking'], [S('l7'), 'serious'], [S('l8') + 3.0, 'proud'],
                          [S('l13'), 'happy']], turn=[[h0, 0.2], [S('l3'), 0.8], [S('l5'), -0.5], [S('l7'), 0.3]]),
     'rustam': dict(hold='tasbeh', arms=[[h0, 'lap'], [S('l12') + 2.6, 'give'], [E('l12'), 'lap']],
                    expr=[[h0, 'serious'], [S('l1') + 2.0, 'thinking'], [S('l3'), 'sad'], [S('l4'), 'ashamed'], [E('l4'), 'worried'],
                          [S('l12'), 'thinking'], [S('l12') + 2.6, 'warm'], [E('l13'), 'happy']],
                    turn=[[h0, 0], [S('l3'), 0.6], [S('l12') + 2.6, -0.8]])}
ck = [(h0, 1.0, 540, 1100), (S('l1') + 1.0, 1.0, 540, 1100), (E('h1'), 1.05, 520, 1120),
      (S('talk') + 0.1, 1.4, 880, 1260), (E('l4'), 1.4, 880, 1260),
      (S('l5') - 0.1, 1.5, 250, 1280), (E('l6'), 1.5, 250, 1280),
      (S('l7') - 0.1, 1.0, 540, 1150), (E('p8'), 1.0, 540, 1150),
      (S('l9') - 0.1, 1.55, DPOS['madina'], 1290), (E('l9'), 1.55, DPOS['madina'], 1290),
      (S('l10') - 0.1, 1.55, 230, 1290), (E('l10'), 1.55, 230, 1290)]
ck2 = [(E('n1out'), 1.4, 800, 1260), (S('l12'), 1.4, 800, 1260), (S('l12') + 2.5, 1.3, 700, 1240),
       (S('l13') - 0.1, 1.6, DPOS['shahzoda'], 1290), (E('p13'), 1.6, DPOS['shahzoda'], 1290)]
LT = E('l8') - S('l8')
T8 = L['l8'][3]
pos = lambda w: S('l8') + T8.index(w) / len(T8) * LT - S('l7') + 0.2
UD = {"type": "udum", "t0": S('l7') + 0.4, "t1": E('p8'), "y": 110,
      "left": [[s, pos(s)] for s in ("Nikoh", "valima", "duo", "qarindoshlar")],
      "right": [[lab, pos(w)] for lab, w in (("500 kishilik restoran", "Besh yuz"), ("Kortej", "kortej"),
                                              ("Qarzga sovg'alar", "qarzga"))]}
UD['left'] = [[s.capitalize(), t] for s, t in UD['left']]
c0 = S('cnt')
shot(h0, c0, 'dining', fam(F), xon, cam(*ck),
     ov=[cap(h0 + 0.05, h0 + 1.0, "O'sha kechqurun"), {"type": "albom", "t0": h0 + 0.6, "t1": E('h1'), "y": 110}],
     fade_in=0.2)
shot(E('cnt'), S('n1in'), 'dining', fam(F), xon, cam(*ck), ov=[UD])
shot(S('n1in'), E('n1out'), 'dining', fam(F), xon, cam((S('n1in'), 1.55, 230, 1290)),
     ov=[dark(0.5), nur(S('n1in'), E('n1out'), "HADIS", "“Bir qo'y bilan bo'lsa ham valima qil.”",
                        "Anas ibn Molik (r.a.) rivoyati · Imom Buxoriy, Imom Muslim",
                        pre="Payg'ambarimiz alayhissalom Abdurrahmon ibn Avfga (r.a.):", size=60)])
shot(E('n1out'), T1, 'dining', fam(F), xon, cam(*ck2),
     ov=[{"type": "albom", "t0": S('l12'), "t1": S('l12') + 2.6, "y": 110}])
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "89 000 000", "roll": 0.4, "big": True, "y": 480},
         {"type": "counter3", "t0": c0 + 0.3, "t1": E('cnt'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "?", "roll": 0.4, "y": 1000, "color": "#ffc94a"},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "10-qism · Buvining to'yi"}])

# ================= ONE QOZON (ad slot, brandless groceries)
o0 = S('osh')
OM = o0 + 3.4
shot(o0, OM, 'kitchen3',
     [dict(char='gulnora', x=300, y=1620, facing=1, arms='give', expr='happy'),
      dict(char='buvi', x=800, y=1620, facing=-1, hold='kosa', arms='give', expr='laughing')],
     [dict(type='qozon', x=550, y=1700), dict(type='steam', x=550, y=1300, sx=550, sy=1420)],
     cam((o0, 1.15, 550, 1250)), bgo=NIGHTK, fade_in=0.2)
LAUGH = {c: dict(expr='laughing') for c in DPOS}
LAUGH['rustam'].update(hold='tasbeh', arms='lap', expr='happy')
LAUGH['buvi'].update(arms='lap')
shot(OM, E('osh2'), 'dining', fam(LAUGH), xon + [dict(type='lagan', x=540, y=1528)], cam((OM, 1.0, 540, 1120)),
     fade_in=0.1)

# ================= CLIFFHANGER: the invitation
g0 = S('gate')
shot(g0, E('hold'), 'darvoza2',
     [dict(char='rustam', x=440, y=1630, facing=1, hold=[[g0, None], [S('l15') + 1.0, 'envelope']],
           arms=[[g0, 'rest'], [S('l15') + 1.0, 'read']],
           expr=[[g0, 'warm'], [S('l15') + 1.2, 'thinking'], [S('l16') - 0.1, 'scared'], [S('frz') + 0.3, 'ashamed']])],
     [], cam((g0, 1.0, 540, 1150), (S('tak'), 1.0, 540, 1150), (S('l16') - 0.2, 1.7, 440, 1100), (E('hold'), 1.75, 440, 1100)),
     bgo={"mode": "day"}, fade_in=0.2,
     ov=[cap(g0 + 0.05, g0 + 1.2, "Ertalab"),
         {"type": "taklif", "t0": S('tak') - 0.2, "t1": S('l16') - 0.2, "agenda": 1.2, "y": 420, "sc": 0.72},
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 10-qism",
          "lines": ["Sizning oilangizda qaysi «udum»", "aslida isrof?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'buvi', 'domla', 'shahzoda']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 10-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
