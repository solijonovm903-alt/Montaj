"""Episode 11 additions on top of ep10x (same look): the mahalla meeting hall with forty people,
the mahalla agreement card."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10'):
    sys.path.insert(0, p)
import ep10x, odam
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, radial_glow, _hand, _alpha)

SKIN = ['#e8b894', '#d9a27a', '#c98f66', '#f0c6a4']
CLOTH = ['#5a6a8a', '#7a5a4a', '#4a6a5a', '#8a4a5a', '#6a6a72', '#3a4a6a', '#9a7a4a', '#5a4a6a']


def _person(ctx, x, y, s, rs, t, hands=0.0):
    """a small seated audience member seen from the front (simple, same flat style)."""
    c = rs.choice(CLOTH)
    rrect(ctx, x - 30 * s, y, 60 * s, 70 * s, 18 * s)
    fs(ctx, c, 2.5 * s, '#2a2a30')
    if hands > 0:
        for sx in (-1, 1):
            line(ctx, [(x + sx * 26 * s, y + 14 * s), (x + sx * 34 * s, y - 40 * s * hands)], c, 12 * s)
            ell(ctx, x + sx * 34 * s, y - 44 * s * hands, 8 * s, 8 * s)
            fill(ctx, rs.choice(SKIN))
    ell(ctx, x, y - 22 * s, 24 * s, 26 * s)
    fs(ctx, rs.choice(SKIN), 2.5 * s, '#2a2a30')
    kind = rs.random()
    if kind < 0.45:  # do'ppi
        ctx.move_to(x - 24 * s, y - 34 * s)
        ctx.line_to(x - 20 * s, y - 52 * s)
        ctx.line_to(x + 20 * s, y - 52 * s)
        ctx.line_to(x + 24 * s, y - 34 * s)
        ctx.close_path()
        fs(ctx, '#1a1a1e', 2 * s, '#111')
    elif kind < 0.8:  # ro'mol
        ctx.arc(x, y - 24 * s, 29 * s, math.pi, 2 * math.pi)
        ctx.line_to(x + 30 * s, y + 6 * s)
        ctx.line_to(x - 30 * s, y + 6 * s)
        ctx.close_path()
        fs(ctx, rs.choice(['#c05a7a', '#5a8ac0', '#e0d0b0', '#7a5aa0', '#4a8a6a']), 2 * s, '#2a2a30')
        ell(ctx, x, y - 20 * s, 18 * s, 20 * s)
        fill(ctx, rs.choice(SKIN))
    else:  # bald / short hair
        ctx.arc(x, y - 28 * s, 24 * s, math.pi * 1.05, math.pi * 1.95)
        setc(ctx, rs.choice(['#2a2420', '#8a8478']))
        ctx.set_line_width(8 * s)
        ctx.stroke()
    blink = (math.sin(t * 0.9 + x * 0.13) > 0.985)
    for sx in (-8, 8):
        if blink:
            line(ctx, [(x + sx * s - 3 * s, y - 20 * s), (x + sx * s + 3 * s, y - 20 * s)], '#1a1a1e', 2 * s)
        else:
            ell(ctx, x + sx * s, y - 20 * s, 3 * s, 3.5 * s)
            fill(ctx, '#1a1a1e')


def yigin(ctx, t, pal=None, hands_t=None, stand=(), **kw):
    """mahalla idorasi hall: pale green walls, banner, windows, four rows of chairs with forty people."""
    vgrad(ctx, 0, 0, W, FLOOR, '#dfe8d8', '#c8d4c0')
    ctx.rectangle(0, FLOOR - 250, W, 250)
    fill(ctx, '#b0bca8')
    for wx in (40, 820):
        rrect(ctx, wx, 170, 220, 300, 8)
        fs(ctx, '#bfe4f8', 8, '#f4f4f0')
        line(ctx, [(wx + 110, 170), (wx + 110, 470)], '#f4f4f0', 6)
        line(ctx, [(wx, 320), (wx + 220, 320)], '#f4f4f0', 6)
    rrect(ctx, 300, 140, 480, 110, 10)
    fs(ctx, '#2a5a8a', 4, '#1a3a5a')
    text(ctx, "MAHALLA YIG'INI", 540, 212, 46, '#ffffff')
    ctx.rectangle(0, FLOOR, W, H - FLOOR)
    fill(ctx, '#9a7a5a')
    rs = random.Random(11)
    rows = [(560, 0.62, 12), (660, 0.7, 11), (770, 0.8, 10), (890, 0.9, 9)]
    hand_rows = 0.0 if hands_t is None else ease(clamp((t - hands_t) / 0.7))
    for ri, (y, s, n) in enumerate(rows):
        span = W + 60
        for j in range(n):
            x = -30 + (j + 0.5) * span / n + (ri % 2) * 20
            rr = random.Random(ri * 100 + j)
            if x > 250 and x < 830 and ri == 3:
                continue  # aisle in the front row for the actors
            ctx.rectangle(x - 34 * s, y + 60 * s, 68 * s, 80 * s)
            fill(ctx, '#6a4a32')
            up = hand_rows if rr.random() < 0.8 else 0.0
            _person(ctx, x, y, s, rr, t, up)
    # table for the oqsoqol (right side, low)
    return


def meeting_table(ctx, cx, base_y, **kw):
    rrect(ctx, cx - 190, base_y - 150, 380, 24, 4)
    fs(ctx, '#7a5a3a', 4, '#4a3020')
    ctx.rectangle(cx - 190, base_y - 126, 380, 126)
    fs(ctx, '#2a5a8a', 4, '#1a3a5a')
    line(ctx, [(cx - 190, base_y - 96), (cx + 190, base_y - 96)], '#e0c060', 4)
    ctx.rectangle(cx + 80, base_y - 190, 60, 40)
    fs(ctx, '#f4f4f0', 2, '#aaa')


bgm.BACKGROUNDS.update({"yigin": yigin})
bgm.PROPS.update({"mtable": meeting_table})
