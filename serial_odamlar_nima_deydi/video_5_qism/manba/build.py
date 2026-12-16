"""Builds episode.json for Odamlar nima deydi ep5 "Sep" (timeline from voice clip lengths)."""
import json, os, subprocess
EP = '/home/claude/ep5'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


HAS_VERSE = os.path.exists(f'{EP}/proc/l19.wav')
SEQ = [('p', 'h0', 0.5), ('p', 'fall', 1.5), ('l', 'l1', 0), ('p', 'gin', 0.5), ('l', 'l2', 0), ('p', 'cnt', 1.7),
       # pain
       ('p', 'din', 0.5), ('l', 'l3', 0), ('l', 'l4', 0.3), ('l', 'l5', 0.25), ('l', 'l6', 0.35), ('p', 'flip', 1.2),
       ('l', 'l7', 0), ('l', 'l8', 0.4), ('p', 'quiet', 0.8), ('p', 'back', 0.5), ('l', 'l9', 0), ('p', 'door', 0.5),
       ('l', 'l10', 0), ('p', 'painend', 0.6),
       # solution
       ('p', 'hov', 0.7), ('l', 'l11', 0), ('l', 'l12', 0.2), ('l', 'l13', 0.15), ('p', 'gul', 1.0), ('p', 'mont', 2.4),
       ('l', 'l14', 0), ('p', 'ad', 4.0), ('p', 'buyers', 2.0), ('p', 'shz', 1.8),
       # nur
       ('p', 'mas', 0.9), ('l', 'l16', 0), ('l', 'l17', 0.3), ('l', 'l18', 0.3)]
if HAS_VERSE:
    SEQ += [('p', 'nur1in', 0.8), ('l', 'l19', 0), ('p', 'nur1out', 1.0)]
SEQ += [('l', 'l20', 0.4), ('l', 'l21', 0.3), ('p', 'nur2in', 0.8), ('l', 'l22', 0), ('p', 'nur2out', 1.0),
        # money
        ('p', 'kit', 0.8), ('p', 'cnt2', 2.0), ('l', 'l23', 0), ('l', 'l24', 0.3), ('l', 'l25', 0.2), ('p', 'laugh', 0.8),
        # cliff
        ('p', 'muq', 2.0), ('l', 'l26', 0), ('p', 'rec', 0.4), ('l', 'l27', 0), ('p', 'buzz', 2.4), ('p', 'pale', 0.8),
        ('l', 'l28', 0), ('p', 'hold', 0.4), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ('l19', 'l22')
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

# ================= HOOK: the wardrobe avalanche
h0 = S('h0')
FT = S('fall') - h0 + 0.15          # spill starts (shot-relative)
shot(h0, E('l2') + 0.3, 'ombor',
     [dict(char='madina', x=540, y=1600, facing=1,
           expr=[[h0, 'neutral'], [S('fall') + 0.2, 'surprised'], [S('fall') + 0.6, 'scared'], [S('l1'), 'surprised']],
           arms=[[h0, 'give'], [S('fall') + 0.1, 'cheer'], [S('fall') + 0.7, 'rest']], turn=[[h0, 0.3], [S('l1'), 0.3],
                                                                                         [S('gin'), 0.8]]),
      dict(char='gulnora', x=1300, y=1640, facing=-1, hold='daftar', arms='read',
           expr=[[h0, 'happy'], [S('l2'), 'proud']],
           move=[[h0, [1300, 1640]], [S('gin') - 0.1, [1300, 1640]], [S('l2'), [930, 1640]]])],
     [dict(type='shkaf', x=540, y=1450, open_t=S('h0') - h0 + 0.2, fall_t=FT),
      dict(type='korpa_fall', x=540, y=1700, fall_t=FT)],
     cam((h0, 1.0, 540, 1000), (S('fall'), 1.0, 540, 1000), (S('fall') + 0.4, 1.0, 540, 1060),
         (S('l1') - 0.1, 1.45, 540, 1180), (E('l1'), 1.45, 540, 1180), (S('gin') + 0.3, 1.15, 700, 1130),
         (E('l2') + 0.3, 1.15, 720, 1130)),
     ov=[{"type": "flash", "t0": S('fall') + 0.9, "t1": S('fall') + 1.05, "a": 0.15}], fade_in=0.2)
c0 = E('l2') + 0.3
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "80 000 000", "roll": 0.4, "big": True, "y": 480},
         {"type": "counter3", "t0": c0 + 0.3, "t1": E('cnt'), "title": "SHAHZODANING TO'YIGACHA", "unit": "kun",
          "value": "?", "roll": 0.4, "y": 1000, "color": "#ffc94a"},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "5-qism · Sep"}])

