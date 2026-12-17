"""Builds episode.json for Odamlar nima deydi ep8 "Arzon usta" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep8'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 1.7), ('l', 'l1', 0), ('l', 'l2', 0.2), ('p', 'hend', 0.5), ('p', 'cnt', 1.8),
       ('p', 'call', 2.1), ('l', 'l3', 0), ('l', 'l4', 0.3), ('l', 'l5', 0.3), ('l', 'l6', 0.2), ('l', 'l7', 0.3),
       ('p', 'sum', 1.1), ('l', 'l8', 0.1), ('p', 'p8', 0.4), ('l', 'l9', 0.3), ('p', 'rul', 1.0),
       ('p', 'mas', 0.6), ('l', 'l10', 0), ('l', 'l11', 0.3), ('p', 'sm', 1.4), ('l', 'l12', 0.2),
       ('p', 'n1in', 0.5), ('l', 'l13', 0), ('p', 'n1out', 1.0),
       ('p', 'dok', 0.7), ('l', 'l14', 0), ('p', 'dok2', 1.4),
       ('p', 'mont', 4.4), ('l', 'l15', 0.1), ('p', 'p15', 0.5),
       ('p', 'jav', 0.5), ('l', 'l16', 0), ('p', 'drop', 1.5), ('p', 'til', 4.0), ('p', 'cnt2', 2.2),
       ('p', 'frz', 0.8), ('l', 'l17', 0.1), ('p', 'hold', 0.6), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l13",)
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

# ================= HOOK: plaster falls on the osh
FY = 1500
DPOS = {'buvi': 110, 'gulnora': 330, 'madina': 545, 'bekzod': 760, 'rustam': 980}


def fam(over, skip=()):
    out = []
    for c, x in DPOS.items():
        if c in skip:
            continue
        a = dict(char=c, x=x, y=FY, scale=0.62, facing=1 if x < 540 else -1, floor=True, expr='neutral')
        if c == 'rustam':
            a.update(dict(floor=False, scale=0.72, y=1560))
        a.update(over.get(c, {}))
        out.append(a)
    return out


h0 = S('h0')
CR, FALL = 0.25, 0.85          # crack / fall times inside the shot
IMP = h0 + FALL + 0.45
xon = [dict(type='xontaxta', x=500, y=1660, w=1000)]
HK = {c: dict(expr=[[h0, 'happy'], [h0 + CR + 0.1, 'surprised'], [IMP + 0.4, 'ashamed']]) for c in DPOS}
HK['rustam'].update(pose='sit', expr=[[h0, 'happy'], [h0 + CR + 0.1, 'surprised'], [IMP + 0.4, 'angry']])
HK['buvi'].update(hold='tasbeh', arms='lap', expr=[[h0, 'happy'], [h0 + CR + 0.1, 'surprised'], [IMP + 0.3, 'tired'],
                                                    [S('l2') + 0.6, 'laughing']])
HK['bekzod'].update(expr=[[h0, 'happy'], [h0 + CR + 0.1, 'surprised'], [IMP + 0.4, 'ashamed'], [S('l1') + 3.5, 'smirk']])
shot(h0, E('hend'), 'dining', fam(HK),
     xon + [dict(type='lagan', x=620, y=1528, white_t=FALL + 0.45),
            dict(type='shift', x=540, y=200, state='old', crack_t=CR, fall_t=FALL, tx=620, ty=1490)],
     cam((h0, 1.0, 540, 960), (h0 + FALL + 0.4, 1.0, 540, 960), (IMP + 0.1, 1.06, 545, 970), (IMP + 0.3, 1.0, 540, 960),
         (IMP + 1.6, 1.0, 540, 960), (IMP + 2.6, 1.3, 560, 1230), (S('l2') - 0.3, 1.3, 560, 1230),
         (S('l2'), 1.35, 420, 1300), (E('hend'), 1.35, 420, 1300)),
     ov=[{"type": "dust", "t0": IMP, "t1": E('hend'), "x": 620, "y": 1480}])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "69 000 000", "roll": 0.4, "big": True, "y": 480},
         {"type": "counter3", "t0": c0 + 0.3, "t1": E('cnt'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "?", "roll": 0.4, "y": 1000, "color": "#ffc94a"},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "8-qism · Arzon usta"}])

# ================= PAIN: the cheap usta does not answer; the sum
p0 = S('call')
OLD = [dict(type='shift', x=540, y=200, state='old', fall_t=-5, tx=620)]
PF = {'rustam': dict(pose='stand', hold=[[p0, 'phone'], [E('l3'), None]], arms=[[p0, 'phone'], [E('l3'), 'hips']],
                     expr=[[p0, 'worried'], [S('call') + 1.7, 'angry'], [S('l3') + 3.0, 'ashamed'], [E('l3'), 'serious'],
                           [S('l7'), 'ashamed']]),
      'gulnora': dict(expr=[[p0, 'serious'], [S('l4'), 'smirk'], [E('l4'), 'serious']]),
      'madina': dict(expr=[[p0, 'worried'], [S('l8'), 'warm']]),
      'bekzod': dict(hold=[[p0, None], [S('l5'), 'daftar']], arms=[[p0, 'lap'], [S('l5'), 'read']],
                     expr=[[p0, 'thinking'], [S('l5'), 'warm'], [S('l7'), 'serious']],
                     turn=[[p0, 0.5], [S('l5'), 0.8]]),
      'buvi': dict(hold='tasbeh', arms='lap', expr=[[p0, 'tired'], [S('l8') - 0.2, 'smirk']])}
pk = [(p0, 1.45, DPOS['rustam'] - 120, 1220), (E('l3'), 1.45, DPOS['rustam'] - 120, 1220),
      (S('l4') - 0.1, 1.6, DPOS['gulnora'] + 20, 1300), (E('l4'), 1.6, DPOS['gulnora'] + 20, 1300),
      (S('l5') - 0.1, 1.35, 820, 1280), (E('l7'), 1.35, 820, 1280),
      (S('l8') - 0.1, 1.6, DPOS['buvi'] + 100, 1300), (E('p8'), 1.6, DPOS['buvi'] + 100, 1300)]
shot(p0, E('p8'), 'dining', fam(PF), xon + OLD, cam(*pk),
     ov=[{"type": "ustacall", "t0": p0 + 0.1, "t1": S('l3') + 0.6, "fail": 1.4},
         {"type": "tamir", "t0": E('l5') - 0.2, "t1": E('p8'), "y": 130,
          "times": [S('l6') - E('l5') + 0.6, S('l7') - E('l5') + 1.2, E('l7') - E('l5') + 0.2]}], fade_in=0.15)

# ================= SOLUTION: three rules
r0 = S('l9') - 0.3
LT = E('l9') - S('l9')
shot(r0, E('rul'), 'dining', fam({'bekzod': dict(hold='daftar', arms='read', expr=[[r0, 'serious'], [S('l9') + 1.5, 'proud']]),
                                  'rustam': dict(pose='stand', expr='ashamed', arms='hips'),
                                  'gulnora': dict(expr='warm'), 'madina': dict(expr='happy'),
                                  'buvi': dict(hold='tasbeh', arms='lap', expr='warm')}),
     xon + OLD, cam((r0, 1.35, 760, 1300), (E('rul'), 1.35, 760, 1300)),
     ov=[{"type": "rules3", "t0": S('l9'), "t1": E('rul'), "y": 110, "title": "3 QOIDA",
          "items": ["To'g'ri material", "Yozma smeta", "Ustaning eski ishini ko'ring"],
          "times": [0.24 * LT, 0.43 * LT, 0.66 * LT]}])

# ================= MASJID: Botir usta, the smeta, the hadith
m0 = S('mas')
MAS = [dict(char='bekzod', x=330, y=1640, facing=1,
            expr=[[m0, 'warm'], [S('l11'), 'thinking'], [S('l12'), 'warm'], [S('n1out'), 'happy']],
            gesture=[[E('l11') + 0.3, 'nod']]),
       dict(char='botir', x=720, y=1640, facing=-1, hold=[[m0, None], [S('l11') + 3.5, 'list']],
            arms=[[m0, 'rest'], [S('l11'), 'point'], [S('l11') + 3.5, 'give'], [S('l12'), 'chest']],
            expr=[[m0, 'warm'], [S('l12'), 'serious'], [E('l12'), 'warm']],
            move=[[m0, [1300, 1640]], [S('l10') + 1.8, [720, 1640]]])]
mk = cam((m0, 1.0, 540, 1150), (S('l10') + 2.5, 1.0, 540, 1150), (S('l11') - 0.1, 1.3, 600, 1250),
         (S('l11') + 1.6, 1.3, 600, 1250), (S('l11') + 2.2, 1.0, 540, 1150), (E('sm'), 1.0, 540, 1150),
         (S('l12') + 0.1, 1.3, 600, 1250), (E('l12'), 1.3, 600, 1250))
shot(m0, S('n1in'), 'masjid_tash', MAS, [], mk, bgo={"mode": "day"},
     ov=[cap(m0 + 0.1, m0 + 1.6, "Masjid oldi"),
         {"type": "smeta2", "t0": S('l11') + 2.2, "t1": E('sm'), "y": 110}], fade_in=0.2)
shot(S('n1in'), E('n1out'), 'masjid_tash', MAS, [], cam((0, 1.3, 600, 1250)), bgo={"mode": "day"},
     ov=[dark(0.5), nur(S('n1in'), E('n1out'), "HADIS", "“Kim bizni aldasa, u bizdan emas.”",
                        "Abu Hurayra (r.a.) rivoyati · Imom Muslim", pre="Payg'ambarimiz alayhissalom aytganlar:", size=58)])

# ================= SHOP (ad slot, brandless)
d0 = S('dok')
shot(d0, E('dok2'), 'qurilish',
     [dict(char='botir', x=330, y=1640, facing=1, arms=[[d0, 'table'], [S('l14'), 'point']], expr='serious'),
      dict(char='bekzod', x=760, y=1640, facing=-1, hold='list', arms='read',
           expr=[[d0, 'thinking'], [S('l14'), 'serious'], [S('l14') + 3.5, 'proud']], gesture=[[E('l14') + 0.2, 'nod']])],
     [dict(type='gips_stack', x=430, y=1700, n=9)],
     cam((d0, 1.0, 540, 1100), (S('l14') - 0.1, 1.25, 620, 1200), (E('dok2'), 1.3, 620, 1200)), fade_in=0.15,
     ov=[cap(d0 + 0.1, d0 + 1.4, "Qurilish do'koni")])

# ================= MONTAGE: two days of repair
t0 = S('mont')
mt = [t0, t0 + 1.1, t0 + 2.2, t0 + 3.3, E('p15')]
REP = [dict(type='shift', x=540, y=200, state='repair')]
shot(mt[0], mt[1], 'dining',
     [dict(char='botir', x=420, y=1640, facing=1, hold='reyka', arms='cheer', expr='serious'),
      dict(char='bekzod', x=760, y=1640, facing=-1, hold='gips', arms='cheer', expr='serious')],
     REP + [dict(type='stremyanka', x=560, y=1700)], cam((mt[0], 1.0, 540, 960)),
     ov=[cap(mt[0] + 0.05, mt[2], "Ikki kun")])
shot(mt[1], mt[2], 'dining',
     [dict(char='madina', x=360, y=1640, facing=1, hold='broom', arms='broom', expr='happy'),
      dict(char='gulnora', x=760, y=1640, facing=-1, hold='tea', arms='give', expr='warm')],
     REP, cam((mt[1], 1.1, 540, 1050)))
shot(mt[2], mt[3], 'dining',
     [dict(char='botir', x=540, y=1640, facing=1, hold='valik', arms='cheer', expr='happy')],
     [dict(type='shift', x=540, y=200, state='new'), dict(type='stremyanka', x=720, y=1700)], cam((mt[2], 1.0, 540, 960)))
NEW = [dict(type='shift', x=540, y=200, state='new')]
shot(mt[3], mt[4], 'dining',
     [dict(char='buvi', x=330, y=1640, facing=1, hold='tasbeh', arms='lap',
           expr=[[mt[3], 'happy'], [S('l15') + 1.5, 'laughing']]),
      dict(char='gulnora', x=620, y=1640, facing=-1, expr='happy'),
      dict(char='madina', x=840, y=1630, scale=0.95, facing=-1, expr='happy', arms=[[mt[3], 'rest'], [E('l15'), 'chest']])],
     NEW, cam((mt[3], 1.0, 540, 960), (S('l15'), 1.15, 450, 1050), (E('p15'), 1.15, 450, 1050)))

# ================= CLIFFHANGER: the shelf, the receipt
j0 = S('jav')
SL = S('l16') - 0.2 - j0          # shelf starts moving just before Rustam's shout
DROP = SL + 0.6
PICK = j0 + DROP + 0.9
shot(j0, E('drop'), 'dining',
     [dict(char='rustam', x=160, y=1640, facing=1, arms=[[j0, 'rest'], [S('l16'), 'point']],
           expr=[[j0, 'neutral'], [S('l16') - 0.1, 'scared']], move=[[j0, [-200, 1640]], [S('l16') - 0.1, [160, 1640]]]),
      dict(char='bekzod', x=620, y=1640, facing=1, arms=[[j0, 'give'], [j0 + DROP + 0.2, 'rest']],
           hold=[[j0, None], [PICK, 'qogoz']], expr=[[j0, 'serious'], [j0 + DROP + 0.3, 'surprised']],
           turn=[[j0, 0], [S('l16'), -0.6], [j0 + DROP, 0.4]])],
     NEW + [dict(type='javon', x=880, y=1700, slide_t=SL, drop_t=DROP, pick_t=PICK - j0)],
     cam((j0, 1.0, 540, 960), (E('l16'), 1.0, 540, 960), (E('l16') + 0.5, 1.25, 680, 1200), (E('drop'), 1.3, 680, 1200)))
shot(S('til'), E('til'), 'dining',
     [dict(char='bekzod', x=620, y=1640, facing=1, hold='qogoz', arms='read', expr=[[S('til'), 'thinking'],
                                                                                   [S('til') + 2.0, 'surprised']])],
     NEW + [dict(type='javon', x=880, y=1700, slide_t=-5)], cam((0, 1.4, 640, 1250)),
     ov=[{"type": "tilxat", "t0": S('til'), "t1": E('til') + 0.05, "y": 760}])
k0 = S('cnt2')
shot(k0, E('cnt2'), 'black',
     ov=[{"type": "counter3", "t0": k0, "t1": k0 + 0.7, "value": "69 000 000", "big": True, "y": 700},
         {"type": "counter3", "t0": k0 + 0.7, "t1": E('cnt2'), "value": "89 000 000", "roll": 0.35, "big": True, "y": 700,
          "extra": "+20 000 000", "extra_t": 0.4, "shake": 6, "shake_t": 0.35},
         {"type": "flash", "t0": k0 + 0.7, "t1": k0 + 0.85, "a": 0.25}])
f0 = S('frz')
shot(f0, E('hold'), 'dining',
     [dict(char='rustam', x=200, y=1640, facing=1, arms='rest', expr=[[f0, 'scared'], [f0 + 0.6, 'ashamed']]),
      dict(char='bekzod', x=640, y=1640, facing=-1, hold='qogoz', arms='give',
           expr=[[f0, 'surprised'], [f0 + 0.5, 'sad']], turn=[[f0, 0.2], [f0 + 0.5, 0.8]])],
     NEW + [dict(type='javon', x=880, y=1700, slide_t=-5)],
     cam((f0, 1.0, 520, 1100), (f0 + 0.8, 1.25, 420, 1200), (E('hold'), 1.3, 420, 1200)),
     ov=[{"type": "freeze", "t0": S('l17') - 0.1, "t1": E('hold')},
         {"type": "flash", "t0": S('l17') - 0.1, "t1": S('l17') + 0.05, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 8-qism",
          "lines": ["Siz ham arzon usta", "bilan kuyganmisiz?", "Izohda yozing!"]}])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'buvi', 'domla', 'botir']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 8-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
