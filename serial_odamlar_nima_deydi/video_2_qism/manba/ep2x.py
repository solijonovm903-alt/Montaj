"""Episode 2 additions on top of odam.py (same look): new places, props, overlays."""
import math, random, sys
sys.path.insert(0, '/home/claude/ep1')
import odam
from odam import (cairo, core, bgm, scm, W, H, FLOOR, setc, shade, lerp, clamp, ell, rrect, fs, line, fill,
                  vgrad, text, wrap, ease, ease_out, radial_glow, window, ikat_band, _mono, _hand, _alpha)
from animkit.character import ARMS

ARMS.update({"grab": {"L": (150, -150), "R": (160, -165)},
             "cross": {"L": (30, -110), "R": (32, -112)}})

# ---------------------------------------------------------------- hand props
_prev_prop = odam.chm.draw_prop


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    if name == 'tasbeh':
        for k in range(15):
            a = k / 15 * 2 * math.pi
            ell(ctx, rx + math.cos(a) * 26, ry + 24 + math.sin(a) * 34, 6, 6)
            fs(ctx, '#3f8a5a', 1.5, '#1e4a2a')
        line(ctx, [(rx, ry + 58), (rx, ry + 82)], '#c8a050', 4)
    elif name == 'envelope':
        ctx.save()
        ctx.translate(rx, ry - 20)
        ctx.rotate(-0.12)
        rrect(ctx, -60, -38, 120, 76, 5)
        fs(ctx, '#e8d8b0', 4, '#8a7a50')
        ctx.move_to(-60, -38)
        ctx.line_to(0, 6)
        ctx.line_to(60, -38)
        setc(ctx, '#8a7a50')
        ctx.set_line_width(3)
        ctx.stroke()
        ctx.restore()
    elif name == 'non':
        ell(ctx, rx, ry - 30, 70, 46)
        fs(ctx, '#f4ead2', 4, '#b8323a')
        ikat_band(ctx, rx - 60, ry - 40, 120, 14, ['#b8323a', '#f2c14e'])
        ell(ctx, rx, ry - 64, 46, 16)
        fs(ctx, '#d89a4a', 3)
    elif name == 'kosa':
        ctx.move_to(rx - 38, ry - 30)
        ctx.curve_to(rx - 34, ry + 8, rx + 34, ry + 8, rx + 38, ry - 30)
        ctx.close_path()
        fs(ctx, '#f6f6f6', 3.5)
        line(ctx, [(rx - 32, ry - 20), (rx + 32, ry - 20)], '#2a62b8', 5)
    elif name == 'ribbon':
        ctx.move_to(rx, ry - 10)
        ctx.curve_to(rx + 40, ry + 40, rx - 30, ry + 90, rx + 20, ry + 150)
        setc(ctx, '#ffffff')
        ctx.set_line_width(14)
        ctx.stroke()
        ell(ctx, rx, ry - 14, 22, 16)
        fs(ctx, '#ff9ac0', 3)
    else:
        _prev_prop(ctx, name, hands)


odam.chm.draw_prop = draw_prop


# ---------------------------------------------------------------- backgrounds
def hovli2(ctx, t, pal=None, mode='night', **kw):
    m = {'night': 'dawn', 'day': 'day', 'eve': 'eve'}[mode]
    odam.hovli(ctx, t, pal, mode=m, **kw)
    if mode == 'night':
        ell(ctx, 880, 200, 46, 46)
        fill(ctx, '#fff6c8')
        radial_glow(ctx, 880, 200, 200, '#fff6c8', 0.18)
        ctx.rectangle(0, 0, W, H)
        fill(ctx, '#050818', 0.25)