# ================= PAIN: the sep list, the one guest, the nasiya page
p0 = S('din')
FY = 1500
DPOS = {'buvi': 110, 'gulnora': 330, 'shahzoda': 545, 'madina': 760, 'bekzod': 965, 'rustam': 1010}


def fam(over, skip=('rustam',)):
    out = []
    for c, x in DPOS.items():
        if c in skip:
            continue
        a = dict(char=c, x=x, y=FY, scale=0.62, facing=1 if x < 540 else -1, floor=True, expr='neutral')
        a.update(over.get(c, {}))
        out.append(a)
    return out


xon = [dict(type='xontaxta', x=540, y=1660, w=1040)]
PF = {
    'gulnora': dict(expr=[[p0, 'serious'], [S('l4'), 'surprised'], [S('l5'), 'angry'], [S('l6') + 1.0, 'thinking'],
                          [S('l7'), 'ashamed'], [S('l8') + 3.0, 'sad'], [S('door'), 'ashamed']],
                    hold=[[p0, 'list'], [S('flip'), 'daftar'], [S('back'), None]],
                    arms=[[p0, 'give'], [S('l4'), 'read'], [S('back'), 'lap']], turn=[[p0, 0.3], [S('l4'), 0.3],
                                                                                    [S('l4') + 0.2, 0.8]]),
    'buvi': dict(expr=[[p0, 'tired'], [S('l8'), 'smirk'], [S('l8') + 2.6, 'serious']], hold='tea', arms='phone',
                 turn=[[p0, 0.4], [S('l8') + 2.4, 0.4], [S('l8') + 2.7, 0.8]]),
    'shahzoda': dict(expr=[[p0, 'happy'], [S('l7') + 0.4, 'laughing'], [E('l7') + 0.5, 'neutral']], hold='phone',
                     arms='phone'),
    'madina': dict(expr=[[p0, 'neutral'], [S('l6'), 'shy'], [E('l6'), 'neutral'], [S('l7'), 'happy'],
                         [S('l9'), 'serious']], turn=-0.6),
    'bekzod': dict(expr=[[p0, 'worried'], [S('l4'), 'warm'], [E('l4'), 'neutral'], [S('back'), 'serious']],
                   hold=[[p0, None], [S('back'), 'daftar']], arms=[[p0, 'rest'], [S('back'), 'read']], turn=-0.6)}
pk = [(p0, 1.0, 540, 1180), (S('l3') - 0.1, 1.6, DPOS['gulnora'] + 40, 1300), (E('l3'), 1.6, DPOS['gulnora'] + 40, 1300)]
pk = follow(pk, [('l4', 'bekzod'), ('l5', 'gulnora'), ('l6', 'madina')], DPOS, 1.7, 1320)
pk += [(S('flip') + 0.1, 1.95, DPOS['gulnora'], 1310), (E('l7'), 2.0, DPOS['gulnora'], 1310),
       (S('l8') - 0.1, 1.7, DPOS['buvi'] + 40, 1320), (E('quiet'), 1.7, DPOS['buvi'] + 40, 1320),
       (S('back'), 1.5, DPOS['bekzod'] - 80, 1300), (E('l9'), 1.5, DPOS['bekzod'] - 80, 1300)]
shot(p0, E('l9'), 'dining', fam(PF), xon, cam(*pk),
     ov=[cap(p0 + 0.1, p0 + 1.2, "Ertasi kuni"),
         {"type": "nasiya", "t0": S('back') + 0.1, "t1": E('l9'), "y": 170, "write": 0.8}], fade_in=0.2)
