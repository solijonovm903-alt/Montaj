"""Episode 5 additions on top of ep3x (same look): store room + wardrobe avalanche, blankets, cartons,
listing phone, voice-message phone, notebook back page, receipt."""
import math, random, sys
sys.path.insert(0, '/home/claude/ep3')
import ep3x, ep2x, odam
from ep2x import _phone_frame, _interp
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, lerp, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, radial_glow, window, ikat_band, _mono, _hand, _alpha)

odam.NAMES['muqaddas'] = ('Muqaddas opa', '#ffb0c8')

KCOL = ['#e86a8a', '#6ab0e8', '#f0c050', '#8ad07a', '#c08ae8', '#f08a50', '#5ad0c8']


def _korpa(ctx, x, y, w=150, h=46, col='#e86a8a', wrap_=True, rot=0.0, old=False):
    """a folded blanket seen from the side; wrap_ = still in shop plastic."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    rrect(ctx, -w / 2, -h / 2, w, h, h * 0.45)
    fs(ctx, col, 4, '#3a2a2a')
    if old:
        for k, c2 in enumerate(('#c8a050', '#5a8ac0', '#a04a3a')):
            rrect(ctx, -w / 2 + 14 + k * 40, -h / 2 + 8, 30, h - 16, 4)
            fs(ctx, c2, 2.5, '#3a2a2a')
    else:
        line(ctx, [(-w / 2 + 12, 0), (w / 2 - 12, 0)], '#ffffff', 3, 0.45)
        for k in range(4):
            ell(ctx, -w / 2 + 25 + k * (w - 50) / 3, -h / 4, 6, 4)
            fill(ctx, '#ffffff', 0.5)
    if wrap_:
        rrect(ctx, -w / 2 - 6, -h / 2 - 6, w + 12, h + 12, h * 0.5)
        fill(ctx, '#dff2ff', 0.28)
        line(ctx, [(-w / 2 + 6, -h / 2 + 4), (-w / 2 + 40, -h / 2 + 4)], '#ffffff', 4, 0.8)
    ctx.restore()


def _carton(ctx, cx, cy, w, h, label=None, size=30, col='#c89a5a'):
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, 6)
    fs(ctx, col, 4, '#6a4a2a')
    ctx.move_to(cx - w / 2, cy - h / 2)
    ctx.line_to(cx - w / 2 - 18, cy - h / 2 - 34)
    ctx.line_to(cx - 6, cy - h / 2 - 34)
    ctx.line_to(cx, cy - h / 2)
    ctx.close_path()
    fs(ctx, '#b0844a', 3.5, '#6a4a2a')
    ctx.move_to(cx + w / 2, cy - h / 2)
    ctx.line_to(cx + w / 2 + 18, cy - h / 2 - 34)
    ctx.line_to(cx + 6, cy - h / 2 - 34)
    ctx.line_to(cx, cy - h / 2)
    ctx.close_path()
    fs(ctx, '#b0844a', 3.5, '#6a4a2a')
    if label:
        _hand(ctx, label, cx, cy + size * 0.35, size, '#1e1a1a', align='center')


# ---------------------------------------------------------------- hand props
_prev_prop = odam.chm.draw_prop


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    cx, cy = (lx + rx) / 2, (ly + ry) / 2
    if name == 'korpa':
        for k in range(2):
            _korpa(ctx, cx, cy - 40 - k * 42, 170, 44, KCOL[k])
    elif name == 'korpa3':
        for k in range(3):
            _korpa(ctx, cx, cy - 40 - k * 42, 170, 44, KCOL[k + 2])
    elif name == 'oldkorpa':
        _korpa(ctx, cx, cy - 30, 190, 64, '#b84a4a', wrap_=False, old=True)
    elif name == 'carton':
        _carton(ctx, cx, cy - 50, 170, 120)
    elif name == 'money':
        for k in range(3):
            rrect(ctx, rx - 50, ry - 40 - k * 14, 100, 46, 4)
            fs(ctx, '#7ac08a', 3, '#2a5a3a')
        ell(ctx, rx, ry - 50, 14, 14)
        fs(ctx, '#ffffff', 2, '#2a5a3a')
    else:
        _prev_prop(ctx, name, hands)


odam.chm.draw_prop = draw_prop


# ---------------------------------------------------------------- backgrounds
def ombor(ctx, t, pal=None, **kw):
    """store room: plain wall, small high window, a shelf with jars, carpet."""
    vgrad(ctx, 0, 0, W, FLOOR, '#e6d6bc', '#cdb896')
    ctx.rectangle(0, FLOOR - 160, W, 160)
    fill(ctx, '#bfa682')
    line(ctx, [(0, FLOOR - 160), (W, FLOOR - 160)], '#9a8060', 6)
    window(ctx, 760, 240, 220, 170, '#bfe6ff', '#6d4c35', 8)
    radial_glow(ctx, 870, 330, 420, '#fff4d0', 0.25)
    # shelf with jars (left)
    line(ctx, [(30, 720), (300, 720)], '#7a5434', 14)
    for k, c in enumerate(('#e0a040', '#c04a3a', '#80b050', '#e0c060')):
        rrect(ctx, 50 + k * 62, 640, 48, 76, 10)
        fs(ctx, c, 3, '#5a3a2a')
        ctx.rectangle(50 + k * 62, 628, 48, 16)
        fs(ctx, '#d8d8d8', 3, '#5a3a2a')
    # floor + carpet
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#a88a64', '#7a6044')
    rrect(ctx, 60, FLOOR + 140, W - 120, 420, 20)
    fs(ctx, '#9a2a32', 5, '#5a1a1a')
    rrect(ctx, 100, FLOOR + 175, W - 200, 350, 14)
    setc(ctx, '#e0b850')
    ctx.set_line_width(5)
    ctx.stroke()


bgm.BACKGROUNDS.update({"ombor": ombor})


# ---------------------------------------------------------------- props
def shkaf(ctx, cx, base_y, _tl=0.0, open_t=0.4, fall_t=0.7, **kw):
    """tall wardrobe stacked with wrapped blankets; doors swing open at open_t, the stack spills at fall_t."""
    w, h = 560, 1040
    x0, top = cx - w / 2, base_y - h
    rrect(ctx, x0 - 14, top - 30, w + 28, h + 30, 10)
    fs(ctx, '#8a5a34', 5, '#4a2a18')
    ctx.rectangle(x0, top, w, h - 20)
    fill(ctx, '#4a3020')
    # shelves
    for k in range(1, 4):
        line(ctx, [(x0, top + k * 250), (x0 + w, top + k * 250)], '#6a4228', 10)
    # blankets on shelves: the lower ones leave once the spill starts
    rnd = random.Random(5)
    gone = clamp((_tl - fall_t) / 0.9) if fall_t is not None else 0
    n = 0
    for sh in range(4):
        for k in range(4):
            n += 1
            y = top + sh * 250 + 230 - k * 50
            if sh >= 2 and gone > 0:
                continue
            if sh == 1 and gone > (k + 1) / 5:
                continue
            _korpa(ctx, cx + rnd.uniform(-20, 20), y, 470, 46, KCOL[(sh * 4 + k) % len(KCOL)])
    # doors
    op = ease(clamp((_tl - open_t) / 0.35)) if open_t is not None else 0
    for side in (-1, 1):
        hx = cx + side * w / 2
        dw = w / 2 * (1 - 0.85 * op)
        ctx.move_to(hx, top)
        ctx.line_to(hx - side * dw, top + 18 * op)
        ctx.line_to(hx - side * dw, base_y - 20 - 18 * op)
        ctx.line_to(hx, base_y - 20)
        ctx.close_path()
        fs(ctx, '#a0703c', 5, '#4a2a18')
        ell(ctx, hx - side * dw * 0.88, top + h / 2, 9, 9)
        fill(ctx, '#e0c060')


def korpa_fall(ctx, cx, base_y, _tl=0.0, fall_t=0.7, n=14, **kw):
    """blankets tumbling out of the wardrobe into a mound that buries whoever stands in front (draw after her)."""
    rnd = random.Random(11)
    slots = []
    for r, c in enumerate((4, 3, 3, 2, 1, 1)):
        wdt = 540 - r * 90
        for j in range(c):
            ex = cx + (j - (c - 1) / 2) * (wdt / max(1, c)) + rnd.uniform(-15, 15)
            slots.append((ex, base_y - 40 - r * 105))
    for i in range(min(n, len(slots))):
        t0 = fall_t + i * 0.06
        k = clamp((_tl - t0) / 0.45)
        if k <= 0:
            continue
        sx, sy = cx + rnd.uniform(-160, 160), base_y - 900 + rnd.uniform(-60, 60)
        ex, ey = slots[i]
        x = lerp(sx, ex, k)
        y = lerp(sy, ey, k * k) - math.sin(k * math.pi) * 50
        rot = (1 - k) * rnd.uniform(-1.2, 1.2) + rnd.uniform(-0.2, 0.2) * k
        _korpa(ctx, x, y, 230, 78, KCOL[i % len(KCOL)], rot=rot)


def sadaqa_box(ctx, cx, base_y, **kw):
    rrect(ctx, cx - 130, base_y - 210, 260, 210, 10)
    fs(ctx, '#2f6f80', 5, '#1a3a44')
    rrect(ctx, cx - 110, base_y - 180, 220, 70, 8)
    fill(ctx, '#f4ead2')
    text(ctx, "Muhtoj oilalar", cx, base_y - 152, 28, '#1a3a44')
    text(ctx, "uchun", cx, base_y - 120, 28, '#1a3a44')


def cartons(ctx, cx, base_y, _tl=0.0, fills=(), **kw):
    """three labelled cartons in the yard; fills = [[t, box, kind], ...] stack items as time passes."""
    labels = ("ISHLATAMIZ", "SOTAMIZ", "BERAMIZ")
    for b in range(3):
        x = cx + (b - 1) * 330
        cnt = [f for f in fills if f[1] == b and _tl >= f[0]]
        for j, f in enumerate(cnt[:4]):
            y = base_y - 150 - j * 30
            if f[2] == 'old':
                _korpa(ctx, x, y, 200, 54, '#b84a4a', wrap_=False, old=True)
            elif f[2] == 'servis':
                rrect(ctx, x - 80, y - 30, 160, 60, 6)
                fs(ctx, '#ffffff', 3, '#5a6a8a')
                text(ctx, "SERVIS", x, y + 10, 26, '#2a4a8a')
            else:
                _korpa(ctx, x, y, 200, 50, KCOL[(j + b) % len(KCOL)])
        _carton(ctx, x, base_y - 70, 280, 150, labels[b], 34)


def money_stack(ctx, cx, base_y, top=None, **kw):
    y = top if top is not None else base_y - 320
    for k in range(4):
        rrect(ctx, cx - 70 + k * 6, y - k * 12, 140, 52, 5)
        fs(ctx, '#7ac08a', 3, '#2a5a3a')
    ell(ctx, cx + 18, y - 22, 16, 16)
    fs(ctx, '#ffffff', 2, '#2a5a3a')


bgm.PROPS.update({"shkaf": shkaf, "korpa_fall": korpa_fall, "sadaqa_box": sadaqa_box, "cartons": cartons,
                  "money_stack": money_stack})

_draw3 = scm.Episode.draw


def _draw(self, ctx, t, out=None):
    sh = self.shot_at(t)
    tl = t - sh['_t0']
    for p in sh.get('props', []):
        if p['type'] in ('shkaf', 'korpa_fall', 'cartons'):
            p['_tl'] = tl
    return _draw3(self, ctx, t, out)


scm.Episode.draw = _draw


# ---------------------------------------------------------------- overlays
def ov_nasiya(ctx, u, d, o):
    """back page of Gulnora's gift notebook: the red nasiya line writes itself."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    x0, y0 = 120, o.get('y', 150)
    ctx.save()
    ctx.translate(W / 2, y0 + 260)
    ctx.rotate(0.02)
    ctx.translate(-W / 2, -(y0 + 260))
    rrect(ctx, x0, y0, 840, 520, 14)
    fs(ctx, '#f6edd2', 5, '#b8a070')
    for k in range(7):
        line(ctx, [(x0 + 30, y0 + 100 + k * 60), (x0 + 810, y0 + 100 + k * 60)], '#a8b4c8', 2)
    line(ctx, [(x0 + 90, y0 + 20), (x0 + 90, y0 + 500)], '#e07a7a', 3)
    _hand(ctx, "To'y uchun (orqa varaq)", x0 + 120, y0 + 72, 40, '#3a2a1a')
    _hand(ctx, "Ko'rpa 14, servis 2,", x0 + 120, y0 + 200, 44, '#1e2a5a')
    _hand(ctx, "dasturxon 3", x0 + 120, y0 + 260, 44, '#1e2a5a')
    wt = o.get('write', 0.5)
    if u > wt:
        k = clamp((u - wt) / 0.8)
        ctx.save()
        ctx.rectangle(x0 + 100, y0 + 300, 720 * k, 190)
        ctx.clip()
        _hand(ctx, "do'kondan NASIYAGA", x0 + 120, y0 + 370, 48, '#c0201a')
        _hand(ctx, "11 000 000", x0 + 120, y0 + 445, 60, '#c0201a')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def _korpa_photo(ctx, x, y, w, h, gate=False):
    rrect(ctx, x, y, w, h, 18)
    fill(ctx, '#e9dcc4')
    ctx.save()
    rrect(ctx, x, y, w, h, 18)
    ctx.clip()
    if gate:
        ctx.rectangle(x, y, w, h * 0.7)
        fill(ctx, '#6a5a58')
        rrect(ctx, x + w * 0.62, y + 20, w * 0.3, h * 0.66, 6)
        fs(ctx, '#5a3420', 4)
        line(ctx, [(x + w * 0.64, y + 80), (x + w * 0.9, y + 70)], '#c8a050', 6)
        ctx.rectangle(x, y + h * 0.7, w, h * 0.3)
        fill(ctx, '#8a7a64')
    for k in range(5):
        _korpa(ctx, x + w * 0.36, y + h - 40 - k * 40, w * 0.55, 38, KCOL[k])
    ctx.restore()


