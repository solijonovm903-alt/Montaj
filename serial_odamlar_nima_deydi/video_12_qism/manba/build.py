"""Builds episode.json for Odamlar nima deydi ep12 "Iftorlik" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep12'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.8), ('l', 'l1', 0), ('p', 'pick', 0.9), ('l', 'l2', 0), ('p', 'cnt', 1.8),
       ('p', 'p3', 0.3), ('l', 'l3', 0), ('l', 'l4', 0.3), ('l', 'l5', 0.3), ('l', 'l6', 0.3), ('p', 'cut', 1.6),
       ('l', 'l7', 0), ('l', 'l8', 0.3), ('p', 'n1in', 0.5), ('l', 'l9', 0), ('p', 'n1out', 1.0),
       ('l', 'l10', 0.2), ('p', 'p10', 0.6), ('p', 'osh', 2.4), ('p', 'kar', 2.8), ('p', 'ift', 1.2), ('l', 'l11', 0),
       ('p', 'p11', 0.8), ('p', 'knock', 1.0), ('l', 'l12', 0), ('l', 'l13', 0.2), ('p', 'p13', 0.5), ('p', 'frz', 0.3),
       ('p', 'hold', 1.0), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l9",)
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
SC = 0.85
FY = 1640
h0 = S('h0')
PK = S('pick') + 0.2
CUT = S('cut') + 0.45
T1 = S('osh')


def room(over):
    base = {
        'gulnora': dict(char='gulnora', x=170, y=FY, scale=SC, facing=1, hold='royxat', arms='read', expr='happy'),
        'madina': dict(char='madina', x=400, y=FY, scale=SC, facing=-1, expr='neutral', arms='rest'),
        'bekzod': dict(char='bekzod', x=580, y=FY, scale=SC, facing=-1, expr='neutral', arms='rest'),
        'buvi': dict(char='buvi', x=770, y=FY, scale=SC, facing=-1, pose='sit', expr='warm', arms='lap'),
        'rustam': dict(char='rustam', x=950, y=FY, scale=SC, facing=-1, pose='sit', expr='neutral', arms='lap', hold='tasbeh'),
    }
    out = []
    for k, a in base.items():
        a = dict(a)
        a.update(over.get(k, {}))
        out.append(a)
    return out


SCR = lambda t0: dict(type='scroll', x=232, y=FY, top=1235, cut_t=CUT - t0, cut_y=1330)
SOFA = [dict(type='sofa', x=860, y=FY)]
R = {'gulnora': dict(expr=[[h0, 'happy'], [S('l3') + 1.0, 'surprised'], [S('l4'), 'serious'], [S('l5') + 2.0, 'shy'],
                           [CUT + 0.3, 'laughing'], [S('l7'), 'warm']], turn=[[h0, 0], [S('l3'), 0.6]]),
     'madina': dict(hold=[[h0, None], [PK, 'qaychi']], arms=[[h0, 'rest'], [PK, 'hold'], [CUT - 0.5, 'give'], [CUT + 0.5, 'hold']],
                    expr=[[h0, 'neutral'], [S('pick'), 'smirk'], [S('l3'), 'warm'], [CUT + 0.3, 'laughing'], [S('l7'), 'warm']]),
     'bekzod': dict(expr=[[h0, 'surprised'], [S('l3'), 'neutral'], [S('l6'), 'serious'], [S('l6') + 5.0, 'proud'], [CUT + 0.3, 'laughing'],
                          [S('l7'), 'warm']], arms=[[h0, 'rest'], [S('l6'), 'give'], [E('l6'), 'rest']], turn=[[h0, -0.3], [S('l6'), 0.2]]),
     'buvi': dict(expr=[[h0, 'smirk'], [S('l5'), 'warm'], [CUT + 0.3, 'laughing'], [S('l8'), 'serious'], [E('n1out'), 'warm']],
                  arms=[[h0, 'lap'], [S('l8'), 'chest'], [E('n1out'), 'lap']]),
     'rustam': dict(expr=[[h0, 'neutral'], [S('l1') + 2.0, 'worried'], [CUT + 0.3, 'laughing'], [S('l7'), 'surprised'],
                          [S('l10'), 'warm']], arms=[[h0, 'lap'], [S('l10') + 0.5, 'chest'], [E('l10'), 'lap']],
                    turn=[[h0, -0.5], [S('l7'), -0.2]])}
ck = [(h0, 1.0, 540, 1150), (S('l1') + 1.0, 1.35, 300, 1230), (E('pick'), 1.35, 330, 1230), (S('l2') + 0.5, 1.0, 540, 1150)]
ck2 = [(E('cnt'), 1.45, 330, 1250), (E('l4'), 1.45, 330, 1250), (S('l5') - 0.1, 1.5, 800, 1250), (E('l5'), 1.5, 800, 1250),
       (S('l6') - 0.1, 1.0, 540, 1150), (E('l7'), 1.0, 540, 1150),
       (S('l8') - 0.1, 1.5, 800, 1250), (E('l8'), 1.5, 800, 1250)]
ck3 = [(E('n1out'), 1.45, 880, 1250), (E('p10'), 1.45, 880, 1250)]
shot(h0, S('cnt'), 'living_room', room(R), SOFA + [SCR(h0)], cam(*ck), bgo={"mode": "day"},
     ov=[cap(h0 + 0.05, h0 + 1.0, "Ramazon, birinchi hafta")], fade_in=0.2)
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "79 000 000", "roll": 0.4, "big": True, "y": 620},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "12-qism · Iftorlik"}])
r0 = E('cnt')
LT = E('l6') - S('l6')
shot(r0, S('n1in'), 'living_room', room(R), SOFA + [SCR(r0)], cam(*ck2), bgo={"mode": "day"},
     ov=[{"type": "rules3", "t0": S('l6') + 0.2, "t1": E('cut'), "y": 110, "title": "HISOB",
          "items": ["Ro'yxat bo'yicha: 4 500 000", "Sodda iftorlik: 1 500 000", "Tejaldi 3 000 000: sadaqa + qarz"],
          "times": [0.38 * LT, 0.5 * LT, 0.75 * LT]}])
shot(S('n1in'), E('n1out'), 'living_room', room(R), SOFA + [SCR(S('n1in'))], cam((S('n1in'), 1.5, 800, 1250)), bgo={"mode": "day"},
     ov=[dark(0.5), nur(S('n1in'), E('n1out'), "HADIS", "“Sadaqa moldan hech narsani kamaytirmaydi.”",
                        "Abu Hurayra (r.a.) rivoyati · Imom Muslim", size=60)])
shot(E('n1out'), T1, 'living_room', room(R), SOFA + [SCR(E('n1out'))], cam(*ck3), bgo={"mode": "day"})
# ---------------- MONTAGE (ad slot): cooking, a kosa for Karima xola
o0 = S('osh')
shot(o0, S('kar'), 'kitchen3',
     [dict(char='gulnora', x=300, y=1620, facing=1, arms='give', expr='happy'),
      dict(char='buvi', x=800, y=1620, facing=-1, hold='kosa', arms='give', expr='warm')],
     [dict(type='qozon', x=550, y=1700), dict(type='steam', x=550, y=1300, sx=550, sy=1420)],
     cam((o0, 1.15, 550, 1250)), bgo=DAYK, fade_in=0.15)
k0 = S('kar')
shot(k0, S('ift'), 'darvoza2',
     [dict(char='rustam', x=380, y=1630, facing=1, hold=[[k0, 'kosa'], [k0 + 1.6, None]], arms=[[k0, 'give'], [k0 + 1.8, 'chest']],
           expr=[[k0, 'warm'], [k0 + 1.6, 'happy']]),
      dict(char='karima', x=720, y=1630, facing=-1, hold=[[k0, None], [k0 + 1.6, 'kosa']], arms=[[k0, 'rest'], [k0 + 1.0, 'give'], [k0 + 2.0, 'hold']],
           expr=[[k0, 'surprised'], [k0 + 1.0, 'happy']])],
     [], cam((k0, 1.15, 550, 1200)), bgo={"mode": "day"}, fade_in=0.1)
# ---------------- IFTOR
FYD = 1500
DPOS = {'buvi': 100, 'gulnora': 270, 'shahzoda': 440, 'madina': 610, 'bekzod': 790, 'rustam': 985}


def fam(over):
    out = []
    for c, x in DPOS.items():
        a = dict(char=c, x=x, y=FYD, scale=0.62, facing=1 if x < 540 else -1, floor=True, expr='warm')
        if c == 'rustam':
            a.update(dict(floor=False, scale=0.72, y=1560, pose='sit'))
        a.update(over.get(c, {}))
        out.append(a)
    return out


i0 = S('ift')
XT = i0 + 0.9
IF = {c: dict(hold=[[i0, None], [XT, 'xurmo']], arms=[[i0, 'lap'], [XT, 'give']], expr=[[i0, 'warm'], [XT + 0.4, 'happy']]) for c in DPOS}
IF['rustam'] = dict(hold=[[i0, None], [XT, 'xurmo']], arms=[[i0, 'lap'], [XT, 'give']], expr=[[i0, 'warm'], [XT + 0.4, 'happy']])
shot(i0, S('knock'), 'dining', fam(IF), [dict(type='xontaxta', x=540, y=1660, w=1040), dict(type='dasturxon', x=540, y=1660)],
     cam((i0, 1.0, 540, 1120)), bgo=NIGHTK, fade_in=0.15, ov=[cap(i0 + 0.05, i0 + 1.0, "Iftor")])
# ---------------- CLIFF
g0 = S('knock')
shot(g0, E('hold'), 'darvoza2',
     [dict(char='rustam', x=360, y=1630, facing=1, hold=[[g0, 'xurmo'], [S('l13') + 0.7, None]], arms=[[g0, 'give'], [S('l13') + 0.7, 'rest']],
           expr=[[g0, 'happy'], [S('l12') + 0.4, 'surprised'], [S('l12') + 3.0, 'scared'], [S('l13'), 'worried']]),
      dict(char='ziyod', x=760, y=1630, facing=-1, expr='smirk', arms=[[g0, 'rest'], [S('l12'), 'chest'], [S('l12') + 1.6, 'rest']])],
     [], cam((g0, 1.0, 540, 1150), (S('l12') + 2.5, 1.0, 540, 1150), (S('l13'), 1.6, 380, 1120), (E('hold'), 1.65, 380, 1120)),
     bgo={"mode": "eve"}, fade_in=0.1,
     ov=[{"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 12-qism",
          "lines": ["Sizning oilangizda iftorlik", "ko'z-ko'z qilishga aylanganmi?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'buvi', 'domla', 'shahzoda', 'karima', 'ziyod']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 12-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
