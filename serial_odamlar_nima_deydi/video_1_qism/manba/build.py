"""Builds episode.json (timeline from voice clip lengths) for Odamlar nima deydi ep1."""
import json, subprocess
EP = '/home/claude/ep1'
L = {r[0]: r for r in json.load(open(f'{EP}/lines.json'))}

def dur(p):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],
                                capture_output=True,text=True).stdout)

SEQ = [('p','hook0',0.3),('l','l1',0),('p','cut',0.3),('p','blk',0.35),('l','l2',0),('p','cnt',1.9),
 ('p','yard',2.6),('p','kitch',1.3),('l','l3',0),('p','bow',0.8),('p','din',0.8),
 ('l','l4',0),('l','l5',0.2),('l','l6',0.35),('l','l7',0.3),('l','l8',0.25),('p','sms',1.2),('l','l9',0),
 ('p','look',0.8),('l','l10',0),('l','l11',0.25),('p','ayv',1.2),('l','l12',0),('p','note',3.0),
 ('p','reveal',1.1),('l','l13',0),('p','pct',1.5),('p','bed',1.1),('l','l14',0),('l','l15',0.35),
 ('l','l16',0.3),('l','l17',0.3),('l','l18',0.15),('p','table',3.7),('l','l19',0),('l','l20',0.3),
 ('p','mosq',1.8),('p','inside',1.8),('l','l21',0),('l','l22',0.3),('l','l23',0.3),('p','paper',1.5),
 ('l','l24',0),('l','l25',0.4),('l','l26',0.25),('l','l27',0.3),('l','l28',0.3),('l','l29',0.4),
 ('p','nur1in',0.9),('l','l30',0),('p','nur1out',1.9),('l','l31',0.3),('l','l32',0.3),('l','l33',0.3),
 ('l','l34',0.3),('l','l35',0.4),('l','l36',0.3),('l','l37',0.3),('p','nur2in',0.9),('l','l38',0),
 ('p','nur2out',1.8),('l','l39',0.5),('l','l40',0.2),('p','tip',4.2),('p','eve',1.7),('l','l41',0),
 ('l','l42',0.3),('l','l43',0.3),('p','gag',1.0),('l','l44',0.3),('p','stare',1.5),('p','knock',1.5),
 ('p','gate',0.4),('l','l45',0),('l','l46',0.4),('p','turn',0.4),('l','l47',0.2),('p','away',1.6),
 ('p','corr',2.6),('p','final',2.2),('p','end',3.6)]

t = 0.0
lines, T = [], {}
SPK = {'vo': 'narrator'}
for kind, name, v in SEQ:
    if kind == 'p':
        T[name] = (t, t + v)
        lines.append({"id": name, "speaker": "off", "text": "", "start": round(t,3), "end": round(t+v,3), "nosub": True})
        t += v
    else:
        t += v
        d = dur(f'{EP}/proc/{name}.wav')
        r = L[name]
        ln = {"id": name, "speaker": SPK.get(r[1], r[1]), "text": r[3], "tags": r[2],
              "start": round(t,3), "end": round(t+d,3)}
        if name in ('l30', 'l38'):
            ln['nosub'] = True
        lines.append(ln)
        T[name] = (t, t + d)
        t += d
TOTAL = t
S = lambda n: T[n][0]
E = lambda n: T[n][1]
json.dump({k: [round(a,3), round(b,3)] for k, (a, b) in T.items()}, open(f'{EP}/times.json','w'), indent=0)

def cam(*keys):
    out = []
    for tt, z, x, y in keys:
        vw, vh = 1080 / z, 1920 / z
        x = max(vw / 2, min(1080 - vw / 2, x))
        y = max(vh / 2, min(1920 - vh / 2, y))
        out.append([round(tt,3), {"zoom": z, "x": x, "y": y}])
    return out

def rel(a, s0):   # absolute keyframe list -> shot relative
    return [[round(k[0]-s0,3)] + list(k[1:]) for k in a]

shots = []
def shot(t0, t1, bg, actors=(), props=(), camera=None, ov=(), bgo=None, fade_in=0.0):
    sh = {"start": round(t0,3), "end": round(t1,3), "bg": bg, "actors": [], "props": list(props), "ov": list(ov)}
    if bgo: sh['bg_options'] = bgo
    for a in actors:
        a = dict(a)
        for key in ('expr','arms','hold','look','move','pose','turn','gesture'):
            if isinstance(a.get(key), list) and a[key] and isinstance(a[key][0], list):
                a[key] = rel(a[key], t0)
        sh['actors'].append(a)
    if camera: sh['camera'] = rel(camera, t0)
    if fade_in:
        sh['ov'].append({"type": "fade", "t0": round(t0,3), "t1": round(t0+fade_in,3), "dir": "in"})
    shots.append(sh)