r0 = E('l9')
shot(r0, E('painend'), 'dining', fam(dict(PF, rustam=dict(
    pose='stand', floor=False, scale=0.72, y=1560, x=1000, facing=-1, hold='tasbeh', arms='lap',
    expr=[[r0, 'serious'], [S('l10'), 'ashamed']], turn=[[r0, -0.5], [S('l10'), -0.5], [S('l10') + 1.6, 0.2]],
    move=[[r0, [1300, 1560]], [S('door'), [1300, 1560]], [E('door'), [1000, 1560]]])), skip=()),
     xon, cam((r0, 1.0, 540, 1180), (S('door') + 0.2, 1.0, 600, 1180), (S('l10') - 0.1, 1.5, 860, 1250),
              (E('painend'), 1.55, 860, 1250)))

# ================= SOLUTION: three cartons in the yard
s0 = S('hov')
m0 = S('mont') - s0
FILLS = [[m0 + 0.2, 1, 'k'], [m0 + 0.55, 1, 'servis'], [m0 + 0.9, 1, 'k'], [m0 + 1.25, 1, 'servis'],
         [m0 + 1.7, 0, 'k'], [m0 + 2.1, 2, 'k'], [S('l14') - s0 + 1.0, 0, 'old']]
CART = dict(type='cartons', x=540, y=1830, fills=FILLS)
HP = dict(madina=300, bekzod=780, gulnora=1000, buvi=110)
yard = [
    dict(char='madina', x=HP['madina'], y=1560, facing=1,
         expr=[[s0, 'warm'], [S('l11') + 0.3, 'shy'], [S('l11') + 2.0, 'serious'], [S('l13'), 'warm'], [S('mont'), 'happy']],
         arms=[[s0, 'rest'], [S('l11') + 2.0, 'point'], [E('l11'), 'rest']], turn=[[s0, 0.6]]),
    dict(char='bekzod', x=HP['bekzod'], y=1580, facing=-1,
         expr=[[s0, 'neutral'], [S('l12'), 'thinking'], [S('l13') + 1.0, 'warm'], [S('mont'), 'happy']],
         hold=[[s0, None], [S('mont'), 'korpa'], [S('mont') + 1.0, None]], arms=[[s0, 'rest'], [S('mont'), 'hold'],
                                                                              [S('mont') + 1.0, 'rest']]),
    dict(char='gulnora', x=HP['gulnora'], y=1600, facing=-1,
         expr=[[s0, 'worried'], [S('l11') + 2.0, 'thinking'], [S('gul'), 'serious'], [S('gul') + 0.6, 'warm'],
               [S('mont') + 1.5, 'happy']],
         hold=[[s0, 'daftar'], [S('gul') + 0.5, None], [S('mont') + 1.4, 'korpa'], [S('mont') + 1.75, None]],
         arms=[[s0, 'read'], [S('gul') + 0.5, 'rest'], [S('mont') + 1.4, 'hold'], [S('mont') + 1.75, 'rest']],
         gesture=[[S('gul') + 0.3, 'nod']]),
    dict(char='buvi', x=HP['buvi'], y=1600, facing=1, hold='oldkorpa', arms='hold',
         expr=[[s0, 'warm'], [S('l14'), 'proud'], [E('l14'), 'laughing']],
         move=[[s0, [-300, 1600]], [S('l14') - 0.6, [-300, 1600]], [S('l14') + 0.4, [HP['buvi'], 1600]]])]
sk = [(s0, 1.0, 540, 1150)]
sk = follow(sk, [('l11', 'madina'), ('l12', 'bekzod'), ('l13', 'madina')], HP, 1.35, 1230)
sk += [(S('gul'), 1.4, HP['gulnora'] - 60, 1230), (E('gul'), 1.4, HP['gulnora'] - 60, 1230),
       (S('mont') + 0.1, 1.0, 540, 1150), (E('mont'), 1.0, 540, 1150),
       (S('l14') + 0.1, 1.35, 260, 1230), (E('l14') + 0.2, 1.35, 260, 1230)]
