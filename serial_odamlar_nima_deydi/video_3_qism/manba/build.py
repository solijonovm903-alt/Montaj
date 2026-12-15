"""Builds episode.json for Odamlar nima deydi ep3 "Sovchilar" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep3'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.5), ('l', 'l1', 0), ('p', 'gone', 0.9),
       ('p', 'din', 0.5), ('l', 'l2', 0), ('p', 'spill', 1.2),
       ('p', 'cnt', 1.7), ('l', 'l3', 0), ('p', 'cnt2', 0.8),
       # pain
       ('p', 'din2', 0.4), ('l', 'l4', 0), ('l', 'l5', 0.25), ('l', 'l6', 0.4), ('p', 'freeze', 1.0), ('l', 'l7', 0),
       ('p', 'nod', 1.9), ('l', 'l8', 0), ('p', 'nur1in', 0.8), ('l', 'l9', 0), ('p', 'nur1out', 1.4),
       ('l', 'l10', 0.3), ('l', 'l11', 0.4), ('p', 'gag', 1.9), ('l', 'l12', 0.3), ('l', 'l13', 0.3),
       ('p', 'list', 0.9), ('l', 'l14', 0), ('p', 'unroll', 1.5), ('p', 'insta', 0.4), ('l', 'l15', 0),
       ('p', 'painend', 0.6),
       # solution
       ('p', 'kit', 1.3), ('l', 'l16', 0), ('l', 'l17', 0.3), ('l', 'l18', 0.3), ('p', 'q', 0.8),
       ('l', 'l19', 0.2), ('l', 'l20', 0.15), ('l', 'l21', 0.35), ('l', 'l22', 0.15), ('l', 'l23', 0.35),
       ('l', 'l24', 0.15), ('l', 'l25', 0.35), ('l', 'l26', 0.1), ('l', 'l27', 0.35), ('p', 'mouth', 1.4),
       ('l', 'l28', 0.2), ('l', 'l29', 0.1), ('l', 'l30', 0.05), ('l', 'l31', 0.45), ('p', 'hug', 1.1),
       ('l', 'l32', 0), ('l', 'l33', 0.45), ('l', 'l34', 0.15), ('p', 'calc', 1.6), ('l', 'l35', 0),
       ('l', 'l36', 0.3), ('p', 'ghost', 2.0), ('l', 'l37', 0.2), ('p', 'tip', 5.2),
       ('p', 'walk', 0.5), ('l', 'l51', 0), ('p', 'walk2', 0.9), ('p', 'end3', 4.4),
       # ---- 4-qism starts here
       ('p', 'rec', 0.4), ('l', 'l52', 0), ('p', 'cnt4', 2.2),
       # nur
       ('p', 'night', 1.3), ('l', 'l38', 0), ('l', 'l39', 0.4), ('l', 'l40', 0.4), ('l', 'l41', 0.4),
       ('p', 'nur2in', 0.8), ('l', 'l42', 0), ('p', 'nur2out', 1.6), ('l', 'l43', 0.3), ('l', 'l44', 0.4),
       ('p', 'nur3in', 0.8), ('l', 'l45', 0), ('p', 'nur3out', 1.6), ('l', 'l46', 0.3), ('p', 'pen', 3.0),
       ('l', 'l47', 0.1), ('p', 'smile', 1.0),
       # cliff
       ('p', 'morning', 1.3), ('l', 'l48', 0), ('p', 'turn', 1.1), ('l', 'l49', 0.2), ('p', 'freeze2', 1.7),
       ('p', 'qcnt', 1.8), ('l', 'l50', 0), ('p', 'hold', 0.6), ('p', 'end', 4.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator', 'sovchi': 'sovchi1'}
NOSUB = ('l9', 'l42', 'l45')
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


def follow(keys0, who, pos, z, y, lead=0.15, t_end=None):
    """camera keys: hold on each line's speaker (who: list of (line id, char))."""
    ks = list(keys0)
    for lid, c in who:
        ks.append((S(lid) - lead, z, pos[c], y))
        ks.append((E(lid), z, pos[c], y))
    if t_end:
        ks.append((t_end, z, ks[-1][2], y))
    return ks


dark = lambda a=0.3: {"type": "tint", "color": "#05061a", "a": a}

