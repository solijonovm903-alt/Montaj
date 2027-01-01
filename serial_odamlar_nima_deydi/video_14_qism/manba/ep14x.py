"""Episode 14 additions on top of ep13x (same look): the legal-aid office, the tape measure,
Madina's payment notebook, the calculation sheet and the one-way ticket on the phone."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10',
          '/home/claude/ep11', '/home/claude/ep12', '/home/claude/ep13'):
    sys.path.insert(0, p)
import ep13x, odam
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, _hand, _alpha)


def idora(ctx, t, pal=None, **kw):
    """yuridik maslahat idorasi: calm blue-grey walls, bookshelf, window, framed diploma, desk."""
    vgrad(ctx, 0, 0, W, FLOOR, '#dfe4ec', '#c8d0dc')
    ctx.rectangle(0, FLOOR - 200, W, 200)
    fill(ctx, '#b4bccb')
    rrect(ctx, 700, 180, 300, 380, 8)
    fs(ctx, '#bfe4f8', 10, '#f4f4f0')
    line(ctx, [(850, 180), (850, 560)], '#f4f4f0', 6)
    # diploma
    rrect(ctx, 420, 250, 200, 150, 4)
    fs(ctx, '#f8f4e6', 8, '#8a6a3a')
    for k in range(3):
        line(ctx, [(450, 300 + k * 28), (590, 300 + k * 28)], '#a09880', 3)
    ell(ctx, 520, 385, 14, 14)
    fill(ctx, '#c0201a')
    # bookshelf
    ctx.rectangle(60, 160, 300, 720)
    fs(ctx, '#7a5a3a', 5, '#4a3020')
    rs = random.Random(14)
    cols = ['#2a4a7a', '#7a2a2a', '#2a5a3a', '#5a4a2a', '#3a3a4a', '#8a6a2a']
    for sh in range(4):
        y = 200 + sh * 170
        line(ctx, [(70, y + 150), (350, y + 150)], '#4a3020', 8)
        x = 80
        while x < 330:
            w = rs.randint(18, 30)
            h = rs.randint(110, 140)
            ctx.rectangle(x, y + 150 - h, w, h)
            fs(ctx, rs.choice(cols), 2, '#1a1a1e')
            x += w + 3
    ctx.rectangle(0, FLOOR, W, H - FLOOR)
    fill(ctx, '#8a7a6a')
    # desk (behind the actors' legs, low)
    rrect(ctx, 520, FLOOR + 40, 520, 30, 4)
    fs(ctx, '#6a4a30', 4, '#3a2a1a')
    ctx.rectangle(540, FLOOR + 70, 480, 180)
    fs(ctx, '#7a5a3a', 4, '#3a2a1a')
    for k in range(3):
        rrect(ctx, 600 + k * 24, FLOOR + 10 - k * 8, 150, 30, 3)
        fs(ctx, '#f4f4f0', 2, '#a0a0a0')


_prev_prop = odam.chm.draw_prop


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    if name == 'ruletka':
        ctx.save()
        ctx.translate(rx, ry)
        rrect(ctx, -26, -26, 52, 52, 10)
        fs(ctx, '#f0c020', 3, '#6a5010')
        ell(ctx, 0, 0, 10, 10)
        fill(ctx, '#2a2a2a')
        ctx.restore()
        # tape running to the left hand
        line(ctx, [(rx - 20, ry + 10), (lx, ly + 4)], '#f8e070', 9)
        for k in range(1, 8):
            f = k / 8
            x = rx - 20 + (lx - rx + 20) * f
            y = ry + 10 + (ly + 4 - ry - 10) * f
            line(ctx, [(x, y - 4), (x, y + 4)], '#2a2a2a', 2)
    else:
        _prev_prop(ctx, name, hands)


odam.chm.draw_prop = draw_prop


def ov_tolovlar(ctx, u, d, o):
    """Madina's notebook: every payment to Ziyod aka, written with date."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    x0, y0 = 90, o.get('y', 110)
    ctx.save()
    ctx.translate(W / 2, y0 + 340)
    k = ease_out(clamp(u / 0.4))
    ctx.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k)
    ctx.rotate(-0.02)
    ctx.translate(-W / 2, -(y0 + 340))
    rrect(ctx, x0, y0, 900, 690, 14)
    fs(ctx, '#f6edd2', 5, '#b8a070')
    for j in range(9):
        line(ctx, [(x0 + 30, y0 + 120 + j * 62), (x0 + 870, y0 + 120 + j * 62)], '#a8b4c8', 2)
    line(ctx, [(x0 + 80, y0 + 20), (x0 + 80, y0 + 670)], '#e07a7a', 3)
    _hand(ctx, "Ziyod akaga to'lovlar", x0 + 110, y0 + 85, 46, '#3a2a1a')
    rows = [("to'ydan oldin", "10 000 000", "foiz", '#c0201a'),
            ("mashina puli", "30 000 000", "asl", '#1a6a3a'),
            ("3 oy x 2 000 000", "6 000 000", "foiz", '#c0201a'),
            ("zaklad qaytdi", "10 000 000", "asl", '#1a6a3a'),
            ("Hayit", "4 000 000", "asl", '#1a6a3a')]
    sp = o.get('speed', 0.5)
    for i, (w, s, kind, col) in enumerate(rows):
        tt = 0.4 + i * sp
        if u < tt:
            continue
        y = y0 + 170 + i * 62
        kk = clamp((u - tt) / 0.3)
        ctx.save()
        ctx.rectangle(x0, y - 60, 120 + 800 * kk, 80)
        ctx.clip()
        _hand(ctx, w, x0 + 110, y, 36, '#1e2a5a')
        _hand(ctx, s, x0 + 480, y, 38, '#1e2a5a')
        _hand(ctx, kind, x0 + 760, y, 36, col)
        ctx.restore()
    tt = 0.4 + len(rows) * sp + 0.2
    if u > tt:
        kk = ease_out(clamp((u - tt) / 0.3))
        y = y0 + 170 + 5 * 62 + 30
        line(ctx, [(x0 + 100, y - 45), (x0 + 860, y - 45)], '#3a2a1a', 3)
        ctx.save()
        ctx.translate(x0 + 450, y + 20)
        ctx.scale(kk, kk)
        rrect(ctx, -330, -46, 660, 80, 10)
        fs(ctx, '#fde8e4', 3, '#c0201a')
        text(ctx, "«foiz» deb: 16 000 000", 0, 10, 44, '#c0201a')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_chipta(ctx, u, d, o):
    """phone screen with a one-way ticket."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    ctx.save()
    ctx.translate(o.get('x', 540), o.get('y', 470))
    sc = o.get('sc', 0.8) * (0.85 + 0.15 * k)
    ctx.scale(sc, sc)
    rrect(ctx, -230, -380, 460, 760, 44)
    fs(ctx, '#15161b', 6, '#000000')
    rrect(ctx, -205, -340, 410, 680, 20)
    fill(ctx, '#f4f6fa')
    rrect(ctx, -205, -340, 410, 110, 20)
    fill(ctx, '#2a5a9a')
    text(ctx, "CHIPTA", 0, -270, 44, '#ffffff')
    text(ctx, "TOSHKENT", 0, -160, 52, '#15161b')
    text(ctx, "↓", 0, -90, 56, '#2a5a9a')
    text(ctx, "MOSKVA", 0, -10, 52, '#15161b')
    line(ctx, [(-170, 60), (170, 60)], '#c8ccd8', 3)
    text(ctx, "Yo'lovchi: Rustam", 0, 120, 30, '#4a4e58')
    rrect(ctx, -170, 170, 340, 90, 14)
    fs(ctx, '#fde8e4', 3, '#c0201a')
    text(ctx, "BIR TOMONGA", 0, 228, 40, '#c0201a')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


bgm.BACKGROUNDS.update({"idora": idora})
odam.OVERLAYS.update({"tolovlar": ov_tolovlar, "chipta": ov_chipta})
