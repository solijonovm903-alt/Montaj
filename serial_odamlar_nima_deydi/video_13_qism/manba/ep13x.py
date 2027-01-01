"""Episode 13 additions on top of ep12x (same look): Gulnora's gift notebook (47 names, red marks),
Ziyod's warning letter."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10',
          '/home/claude/ep11', '/home/claude/ep12'):
    sys.path.insert(0, p)
import ep12x, odam
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  _hand, _alpha)

NAMES = ["Hasan tog'a", "Muqaddas opa", "Zuhra xola", "Karim aka", "Nodira", "Sobir aka", "Dilbar opa",
         "Anvar", "Malika", "To'lqin aka", "Gavhar", "Rahim aka", "Saida opa", "Olim", "Barno", "Jasur",
         "Komila", "Farhod aka", "Lola", "Ravshan", "Munira", "Shavkat aka", "Iroda", "Botir usta"]


def ov_sovgadaftar(ctx, u, d, o):
    """the gift notebook: two pages of names; a red 'qaytarish kerak!' mark pops next to each, count runs to 47."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    y0 = o.get('y', 110)
    ctx.save()
    ctx.translate(W / 2, y0 + 330)
    ctx.scale(0.85 + 0.15 * k, 0.85 + 0.15 * k)
    rrect(ctx, -470, -330, 940, 660, 14)
    fs(ctx, '#7a3a2a', 5, '#4a2018')
    for sx in (-1, 1):
        rrect(ctx, -450 if sx < 0 else 6, -310, 444, 620, 6)
        fs(ctx, '#fbf8ee', 2, '#c8c0a8')
    line(ctx, [(0, -310), (0, 310)], '#8a6a50', 4)
    _hand(ctx, "SOVG'ALAR", -430, -262, 40, '#7a3a2a')
    sp = o.get('speed', 0.11)
    for i, nm in enumerate(NAMES):
        col = i // 12
        row = i % 12
        x = -430 + col * 456
        y = -210 + row * 44
        _hand(ctx, "%d. %s" % (i + 1, nm), x, y, 26, '#2a3a6a')
        tt = 0.5 + i * sp
        if u > tt:
            kk = ease_out(clamp((u - tt) / 0.2))
            ctx.save()
            ctx.translate(x + 330, y - 8)
            ctx.scale(kk, kk)
            ctx.rotate(-0.08)
            _hand(ctx, "qaytarish!", -60, 8, 22, '#d02018')
            ctx.restore()
    n = min(47, int(clamp((u - 0.5) / (len(NAMES) * sp)) * 47))
    if u > 0.5:
        rrect(ctx, 250, 250, 200, 70, 12)
        fs(ctx, '#d02018', 3, '#8a1010')
        text(ctx, "%d ta" % max(1, n), 350, 298, 40, '#ffffff')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_ogoh(ctx, u, d, o):
    """Ziyod's own warning letter (not a court paper), read in the father's hands."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.4 * k)
    ctx.save()
    ctx.translate(W / 2, o.get('y', 480))
    ctx.rotate(-0.02)
    sc = o.get('sc', 0.8)
    ctx.scale(sc * (0.85 + 0.15 * k), sc * (0.85 + 0.15 * k))
    rrect(ctx, -430, -360, 860, 720, 8)
    fs(ctx, '#ffffff', 4, '#8a8e98')
    text(ctx, "OGOHLANTIRISH", 0, -270, 58, '#c0201a')
    line(ctx, [(-380, -225), (380, -225)], '#c0201a', 4)
    for i, s in enumerate(["Qarz va foizlar", "30 kun ichida to'lanmasa,", "uyingizga da'vo qilinadi."]):
        text(ctx, s, 0, -130 + i * 76, 48, '#15161b', bold=(i == 2))
    _hand(ctx, "— Z.", 200, 250, 56, '#2a2a2a')
    st = o.get('stamp', 1.4)
    if u > st:
        kk = clamp((u - st) / 0.15)
        ctx.save()
        ctx.translate(-220, 240)
        ctx.rotate(-0.25)
        ctx.scale(1.6 - 0.6 * kk, 1.6 - 0.6 * kk)
        rrect(ctx, -120, -44, 240, 88, 10)
        setc(ctx, '#c0201a', 0.85 * kk)
        ctx.set_line_width(6)
        ctx.stroke()
        text(ctx, "30 KUN", 0, 16, 46, '#c0201a')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"sovgadaftar": ov_sovgadaftar, "ogoh": ov_ogoh})