# ---------------- HOOK
couple = [dict(char='bekzod', x=380, y=1250, scale=0.5, facing=1, expr='happy'),
          dict(char='madina_kelin', x=500, y=1250, scale=0.5, facing=-1, expr='shy')]
cakep = dict(type='cake', x=820, y=1280)
shot(0, E('hook0'), 'toyxona', couple, [cakep], cam((0,1.0,540,960),(E('hook0'),1.06,540,960)),
     ov=[{"type":"flash","t0":0,"t1":0.25,"a":0.8}])
shot(E('hook0'), E('cut'), 'toyxona',
     couple + [dict(char='rustam', x=560, y=1640, scale=1.1, facing=1, expr='proud', arms='mic', hold='mic',
                    gesture=[[S('l1')+0.2,'nod']])],
     [cakep], cam((E('hook0'),1.0,540,1050),(E('cut'),1.12,560,1050)))
taps = [round(S('l2') + 0.2 + i*0.42, 2) for i in range(int((E('l2')-S('l2'))/0.42))]
shot(E('cut'), E('l2'), 'black', ov=[{"type":"calc","t0":S('blk')+0.15,"t1":E('l2'),"taps":[round(x-(S('blk')+0.15),3) for x in taps]}])
shot(E('l2'), E('cnt'), 'black', ov=[{"type":"counter","t0":E('l2'),"t1":E('cnt'),"value":"? ? ?","roll":1.3,
     "big":True,"y":700}])

# ---------------- PAIN
tint_dawn = {"type":"tint","color":"#0a1040","a":0.28}
shot(S('yard'), E('yard'), 'hovli',
     [dict(char='madina', x=700, y=1560, facing=-1, expr='neutral', arms='broom', hold='broom',
           move=[[S('yard'),[1250,1560]],[S('yard')+1.3,[700,1560]]],
           turn=[[S('yard'),0],[E('yard')-0.9,0],[E('yard')-0.5,0.6]])],
     camera=cam((S('yard'),1.0,540,960),(E('yard'),1.05,540,980)),
     bgo={"mode":"dawn","silhouette":True},
     ov=[tint_dawn, {"type":"title","t0":S('yard')+0.1,"t1":E('yard')+0.6},
         {"type":"caption","t0":S('yard')+0.3,"t1":E('yard'),"text":"To'ydan keyingi tong · 5:00","y":1500}],
     fade_in=0.35)
k_tint = {"type":"tint","color":"#050a25","a":0.45,"spot":[330,700,900]}
shot(S('kitch'), S('l3')-0.05, 'kitchen2',
     [dict(char='rustam', x=330, y=1500, pose='sit', facing=1, expr=[[S('kitch'),'tired'],[E('kitch')-0.5,'surprised']],
           arms=[[S('kitch'),'forehead'],[E('kitch')-0.5,'table']], turn=[[S('kitch'),0],[E('kitch')-0.5,0.5]]),
      dict(char='madina', x=870, y=1530, scale=0.95, facing=-1, expr='neutral', arms='broom', hold='broom',
           move=[[S('kitch'),[1250,1530]],[S('kitch')+0.9,[870,1530]]])],
     [dict(type='kitchen_table', x=380, y=1600, w=600, items=['daftar_open','calc','tea'])],
     cam((S('kitch'),1.05,500,1100),(S('l3'),1.1,520,1100)), bgo={"mode":"dawn"}, ov=[k_tint])
shot(S('l3')-0.05, E('bow'), 'kitchen2',
     [dict(char='rustam', x=330, y=1500, pose='sit', facing=1, expr=[[S('l3'),'happy'],[S('l3')+2.4,'warm']],
           hold=[[S('l3'),'daftar'],[S('l3')+0.7,None]], arms=[[S('l3'),'give'],[S('l3')+0.7,'rest']], turn=0.5),
      dict(char='madina', x=870, y=1530, scale=0.95, facing=-1, expr=[[S('l3'),'shy']], arms='broom', hold='broom',
           gesture=[[E('l3')-0.1,'nod']],
           move=[[S('l3'),[870,1530]],[E('l3')+0.6,[870,1530]],[E('bow'),[1250,1530]]])],
     [dict(type='kitchen_table', x=380, y=1600, w=600, items=['calc','tea'])],
     cam((S('l3'),1.1,520,1100),(E('bow'),1.14,520,1100)), bgo={"mode":"dawn"}, ov=[k_tint])

