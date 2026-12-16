"""Builds episode.json for Odamlar nima deydi ep7 "Uyat ish yo'q" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep7'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.4), ('l', 'l1', 0), ('p', 'hstop', 0.6), ('p', 'cnt', 1.8),
       ('p', 'st', 1.0), ('l', 'l2', 0), ('l', 'l3', 0.3), ('p', 'stend', 0.8),
       ('p', 'din', 0.8), ('l', 'l4', 0), ('l', 'l5', 0.3), ('l', 'l6', 0.3), ('p', 'der', 1.4),
       ('p', 'ay', 0.6), ('l', 'l7', 0),
       ('l', 'l8', 0.5), ('l', 'l9', 0.3), ('p', 'n1in', 0.5), ('l', 'l10', 0), ('p', 'n1out', 0.8),
       ('l', 'l11', 0.2), ('p', 'n2in', 0.5), ('l', 'l12', 0), ('p', 'n2out', 0.8), ('l', 'l13', 0.2),
       ('p', 'enter', 0.8), ('l', 'l14', 0), ('l', 'l15', 0.3), ('l', 'l16', 0.3), ('p', 'rus', 1.8),
       ('p', 'mont', 0.3), ('l', 'l17', 0), ('p', 'mont2', 1.6), ('p', 'kir', 3.3), ('p', 'cnt2', 1.4), ('l', 'l18', 0),
       ('p', 'gate', 1.6), ('l', 'l19', 0), ('p', 'open', 1.3), ('l', 'l20', 0), ('p', 'frz', 0.4), ('l', 'l21', 0),
       ('p', 'hold', 0.6), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l10", "l12")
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
snow = lambda t0, t1: {"type": "snow", "t0": round(t0, 3), "t1": round(t1, 3)}
NIGHTK = {"mode": "eve", "plan": True}
DAYK = {"mode": "day", "plan": True}
GATE = [dict(type='carsnow', x=230, y=1560, scale=0.5)]

# ================= HOOK: night, snow, the order to Muqaddas opa's gate
h0 = S('h0')
shot(h0, E('hstop'), 'muqgate',
     [dict(char='bekzod', x=420, y=1640, facing=1, hold='kbag', arms='hold',
           expr=[[h0, 'neutral'], [S('l1') + 1.0, 'worried'], [S('l1') + 4.5, 'surprised']],
           move=[[h0, [-150, 1640]], [S('l1') + 3.5, [420, 1640]]])],
     GATE + [dict(type='eshik', x=700, y=1700)],
     cam((h0, 1.0, 540, 1150), (S('l1') + 3.8, 1.0, 540, 1150), (S('l1') + 4.6, 1.5, 520, 1150),
         (E('hstop'), 1.55, 520, 1150)),
     ov=[snow(h0, E('hstop')), {"type": "order", "t0": h0 + 0.3, "t1": S('l1') + 3.6}])
c0 = E('hstop')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "72 000 000", "roll": 0.4, "big": True, "y": 480},
         {"type": "counter3", "t0": c0 + 0.3, "t1": E('cnt'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "?", "roll": 0.4, "y": 1000, "color": "#ffc94a"},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "7-qism · Uyat ish yo'q"}])

# ================= OPENING: Gulnora does not spread the rumour
s0 = S('st')
shot(s0, E('stend'), 'darvoza2',
     [dict(char='gulnora', x=380, y=1620, facing=1, hold='non', arms='hold',
           expr=[[s0, 'neutral'], [S('l2') + 1.0, 'serious'], [S('l3') + 2.0, 'warm'], [S('stend'), 'happy']],
           move=[[s0, [-250, 1620]], [s0 + 0.9, [380, 1620]]]),
      dict(char='qoshni3', x=720, y=1620, facing=-1,
           expr=[[s0, 'smirk'], [S('l3') + 1.0, 'surprised'], [S('l3') + 5.0, 'ashamed']],
           move=[[s0, [1300, 1620]], [S('l2') - 0.3, [720, 1620]]], gesture=[[E('l3') + 0.1, 'shake']])],
     [], cam((s0, 1.0, 540, 1150), (S('l2') - 0.1, 1.35, 600, 1220), (E('l2'), 1.35, 600, 1220),
             (S('l3') - 0.1, 1.45, 420, 1230), (E('l3'), 1.45, 420, 1230), (E('stend'), 1.3, 560, 1220)),
     bgo={"mode": "day"}, ov=[cap(s0 + 0.1, s0 + 1.3, "Uch hafta oldin")], fade_in=0.2)

# ================= PAIN: the sum, the father, the windows
p0 = S('din')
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


xon = [dict(type='xontaxta', x=500, y=1660, w=1000)]
PF = {'bekzod': dict(hold=[[p0, 'daftar'], [S('l5'), 'calc'], [E('l5'), None]], arms=[[p0, 'read'], [E('l5'), 'lap']],
                     expr=[[p0, 'serious'], [S('l4') + 4.0, 'worried'], [S('l5'), 'warm'], [S('l6') + 0.5, 'ashamed']],
                     turn=[[p0, 0.4], [S('l6'), 0.4], [S('l6') + 0.2, 0.9]]),
      'gulnora': dict(expr=[[p0, 'worried'], [S('l6'), 'scared']]),
      'madina': dict(expr=[[p0, 'serious'], [S('l5'), 'warm'], [S('l6'), 'worried']]),
      'buvi': dict(hold='tasbeh', arms='lap', expr=[[p0, 'tired'], [S('l6') + 1.0, 'serious']]),
      'rustam': dict(pose=[[p0, 'sit'], [S('l6') - 0.4, 'stand']], hold='tasbeh',
                     arms=[[p0, 'lap'], [S('l6'), 'point'], [E('l6') - 0.6, 'hips']],
                     expr=[[p0, 'serious'], [S('l5') + 1.0, 'angry']])}
pk = [(p0, 1.0, 540, 1180), (S('l4') - 0.1, 1.6, DPOS['bekzod'] - 40, 1300), (E('l5'), 1.6, DPOS['bekzod'] - 40, 1300),
      (S('l6') - 0.1, 1.5, DPOS['rustam'] - 80, 1220), (E('l6'), 1.55, DPOS['rustam'] - 80, 1220)]
shot(p0, S('der'), 'dining', fam(PF), xon, cam(*pk),
     ov=[cap(p0 + 0.1, p0 + 1.0, "Kechqurun"),
         {"type": "hisob", "t0": S('l4') + 0.2, "t1": E('l4') + 0.8, "y": 140, "times": [1.6, 3.0, 4.2]}], fade_in=0.2)
shot(S('der'), E('der'), 'black', ov=[{"type": "derazalar", "t0": S('der'), "t1": E('der')}])

a0 = S('ay')
AP = dict(bekzod=290, buvi=600, madina=730, gulnora=940)
ayv = [dict(char='bekzod', x=AP['bekzod'], y=1640, facing=1,
            hold=[[a0, 'phone'], [S('l8'), None]], arms=[[a0, 'phone'], [S('l8'), 'lap']],
            expr=[[a0, 'sad'], [S('l8') + 2.0, 'thinking'], [S('l13'), 'warm'], [S('l14'), 'happy'], [S('l16'), 'proud'],
                  [S('rus'), 'worried']],
            turn=[[a0, 0.2], [S('l8'), 0.2], [S('l8') + 0.3, 0.8], [S('rus'), 0.8], [S('rus') + 0.3, -0.6]]),
       dict(char='buvi', x=AP['buvi'], y=1630, facing=-1, hold='tasbeh', arms='lap',
            expr=[[a0, 'warm'], [S('l8'), 'serious'], [S('l8') + 3.5, 'warm'], [S('l13'), 'happy']],
            move=[[a0, [1300, 1630]], [S('l8') - 1.3, [1300, 1630]], [S('l8') - 0.1, [AP['buvi'], 1630]],
                  [S('enter'), [AP['buvi'], 1630]], [E('enter'), [500, 1630]]]),
       dict(char='madina', x=AP['madina'], y=1610, scale=0.95, facing=-1,
            expr=[[a0, 'warm'], [S('l14') + 1.5, 'happy']], arms=[[a0, 'rest'], [S('l14') + 2.2, 'chest'], [E('l14'), 'rest']],
            move=[[a0, [1400, 1610]], [S('enter'), [1400, 1610]], [E('enter') + 0.2, [AP['madina'], 1610]]]),
       dict(char='gulnora', x=AP['gulnora'], y=1600, facing=-1,
            expr=[[a0, 'happy'], [S('l15'), 'laughing'], [E('l15'), 'happy']],
            move=[[a0, [1500, 1600]], [S('enter') + 0.2, [1500, 1600]], [E('enter') + 0.5, [AP['gulnora'], 1600]]]),
       dict(char='rustam', x=110, y=1600, facing=-1, hold='tasbeh', arms='lap', expr='thinking',
            move=[[a0, [-300, 1600]], [S('rus'), [-300, 1600]], [S('rus') + 0.3, [110, 1600]], [E('rus') - 0.5, [110, 1600]],
                  [E('rus'), [-250, 1600]]])]
ak = [(a0, 1.3, 330, 1230), (S('l7'), 1.45, 310, 1240), (E('l7'), 1.45, 310, 1240),
      (S('l8') - 0.1, 1.3, 450, 1220), (E('l9'), 1.3, 450, 1220),
      (S('l11') - 0.1, 1.3, 450, 1220), (E('l11'), 1.3, 450, 1220), (S('l13') - 0.1, 1.3, 450, 1220),
      (E('l13'), 1.3, 450, 1220), (S('enter') + 0.3, 1.0, 540, 1150), (E('l16'), 1.0, 540, 1150),
      (S('rus') + 0.1, 1.35, 260, 1220), (E('rus'), 1.35, 260, 1220)]
ok = lambda t: t
AYV = {"mode": "eve"}
YOL = {"type": "yollar", "t0": S('l14') + 1.6, "t1": E('rus'), "y": 110, "title": "3 HALOL YO'L",
       "items": ["Kechki kuryerlik", "Onlayn dars (ingliz tili)", "Buyurtmaga somsa"],
       "times": [0.0, 1.2, S('l15') - S('l14') - 1.3], "foot": "Har so'm — qarzga!",
       "foot_t": S('l16') - S('l14') - 1.6 + 2.4}
TAP = []
shot(a0, S('n1in'), 'ayvon2', ayv, TAP, cam(*ak), bgo=AYV,
     ov=[{"type": "sinf", "t0": a0 + 0.1, "t1": E('l7') + 0.2}])
NUR = lambda t0, t1, label, body, src, pre=None, size=48: shot(
    t0, t1, 'ayvon2', ayv, TAP, cam((0, 1.3, 450, 1220)), bgo=AYV, ov=[dark(0.45), nur(t0, t1, label, body, src, size=size, pre=pre)])
NUR(S('n1in'), E('n1out'), "HADIS",
    "“Hech kim hech qachon o'z qo'l mehnatidan yeganidan yaxshiroq taom yemagan. Albatta, Allohning payg'ambari Dovud alayhissalom o'z qo'l mehnatidan yer edilar.”",
    "Miqdom ibn Ma'dikarib (r.a.) rivoyati · Imom Buxoriy", pre="Payg'ambarimiz alayhissalom aytganlar:", size=46)
shot(E('n1out'), S('n2in'), 'ayvon2', ayv, TAP, cam((0, 1.3, 450, 1220)), bgo=AYV)
NUR(S('n2in'), E('n2out'), "QUR'ONI KARIM", "“Alloh hech bir jonni toqatidan tashqari narsaga taklif qilmas.”",
    "Baqara surasi, 286-oyat · Muhammad Sodiq Muhammad Yusuf tarjimasi", size=54)
shot(E('n2out'), E('rus'), 'ayvon2', ayv, TAP, cam(*[k for k in ak if k[0] >= E('n2out') - 0.01] or [(E('n2out'), 1.3, 450, 1220)]),
     bgo=AYV, ov=[YOL])

# ================= MONTAGE: three weeks
m0 = S('mont')
mt = [m0, m0 + 2.2, m0 + 4.2, E('l17'), E('mont2')]
shot(mt[0], mt[1], 'darvoza', [dict(char='bekzod', x=430, y=1620, facing=1, hold='kbag', arms='hold', expr='warm',
                                    gesture=[[mt[0] + 1.0, 'nod']])], [], cam((mt[0], 1.2, 520, 1200)),
     ov=[snow(mt[0], mt[1]), cap(mt[0] + 0.05, mt[0] + 1.6, "Uch hafta"),
         {"type": "order", "t0": mt[0] + 0.2, "t1": mt[1], "scale": 0.5, "x": 640, "y": 230, "head": "YETKAZILDI",
          "addr": "Buyurtma #27", "sub": "Mijoz: Rahmat!"}])
shot(mt[1], mt[2], 'kitchen3', [dict(char='madina', x=330, y=1540, pose='sit', facing=1, arms='wave', expr='happy')],
     [dict(type='kitchen_table', x=520, y=1640, w=560, items=['tea']), dict(type='laptop', x=560, y=1345)],
     cam((mt[1], 1.25, 480, 1200)), bgo=NIGHTK)
shot(mt[2], mt[3], 'kitchen3',
     [dict(char='gulnora', x=360, y=1600, facing=1, hold='somsa_tray', arms='hold', expr='happy'),
      dict(char='buvi', x=720, y=1600, facing=-1, hold='tasbeh', arms='lap', expr='laughing')],
     [dict(type='steam', x=480, y=1100, sx=480, sy=1250)], cam((mt[2], 1.15, 540, 1180)), bgo=DAYK)
shot(mt[3], mt[4], 'kitchen3',
     [dict(char='rustam', x=330, y=1600, facing=1, hold='somsa1', arms='give',
           expr=[[mt[3], 'neutral'], [mt[3] + 0.8, 'thinking']])],
     [dict(type='kitchen_table', x=600, y=1660, w=560, items=['daftar_open', 'tea'])],
     cam((mt[3], 1.3, 430, 1200)), bgo=NIGHTK, ov=[dark(0.2)])
k0 = S('kir')
shot(k0, E('l18') + 0.4, 'kitchen3',
     [dict(char='bekzod', x=330, y=1540, pose='sit', facing=1, hold='daftar', arms='read',
           expr=[[k0, 'serious'], [S('cnt2'), 'happy'], [S('l18'), 'proud']]),
      dict(char='madina', x=720, y=1580, scale=0.95, facing=-1, expr=[[k0, 'warm'], [S('cnt2') + 0.8, 'happy']])],
     [dict(type='kitchen_table', x=480, y=1640, w=560, items=['tea', 'calc'])],
     cam((k0, 1.15, 520, 1180)), bgo=NIGHTK,
     ov=[{"type": "kirim", "t0": k0 + 0.1, "t1": S('cnt2') + 0.1, "y": 150},
         {"type": "counter3", "t0": S('cnt2'), "t1": E('l18') + 0.4, "value": "72 000 000", "big": True, "y": 150,
          "steps": [[0.6, "69 000 000", "−3 000 000"]], "hold_end": True}], fade_in=0.15)

# ================= CLIFFHANGER: Muqaddas opa's son opens the door
g0 = S('gate')
OPEN = S('open') - g0
shot(g0, E('hold'), 'muqgate',
     [dict(char='bekzod', x=420, y=1640, facing=1, hold=[[g0, 'paket']], arms=[[g0, 'hold']],
           expr=[[g0, 'neutral'], [S('l19'), 'warm'], [S('open') + 0.3, 'surprised'], [S('l20') + 2.0, 'worried']],
           move=[[g0, [-150, 1640]], [g0 + 1.3, [420, 1640]]]),
      dict(char='sardor', x=700, y=1335, scale=0.72, facing=-1,
           expr=[[g0, 'sad'], [S('l20') + 3.0, 'crying']], arms=[[g0, 'rest'], [S('l20') + 2.4, 'forehead']])],
     GATE + [dict(type='eshik', x=700, y=1700, open_t=OPEN), dict(type='sumkalar', x=940, y=1650)],
     cam((g0, 1.0, 540, 1150), (S('l19'), 1.0, 540, 1150), (S('open'), 1.0, 560, 1100),
         (S('open') + 0.8, 1.45, 640, 1040), (E('l20'), 1.5, 650, 1040), (S('frz'), 1.0, 560, 1150), (E('hold'), 1.05, 560, 1150)),
     ov=[snow(g0, E('hold')), cap(g0 + 0.1, g0 + 1.1, "Bugun"),
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}], fade_in=0.2)
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 7-qism",
          "lines": ["Siz qo'shimcha ishdan", "uyalganmisiz?", "Izohda yozing!"]}])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'buvi', 'domla', 'qoshni3', 'sardor']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 7-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