shot(s0, E('l14') + 0.2, 'hovli', yard, [CART], cam(*sk), bgo={"mode": "day"},
     ov=[cap(s0 + 0.1, s0 + 1.1, "Hovli")], fade_in=0.2)
a0 = E('l14') + 0.2
shot(a0, E('ad'), 'hovli', [dict(char='bekzod', x=540, y=1600, facing=1, hold='phone', arms='phone', expr='warm')],
     [CART], cam((a0, 1.2, 540, 1200)), bgo={"mode": "day"},
     ov=[{"type": "elon", "t0": a0 + 0.1, "t1": E('ad'), "p1": 1.0, "p2": 2.0, "p3": 2.6}])
b0 = S('buyers')
shot(b0, E('buyers'), 'darvoza2',
     [dict(char='xaridor', x=600, y=1560, facing=-1, hold='carton', arms='hold', expr='happy',
           move=[[b0, [600, 1560]], [b0 + 0.3, [600, 1560]], [E('buyers'), [-150, 1560]]]),
      dict(char='qoshni3', x=820, y=1600, facing=-1, hold='korpa3', arms='hold', expr='happy',
           move=[[b0, [1250, 1600]], [b0 + 0.6, [1250, 1600]], [E('buyers'), [420, 1600]]]),
      dict(char='bekzod', x=880, y=1640, facing=-1, hold='money', arms='give', expr='happy', gesture=[[b0 + 0.4, 'nod']])],
     [], cam((b0, 1.05, 600, 1150), (E('buyers'), 1.1, 560, 1150)), bgo={"mode": "day"})
z0 = S('shz')
shot(z0, E('shz'), 'hovli',
     [dict(char='shahzoda', x=330, y=1620, facing=1, hold='phone', arms='phone',
           expr=[[z0, 'happy'], [z0 + 0.7, 'thinking']], turn=[[z0, 0], [z0 + 0.6, 0], [z0 + 0.9, 0.8]])],
     [dict(type='cartons', x=700, y=1800, fills=[[0, 1, 'k'], [0, 1, 'servis'], [0, 0, 'k'], [0, 2, 'k']])],
     cam((z0, 1.25, 420, 1220), (E('shz'), 1.3, 460, 1220)), bgo={"mode": "day"})

# ================= NUR: masjid gate, evening
n0 = S('mas')
MP = dict(rustam=330, bekzod=530, domla=800)
EVE = {"mode": "dawn"}
ma = lambda over: [
    dict(char='rustam', x=MP['rustam'], y=1600, facing=1, hold='carton', arms='hold', **over.get('rustam', {})),
    dict(char='bekzod', x=MP['bekzod'], y=1620, facing=1, hold='korpa', arms='hold', **over.get('bekzod', {})),
    dict(char='domla', x=MP['domla'], y=1580, facing=-1, **over.get('domla', {}))]
NA = {'rustam': dict(expr=[[n0, 'warm'], [S('l17'), 'worried'], [S('l18') + 2.5, 'thinking'], [E('l18'), 'warm']]),
      'bekzod': dict(expr=[[n0, 'warm'], [S('l20'), 'worried'], [S('l21') + 1.5, 'thinking']]),
      'domla': dict(expr=[[n0, 'happy'], [S('l16') + 1.2, 'warm'], [S('l18'), 'serious'], [S('l18') + 3.0, 'warm'],
                          [S('l21'), 'happy'], [S('l21') + 3.0, 'serious']],
                    arms=[[n0, 'rest'], [S('l16'), 'chest'], [E('l16'), 'rest']], gesture=[[S('l16') + 0.2, 'nod']])}
