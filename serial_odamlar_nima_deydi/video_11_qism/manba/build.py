"""Builds episode.json for Odamlar nima deydi ep11 "Mahalla yig'ini" (timeline from voice clip lengths)."""
import json, subprocess
EP = '/home/claude/ep11'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


SEQ = [('p', 'h0', 0.8), ('l', 'l1', 0), ('p', 'h1', 0.5), ('l', 'l2', 0.1), ('p', 'cnt', 1.8),
       ('p', 'p3', 0.4), ('l', 'l3', 0), ('p', 'rise', 1.0), ('l', 'l4', 0), ('l', 'l5', 0.3), ('p', 'p5', 0.6),
       ('p', 'bot', 0.9), ('l', 'l6', 0), ('p', 'p6', 0.3), ('l', 'l7', 0), ('p', 'p7', 0.5),
       ('l', 'l8', 0.2), ('p', 'hands', 1.6), ('l', 'l9', 0), ('p', 'p9', 1.2),
       ('p', 'dom', 0.4), ('l', 'l10', 0), ('p', 'n1in', 0.5), ('l', 'l11', 0), ('p', 'n1out', 1.0),
       ('l', 'l12', 0.2), ('p', 'p12', 1.4), ('l', 'l13', 0), ('p', 'walk', 1.6), ('p', 'frz', 0.3), ('p', 'hold', 1.2),
       ('p', 'end', 3.4)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
NOSUB = ("l11",)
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
FY = 1640
CH = [dict(type='chair', x=520, y=FY), dict(type='chair', x=720, y=FY)]
TB = [dict(type='mtable', x=930, y=FY)]
h0 = S('h0')


def main(over, tb=True):
    base = {
        'muqaddas': dict(char='muqaddas', x=160, y=FY, facing=1, expr='angry', arms='point'),
        'rustam': dict(char='rustam', x=520, y=FY, facing=-1, pose='sit', expr='ashamed', hold='tasbeh', arms='lap'),
        'bekzod': dict(char='bekzod', x=720, y=FY, facing=-1, pose='sit', expr='worried', arms='lap'),
        'hasan': dict(char='hasan', x=930, y=FY - 40, facing=-1, expr='serious', arms='rest', scale=0.95),
    }
    out = []
    for k, a in base.items():
        a = dict(a)
        a.update(over.get(k, {}))
        out.append(a)
    return out


HK = {"hands_t": None}
# ---------------- HOOK
shot(h0, S('cnt'), 'yigin',
     main({'muqaddas': dict(arms=[[h0, 'rest'], [S('l1') - 0.3, 'point']], expr=[[h0, 'serious'], [S('l1'), 'angry']]),
           'rustam': dict(expr=[[h0, 'worried'], [S('l1') + 1.5, 'ashamed']], turn=[[h0, -0.6]]),
           'bekzod': dict(expr=[[h0, 'worried'], [S('l1') + 1.5, 'scared']], turn=[[h0, -0.6], [S('l2'), -0.9]])}),
     CH + TB, cam((h0, 1.0, 540, 1150), (S('l1'), 1.0, 540, 1150), (E('l1'), 1.35, 560, 1250), (E('l2'), 1.45, 580, 1270)),
     ov=[cap(h0 + 0.05, h0 + 1.0, "Shanba, mahalla yig'ini")], fade_in=0.2)
c0 = S('cnt')
shot(c0, E('cnt'), 'black',
     ov=[{"type": "counter3", "t0": c0, "t1": E('cnt'), "value": "89 000 000", "roll": 0.4, "big": True, "y": 620},
         {"type": "title2", "t0": c0, "t1": E('cnt'), "text": "11-qism · Mahalla yig'ini"}])
# ---------------- CONFESSION
r0 = E('cnt')
RIS = S('rise') + 0.1
shot(r0, S('bot'), 'yigin',
     main({'muqaddas': dict(arms=[[r0, 'cross'], [S('l5'), 'point'], [E('l5') + 0.3, 'cross']],
                            expr=[[r0, 'smirk'], [S('l4') + 2.0, 'surprised'], [S('l5'), 'proud']]),
           'rustam': dict(pose=[[r0, 'sit'], [RIS, 'stand']], arms=[[r0, 'lap'], [RIS + 0.8, 'chest'], [E('l4'), 'rest']],
                          expr=[[r0, 'ashamed'], [S('l4'), 'sad'], [S('l4') + 4.0, 'ashamed'], [S('l5'), 'sad']],
                          turn=[[r0, 0.5], [S('l4'), 0.2], [S('l5'), -0.8]]),
           'bekzod': dict(expr=[[r0, 'worried'], [S('l4'), 'sad'], [S('l5'), 'angry']], turn=[[r0, -0.2]]),
           'hasan': dict(arms=[[r0, 'rest'], [S('l3'), 'give'], [E('l3'), 'rest']], expr=[[r0, 'serious'], [S('l5') + 0.5, 'worried']])}),
     CH + TB, cam((r0, 1.55, 900, 1250), (E('l3'), 1.55, 900, 1250), (S('rise') + 0.2, 1.3, 560, 1200), (E('l4'), 1.3, 560, 1200),
                  (S('l5') - 0.1, 1.55, 190, 1270), (E('p5'), 1.55, 190, 1270)))
# ---------------- OTHER FATHERS STAND UP
b0 = S('bot')
ST1 = b0 + 0.2
ST2 = S('l7') + 0.4
ST3 = S('l7') + 2.4
shot(b0, S('l8') - 0.2, 'yigin',
     [dict(char='botir', x=540, y=FY, facing=1, pose=[[b0, 'sit'], [ST1, 'stand']], expr=[[b0, 'serious'], [S('l6'), 'sad'], [E('l6'), 'warm']],
           arms=[[b0, 'lap'], [ST1 + 0.8, 'chest'], [E('l6'), 'rest']]),
      dict(char='namozxon1', x=230, y=FY, facing=1, pose=[[b0, 'sit'], [ST2, 'stand']], expr=[[b0, 'thinking'], [ST2, 'sad']],
           arms=[[b0, 'lap'], [ST2 + 0.8, 'chest']]),
      dict(char='namozxon2', x=850, y=FY, facing=-1, pose=[[b0, 'sit'], [ST3, 'stand']], expr=[[b0, 'worried'], [ST3, 'sad']],
           arms=[[b0, 'lap'], [ST3 + 0.8, 'chest']])],
     [dict(type='chair', x=230, y=FY), dict(type='chair', x=540, y=FY), dict(type='chair', x=850, y=FY)],
     cam((b0, 1.45, 540, 1250), (E('l6'), 1.45, 540, 1250), (S('l7') + 0.1, 1.0, 540, 1150), (E('p7'), 1.0, 540, 1150)))
# ---------------- AGREEMENT + HANDS + COUNTER
a0 = S('l8') - 0.2
HT = S('hands') + 0.1
LT = E('l8') - S('l8')
shot(a0, S('dom'), 'yigin',
     main({'muqaddas': dict(arms='cross', expr=[[a0, 'surprised'], [HT + 0.5, 'worried']], turn=[[a0, 0.3]]),
           'rustam': dict(pose='stand', arms=[[a0, 'rest'], [HT + 0.2, 'raise'], [S('l9'), 'rest']], expr=[[a0, 'thinking'], [HT, 'warm'], [S('l9') + 2.0, 'happy']]),
           'bekzod': dict(arms=[[a0, 'lap'], [HT + 0.1, 'raise'], [S('l9'), 'lap']], expr=[[a0, 'surprised'], [HT, 'happy']]),
           'hasan': dict(arms=[[a0, 'give'], [E('l8'), 'raise'], [S('l9'), 'rest']], expr=[[a0, 'serious'], [E('l8'), 'warm']])}),
     CH + TB, cam((a0, 1.0, 540, 1150), (S('l9') - 0.2, 1.0, 540, 1150)), bgo={"hands_t": HT - a0},
     ov=[{"type": "rules3", "t0": S('l8'), "t1": S('l9') - 0.1, "y": 110, "title": "MAHALLA KELISHUVI",
          "items": ["To'y bir kun", "Bitta dasturxon, isrofsiz", "Qarzga sovg'a yo'q"],
          "times": [0.2 * LT, 0.42 * LT, 0.62 * LT]},
         {"type": "counter3", "t0": S('l9'), "t1": S('dom'), "value": "89 000 000", "big": True, "y": 150,
          "steps": [[0.55 * (E('l9') - S('l9')), "79 000 000", "−10 000 000 · zaklad"]]}])
# ---------------- DOMLA + NUR
d0 = S('dom')
shot(d0, S('n1in'), 'yigin',
     [dict(char='domla', x=700, y=FY, facing=-1, expr='warm', arms=[[d0, 'rest'], [S('l10') + 0.3, 'give'], [E('l10') - 0.6, 'chest']]),
      dict(char='rustam', x=330, y=FY, facing=1, expr='sad', arms='rest', hold='tasbeh')],
     [], cam((d0, 1.3, 560, 1220)))
shot(S('n1in'), E('n1out'), 'yigin',
     [dict(char='domla', x=700, y=FY, facing=-1, expr='warm', arms='chest'),
      dict(char='rustam', x=330, y=FY, facing=1, expr='sad', arms='rest', hold='tasbeh')],
     [], cam((S('n1in'), 1.3, 560, 1220)),
     ov=[dark(0.5), nur(S('n1in'), E('n1out'), "HADIS",
                        "“Kim odamlarning noroziligiga qaramay Allohning roziligini izlasa, Alloh uni odamlardan kifoya qiladi. Kim Allohning noroziligiga qaramay odamlarning roziligini izlasa, Alloh uni odamlarga topshirib qo'yadi.”",
                        "Oysha (r.a.) rivoyati · Imom Termiziy", size=50)])
# ---------------- RUSTAM: "Men adashibman" + Muqaddas leaves
m0 = E('n1out')
WK = S('walk') - 0.4
shot(m0, S('l13'), 'yigin',
     [dict(char='domla', x=700, y=FY, facing=-1, expr='warm', arms='chest'),
      dict(char='rustam', x=330, y=FY, facing=1, hold='tasbeh', arms=[[m0, 'rest'], [S('l12') + 3.0, 'chest']],
           expr=[[m0, 'thinking'], [S('l12') + 2.2, 'sad'], [E('l12') - 1.4, 'crying']])],
     [], cam((m0, 1.35, 450, 1230), (S('l12') + 2.0, 1.75, 360, 1190), (E('p12'), 1.8, 360, 1190)))
l0 = S('l13')
shot(l0, E('hold'), 'yigin',
     main({'muqaddas': dict(arms=[[l0, 'rest'], [l0 + 1.4, 'forehead']], expr=[[l0, 'sad'], [l0 + 1.2, 'crying']],
                            facing=1,
                            move=[[WK, [160, FY]], [WK + 2.2, [-260, FY]]]),
           'rustam': dict(pose='stand', arms='rest', expr=[[l0, 'sad'], [WK + 0.6, 'worried']], turn=[[l0, -0.3], [WK, -0.9]]),
           'bekzod': dict(expr=[[l0, 'sad'], [WK, 'surprised']], turn=[[l0, -0.8]]),
           'hasan': dict(expr=[[l0, 'worried']])}),
     CH + TB, cam((l0, 1.0, 540, 1150), (WK, 1.0, 540, 1150), (S('frz') - 0.1, 1.2, 420, 1180), (E('hold'), 1.2, 420, 1180)),
     ov=[{"type": "freeze", "t0": S('frz'), "t1": E('hold')},
         {"type": "flash", "t0": S('frz'), "t1": S('frz') + 0.15, "a": 0.2}])
shot(S('end'), E('end'), 'black',
     ov=[{"type": "end2", "t0": S('end'), "t1": E('end'), "sub": "Odamlar nima deydi · 11-qism",
          "lines": ["Siz Rustam akaning o'rnida", "tan olarmidingiz?", "Izohda yozing!"]}])
shots.sort(key=lambda s: s['start'])

chars = {c: f"chars/{c}.json" for c in ['bekzod', 'rustam', 'muqaddas', 'hasan', 'botir', 'namozxon1', 'namozxon2', 'domla']}
ep = {"version": "1.1", "title": "Odamlar nima deydi - 11-qism", "size": [1080, 1920], "fps": 30, "fade": 0,
      "talk_gestures": True, "subtitles": True, "subtitle_y": 1600, "characters": chars, "lines": lines, "shots": shots}
json.dump(ep, open(f'{EP}/episode.json', 'w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
