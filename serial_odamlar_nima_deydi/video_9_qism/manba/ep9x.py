"""Episode 9 additions on top of ep8x (same look): the mosque at night, father's note, father's own debt table."""
import math, random, sys
sys.path.insert(0, '/home/claude/ep6')
sys.path.insert(0, '/home/claude/ep7')
sys.path.insert(0, '/home/claude/ep8')
import ep8x, odam
from ep7x import _note, _rows
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, radial_glow, _hand, _alpha)


# ---------------------------------------------------------------- background
def masjid_tun(ctx, t, pal=None, **kw):
    """the mosque front at night: the day drawing under a night sky wash, warm lit windows and door lamp."""
    odam.masjid_tash(ctx, t, mode='dawn')
    ctx.rectangle(0, 0, W, FLOOR)
    fill(ctx, '#0a1030', 0.62)
    rs = random.Random(9)
    for _ in range(50):
        ell(ctx, rs.uniform(0, W), rs.uniform(0, 520), 2.2, 2.2)
        fill(ctx, '#ffffff', rs.uniform(0.4, 0.9))
    ell(ctx, 860, 260, 46, 46)
    fill(ctx, '#fff4c8', 0.9)
    ell(ctx, 880, 248, 42, 42)
    fill(ctx, '#2a3050')
    for x in (260, 760):
        radial_glow(ctx, x, 950, 160, '#ffd98a', 0.45)
    radial_glow(ctx, 540, 1000, 220, '#ffd98a', 0.35)
    ctx.rectangle(0, FLOOR, W, H - FLOOR)
    fill(ctx, '#0a1030', 0.5)


bgm.BACKGROUNDS.update({"masjid_tun": masjid_tun})


# ---------------------------------------------------------------- overlays
def ov_xat(ctx, u, d, o):
    """father's short note on the table."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.35 * k)
    ctx.save()
    ctx.translate(W / 2, o.get('y', 640))
    ctx.rotate(0.03)
    ctx.scale(0.8 + 0.2 * k, 0.8 + 0.2 * k)
    rrect(ctx, -400, -230, 800, 460, 6)
    fs(ctx, '#fbf6e6', 4, '#a89a70')
    _hand(ctx, "Bozordaman.", -330, -90, 62, '#2a2a2a')
    _hand(ctx, "Kechqurun gaplashamiz.", -330, 20, 62, '#2a2a2a')
    _hand(ctx, "Dadang", 120, 150, 54, '#2a2a2a')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_jadval(ctx, u, d, o):
    """father's own debt table, drawn like Bekzod's notebook page."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.35 * clamp(u / 0.4))
    x0, y0 = 110, o.get('y', 200)
    _note(ctx, x0, y0, 860, 700, "Qarzlarim")
    t = o.get('times', [0.3, 0.9, 1.6, 2.6])
    _rows(ctx, x0 + 120, y0 + 180, [("Oila qarzi: 69 000 000", t[0], '#2a2a2a'),
                                    ("Ziyod aka: 20 000 000", t[1], '#2a2a2a')], u, step=100, size=48)
    if u > t[2] - 0.2:
        line(ctx, [(x0 + 120, y0 + 330), (x0 + 120 + 640 * clamp((u - t[2] + 0.2) / 0.3), y0 + 330)], '#2a2a2a', 4)
    _rows(ctx, x0 + 120, y0 + 410, [("Jami: 89 000 000", t[2], '#c0201a')], u, size=56)
    _rows(ctx, x0 + 120, y0 + 560, [("Foizni qanday to'xtatamiz?", t[3], '#1e2a5a')], u, size=46)
    if u > t[3] + 0.8:
        kk = ease_out(clamp((u - t[3] - 0.8) / 0.3))
        ell(ctx, x0 + 440, y0 + 545, 380 * kk, 60 * kk)
        setc(ctx, '#1e2a5a', 0.8)
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"xat": ov_xat, "jadval": ov_jadval})

# raised hand (one arm straight up) as a named preset, so keyed arm lists can blend to it
from animkit import character as _chr
_chr.ARMS['raise'] = {"L": (8, 6), "R": (175, 5)}