# ================= HOOK: sovchilar leave the gate
h0 = S('h0')
shot(h0, E('gone'), 'darvoza2',
     [dict(char='sovchi2', x=400, y=1520, facing=1, expr='happy',
           move=[[h0, [400, 1520]], [S('gone'), [400, 1520]], [E('gone'), [-200, 1520]]]),
      dict(char='sovchi3', x=830, y=1520, facing=-1, expr='happy',
           move=[[h0, [830, 1520]], [S('gone') + 0.1, [830, 1520]], [E('gone'), [1300, 1520]]]),
      dict(char='sovchi1', x=620, y=1580, facing=-1, expr=[[h0, 'happy'], [S('l1') + 1.6, 'smirk']],
           arms=[[h0, 'give'], [E('l1'), 'rest']], gesture=[[E('l1') - 0.3, 'nod']],
           move=[[h0, [620, 1580]], [S('gone') + 0.2, [620, 1580]], [E('gone'), [1350, 1580]]])],
     [], cam((h0, 1.15, 620, 1150), (E('l1'), 1.2, 620, 1150), (E('gone'), 1.0, 540, 1100)), bgo={"mode": "day"},
     ov=[{"type": "caption", "t0": h0 + 0.2, "t1": S('l1') + 1.6, "text": "Sovchilar ketayotgan payt", "y": 230}],
     fade_in=0.3)

# mehmonxona: dasturxon, hot tea
FY = 1500
DPOS = {'buvi': 110, 'rustam': 290, 'gulnora': 455, 'shahzoda': 630, 'madina': 800, 'bekzod': 965}


def fam(over):
    out = []
    for c, x in DPOS.items():
        a = dict(char=c, x=x, y=FY, scale=0.62, facing=1 if x < 540 else -1, floor=True, expr='neutral')
        a.update(over.get(c, {}))
        out.append(a)
    return out


xon = [dict(type='xontaxta', x=540, y=1660, w=1040),
       dict(type='steam', x=540, y=5000, sx=320, sy=1505, n=2), dict(type='steam', x=540, y=5000, sx=760, sy=1505, n=2)]
d0 = S('din')
shot(d0, E('spill'), 'dining', fam({
    'rustam': dict(expr=[[d0, 'happy'], [S('l2'), 'proud']], hold='ribbon', arms=[[d0, 'read'], [S('l2') + 0.3, 'cheer']],
                   turn=0.4),
    'gulnora': dict(expr=[[d0, 'happy'], [E('l2') + 0.1, 'surprised']], turn=-0.5),
    'buvi': dict(expr=[[d0, 'warm'], [E('l2') + 0.2, 'serious']], hold='tasbeh', arms='lap', turn=0.4),
    'shahzoda': dict(expr=[[d0, 'shy'], [E('l2') + 0.2, 'surprised']], hold='phone', arms='phone'),
    'madina': dict(expr=[[d0, 'neutral'], [E('l2') + 0.15, 'scared']], turn=-0.5),
    'bekzod': dict(expr=[[d0, 'neutral'], [E('l2') + 0.05, 'scared']], hold=[[d0, 'tea']], arms=[[d0, 'phone']],
                   gesture=[[E('l2') + 0.05, 'shake']], turn=-0.5)}),
     xon, cam((d0, 1.0, 540, 1180), (S('l2') - 0.1, 1.0, 540, 1180), (S('l2') + 0.15, 1.8, DPOS['rustam'], 1330),
               (E('l2'), 1.85, DPOS['rustam'], 1330), (E('l2') + 0.2, 1.7, DPOS['bekzod'] - 60, 1330),
               (E('spill'), 1.7, DPOS['bekzod'] - 60, 1330)),
     ov=[{"type": "flash", "t0": E('l2') + 0.05, "t1": E('l2') + 0.25, "a": 0.25}], fade_in=0.2)

# counters
c0 = S('cnt')
shot(c0, E('cnt2'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt2'), "value": "80 000 000", "roll": 0.5, "big": True, "y": 380,
          "shake": 9, "shake_t": 0.5},
         {"type": "counter3", "t0": c0 + 0.9, "t1": E('cnt2'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "?", "roll": 0.9, "y": 900, "steps": [[S('l3') + 2.4 - (c0 + 0.9), "110", None]],
          "color": "#ffc94a"}])

