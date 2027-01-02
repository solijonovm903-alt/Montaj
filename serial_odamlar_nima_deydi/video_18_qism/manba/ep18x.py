"""Episode 18 additions on top of ep17x (same look): the fabric shop inside (rolls sell out over time),
the phone with saved wedding pictures being deleted, the 'YOPILDI' stamp, the worn courtyard."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10', '/home/claude/ep11',
          '/home/claude/ep12', '/home/claude/ep13', '/home/claude/ep14', '/home/claude/ep15', '/home/claude/ep16', '/home/claude/ep17'):
    sys.path.insert(0, p)
import ep17x, ep16x, odam
from odam import (cairo, bgm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out, vgrad, _alpha)

ROLL_COLS = ['#c0303a', '#2f7f8a', '#f2c14e', '#7a2a6a', '#3a6ab0', '#e07a30', '#5a8a3a', '#d8a0c0', '#8a5a3a', '#f4ead2']


def matodokon(ctx, t, pal=None, sold_t0=None, sold_t1=None, **kw):
    """inside Rustam's small fabric shop: wall shelves of fabric rolls; between sold_t0 and sold_t1 the rolls vanish."""
    vgrad(ctx, 0, 0, W, FLOOR, '#e8d4b0', '#d8c098')
    ctx.rectangle(0, FLOOR, W, H - FLOOR)
    fill(ctx, '#8a6a4a')
    for x in range(0, W, 120):
        line(ctx, [(x, FLOOR), (x - 60, H)], '#7a5a3a', 3)
    # sign
    rrect(ctx, 330, 90, 420, 100, 14)
    fs(ctx, '#f4ead2', 5, '#5a3a1a')
    text(ctx, "MATOLAR", 540, 158, 56, '#8a2a2a')
    frac = 0.0
    if sold_t0 is not None and t > sold_t0:
        frac = clamp((t - sold_t0) / max(0.1, sold_t1 - sold_t0))
    rs = random.Random(18)
    rolls = []
    for row in range(4):
        y = 260 + row * 250
        ctx.rectangle(40, y + 190, W - 80, 22)
        fs(ctx, '#7a5030', 3, '#4a2a10')
        for k in range(8):
            rolls.append((70 + k * 122, y, rs.random()))
    for (x, y, r) in rolls:
        if r < frac * 1.02:
            continue
        c = ROLL_COLS[int(r * 997) % len(ROLL_COLS)]
        rrect(ctx, x, y + 20, 104, 170, 14)
        fs(ctx, c, 4, '#3a2a1a')
        for j in range(3):
            line(ctx, [(x + 10, y + 60 + j * 45), (x + 94, y + 60 + j * 45)], '#00000030', 3)
        ell(ctx, x + 52, y + 24, 50, 12)
        fs(ctx, c, 3, '#3a2a1a')
    # counter
    ctx.rectangle(0, FLOOR - 120, W, 120)
    fs(ctx, '#9a6a40', 5, '#4a2a10')


def eskihovli(ctx, t, pal=None, **kw):
    """the family courtyard at dusk, worn: peeling plaster patches and a broken lamp."""
    bgm.BACKGROUNDS['hovli'](ctx, t, pal, mode='eve')
    rs = random.Random(7)
    for k in range(9):
        x, y = rs.uniform(40, W - 160), rs.uniform(700, FLOOR - 260)
        w, h = rs.uniform(60, 150), rs.uniform(30, 80)
        ctx.move_to(x, y)
        for j in range(7):
            a = j / 7 * 2 * math.pi
            ctx.line_to(x + w / 2 + math.cos(a) * w / 2 * rs.uniform(0.7, 1.1), y + h / 2 + math.sin(a) * h / 2 * rs.uniform(0.7, 1.1))
        ctx.close_path()
        fs(ctx, '#9a8a78', 2, '#6a5a48')
    for k in range(4):
        x, y = rs.uniform(80, W - 80), rs.uniform(720, FLOOR - 280)
        line(ctx, [(x, y), (x + 25, y + 40), (x + 10, y + 80), (x + 35, y + 120)], '#5a4a3a', 3)


def ov_saqlangan(ctx, u, d, o):
    """phone with a grid of saved wedding pictures; the counter drops from n0 to 0, tiles vanish."""
    a = _alpha(u, d, 0.3)
    n0 = o.get('n', 312)
    st, du = o.get('tstart', 0.8), o.get('dur', 5.0)
    f = clamp((u - st) / du)
    n = int(round(n0 * (1 - ease(f))))
    ctx.push_group()
    ctx.save()
    ctx.translate(o.get('x', 760), o.get('y', 520))
    ctx.scale(o.get('sc', 0.66), o.get('sc', 0.66))
    rrect(ctx, -230, -400, 460, 800, 44)
    fs(ctx, '#15161b', 6, '#000000')
    rrect(ctx, -205, -360, 410, 720, 18)
    fill(ctx, '#ffffff')
    text(ctx, "Saqlanganlar: %d" % n, 0, -310, 34, '#e0306a')
    tiles = int(round(12 * n / n0))
    for i in range(12):
        if i >= tiles:
            continue
        cx, cy = -195 + (i % 3) * 132, -280 + (i // 3) * 158
        ep16x._wedding_pic(ctx, cx, cy, 124, 148, i % 5 + 3)
    if f > 0 and n > 0:
        rrect(ctx, -90, 300, 180, 44, 22)
        fs(ctx, '#e03040', 0)
        text(ctx, "O'chirish", 0, 332, 26, '#ffffff')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_muhr(ctx, u, d, o):
    """red rubber stamp slammed on screen: text with a tick."""
    a = _alpha(u, d, 0.15)
    k = ease_out(clamp(u / 0.25))
    ctx.push_group()
    ctx.save()
    ctx.translate(o.get('x', 540), o.get('y', 520))
    ctx.rotate(-0.12)
    s = 1.6 - 0.6 * k
    ctx.scale(s, s)
    rrect(ctx, -300, -80, 600, 160, 20)
    setc(ctx, '#d02a2a', 1)
    ctx.set_line_width(12)
    ctx.stroke()
    text(ctx, o.get('text', "YOPILDI ✓"), 0, 30, 88, '#d02a2a')
    if o.get('sub'):
        text(ctx, o['sub'], 0, 130, 40, '#ffffff')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a * 0.95)


bgm.BACKGROUNDS.update({"matodokon": matodokon, "eskihovli": eskihovli})
odam.OVERLAYS.update({"saqlangan": ov_saqlangan, "muhr": ov_muhr})