def ov_elon(ctx, u, d, o):
    """listing app (no brand): camera snaps, listing card, 'joylandi', then three listings."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.35)
    ctx.push_group()
    x, y, w, h = 200, 260 + (1 - k) * 200, 680, 1180
    _phone_frame(ctx, x, y, w, h)
    p1, p2, p3 = o.get('p1', 1.0), o.get('p2', 2.0), o.get('p3', 2.8)
    if u < p1:
        rrect(ctx, x + 24, y + 70, w - 48, h - 120, 30)
        fill(ctx, '#20232a')
        _korpa_photo(ctx, x + 70, y + 260, w - 140, 520)
        for tf in (0.3, 0.7):
            if 0 <= u - tf < 0.12:
                rrect(ctx, x + 24, y + 70, w - 48, h - 120, 30)
                fill(ctx, '#ffffff', 0.8)
        ell(ctx, W / 2, y + h - 140, 50, 50)
        fs(ctx, '#ffffff', 6, '#aaaaaa')
    elif u < p3:
        text(ctx, "Yangi e'lon", x + 60, y + 150, 40, '#15161b', align='left')
        _korpa_photo(ctx, x + 50, y + 190, w - 100, 360)
        text(ctx, "Ko'rpa, 14 ta, yangi", x + 60, y + 620, 38, '#15161b', align='left')
        text(ctx, "Qadog'i ochilmagan", x + 60, y + 680, 34, '#6a6e78', bold=False, align='left')
        text(ctx, "Narxi kelishiladi", x + 60, y + 750, 46, '#1a7a3a', align='left')
        done = u >= p2
        pr = 0 <= u - (p2 - 0.25) < 0.25
        rrect(ctx, x + 60, y + 840, w - 120, 110, 55)
        fill(ctx, '#2a9a4a' if done else ('#1a5a9a' if pr else '#2a7ad0'))
        text(ctx, "Joylandi ✓" if done else "E'lonni joylash", W / 2, y + 912, 44, '#ffffff')
    else:
        text(ctx, "Mening e'lonlarim", x + 60, y + 150, 40, '#15161b', align='left')
        rows = [("Ko'rpa, 14 ta, yangi", 'k'), ("Choy servisi, 2 ta", 's'), ("Dasturxon to'plami, 3 ta", 'd')]
        for i, (s, kind) in enumerate(rows):
            kk = clamp((u - p3 - i * 0.2) / 0.3)
            if kk <= 0:
                continue
            yy = y + 200 + i * 230
            ctx.push_group()
            rrect(ctx, x + 50, yy, w - 100, 200, 18)
            fs(ctx, '#ffffff', 3, '#d0d4dc')
            rrect(ctx, x + 70, yy + 20, 160, 160, 12)
            fill(ctx, '#e9dcc4')
            if kind == 'k':
                for j in range(3):
                    _korpa(ctx, x + 150, yy + 150 - j * 40, 130, 34, KCOL[j])
            elif kind == 's':
                for j in range(2):
                    ell(ctx, x + 125 + j * 55, yy + 110, 24, 18)
                    fs(ctx, '#ffffff', 3, '#2a62b8')
            else:
                rrect(ctx, x + 90, yy + 60, 120, 80, 8)
                fs(ctx, '#c0303a', 3, '#6a1a1a')
                ikat_band(ctx, x + 90, yy + 90, 120, 20, ['#e0b850', '#2f6a8a'])
            text(ctx, s, x + 250, yy + 90, 30, '#15161b', align='left')
            text(ctx, "Faol", x + 250, yy + 140, 28, '#1a7a3a', bold=False, align='left')
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(kk)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_muqphone(ctx, u, d, o):
    """Muqaddas opa's phone: the same listing, the gate is recognisable in the photo."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.35)
    ctx.push_group()
    x, y, w, h = 240, 330 + (1 - k) * 200, 600, 1000
    _phone_frame(ctx, x, y, w, h)
    text(ctx, "E'lonlar", x + 50, y + 140, 36, '#15161b', align='left')
    _korpa_photo(ctx, x + 45, y + 180, w - 90, 380, gate=True)
    zk = clamp((u - o.get('zoom', 0.8)) / 0.4)
    if zk > 0:
        ell(ctx, x + 45 + (w - 90) * 0.77, y + 180 + 380 * 0.37, 90 + 10 * zk, 130 + 10 * zk)
        setc(ctx, '#e0302a', zk)
        ctx.set_line_width(7)
        ctx.stroke()
    text(ctx, "Ko'rpa, 14 ta, yangi", x + 50, y + 640, 36, '#15161b', align='left')
    text(ctx, "Narxi kelishiladi", x + 50, y + 700, 40, '#1a7a3a', align='left')
    text(ctx, "Mahalla: shu yerda", x + 50, y + 760, 30, '#6a6e78', bold=False, align='left')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_voicemsg(ctx, u, d, o):
    """Gulnora's phone buzzing; voice-message counter steps up (1, 5, 17)."""
    a = _alpha(u, d, 0.25)
    steps = o.get('steps', [[0.2, 1], [0.9, 5], [1.6, 17]])
    cur, last = 0, -9
    for st in steps:
        if u >= st[0]:
            cur, last = st[1], st[0]
    buzz = math.sin(u * 70) * 9 * clamp(1 - (u - last) / 0.45) if cur else 0
    ctx.push_group()
    ctx.save()
    ctx.translate(buzz, 0)
    x, y, w, h = 260, 300, 560, 960
    _phone_frame(ctx, x, y, w, h)
    rrect(ctx, x + 24, y + 70, w - 48, h - 120, 30)
    fill(ctx, '#1d2a3a')
    text(ctx, "21:47", W / 2, y + 200, 90, '#ffffff')
    for i in range(min(cur, 4)):
        yy = y + 300 + i * 130
        rrect(ctx, x + 50, yy, w - 100, 110, 22)
        fill(ctx, '#f4f5f8', 0.95)
        ell(ctx, x + 105, yy + 55, 30, 30)
        fill(ctx, '#ffb0c8' if i == 0 else ['#9ad0f0', '#f2d27a', '#a0e0a0'][i % 3])
        text(ctx, "Ovozli xabar", x + 150, yy + 48, 28, '#15161b', align='left')
        for j in range(14):
            hh = 8 + (j * 37 % 23)
            rrect(ctx, x + 150 + j * 18, yy + 78 - hh / 2, 8, hh, 3)
            fill(ctx, '#4a7ad0')
    if cur:
        ell(ctx, x + w - 60, y + 110, 52, 52)
        fill(ctx, '#e0302a')
        text(ctx, str(cur), x + w - 60, y + 126, 48, '#ffffff')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_kvit(ctx, u, d, o):
    """shop receipt: part of the nasiya paid."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.4)
    ctx.push_group()
    x, y = 250, o.get('y', 180) - (1 - k) * 60
    ctx.save()
    ctx.translate(W / 2, y + 220)
    ctx.rotate(-0.03)
    ctx.translate(-W / 2, -(y + 220))
    ctx.move_to(x, y)
    ctx.line_to(x + 580, y)
    for j in range(12):
        ctx.line_to(x + 580 - j * 48 - 24, y + 470)
        ctx.line_to(x + 580 - (j + 1) * 48, y + 440)
    ctx.close_path()
    fs(ctx, '#fbfbf6', 3, '#b0b4bc')
    text(ctx, "KVITANSIYA", W / 2, y + 70, 40, '#15161b')
    line(ctx, [(x + 40, y + 100), (x + 540, y + 100)], '#b0b4bc', 2)
    text(ctx, "Nasiya qarzi", x + 40, y + 170, 34, '#3a3e48', bold=False, align='left')
    text(ctx, "qisman to'landi:", x + 40, y + 220, 34, '#3a3e48', bold=False, align='left')
    _mono(ctx, "8 000 000", W / 2, y + 320, 64, '#1a7a3a', glow=False)
    sk = clamp((u - o.get('stamp', 0.7)) / 0.2)
    if sk > 0:
        ctx.save()
        ctx.translate(x + 430, y + 395)
        ctx.rotate(-0.25)
        ctx.scale(1.4 - 0.4 * sk, 1.4 - 0.4 * sk)
        rrect(ctx, -90, -32, 180, 64, 10)
        setc(ctx, '#2a5ac0', sk)
        ctx.set_line_width(5)
        ctx.stroke()
        text(ctx, "TO'LANDI", 0, 12, 32, '#2a5ac0')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"nasiya": ov_nasiya, "elon": ov_elon, "muqphone": ov_muqphone, "voicemsg": ov_voicemsg,
                      "kvit": ov_kvit})