# ================= PAIN: consent first, then the big plan
p0 = S('din2')
pfam = {
    'rustam': dict(expr=[[p0, 'proud'], [S('l4'), 'happy'], [S('l6') + 0.3, 'surprised'], [S('freeze') + 0.5, 'ashamed'],
                         [S('l7'), 'warm'], [S('nod') + 0.9, 'happy'], [S('l10'), 'warm'], [S('l11'), 'proud']],
                   hold='ribbon', arms=[[p0, 'read'], [S('l5'), 'cheer'], [S('l6') + 0.2, 'read'],
                                        [S('l11'), 'cheer'], [E('l11'), 'read']],
                   turn=[[p0, 0.4], [S('l6'), 0.4], [S('l6') + 0.3, -0.5], [S('freeze') + 0.6, -0.5],
                         [S('l7') - 0.2, 0.8], [E('l10'), 0.8], [S('l11'), 0.4]],
                   gesture=[[S('l5') + 0.2, 'nod']]),
    'gulnora': dict(expr=[[p0, 'surprised'], [S('l4'), 'angry'], [S('l6'), 'neutral'], [S('nod') + 0.9, 'happy'],
                          [S('l11') + 1.0, 'worried']], turn=[[p0, -0.5], [S('l7'), -0.5], [S('l7') + 0.3, 0.7]]),
    'buvi': dict(expr=[[p0, 'serious'], [S('l8'), 'warm'], [S('l10'), 'serious'], [E('l10'), 'warm'],
                       [S('l11') + 1.5, 'tired']], hold='tasbeh', arms='lap', turn=0.4),
    'shahzoda': dict(expr=[[p0, 'surprised'], [S('l7'), 'shy'], [S('nod') + 1.4, 'happy'], [S('l11'), 'shy']],
                     hold=[[p0, 'phone'], [S('l7'), 'phone']], arms=[[p0, 'phone'], [S('l7') + 0.3, 'chest'],
                                                                      [S('l11'), 'phone']],
                     gesture=[[S('nod') + 0.3, 'nod'], [S('nod') + 1.1, 'nod']], turn=[[p0, 0], [S('l7'), 0],
                                                                                    [S('l7') + 0.4, 0.5]]),
    'madina': dict(expr=[[p0, 'neutral'], [S('nod') + 0.9, 'happy'], [S('l11') + 1.5, 'worried']], turn=-0.5),
    'bekzod': dict(expr=[[p0, 'worried'], [S('nod') + 0.9, 'warm'], [S('l11') + 1.0, 'scared']], turn=-0.5)}
pk = [(p0, 1.0, 540, 1180)]
pk = follow(pk, [('l4', 'gulnora'), ('l5', 'rustam'), ('l6', 'buvi')], DPOS, 1.75, 1330)
pk += [(S('freeze') + 0.1, 1.9, DPOS['rustam'], 1320), (E('freeze'), 1.95, DPOS['rustam'], 1320),
       (S('l7') - 0.1, 1.6, (DPOS['rustam'] + DPOS['shahzoda']) / 2, 1320), (E('l7'), 1.6, (DPOS['rustam'] + DPOS['shahzoda']) / 2, 1320),
       (S('nod') + 0.1, 2.0, DPOS['shahzoda'], 1310), (E('nod'), 2.05, DPOS['shahzoda'], 1310),
       (S('l8') - 0.1, 1.75, DPOS['buvi'], 1330), (S('nur1in'), 1.75, DPOS['buvi'], 1330)]
shot(p0, S('nur1in'), 'dining', fam(pfam), xon, cam(*pk))
nur1 = nur(S('nur1in'), E('nur1out'), "HADIS",
           "“Bokira qiz izni so'ralmaguncha nikohlab berilmaydi.” Sahobalar: “Ey Allohning Rasuli, uning izni qanday?” dedilar. U zot: “Jim turishi,” dedilar.",
           "Imom Buxoriy va Imom Muslim rivoyati", size=48, pre="Payg'ambarimiz alayhissalom aytganlar:")
shot(S('nur1in'), E('nur1out'), 'dining', fam({'shahzoda': dict(expr='shy', hold='phone', arms='chest'), 'rustam': dict(expr='warm', hold='ribbon', arms='read', turn=0.8),
                                               'buvi': dict(expr='warm', hold='tasbeh', arms='lap')}), xon,
     cam((0, 1.75, DPOS['buvi'], 1330)), ov=[nur1])
q0 = E('nur1out')
pk2 = [(q0, 1.75, DPOS['buvi'], 1330), (E('l10'), 1.75, DPOS['buvi'], 1330), (S('l11') - 0.1, 1.5, DPOS['rustam'] + 60, 1300),
       (E('l11'), 1.6, DPOS['rustam'] + 40, 1300)]
shot(q0, E('l11'), 'dining', fam(pfam), xon, cam(*pk2))
# windows gag
gq = E('l11')
neigh = []
for c, x, y in (('qoshni1', 210, 1219), ('qoshni2', 540, 1219), ('qoshni3', 870, 1219), ('namozxon1', 210, 1899),
                ('qoshni4', 540, 1899), ('namozxon2', 870, 1899)):
    a = dict(char=c, x=x, y=y, facing=1 if x < 540 else -1, expr='surprised', turn=-0.3 if x > 540 else 0.3)
    if c == 'qoshni1':
        a.update(hold='durbin', arms='phone', expr='smirk')
    neigh.append(a)
