"""Episode 21 additions on top of ep20x (same look): the cradle-wedding countdown badge."""
import sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10', '/home/claude/ep11',
          '/home/claude/ep12', '/home/claude/ep13', '/home/claude/ep14', '/home/claude/ep15', '/home/claude/ep16', '/home/claude/ep17',
          '/home/claude/ep18', '/home/claude/ep19', '/home/claude/ep20'):
    sys.path.insert(0, p)
import ep20x, odam
from odam import (rrect, fs, text, ease_out, clamp, _alpha)


def ov_beshik(ctx, u, d, o):
    """blue countdown badge: BESHIK TO'YIGACHA: N kun."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    ctx.save()
    ctx.translate(o.get('x', 540), o.get('y', 330))
    ctx.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
    rrect(ctx, -470, -62, 940, 124, 62)
    fs(ctx, '#3a7ad0', 5, '#1a3a7a')
    text(ctx, "BESHIK TO'YIGACHA: %s kun" % o.get('days', 270), 0, 18, 50, '#ffffff')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"beshik": ov_beshik})
