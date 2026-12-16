"""Episode 7 additions on top of ep6x (same look): snow, courier bag, order phone, salary note, neighbours-at-windows
gag, classmates' phone, laptop lesson, somsa, income ledger, Muqaddas opa's gate at night."""
import math, random, sys
sys.path.insert(0, '/home/claude/ep6')
import ep6x, ep2x, odam
from ep2x import _phone_frame, car, _car_icon
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, lerp, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, radial_glow, window, _mono, _hand, _alpha)

odam.NAMES['sardor'] = ('Sardor', '#c8d0ff')
odam.NAMES['qoshni3'] = ("Qo'shni ayol", '#f0c0a0')

# ---------------------------------------------------------------- hand props
_prev_prop = odam.chm.draw_prop


def _somsa(ctx, x, y, s=1.0):
    ctx.move_to(x - 22 * s, y + 10 * s)
    ctx.line_to(x, y - 16 * s)
    ctx.line_to(x + 22 * s, y + 10 * s)
    ctx.close_path()
    fs(ctx, '#e0a85a', 2.5, '#8a5a2a')
    ell(ctx, x - 4 * s, y + 2 * s, 2 * s, 2 * s)
    fill(ctx, '#3a2a1a')
    ell(ctx, x + 6 * s, y, 2 * s, 2 * s)
    fill(ctx, '#3a2a1a')


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    if name == 'kbag':
        ctx.arc(rx, ry - 10, 26, math.pi, 2 * math.pi)
        setc(ctx, '#2a2a2a')
        ctx.set_line_width(7)
        ctx.stroke()
        rrect(ctx, rx - 75, ry - 10, 150, 130, 14)
        fs(ctx, '#f5c21b', 4, '#6a5000')
        rrect(ctx, rx - 50, ry + 25, 100, 40, 8)
        fill(ctx, '#2a2a2a')
        text(ctx, "KURYER", rx, ry + 53, 22, '#f5c21b')
    elif name == 'paket':
        rrect(ctx, rx - 38, ry - 6, 76, 90, 10)
        fs(ctx, '#f4f4f0', 3, '#9a9a9a')
        line(ctx, [(rx - 14, ry - 6), (rx - 8, ry - 26), (rx + 8, ry - 26), (rx + 14, ry - 6)], '#9a9a9a', 4)
    elif name == 'somsa_tray':
        cx, cy = (lx + rx) / 2, (ly + ry) / 2 - 10
        ell(ctx, cx, cy, 120, 26)
        fs(ctx, '#c8c8d0', 4, '#7a7a84')
        for k in range(5):
            _somsa(ctx, cx - 80 + k * 40, cy - 14 - (k % 2) * 8, 0.9)
    elif name == 'somsa1':
        _somsa(ctx, rx, ry - 14, 1.2)
    else:
        _prev_prop(ctx, name, hands)


odam.chm.draw_prop = draw_prop