# dining: floor seating behind xontaxta
FY = 1500
POS = {'buvi':110,'rustam':290,'gulnora':455,'shahzoda':630,'madina':800,'bekzod':965}
def fam(over=None):
    over = over or {}
    out = []
    for c, x in POS.items():
        a = dict(char=c, x=x, y=FY, scale=0.62, facing=1 if x < 540 else -1, floor=True, expr='neutral')
        a.update(over.get(c, {}))
        out.append(a)
    return out
def on(c, z=1.75):
    return (POS[c], 1330) if z else None
d0, d1 = S('din'), E('l11')+0.25
keys = [(d0,1.0,540,1180),(S('l4')-0.15,1.0,540,1180),(S('l4')+0.1,1.7,POS['gulnora'],1330),
        (S('l6')-0.25,1.7,POS['gulnora'],1330),(S('l6'),1.7,POS['shahzoda'],1330),
        (S('l7')-0.25,1.7,POS['shahzoda'],1330),(S('l7'),1.7,POS['buvi'],1330),
        (S('l8')-0.25,1.7,POS['buvi'],1330),(S('l8'),1.7,POS['rustam'],1330),
        (E('l8')+0.1,1.7,POS['rustam'],1330),(S('sms')+0.1,1.7,POS['bekzod'],1330),
        (E('l9')+0.05,1.7,POS['bekzod'],1330),(E('l9')+0.25,1.45,(POS['rustam']+POS['gulnora'])/2,1300),
        (S('l11')-0.2,1.45,(POS['rustam']+POS['gulnora'])/2,1300),(S('l11')+0.05,1.0,540,1180),(d1,1.0,540,1180)]
shot(d0, d1, 'dining', fam({
    'gulnora': dict(hold=[[d0,'daftar'],[E('l5')+0.3,None]], arms=[[d0,'read'],[E('l5')+0.3,'rest']],
                    expr=[[d0,'happy'],[S('l5'),'worried'],[E('l5')+0.3,'neutral'],[S('look'),'scared'],[S('l11'),'happy']],
                    turn=[[d0,0],[S('look'),0],[S('look')+0.2,-0.8],[E('look'),-0.8],[E('look')+0.2,0]]),
    'shahzoda': dict(hold=[[d0,None],[S('l6')-0.4,'phone'],[E('l6')+0.6,None]],
                     arms=[[d0,'rest'],[S('l6')-0.4,'phone'],[E('l6')+0.6,'rest']],
                     expr=[[d0,'neutral'],[S('l6'),'happy'],[S('l7'),'surprised'],[E('l7'),'neutral']]),
    'buvi': dict(hold=[[d0,None],[S('l7')-0.4,'tea']], arms=[[d0,'rest'],[S('l7')-0.4,'phone']],
                 expr=[[d0,'warm'],[S('l7'),'neutral'],[E('l7')-0.4,'warm']]),
    'rustam': dict(expr=[[d0,'neutral'],[S('l8'),'laughing'],[E('l8'),'happy'],[S('l9'),'surprised'],[S('look'),'scared'],
                         [S('l10'),'ashamed']], turn=[[d0,0],[S('look'),0],[S('look')+0.2,0.5]]),
    'bekzod': dict(hold=[[d0,None],[S('sms'),'phone']], arms=[[d0,'rest'],[S('sms'),'phone'],[E('l9'),'rest']],
                   expr=[[d0,'neutral'],[S('sms')+0.4,'surprised'],[E('l9'),'worried']]),
    'madina': dict(expr=[[d0,'neutral'],[S('l9'),'worried']]),
   }),
   [dict(type='xontaxta', x=540, y=1660, w=1040)], cam(*keys),
   ov=[{"type":"sms","t0":S('sms')+0.15,"t1":E('l9')+0.2}], fade_in=0.3)

