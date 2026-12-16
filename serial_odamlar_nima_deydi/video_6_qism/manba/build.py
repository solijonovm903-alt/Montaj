"""Builds episode.json for Odamlar nima deydi ep6 "Muqaddas opa" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep6'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.4), ('l', 'l1', 0), ('p', 'likes', 0.9), ('p', 'flip', 0.7), ('l', 'l2', 0), ('p', 'cnt', 1.8),
       # street
       ('p', 'st', 1.4), ('l', 'l3', 0), ('l', 'l4', 0.4), ('p', 'stend', 1.0),
       # night kitchen
       ('p', 'kn', 1.4), ('l', 'l5', 0), ('l', 'l6', 0.3), ('l', 'l7', 0.5), ('l', 'l8', 0.3),
       ('l', 'l9', 0.5), ('l', 'l10', 0.4), ('l', 'l11', 0.4), ('l', 'l12', 0.5), ('l', 'l13', 0.3),
       ('l', 'l14', 0.4), ('p', 'nurin', 0.6), ('l', 'l15', 0), ('p', 'nurout', 1.0),
       ('p', 'write', 0.8), ('l', 'l16', 0), ('l', 'l17', 0.5), ('p', 'tear', 0.6), ('l', 'l18', 0.3), ('l', 'l19', 0.4),
       ('p', 'calm', 0.8),
       # bazaar cliff
       ('p', 'bz', 0.6), ('l', 'l20', 0), ('p', 'walk', 0.4), ('l', 'l21', 0), ('p', 'see', 1.4), ('p', 'frz', 0.4),
       ('l', 'l22', 0), ('p', 'hold', 0.6), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ('l15',)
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

# ================= HOOK: the Instagram post, then Gulnora turns the phone face down
h0 = S('h0')
shot(h0, E('l2') + 0.3, 'kitchen3',
     [dict(char='gulnora', x=300, y=1540, pose='sit', facing=1, hold=[[h0, 'phone'], [E('l2') - 0.8, None]],
           arms=[[h0, 'phone'], [E('l2') - 0.8, 'lap']],
           expr=[[h0, 'surprised'], [S('flip'), 'sad'], [S('l2') + 1.6, 'ashamed']])],
     [dict(type='kitchen_table', x=420, y=1640, w=560, items=['tea', 'daftar'])],
     cam((h0, 1.0, 540, 1100), (S('flip'), 1.0, 540, 1100), (S('l2') - 0.1, 1.7, 360, 1150), (E('l2') + 0.3, 1.75, 360, 1150)),
     bgo=DAYK,
     ov=[{"type": "instacar", "t0": h0, "t1": E('flip'), "flip": S('flip') - h0},
         cap(S('l2'), S('l2') + 1.0, "Ertalab")])
c0 = E('l2') + 0.3
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "72 000 000", "roll": 0.4, "big": True, "y": 480},
         {"type": "counter3", "t0": c0 + 0.3, "t1": E('cnt'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "?", "roll": 0.4, "y": 1000, "color": "#ffc94a"},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "6-qism · Muqaddas opa"}])

# ================= STREET: whispers, Muqaddas brags with the car keys
s0 = S('st')
SP = dict(qoshni2=120, qoshni4=290, gulnora=600, muqaddas=860)
street = [
    dict(char='qoshni2', x=SP['qoshni2'], y=1540, scale=0.9, facing=1,
         expr=[[s0, 'smirk'], [S('l3'), 'neutral']], turn=[[s0, 0.6]], gesture=[[s0 + 0.4, 'nod'], [S('l4'), 'nod']]),
    dict(char='qoshni4', x=SP['qoshni4'], y=1550, scale=0.9, facing=-1,
         expr=[[s0, 'smirk'], [S('l4'), 'smirk']], arms=[[s0, 'chest'], [S('l3'), 'rest']], turn=[[s0, 0.6]]),
    dict(char='gulnora', x=SP['gulnora'], y=1620, facing=1, hold='non', arms='hold',
         expr=[[s0, 'neutral'], [s0 + 0.8, 'ashamed'], [S('l3') + 0.4, 'surprised'], [S('l3') + 2.5, 'ashamed'],
               [S('l4'), 'serious'], [S('stend'), 'sad']],
         move=[[s0, [-250, 1620]], [s0 + 1.2, [SP['gulnora'], 1620]]]),
    dict(char='muqaddas', x=SP['muqaddas'], y=1620, facing=-1, hold='kalit', arms='give',
         expr=[[s0, 'happy'], [S('l3') + 1.5, 'warm'], [S('l3') + 4.6, 'proud'], [S('l4'), 'smirk']],
         move=[[s0, [1350, 1620]], [S('l3') - 0.6, [1350, 1620]], [S('l3') + 0.4, [SP['muqaddas'], 1620]]],
         gesture=[[S('l3') + 5.0, 'nod']])]
sk = [(s0, 1.0, 540, 1150), (S('l3') - 0.2, 1.0, 600, 1150), (S('l3') + 1.0, 1.35, 760, 1220),
      (E('l3'), 1.35, 760, 1220), (S('l4') - 0.1, 1.5, SP['gulnora'], 1230), (E('l4'), 1.5, SP['gulnora'], 1230),
      (S('stend') + 0.2, 1.0, 540, 1150), (E('stend'), 1.0, 540, 1150)]
shot(s0, E('stend'), 'darvoza2', street, [], cam(*sk), bgo={"mode": "day"},
     ov=[cap(s0 + 0.1, s0 + 1.1, "Ko'cha")], fade_in=0.2)

# ================= NIGHT KITCHEN: tears, three rules, the hadith, the gratitude page
k0 = S('kn')
KP = dict(gulnora=260, madina=620, buvi=900)
tab = [dict(type='kitchen_table', x=380, y=1640, w=560, items=['tea', 'daftar_open'])]


def kit(over, skip=()):
    base = [dict(char='gulnora', x=KP['gulnora'], y=1540, pose='sit', facing=1),
            dict(char='madina', x=KP['madina'], y=1580, scale=0.95, facing=-1),
            dict(char='buvi', x=KP['buvi'], y=1580, facing=-1)]
    out = []
    for a in base:
        if a['char'] in skip:
            continue
        a.update(over.get(a['char'], {}))
        out.append(a)
    return out


KG = {'gulnora': dict(expr=[[k0, 'crying'], [S('l7'), 'sad'], [S('l9'), 'neutral'], [S('l10'), 'thinking'],
                            [S('l12'), 'tired'], [S('l13'), 'warm']],
                      arms=[[k0, 'forehead'], [S('l5'), 'lap'], [S('l9'), 'lap']], turn=[[k0, 0.3], [S('l7'), 0.7]]),
      'madina': dict(expr=[[k0, 'worried'], [S('l7'), 'warm'], [S('l9'), 'serious'], [S('l11'), 'warm'], [S('l13'), 'happy']],
                     move=[[k0, [1300, 1580]], [k0 + 1.2, [KP['madina'], 1580]]],
                     arms=[[k0, 'rest'], [S('l9') + 0.3, 'point'], [S('l9') + 2.0, 'rest'], [S('l10') + 0.3, 'point'],
                           [S('l10') + 2.0, 'chest'], [E('l10'), 'rest'], [S('l11') + 0.3, 'point'], [E('l11'), 'rest']])}
kk = [(k0, 1.0, 540, 1100), (S('l5') - 0.1, 1.6, KP['gulnora'] + 40, 1180), (E('l6'), 1.6, KP['gulnora'] + 40, 1180)]
kk = follow(kk, [('l7', 'madina'), ('l8', 'gulnora')], {'madina': KP['madina'] - 40, 'gulnora': KP['gulnora'] + 40}, 1.6, 1180)
kk += [(S('l9') - 0.1, 1.2, 440, 1200), (E('l13'), 1.2, 440, 1200),
       (S('l14') - 0.1, 1.55, KP['madina'] - 40, 1180), (E('l14'), 1.55, KP['madina'] - 40, 1180)]
RULES = {"type": "rules3", "t0": S('l9') - 0.1, "t1": E('l13') + 0.2, "y": 110,
         "times": [0.4, S('l10') - S('l9') + 0.4, S('l11') - S('l9') + 0.4]}
shot(k0, S('nurin'), 'kitchen3', kit(KG, skip=('buvi',)), tab, cam(*kk), bgo=NIGHTK,
     ov=[cap(k0 + 0.1, k0 + 1.1, "Kechasi"), RULES], fade_in=0.2)
shot(S('nurin'), E('nurout'), 'kitchen3', kit({'gulnora': dict(expr='thinking', arms='lap'),
                                               'madina': dict(expr='warm')}, skip=('buvi',)), tab,
     cam((0, 1.2, 440, 1200)), bgo=NIGHTK,
     ov=[dark(0.45), nur(S('nurin'), E('nurout'), "HADIS",
                         "“O'zingizdan pastdagilarga qarang, o'zingizdan yuqoridagilarga qaramang. Bu Allohning sizlarga bergan ne'matini kamsitmasligingiz uchun loyiqroqdir.”",
                         "Abu Hurayra (r.a.) rivoyati · Imom Muslim", size=48, y=680, pre="Payg'ambarimiz alayhissalom aytganlar:")])
w0 = S('write')
l16 = S('l16') - w0
KW = {'gulnora': dict(expr=[[w0, 'thinking'], [S('l16') + 2.0, 'warm'], [S('l17'), 'crying'], [S('l18'), 'surprised'],
                            [S('l19'), 'warm']],
                      hold=[[w0, 'daftar'], [S('l18'), None]], arms=[[w0, 'read'], [S('l18'), 'lap']],
                      turn=[[w0, 0.3], [S('l18'), 0.3], [S('l18') + 0.3, 0.8]]),
      'madina': dict(expr=[[w0, 'warm'], [S('l17'), 'shy'], [S('l18'), 'happy']]),
      'buvi': dict(hold='tasbeh', arms='lap', expr=[[w0, 'warm'], [S('l18'), 'smirk'], [S('l19') + 1.5, 'proud']],
                   move=[[w0, [1350, 1580]], [S('l18') - 1.2, [1350, 1580]], [S('l18') - 0.2, [KP['buvi'], 1580]]])}
wk = [(w0, 1.2, 440, 1200), (S('l17') - 0.1, 1.2, 440, 1200), (S('l17') + 0.3, 1.6, 400, 1180), (E('tear'), 1.6, 400, 1180),
      (S('l18') - 0.1, 1.5, KP['buvi'] - 60, 1180), (E('l18'), 1.5, KP['buvi'] - 60, 1180),
      (S('l19') - 0.1, 1.6, KP['gulnora'] + 40, 1180), (E('calm'), 1.5, KP['gulnora'] + 60, 1180)]
shot(w0, E('calm'), 'kitchen3', kit(KW), tab, cam(*wk), bgo=NIGHTK,
     ov=[{"type": "shukr", "t0": w0 + 0.1, "t1": E('l17') + 0.6, "y": 150,
          "times": [l16 - 0.1, l16 + 2.2, S('l17') - w0 - 0.2]}])

# ================= BAZAAR CLIFF: Muqaddas hands her gold to the pawn shop
b0 = S('bz')
BP = dict(gulnora=230, muqaddas=820)
bz = [dict(char='gulnora', x=BP['gulnora'], y=1640, facing=1, hold='sumka', arms='hold',
           expr=[[b0, 'warm'], [S('l21') - 0.3, 'surprised'], [S('see'), 'surprised'], [S('see') + 0.6, 'scared']],
           move=[[b0, [-250, 1640]], [b0 + 0.3, [-250, 1640]], [S('walk'), [BP['gulnora'], 1640]]]),
      dict(char='muqaddas', x=BP['muqaddas'], y=1640, facing=-1,
           hold=[[b0, 'tilla'], [S('see') + 0.4, None]], arms=[[b0, 'give'], [S('see') + 0.4, 'chest']],
           expr=[[b0, 'worried'], [S('l21'), 'ashamed'], [S('see') + 0.3, 'scared']],
           turn=[[b0, 0.2], [S('see'), 0.2], [S('see') + 0.3, 0.9]])]
bk = [(b0, 1.0, 540, 1150), (S('walk'), 1.0, 540, 1150), (S('l21') - 0.1, 1.5, 700, 1180), (E('l21'), 1.55, 700, 1180),
      (S('see') + 0.2, 1.0, 540, 1150), (E('see'), 1.0, 540, 1150), (S('frz'), 1.08, 540, 1160), (E('hold'), 1.1, 540, 1160)]
shot(b0, E('hold'), 'bozor', bz, [], cam(*bk),
     ov=[cap(b0 + 0.1, b0 + 1.1, "Bozor"),
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}], fade_in=0.2)
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 6-qism",
          "lines": ["Gulnora opa o'rnida", "siz nima qilardingiz?", "Izohda yozing!"]}])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'shahzoda', 'buvi', 'domla',
                                         'muqaddas', 'qoshni2', 'qoshni4']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 6-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
