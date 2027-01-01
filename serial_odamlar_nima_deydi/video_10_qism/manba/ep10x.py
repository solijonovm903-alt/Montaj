"""Episode 10 additions on top of ep9x (same look): buvi's 1974 wedding photo, the udum / isrof list,
a big qozon of osh, the mahalla meeting invitation."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9'):
    sys.path.insert(0, p)
import ep9x, odam
from ep7x import _note, _rows
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, radial_glow, _hand, _alpha)


# ---------------------------------------------------------------- props
def qozon(ctx, cx, base_y, **kw):
    """big cast-iron qozon of osh on a low fire."""
    for k in range(5):
        ctx.move_to(cx - 90 + k * 45, base_y)
        ctx.line_to(cx - 70 + k * 45, base_y - 60)
        ctx.line_to(cx - 50 + k * 45, base_y)
        fill(ctx, ['#ff8a2a', '#ffc94a'][k % 2])
    ctx.move_to(cx - 230, base_y - 190)
    ctx.curve_to(cx - 220, base_y - 40, cx + 220, base_y - 40, cx + 230, base_y - 190)
    ctx.close_path()
    fs(ctx, '#2a2a2e', 5, '#111114')
    ell(ctx, cx, base_y - 190, 232, 40)
    fs(ctx, '#3a3a40', 5, '#111114')
    ell(ctx, cx, base_y - 196, 205, 30)
    fill(ctx, '#e0a050')
    rs = random.Random(4)
    for _ in range(40):
        ell(ctx, cx + rs.uniform(-180, 180), base_y - 196 + rs.uniform(-20, 20), 6, 3)
        fill(ctx, rs.choice(['#f0c070', '#e07a2a', '#7a3a1a', '#f6e0a0']))


bgm.PROPS.update({"qozon": qozon})


# ---------------------------------------------------------------- overlays
def ov_albom(ctx, u, d, o):
    """old black-and-white wedding photo: forty people and one qozon, 1974."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.45))
    ctx.push_group()
    cx, y0 = W / 2, o.get('y', 120)
    ctx.save()
    ctx.translate(cx, y0 + 300)
    ctx.rotate(-0.03)
    ctx.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k)
    rrect(ctx, -440, -300, 880, 600, 8)
    fs(ctx, '#f4efe2', 4, '#8a806a')
    ctx.rectangle(-400, -260, 800, 480)
    fill(ctx, '#b8b0a0')
    vgrad(ctx, -400, -260, 800, 250, '#d8d2c4', '#c0b8a8')
    rs = random.Random(74)
    # forty people in four rows
    for row in range(4):
        n = 10
        for j in range(n):
            x = -360 + j * 80 + (row % 2) * 30 + rs.uniform(-8, 8)
            y = -150 + row * 70
            s = 0.8 + row * 0.08
            ctx.rectangle(x - 18 * s, y + 10 * s, 36 * s, 50 * s)
            fill(ctx, rs.choice(['#5a564e', '#6a665c', '#48443e', '#7a766a']))
            ell(ctx, x, y, 14 * s, 16 * s)
            fill(ctx, '#d8d0c0')
            if rs.random() < 0.5:
                ell(ctx, x, y - 10 * s, 15 * s, 8 * s)
                fill(ctx, rs.choice(['#2a2824', '#8a8478']))
    # one big qozon in front
    ctx.move_to(-130, 150)
    ctx.curve_to(-120, 230, 120, 230, 130, 150)
    ctx.close_path()
    fill(ctx, '#2a2824')
    ell(ctx, 0, 150, 132, 24)
    fill(ctx, '#4a4640')
    for i in range(3):
        ctx.move_to(-40 + i * 40, 120)
        ctx.curve_to(-60 + i * 40, 80, -20 + i * 40, 60, -40 + i * 40, 20)
        setc(ctx, '#ffffff', 0.5)
        ctx.set_line_width(5)
        ctx.stroke()
    # sepia wash + scratches
    ctx.rectangle(-400, -260, 800, 480)
    fill(ctx, '#a07a40', 0.18)
    for _ in range(6):
        x = rs.uniform(-390, 390)
        line(ctx, [(x, -250), (x + rs.uniform(-30, 30), 210)], '#ffffff', 1.5, 0.4)
    _hand(ctx, "1974", 300, 280, 44, '#5a4a3a', align='center')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_udum(ctx, u, d, o):
    """two columns, items written one by one: QOLADI (green) | ODAMLAR UCHUN (red)."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    x0, y0, w, h = 50, o.get('y', 110), 980, 560
    rrect(ctx, x0, y0, w, h, 24)
    fs(ctx, '#fbf9f0', 5, '#9a9a9a')
    cxL, cxR = x0 + w * 0.25, x0 + w * 0.75
    k0 = clamp(u / 0.5)
    line(ctx, [(W / 2, y0 + 30), (W / 2, y0 + 30 + (h - 60) * k0)], '#1e2a5a', 4)
    text(ctx, "QOLADI", cxL, y0 + 70, 46, '#1a7a3a')
    text(ctx, "ODAMLAR UCHUN", cxR, y0 + 70, 40, '#c0201a')
    line(ctx, [(x0 + 30, y0 + 100), (x0 + 30 + (w - 60) * k0, y0 + 100)], '#1e2a5a', 4)
    L = o.get('left', [])
    R = o.get('right', [])
    for i, (s, tt) in enumerate(L):
        if u > tt:
            kk = ease_out(clamp((u - tt) / 0.3))
            ctx.save()
            ctx.translate(cxL, y0 + 180 + i * 95)
            ctx.scale(0.6 + 0.4 * kk, 0.6 + 0.4 * kk)
            _hand(ctx, s, 0, 12, 46, '#1a7a3a', align='center')
            ctx.restore()
    for i, (s, tt) in enumerate(R):
        if u > tt:
            kk = ease_out(clamp((u - tt) / 0.3))
            ctx.save()
            ctx.translate(cxR, y0 + 180 + i * 95)
            ctx.scale(0.6 + 0.4 * kk, 0.6 + 0.4 * kk)
            _hand(ctx, s, 0, 12, 40 if len(s) > 16 else 46, '#c0201a', align='center')
            ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_taklif(ctx, u, d, o):
    """the mahalla meeting invitation; the agenda line is stamped red last."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.4 * k)
    ctx.save()
    ctx.translate(W / 2, o.get('y', 700))
    ctx.rotate(-0.02)
    sc = o.get('sc', 1.0)
    ctx.scale(sc * (0.8 + 0.2 * k), sc * (0.8 + 0.2 * k))
    rrect(ctx, -430, -400, 860, 800, 10)
    fs(ctx, '#ffffff', 4, '#8a8e98')
    rrect(ctx, -430, -400, 860, 110, 10)
    fill(ctx, '#2a5a8a')
    text(ctx, "TAKLIFNOMA", 0, -328, 52, '#ffffff')
    text(ctx, "Mahalla yig'ini", 0, -210, 48, '#15161b')
    text(ctx, "Shanba, soat 10:00", 0, -140, 40, '#3a3e48', bold=False)
    line(ctx, [(-380, -90), (380, -90)], '#c0c4cc', 2)
    text(ctx, "Kun tartibi:", 0, -20, 40, '#3a3e48', bold=False)
    st = o.get('agenda', 1.0)
    if u > st:
        kk = ease_out(clamp((u - st) / 0.3))
        ctx.save()
        ctx.scale(0.8 + 0.2 * kk, 0.8 + 0.2 * kk)
        for i, s in enumerate(["Rustamovlar oilasining", "qarzlari haqida", "(Muqaddas opa arizasi asosida)"]):
            text(ctx, s, 0, 70 + i * 66, 46 if i < 2 else 36, '#c0201a')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"albom": ov_albom, "udum": ov_udum, "taklif": ov_taklif})