# ayvon
a0, a1 = E('l11')+0.25, E('l12')+0.35
shot(a0, a1, 'ayvon',
     [dict(char='rustam', x=360, y=1560, facing=1, expr=[[a0,'worried'],[S('l12'),'ashamed']],
           gesture=[[a0+0.05,'shake']], hold=[[a0,None],[a0+0.55,'daftar'],[S('l12')-0.1,None]],
           arms=[[a0,'rest'],[a0+0.5,'give'],[S('l12')+0.2,'rest']]),
      dict(char='bekzod', x=730, y=1560, facing=-1, expr=[[a0,'neutral'],[S('l12'),'worried']],
           hold=[[a0,None],[S('l12')-0.1,'daftar']], arms=[[a0,'rest'],[S('l12')-0.1,'read']])],
     camera=cam((a0,1.15,540,1180),(a1,1.25,540,1180)))
# notebook + counter
n0, n1 = a1, E('pct')
shot(n0, n1, 'ayvon',
     [dict(char='bekzod', x=600, y=1560, facing=-1, expr='worried', hold='daftar', arms='read')],
     camera=cam((n0,1.6,600,1150),(n1,1.75,600,1150)),
     ov=[{"type":"notebook","t0":n0,"t1":n1,"y":520,"step":0.55,"hl":S('pct')-n0},
         {"type":"counter","t0":S('reveal'),"t1":n1,"value":"120 000 000","roll":0.8,"y":60,
          "extra":"+5 000 000 / oy","extra_t":S('pct')+0.15-S('reveal')}])

# ---------------- SOLUTION: bedroom
tint_night = {"type":"tint","color":"#05051a","a":0.25,"spot":[300,700,1000]}
b0 = E('pct')
shot(b0, E('l14')+0.25, 'bedroom',
     [dict(char='bekzod', x=380, y=1540, facing=1, floor=True, expr='tired', hold='daftar', arms='lap'),
      dict(char='madina', x=900, y=1540, scale=0.95, facing=-1, expr='worried',
           move=[[b0,[1250,1540]],[S('l14')+0.2,[1250,1540]],[E('l14')+0.25,[880,1540]]])],
     [dict(type='gifts', x=820, y=1330)], cam((b0,1.0,540,1100),(E('l14'),1.08,520,1100)), ov=[tint_night],
     fade_in=0.35)
two = lambda over={}: [dict(char='bekzod', x=380, y=1540, facing=1, floor=True, **over.get('bekzod', {})),
                       dict(char='madina', x=650, y=1540, scale=0.95, facing=-1, floor=True, **over.get('madina', {}))]
c0 = E('l14')+0.25
shot(c0, E('l19')+0.3, 'bedroom', two({
        'bekzod': dict(expr=[[c0,'tired'],[S('l16'),'worried'],[S('l18'),'thinking'],[S('l19'),'worried']],
                       hold='daftar', arms='lap'),
        'madina': dict(expr=[[c0,'warm'],[S('l16'),'neutral'],[S('l17'),'warm']],
                       hold=[[c0,None],[S('l17'),'paper']], arms=[[c0,'rest'],[S('l17'),'read']])}),
     [dict(type='gifts', x=900, y=1330)], cam((c0,1.25,520,1250),(S('table'),1.3,520,1250)),
     ov=[tint_night, {"type":"table","t0":S('table'),"t1":E('l19')+0.3,"y":330,"step":0.55,"circle":E('table')-1.1-S('table')}])
e0 = E('l19')+0.3
shot(e0, E('l20')+0.5, 'bedroom', two({
        'bekzod': dict(expr=[[e0,'worried'],[E('l20')-0.4,'surprised']], hold='daftar', arms='lap',
                       turn=[[e0,0],[E('l20')-0.6,0],[E('l20')-0.2,0.5]]),
        'madina': dict(expr=[[e0,'thinking'],[S('l20')+1.2,'warm']], hold='paper', arms='read',
                       turn=[[e0,0],[S('l20')+0.9,0],[S('l20')+1.3,-0.9]])}),
     [dict(type='gifts', x=900, y=1330)], cam((e0,1.25,520,1250),(S('l20')+1.0,1.25,520,1250),(E('l20')+0.5,1.35,700,1050)),
     ov=[tint_night])

# ---------------- NUR: mosque
shot(S('mosq'), E('mosq'), 'masjid_tash',
     [dict(char='namozxon1', x=520, y=1520, scale=0.7, facing=-1, move=[[S('mosq'),[540,1500]],[E('mosq'),[150,1560]]]),
      dict(char='namozxon2', x=560, y=1520, scale=0.7, facing=1, move=[[S('mosq')+0.3,[560,1500]],[E('mosq'),[880,1560]]])],
     camera=cam((S('mosq'),1.0,540,960),(E('mosq'),1.05,540,960)), bgo={"mode":"dawn"},
     ov=[{"type":"caption","t0":S('mosq')+0.2,"t1":E('mosq'),"text":"Tong. Bomdoddan keyin","y":220}], fade_in=0.4)
