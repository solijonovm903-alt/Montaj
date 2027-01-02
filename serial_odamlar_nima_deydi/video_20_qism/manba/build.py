"""Builds episode.json for Odamlar nima deydi ep20 "To'y" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep20'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.8), ('l', 'l1', 0), ('l', 'l2', 0.3), ('p', 'p2', 0.4), ('p', 'cnt', 2.0),
       ('p', 'p3', 0.4), ('l', 'l3', 0), ('p', 'p3b', 1.2), ('l', 'l4', 0), ('l', 'l5', 0.4), ('p', 'p5', 0.8),
       ('p', 'dar', 1.8), ('l', 'l6', 0), ('l', 'l7', 0.3), ('l', 'l8', 0.3), ('p', 'xar', 3.6),
       ('p', 'nik', 2.2), ('l', 'l9', 0), ('p', 'n1out', 1.0),
       ('p', 'toy', 0.4), ('l', 'l10', 0), ('l', 'l11', 0.4), ('p', 'p11', 0.6),
       ('p', 'mic', 0.4), ('l', 'l12', 0), ('l', 'l13', 0.4), ('p', 'frz', 0.4), ('p', 'hold', 1.0), ('p', 'end', 3.4)]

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
RAIN = lambda t0, t1, k=1.0: {"type": "yomgir", "t0": t0, "t1": t1, "k": k}
shot(h0, S('cnt'), 'hovlisuv', fam, [],
     cam((h0, 1.0, 540, 1150), (S('l2') - 0.1, 1.4, 340, 1240), (E('p2'), 1.4, 340, 1240)), fade_in=0.3,
     ov=[RAIN(h0, S('cnt')), dict(cap(h0 + 0.2, E('l1'), "TO'YGA 3 SOAT QOLDI"), y=330),
         {"type": "chaqmoq", "t0": h0, "t1": S('l2'), "at": [0.5], "x": 800}])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "34 000 000", "roll": 0.4, "big": True, "y": 560},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "20-qism · To'y"}])
r0 = E('cnt')
shot(r0, S('dar'), 'hovlisuv', fam, [],
     cam((r0, 1.45, 150, 1240), (E('l5'), 1.45, 150, 1240), (E('p5'), 1.45, 150, 1240)),
     ov=[RAIN(r0, S('dar')), {"type": "caption", "t0": S('l5') + 2.6, "t1": S('dar'), "text": "💬 Mahalla: «Yordam kerak»", "y": 330}])
# ---------------- THE NEIGHBOURS, FOUR YARDS
d0 = S('dar')
nb = [dict(char='muqaddas', x=300, y=1630, facing=1, expr=[[d0, 'happy'], [S('l6'), 'proud']], arms=[[d0, 'rest'], [S('l6'), 'point'], [E('l6'), 'rest']],
           move=[[d0, [-200, 1630]], [d0 + 0.3, [-200, 1630]], [d0 + 1.5, [300, 1630]]]),
      dict(char='hasan', x=520, y=1630, facing=1, expr=[[d0, 'warm'], [S('l7'), 'laughing'], [E('l7'), 'happy']], arms=[[d0, 'rest'], [S('l7'), 'cheer'], [E('l7'), 'rest']],
           move=[[d0, [-300, 1630]], [d0 + 0.9, [520, 1630]]]),
      dict(char='sardor', x=740, y=1630, facing=-1, hold='korpa', arms='hold', expr='happy', move=[[d0, [1300, 1630]], [d0 + 1.4, [740, 1630]]]),
      dict(char='qoshni1', x=940, y=1630, facing=-1, hold='carton', arms='hold', expr='happy', move=[[d0, [1500, 1630]], [d0 + 1.8, [940, 1630]]])]
shot(d0, S('nik'), 'hovlisuv', nb, [],
     cam((d0, 1.0, 540, 1150), (S('l6') - 0.1, 1.4, 300, 1240), (E('l6'), 1.4, 300, 1240), (S('l7') - 0.1, 1.4, 520, 1240), (E('l7'), 1.4, 520, 1240),
         (S('l8'), 1.0, 540, 1150), (E('xar'), 1.0, 540, 1150)),
     bgo={"flood": 0.5}, fade_in=0.15,
     ov=[RAIN(d0, S('nik'), 0.6),
         {"type": "rules3", "t0": S('xar') - 0.2, "t1": E('xar'), "y": 110, "title": "TO'Y XARITASI",
          "items": ["Bizning hovli: kelin va yaqinlar", "Muqaddas opaning ayvoni: erkaklar", "Hasan tog'aning hovlisi: ayollar", "Qo'shnining oshxonasi: osh"],
          "times": [0.2, 0.9, 1.6, 2.3]}])
# ---------------- NIKOH at the mosque
k0 = S('nik')
shot(k0, S('toy'), 'masjid_tash',
     [dict(char='bekzod', x=90, y=1630, facing=1, expr='happy', arms='rest'),
      dict(char='rustam', x=280, y=1630, facing=1, hold='tasbeh', expr=[[k0, 'proud'], [S('l9') + 6, 'crying'], [E('n1out'), 'happy']], arms=[[k0, 'rest'], [S('l9') + 6, 'chest']]),
      dict(char='jahongir', x=500, y=1630, facing=1, expr=[[k0, 'shy'], [E('n1out') - 0.5, 'happy']], arms='chest'),
      dict(char='domla', x=780, y=1630, facing=-1, expr='warm', arms=[[k0, 'raise'], [S('l9'), 'rest']])],
     [], cam((k0, 1.0, 450, 1150), (S('l9'), 1.0, 450, 1150)), bgo=DAY, fade_in=0.2,
     ov=[cap(k0 + 0.05, k0 + 1.5, "Nikoh · masjid"), dark(0.45),
         nur(S('l9') - 0.2, E('n1out'), "QUR'ONI KARIM",
             "“Va sizlarga sokinlik topishingiz uchun o'zingizdan juftlar yaratganligi va oralaringizda sevgi va marhamatni solib qo'ygani (ham) Uning oyat-belgilaridandir. Albatta, bunda tafakkur qiladigan qavmlar uchun oyat-belgilar bordir.”",
             "Rum surasi, 21-oyat · Muhammad Sodiq Muhammad Yusuf tarjimasi", size=44, y=640)])
# ---------------- THE WEDDING: rain stopped, lights on
w0 = S('toy')
guests = [dict(char='buvi', x=110, y=1630, facing=1, expr=[[w0, 'happy'], [S('l11'), 'laughing'], [E('l11'), 'happy']], arms=[[w0, 'rest'], [S('l11'), 'cheer'], [E('l11'), 'rest']]),
          dict(char='gulnora', x=300, y=1630, facing=1, expr='happy', arms='chest'),
          dict(char='shahzoda', x=560, y=1630, facing=1, expr=[[w0, 'shy'], [S('l10'), 'happy']], arms='chest', turn=[[w0, 0.6]]),
          dict(char='jahongir', x=780, y=1630, facing=-1, expr=[[w0, 'happy'], [S('l10') + 2.0, 'laughing'], [E('l10'), 'happy']], arms='rest')]
shot(w0, S('mic'), 'hovlitamir', guests, [],
     cam((w0, 1.0, 450, 1120), (S('l10') - 0.1, 1.4, 660, 1240), (E('l10'), 1.4, 660, 1240), (S('l11') - 0.1, 1.4, 180, 1240), (E('p11'), 1.4, 180, 1240)),
     bgo=LIT, fade_in=0.25, ov=[cap(w0 + 0.05, w0 + 1.4, "Kechqurun · to'y")])
# ---------------- CLIFF: Muqaddas opa takes the microphone
m0 = S('mic')
shot(m0, E('hold'), 'hovlitamir',
     [dict(char='rustam', x=110, y=1630, facing=1, expr=[[m0, 'happy'], [S('l12') + 1.5, 'worried']], arms='rest', turn=[[m0, 0.6]]),
      dict(char='gulnora', x=290, y=1630, facing=1, expr=[[m0, 'happy'], [S('l12') + 1.5, 'scared']], arms=[[m0, 'rest'], [S('l13'), 'chest']], turn=[[m0, 0.6]]),
      dict(char='muqaddas', x=560, y=1630, facing=1, hold='mic', arms='mic', expr=[[m0, 'serious'], [S('l13'), 'shy']], turn=[[m0, 0]]),
      dict(char='bekzod', x=800, y=1630, facing=-1, expr=[[m0, 'happy'], [S('l12') + 1.5, 'worried']], arms='rest'),
      dict(char='hasan', x=990, y=1630, facing=-1, expr=[[m0, 'laughing'], [S('l12') + 1.5, 'surprised']], arms='rest')],
     [], cam((m0, 1.0, 540, 1120), (S('l13') - 0.2, 1.35, 560, 1220), (S('frz'), 1.5, 560, 1240), (E('hold'), 1.5, 560, 1240)),
     bgo=LIT, fade_in=0.15,
     ov=[{"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 20-qism · keyingisi: final",
          "lines": ["Muqaddas opa nima deydi", "deb o'ylaysiz?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'rustam', 'gulnora', 'shahzoda', 'buvi', 'muqaddas', 'hasan', 'sardor', 'qoshni1', 'domla', 'jahongir']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 20-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
