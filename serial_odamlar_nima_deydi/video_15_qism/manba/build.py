"""Builds episode.json for Odamlar nima deydi ep15 "Qochish" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep15'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.6), ('l', 'l1', 0), ('p', 'p1', 0.4), ('l', 'l2', 0), ('p', 'turn', 0.5), ('l', 'l3', 0), ('p', 'p3', 0.5),
       ('p', 'cnt', 1.8), ('p', 'p4', 0.3), ('l', 'l4', 0), ('l', 'l5', 0.3), ('l', 'l6', 0.3), ('p', 'p6', 0.4), ('l', 'l7', 0),
       ('p', 'n1in', 0.5), ('l', 'l8', 0), ('p', 'n1out', 1.0), ('l', 'l9', 0.2), ('p', 'p9', 0.6), ('l', 'l10', 0), ('p', 'p10', 1.2),
       ('p', 'plan', 0.4), ('l', 'l11', 0), ('p', 'p11', 0.5), ('p', 'has', 0.3), ('l', 'l12', 0), ('p', 'p12', 0.5),
       ('p', 'ziy', 0.3), ('l', 'l13', 0), ('p', 'jad', 4.4), ('p', 'bv', 0.4), ('l', 'l14', 0), ('p', 'p14', 0.8),
       ('p', 'uy', 0.4), ('l', 'l15', 0), ('p', 'p15', 0.5), ('l', 'l16', 0), ('p', 'p16', 0.3), ('l', 'l17', 0), ('p', 'frz', 0.3),
       ('p', 'hold', 1.0), ('p', 'end', 3.4)]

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
SC = 0.8
FY = 1640
DAY = {"mode": "day"}
# ---------------- AIRPORT
h0 = S('h0')
ARR = S('l2') - 0.2
actors = [dict(char='rustam', x=640, y=1630, facing=1, hold=[[h0, 'sumka'], [S('l10'), None]], arms=[[h0, 'hold'], [S('l10'), 'rest']],
               expr=[[h0, 'sad'], [S('turn'), 'scared'], [S('l4'), 'ashamed'], [S('l5'), 'crying'], [S('l6'), 'ashamed'], [S('n1out'), 'sad'], [S('l10'), 'crying'], [E('p10'), 'warm']],
               move=[[h0, [640, 1630]], [S('l2') + 0.3, [640, 1630]], [S('turn') + 0.4, [660, 1630]]],
               turn=[[h0, 0.3], [S('turn'), -0.8], [S('l4'), -0.5]]),
          dict(char='buvi', x=-150, y=1630, facing=1, expr=[[h0, 'worried'], [S('l4'), 'sad'], [S('l7'), 'serious'], [S('l9'), 'warm'], [S('l10'), 'happy']],
               arms=[[h0, 'rest'], [S('l2'), 'raise'], [E('l2'), 'rest'], [S('l4'), 'give'], [E('l4'), 'rest'], [S('l9'), 'chest'], [S('p10'), 'give']],
               move=[[h0, [-150, 1630]], [ARR, [-150, 1630]], [S('l3'), [250, 1630]]]),
          dict(char='bekzod', x=-300, y=1630, facing=1, expr=[[h0, 'worried'], [S('l6'), 'serious'], [S('l10'), 'happy']],
               arms=[[h0, 'rest'], [S('l6'), 'give'], [E('l6'), 'rest']],
               move=[[h0, [-300, 1630]], [ARR + 0.3, [-300, 1630]], [S('l3') + 0.3, [80, 1630]]])]
ck = [(h0, 1.0, 540, 1150), (S('l1') + 1.5, 1.0, 540, 1150), (S('l1') + 3.5, 1.4, 640, 1230), (S('p1'), 1.0, 540, 1150), (S('l3'), 1.0, 440, 1150), (E('p3'), 1.0, 440, 1150)]
shot(h0, S('cnt'), 'aeroport', actors, [], cam(*ck), fade_in=0.2, ov=[dict(cap(h0 + 0.05, h0 + 1.6, "Tong. Aeroport"), y=860)])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "59 000 000", "roll": 0.4, "big": True, "y": 620},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "15-qism · Qochish"}])
for a in actors:
    a.pop('move', None)
actors[1]['x'] = 250
actors[2]['x'] = 80
actors[0]['x'] = 660
ck2 = [(E('cnt'), 1.45, 280, 1240), (E('l4'), 1.45, 280, 1240), (S('l5') - 0.1, 1.45, 620, 1240), (E('l5'), 1.45, 620, 1240),
       (S('l6') - 0.1, 1.45, 180, 1240), (E('l6'), 1.45, 180, 1240), (S('l7') - 0.1, 1.45, 280, 1240), (E('p6') + 2.2, 1.45, 280, 1240)]
shot(E('cnt'), S('n1in'), 'aeroport', actors, [], cam(*ck2))
shot(S('n1in'), E('n1out'), 'aeroport', actors, [], cam((S('n1in'), 1.45, 280, 1240)),
     ov=[dark(0.5), nur(S('n1in'), E('n1out'), "HADIS",
                        "“Kim odamlarning mollarini qaytarish niyatida olsa, Alloh uning nomidan ado qiladi. Kim ularni yo'q qilish niyatida olsa, Alloh uni halok qiladi.”",
                        "Abu Hurayra (r.a.) rivoyati · Imom Buxoriy", size=48)])
shot(E('n1out'), S('plan'), 'aeroport', actors, [],
     cam((E('n1out'), 1.45, 280, 1240), (E('l9'), 1.45, 280, 1240), (S('l10') - 0.1, 1.45, 600, 1240), (E('l10'), 1.45, 600, 1240), (S('p10') + 0.3, 1.0, 400, 1150)))
# ---------------- PLAN, VISITS
q0 = S('plan')
shot(q0, S('has'), 'living_room',
     [dict(char='madina', x=300, y=FY, scale=SC, facing=1, hold='daftar', arms='read', expr='serious'),
      dict(char='bekzod', x=560, y=FY, scale=SC, facing=-1, expr=[[q0, 'serious'], [E('l11'), 'proud']], arms=[[q0, 'rest'], [S('l11'), 'point'], [E('l11'), 'rest']]),
      dict(char='rustam', x=820, y=FY, scale=SC, facing=-1, pose='sit', expr=[[q0, 'sad'], [S('l11') + 3.0, 'thinking']], arms='lap', hold='tasbeh')],
     [dict(type='sofa', x=820, y=FY)], cam((q0, 1.3, 560, 1230), (E('p11'), 1.3, 560, 1230)), bgo=DAY, fade_in=0.15)
v0 = S('has')
shot(v0, S('ziy'), 'darvoza2',
     [dict(char='rustam', x=330, y=1630, facing=1, expr=[[v0, 'ashamed'], [S('l12') + 1.5, 'crying'], [E('l12'), 'warm']], arms=[[v0, 'rest'], [S('l12') + 1.0, 'chest']], turn=[[v0, 0.2]]),
      dict(char='bekzod', x=130, y=1630, facing=1, expr=[[v0, 'serious'], [E('l12') - 0.5, 'happy']], arms='rest'),
      dict(char='hasan', x=720, y=1630, facing=-1, expr=[[v0, 'warm'], [S('l12'), 'laughing'], [S('l12') + 1.8, 'warm']],
           arms=[[v0, 'rest'], [S('l12') + 0.2, 'give'], [S('l12') + 2.0, 'chest'], [E('l12'), 'rest']])],
     [], cam((v0, 1.2, 520, 1200), (E('p12'), 1.2, 520, 1200)), bgo=DAY, fade_in=0.1)
z0 = S('ziy')
JT = S('jad') - 0.1
shot(z0, S('bv'), 'choyxona',
     [dict(char='rustam', x=200, y=1630, facing=1, expr=[[z0, 'serious'], [S('jad'), 'thinking']], arms='rest', hold='tasbeh'),
      dict(char='bekzod', x=400, y=1630, facing=1, expr='serious', arms='rest'),
      dict(char='ziyod', x=800, y=1630, facing=-1, hold='qogoz', arms='read', expr=[[z0, 'serious'], [S('l13') + 2.0, 'smirk']])],
     [], cam((z0, 1.0, 480, 1150), (S('l13'), 1.4, 740, 1240), (E('l13'), 1.4, 740, 1240), (S('jad'), 1.0, 480, 1150), (E('jad'), 1.0, 480, 1150)),
     fade_in=0.1,
     ov=[{"type": "jadval2", "t0": JT, "t1": E('jad'), "y": 110, "speed": 0.75}])
b0 = S('bv')
shot(b0, S('uy'), 'hovli',
     [dict(char='rustam', x=650, y=1630, facing=-1, expr=[[b0, 'tired'], [S('l14') + 3.0, 'thinking'], [E('l14'), 'warm']], arms='rest', hold='tasbeh'),
      dict(char='buvi', x=400, y=1630, facing=1, expr=[[b0, 'warm'], [S('l14'), 'serious'], [E('l14'), 'warm']],
           arms=[[b0, 'rest'], [S('l14') + 0.2, 'give'], [S('l14') + 3.0, 'chest'], [E('l14'), 'rest']])],
     [], cam((b0, 1.3, 520, 1220), (E('p14'), 1.3, 520, 1220)), bgo=DAY, fade_in=0.1)
# ---------------- CLIFF: the in-law is waiting
u0 = S('uy')
shot(u0, E('hold'), 'living_room',
     [dict(char='rustam', x=150, y=FY, scale=SC, facing=1, expr=[[u0, 'warm'], [S('l16') + 0.5, 'surprised'], [S('l17'), 'scared']], arms='rest'),
      dict(char='gulnora', x=340, y=FY, scale=SC, facing=1, expr=[[u0, 'worried'], [S('l16') + 1.5, 'surprised'], [S('l17') - 0.1, 'worried']],
           arms=[[u0, 'rest'], [S('l17') - 0.1, 'forehead']]),
      dict(char='qudagay', x=800, y=FY, scale=SC, facing=-1, pose='sit', expr=[[u0, 'proud'], [S('l16'), 'happy']],
           arms=[[u0, 'lap'], [S('l16'), 'wave'], [S('l16') + 1.5, 'give'], [E('l16'), 'lap']])],
     [dict(type='sofa', x=820, y=FY), dict(type='dasturxon', x=560, y=FY + 40)],
     cam((u0, 1.0, 540, 1150), (S('l16') - 0.1, 1.45, 760, 1250), (E('l16'), 1.45, 760, 1250), (S('l17') - 0.05, 1.5, 330, 1250), (E('hold'), 1.55, 330, 1250)),
     bgo={"mode": "eve"}, fade_in=0.2,
     ov=[cap(u0 + 0.05, u0 + 1.2, "Kechqurun"),
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 15-qism",
          "lines": ["Sizningcha, qarzdan qochib", "qutulish mumkinmi?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'buvi', 'domla', 'ziyod', 'hasan', 'qudagay']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 15-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