i0 = S('inside')
shot(i0, E('inside'), 'masjid',
     [dict(char='bekzod', x=760, y=1560, facing=-1, floor=True, expr='sad', hold='paper', arms='lap'),
      dict(char='namozxon1', x=300, y=1560, facing=-1, move=[[i0,[420,1560]],[E('inside'),[-250,1560]]]),
      dict(char='domla', x=430, y=1560, facing=1, expr='warm', move=[[i0,[-200,1560]],[i0+0.5,[-200,1560]],[E('inside')-0.1,[420,1560]]])],
     camera=cam((i0,1.0,540,1050),(E('inside'),1.05,560,1050)))
m0 = E('inside')
def mos(over):
    return [dict(char='domla', x=390, y=1540, facing=1, floor=True, **over.get('domla', {})),
            dict(char='bekzod', x=700, y=1540, facing=-1, floor=True, **over.get('bekzod', {}))]
shot(m0, E('l29')+0.15, 'masjid', mos({
        'domla': dict(expr=[[m0,'warm'],[S('l23'),'neutral'],[S('paper')+0.9,'serious'],[S('l25'),'neutral'],
                            [S('l29'),'warm']], hold=[[m0,None],[S('paper')+0.6,'paper']],
                      arms=[[m0,'rest'],[S('paper')+0.5,'read']]),
        'bekzod': dict(expr=[[m0,'sad'],[S('l22'),'ashamed'],[S('l24'),'worried'],[S('l28'),'surprised'],[E('l28'),'thinking']],
                       hold=[[m0,'paper'],[S('paper')+0.6,None]], arms=[[m0,'lap'],[S('paper')+0.1,'give'],[S('paper')+0.7,'lap']],
                       gesture=[[S('l28')+0.1,'shake']])}),
     camera=cam((m0,1.2,540,1250),(S('l24'),1.25,540,1250),(S('l24')+0.4,1.4,470,1250),(E('l25'),1.4,470,1250),
                (S('l26'),1.25,540,1250),(E('l29'),1.3,540,1250)))
nur1 = {"type":"nur","t0":S('nur1in'),"t1":E('nur1out'),"label":"QUR'ONI KARIM","y":760,
        "lines":[["“Alloh riboni (barakasini) yo'q qiladi, sadaqalarni esa ziyoda qiladi.”",62,"#ffe6a0",False],
                 ["Baqara surasi, 276-oyat (ma'no tarjimasi)",38,"#c9d2f0",True]]}
shot(E('l29')+0.15, E('nur1out'), 'masjid', mos({'domla': dict(expr='warm', hold='paper', arms='read'),
                                                'bekzod': dict(expr='thinking', arms='lap')}),
     camera=cam((0,1.3,540,1250)), ov=[nur1])
q0 = E('nur1out')
chips = {"type":"chips","t0":S('l32'),"t1":S('l35'),"y":200,
         "items":[[0,"Allohga tavba"],[S('l33')-S('l32'),"Yangi foizli qarz olmaslik"],[S('l34')-S('l32'),"Foizlisini birinchi yopish"]]}
shot(q0, S('nur2in'), 'masjid', mos({
        'domla': dict(expr=[[q0,'warm'],[S('l32'),'neutral'],[S('l36'),'warm']],
                      hold=[[q0,'paper'],[S('l31')+0.5,None]], arms=[[q0,'give'],[S('l31')+0.6,'rest']],
                      gesture=[[S('l36')+0.2,'nod']]),
        'bekzod': dict(expr=[[q0,'thinking'],[S('l35'),'worried'],[E('l36'),'neutral']],
                       hold=[[q0,None],[S('l31')+0.5,'paper']], arms=[[q0,'lap'],[S('l31')+0.4,'lap']],
                       gesture=[[E('l34')-0.6,'nod']])}),
     camera=cam((q0,1.25,540,1250),(S('l35'),1.3,560,1250),(S('l36'),1.35,470,1250),(S('nur2in'),1.35,470,1250)),
     ov=[chips])
