"""Builds episode.json for Odamlar nima deydi ep19 "Hovlidagi to'y" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep19'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.8), ('l', 'l1', 0), ('p', 'p1', 0.6), ('p', 'cnt', 2.2),
       ('p', 'p2', 0.3), ('l', 'l2', 0), ('l', 'l3', 0.4), ('l', 'l4', 0.4), ('l', 'l5', 0.3), ('p', 'sm', 3.4),
       ('p', 'dok', 4.6),
       ('p', 'mah', 0.4), ('l', 'l6', 0), ('l', 'l7', 0.3), ('l', 'l8', 0.3), ('l', 'l9', 0.3),
       ('p', 'n1in', 0.4), ('l', 'l10', 0), ('p', 'n1out', 1.0),
       ('p', 'mont', 4.4), ('l', 'l11', 0), ('p', 'p11', 0.6),
       ('p', 'kech', 0.4), ('l', 'l12', 0), ('p', 'p12', 0.8), ('p', 'tong', 0.5), ('l', 'l13', 0), ('p', 'storm', 1.6),
       ('p', 'frz', 0.4), ('p', 'hold', 1.0), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l10",)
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
# ---------------- HOOK
h0 = S('h0')
shot(h0, S('cnt'), 'hovlitamir',
     [dict(char='bekzod', x=540, y=1630, facing=1, expr=[[h0, 'serious'], [S('l1'), 'proud']], arms=[[h0, 'rest'], [S('l1'), 'point'], [E('l1') + 0.3, 'hips']],
           turn=[[h0, 0.0]])],
     [], cam((h0, 1.0, 540, 1150), (S('l1') - 0.2, 1.0, 540, 1150), (E('p1'), 1.35, 540, 1200)), bgo=DAY, fade_in=0.3,
     ov=[dict(cap(h0 + 0.1, h0 + 1.5, "Bizning hovli"), y=860)])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "34 000 000", "roll": 0.4, "big": True, "y": 560},
         {"type": "toykun", "t0": c0 + 0.6, "t1": E('cnt'), "days": 10, "y": 1010},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "19-qism · Hovlidagi to'y"}])
# ---------------- THE LAST QUESTION + estimate
r0 = E('cnt')
SM = S('sm')
shot(r0, S('dok'), 'hovlitamir',
     [dict(char='rustam', x=130, y=1630, facing=1, hold='tasbeh', expr=[[r0, 'thinking'], [S('l3'), 'warm'], [S('l4'), 'serious'], [SM, 'happy']], arms='rest'),
      dict(char='gulnora', x=330, y=1630, facing=1, expr=[[r0, 'worried'], [S('l3') + 2.0, 'surprised'], [E('l3'), 'warm']],
           arms=[[r0, 'rest'], [S('l2'), 'shrug'], [E('l2'), 'rest']]),
      dict(char='bekzod', x=580, y=1630, facing=-1, hold=[[r0, None], [S('l4'), 'list']], expr=[[r0, 'warm'], [S('l4'), 'serious'], [S('l5'), 'proud']],
           arms=[[r0, 'rest'], [S('l4'), 'read'], [SM, 'rest']]),
      dict(char='shahzoda', x=800, y=1630, facing=-1, expr=[[r0, 'worried'], [S('l3') + 2.0, 'happy']], arms='rest')],
     [], cam((r0, 1.4, 330, 1240), (E('l2'), 1.4, 330, 1240), (S('l3') - 0.1, 1.4, 150, 1240), (E('l3'), 1.4, 150, 1240),
             (S('l4') - 0.1, 1.4, 580, 1240), (E('l4'), 1.4, 580, 1240), (S('l5'), 1.0, 470, 1150), (E('sm'), 1.0, 470, 1150)),
     bgo=DAY, ov=[{"type": "rules3", "t0": SM - 0.2, "t1": E('sm'), "y": 110, "title": "SMETA",
                   "items": ["To'yxona 150 mln → hovli 25 mln", "Ikki tomon teng", "Naqd, qo'shimcha ishdan", "Yangi qarz: 0 so'm"],
                   "times": [0.2, 0.9, 1.6, 2.3]}])
# ---------------- SHOP (ad slot, brandless)
d0 = S('dok')
shot(d0, E('dok'), 'qurilish',
     [dict(char='rustam', x=300, y=1640, facing=1, hold=[[d0, None], [d0 + 2.2, 'kbag']], arms=[[d0, 'point'], [d0 + 1.4, 'rest'], [d0 + 2.2, 'hold']], expr=[[d0, 'thinking'], [d0 + 2.2, 'happy']]),
      dict(char='bekzod', x=760, y=1640, facing=-1, hold='list', arms='read', expr=[[d0, 'serious'], [d0 + 2.4, 'proud']], gesture=[[d0 + 2.0, 'nod']])],
     [], cam((d0, 1.0, 540, 1100), (E('dok'), 1.15, 540, 1150)), fade_in=0.15,
     ov=[dict(cap(d0 + 0.3, E('dok') - 0.2, "Kraska · Lyustra · Dekor"), y=1460)])
# ---------------- NEIGHBOURS ARRIVE
m0 = S('mah')
NI, NO = S('n1in'), E('n1out')
mact = [dict(char='bekzod', x=110, y=1630, facing=1, expr=[[m0, 'surprised'], [S('l7'), 'happy']], arms='rest'),
        dict(char='buvi', x=290, y=1630, facing=1, expr=[[m0, 'happy'], [S('l9'), 'serious'], [NO, 'warm']], arms=[[m0, 'rest'], [S('l9'), 'chest']]),
        dict(char='muqaddas', x=560, y=1630, facing=-1, hold='valik', expr=[[m0, 'happy'], [S('l7'), 'proud']], arms='raise',
             move=[[m0, [1250, 1630]], [m0 + 0.2, [1250, 1630]], [S('l6') + 2.2, [560, 1630]]]),
        dict(char='hasan', x=800, y=1630, facing=-1, expr=[[m0, 'happy'], [S('l8'), 'laughing'], [E('l8'), 'warm']], arms=[[m0, 'rest'], [S('l8'), 'cheer'], [E('l8'), 'rest']],
             move=[[m0, [1450, 1630]], [m0 + 0.5, [1450, 1630]], [S('l6') + 2.6, [800, 1630]]]),
        dict(char='sardor', x=980, y=1630, facing=-1, hold='reyka', arms='cheer', expr='happy',
             move=[[m0, [1650, 1630]], [m0 + 0.8, [1650, 1630]], [S('l6') + 3.0, [980, 1630]]])]
shot(m0, NI, 'hovlitamir', mact, [],
     cam((m0, 1.0, 540, 1150), (E('l6'), 1.0, 540, 1150), (S('l7') - 0.1, 1.4, 560, 1240), (E('l7'), 1.4, 560, 1240),
         (S('l8') - 0.1, 1.4, 800, 1240), (E('l8'), 1.4, 800, 1240), (S('l9') - 0.1, 1.4, 290, 1240), (NI, 1.4, 290, 1240)), bgo=DAY, fade_in=0.15)
for a in mact:
    a.pop('move', None)
mact[2]['x'], mact[3]['x'], mact[4]['x'] = 560, 800, 980
shot(NI, NO, 'hovlitamir', mact, [], cam((NI, 1.4, 290, 1240)), bgo=DAY,
     ov=[dark(0.5), nur(NI, NO, "HADIS",
                        "“Mo'min mo'min uchun xuddi bir bino kabidir, uning bir qismi boshqa qismini mahkam tutib turadi.”",
                        "Abu Muso al-Ash'ariy (r.a.) rivoyati · Imom Buxoriy, Imom Muslim", size=48)])
# ---------------- MONTAGE: ten days of work
t0 = S('mont')
MT = [t0, t0 + 1.1, t0 + 2.2, t0 + 3.3]
shot(NO, S('kech'), 'hovlitamir',
     [dict(char='sardor', x=120, y=1630, facing=1, hold='reyka', arms=[[NO, 'cheer'], [t0 + 1.5, 'raise'], [t0 + 2.5, 'cheer']], expr='happy'),
      dict(char='gulnora', x=330, y=1630, facing=1, expr=[[NO, 'happy'], [S('l11'), 'crying'], [E('l11'), 'warm']], arms=[[NO, 'rest'], [S('l11'), 'chest']]),
      dict(char='muqaddas', x=600, y=1630, facing=-1, hold='valik', arms='raise', expr='happy'),
      dict(char='hasan', x=860, y=1630, facing=-1, arms=[[NO, 'raise'], [t0 + 3.4, 'rest']], expr=[[NO, 'serious'], [t0 + 3.4, 'laughing']])],
     [], cam((NO, 1.0, 540, 1150), (E('mont'), 1.0, 540, 1150), (S('l11') - 0.1, 1.4, 340, 1240), (E('p11'), 1.4, 340, 1240)),
     bgo={"mode": "day", "fix_t0": t0, "fix_t1": t0 + 3.4, "lights_t": t0 + 3.0},
     ov=[{"type": "toykun", "t0": MT[0], "t1": MT[1], "days": 7, "y": 330},
         {"type": "toykun", "t0": MT[1], "t1": MT[2], "days": 4, "y": 330},
         {"type": "toykun", "t0": MT[2], "t1": MT[3], "days": 2, "y": 330},
         {"type": "toykun", "t0": MT[3], "t1": E('mont'), "days": 1, "y": 330}])
# ---------------- EVENING BEFORE
k0 = S('kech')
shot(k0, S('tong'), 'hovlitamir',
     [dict(char='buvi', x=120, y=1630, facing=1, expr='happy', arms='rest'),
      dict(char='rustam', x=300, y=1630, facing=1, hold='tasbeh', expr='happy', arms='rest', turn=[[k0, -0.5]]),
      dict(char='gulnora', x=480, y=1630, facing=1, expr='warm', arms='chest', turn=[[k0, -0.5]]),
      dict(char='shahzoda', x=680, y=1630, facing=-1, expr='happy', arms='chest'),
      dict(char='bekzod', x=880, y=1630, facing=-1, expr='proud', arms='hips')],
     [], cam((k0, 1.0, 540, 1100), (E('p12'), 1.05, 540, 1120)), bgo={"mode": "eve", "worn": 0.0, "lights_t": k0 - 5}, fade_in=0.2)
# ---------------- STORM (cliff)
g0 = S('tong')
shot(g0, E('hold'), 'hovlitamir',
     [dict(char='shahzoda', x=540, y=1630, facing=1, expr=[[g0, 'sad'], [S('storm'), 'scared'], [S('storm') + 0.6, 'worried']], arms=[[g0, 'rest'], [S('storm') + 0.1, 'chest']],
           turn=[[g0, 0.0]])],
     [], cam((g0, 1.0, 540, 1000), (S('storm'), 1.0, 540, 1000), (S('frz'), 1.25, 540, 1150), (E('hold'), 1.25, 540, 1150)),
     bgo={"mode": "dawn", "worn": 0.0, "storm": True}, fade_in=0.2,
     ov=[{"type": "chaqmoq", "t0": S('storm'), "t1": S('frz'), "at": [0.1, 1.0], "x": 760},
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 19-qism",
          "lines": ["Sizning mahallangizda ham", "shunday yordam berishadimi?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'rustam', 'gulnora', 'shahzoda', 'buvi', 'muqaddas', 'hasan', 'sardor', 'domla']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 19-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
