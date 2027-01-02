"""Builds episode.json for Odamlar nima deydi ep17 "Muqaddas opaning siri" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep17'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.9), ('l', 'l1', 0), ('p', 'p1', 0.3), ('l', 'l2', 0), ('p', 'p2', 0.5), ('p', 'cnt', 2.2),
       ('p', 'p3', 0.3), ('l', 'l3', 0), ('l', 'l4', 0.4), ('l', 'l5', 0.4), ('p', 'p5', 0.6),
       ('l', 'l6', 0), ('p', 'reja', 3.6), ('l', 'l7', 0), ('l', 'l8', 0.3), ('l', 'l9', 0.3),
       ('p', 'n1in', 0.5), ('l', 'l10', 0), ('p', 'n1out', 1.0),
       ('p', 'uzr', 0.5), ('l', 'l11', 0), ('p', 'p11', 1.6), ('l', 'l12', 0), ('p', 'p12', 0.7),
       ('p', 'tun', 0.4), ('l', 'l13', 0), ('p', 'p13', 0.6), ('l', 'l14', 0), ('p', 'frz', 0.5), ('p', 'hold', 1.0), ('p', 'end', 3.4)]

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
SC = 0.8
FY = 1640
DAY = {"mode": "day"}
# ---------------- HOOK: knock at night
h0 = S('h0')
shot(h0, S('cnt'), 'darvoza2',
     [dict(char='muqaddas', x=720, y=1630, facing=-1, expr=[[h0, 'crying']], arms=[[h0, 'rest'], [h0 + 0.2, 'raise'], [h0 + 0.9, 'rest'], [S('l2'), 'forehead']]),
      dict(char='gulnora', x=-160, y=1630, facing=1, expr=[[h0, 'neutral'], [S('p1'), 'surprised'], [S('l2') + 0.8, 'worried']], arms='rest',
           move=[[h0, [-160, 1630]], [S('l1') + 3.0, [-160, 1630]], [S('p1'), [330, 1630]]])],
     [], cam((h0, 1.0, 540, 1150), (S('l2') - 0.2, 1.0, 540, 1150), (S('l2') + 0.3, 1.45, 700, 1240), (E('p2'), 1.45, 700, 1240)),
     bgo={"mode": "night"}, fade_in=0.3, ov=[dict(cap(h0 + 0.1, h0 + 1.6, "Tun"), y=860)])
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "55 000 000", "roll": 0.4, "big": True, "y": 560},
         {"type": "toykun", "t0": c0 + 0.6, "t1": E('cnt'), "days": 35, "y": 1010},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "17-qism · Muqaddas opaning siri"}])
# ---------------- LIVING ROOM: the secret, the plan
r0 = E('cnt')
NI, NO = S('n1in'), E('n1out')
room = [dict(char='buvi', x=100, y=FY, scale=SC, facing=1, expr=[[r0, 'sad'], [S('l9'), 'serious'], [NO, 'warm']], arms=[[r0, 'rest'], [S('l9'), 'chest']]),
        dict(char='bekzod', x=250, y=FY, scale=SC, facing=1, hold=[[r0, None], [S('l6'), 'daftar']], expr=[[r0, 'worried'], [S('l6'), 'serious'], [S('l8'), 'warm']],
             arms=[[r0, 'rest'], [S('l6'), 'hold'], [S('l8'), 'give'], [E('l8'), 'hold']]),
        dict(char='madina', x=400, y=FY, scale=SC, facing=1, expr=[[r0, 'sad'], [S('l7'), 'warm']], arms=[[r0, 'rest'], [S('l7'), 'give'], [E('l7'), 'rest']]),
        dict(char='gulnora', x=560, y=FY, scale=SC, facing=1, expr=[[r0, 'worried'], [S('l4') + 2.0, 'sad'], [S('l5'), 'warm']],
             arms=[[r0, 'rest'], [S('l5'), 'give'], [E('l5'), 'rest']]),
        dict(char='muqaddas', x=800, y=FY, scale=SC, facing=-1, pose='sit',
             expr=[[r0, 'crying'], [S('l4'), 'ashamed'], [S('l5') + 2.5, 'sad'], [S('l7'), 'thinking'], [NO, 'warm']],
             arms=[[r0, 'lap'], [S('l3') + 3.0, 'forehead'], [S('l4'), 'lap'], [NO, 'chest']])]
shot(r0, NI, 'living_room', room, [dict(type='sofa', x=820, y=FY)],
     cam((r0, 1.45, 780, 1250), (E('l4'), 1.45, 780, 1250), (S('l5') - 0.1, 1.45, 590, 1250), (E('l5'), 1.45, 590, 1250),
         (S('l6'), 1.0, 540, 1150), (E('reja'), 1.0, 540, 1150), (S('l7') - 0.1, 1.45, 390, 1250), (E('l7'), 1.45, 390, 1250),
         (S('l8') - 0.1, 1.45, 260, 1250), (E('l8'), 1.45, 260, 1250), (S('l9') - 0.1, 1.45, 160, 1250), (NI, 1.45, 160, 1250)),
     bgo={"mode": "eve"},
     ov=[{"type": "rules3", "t0": S('reja'), "t1": E('reja') + 0.2, "y": 110, "title": "REJA",
          "items": ["Hamma qarz bitta daftarga", "Har biridan yuzma-yuz muhlat", "Foizli qarz birinchi yopiladi", "Kelindan uzr"],
          "times": [0.2, 0.9, 1.6, 2.3]}])
shot(NI, NO, 'living_room', room, [dict(type='sofa', x=820, y=FY)], cam((NI, 1.45, 160, 1250)), bgo={"mode": "eve"},
     ov=[dark(0.5), nur(NI, NO, "HADIS",
                        "“Kim mo'minning dunyo tashvishlaridan birini ketkazsa, Alloh undan qiyomat kunining tashvishlaridan birini ketkazadi. Kim qiyinchilikdagi kishiga yengillik qilsa, Alloh unga dunyo va oxiratda yengillik qiladi.”",
                        "Abu Hurayra (r.a.) rivoyati · Imom Muslim", size=44)])
# ---------------- APOLOGY at the bride's parents
u0 = S('uzr')
HUG = E('l11') + 0.3
shot(u0, S('tun'), 'hovli',
     [dict(char='bekzod', x=90, y=1630, facing=1, expr=[[u0, 'serious'], [HUG, 'happy']], arms='rest'),
      dict(char='sardor', x=250, y=1630, facing=1, expr=[[u0, 'worried'], [HUG, 'happy'], [S('l12'), 'warm']], arms='rest',
           turn=[[u0, 0], [S('l12') - 0.2, -0.7]]),
      dict(char='muqaddas', x=460, y=1630, facing=1, expr=[[u0, 'ashamed'], [S('l11') + 2.5, 'crying'], [HUG + 0.6, 'happy']],
           arms=[[u0, 'rest'], [S('l11'), 'chest'], [HUG - 0.2, 'give']], move=[[u0, [460, 1630]], [HUG, [460, 1630]], [HUG + 0.6, [610, 1630]]]),
      dict(char='nilufar', x=800, y=1630, facing=-1, expr=[[u0, 'sad'], [S('l11') + 3.0, 'crying'], [HUG + 0.6, 'warm']],
           arms=[[u0, 'rest'], [HUG, 'give']], move=[[u0, [800, 1630]], [HUG, [800, 1630]], [HUG + 0.6, [760, 1630]]])],
     [], cam((u0, 1.0, 470, 1150), (S('l11') - 0.1, 1.4, 580, 1230), (E('l11'), 1.4, 580, 1230), (S('p11') + 0.2, 1.0, 470, 1150),
             (S('l12') - 0.1, 1.4, 200, 1230), (E('p12'), 1.4, 200, 1230)),
     bgo=DAY, fade_in=0.15, ov=[cap(u0 + 0.05, u0 + 1.4, "Kelinning ota-onasi uyi")])
# ---------------- CLIFF: Shahzoda switches the phone off
n0 = S('tun')
OFF = E('l14') + 0.3
shot(n0, E('hold'), 'bedroom',
     [dict(char='shahzoda', x=330, y=1630, facing=1, arms=[[n0, 'phone'], [OFF + 0.3, 'rest']], expr=[[n0, 'sad'], [S('l14'), 'worried'], [OFF, 'sad']])],
     [], cam((n0, 1.0, 540, 1150), (S('l14') - 0.3, 1.35, 480, 1180), (E('hold'), 1.4, 480, 1180)), fade_in=0.2,
     ov=[{"type": "lenta", "t0": n0 + 0.3, "t1": OFF, "x": 790, "y": 560, "sc": 0.62},
         {"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 17-qism",
          "lines": ["Qo'shningiz yordam so'rab kelsa,", "nima qilardingiz?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'madina', 'gulnora', 'buvi', 'domla', 'muqaddas', 'sardor', 'nilufar', 'shahzoda']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 17-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