shot(gq, E('gag'), 'qoshnilar', neigh, [dict(type='facade', x=540, y=9999)],
     cam((gq, 1.0, 540, 960), (E('gag'), 1.08, 540, 960)), ov=[{"type": "flash", "t0": gq, "t1": gq + 0.2, "a": 0.5}])
# argument + sep list
r0 = E('gag')
rfam = {
    'rustam': dict(expr=[[r0, 'proud'], [S('l12'), 'neutral'], [S('l13'), 'serious'], [S('list'), 'neutral'],
                         [S('unroll') + 0.6, 'surprised']], hold='ribbon', arms='read', turn=0.5),
    'gulnora': dict(expr=[[r0, 'worried'], [S('list'), 'serious'], [S('l14') + 3.5, 'sad'], [E('l14'), 'serious']],
                    hold=[[r0, None], [S('list') + 0.3, 'list'], [S('unroll'), None]],
                    arms=[[r0, 'lap'], [S('list'), 'give'], [S('unroll') + 0.2, 'lap']], turn=0.3),
    'buvi': dict(expr=[[r0, 'tired'], [S('unroll') + 0.4, 'surprised']], hold='tasbeh', arms='lap', turn=0.4),
    'shahzoda': dict(expr=[[r0, 'neutral'], [S('insta'), 'happy']], hold='phone', arms='phone', turn=0),
    'madina': dict(expr=[[r0, 'worried'], [S('unroll') + 0.5, 'thinking']], turn=[[r0, -0.5], [S('unroll') + 0.4, -0.5],
                                                                               [S('unroll') + 0.7, 0.9]]),
    'bekzod': dict(expr=[[r0, 'serious'], [S('l13'), 'worried'], [S('unroll') + 0.4, 'scared']], turn=-0.6)}
rk = [(r0, 1.75, DPOS['bekzod'] - 40, 1330)]
rk = follow(rk, [('l12', 'bekzod'), ('l13', 'rustam')], DPOS, 1.75, 1330)
rk += [(S('list') + 0.1, 1.6, DPOS['gulnora'], 1300), (E('l14'), 1.6, DPOS['gulnora'], 1300),
       (S('unroll'), 1.0, 540, 1180), (E('unroll'), 1.0, 540, 1180)]
shot(r0, E('unroll'), 'dining', fam(rfam), xon, cam(*rk),
     ov=[{"type": "seplist", "t0": S('unroll') - 0.05, "t1": E('unroll') + 0.1, "x": 470, "y": 1060, "dur": 1.1}])
i0 = S('insta')
shot(i0, E('painend'), 'dining', fam(rfam), xon, cam((i0, 2.0, DPOS['shahzoda'], 1300), (E('painend'), 2.05, DPOS['shahzoda'], 1300)),
     ov=[{"type": "insta", "t0": i0 + 0.4, "t1": E('painend')}])

# ================= SOLUTION: the smeta
k0 = S('kit')
POS = dict(gulnora=230, buvi=470, shahzoda=600, madina=700, bekzod=850, rustam=1010)


def meet(over):
    base = [dict(char='gulnora', x=POS['gulnora'], y=1540, pose='sit', facing=1),
            dict(char='buvi', x=POS['buvi'], y=1540, pose='sit', facing=1),
            dict(char='shahzoda', x=POS['shahzoda'], y=1450, scale=0.8, facing=-1),
            dict(char='madina', x=POS['madina'], y=1580, scale=0.95, facing=-1),
            dict(char='bekzod', x=POS['bekzod'], y=1600, facing=-1),
            dict(char='rustam', x=POS['rustam'], y=1560, facing=-1)]
    for a in base:
        a.update(over.get(a['char'], {}))
    return base