def room_buvi(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, FLOOR, '#4a3a4a', '#352a38')
    # window to the night yard
    ctx.save()
    rrect(ctx, 120, 320, 360, 460, 12)
    ctx.clip()
    vgrad(ctx, 120, 320, 360, 460, '#0e1430', '#24305a')
    ell(ctx, 400, 400, 24, 24)
    fill(ctx, '#fff6c8')
    ctx.restore()
    rrect(ctx, 120, 320, 360, 460, 12)
    setc(ctx, '#5a4030')
    ctx.set_line_width(12)
    ctx.stroke()
    line(ctx, [(300, 320), (300, 780)], '#5a4030', 8)
    # niche with folded blankets (taxmon)
    rrect(ctx, 620, 300, 380, 520, 16)
    fs(ctx, '#3a2c36', 5, '#2a1e26')
    for k, col in enumerate(['#b8323a', '#f2c14e', '#2f6a8a', '#8a4a9a', '#3f8a5a']):
        rrect(ctx, 650, 740 - k * 62, 320, 56, 14)
        fs(ctx, col, 3, '#00000044'[:7])
    radial_glow(ctx, 760, 260, 520, '#ffcf80', 0.32)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#6a3a3a', '#3a2020')


def joynamoz(ctx, cx, base_y, cy=None, **kw):
    ctx.save()
    ctx.translate(cx, cy or base_y)
    ctx.scale(0.8, 0.22)
    rrect(ctx, -260, -330, 520, 660, 16)
    fs(ctx, '#2f6a5a', 6, '#c8a050')
    ctx.move_to(-170, 260)
    ctx.line_to(-170, -150)
    ctx.curve_to(-170, -300, 170, -300, 170, -150)
    ctx.line_to(170, 260)
    ctx.close_path()
    fs(ctx, '#3f8a72', 4, '#e0c070')
    ctx.restore()


def botqoq(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, H, '#1a2418', '#3a3a22')
    radial_glow(ctx, 540, 500, 700, '#8a9a5a', 0.18)
    rnd = random.Random(3)
    for k in range(5):
        x = 80 + k * 230 + rnd.uniform(-30, 30)
        line(ctx, [(x, 1180), (x + 10, 700), (x - 40, 560)], '#141a10', 14)
        line(ctx, [(x + 6, 860), (x + 90, 760)], '#141a10', 9)
    for k in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 1000)
        ell(ctx, x, y, 2, 2)
        fill(ctx, '#c8e080', 0.15 + 0.15 * math.sin(t * 2 + k))


def mud(ctx, cx, base_y, _tl=0.0, top=1350, **kw):
    ctx.move_to(0, top)
    for k in range(13):
        x = k * 90
        ctx.line_to(x, top + math.sin(k * 1.7 + _tl * 1.5) * 10)
    ctx.line_to(W, top)
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    fs(ctx, '#3a2e1a', 6, '#241c10')
    vgrad(ctx, 0, top + 40, W, H - top, '#3a2e1a', '#1a140a')
    rnd = random.Random(5)
    for k in range(9):
        x = rnd.uniform(60, 1020)
        ph = (_tl * 0.7 + rnd.uniform(0, 1)) % 1
        ell(ctx, x, top + 40 + rnd.uniform(0, 300), 10 + ph * 22, 6 + ph * 12)
        setc(ctx, '#6a5a3a', 1 - ph)
        ctx.set_line_width(3)
        ctx.stroke()


def rope(ctx, cx, base_y, **kw):
    line(ctx, [(cx - 300, -40), (cx - 80, 700), (cx + 40, base_y)], '#c8a070', 14)
    ctx.save()
    ctx.translate(cx - 135, 520)
    ctx.rotate(1.28)
    rrect(ctx, -150, -34, 300, 68, 12)
    fs(ctx, '#fff8e6', 4, '#e0a030')
    text(ctx, "YANGI QARZ", 0, 14, 38, '#2a1a00')
    ctx.restore()


