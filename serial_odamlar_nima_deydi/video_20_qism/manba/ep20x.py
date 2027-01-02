"""Episode 20 additions on top of ep19x (same look): rain, a flooded courtyard, umbrellas, the 4-yard map badge."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10', '/home/claude/ep11',
          '/home/claude/ep12', '/home/claude/ep13', '/home/claude/ep14', '/home/claude/ep15', '/home/claude/ep16', '/home/claude/ep17',
          '/home/claude/ep18', '/home/claude/ep19'):
    sys.path.insert(0, p)
import ep19x, odam
from odam import (cairo, bgm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out, vgrad, _alpha)


def hovlisuv(ctx, t, pal=None, flood=1.0, **kw):
    """the repaired courtyard in a downpour: storm sky, dark, water over the floor with ripples."""
    ep19x.hovlitamir(ctx, t, pal, mode='dawn', worn=0.0, storm=True)
    if flood > 0:
        top = FLOOR + 40
        ctx.rectangle(0, top, W, H - top)
        setc(ctx, '#3a5a7a', 0.55 * flood)
        ctx.fill()
        rs = random.Random(11)
        for k in range(26):
            x, y = rs.uniform(0, W), rs.uniform(top + 20, H - 40)
            r = ((t * 60 + k * 37) % 80)
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(1, 0.3)
            ctx.arc(0, 0, r, 0, 2 * math.pi)
            ctx.restore()
            setc(ctx, '#c8dcf0', 0.5 * (1 - r / 80) * flood)
            ctx.set_line_width(3)
            ctx.stroke()


def ov_yomgir(ctx, u, d, o):
    """rain streaks over the whole frame (screen space)."""
    a = _alpha(u, d, 0.3) * o.get('k', 1.0)
    rs = random.Random(5)
    ctx.push_group()
    for k in range(int(o.get('n', 140))):
        x0, sp = rs.uniform(-200, W + 100), rs.uniform(1400, 2000)
        y = (rs.uniform(0, H) + u * sp) % (H + 200) - 100
        x = x0 + (y / H) * 120
        line(ctx, [(x, y), (x + 14, y + 70)], '#d8e6f8', 3)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(0.55 * a)


bgm.BACKGROUNDS.update({"hovlisuv": hovlisuv})
odam.OVERLAYS.update({"yomgir": ov_yomgir})