# ---------------------------------------------------------------- props
def laptop(ctx, cx, base_y, **kw):
    """open laptop on a table top; screen shows four children in a video lesson."""
    rrect(ctx, cx - 150, base_y - 12, 300, 16, 6)
    fs(ctx, '#8a8e98', 3, '#4a4e58')
    ctx.move_to(cx - 135, base_y - 12)
    ctx.line_to(cx - 120, base_y - 200)
    ctx.line_to(cx + 120, base_y - 200)
    ctx.line_to(cx + 135, base_y - 12)
    ctx.close_path()
    fs(ctx, '#2a2c34', 4, '#15161b')
    cols = ['#f0b080', '#e0a070', '#f2c09a', '#d89a6a']
    for i in range(4):
        x = cx - 100 + (i % 2) * 100
        y = base_y - 185 + (i // 2) * 82
        rrect(ctx, x, y, 92, 74, 6)
        fill(ctx, ['#8ac0e8', '#b0e0a0', '#f0d080', '#d0b0f0'][i])
        ell(ctx, x + 46, y + 40, 18, 20)
        fill(ctx, cols[i])
        ell(ctx, x + 40, y + 38, 2.5, 2.5)
        fill(ctx, '#1a1a1a')
        ell(ctx, x + 52, y + 38, 2.5, 2.5)
        fill(ctx, '#1a1a1a')
        if i % 2 == 0:
            line(ctx, [(x + 70, y + 60), (x + 78, y + 22)], cols[i], 6)


def sumkalar(ctx, cx, base_y, **kw):
    """two packed travel bags by the door."""
    for dx, w, h, c in ((-70, 130, 110, '#7a3a4a'), (60, 110, 150, '#3a4a6a')):
        rrect(ctx, cx + dx - w / 2, base_y - h, w, h, 14)
        fs(ctx, c, 4, '#1a1a1e')
        line(ctx, [(cx + dx - w / 2 + 10, base_y - h + 30), (cx + dx + w / 2 - 10, base_y - h + 30)], '#1a1a1e', 3)
        ctx.arc(cx + dx, base_y - h, 22, math.pi, 2 * math.pi)
        setc(ctx, '#1a1a1e')
        ctx.set_line_width(6)
        ctx.stroke()


def carsnow(ctx, cx, base_y, scale=0.55, **kw):
    car(ctx, cx, base_y, ribbon=True, scale=scale)
    ctx.save()
    ctx.translate(cx, base_y)
    ctx.scale(scale, scale)
    ctx.move_to(-90, -292)
    ctx.curve_to(-40, -322, 60, -322, 110, -292)
    ctx.close_path()
    fill(ctx, '#f4f8ff')
    rrect(ctx, -320, -178, 640, 18, 9)
    fill(ctx, '#f4f8ff', 0.9)
    ctx.restore()


def eshik(ctx, cx, base_y, _tl=0.0, open_t=None, **kw):
    """the gate leaf in Muqaddas opa's doorway; swings aside at open_t (drawn in front of whoever waits inside)."""
    op = ease(clamp((_tl - open_t) / 0.6)) if open_t is not None else 0
    x0, x1, top = 560, 840, 620
    w = (x1 - x0) * (1 - 0.82 * op)
    ctx.rectangle(x0, top, w, FLOOR + 40 - top)
    fs(ctx, '#6a3a22', 5, '#2a1408')
    if w > 80:
        for k in range(3):
            rrect(ctx, x0 + 18, top + 30 + k * 225, w - 36, 190, 8)
            setc(ctx, '#4a2612')
            ctx.set_line_width(4)
            ctx.stroke()
        ell(ctx, x0 + w - 30, top + 330, 9, 9)
        fill(ctx, '#e0b040')


bgm.PROPS.update({"laptop": laptop, "sumkalar": sumkalar, "carsnow": carsnow, "eshik": eshik})


# ---------------------------------------------------------------- background
def muqgate(ctx, t, pal=None, **kw):
    """Muqaddas opa's tall gate at night in snow; the doorway glows warm when the leaf opens."""
    vgrad(ctx, 0, 0, W, FLOOR, '#141a3a', '#3a3a6a')
    rs = random.Random(4)
    for _ in range(40):
        ell(ctx, rs.uniform(0, W), rs.uniform(0, 380), 2, 2)
        fill(ctx, '#ffffff', 0.6)
    ctx.rectangle(0, 420, W, FLOOR - 420)
    fs(ctx, '#7a6a66', 5)
    for y in range(460, FLOOR, 70):
        line(ctx, [(0, y), (W, y)], '#6a5a56', 3)
    # snow on the wall top
    rrect(ctx, -10, 405, W + 20, 30, 15)
    fill(ctx, '#f4f8ff')
    # grand gate frame
    rrect(ctx, 520, 570, 360, FLOOR + 40 - 570, 10)
    fs(ctx, '#3a2418', 6, '#1a0c06')
    vgrad(ctx, 560, 620, 280, FLOOR + 40 - 620, '#ffd38a', '#c88a4a')
    radial_glow(ctx, 700, 1000, 380, '#ffcf80', 0.25)
    ctx.move_to(500, 580)
    ctx.line_to(700, 470)
    ctx.line_to(900, 580)
    ctx.close_path()
    fs(ctx, '#5a3420', 5, '#1a0c06')
    ctx.move_to(490, 580)
    ctx.curve_to(600, 530, 800, 530, 910, 580)
    setc(ctx, '#f4f8ff')
    ctx.set_line_width(14)
    ctx.stroke()
    # lamp
    radial_glow(ctx, 960, 600, 200, '#ffe0a0', 0.4)
    ell(ctx, 960, 600, 20, 26)
    fill(ctx, '#ffe9a0')
    # snowy ground
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#dfe6f4', '#b8c4dc')


bgm.BACKGROUNDS.update({"muqgate": muqgate})


# ---------------------------------------------------------------- overlays
def ov_snow(ctx, u, d, o):
    rs = random.Random(11)
    n = o.get('n', 70)
    for i in range(n):
        x0 = rs.uniform(0, W)
        sp = rs.uniform(90, 200)
        r = rs.uniform(3, 8)
        y = (rs.uniform(0, H) + u * sp) % (H + 40) - 20
        x = x0 + 30 * math.sin(u * 0.8 + i)
        ell(ctx, x, y, r, r)
        fill(ctx, '#ffffff', 0.75)


def ov_order(ctx, u, d, o):
    """courier app on a phone: new order card (no brand)."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.35)
    ctx.push_group()
    s = o.get('scale', 1.0)
    ctx.translate(o.get('x', 190), o.get('y', 170) + (1 - k) * 160)
    ctx.scale(s, s)
    w, h = 700, 900
    _phone_frame(ctx, 0, 0, w, h)
    rrect(ctx, 24, 70, w - 48, 110, 0)
    fill(ctx, '#f5c21b')
    text(ctx, o.get('head', "YANGI BUYURTMA"), w / 2, 140, 44, '#2a2000')
    # mini map
    rrect(ctx, 50, 210, w - 100, 300, 20)
    fill(ctx, '#dfe8d8')
    for k2 in range(4):
        line(ctx, [(50, 260 + k2 * 70), (w - 50, 240 + k2 * 75)], '#ffffff', 10)
    line(ctx, [(220, 210), (300, 510)], '#ffffff', 12)
    px, py = 470, 330
    ctx.move_to(px, py + 50)
    ctx.curve_to(px - 50, py, px - 40, py - 50, px, py - 50)
    ctx.curve_to(px + 40, py - 50, px + 50, py, px, py + 50)
    fill(ctx, '#e0302a')
    ell(ctx, px, py - 12, 14, 14)
    fill(ctx, '#ffffff')
    text(ctx, "Manzil:", 60, 580, 36, '#8a8e98', bold=False, align='left')
    text(ctx, o.get('addr', "Muqaddas opaning uyi"), 60, 640, 46, '#15161b', align='left')
    text(ctx, o.get('sub', "350 m · Qabul qilish"), 60, 700, 34, '#3a7a3a', bold=False, align='left')
    rrect(ctx, 60, 740, w - 120, 90, 45)
    fill(ctx, '#2a9a4a')
    text(ctx, "QABUL QILDIM", w / 2, 800, 38, '#ffffff')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def _note(ctx, x0, y0, w, h, title, rot=-0.02):
    ctx.save()
    ctx.translate(x0 + w / 2, y0 + h / 2)
    ctx.rotate(rot)
    ctx.translate(-(x0 + w / 2), -(y0 + h / 2))
    rrect(ctx, x0, y0, w, h, 14)
    fs(ctx, '#f6edd2', 5, '#b8a070')
    for k in range(int((h - 130) / 66) + 1):
        line(ctx, [(x0 + 30, y0 + 110 + k * 66), (x0 + w - 30, y0 + 110 + k * 66)], '#a8b4c8', 2)
    line(ctx, [(x0 + 90, y0 + 20), (x0 + 90, y0 + h - 20)], '#e07a7a', 3)
    _hand(ctx, title, x0 + 120, y0 + 76, 42, '#3a2a1a')


def _rows(ctx, x0, y0, rows, u, step=96, size=50):
    for i, (s, tt, col) in enumerate(rows):
        if u <= tt:
            continue
        k = clamp((u - tt) / 0.7)
        yy = y0 + i * step
        ctx.save()
        ctx.rectangle(x0 - 20, yy - 70, 820 * k, 100)
        ctx.clip()
        _hand(ctx, s, x0, yy, size, col)
        ctx.restore()


def ov_hisob(ctx, u, d, o):
    """Bekzod's quick sum: salary, debt, '8 yil?!'."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    x0, y0 = 120, o.get('y', 140)
    _note(ctx, x0, y0, 840, 430, "Hisob")
    t = o.get('times', [0.3, 1.6, 3.2])
    _rows(ctx, x0 + 120, y0 + 175, [("Oylik: 4 500 000", t[0], '#1e2a5a'), ("Qarz: 72 000 000", t[1], '#1e2a5a')], u)
    if u > t[2]:
        k = ease_out(clamp((u - t[2]) / 0.3))
        ctx.save()
        ctx.translate(x0 + 600, y0 + 370)
        ctx.rotate(-0.12)
        ctx.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
        rrect(ctx, -170, -60, 340, 100, 14)
        setc(ctx, '#c0201a', k)
        ctx.set_line_width(7)
        ctx.stroke()
        text(ctx, "8 YIL?!", 0, 14, 64, '#c0201a')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def _face(ctx, x, y, skin, cover, kind):
    if kind == 'scarf':
        ell(ctx, x, y, 62, 70)
        fill(ctx, cover)
    ell(ctx, x, y + 4, 46, 52)
    fill(ctx, skin)
    if kind == 'doppi':
        rrect(ctx, x - 44, y - 60, 88, 34, 8)
        fill(ctx, cover)
    for dx in (-17, 17):
        ell(ctx, x + dx, y, 11, 13)
        fill(ctx, '#ffffff')
        ell(ctx, x + dx + 3, y + 2, 6, 6)
        fill(ctx, '#1a1a1a')
    ell(ctx, x, y + 30, 10, 7)
    fill(ctx, '#6a2a2a')


def ov_derazalar(ctx, u, d, o):
    """the running gag: neighbours' faces pop up in windows when Rustam aka says 'Odamlar nima deydi?!'."""
    a = _alpha(u, d, 0.15)
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#2a2340')
    faces = [('#efc09c', '#c03a5a', 'scarf'), ('#d9a074', '#16161a', 'doppi'), ('#e8b48c', '#4a6ab0', 'scarf'),
             ('#d4a27c', '#3a3a3a', 'doppi')]
    pos = [(290, 560), (790, 560), (290, 1100), (790, 1100)]
    for i, ((x, y), (sk, cv, kind)) in enumerate(zip(pos, faces)):
        rrect(ctx, x - 200, y - 220, 400, 440, 16)
        fs(ctx, '#ffd98a', 14, '#6d4c35')
        line(ctx, [(x, y - 220), (x, y + 220)], '#6d4c35', 10)
        k = ease_out(clamp((u - 0.1 - i * 0.18) / 0.18))
        if k > 0:
            ctx.save()
            ctx.rectangle(x - 190, y - 210, 380, 420)
            ctx.clip()
            ctx.save()
            ctx.translate(x + (0.5 - (i % 2)) * 40, y + 40 + (1 - k) * 380)
            ctx.scale(2.6, 2.6)
            _face(ctx, 0, 0, sk, cv, kind)
            ctx.restore()
            ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_sinf(ctx, u, d, o):
    """classmates' feed on Bekzod's phone: office, car, travel."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.35)
    ctx.push_group()
    x, y, w, h = 190, 150 + (1 - k) * 160, 700, 930
    _phone_frame(ctx, x, y, w, h)
    posts = [("Jasur: yangi ofisim!", '#cfe0f4', 'office'), ("Alisher: yangi mashina", '#f4e0cf', 'car'),
             ("Doniyor: Dubay safari", '#d8f0f4', 'plane')]
    for i, (cap, bgc, icon) in enumerate(posts):
        yy = y + 100 + i * 265
        rrect(ctx, x + 50, yy, w - 100, 200, 16)
        fill(ctx, bgc)
        cx, cy = x + 190, yy + 100
        if icon == 'office':
            ctx.rectangle(cx - 60, cy - 80, 120, 150)
            fs(ctx, '#5a7aa0', 3, '#2a3a5a')
            for r in range(4):
                for c in range(3):
                    ctx.rectangle(cx - 48 + c * 36, cy - 68 + r * 34, 22, 20)
                    fill(ctx, '#e8f0ff')
        elif icon == 'car':
            _car_icon(ctx, cx, cy, 0.45)
        else:
            ctx.save()
            ctx.translate(cx, cy)
            ctx.rotate(-0.3)
            rrect(ctx, -80, -12, 160, 24, 12)
            fill(ctx, '#6a7a90')
            ctx.move_to(-10, -10)
            ctx.line_to(20, -70)
            ctx.line_to(36, -70)
            ctx.line_to(30, -10)
            fill(ctx, '#6a7a90')
            ctx.move_to(-10, 10)
            ctx.line_to(20, 70)
            ctx.line_to(36, 70)
            ctx.line_to(30, 10)
            fill(ctx, '#6a7a90')
            ctx.restore()
        text(ctx, cap, x + 290, yy + 110, 32, '#15161b', align='left')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_yollar(ctx, u, d, o):
    """rules card reused as '3 HALOL YO'L' plus a footer rule."""
    ep6x.ov_rules3(ctx, u, d, o)
    ft = o.get('foot_t')
    if ft is not None and u > ft:
        a = _alpha(u, d, 0.3) * ease_out(clamp((u - ft) / 0.35))
        y0 = o.get('y', 110) + 110 + 92 * 3 + 20
        ctx.push_group()
        rrect(ctx, 170, y0, 740, 80, 40)
        fill(ctx, '#2a9a4a')
        text(ctx, o.get('foot', "Har so'm — qarzga!"), W / 2, y0 + 54, 40, '#ffffff')
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)