SADAQA = [dict(type='sadaqa_box', x=1000, y=1560), dict(type='wallwin', x=99999, y=0)][:1]
nk = [(n0, 1.0, 540, 1150)]
nk = follow(nk, [('l16', 'domla'), ('l17', 'rustam'), ('l18', 'domla')], MP, 1.35, 1220)
end_nur1 = E('nur1out') if HAS_VERSE else E('l18')
if HAS_VERSE:
    shot(n0, S('nur1in'), 'masjid_tash', ma(NA), SADAQA, cam(*nk), bgo=EVE,
         ov=[dark(0.25), cap(n0 + 0.1, n0 + 1.1, "Kechqurun · Masjid oldi")], fade_in=0.2)
    shot(S('nur1in'), E('nur1out'), 'masjid_tash', ma({}), SADAQA, cam((0, 1.35, MP['domla'], 1220)), bgo=EVE,
         ov=[dark(0.4), nur(S('nur1in'), E('nur1out'), "QUR'ONI KARIM", L['l19'][3],
                            "Isro surasi, 26–27-oyatlar · Muhammad Sodiq Muhammad Yusuf tarjimasi", size=44, y=640)])
    nk2 = [(end_nur1, 1.35, MP['domla'], 1220)]
else:
    nk2 = nk
nk2 = follow(nk2, [('l20', 'bekzod'), ('l21', 'domla')], MP, 1.35, 1220)
shot(n0 if not HAS_VERSE else end_nur1, S('nur2in'), 'masjid_tash', ma(NA), SADAQA, cam(*nk2), bgo=EVE,
     ov=[dark(0.25)] + ([] if HAS_VERSE else [cap(n0 + 0.1, n0 + 1.1, "Kechqurun · Masjid oldi")]),
     fade_in=0.0 if HAS_VERSE else 0.2)
shot(S('nur2in'), E('nur2out'), 'masjid_tash', ma({}), SADAQA, cam((0, 1.35, MP['domla'], 1220)), bgo=EVE,
     ov=[dark(0.4), nur(S('nur2in'), E('nur2out'), "HADIS",
                        "“Kim (amalini odamlarga) eshittirish uchun qilsa, Alloh uni (qiyomatda) eshittiradi. Kim ko'z-ko'z qilish uchun qilsa, Alloh uni ko'z-ko'z qiladi.”",
                        "Imom Buxoriy va Imom Muslim rivoyati", size=48, y=680,
                        pre="Payg'ambarimiz alayhissalom aytganlar:")])

# ================= MONEY: kitchen at night, the counter drops
k0 = S('kit')
POS = dict(gulnora=230, buvi=470, madina=700, bekzod=850, rustam=1010)
NIGHTK = {"mode": "eve", "plan": True}
mtab = [dict(type='kitchen_table', x=350, y=1640, w=560, items=['tea', 'daftar']),
        dict(type='money_stack', x=470, y=1645, top=1318)]


def meet(over, skip=()):
    base = [dict(char='gulnora', x=POS['gulnora'], y=1540, pose='sit', facing=1),
            dict(char='buvi', x=POS['buvi'], y=1540, pose='sit', facing=1),
            dict(char='madina', x=POS['madina'], y=1580, scale=0.95, facing=-1),
            dict(char='bekzod', x=POS['bekzod'], y=1600, facing=-1),
            dict(char='rustam', x=POS['rustam'], y=1560, facing=-1)]
    out = []
    for a in base:
        if a['char'] in skip:
            continue
        a.update(over.get(a['char'], {}))
        out.append(a)
    return out


KM = {'gulnora': dict(expr=[[k0, 'surprised'], [S('l23'), 'warm'], [S('l25'), 'laughing']],
                      hold=[[k0, None], [S('l24') + 1.5, 'daftar']], arms=[[k0, 'lap'], [S('l24') + 1.5, 'read']]),
      'buvi': dict(expr=[[k0, 'warm'], [S('l25'), 'laughing']], hold='tasbeh', arms='lap'),
      'madina': dict(expr=[[k0, 'happy'], [S('l25'), 'laughing']]),
      'bekzod': dict(expr=[[k0, 'happy']], hold=[[k0, 'money'], [k0 + 0.6, None]], arms=[[k0, 'give'], [k0 + 0.6, 'rest']]),
      'rustam': dict(expr=[[k0, 'serious'], [S('l24'), 'warm'], [S('l25'), 'happy']],
                     arms=[[k0, 'cross'], [S('l24'), 'point'], [E('l24'), 'rest']], gesture=[[E('l24') - 0.4, 'nod']])}
