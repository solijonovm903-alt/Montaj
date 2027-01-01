"""Builds episode.json for Odamlar nima deydi ep16 "Kuyov tomoni" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep16'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.5), ('l', 'l1', 0), ('p', 'kal', 1.0), ('l', 'l2', 0), ('p', 'p2', 0.5), ('p', 'cnt', 2.2),
       ('p', 'p3', 0.3), ('l', 'l3', 0), ('l', 'l4', 0.3), ('p', 'p4', 0.8), ('l', 'l5', 0), ('p', 'p5', 0.6),
       ('p', 'ust', 0.6), ('l', 'l6', 0), ('l', 'l7', 0.3), ('l', 'l8', 0.4), ('l', 'l9', 0.3), ('p', 'tak', 4.0),
       ('p', 'oy', 0.4), ('l', 'l10', 0), ('p', 'p10', 1.6),
       ('p', 'qud', 0.4), ('l', 'l11', 0), ('l', 'l12', 0.3), ('l', 'l13', 0.3), ('p', 'p13', 0.9), ('l', 'l14', 0), ('p', 'p14', 0.8),
       ('p', 'tun', 0.4), ('l', 'l15', 0), ('p', 'p15', 1.2), ('l', 'l16', 0), ('p', 'frz', 0.4), ('p', 'hold', 1.0), ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ()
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
# ---------------- HOOK: the calculator
h0 = S('h0')
shot(h0, S('cnt'), 'living_room',
     [dict(char='rustam', x=130, y=FY, scale=SC, facing=1, expr=[[h0, 'worried'], [S('l2'), 'scared']], arms='rest'),
      dict(char='gulnora', x=330, y=FY, scale=SC, facing=1, expr=[[h0, 'neutral'], [S('l1') + 4.5, 'worried'], [S('l2'), 'scared']],
           arms=[[h0, 'rest'], [S('l2'), 'forehead']]),
      dict(char='qudagay', x=740, y=FY, scale=SC, facing=-1, pose='sit', hold=[[h0, 'calc']], expr=[[h0, 'happy'], [S('l1') + 4.0, 'proud']],
           arms=[[h0, 'lap'], [S('l1') + 0.3, 'give'], [E('kal'), 'lap']])],
     [dict(type='sofa', x=820, y=FY)],
     cam((h0, 1.0, 540, 1150), (S('l2') - 0.5, 1.0, 540, 1150), (S('l2') - 0.1, 1.5, 330, 1250), (E('p2'), 1.5, 330, 1250)),
     bgo={"mode": "eve"}, fade_in=0.2,
     ov=[{"type": "kalk", "t0": S('l1') + 4.0, "t1": S('l2') - 0.5, "x": 560, "y": 450, "sc": 0.66}])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "59 000 000", "roll": 0.4, "big": True, "y": 560},
         {"type": "toykun", "t0": c0 + 0.6, "t1": E('cnt'), "days": 40, "y": 1010},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "16-qism · Kuyov tomoni"}])
r0 = E('cnt')
shot(r0, S('ust'), 'living_room',
     [dict(char='rustam', x=130, y=FY, scale=SC, facing=1, expr=[[r0, 'ashamed'], [S('l4') + 1.0, 'surprised'], [S('p4'), 'ashamed']], arms='rest'),
      dict(char='gulnora', x=330, y=FY, scale=SC, facing=1, expr='worried', arms='rest', turn=[[r0, -0.5]]),
      dict(char='qudagay', x=740, y=FY, scale=SC, facing=-1, pose='sit', expr=[[r0, 'proud'], [S('l4'), 'angry'], [E('l4'), 'proud']],
           arms=[[r0, 'lap'], [S('l4'), 'shrug'], [E('l4'), 'lap']])],
     [dict(type='sofa', x=820, y=FY)],
     cam((r0, 1.45, 180, 1250), (E('l3'), 1.45, 180, 1250), (S('l4') - 0.1, 1.45, 740, 1250), (E('l4'), 1.45, 740, 1250),
         (S('p4'), 1.6, 160, 1230), (E('p5'), 1.6, 160, 1230)), bgo={"mode": "eve"})
# ---------------- WORKSHOP: man to man
u0 = S('ust')
TT = S('tak')
shot(u0, S('oy'), 'qurilish',
     [dict(char='bekzod', x=260, y=1630, facing=1, expr=[[u0, 'warm'], [S('l6'), 'serious'], [S('l8'), 'warm'], [S('l9') + 1.0, 'happy']],
           arms=[[u0, 'wave'], [u0 + 0.8, 'rest'], [S('l8'), 'give'], [E('l8'), 'rest'], [S('tak'), 'point']]),
      dict(char='jahongir', x=760, y=1630, facing=-1, hold=[[u0, 'reyka'], [S('l6'), None]], arms=[[u0, 'cheer'], [S('l6'), 'rest'], [S('l7') + 2.5, 'chest'], [E('l7'), 'rest']],
           expr=[[u0, 'serious'], [S('l6') + 1.5, 'shy'], [S('l7') + 3.0, 'worried'], [S('l8') + 4.0, 'thinking'], [S('l9'), 'proud'], [E('l9'), 'happy']])],
     [], cam((u0, 1.0, 510, 1150), (S('l6'), 1.25, 350, 1210), (E('l6'), 1.25, 350, 1210), (S('l7') - 0.1, 1.4, 720, 1240), (E('l7'), 1.4, 720, 1240),
             (S('l8') - 0.1, 1.3, 330, 1220), (E('l8'), 1.3, 330, 1220), (S('l9') - 0.1, 1.4, 720, 1240), (E('l9'), 1.4, 720, 1240), (S('tak'), 1.0, 510, 1150)),
     bgo=DAY, fade_in=0.15,
     ov=[cap(u0 + 0.05, u0 + 1.3, "Jahongirning ustaxonasi"),
         {"type": "rules3", "t0": TT, "t1": E('tak'), "y": 110, "title": "TAKLIF",
          "items": ["Nikoh: masjidda", "To'y: 150 kishi, hovlida", "Xarajat: ikki tomon teng", "Tejalgani: yosh oilaga"],
          "times": [0.3, 1.1, 1.9, 2.7]}])
# ---------------- PAYMENT (montage, the plan works)
o0 = S('oy')
shot(o0, S('qud'), 'choyxona',
     [dict(char='rustam', x=300, y=1630, facing=1, hold=[[o0, 'envelope'], [S('l10') + 1.6, None]], arms=[[o0, 'hold'], [S('l10') + 1.2, 'give'], [S('l10') + 2.0, 'rest']],
           expr=[[o0, 'serious'], [S('l10') + 2.0, 'proud']]),
      dict(char='ziyod', x=760, y=1630, facing=-1, hold=[[o0, None], [S('l10') + 1.6, 'envelope']], arms=[[o0, 'rest'], [S('l10') + 1.2, 'give'], [S('l10') + 2.0, 'hold']],
           expr=[[o0, 'serious'], [S('l10') + 2.2, 'surprised']])],
     [], cam((o0, 1.0, 530, 1150), (E('p10'), 1.0, 530, 1150)), fade_in=0.1,
     ov=[cap(o0 + 0.05, o0 + 1.3, "Oyning birinchi kuni"),
         {"type": "counter3", "t0": S('l10') + 2.6, "t1": S('qud'), "value": "59 000 000", "big": True, "y": 150,
          "steps": [[0.5, "55 000 000", "−4 000 000 · jadval bo'yicha"]]}])
# ---------------- PROPOSAL TO THE MOTHER
q0 = S('qud')
shot(q0, S('tun'), 'dining',
     [dict(char='bekzod', x=130, y=1630, facing=1, expr=[[q0, 'serious'], [S('p14'), 'happy']], arms='rest'),
      dict(char='jahongir', x=330, y=1630, facing=1, hold=[[q0, 'qogoz'], [S('l11') + 2.2, None]], arms=[[q0, 'hold'], [S('l11') + 1.8, 'give'], [S('l11') + 2.6, 'rest'], [S('l13'), 'chest'], [E('l13'), 'rest']],
           expr=[[q0, 'worried'], [S('l13'), 'serious'], [E('l13'), 'warm'], [S('p14'), 'happy']]),
      dict(char='qudagay', x=760, y=1630, facing=-1, hold=[[q0, None], [S('l11') + 2.2, 'qogoz']], arms=[[q0, 'rest'], [S('l11') + 1.8, 'give'], [S('l11') + 2.6, 'read'], [S('l12'), 'chest'], [E('l12'), 'read'], [S('l14'), 'rest']],
           expr=[[q0, 'neutral'], [S('l11') + 2.6, 'surprised'], [S('l12'), 'sad'], [S('p13'), 'thinking'], [S('l14') + 1.5, 'warm']])],
     [], cam((q0, 1.0, 450, 1150), (S('l12') - 0.1, 1.45, 740, 1240), (E('l12'), 1.45, 740, 1240), (S('l13') - 0.1, 1.45, 340, 1240), (E('l13'), 1.45, 340, 1240),
             (S('p13'), 1.45, 740, 1240), (E('l14'), 1.45, 740, 1240), (S('p14'), 1.0, 450, 1150)),
     fade_in=0.15, ov=[cap(q0 + 0.05, q0 + 1.3, "Qudag'ayning uyi")])
# ---------------- CLIFF: Shahzoda scrolling
n0 = S('tun')
shot(n0, E('hold'), 'bedroom',
     [dict(char='shahzoda', x=330, y=1630, facing=1, arms='phone', expr=[[n0, 'happy'], [S('l16'), 'shy']], turn=[[n0, 0.3]])],
     [], cam((n0, 1.0, 540, 1150), (S('l16') - 0.2, 1.35, 480, 1180), (E('hold'), 1.4, 480, 1180)), fade_in=0.2,
     ov=[{"type": "lenta", "t0": S('l15') + 0.8, "t1": E('hold'), "x": 790, "y": 560, "sc": 0.62},
         {"type": "toykun", "t0": S('frz'), "t1": E('hold'), "days": 40, "y": 250, "x": 400},
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 16-qism",
          "lines": ["Sizningcha, to'y xarajatini", "kim ko'tarishi kerak?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'rustam', 'gulnora', 'ziyod', 'qudagay', 'jahongir', 'shahzoda']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 16-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