def ov_kirim(ctx, u, d, o):
    """three-week income page, each line written in, total in green."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    x0, y0 = 110, o.get('y', 150)
    _note(ctx, x0, y0, 860, 560, "Kirim · 3 hafta", rot=0.015)
    t = o.get('times', [0.3, 1.0, 1.7, 2.6])
    _rows(ctx, x0 + 120, y0 + 175, [("Kuryerlik  +1 500 000", t[0], '#1e2a5a'), ("Darslar  +800 000", t[1], '#1e2a5a'),
                                    ("Somsa  +700 000", t[2], '#1e2a5a'), ("Jami: 3 000 000 → qarzga", t[3], '#1a7a3a')],
          u, step=100, size=48)
    if u > t[3] - 0.2:
        line(ctx, [(x0 + 120, y0 + 425), (x0 + 120 + 600 * clamp((u - t[3] + 0.2) / 0.3), y0 + 445)], '#1e2a5a', 4)
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"snow": ov_snow, "order": ov_order, "hisob": ov_hisob, "derazalar": ov_derazalar,
                      "sinf": ov_sinf, "yollar": ov_yollar, "kirim": ov_kirim})

_draw6 = scm.Episode.draw


def _draw(self, ctx, t, out=None):
    sh = self.shot_at(t)
    tl = t - sh['_t0']
    for p in sh.get('props', []):
        if p['type'] == 'eshik':
            p['_tl'] = tl
    return _draw6(self, ctx, t, out)


scm.Episode.draw = _draw