def choyxona(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, FLOOR, '#9fd6f5', '#f2f8ff')
    # big plane tree (chinor)
    ell(ctx, 300, 300, 420, 300)
    fs(ctx, '#4f9a4a', 5, '#2f5a28')
    ell(ctx, 820, 260, 360, 240)
    fs(ctx, '#5aa04a', 5, '#2f5a28')
    rrect(ctx, 250, 420, 110, 600, 30)
    fs(ctx, '#7a5030', 5)
    # back wall with blue tiles
    ctx.rectangle(0, 820, W, FLOOR - 820)
    fs(ctx, '#e8dcc0', 4)
    ikat_band(ctx, 0, 820, W, 30, ['#2f6f80', '#c8a050'])
    for x in range(40, W, 160):
        rrect(ctx, x, 900, 110, 150, 10)
        fs(ctx, '#3f8aa0', 3, '#2f6f80')
    # string of lights
    for k in range(13):
        x = k * 90
        y = 600 + math.sin(k / 12 * math.pi) * 60
        ell(ctx, x, y, 10, 12)
        fill(ctx, ['#ffd25a', '#ff7a6a', '#7ad8ff'][k % 3])
    line(ctx, [(k * 90, 600 + math.sin(k / 12 * math.pi) * 60 - 10) for k in range(13)], '#3a3a3a', 3)
    # samovar
    rrect(ctx, 880, 1050, 120, 180, 30)
    fs(ctx, '#c8a050', 4, '#8a6a2a')
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#c9b18a', '#9a8260')