mtab = [dict(type='kitchen_table', x=350, y=1640, w=560, items=['paper', 'calc', 'tea'])]
rv = lambda x: round(x - k0, 3)
ITEMS = [
    [rv(S('l19')), "Kelin libosi · 4 mln", [[rv(E('l20')), 0], [rv(E('l20') + 0.4), -1]], 0, None],
    [rv(S('l21')), "Kerakli sep · 6 mln", [[rv(E('l22')), 0], [rv(E('l22') + 0.4), -1]], 1, None],
    [rv(S('l23')), "Qiz oshi · 5 mln", [[rv(E('l24')), 0], [rv(E('l24') + 0.4), -1]], 2, None],
    [rv(S('l25')), "800 kishilik bazm · 32 mln",
     [[rv(E('l26')), 0], [rv(E('l26') + 0.3), -0.55], [rv(S('mouth') + 0.5), -0.55], [rv(E('mouth') - 0.2), 1]], 3, 0],
    [rv(S('l28')), "Artist, karnay · 8 mln", [[rv(E('l30')), 0], [rv(E('l30') + 0.4), 1]], None, 1],
    [rv(S('l31')), "Ortiqcha sep · 12 mln", [[rv(E('l32')), 0], [rv(E('l32') + 0.4), 1]], None, 2],
    [rv(S('l33')), "Sarpolar · 8 mln", [[rv(E('l34')), 0], [rv(E('l34') + 0.4), 1]], None, 3]]
smeta = {"type": "smeta", "t0": k0 + 0.3, "t1": E('l37') + 0.4, "y": 150, "heads": rv(S('l18') + 0.6) - 0.3,
         "items": [[a - 0.3, b, [[m[0] - 0.3, m[1]] for m in c], d, e] for a, b, c, d, e in ITEMS],
         "question": rv(S('l18') + 5.0) - 0.3, "totals": rv(S('calc') + 0.5) - 0.3, "ratio": rv(S('l35') + 1.0) - 0.3}
SP = {'l16': 'bekzod', 'l17': 'gulnora', 'l18': 'madina', 'l19': 'bekzod', 'l20': 'gulnora', 'l21': 'bekzod',
      'l22': 'buvi', 'l23': 'bekzod', 'l24': 'rustam', 'l25': 'bekzod', 'l26': 'rustam', 'l27': 'madina',
      'l28': 'bekzod', 'l29': 'rustam', 'l30': 'buvi', 'l31': 'bekzod', 'l32': 'gulnora', 'l33': 'bekzod',
      'l34': 'gulnora', 'l35': 'madina', 'l36': 'bekzod', 'l37': 'buvi'}
ck = [(k0, 1.0, 540, 1100)]
for lid, c in SP.items():
    if lid in ('l17', 'l20', 'l22', 'l24', 'l26', 'l29', 'l30', 'l34'):
        continue  # very short answers: no cut, keep the previous framing
    ck.append((S(lid) - 0.15, 1.1, POS[c], 1130))
    ck.append((E(lid), 1.1, POS[c], 1130))
ck = [k for k in ck if k[0] < S('mouth')]
ck += [(S('mouth'), 1.2, POS['rustam'], 1120), (E('mouth'), 1.2, POS['rustam'], 1120)]
for lid in ('l28', 'l31', 'l33', 'l35', 'l36', 'l37'):
    ck.append((S(lid) - 0.15, 1.1, POS[SP[lid]], 1130))
    ck.append((E(lid), 1.1, POS[SP[lid]], 1130))
ck.insert(-6, (S('hug') + 0.1, 1.15, POS['gulnora'], 1120))
ck.insert(-6, (E('l32'), 1.15, POS['gulnora'], 1120))
ck += [(S('ghost'), 1.0, 540, 1100), (E('ghost'), 1.0, 540, 1100)]
ck.sort(key=lambda k: k[0])
KOVER = {
    'gulnora': dict(expr=[[k0, 'serious'], [S('l17'), 'warm'], [S('l20'), 'happy'], [S('hug'), 'sad'], [S('l32'), 'ashamed'],
                          [S('l34'), 'tired'], [S('ghost'), 'scared']],
                    hold=[[k0, None], [S('hug'), 'list']], arms=[[k0, 'lap'], [S('hug'), 'chest']]),
    'buvi': dict(expr=[[k0, 'neutral'], [S('l22'), 'warm'], [S('l30'), 'smirk'], [S('ghost'), 'serious']], hold='tasbeh',
                 arms='lap'),
    'shahzoda': dict(expr=[[k0, 'neutral'], [S('l29'), 'laughing'], [E('l30') + 0.5, 'neutral'], [S('ghost'), 'surprised']],
                     hold='phone', arms='phone'),
    'madina': dict(expr=[[k0, 'neutral'], [S('l18'), 'shy'], [S('l18') + 2.0, 'serious'], [S('l27'), 'warm'],
                         [S('l35'), 'surprised'], [S('ghost'), 'worried']],
                   arms=[[k0, 'rest'], [S('l18'), 'point'], [E('l18'), 'rest']]),
    'bekzod': dict(expr=[[k0, 'serious'], [S('l16'), 'warm'], [S('l19'), 'neutral'], [S('calc'), 'thinking'],
                         [S('l36'), 'scared']],
                   hold=[[k0, None], [S('l19') - 0.2, 'paper'], [S('calc'), 'calc'], [E('l36'), None]],
                   arms=[[k0, 'rest'], [S('l16'), 'point'], [E('l16'), 'rest'], [S('l19') - 0.2, 'read'],
                         [S('calc'), 'phone'], [E('l36'), 'rest']]),
    'rustam': dict(expr=[[k0, 'serious'], [S('l24'), 'happy'], [S('l26'), 'proud'], [S('l27') + 0.3, 'surprised'],
                         [S('mouth') + 0.6, 'ashamed'], [S('l29'), 'worried'], [E('l30'), 'ashamed'], [S('ghost'), 'scared'],
                         [S('l37'), 'ashamed']],
                   arms=[[k0, 'cross'], [S('l26') - 0.1, 'cheer'], [E('l27'), 'rest'], [S('mouth') + 0.8, 'cross']],
                   gesture=[[S('mouth') + 0.1, 'shake']])}
