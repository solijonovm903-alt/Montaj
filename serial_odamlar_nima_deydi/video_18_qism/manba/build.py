"""Builds episode.json for Odamlar nima deydi ep18 "Shahzodaning tanlovi" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep18'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.6), ('l', 'l1', 0), ('l', 'l2', 0.3), ('p', 'p2', 1.2), ('p', 'cnt', 2.2),
       ('p', 'p3', 0.3), ('l', 'l3', 0), ('l', 'l4', 0.4), ('l', 'l5', 0.4), ('l', 'l6', 0.3), ('p', 'p6', 0.5),
       ('p', 'dok', 0.4), ('l', 'l7', 0), ('l', 'l8', 0.4), ('p', 'p8', 0.4),
       ('p', 'ziy', 0.3), ('l', 'l9', 0), ('p', 'myo', 1.8),
       ('p', 'has', 0.4), ('l', 'l10', 0), ('l', 'l11', 0.3), ('p', 'n1in', 0.4), ('l', 'l12', 0), ('p', 'n1out', 1.0),
       ('l', 'l13', 0.2), ('p', 'hcnt', 3.4),
       ('p', 'tun', 0.4), ('l', 'l14', 0), ('l', 'l15', 0.4), ('p', 'frz', 0.4), ('p', 'hold', 1.0), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l12",)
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
# ---------------- HOOK: deleting 312 saved pictures
h0 = S('h0')
shot(h0, S('cnt'), 'bedroom',
     [dict(char='shahzoda', x=330, y=1630, facing=1, arms='phone', expr=[[h0, 'sad'], [S('l2'), 'crying'], [S('p2'), 'serious']], turn=[[h0, 0.3]])],
     [], cam((h0, 1.0, 540, 1150), (S('l2') - 0.3, 1.0, 540, 1150), (E('p2'), 1.0, 540, 1150)), fade_in=0.3,
     ov=[{"type": "saqlangan", "t0": h0 + 0.3, "t1": S('cnt'), "x": 790, "y": 560, "sc": 0.62, "n": 312,
          "tstart": S('l1') + 3.5 - h0 - 0.3, "dur": E('p2') - S('l1') - 4.0}])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "55 000 000", "roll": 0.4, "big": True, "y": 560},
         {"type": "toykun", "t0": c0 + 0.6, "t1": E('cnt'), "days": 30, "y": 1010},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "18-qism · Shahzodaning tanlovi"}])
# ---------------- MORNING: her choice
r0 = E('cnt')
shot(r0, S('dok'), 'dining',
     [dict(char='rustam', x=130, y=1630, facing=1, hold='tasbeh', expr=[[r0, 'sad'], [S('l3') + 2.0, 'surprised'], [S('l5'), 'thinking'], [S('l6') + 2.0, 'warm']], arms='rest'),
      dict(char='gulnora', x=320, y=1630, facing=1, expr=[[r0, 'worried'], [S('l3') + 2.0, 'surprised'], [S('l4'), 'crying'], [E('l4'), 'warm']],
           arms=[[r0, 'rest'], [S('l4'), 'chest'], [E('l4'), 'rest']]),
      dict(char='shahzoda', x=760, y=1630, facing=-1, expr=[[r0, 'serious'], [S('l3') + 3.0, 'warm'], [S('l6'), 'happy']],
           arms=[[r0, 'rest'], [S('l3'), 'chest'], [E('l3'), 'rest'], [S('l6'), 'phone'], [E('l6'), 'rest']])],
     [], cam((r0, 1.0, 450, 1150), (S('l3') - 0.1, 1.4, 740, 1240), (E('l3'), 1.4, 740, 1240), (S('l4') - 0.1, 1.4, 320, 1240), (E('l4'), 1.4, 320, 1240),
             (S('l5') - 0.1, 1.4, 150, 1240), (E('l5'), 1.4, 150, 1240), (S('l6') - 0.1, 1.4, 740, 1240), (E('p6'), 1.4, 740, 1240)),
     fade_in=0.2, ov=[cap(r0 + 0.05, r0 + 1.3, "Ertalab")])
# ---------------- SHOP: rolls sell out
d0 = S('dok')
shot(d0, S('ziy'), 'matodokon',
     [dict(char='rustam', x=300, y=1630, facing=1, expr=[[d0, 'surprised'], [S('l7') + 2.0, 'happy'], [S('l8'), 'serious']],
           hold=[[d0, None], [S('l8'), 'envelope']], arms=[[d0, 'rest'], [S('l8'), 'hold']]),
      dict(char='shahzoda', x=760, y=1630, facing=-1, arms='phone', expr=[[d0, 'happy'], [S('l8'), 'proud']])],
     [], cam((d0, 1.0, 540, 1150), (E('l7'), 1.0, 540, 1150), (S('l8') - 0.1, 1.35, 330, 1220), (E('p8'), 1.35, 330, 1220)),
     bgo={"sold_t0": d0 + 0.3, "sold_t1": E('l7')}, fade_in=0.1,
     ov=[{"type": "counter3", "t0": S('l7') + 1.8, "t1": E('l7') + 0.6, "value": "+21 000 000", "big": True, "y": 150}])
# ---------------- ZIYOD: closed
z0 = S('ziy')
shot(z0, S('has'), 'choyxona',
     [dict(char='rustam', x=300, y=1630, facing=1, hold=[[z0, 'envelope'], [z0 + 0.9, None]], arms=[[z0, 'give'], [z0 + 1.0, 'rest']], expr=[[z0, 'serious'], [S('myo'), 'proud']]),
      dict(char='ziyod', x=760, y=1630, facing=-1, hold=[[z0, None], [z0 + 0.9, 'envelope']], arms=[[z0, 'give'], [z0 + 1.0, 'hold']],
           expr=[[z0, 'surprised'], [S('l9') + 2.5, 'serious']])],
     [], cam((z0, 1.0, 530, 1150), (S('l9'), 1.35, 720, 1220), (E('l9'), 1.35, 720, 1220), (S('myo'), 1.0, 530, 1150), (E('myo'), 1.0, 530, 1150)),
     fade_in=0.1, ov=[{"type": "muhr", "t0": S('myo'), "t1": E('myo'), "y": 480, "text": "YOPILDI ✓", "sub": "Ziyod aka · foizli qarz"}])
# ---------------- HASAN: no delay
v0 = S('has')
NI, NO = S('n1in'), E('n1out')
hact = [dict(char='bekzod', x=130, y=1630, facing=1, expr=[[v0, 'serious'], [S('l13'), 'happy']], arms='rest'),
        dict(char='rustam', x=340, y=1630, facing=1, hold=[[v0, 'envelope'], [S('l11') + 1.0, None]], arms=[[v0, 'hold'], [S('l11'), 'give'], [S('l11') + 1.2, 'chest'], [NO, 'rest']],
             expr=[[v0, 'warm'], [S('l11'), 'serious'], [NO, 'happy']]),
        dict(char='hasan', x=720, y=1630, facing=-1, hold=[[v0, None], [S('l11') + 1.0, 'envelope']],
             expr=[[v0, 'surprised'], [E('l10'), 'warm'], [S('l13'), 'laughing'], [E('l13'), 'happy']],
             arms=[[v0, 'rest'], [S('l10'), 'shrug'], [E('l10'), 'rest'], [S('l11') + 0.9, 'give'], [S('l11') + 1.6, 'hold'], [S('l13'), 'give']])]
shot(v0, NI, 'darvoza2', hact, [], cam((v0, 1.0, 470, 1150), (S('l10') - 0.1, 1.35, 700, 1220), (E('l10'), 1.35, 700, 1220),
                                       (S('l11') - 0.1, 1.35, 360, 1220), (NI, 1.35, 360, 1220)), bgo=DAY, fade_in=0.1)
shot(NI, NO, 'darvoza2', hact, [], cam((NI, 1.35, 360, 1220)), bgo=DAY,
     ov=[dark(0.5), nur(NI, NO, "HADIS", "“Boy kishining (qarzni) cho'zishi zulmdir.”",
                        "Abu Hurayra (r.a.) rivoyati · Imom Buxoriy, Imom Muslim", size=56)])
HC = S('hcnt')
shot(NO, S('tun'), 'darvoza2', hact, [], cam((NO, 1.35, 700, 1220), (E('l13'), 1.35, 700, 1220), (HC, 1.0, 470, 1150), (E('hcnt'), 1.0, 470, 1150)), bgo=DAY,
     ov=[{"type": "counter3", "t0": HC, "t1": E('hcnt'), "value": "55 000 000", "big": True, "y": 150,
          "steps": [[0.5, "44 000 000", "−8 mln Ziyod aka · −3 mln do'kon"], [1.7, "34 000 000", "−10 mln Hasan tog'a · yopildi"]]}])
# ---------------- CLIFF: where will it be?
n0 = S('tun')
shot(n0, E('hold'), 'eskihovli',
     [dict(char='rustam', x=130, y=1630, facing=1, expr=[[n0, 'happy'], [S('l14') + 2.0, 'worried']], arms='rest', turn=[[n0, 0], [S('l15'), -0.6]]),
      dict(char='gulnora', x=320, y=1630, facing=1, expr=[[n0, 'warm'], [S('l14') + 2.0, 'worried']], arms='rest', turn=[[n0, 0], [S('l15'), -0.6]]),
      dict(char='bekzod', x=520, y=1630, facing=1, expr=[[n0, 'warm'], [S('l14') + 2.5, 'thinking']], arms='rest', turn=[[n0, 0], [S('l15'), -0.6]]),
      dict(char='shahzoda', x=780, y=1630, facing=-1, arms='phone', expr=[[n0, 'happy'], [S('l14') + 1.5, 'worried']])],
     [], cam((n0, 1.0, 470, 1150), (S('l14') - 0.1, 1.35, 740, 1220), (E('l14'), 1.35, 740, 1220), (S('l15'), 1.0, 540, 1100), (E('hold'), 0.95, 540, 1080)),
     fade_in=0.2, ov=[cap(n0 + 0.05, n0 + 1.3, "Kechqurun"),
                      {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
                      {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 18-qism",
          "lines": ["Siz to'yni hovlida qilardingizmi", "yoki to'yxonada?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'rustam', 'gulnora', 'shahzoda', 'ziyod', 'hasan', 'domla', 'jahongir']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 18-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