def tapchan(ctx, cx, base_y, w=900, **kw):
    top = base_y - 40
    rrect(ctx, cx - w / 2, top, w, 60, 10)
    fs(ctx, '#b8323a', 5, '#6a1a22')
    ikat_band(ctx, cx - w / 2 + 10, top + 18, w - 20, 16, ['#f2c14e', '#2f6a8a'])
    ctx.rectangle(cx - w / 2, top + 60, w, 190)
    fs(ctx, '#7a4a2a', 5)
    for k in range(int(w // 120)):
        line(ctx, [(cx - w / 2 + 60 + k * 120, top + 70), (cx - w / 2 + 60 + k * 120, top + 240)], '#5a3418', 6)
    if kw.get('tea'):
        tx = cx + kw.get('tea_x', 0)
        ell(ctx, tx, top - 30, 34, 30)
        fs(ctx, '#ffffff', 3.5)
        line(ctx, [(tx + 10, top - 40), (tx + 56, top - 62)], '#ffffff', 10)
        ikat_band(ctx, tx - 30, top - 36, 60, 10, ['#2a62b8'])
        for d in (-90, 90):
            ell(ctx, tx + d, top - 10, 24, 11)
            fs(ctx, '#f6f6f6', 3)


def ayvon2(ctx, t, pal=None, mode='eve', **kw):
    sky = {'eve': ('#2a2350', '#c0707a'), 'day': ('#9fd6f5', '#f2f8ff')}[mode]
    vgrad(ctx, 0, 0, W, FLOOR, *sky)
    for x, r in ((150, 170), (900, 200), (560, 140)):
        ell(ctx, x, 560, r, r * 0.8)
        fs(ctx, '#3f6a3a' if mode == 'eve' else '#5aa04a', 5, '#2f4a28')
        rrect(ctx, x - 18, 600, 36, 300, 8)
        fs(ctx, '#5a3a20', 4)
    ctx.rectangle(0, 880, W, FLOOR - 880)
    fs(ctx, '#b8a080' if mode == 'eve' else '#d9c3a0', 4)
    ctx.rectangle(0, 0, W, 170)
    fs(ctx, '#7a4a2a', 6)
    ikat_band(ctx, 0, 140, W, 30, ['#c8a050', '#6a3a1a'])
    for x in (60, 1020):
        rrect(ctx, x - 34, 160, 68, FLOOR - 160, 8)
        fs(ctx, '#a0703c', 5)
        for k in range(5):
            ell(ctx, x, 300 + k * 200, 30, 14)
            fs(ctx, '#7a5030', 3)
    if mode == 'eve':
        line(ctx, [(540, 170), (540, 300)], '#333333', 4)
        ell(ctx, 540, 320, 30, 26)
        fill(ctx, '#fff2c0')
        radial_glow(ctx, 540, 360, 600, '#ffcf80', 0.35)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#b98a5a', '#7a5434')


def kitchen3(ctx, t, pal=None, mode='day', plan=False, **kw):
    p = {'wall': '#e2ece4', 'wall2': '#c8dbcf', 'floor': '#b9a58a', 'cabinet': '#efe8d8', 'top': '#8a6a4a'}
    bgm.kitchen(ctx, t, p)
    sky = {'day': ('#8fd0f5', '#e9f6ff'), 'dawn': ('#1a2448', '#4a5a8a'), 'eve': ('#2a2350', '#7a4a6a')}[mode]
    ctx.save()
    rrect(ctx, 400, 560, 280, 300, 10)
    ctx.clip()
    vgrad(ctx, 400, 560, 280, 300, *sky)
    ctx.restore()
    rrect(ctx, 400, 560, 280, 300, 10)
    setc(ctx, '#6d4c35')
    ctx.set_line_width(10)
    ctx.stroke()
    line(ctx, [(540, 560), (540, 860)], '#6d4c35', 8)
    if mode == 'day':
        radial_glow(ctx, 540, 700, 500, '#fff4d0', 0.35)
    if plan:
        # Madina's debt table from episode 1, taped to the wall
        ctx.save()
        ctx.translate(840, 430)
        ctx.rotate(0.03)
        ctx.rectangle(-150, -120, 300, 380)
        fs(ctx, '#fbfbf6', 4, '#9aa0aa')
        text(ctx, "QARZLAR", 0, -70, 34, '#1e2a5a')
        for k in range(6):
            line(ctx, [(-120, -30 + k * 48), (120, -30 + k * 48)], '#7d8aa6', 3)
        ell(ctx, 40, 90, 70, 22)
        setc(ctx, '#e0302a')
        ctx.set_line_width(4)
        ctx.stroke()
        for x in (-130, 130):
            ctx.rectangle(x - 22, -130, 44, 22)
            fill(ctx, '#f2e6a0', 0.85)
        ctx.restore()


def darvoza2(ctx, t, pal=None, mode='day', **kw):
    if mode != 'day':
        return odam.darvoza(ctx, t, pal, **kw)
    vgrad(ctx, 0, 0, W, FLOOR, '#8fd0f5', '#e9f6ff')
    ctx.rectangle(0, 360, W, FLOOR - 360)
    fs(ctx, '#c9a77e', 5)
    for y in range(400, FLOOR, 70):
        line(ctx, [(0, y), (W, y)], '#b8956a', 3)
    ctx.save()
    ctx.rectangle(360, 420, 520, FLOOR - 420)
    ctx.clip()
    vgrad(ctx, 360, 420, 520, FLOOR - 420, '#bfe4f8', '#e2d6c0')
    for k in range(3):
        rrect(ctx, 380 + k * 180, 760, 150, 380, 6)
        fs(ctx, '#e8d8b8', 3, '#b8a080')
    ctx.restore()
    rrect(ctx, 360, 420, 520, FLOOR - 420, 6)
    setc(ctx, '#6a4026')
    ctx.set_line_width(18)
    ctx.stroke()
    ctx.move_to(880, 420)
    ctx.line_to(1040, 380)
    ctx.line_to(1040, FLOOR + 40)
    ctx.line_to(880, FLOOR)
    ctx.close_path()
    fs(ctx, '#7a4a2a', 5)
    for k in range(4):
        y0 = 470 + k * 210
        line(ctx, [(890, y0), (1030, y0 - 36)], '#c8a050', 6)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#9a8a74', '#6a5c4c')


bgm.BACKGROUNDS.update({"hovli2": hovli2, "room_buvi": room_buvi, "botqoq": botqoq, "choyxona": choyxona,
                        "ayvon2": ayvon2, "kitchen3": kitchen3, "darvoza2": darvoza2})


# ---------------------------------------------------------------- props
def car(ctx, cx, base_y, ribbon=True, sign=False, scale=1.0, _tl=0.0, **kw):
    ctx.save()
    ctx.translate(cx, base_y)
    ctx.scale(scale, scale)
    # body
    ctx.move_to(-330, -60)
    ctx.line_to(-330, -170)
    ctx.curve_to(-320, -200, -280, -205, -250, -205)
    ctx.line_to(-170, -210)
    ctx.line_to(-100, -310)
    ctx.line_to(120, -310)
    ctx.line_to(200, -215)
    ctx.line_to(300, -205)
    ctx.curve_to(330, -200, 340, -180, 340, -150)
    ctx.line_to(340, -60)
    ctx.close_path()
    fs(ctx, '#f4f4f0', 6, '#7a7a80')
    # windows
    ctx.move_to(-150, -215)
    ctx.line_to(-90, -295)
    ctx.line_to(0, -295)
    ctx.line_to(0, -215)
    ctx.close_path()
    fs(ctx, '#9ac8e0', 4, '#7a7a80')
    ctx.move_to(20, -215)
    ctx.line_to(20, -295)
    ctx.line_to(110, -295)
    ctx.line_to(175, -215)
    ctx.close_path()
    fs(ctx, '#9ac8e0', 4, '#7a7a80')
    line(ctx, [(-320, -150), (330, -150)], '#c0c0c8', 4)
    rrect(ctx, 290, -175, 44, 24, 6)
    fill(ctx, '#ffe9a0')
    rrect(ctx, -326, -175, 30, 24, 6)
    fill(ctx, '#e0402a')
    for wx in (-210, 220):
        ell(ctx, wx, -60, 62, 62)
        fs(ctx, '#222226', 5, '#111111')
        ell(ctx, wx, -60, 28, 28)
        fill(ctx, '#b0b0b8')
    if ribbon:
        ctx.move_to(170, -212)
        ctx.curve_to(220, -190, 260, -195, 330, -160)
        setc(ctx, '#ffffff')
        ctx.set_line_width(16)
        ctx.stroke()
        ell(ctx, 240, -200, 30, 22)
        fs(ctx, '#ff9ac0', 3)
    if sign:
        ctx.save()
        ctx.translate(-50, -255)
        rrect(ctx, -70, -30, 140, 60, 6)
        fs(ctx, '#ffe14a', 3, '#2a2a2a')
        text(ctx, "SOTILADI", 0, 10, 26, '#c0201a')
        ctx.restore()
    ctx.restore()


def fallen_ribbon(ctx, cx, base_y, **kw):
    ctx.move_to(cx - 90, base_y - 10)
    ctx.curve_to(cx - 30, base_y - 40, cx + 20, base_y + 20, cx + 90, base_y - 15)
    setc(ctx, '#ffffff')
    ctx.set_line_width(14)
    ctx.stroke()
    ell(ctx, cx - 90, base_y - 10, 24, 16)
    fs(ctx, '#ff9ac0', 3)


def wallwin(ctx, cx, base_y, **kw):
    """night house wall in the foreground with one lit window hole (buvi seen through it)."""
    x, y, w, h = cx - 200, 560, 400, 420
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(0, 0, W, H)
    rrect(ctx, x, y, w, h, 10)
    setc(ctx, '#3a3040')
    ctx.fill()
    ctx.restore()
    ctx.rectangle(0, 0, W, 300)
    fill(ctx, '#0e1430')
    rrect(ctx, x, y, w, h, 10)
    setc(ctx, '#4a3020')
    ctx.set_line_width(16)
    ctx.stroke()
    radial_glow(ctx, cx, y + h / 2, 420, '#ffcf6a', 0.2)
    line(ctx, [(x - 20, y + h + 10), (x + w + 20, y + h + 10)], '#6a4a30', 18)


bgm.PROPS.update({"joynamoz": joynamoz, "mud": mud, "rope": rope, "tapchan": tapchan, "car": car,
                  "fallen_ribbon": fallen_ribbon, "wallwin": wallwin})


# ---------------------------------------------------------------- animated props (x/y keyframes, time)
def _interp(keys, tl):
    if tl <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if tl <= t1:
            k = ease((tl - t0) / max(1e-6, t1 - t0))
            return v0 + (v1 - v0) * k
    return keys[-1][1]


_orig_draw = scm.Episode.draw


def _draw(self, ctx, t, out=None):
    sh = self.shot_at(t)
    tl = t - sh['_t0']
    for p in sh.get('props', []):
        if 'xmove' in p:
            p['x'] = _interp(p['xmove'], tl)
        if p['type'] in ('mud',):
            p['_tl'] = tl
    return _orig_draw(self, ctx, t, out)


scm.Episode.draw = _draw


# ---------------------------------------------------------------- overlays
def ov_counter2(ctx, u, d, o):
    """counter with title; steps [[t, value, delta]] change the value (green delta)."""
    a = _alpha(u, d, 0.2) if not o.get('hold_end') else clamp(u / 0.2)
    y = o.get('y', 210)
    big = o.get('big', False)
    ctx.push_group()
    bw, bh = (980, 330) if big else (900, 220)
    bx = (W - bw) / 2
    rrect(ctx, bx, y, bw, bh, 26)
    fs(ctx, '#15161b', 6, '#4a4f5a')
    steps = o.get('steps', [])
    cur, last_t, last_delta = o['value'], None, None
    for st in steps:
        if u >= st[0]:
            cur, last_t, last_delta = st[1], st[0], st[2] if len(st) > 2 else None
    green = last_t is not None and u - last_t < 0.9
    rrect(ctx, bx + 30, y + 70, bw - 60, bh - 100, 14)
    fill(ctx, '#0a2a10' if green else '#2a0a0c')
    text(ctx, o.get('title', 'QARZ'), bx + 40, y + 52, 40 if len(o.get('title', 'QARZ')) < 14 else 34,
         '#c9ccd6', align='left')
    text(ctx, o.get('unit', "so'm"), bx + bw - 40, y + 52, 36, '#c9ccd6', align='right')
    size = 112 if big else 92
    roll = o.get('roll', 0)
    if u < roll:
        rnd = random.Random(int(u * 14))
        s = ' '.join(str(rnd.randint(0, 9)) for _ in range(3)) if cur.startswith('?') else \
            ''.join(str(rnd.randint(0, 9)) if ch.isdigit() else ch for ch in cur)
    else:
        s = cur
    col = '#3bff6a' if green else o.get('color', '#ff3b30')
    _mono(ctx, s, W / 2, y + 70 + (bh - 100) / 2 + size * 0.36, size, col)
    if last_delta and u - last_t < 1.6:
        k = ease_out((u - last_t) / 0.3)
        _mono(ctx, last_delta, W / 2, y + bh + 70 - 30 * k, 54, '#3bff6a')
    ex = o.get('extra')
    if ex and u >= o.get('extra_t', 0) and not last_t:
        k = ease_out((u - o.get('extra_t', 0)) / 0.3)
        _mono(ctx, ex, W / 2, y + bh + 70, 40 * (0.6 + 0.4 * k), '#ff5a4a')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def _phone_frame(ctx, x, y, w, h):
    rrect(ctx, x, y, w, h, 60)
    fs(ctx, '#15161b', 6, '#3a3e48')
    rrect(ctx, x + 24, y + 70, w - 48, h - 120, 30)
    fill(ctx, '#f4f5f8')
    rrect(ctx, x + w / 2 - 70, y + 26, 140, 22, 11)
    fill(ctx, '#2a2c34')


def _car_icon(ctx, cx, cy, s):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    car(ctx, 0, 150, ribbon=True)
    ctx.restore()


def ov_phone_ad(ctx, u, d, o):
    """Shahzoda's phone: photos of the car, then a generic listing card, then 'joylandi'."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.35)
    ctx.push_group()
    x, y, w, h = 200, 300 + (1 - k) * 200, 680, 1200
    _phone_frame(ctx, x, y, w, h)
    p1, p2 = o.get('p1', 1.4), o.get('p2', 2.6)
    if u < p1:
        # camera view
        rrect(ctx, x + 24, y + 70, w - 48, h - 120, 30)
        fill(ctx, '#20232a')
        _car_icon(ctx, W / 2, y + 520, 0.85)
        for tf in (0.35, 0.8, 1.2):
            if 0 <= u - tf < 0.12:
                rrect(ctx, x + 24, y + 70, w - 48, h - 120, 30)
                fill(ctx, '#ffffff', 0.8)
        ell(ctx, W / 2, y + h - 140, 50, 50)
        fs(ctx, '#ffffff', 6, '#aaaaaa')
    else:
        text(ctx, "Yangi e'lon", x + 60, y + 150, 40, '#15161b', align='left')
        rrect(ctx, x + 50, y + 190, w - 100, 360, 20)
        fill(ctx, '#dfe9f2')
        _car_icon(ctx, W / 2, y + 290, 0.7)
        text(ctx, "Oq sedan, yaxshi holatda", x + 60, y + 620, 36, '#15161b', align='left')
        text(ctx, "30 000 000 so'm", x + 60, y + 690, 52, '#1a7a3a', align='left')
        text(ctx, "Kelishiladi · Rasmlar: 3", x + 60, y + 750, 32, '#6a6e78', bold=False, align='left')
        done = u >= p2
        pr = 0 <= u - (p2 - 0.25) < 0.25
        rrect(ctx, x + 60, y + 840, w - 120, 110, 55)
        fill(ctx, '#2a9a4a' if done else ('#1a5a9a' if pr else '#2a7ad0'))
        text(ctx, "Joylandi ✓" if done else "E'lonni joylash", W / 2, y + 912, 44, '#ffffff')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_call(ctx, u, d, o):
    k = ease_out(u / 0.35) if u < d - 0.3 else ease_out((d - u) / 0.3)
    y = -280 + 340 * k
    shake = math.sin(u * 60) * 6 if (u % 0.9) < 0.5 else 0
    rrect(ctx, 50 + shake, y, 980, 250, 34)
    fs(ctx, '#1d1f26', 4, '#3a3e48')
    ell(ctx, 130 + shake, y + 125, 50, 50)
    fill(ctx, '#2a9a4a')
    text(ctx, "☎", 130 + shake, y + 142, 50, '#ffffff')
    text(ctx, "Kiruvchi qo'ng'iroq", 210 + shake, y + 100, 34, '#9aa0aa', bold=False, align='left')
    text(ctx, o.get('who', "+998 •• ••• •• •• · Toshkent"), 210 + shake, y + 165, 42, '#ffffff', align='left')


def ov_ledger(ctx, u, d, o):
    """Hasan tog'a's notebook: 20 000 000 struck out, 10 000 000 written next to it."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.35)
    x0, y0 = 110, o.get('y', 520)
    ctx.save()
    ctx.translate(W / 2, y0 + 330)
    ctx.rotate(-0.025)
    ctx.translate(-W / 2, -(y0 + 330))
    rrect(ctx, x0, y0, 860, 660, 14)
    fs(ctx, '#f6edd2', 5, '#b8a070')
    for k in range(9):
        line(ctx, [(x0 + 30, y0 + 110 + k * 62), (x0 + 830, y0 + 110 + k * 62)], '#a8b4c8', 2)
    line(ctx, [(x0 + 90, y0 + 20), (x0 + 90, y0 + 640)], '#e07a7a', 3)
    _hand(ctx, "Qarzlar", x0 + 120, y0 + 80, 46, '#3a2a1a')
    _hand(ctx, "Rustam (jiyanim)", x0 + 120, y0 + 225, 44, '#1e2a5a')
    _hand(ctx, "20 000 000", x0 + 520, y0 + 225, 48, '#1e2a5a')
    st = o.get('strike', 0.8)
    if u > st:
        k = clamp((u - st) / 0.45)
        line(ctx, [(x0 + 505, y0 + 210), (x0 + 505 + 270 * k, y0 + 200)], '#c0201a', 7)
    wt = o.get('write', 1.5)
    if u > wt:
        k = clamp((u - wt) / 0.5)
        ctx.save()
        ctx.rectangle(x0 + 500, y0 + 250, 330 * k, 90)
        ctx.clip()
        _hand(ctx, "10 000 000", x0 + 520, y0 + 315, 54, '#1a6a3a')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_ribbon(ctx, u, d, o):
    x0, y0, y1 = o['x'], o['y0'], o['y1']
    k = clamp(u / o.get('fall', 1.4))
    y = y0 + (y1 - y0) * ease(k)
    x = x0 + math.sin(u * 5) * 50 * (1 - k) + k * 60
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.sin(u * 4) * 0.6 * (1 - k) + k * 1.3)
    ctx.move_to(-80, 0)
    ctx.curve_to(-30, -40 + math.sin(u * 9) * 20, 30, 40, 80, 0)
    setc(ctx, '#ffffff')
    ctx.set_line_width(16)
    ctx.stroke()
    ell(ctx, -80, 0, 26, 18)
    fs(ctx, '#ff9ac0', 3)
    ctx.restore()


def ov_carmove(ctx, u, d, o):
    """the white car driving out of the yard (screen space; static camera)."""
    k = clamp((u - o.get('start', 0.3)) / o.get('dur', 2.0))
    x = lerp(o['x0'], o['x1'], k * k)
    car(ctx, x, o['y'], ribbon=u < o.get('ribbon_off', 0.6), scale=o.get('scale', 1.0))


def ov_coins(ctx, u, d, o):
    """'FOIZ' coins dropping onto the man in the swamp."""
    xs = o.get('xs', [420, 640, 520, 700, 380])
    for i, x in enumerate(xs):
        t0 = 0.2 + i * o.get('gap', 0.7)
        if u < t0:
            continue
        k = clamp((u - t0) / 0.5)
        y = -80 + (o.get('y', 900) + 80) * k * k
        al = 1 - clamp((u - t0 - 0.5) / 0.3)
        if al <= 0:
            continue
        ctx.push_group()
        ell(ctx, x, y, 58, 58)
        fs(ctx, '#e8b830', 5, '#9a7410')
        text(ctx, "%", x, y + 18, 56, '#7a5400')
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(al)


def ov_title2(ctx, u, d, o):
    a = _alpha(u, d, 0.35)
    ctx.push_group()
    rrect(ctx, 90, 150, 900, 250, 30)
    fill(ctx, '#000000', 0.55)
    text(ctx, 'ODAMLAR NIMA DEYDI', W / 2, 250, 72, '#ffffff', outline='#000000', ow=6)
    text(ctx, o.get('text', ''), W / 2, 340, 44, '#ffc94a')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_end2(ctx, u, d, o):
    a = clamp(u / 0.5)
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#0d0b10', 0.86)
    text(ctx, 'DAVOMI BOR', W / 2, 760, 104, '#ffffff')
    text(ctx, o.get('sub', ''), W / 2, 860, 44, '#ffc94a')
    y = 1060
    for s in o.get('lines', []):
        text(ctx, s, W / 2, y, 46, '#e8e8ee', bold=False)
        y += 66
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"counter2": ov_counter2, "phone_ad": ov_phone_ad, "call": ov_call, "ledger": ov_ledger,
                      "ribbon": ov_ribbon, "carmove": ov_carmove, "coins": ov_coins, "title2": ov_title2,
                      "end2": ov_end2})

odam.NAMES.update({'hasan': ("Hasan tog'a", '#e8e0c8'), 'sovchi1': ('Sovchi ayol', '#ff9ac0')})


_prev_init = scm.Episode.__init__


def _init2(self, ep, chars):
    _prev_init(self, ep, chars)
    for sh in self.shots:
        for o in sh.get('_ov', []):
            for key in ('p1', 'p2', 'strike', 'write', 'start', 'ribbon_off'):
                if isinstance(o.get(key), str):
                    o[key] = self.resolve(o[key]) - o['_t0']
            if o['type'] == 'counter2' and o.get('steps'):
                o['steps'] = [[self.resolve(s[0]) - o['_t0'] if isinstance(s[0], str) else s[0]] + list(s[1:])
                              for s in o['steps']]


scm.Episode.__init__ = _init2
