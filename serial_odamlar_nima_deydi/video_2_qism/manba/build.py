"""Builds episode.json for Odamlar nima deydi ep2 (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep2'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.6), ('l', 'l1', 0), ('p', 'sit', 1.5), ('l', 'l2', 0), ('l', 'l3', 0.35), ('p', 'win', 0.9),
       ('l', 'l4', 0), ('p', 'nur1in', 0.8), ('l', 'l5', 0), ('p', 'nur1out', 1.4), ('p', 'cnt', 2.4),
       # pain
       ('p', 'ayv', 0.5), ('l', 'l6', 0), ('l', 'l7', 0.3), ('l', 'l8', 0.3), ('p', 'swamp', 0.6), ('l', 'l9', 0),
       ('p', 'swamp2', 1.0),
       ('p', 'kit', 1.6), ('l', 'l10', 0), ('l', 'l11', 0.25), ('l', 'l12', 0.3), ('l', 'l13', 0.3), ('p', 'look', 1.3),
       ('l', 'l14', 0), ('p', 'yard', 1.3), ('l', 'l15', 0), ('l', 'l16', 0.3), ('p', 'gag', 1.9),
       # solution
       ('p', 'plan', 0.9), ('l', 'l17', 0), ('l', 'l18', 0.3), ('p', 'whisper', 1.2), ('l', 'l19', 0), ('l', 'l20', 0.3),
       ('l', 'l21', 0.4), ('p', 'quiet', 0.5), ('l', 'l22', 0), ('l', 'l23', 0.3), ('p', 'silence', 1.5),
       # ad
       ('p', 'adin', 0.5), ('l', 'l24', 0), ('p', 'photo', 3.0), ('l', 'l25', 0), ('p', 'ring', 1.8), ('l', 'l26', 0),
       ('l', 'l27', 0.3), ('p', 'laugh', 0.9),
       # nur
       ('p', 'choy', 1.3), ('l', 'l28', 0), ('l', 'l29', 0.3), ('l', 'l30', 0.3), ('l', 'l31', 0.4), ('l', 'l32', 0.3),
       ('l', 'l33', 0.4), ('l', 'l34', 0.3), ('p', 'tasbeh', 1.6),
       ('p', 'hasan', 1.3), ('l', 'l35', 0), ('p', 'write', 2.8), ('l', 'l36', 0), ('l', 'l37', 0.4),
       ('p', 'nur2in', 0.8), ('l', 'l38', 0), ('p', 'nur2out', 1.4),
       # result
       ('p', 'car', 3.2), ('p', 'zin', 0.7), ('l', 'l39', 0), ('p', 'env', 1.0), ('l', 'l40', 0), ('p', 'count', 1.7),
       ('l', 'l41', 0), ('p', 'zaway', 1.3), ('p', 'cdown', 3.4), ('l', 'l42', 0), ('p', 'tip', 5.0),
       # cliff
       ('p', 'next', 1.8), ('p', 'muq', 1.3), ('p', 'knock', 1.7), ('p', 'door', 0.4), ('l', 'l43', 0),
       ('p', 'drop', 1.9), ('p', 'newcnt', 1.6), ('l', 'l44', 0), ('p', 'hold', 0.6), ('p', 'end', 4.2)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator', 'sovchi': 'sovchi1'}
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
        if name in ('l5', 'l38'):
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
        p = dict(p)
        if 'xmove' in p:
            p['xmove'] = rel(p['xmove'], t0)
        sh['props'].append(p)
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


NIGHT = {"mode": "night", "lit": True, "silhouette": True}
dark = lambda a=0.3: {"type": "tint", "color": "#05061a", "a": a}

# ================= HOOK: 2:47, phone call
h0 = S('h0')
TY = 1640                       # feet of the two sitting on the edge of the tapchan
tap = dict(type='tapchan', x=540, y=TY - 135, w=860)
shot(h0, E('l3') + 0.35, 'hovli2',
     [dict(char='rustam', x=400, y=TY, pose='sit', facing=1,
           expr=[[h0, 'worried'], [S('sit') + 1.0, 'ashamed'], [S('l3'), 'sad']],
           hold=[[h0, 'phone'], [E('l2') + 0.1, None]], arms=[[h0, 'phone'], [E('l2') + 0.1, 'lap']],
           turn=[[h0, 0], [S('sit') + 0.9, 0], [S('sit') + 1.2, 0.5]]),
      dict(char='bekzod', x=700, y=TY, facing=-1, expr=[[h0, 'worried'], [S('l3'), 'warm']],
           move=[[h0, [1300, TY]], [S('sit'), [1300, TY]], [S('sit') + 0.9, [690, TY]]],
           pose=[[h0, 'stand'], [S('sit') + 0.95, 'sit']],
           arms=[[h0, 'rest'], [S('sit') + 1.2, 'give'], [E('l3'), 'lap']])],
     [tap], cam((h0, 1.0, 540, 1150), (S('sit'), 1.15, 460, 1180), (E('l2'), 1.25, 540, 1200),
                (E('l3') + 0.35, 1.3, 560, 1200)),
     bgo=NIGHT,
     ov=[{"type": "tint", "color": "#03040f", "a": 0.55, "spot": [400, 1150, 700], "t0": h0, "t1": E('l2')},
         dark(0.3) | {"t0": E('l2'), "t1": E('l3') + 0.35},
         {"type": "caption", "t0": h0 + 0.2, "t1": S('sit') + 0.6, "text": "Tun · 02:47", "y": 230, "size": 54}],
     fade_in=0.4)
b0 = E('l3') + 0.35
shot(b0, S('nur1in'), 'room_buvi',
     [dict(char='buvi', x=620, y=1560, facing=-1, floor=True, expr=[[b0, 'warm']], hold='tasbeh', arms='lap',
           turn=[[b0, 0], [b0 + 0.4, 0], [b0 + 0.8, -0.6]])],
     [dict(type='joynamoz', x=620, y=1400, cy=1580)], cam((b0, 1.15, 560, 1200), (S('nur1in'), 1.3, 580, 1220)))
nur1 = {"type": "nur", "t0": S('nur1in'), "t1": E('nur1out'), "label": "HADIS", "y": 660,
        "lines": [["Payg'ambarimiz alayhissalom aytganlar:", 40, "#c9d2f0", True],
                  ["“Rabbimiz har kecha, tunning oxirgi uchdan biri qolganda, dunyo osmoniga tushadi va aytadi: Kim Menga duo qilsa, ijobat qilay. Kim Mendan so'rasa, unga beray. Kim Mendan mag'firat so'rasa, uni mag'firat qilay.”", 50, "#ffe6a0", False],
                  ["Imom Buxoriy va Imom Muslim rivoyati", 36, "#c9d2f0", True]]}
shot(S('nur1in'), E('nur1out'), 'room_buvi',
     [dict(char='buvi', x=620, y=1560, facing=-1, floor=True, expr='warm', hold='tasbeh', arms='lap')],
     [dict(type='joynamoz', x=620, y=1400, cy=1580)], cam((0, 1.3, 580, 1220)), ov=[nur1])
shot(S('cnt'), E('cnt'), 'black',
     ov=[{"type": "counter2", "t0": S('cnt'), "t1": E('cnt'), "value": "120 000 000", "roll": 0.5, "big": True,
          "y": 700, "extra": "Ziyod aka foizi: 5 000 000 · ertaga", "extra_t": 0.8}])

# ================= PAIN: swamp
a0 = S('ayv')
shot(a0, S('swamp'), 'hovli2',
     [dict(char='rustam', x=420, y=TY, pose='sit', facing=1,
           expr=[[a0, 'tired'], [S('l7'), 'sad'], [S('l8'), 'ashamed']], arms='lap',
           turn=[[a0, 0.4], [S('l8'), 0.4], [S('l8') + 0.4, -0.1]]),
      dict(char='bekzod', x=660, y=TY, pose='sit', facing=-1, expr=[[a0, 'worried'], [E('l8'), 'sad']], arms='lap')],
     [tap], cam((a0, 1.35, 540, 1230), (S('l7'), 1.35, 540, 1230), (S('l8'), 1.6, 440, 1150), (S('swamp'), 1.7, 440, 1150)),
     bgo=NIGHT, ov=[dark(0.3)])
w0 = S('swamp')
shot(w0, E('swamp2'), 'botqoq',
     [dict(char='rustam', x=540, y=1500, scale=1.25, facing=1, expr=[[w0, 'scared'], [S('l9') + 2.5, 'crying']], arms='grab',
           move=[[w0, [540, 1640]], [E('swamp2'), [540, 1960]]])],
     [dict(type='rope', x=540, y=1300), dict(type='mud', x=540, y=5000, top=1330)],
     cam((w0, 1.0, 540, 960), (E('swamp2'), 1.08, 540, 1000)),
     ov=[{"type": "coins", "t0": w0 + 0.3, "t1": E('swamp2'), "xs": [470, 620, 540, 430, 660, 560], "gap": 1.1,
          "y": 960},
         {"type": "caption", "t0": S('l9') + 2.8, "t1": E('swamp2'), "text": "Qarzni qarz bilan yopib bo'lmaydi", "y": 230}],
     fade_in=0.3)

# kitchen morning: Gulnora heard everything
k0 = S('kit')
kt = lambda items: [dict(type='kitchen_table', x=380, y=1640, w=600, items=items)]
kfam = lambda over: [
    dict(char='rustam', x=330, y=1540, pose='sit', facing=1, **over.get('rustam', {})),
    dict(char='gulnora', x=640, y=1560, facing=-1, **over.get('gulnora', {})),
    dict(char='madina', x=880, y=1440, scale=0.84, facing=-1, **over.get('madina', {})),
    dict(char='bekzod', x=1010, y=1440, scale=0.86, facing=-1, **over.get('bekzod', {}))]
shot(k0, S('l14'), 'kitchen3', kfam({
    'rustam': dict(expr=[[k0, 'tired'], [S('l10'), 'surprised'], [S('l10') + 1.5, 'ashamed'], [S('l12'), 'ashamed']],
                   arms=[[k0, 'table'], [S('l12'), 'forehead'], [E('l12') + 0.3, 'table']], turn=0.4),
    'gulnora': dict(expr=[[k0, 'sad'], [S('l11'), 'angry'], [S('l13'), 'sad']],
                    hold=[[k0, 'daftar'], [k0 + 1.1, None]], arms=[[k0, 'chest'], [k0 + 0.7, 'give'], [k0 + 1.2, 'rest']],
                    move=[[k0, [760, 1560]], [k0 + 0.8, [640, 1560]]]),
    'madina': dict(expr=[[k0, 'worried'], [S('look'), 'thinking']], arms='chest',
                   turn=[[k0, 0], [S('look'), 0], [S('look') + 0.3, -0.8], [E('look'), -0.8], [E('look') + 0.3, 0]]),
    'bekzod': dict(expr=[[k0, 'worried'], [S('look') + 0.4, 'thinking']], turn=[[k0, 0], [S('look') + 0.3, 0],
                                                                                 [S('look') + 0.5, 0.7]])}),
     kt(['tea', 'daftar']),
     cam((k0, 1.05, 520, 1150), (S('l10'), 1.35, 480, 1180), (S('l12'), 1.45, 400, 1180), (S('l13'), 1.4, 540, 1180),
         (S('look') + 0.1, 1.6, 930, 1120), (E('look'), 1.6, 930, 1120)),
     ov=[{"type": "caption", "t0": k0 + 0.2, "t1": k0 + 1.6, "text": "Ertalab", "y": 230}], fade_in=0.3)
q0 = S('l14')
shot(q0, E('l14'), 'kitchen3', kfam({
    'rustam': dict(expr=[[q0, 'ashamed'], [E('l14') - 0.6, 'surprised']], arms='table', turn=0.4),
    'gulnora': dict(expr=[[q0, 'sad'], [q0 + 1.0, 'warm']], arms=[[q0, 'table'], [q0 + 1.2, 'rest']]),
    'madina': dict(expr='warm', arms='chest'), 'bekzod': dict(expr='warm')}),
     kt(['tea', 'daftar_open']), cam((q0, 1.3, 480, 1180), (E('l14'), 1.35, 480, 1180)))

# the old white car
y0_ = S('yard')
shot(y0_, E('l16') + 0.2, 'hovli2',
     [dict(char='bekzod', x=900, y=1660, facing=-1, expr=[[y0_, 'neutral'], [S('l16'), 'surprised']],
           move=[[y0_, [1250, 1660]], [y0_ + 1.0, [900, 1660]]], arms=[[y0_, 'rest'], [S('l15') + 0.3, 'point'],
                                                                    [E('l15'), 'rest']]),
      dict(char='rustam', x=200, y=1680, facing=1, expr=[[y0_, 'neutral'], [S('l15') + 1.5, 'surprised'], [S('l16'), 'scared']],
           gesture=[[S('l16') + 0.2, 'shake']], arms=[[y0_, 'rest'], [S('l16'), 'forehead']])],
     [dict(type='car', x=560, y=1560)],
     cam((y0_, 1.0, 540, 1100), (S('l16'), 1.0, 540, 1100), (S('l16') + 0.3, 1.5, 260, 1150), (E('l16') + 0.2, 1.6, 240, 1150)),
     bgo={"mode": "day"})
gq = E('l16') + 0.2
neigh = []
for c, x, y in (('qoshni1', 210, 1219), ('qoshni2', 540, 1219), ('qoshni3', 870, 1219), ('namozxon1', 210, 1899),
                ('qoshni4', 540, 1899), ('namozxon2', 870, 1899)):
    neigh.append(dict(char=c, x=x, y=y, facing=1 if x < 540 else -1, expr='surprised', turn=-0.3 if x > 540 else 0.3))
shot(gq, E('gag'), 'qoshnilar', neigh, [dict(type='facade', x=540, y=9999)],
     cam((gq, 1.0, 540, 960), (E('gag'), 1.08, 540, 960)), ov=[{"type": "flash", "t0": gq, "t1": gq + 0.2, "a": 0.5}])

# ================= SOLUTION: family meeting in the kitchen
p0 = S('plan')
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


mtab = [dict(type='kitchen_table', x=350, y=1640, w=560, items=['paper', 'tea', 'teapot'])]
zc = lambda c, z=1.6, dy=1150: (POS[c], z, dy)
ckeys = [(p0, 1.0, 540, 1100), (S('l17') - 0.1, 1.0, 540, 1100), (S('l17') + 0.2, 1.45, 800, 1150),
         (E('l18'), 1.45, 800, 1150), (S('whisper'), 1.5, 760, 1150), (S('l19') - 0.2, 1.5, 760, 1150),
         (S('l19'), 1.5, 300, 1150), (E('l19'), 1.5, 300, 1150), (S('l20') - 0.05, 1.6, 700, 1150),
         (E('l20'), 1.6, 700, 1150), (S('l21') - 0.1, 1.6, 470, 1180), (E('l21'), 1.6, 470, 1180),
         (S('quiet') + 0.1, 1.6, 960, 1150), (E('l22'), 1.6, 960, 1150), (S('l23') - 0.05, 1.6, 470, 1180),
         (E('l23'), 1.6, 470, 1180), (S('silence') + 0.2, 1.7, 600, 1100), (E('silence'), 1.7, 600, 1100)]
chips = {"type": "chips", "t0": S('l18') - 0.2, "t1": E('silence'), "y": 190,
         "items": [[0, "Qarzni qarz bilan yopmang"], [S('l20') - (S('l18') - 0.2), "Ortiqchasini soting"],
                   [S('l21') - (S('l18') - 0.2), "Qarindoshga ochiq gapiring"]]}
shot(p0, E('silence'), 'kitchen3', meet({
    'gulnora': dict(expr=[[p0, 'serious'], [S('whisper') + 0.6, 'smirk'], [S('l19'), 'warm']],
                    turn=[[p0, 0], [S('whisper') + 0.4, 0], [S('whisper') + 0.7, 0.6]]),
    'buvi': dict(expr=[[p0, 'neutral'], [S('l21'), 'serious'], [S('l23'), 'smirk']], hold='tasbeh', arms='lap'),
    'shahzoda': dict(expr=[[p0, 'neutral'], [S('l23'), 'surprised'], [S('silence'), 'laughing']],
                     arms=[[p0, 'rest'], [S('silence'), 'chest']]),
    'madina': dict(expr=[[p0, 'neutral'], [S('whisper'), 'shy'], [S('l20'), 'serious'], [E('l20'), 'shy']],
                   turn=[[p0, 0], [S('whisper'), 0], [S('whisper') + 0.2, 0.8], [E('whisper'), 0.8],
                         [E('whisper') + 0.2, 0]]),
    'bekzod': dict(expr=[[p0, 'serious'], [S('whisper'), 'thinking'], [S('l20'), 'warm']],
                   arms='rest', gesture=[[E('l20'), 'nod']]),
    'rustam': dict(expr=[[p0, 'serious'], [S('l20'), 'worried'], [S('l22'), 'ashamed'], [S('l23'), 'surprised'],
                         [E('l23') + 0.3, 'ashamed']], arms='cross')}),
     mtab, cam(*ckeys), bgo={"mode": "day", "plan": True}, ov=[chips])

# ================= AD WINDOW (generic listing, sponsor not yet chosen)
d0 = S('adin')
shot(d0, E('laugh'), 'hovli2',
     [dict(char='shahzoda', x=760, y=1640, scale=0.92, facing=-1,
           expr=[[d0, 'happy'], [S('l26'), 'smirk'], [S('l27'), 'laughing']],
           hold=[[d0, 'phone']], arms=[[d0, 'phone']]),
      dict(char='rustam', x=230, y=1660, facing=1,
           expr=[[d0, 'worried'], [S('ring') + 0.4, 'scared'], [S('l27'), 'surprised'], [E('laugh') - 0.4, 'warm']],
           arms=[[d0, 'cross'], [S('l26'), 'forehead'], [E('l26'), 'rest']], gesture=[[S('l26') + 0.2, 'shake']])],
     [dict(type='car', x=520, y=1520, sign=True)],
     cam((d0, 1.0, 540, 1100), (S('l24'), 1.1, 620, 1120), (S('ring'), 1.0, 540, 1100), (S('l26'), 1.45, 300, 1150),
         (E('l26'), 1.45, 300, 1150), (S('l27'), 1.45, 740, 1150), (E('laugh'), 1.45, 700, 1150)),
     bgo={"mode": "day"},
     ov=[{"type": "phone_ad", "t0": S('photo'), "t1": E('l25') + 0.3, "p1": 1.4, "p2": 2.5},
         {"type": "caption", "t0": S('ring'), "t1": S('ring') + 1.6, "text": "Bir necha soatdan keyin", "y": 260},
         {"type": "call", "t0": S('ring') + 0.5, "t1": E('l27') + 0.2}],
     fade_in=0.25)

# ================= NUR: choyxona with the domla
c0 = S('choy')
ctap = [dict(type='tapchan', x=540, y=1600, w=1000, tea=True, tea_x=-10)]
shot(c0, E('tasbeh'), 'choyxona',
     [dict(char='rustam', x=330, y=1560, facing=1, floor=True,
           expr=[[c0, 'worried'], [S('l29'), 'neutral'], [S('l32'), 'worried'], [S('l33') + 1.0, 'thinking'],
                 [S('l34'), 'sad'], [S('tasbeh') + 0.6, 'warm']],
           hold=[[c0, 'paper'], [S('l31'), 'tasbeh'], [S('tasbeh') + 0.7, None]],
           arms=[[c0, 'read'], [S('l31'), 'lap'], [S('tasbeh') + 0.7, 'lap']]),
      dict(char='domla', x=760, y=1560, facing=-1, floor=True,
           expr=[[c0, 'warm'], [S('l29'), 'neutral'], [S('l30'), 'serious'], [S('l31'), 'warm'], [S('l33'), 'happy'],
                 [S('l34'), 'warm']], gesture=[[E('l31'), 'nod'], [E('l34') - 0.3, 'nod']])],
     ctap, cam((c0, 1.0, 540, 1100), (S('l28'), 1.3, 460, 1250), (S('l29'), 1.3, 620, 1250), (E('l34'), 1.35, 560, 1250),
               (S('tasbeh'), 1.6, 360, 1250), (E('tasbeh'), 1.7, 350, 1250)),
     ov=[{"type": "caption", "t0": c0 + 0.2, "t1": c0 + 1.5, "text": "Peshin · Choyxona", "y": 230},
         {"type": "caption", "t0": S('l30') + 0.3, "t1": E('l30') + 0.4, "text": "Baqara surasi, 275-oyat",
          "sub": "(ma'no tarjimasi)", "y": 230, "size": 40, "sub_size": 32},
         {"type": "caption", "t0": S('l33') + 4.0, "t1": E('l33') + 0.6, "text": "Ar-Razzoq: rizq beruvchi",
          "y": 230, "size": 44, "color": "#ffe6a0"}],
     fade_in=0.3)

# Hasan tog'a's ayvon
hs = S('hasan')
htap = [dict(type='tapchan', x=540, y=1600, w=1000)]
hfam = lambda over: [
    dict(char='buvi', x=170, y=1560, facing=1, floor=True, **over.get('buvi', {})),
    dict(char='rustam', x=420, y=1560, facing=1, floor=True, **over.get('rustam', {})),
    dict(char='hasan', x=790, y=1560, facing=-1, floor=True, **over.get('hasan', {}))]
shot(hs, S('nur2in'), 'ayvon2', hfam({
    'buvi': dict(expr=[[hs, 'neutral'], [S('l36'), 'warm'], [S('l37'), 'crying']], hold='tasbeh', arms='lap'),
    'rustam': dict(expr=[[hs, 'ashamed'], [S('write') + 2.2, 'surprised'], [S('l36') + 1.2, 'crying']],
                   arms='lap', turn=[[hs, 0], [S('l37'), 0], [S('l37') + 0.3, -0.6]]),
    'hasan': dict(expr=[[hs, 'serious'], [S('write'), 'neutral'], [S('l36'), 'warm']],
                  hold=[[hs, None], [S('write') + 0.2, 'daftar'], [E('write') - 0.1, None]],
                  arms=[[hs, 'lap'], [S('write') + 0.2, 'read'], [E('write') - 0.1, 'lap']],
                  gesture=[[E('l36') - 0.3, 'nod']])}),
     htap, cam((hs, 1.0, 540, 1150), (S('l35'), 1.4, 420, 1250), (E('l35'), 1.4, 420, 1250),
               (S('l36'), 1.4, 720, 1250), (E('l36'), 1.4, 720, 1250), (S('l37'), 1.35, 300, 1250),
               (S('nur2in'), 1.35, 300, 1250)),
     bgo={"mode": "eve"},
     ov=[{"type": "caption", "t0": hs + 0.2, "t1": hs + 1.3, "text": "Kechqurun · Hasan tog'a", "y": 230},
         {"type": "ledger", "t0": S('write') + 0.3, "t1": E('write'), "y": 420, "strike": 0.6, "write": 1.3}],
     fade_in=0.3)
nur2 = {"type": "nur", "t0": S('nur2in'), "t1": E('nur2out'), "label": "QUR'ONI KARIM", "y": 720,
        "lines": [["“Agar (qarzdor) qiyinchilikda bo'lsa, unga yengillik bo'lguncha muhlat berish (lozim). Sadaqa qilib yuborishingiz esa siz uchun yaxshiroqdir.”", 54, "#ffe6a0", False],
                  ["Baqara surasi, 280-oyat (ma'no tarjimasi)", 38, "#c9d2f0", True]]}
shot(S('nur2in'), E('nur2out'), 'ayvon2', hfam({'buvi': dict(expr='warm', hold='tasbeh', arms='lap'),
                                                'rustam': dict(expr='sad', arms='lap'), 'hasan': dict(expr='warm')}),
     htap, cam((0, 1.35, 300, 1250)), bgo={"mode": "eve"}, ov=[nur2])

# ================= RESULT
r0 = S('car')
shot(r0, E('car'), 'hovli2',
     [dict(char='rustam', x=880, y=1660, facing=-1, expr=[[r0, 'sad'], [r0 + 2.0, 'tired']],
           turn=[[r0, 0], [r0 + 1.4, 0], [r0 + 2.2, 0.4]])],
     [], cam((r0, 1.0, 540, 960)), bgo={"mode": "eve", "lit": True},
     ov=[{"type": "carmove", "t0": r0, "t1": E('car'), "x0": 460, "x1": -500, "y": 1560, "start": 0.4, "dur": 2.2,
          "ribbon_off": 0.5},
         {"type": "ribbon", "t0": r0 + 0.5, "t1": E('car'), "x": 720, "y0": 1380, "y1": 1600, "fall": 1.6},
         {"type": "tint", "color": "#100a25", "a": 0.22}],
     fade_in=0.3)
z0 = S('zin')
shot(z0, E('zaway'), 'darvoza',
     [dict(char='ziyod', x=640, y=1500, facing=-1,
           expr=[[z0, 'smirk'], [S('count'), 'neutral'], [S('count') + 0.9, 'serious'], [S('l41'), 'angry']],
           move=[[z0, [640, 1500]], [S('zaway'), [640, 1500]], [E('zaway'), [1250, 1500]]],
           hold=[[z0, None], [S('env') + 0.5, 'envelope']],
           arms=[[z0, 'give'], [S('env') + 0.5, 'read'], [E('count'), 'rest']]),
      dict(char='rustam', x=200, y=1660, scale=1.05, facing=1,
           expr=[[z0, 'scared'], [S('l40'), 'surprised'], [S('l41'), 'worried']]),
      dict(char='bekzod', x=400, y=1620, facing=1, expr=[[z0, 'serious'], [S('l41'), 'worried']],
           hold=[[z0, 'envelope'], [S('env') + 0.5, None]], arms=[[z0, 'rest'], [S('env'), 'give'], [S('env') + 0.6, 'rest']],
           move=[[z0, [400, 1620]], [S('env'), [400, 1620]], [S('env') + 0.4, [470, 1620]]])],
     [dict(type='fallen_ribbon', x=560, y=1600)],
     cam((z0, 1.1, 450, 1150), (S('l40'), 1.2, 500, 1150), (S('count'), 1.5, 640, 1100), (E('l41'), 1.55, 640, 1100),
         (S('zaway'), 1.15, 480, 1150), (E('zaway'), 1.15, 480, 1150)))
shot(S('cdown'), E('l42') + 0.3, 'black',
     ov=[{"type": "counter2", "t0": S('cdown'), "t1": E('l42') + 0.3, "value": "120 000 000", "big": True, "y": 640,
          "steps": [[0.9, "90 000 000", "−30 000 000 · mashina"],
                    [2.2, "80 000 000", "−10 000 000 · Hasan tog'a"]]}])
shot(E('l42') + 0.3, E('tip'), 'hovli2',
     [dict(char='bekzod', x=560, y=1700, scale=0.8, facing=1, expr='warm')],
     [dict(type='fallen_ribbon', x=820, y=1660)], cam((0, 1.0, 540, 960)), bgo={"mode": "day"},
     ov=[{"type": "tip", "t0": E('l42') + 0.5, "t1": E('tip'), "y": 170, "title": "QARZNI QARZ BILAN YOPMANG:",
          "items": ["Yangi foizli qarz olishdan oldin to'xtang",
                    "Ishlatmaydigan narsani soting, pulini foizliga bering",
                    "Qarindoshga ochiq gapiring: talab qilmang, muhlat so'rang"]}])

# ================= CLIFFHANGER
n0 = S('next')
shot(n0, E('next'), 'darvoza2',
     [dict(char='rustam', x=540, y=1640, facing=1, expr=[[n0, 'tired'], [n0 + 1.0, 'thinking']],
           hold=[[n0, None], [n0 + 0.7, 'ribbon']], arms=[[n0, 'rest'], [n0 + 0.6, 'read']])],
     [], cam((n0, 1.2, 540, 1200), (E('next'), 1.35, 540, 1200)), bgo={"mode": "day"},
     ov=[{"type": "caption", "t0": n0 + 0.2, "t1": E('next'), "text": "Ertasi kuni", "y": 230}], fade_in=0.3)
m0 = S('muq')
shot(m0, E('muq'), 'qoshnilar',
     [dict(char='qoshni1', x=210, y=1219, facing=1, expr='smirk', hold='phone', arms='phone')],
     [dict(type='facade', x=540, y=9999)], cam((m0, 2.2, 210, 560), (E('muq'), 2.35, 210, 560)))
f0 = S('knock')
fam_yard = lambda over: [
    dict(char='gulnora', x=200, y=1600, facing=1, **over.get('gulnora', {})),
    dict(char='shahzoda', x=420, y=1560, scale=0.9, facing=1, **over.get('shahzoda', {})),
    dict(char='rustam', x=760, y=1660, facing=-1, **over.get('rustam', {}))]
shot(f0, S('l43'), 'hovli2', fam_yard({
    'gulnora': dict(expr=[[f0, 'neutral'], [f0 + 0.8, 'surprised']], hold='kosa', arms='give'),
    'shahzoda': dict(expr=[[f0, 'happy'], [f0 + 0.8, 'surprised']], hold='phone', arms='phone'),
    'rustam': dict(expr=[[f0, 'thinking'], [f0 + 0.8, 'surprised']], hold='ribbon', arms='read',
                   turn=[[f0, 0], [f0 + 0.6, 0], [f0 + 0.9, 0.7]])}),
     [], cam((f0, 1.0, 540, 1100), (S('l43'), 1.05, 540, 1100)), bgo={"mode": "day"})
g0 = S('l43')
shot(g0, E('l43') + 0.2, 'darvoza2',
     [dict(char='sovchi2', x=420, y=1520, facing=1, expr='happy'),
      dict(char='sovchi3', x=820, y=1520, facing=-1, expr='happy'),
      dict(char='sovchi1', x=620, y=1580, facing=-1, expr=[[g0, 'happy'], [g0 + 1.5, 'shy'], [g0 + 2.4, 'happy']],
           hold='non', arms='give')],
     [], cam((g0 - 0.4, 1.15, 620, 1150), (E('l43') + 0.2, 1.25, 620, 1150)), bgo={"mode": "day"})
dr0 = E('l43') + 0.2
shot(dr0, E('end') - 4.2, 'hovli2', fam_yard({
    'gulnora': dict(expr=[[dr0, 'surprised'], [dr0 + 0.8, 'happy']], hold=[[dr0, 'kosa'], [dr0 + 0.25, None]],
                    arms=[[dr0, 'give'], [dr0 + 0.25, 'chest']]),
    'shahzoda': dict(expr=[[dr0, 'surprised'], [dr0 + 0.6, 'shy']], hold=[[dr0, 'phone'], [dr0 + 0.15, None]],
                     arms=[[dr0, 'phone'], [dr0 + 0.15, 'chest']]),
    'rustam': dict(expr=[[dr0, 'surprised'], [dr0 + 0.7, 'happy'], [dr0 + 1.4, 'proud']], hold='ribbon',
                   arms=[[dr0, 'read'], [dr0 + 1.0, 'chest']], turn=0.6)}),
     [], cam((dr0, 1.0, 540, 1100), (dr0 + 0.9, 1.0, 540, 1100), (dr0 + 1.4, 1.9, 760, 980), (S('end'), 2.0, 760, 980)),
     bgo={"mode": "day"},
     ov=[{"type": "flash", "t0": dr0 + 1.4, "t1": dr0 + 1.7, "a": 0.35, "color": "#fff2b0"},
         {"type": "counter2", "t0": S('newcnt'), "t1": S('end'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "?", "roll": 1.2, "y": 120, "hold_end": True}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 3-qism",
          "lines": ["Rustam aka endi qanday to'y qiladi?", "Sizda ham qarzni qarz bilan yopish", "bo'lganmi? Izohda yozing"]}])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'shahzoda', 'buvi', 'domla', 'ziyod',
                                         'hasan', 'sovchi1', 'sovchi2', 'sovchi3', 'qoshni1', 'qoshni2', 'qoshni3',
                                         'qoshni4', 'namozxon1', 'namozxon2']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 2-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