kk = [(k0, 1.0, 540, 1100), (S('cnt2'), 1.0, 540, 1100), (E('cnt2'), 1.0, 540, 1100),
      (S('l23') - 0.1, 1.35, POS['gulnora'] + 80, 1150), (E('l23'), 1.35, POS['gulnora'] + 80, 1150),
      (S('l24') - 0.1, 1.3, POS['rustam'] - 80, 1130), (E('l24'), 1.3, POS['rustam'] - 80, 1130),
      (S('l25') - 0.05, 1.3, POS['gulnora'] + 80, 1150), (E('laugh'), 1.0, 540, 1100)]
shot(k0, E('laugh'), 'kitchen3', meet(KM), mtab, cam(*kk), bgo=NIGHTK,
     ov=[cap(k0 + 0.1, k0 + 1.0, "Kechasi"),
         {"type": "counter3", "t0": S('cnt2'), "t1": S('l23') + 0.6, "value": "80 000 000", "big": True, "y": 150,
          "steps": [[0.9, "72 000 000", "−8 000 000"]]},
         {"type": "kvit", "t0": S("cnt2") + 0.2, "t1": S("l23"), "y": 1180, "stamp": 0.6}], fade_in=0.2)

# ================= CLIFFHANGER: Muqaddas opa sees the listing
q0 = S('muq')
muq = lambda over: dict(dict(char='muqaddas', x=540, y=1640, pose='sit', facing=1, hold='phone', arms='phone'), **over)
shot(q0, E('l27') + 0.2, 'ayvon2',
     [muq(dict(expr=[[q0, 'neutral'], [S('l26') - 0.2, 'surprised'], [S('l26') + 1.2, 'smirk'], [S('l27'), 'smirk']],
               turn=[[q0, 0], [S('l27'), 0], [S('l27') + 0.2, 0.6]]))],
     [], cam((q0, 1.2, 540, 1180), (S('l26'), 1.55, 540, 1200), (E('l26'), 1.6, 540, 1200),
             (S('l27'), 1.85, 560, 1180), (E('l27') + 0.2, 1.9, 560, 1180)), bgo={"mode": "eve"},
     ov=[cap(q0 + 0.1, q0 + 1.0, "Qo'shni hovli"), {"type": "muqphone", "t0": q0 + 0.4, "t1": E('muq'), "zoom": 0.7}],
     fade_in=0.2)
g0 = E('l27') + 0.2
shot(g0, E('hold'), 'kitchen3',
     meet({'gulnora': dict(expr=[[g0, 'warm'], [S('pale'), 'scared']], hold='tea', arms='phone'),
           'buvi': dict(expr=[[g0, 'warm'], [S('pale') + 0.2, 'worried']], hold='tasbeh', arms='lap'),
           'madina': dict(expr=[[g0, 'warm'], [S('pale') + 0.3, 'worried']])}, skip=('rustam', 'bekzod')),
     mtab[:1], cam((g0, 1.2, 380, 1150), (S('pale'), 1.2, 380, 1150), (S('pale') + 0.2, 1.75, POS['gulnora'] + 40, 1150),
                   (E('hold'), 1.8, POS['gulnora'] + 40, 1150)), bgo=NIGHTK,
     ov=[{"type": "voicemsg", "t0": g0 + 0.1, "t1": S('pale') + 0.1, "steps": [[0.3, 1], [1.0, 5], [1.7, 17]]},
         {"type": "counter3", "t0": S('l28'), "t1": E('hold'), "value": "72 000 000", "y": 120, "hold_end": True}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 5-qism",
          "lines": ["Shkafingizda ochilmagan", "sep bormi?", "Izohda yozing!"]}])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'rustam', 'gulnora', 'shahzoda', 'buvi', 'domla',
                                         'muqaddas', 'xaridor', 'qoshni3']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 5-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines, verse=%s' % (TOTAL, len(shots), len(lines), HAS_VERSE))
