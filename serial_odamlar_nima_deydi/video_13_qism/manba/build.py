"""Builds episode.json for Odamlar nima deydi ep13 "Hayit hadyasi" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep13'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.6), ('l', 'l1', 0), ('p', 'daf', 0.8), ('l', 'l2', 0), ('p', 'p2', 0.8), ('p', 'cnt', 1.8),
       ('p', 'p3', 0.3), ('l', 'l3', 0), ('l', 'l4', 0.3), ('l', 'l5', 0.3), ('l', 'l6', 0.3), ('p', 'n1in', 0.5), ('l', 'l7', 0),
       ('p', 'n1out', 1.0), ('l', 'l8', 0.2), ('p', 'p8', 1.0), ('p', 'osh', 2.2), ('l', 'l9', 0), ('p', 'vis2', 0.4), ('l', 'l10', 0),
       ('p', 'p10', 0.6), ('p', 'pay', 0.4), ('l', 'l11', 0), ('l', 'l12', 0.3), ('p', 'p12', 1.8), ('p', 'post', 0.5),
       ('l', 'l13', 0), ('p', 'let', 2.6), ('l', 'l14', 0), ('l', 'l15', 0.3), ('p', 'frz', 0.3), ('p', 'hold', 1.0),
       ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l7",)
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
SC = 0.8
FY = 1640
h0 = S('h0')
T1 = S('osh')


def room(over):
    base = {
        'gulnora': dict(char='gulnora', x=140, y=FY, scale=SC, facing=1, hold='daftar', arms='read', expr='worried'),
        'shahzoda': dict(char='shahzoda', x=310, y=FY, scale=SC, facing=1, expr='neutral', arms='rest'),
        'madina': dict(char='madina', x=470, y=FY, scale=SC, facing=-1, expr='neutral', arms='rest'),
        'bekzod': dict(char='bekzod', x=630, y=FY, scale=SC, facing=-1, expr='neutral', arms='rest'),
        'buvi': dict(char='buvi', x=800, y=FY, scale=SC, facing=-1, pose='sit', expr='warm', arms='lap'),
        'rustam': dict(char='rustam', x=960, y=FY, scale=SC, facing=-1, pose='sit', expr='tired', arms='lap', hold='tasbeh'),
    }
    out = []
    for k, a in base.items():
        a = dict(a)
        a.update(over.get(k, {}))
        out.append(a)
    return out


SOFA = [dict(type='sofa', x=880, y=FY)]
R = {'gulnora': dict(expr=[[h0, 'worried'], [S('l2'), 'scared'], [E('l2'), 'worried'], [S('l4') + 2.0, 'surprised'], [S('l5'), 'thinking'],
                           [E('n1out'), 'warm']], turn=[[h0, 0], [S('l4'), 0.6]]),
     'shahzoda': dict(expr=[[h0, 'neutral'], [S('l2'), 'worried'], [S('l4'), 'shy'], [S('l4') + 2.5, 'warm'], [S('l8') + 3.0, 'happy']],
                      arms=[[h0, 'rest'], [S('l4'), 'chest'], [E('l4'), 'rest']], turn=[[h0, 0.3]]),
     'madina': dict(expr=[[h0, 'neutral'], [S('l4') + 2.5, 'warm'], [S('l5'), 'happy'], [E('n1out'), 'warm']],
                    arms=[[h0, 'rest'], [S('l5'), 'give'], [E('l5'), 'rest']], turn=[[h0, -0.4]]),
     'bekzod': dict(hold=[[h0, None], [S('l8'), 'calc']], arms=[[h0, 'rest'], [S('l8'), 'phone']],
                    expr=[[h0, 'worried'], [S('l4') + 2.5, 'warm'], [S('l8'), 'serious'], [E('l8'), 'proud']], turn=[[h0, -0.4], [S('l8'), 0.2]]),
     'buvi': dict(expr=[[h0, 'warm'], [S('l6'), 'serious'], [E('n1out'), 'warm']], arms=[[h0, 'lap'], [S('l6'), 'chest'], [E('n1out'), 'lap']]),
     'rustam': dict(expr=[[h0, 'tired'], [S('l3'), 'worried'], [S('l4') + 2.5, 'sad'], [E('n1out'), 'thinking'], [E('l8'), 'warm']],
                    arms=[[h0, 'lap'], [S('l3') + 1.5, 'shrug'], [E('l3'), 'lap']], turn=[[h0, -0.5]])}
ck = [(h0, 1.0, 540, 1150), (E('p2'), 1.0, 540, 1150)]
ck2 = [(E('cnt'), 1.5, 880, 1260), (E('l3'), 1.5, 880, 1260), (S('l4') - 0.1, 1.5, 310, 1260), (E('l4'), 1.5, 310, 1260),
       (S('l5') - 0.1, 1.5, 470, 1260), (E('l5'), 1.5, 470, 1260), (S('l6') - 0.1, 1.5, 820, 1260), (E('l6'), 1.5, 820, 1260)]
ck3 = [(E('n1out'), 1.0, 540, 1150), (E('p8'), 1.0, 540, 1150)]
shot(h0, S('cnt'), 'living_room', room(R), SOFA, cam(*ck), bgo={"mode": "day"},
     ov=[cap(h0 + 0.05, h0 + 1.2, "Hayit ertalabi"),
         {"type": "sovgadaftar", "t0": S('l1') + 3.6, "t1": E('p2'), "y": 110, "speed": 0.15}], fade_in=0.2)
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "79 000 000", "roll": 0.4, "big": True, "y": 620},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "13-qism · Hayit hadyasi"}])
shot(E('cnt'), S('n1in'), 'living_room', room(R), SOFA, cam(*ck2), bgo={"mode": "day"})
shot(S('n1in'), E('n1out'), 'living_room', room(R), SOFA, cam((S('n1in'), 1.5, 820, 1260)), bgo={"mode": "day"},
     ov=[dark(0.5), nur(S('n1in'), E('n1out'), "HADIS", "“Bir-biringizga hadya qilinglar, o'zaro mehr-muhabbatli bo'lasizlar.”",
                        "Abu Hurayra (r.a.) rivoyati · Imom Buxoriy, «Al-Adab al-mufrad»", size=56)])
LT = E('l8') - S('l8')
shot(E('n1out'), T1, 'living_room', room(R), SOFA, cam(*ck3), bgo={"mode": "day"},
     ov=[{"type": "rules3", "t0": S('l8') + 0.2, "t1": E('p8'), "y": 110, "title": "HISOB",
          "items": ["Sovg'alarga ajratilgan: 2 500 000", "Iftordan qolgan: 1 500 000", "Jami 4 000 000 → asl qarzga"],
          "times": [0.2 * LT, 0.45 * LT, 0.7 * LT]}])
# ---------------- MONTAGE: somsa and visits
o0 = S('osh')
shot(o0, S('l9'), 'kitchen3',
     [dict(char='madina', x=320, y=1620, facing=1, arms='give', expr='happy'),
      dict(char='shahzoda', x=760, y=1620, facing=-1, hold='somsa_tray', arms='hold', expr='laughing')],
     [dict(type='steam', x=540, y=1300, sx=540, sy=1420)], cam((o0, 1.15, 540, 1250)), bgo=DAYK, fade_in=0.15,
     ov=[cap(o0 + 0.05, o0 + 1.2, "Hayit")])
v0 = S('l9')
shot(v0, S('vis2'), 'darvoza2',
     [dict(char='bekzod', x=300, y=1630, facing=1, hold=[[v0, 'somsa_tray'], [v0 + 2.6, None]], arms=[[v0, 'give'], [v0 + 2.8, 'rest']], expr='happy'),
      dict(char='rustam', x=140, y=1630, facing=1, expr='warm', arms='rest'),
      dict(char='hasan', x=760, y=1630, facing=-1, hold=[[v0, None], [v0 + 2.6, 'somsa_tray']], arms=[[v0, 'wave'], [v0 + 1.6, 'give'], [v0 + 2.8, 'hold']],
           expr=[[v0, 'surprised'], [v0 + 1.0, 'laughing']])],
     [], cam((v0, 1.0, 470, 1150)), bgo={"mode": "day"}, fade_in=0.1)
w0 = S('vis2')
shot(w0, S('pay'), 'darvoza2',
     [dict(char='buvi', x=200, y=1630, facing=1, expr='warm', arms=[[w0, 'rest'], [S('l10'), 'chest'], [E('l10'), 'rest']]),
      dict(char='shahzoda', x=400, y=1630, facing=1, hold='somsa_tray', arms='hold', expr='happy'),
      dict(char='botir', x=760, y=1630, facing=-1, expr=[[w0, 'surprised'], [w0 + 0.6, 'happy']], arms=[[w0, 'wave'], [w0 + 1.2, 'chest']])],
     [], cam((w0, 1.0, 480, 1150), (S('l10'), 1.35, 300, 1230), (E('p10'), 1.35, 300, 1230)), bgo={"mode": "day"}, fade_in=0.1)
# ---------------- PAYMENT
p0 = S('pay')
GV = S('l11') + 1.2
shot(p0, S('post'), 'choyxona',
     [dict(char='rustam', x=150, y=1630, facing=1, expr=[[p0, 'worried'], [S('p12'), 'thinking']], arms='rest', hold='tasbeh'),
      dict(char='bekzod', x=380, y=1630, facing=1, hold=[[p0, 'envelope'], [GV + 0.3, None]], arms=[[p0, 'hold'], [GV, 'give'], [GV + 0.6, 'rest']],
           expr=[[p0, 'serious'], [S('l12') + 2.0, 'angry']]),
      dict(char='ziyod', x=780, y=1630, facing=-1, hold=[[p0, None], [GV + 0.3, 'envelope'], [S('l12') + 1.6, 'qogoz']],
           arms=[[p0, 'rest'], [GV, 'give'], [GV + 0.6, 'hold'], [S('l12') + 1.6, 'read']], expr=[[p0, 'smirk'], [S('l12'), 'serious'], [S('l12') + 2.6, 'smirk']])],
     [], cam((p0, 1.0, 470, 1150), (S('l12') - 0.1, 1.45, 700, 1240), (E('l12'), 1.45, 700, 1240), (S('p12'), 1.0, 470, 1150)),
     ov=[{"type": "counter3", "t0": S('p12'), "t1": S('post'), "value": "79 000 000", "big": True, "y": 150,
          "steps": [[0.5, "75 000 000", "−4 000 000 · asl qarzga"]]}])
# ---------------- CLIFF: the warning letter
g0 = S('post')
shot(g0, E('hold'), 'darvoza2',
     [dict(char='rustam', x=420, y=1630, facing=1, hold=[[g0, None], [S('l13') + 0.6, 'envelope']], arms=[[g0, 'rest'], [S('l13') + 0.6, 'read']],
           expr=[[g0, 'neutral'], [S('let'), 'worried'], [S('l14'), 'scared']]),
      dict(char='gulnora', x=720, y=1630, facing=-1, expr=[[g0, 'neutral'], [S('let') + 1.0, 'worried'], [S('l14') - 0.2, 'worried']],
           arms=[[g0, 'rest'], [S('l14') - 0.2, 'forehead']])],
     [], cam((g0, 1.0, 560, 1150), (S('l14') - 0.3, 1.0, 560, 1150), (S('l14'), 1.5, 580, 1130), (E('hold'), 1.55, 580, 1130)),
     bgo={"mode": "day"}, fade_in=0.15,
     ov=[cap(g0 + 0.05, g0 + 1.2, "Uch kundan keyin"),
         {"type": "ogoh", "t0": S('let') - 0.1, "t1": S('l14') - 0.1, "y": 460, "sc": 0.72, "stamp": 1.6},
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 13-qism",
          "lines": ["Sizda ham «sovg'a daftari»", "bormi?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'buvi', 'domla', 'shahzoda', 'hasan', 'botir', 'ziyod']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 13-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