shot(k0, S('ghost'), 'kitchen3', meet(KOVER), mtab, cam(*ck), bgo={"mode": "eve", "plan": True},
     ov=[{"type": "caption", "t0": k0 + 0.1, "t1": k0 + 1.2, "text": "Kechqurun", "y": 230}, smeta], fade_in=0.3)
shot(S('ghost'), E('ghost'), 'black',
     ov=[{"type": "counter3", "t0": S('ghost'), "t1": E('ghost'), "value": "80 000 000", "big": True, "y": 380, "shake": 12},
         {"type": "ghost", "t0": S('ghost') + 0.3, "t1": E('ghost'), "y": 1000},
         {"type": "flash", "t0": S('ghost'), "t1": S('ghost') + 0.2, "a": 0.3, "color": "#ff3030"}])
shot(E('ghost'), E('l37') + 0.4, 'kitchen3', meet(KOVER), mtab,
     cam((E('ghost'), 1.15, POS['buvi'], 1120), (E('l37') + 0.4, 1.18, POS['buvi'], 1120)), bgo={"mode": "eve", "plan": True},
     ov=[smeta])
tp0 = E('l37') + 0.4
shot(tp0, E('tip'), 'kitchen3',
     [dict(char='madina', x=560, y=1700, scale=0.8, facing=1, expr='warm')],
     mtab, cam((tp0, 1.0, 540, 960)), bgo={"mode": "eve", "plan": True},
     ov=[{"type": "tip", "t0": tp0 + 0.2, "t1": E('tip'), "y": 170, "title": "TO'Y SMETASI:",
          "items": ["Har xarajatni 2 ustunga yozing: «Kerak» va «Odamlar uchun»",
                    "Har biriga savol: «Hech kim ko'rmasa ham qilarmidim?»",
                    "«Odamlar uchun» ustunini hech qachon qarzga qilmang"]}])

w0 = S('walk')
shot(w0, E('walk2'), 'kitchen3', meet({
    'gulnora': dict(expr='sad', hold='list', arms='chest', turn=0.6), 'buvi': dict(expr='serious', hold='tasbeh', arms='lap', turn=0.6),
    'shahzoda': dict(expr='worried', hold='phone', arms='phone', turn=0.6), 'madina': dict(expr='worried', turn=0.6),
    'bekzod': dict(expr='worried', turn=0.7),
    'rustam': dict(expr=[[w0, 'ashamed'], [w0 + 1.5, 'sad']], hold='paper', arms='read', facing=1,
                   move=[[w0, [1010, 1560]], [S('l51') + 1.6, [1010, 1560]], [E('walk2'), [1400, 1560]]])}),
     mtab, cam((w0, 1.0, 540, 1100), (E('walk2'), 1.05, 640, 1100)), bgo={"mode": "eve", "plan": True}, fade_in=0.2)
shot(S('end3'), E('end3'), 'black',
     ov=[{"type": "end2", "t0": S('end3'), "t1": E('end3'), "sub": "Odamlar nima deydi · 3-qism",
          "lines": ["Rustam aka smetaga", "rozi bo'ladimi?", "Izohda yozing!"]}])
SMETA_FULL = dict(smeta, t0=S('rec') - 200, t1=E('l52') + 0.2)
shot(S('rec'), E('l52') + 0.2, 'kitchen3', [], mtab, cam((S('rec'), 1.0, 540, 960)), bgo={"mode": "eve", "plan": True},
     ov=[SMETA_FULL, {"type": "ghost", "t0": S('l52') + 3.0, "t1": E('l52') + 0.2, "y": 1000}], fade_in=0.2)
