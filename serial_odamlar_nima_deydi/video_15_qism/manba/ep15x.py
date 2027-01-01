"""Episode 15 additions on top of ep14x (same look): the airport hall at dawn, the payment schedule card."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10',
          '/home/claude/ep11', '/home/claude/ep12', '/home/claude/ep13', '/home/claude/ep14'):
    sys.path.insert(0, p)
import ep14x, odam
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, _hand, _alpha)


def aeroport(ctx, t, pal=None, **kw):
    """airport departure hall at dawn: tall glass wall, a plane outside, departures board, queue posts."""
    vgrad(ctx, 0, 0, W, FLOOR, '#d8dde6', '#c4cad6')
    # glass wall with dawn sky
    ctx.save()
    ctx.rectangle(0, 120, W, 640)
    ctx.clip()
    vgrad(ctx, 0, 120, W, 640, '#4a5a9a', '#ffb88a')
    ell(ctx, 860, 700, 90, 90)
    fill(ctx, '#ffe0a0', 0.8)
    ctx.rectangle(0, 700, W, 60)
    fill(ctx, '#5a6070')
    # plane
    px = 180 + (t * 6) % 40
    ctx.save()
    ctx.translate(px, 640)
    rrect(ctx, 0, 0, 420, 56, 28)
    fs(ctx, '#f4f6fa', 3, '#8a90a0')
    ctx.move_to(170, 30); ctx.line_to(260, 30); ctx.line_to(200, 95); ctx.close_path()
    fs(ctx, '#e0e4ec', 3, '#8a90a0')
    ctx.move_to(360, 4); ctx.line_to(410, -60); ctx.line_to(420, 10); ctx.close_path()
    fs(ctx, '#2a5a9a', 3, '#1a3a6a')
    for k in range(9):
        ell(ctx, 60 + k * 30, 22, 6, 7)
        fill(ctx, '#3a4a6a')
    ctx.restore()
    ctx.restore()
    for x in range(0, W + 1, 216):
        line(ctx, [(x, 120), (x, 760)], '#8a90a0', 10)
    line(ctx, [(0, 120), (W, 120)], '#8a90a0', 12)
    line(ctx, [(0, 760), (W, 760)], '#8a90a0', 12)
    # departures board
    rrect(ctx, 40, 215, 560, 190, 10)
    fs(ctx, '#15161b', 5, '#000000')
    text(ctx, "JO'NAB KETISH", 320, 261, 30, '#f0c040')
    rows = [("06:40", "MOSKVA", "RO'YXAT"), ("07:15", "ISTANBUL", "KUTILMOQDA"), ("08:05", "SAMARQAND", "KUTILMOQDA")]
    for i, (tm, city, st) in enumerate(rows):
        y = 307 + i * 36
        col = '#ff6a4a' if i == 0 and int(t * 2) % 2 == 0 else '#e8e8e8'
        text(ctx, tm, 120, y, 26, '#e8e8e8')
        text(ctx, city, 310, y, 26, col)
        text(ctx, st, 500, y, 22, '#8ad08a')
    ctx.rectangle(0, FLOOR, W, H - FLOOR)
    fill(ctx, '#b8bcc4')
    for x in range(-40, W + 80, 160):
        line(ctx, [(x, FLOOR), (x - 120, H)], '#a8acb4', 2)
    # queue posts and belt
    for x in (60, 1020):
        ctx.rectangle(x - 6, FLOOR + 60, 12, 150)
        fill(ctx, '#8a90a0')
        ell(ctx, x, FLOOR + 60, 14, 8)
        fill(ctx, '#a0a6b4')
    line(ctx, [(60, FLOOR + 80), (1020, FLOOR + 80)], '#2a4a8a', 8)


def ov_jadval2(ctx, u, d, o):
    """the family's payment schedule: each lender met face to face, a tick pops in."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    x0, y0 = 90, o.get('y', 110)
    ctx.save()
    ctx.translate(W / 2, y0 + 320)
    ctx.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k)
    ctx.rotate(0.015)
    ctx.translate(-W / 2, -(y0 + 320))
    rrect(ctx, x0, y0, 900, 640, 14)
    fs(ctx, '#fbf8ee', 5, '#a09a88')
    _hand(ctx, "TO'LOV JADVALI", x0 + 40, y0 + 80, 50, '#3a2a1a')
    line(ctx, [(x0 + 30, y0 + 110), (x0 + 870, y0 + 110)], '#3a2a1a', 3)
    rows = [("Ziyod aka", "10 mln · oyiga 2 mln · 5 oy"), ("Hasan tog'a", "«shoshilma»"),
            ("Do'kon (nasiya)", "muddat uzaytirildi"), ("Bank", "grafik bo'yicha")]
    sp = o.get('speed', 0.8)
    for i, (who, what) in enumerate(rows):
        tt = 0.4 + i * sp
        if u < tt:
            continue
        y = y0 + 190 + i * 90
        kk = clamp((u - tt) / 0.35)
        ctx.save()
        ctx.rectangle(x0, y - 60, 100 + 820 * kk, 90)
        ctx.clip()
        _hand(ctx, who, x0 + 40, y, 40, '#1e2a5a')
        _hand(ctx, what, x0 + 380, y, 34, '#1e2a5a')
        ctx.restore()
        if u > tt + 0.35:
            kc = ease_out(clamp((u - tt - 0.35) / 0.2))
            ctx.save()
            ctx.translate(x0 + 840, y - 12)
            ctx.scale(kc, kc)
            line(ctx, [(-18, 0), (-4, 16), (22, -20)], '#1a8a3a', 8)
            ctx.restore()
    tt = 0.4 + len(rows) * sp + 0.2
    if u > tt:
        y = y0 + 580
        line(ctx, [(x0 + 30, y - 60), (x0 + 870, y - 60)], '#3a2a1a', 3)
        _hand(ctx, "JAMI: 59 000 000", x0 + 40, y, 48, '#c0201a')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


bgm.BACKGROUNDS.update({"aeroport": aeroport})
odam.OVERLAYS.update({"jadval2": ov_jadval2})
