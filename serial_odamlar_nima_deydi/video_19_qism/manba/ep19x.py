"""Episode 19 additions on top of ep18x (same look): the courtyard being repaired (worn patches fade away),
string lights and flowers for the wedding, a storm sky with lightning."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10', '/home/claude/ep11',
          '/home/claude/ep12', '/home/claude/ep13', '/home/claude/ep14', '/home/claude/ep15', '/home/claude/ep16', '/home/claude/ep17', '/home/claude/ep18'):
    sys.path.insert(0, p)
import ep18x, odam
from odam import (cairo, bgm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out, vgrad, _alpha)


def _worn(ctx):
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


def _lights(ctx, t, k):
    cols = ['#ffd84a', '#ff7a8a', '#8ad8ff', '#a8f08a', '#ffb04a']
    for row, (y0, sag) in enumerate(((430, 70), (560, 50))):
        pts = []
        for i in range(25):
            x = -20 + i * 47
            y = y0 + sag * math.sin(math.pi * ((i % 12) / 12.0))
            pts.append((x, y))
        line(ctx, pts, '#2a2a2a', 3)
        for i, (x, y) in enumerate(pts):
            if i / len(pts) > k:
                continue
            tw = 0.75 + 0.25 * math.sin(t * 3 + i * 1.7 + row)
            ell(ctx, x, y + 14, 22, 22)
            fill(ctx, cols[(i + row) % 5], 0.18 * tw)
            ell(ctx, x, y + 14, 9, 12)
            fs(ctx, cols[(i + row) % 5], 2, '#3a3a3a')


def hovlitamir(ctx, t, pal=None, mode='day', fix_t0=None, fix_t1=None, worn=1.0, lights_t=None, storm=False, **kw):
    """the family courtyard: worn patches fade out between fix_t0 and fix_t1 (fresh paint);
    string lights switch on from lights_t; storm=True darkens the sky with heavy clouds."""
    bgm.BACKGROUNDS['hovli'](ctx, t, pal, mode=mode)
    if fix_t0 is not None:
        worn = 1.0 - clamp((t - fix_t0) / max(0.1, fix_t1 - fix_t0))
    if worn < 1.0:
        # fresh warm paint over the wall
        ctx.rectangle(0, 530, W, FLOOR - 530)
        setc(ctx, '#f0dcb4' if mode == 'day' else '#8a7060', (1 - worn) * 0.55)
        ctx.fill()
    if worn > 0.01:
        ctx.push_group()
        _worn(ctx)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(worn)
    if lights_t is not None and t > lights_t:
        _lights(ctx, t, clamp((t - lights_t) / 1.2))
    if storm:
        ctx.rectangle(0, 0, W, 530)
        setc(ctx, '#1a1c26', 0.55)
        ctx.fill()
        rs = random.Random(3)
        for k in range(9):
            x = (rs.uniform(-100, W) + t * 18) % (W + 300) - 150
            y = rs.uniform(40, 360)
            for j in range(4):
                ell(ctx, x + j * 70, y + (j % 2) * 20, 110, 60)
                fill(ctx, '#3a3e4c' if k % 2 else '#2c3040', 0.95)


def ov_chaqmoq(ctx, u, d, o):
    """lightning: a jagged white bolt and a sky flash at each time in 'at' (seconds into the overlay)."""
    for a in o.get('at', [0.2]):
        du = u - a
        if 0 <= du < 0.35:
            k = 1 - du / 0.35
            ctx.rectangle(0, 0, W, H)
            setc(ctx, '#e8eeff', 0.45 * k)
            ctx.fill()
            rs = random.Random(int(a * 10))
            x, y = o.get('x', 700), 0
            pts = [(x, y)]
            while y < 480:
                x += rs.uniform(-60, 60)
                y += rs.uniform(50, 90)
                pts.append((x, y))
            line(ctx, pts, '#ffffff', 10 * k + 2)


bgm.BACKGROUNDS.update({"hovlitamir": hovlitamir})
odam.OVERLAYS.update({"chaqmoq": ov_chaqmoq})