shot(E('l52') + 0.2, E('cnt4'), 'black',
     ov=[{"type": "counter3", "t0": E('l52') + 0.2, "t1": E('cnt4'), "value": "80 000 000", "roll": 0.4, "big": True, "y": 560},
         {"type": "counter3", "t0": E('l52') + 0.5, "t1": E('cnt4'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "110", "roll": 0.4, "y": 1080, "color": "#ffc94a"},
         {"type": "title2", "t0": E('l52') + 0.2, "t1": E('cnt4'), "text": "4-qism · Oson to'y"}])

# ================= NUR: night, ayvon, buvi and Rustam
n0 = S('night')
TY = 1640
tap = dict(type='tapchan', x=540, y=TY - 135, w=860)
NIGHT = {"mode": "night", "lit": True, "silhouette": True}
na = {
    'rustam': dict(char='rustam', x=400, y=TY, pose='sit', facing=1,
                   expr=[[n0, 'sad'], [S('l40'), 'warm'], [S('l41'), 'thinking'], [S('l43'), 'worried'],
                         [S('l44') + 3.0, 'thinking'], [S('l46'), 'thinking'], [S('pen') + 1.2, 'warm'],
                         [S('l47') + 0.8, 'happy']],
                   hold=[[n0, 'paper']], arms=[[n0, 'read'], [S('l39'), 'lap'], [S('l46') + 1.0, 'read']],
                   turn=[[n0, 0], [S('l38') - 0.2, 0.5]]),
    'buvi': dict(char='buvi', x=690, y=TY, facing=-1,
                 expr=[[n0, 'warm'], [S('l39'), 'happy'], [S('l41'), 'warm'], [S('l44'), 'serious'], [S('l44') + 3.0, 'warm'],
                       [S('l47'), 'laughing'], [S('l47') + 1.6, 'warm']],
                 move=[[n0, [1300, TY]], [n0 + 0.2, [1300, TY]], [n0 + 1.1, [690, TY]]],
                 pose=[[n0, 'stand'], [n0 + 1.15, 'sit']], hold='tasbeh', arms='lap')}
nk = [(n0, 1.15, 540, 1180), (S('l38'), 1.3, 540, 1200)]
for lid, c in (('l38', 'rustam'), ('l39', 'buvi'), ('l40', 'rustam'), ('l41', 'buvi')):
    x = 430 if c == 'rustam' else 650
    nk += [(S(lid) - 0.15, 1.45, x, 1220), (E(lid), 1.45, x, 1220)]
shot(n0, S('nur2in'), 'hovli2', [na['rustam'], na['buvi']], [tap], cam(*nk), bgo=NIGHT,
     ov=[dark(0.3), {"type": "caption", "t0": n0 + 0.2, "t1": n0 + 1.4, "text": "Tun · Ayvon", "y": 230}], fade_in=0.3)
SAT = lambda: [na['rustam'], {k: v for k, v in na['buvi'].items() if k not in ('move', 'pose')} | {'pose': 'sit'}]
STILL = lambda e1, e2: [dict(char='rustam', x=400, y=TY, pose='sit', facing=1, expr=e1, hold='paper', arms='lap', turn=0.5),
                        dict(char='buvi', x=690, y=TY, pose='sit', facing=-1, expr=e2, hold='tasbeh', arms='lap')]
shot(S('nur2in'), E('nur2out'), 'hovli2', STILL('thinking', 'warm'), [tap], cam((0, 1.45, 650, 1220)), bgo=NIGHT,
     ov=[dark(0.45), nur(S('nur2in'), E('nur2out'), "HADIS", "“Nikohning eng yaxshisi eng osonidir.”",
                         "Imom Abu Dovud rivoyati", size=62, y=760, pre="Payg'ambarimiz alayhissalom aytganlar:")])
m0 = E('nur2out')
mk = [(m0, 1.45, 430, 1220)]
for lid, c in (('l43', 'rustam'), ('l44', 'buvi')):
    x = 430 if c == 'rustam' else 650
    mk += [(S(lid) - 0.15, 1.45, x, 1220), (E(lid), 1.5, x, 1220)]
shot(m0, S('nur3in'), 'hovli2', SAT(),
     [tap], cam(*mk), bgo=NIGHT, ov=[dark(0.3)])
shot(S('nur3in'), E('nur3out'), 'hovli2', STILL('thinking', 'warm'), [tap], cam((0, 1.5, 650, 1220)), bgo=NIGHT,
     ov=[dark(0.45), nur(S('nur3in'), E('nur3out'), "QUR'ONI KARIM",
                         "“Va sizlarga sokinlik topishingiz uchun o'zingizdan juftlar yaratganligi va oralaringizda sevgi va marhamatni solib qo'ygani (ham) Uning oyat-belgilaridandir. Albatta, bunda tafakkur qiladigan qavmlar uchun oyat-belgilar bordir.”",
                         "Rum surasi, 21-oyat · Muhammad Sodiq Muhammad Yusuf tarjimasi", size=44, y=640)])
e0 = E('nur3out')
shot(e0, E('smile'), 'hovli2', SAT(), [tap],
     cam((e0, 1.5, 650, 1220), (E('l46'), 1.5, 650, 1220), (S('pen'), 1.6, 420, 1220), (S('l47') - 0.1, 1.35, 540, 1210),
         (E('smile'), 1.4, 540, 1210)),
     bgo=NIGHT, ov=[dark(0.3), {"type": "line799", "t0": S('pen') + 0.1, "t1": E('pen') - 0.05, "y": 560, "strike": 0.6,
                                "write": 1.3}])

# ================= CLIFFHANGER: morning, Shahzoda's answer
c0 = S('morning')
cfam = meet({
    'gulnora': dict(expr=[[c0, 'happy'], [S('l49') + 0.5, 'scared']], hold=[[c0, 'list'], [S('freeze2') + 0.2, None]],
                    arms=[[c0, 'chest'], [S('freeze2') + 0.2, 'forehead']]),
    'buvi': dict(expr=[[c0, 'warm'], [S('l49') + 0.6, 'surprised']], hold='tasbeh', arms='lap'),
    'shahzoda': dict(expr=[[c0, 'neutral'], [S('turn'), 'serious'], [S('l49'), 'angry'], [E('l49'), 'serious']],
                     hold='phone', arms=[[c0, 'phone'], [S('turn') + 0.2, 'give'], [E('freeze2'), 'phone']]),
    'madina': dict(expr=[[c0, 'warm'], [S('l49') + 0.6, 'surprised']], hold=[[c0, 'paper'], [S('turn'), None]],
                   arms=[[c0, 'give'], [S('turn'), 'rest']], turn=[[c0, 0.6]]),
    'bekzod': dict(expr=[[c0, 'happy'], [S('l49') + 0.6, 'scared']]),
    'rustam': dict(expr=[[c0, 'happy'], [S('l49') + 0.5, 'surprised'], [S('freeze2') + 0.6, 'worried']],
                   hold=[[c0, 'paper']], arms=[[c0, 'read'], [S('freeze2') + 0.5, 'rest']],
                   turn=[[c0, 0], [S('freeze2') + 0.6, 0], [S('freeze2') + 0.9, 0.7]])})
cc = [(c0, 1.0, 540, 1100), (S('l48') - 0.15, 1.3, (POS['shahzoda'] + POS['madina']) / 2, 1100),
      (E('l48'), 1.3, (POS['shahzoda'] + POS['madina']) / 2, 1100), (S('turn') + 0.2, 1.7, POS['shahzoda'], 1050),
      (E('l49'), 1.8, POS['shahzoda'], 1050), (S('freeze2') + 0.1, 1.0, 540, 1100), (S('freeze2') + 0.8, 1.0, 540, 1100),
      (S('freeze2') + 1.0, 1.6, POS['rustam'] - 40, 1060), (S('end'), 1.65, POS['rustam'] - 40, 1060)]
shot(c0, S('end'), 'kitchen3', cfam, mtab, cam(*cc), bgo={"mode": "day", "plan": True},
     ov=[{"type": "caption", "t0": c0 + 0.2, "t1": c0 + 1.3, "text": "Ertalab", "y": 230},
         {"type": "insta", "t0": S('turn') + 0.3, "t1": E('l49') + 0.2},
         {"type": "seplist", "t0": S('freeze2') + 0.1, "t1": S('freeze2') + 1.5, "x": 230, "y": 1150, "dur": 0.5,
          "drop": 0.6},
         {"type": "counter3", "t0": S('qcnt'), "t1": S('end'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "110", "y": 120, "hold_end": True, "color": "#ffc94a",
          "steps": [[1.0, "?", None]]}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 4-qism",
          "lines": ["Sizning to'yingizda qaysi xarajat", "«odamlar uchun» edi?", "Izohda yozing!"]}])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'shahzoda', 'buvi', 'domla',
                                         'sovchi1', 'sovchi2', 'sovchi3', 'qoshni1', 'qoshni2', 'qoshni3',
                                         'qoshni4', 'namozxon1', 'namozxon2']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 3-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