nur2 = {"type":"nur","t0":S('nur2in'),"t1":E('nur2out'),"label":"DUO","y":680,
        "lines":[["Allohumma inni a'uzu bika minal hammi val hazan, val 'ajzi val kasal, val buxli val jubn, va zola'id-dayni va g'olabatir-rijal.",38,"#c9d2f0",True],
                 ["Allohim, g'am-tashvishdan, ojizlik va dangasalikdan, baxillik va qo'rqoqlikdan, qarzning og'irligidan va odamlarning g'olib kelishidan Sendan panoh so'rayman.",50,"#ffe6a0",False],
                 ["Imom Buxoriy rivoyati",36,"#c9d2f0",True]]}
shot(S('nur2in'), E('nur2out'), 'masjid', mos({'domla': dict(expr='warm'), 'bekzod': dict(expr='neutral', hold='paper', arms='lap')}),
     camera=cam((0,1.35,470,1250)), ov=[nur2])
g0 = E('nur2out')
shot(g0, E('l40')+0.4, 'masjid',
     [dict(char='domla', x=300, y=1580, facing=1, expr=[[g0,'warm'],[S('l40'),'happy']],
           move=[[g0,[160,1580]],[g0+0.5,[300,1580]]], gesture=[[S('l40')+0.3,'nod']]),
      dict(char='bekzod', x=780, y=1560, facing=-1, floor=True, expr=[[g0,'neutral'],[S('l40'),'happy']], hold='paper', arms='lap')],
     camera=cam((g0,1.05,540,1100),(E('l40'),1.12,500,1100)))
shot(S('tip'), E('tip'), 'masjid_tash',
     [dict(char='bekzod', x=700, y=1700, scale=0.75, facing=1, expr='warm', hold='paper', arms='read',
           move=[[S('tip'),[540,1640]],[E('tip'),[760,1700]]])],
     camera=cam((0,1.0,540,960)), bgo={"mode":"day"},
     ov=[{"type":"tip","t0":S('tip')+0.2,"t1":E('tip'),"y":170,
          "items":["Hammasini bitta varaqqa yozing","Yangi foizli qarz olmang, borini birinchi yoping",
                   "Yashirmang: oila bilan gaplashing"]}])

# ---------------- CLIFFHANGER
k2 = {"type":"tint","color":"#100a25","a":0.3,"spot":[300,600,1000]}
v0 = S('eve')
kit = lambda over: [dict(char='rustam', x=250, y=1500, pose='sit', facing=1, **over.get('rustam', {})),
                    dict(char='bekzod', x=830, y=1500, facing=-1, **over.get('bekzod', {}))]
ktab = [dict(type='kitchen_table', x=540, y=1620, w=760, items=['teapot','tea','tea'])]
shot(v0, E('l43')+0.05, 'kitchen2', kit({
        'rustam': dict(expr=[[v0,'tired'],[S('l41'),'neutral'],[S('l42')+1.0,'surprised'],[S('l43'),'angry']],
                       hold='tea', arms='phone', gesture=[[S('l43')+0.1,'shake']]),
        'bekzod': dict(expr=[[v0,'serious'],[S('l42'),'warm'],[S('l43'),'worried']], move=[[v0,[1250,1500]],[v0+0.8,[830,1500]]],
                       pose=[[v0,'stand'],[v0+0.85,'sit']], hold='paper', arms=[[v0,'read'],[S('l41'),'give'],[E('l41'),'read']])}),
     ktab, cam((v0,1.1,540,1150),(S('l43'),1.15,540,1150),(S('l43')+0.25,1.5,300,1150),(E('l43'),1.55,300,1150)),
     bgo={"mode":"eve"}, ov=[k2], fade_in=0.35)
gq = E('l43')+0.05
neigh = []
for c, x, y in (('qoshni1',210,1219),('qoshni2',540,1219),('qoshni3',870,1219),('namozxon1',210,1899),('qoshni4',540,1899),('namozxon2',870,1899)):
    neigh.append(dict(char=c, x=x, y=y, facing=1 if x < 540 else -1, expr='surprised', turn=-0.3 if x > 540 else 0.3))
shot(gq, E('gag'), 'qoshnilar', neigh, [dict(type='facade', x=540, y=9999)],
     cam((gq,1.0,540,960),(E('gag'),1.08,540,960)), ov=[{"type":"flash","t0":gq,"t1":gq+0.2,"a":0.5}])
s0 = E('gag')
shot(s0, E('knock'), 'kitchen2', kit({
        'rustam': dict(expr=[[s0,'angry'],[S('l44')+0.6,'sad'],[S('knock'),'scared']], hold='tea', arms='phone',
                       turn=[[s0,0],[S('knock')+0.3,0],[S('knock')+0.6,-0.7]]),
        'bekzod': dict(pose='sit', expr=[[s0,'sad'],[S('knock'),'surprised']], hold='paper', arms='read',
                       turn=[[s0,0],[S('knock')+0.3,0],[S('knock')+0.6,-0.7]])}),
     ktab, cam((s0,1.5,780,1150),(E('l44'),1.5,780,1150),(S('stare')+0.2,1.6,300,1150),(E('stare'),1.7,300,1150),
              (S('knock')+0.3,1.1,540,1150),(E('knock'),1.1,540,1150)),
     bgo={"mode":"eve"}, ov=[k2])
z0 = S('gate')
shot(z0, E('l46')+0.4, 'darvoza',
     [dict(char='ziyod', x=620, y=1500, facing=-1, expr=[[z0,'smirk'],[S('l46'),'serious'],[E('l46'),'smirk']],
           gesture=[[S('l45')+0.2,'nod']]),
      dict(char='rustam', x=250, y=1660, scale=1.1, facing=1, expr='scared'),
      dict(char='bekzod', x=130, y=1600, scale=1.0, facing=1, expr='worried')],
     camera=cam((z0,1.1,450,1150),(E('l46'),1.2,480,1150)))
h0 = E('l46')+0.4
shot(h0, E('l47')+0.3, 'hovli',
     [dict(char='ziyod', x=260, y=1580, facing=1, expr=[[h0,'neutral'],[S('l47'),'smirk']], turn=[[h0,0],[S('l47'),0.6]]),
      dict(char='shahzoda', x=830, y=1520, scale=0.92, facing=1, expr='neutral', arms='hang', hold='laundry')],
     camera=cam((h0,1.05,540,1050),(E('l47'),1.12,480,1050)), bgo={"mode":"eve","lit":True,"clothesline":True},
     ov=[{"type":"tint","color":"#100a25","a":0.25}])
w0 = E('l47')+0.3
shot(w0, E('away'), 'darvoza',
     [dict(char='rustam', x=380, y=1560, facing=1, expr=[[w0,'scared'],[w0+0.6,'ashamed']], turn=[[w0,0.2],[w0+0.6,0.2],[w0+1.0,-0.9]]),
      dict(char='bekzod', x=720, y=1560, facing=-1, expr='worried')],
     camera=cam((w0,1.35,540,1200),(E('away'),1.45,460,1200)))
c1 = S('corr')
shot(c1, E('corr'), 'corridor',
     [dict(char='gulnora', x=470, y=1560, facing=1, expr=[[c1,'scared'],[c1+1.2,'crying']],
           hold=[[c1,'daftar'],[c1+1.15,None]], arms=[[c1,'chest'],[c1+1.15,'rest']], turn=0.5)],
     camera=cam((c1,1.0,540,1050),(E('corr'),1.12,520,1050)),
     ov=[{"type":"fallbook","t0":c1+1.15,"t1":E('corr'),"x":540,"y0":1080,"y1":1520}], fade_in=0.3)
shot(S('final'), E('final'), 'black',
     ov=[{"type":"counter","t0":S('final'),"t1":E('final'),"value":"120 000 000","roll":0.0,"big":True,"y":700,
          "extra":"+5 000 000 · ertagacha","extra_t":0.4,"hold_end":True}])
shot(S('end'), E('end'), 'black', ov=[{"type":"end","t0":S('end'),"t1":E('end')}])

chars = {c: f"chars/{c}.json" for c in ['bekzod','madina','madina_kelin','rustam','gulnora','shahzoda','buvi','domla',
                                         'ziyod','qoshni4','qoshni1','qoshni2','qoshni3','namozxon1','namozxon2']}
ep = {"version":"1.1","title":"Odamlar nima deydi - 1-qism","size":[1080,1920],"fps":30,"fade":0,
      "talk_gestures":True,"subtitles":True,"subtitle_y":1600,"characters":chars,"lines":lines,"shots":shots}
json.dump(ep, open(f'{EP}/episode.json','w'), ensure_ascii=False, indent=1)
print('total %.2f s, %d shots, %d lines' % (TOTAL, len(shots), len(lines)))
