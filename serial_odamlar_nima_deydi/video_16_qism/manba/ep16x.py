"""Episode 16 additions on top of ep15x (same look): the in-law's calculator, the wedding countdown badge,
the phone feed of other people's weddings."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10',
          '/home/claude/ep11', '/home/claude/ep12', '/home/claude/ep13', '/home/claude/ep14', '/home/claude/ep15'):
    sys.path.insert(0, p)
import ep15x, odam
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, _hand, _alpha)


def ov_kalk(ctx, u, d, o):
    """big calculator held out: digits type in one by one up to 140 000 000."""
    a = _alpha(u, d, 0.25)
    k = ease_out(clamp(u / 0.35))
    ctx.push_group()
    ctx.save()
    ctx.translate(o.get('x', 540), o.get('y', 480))
    sc = o.get('sc', 0.8) * (0.85 + 0.15 * k)
    ctx.scale(sc, sc)
    ctx.rotate(-0.04)
    rrect(ctx, -260, -330, 520, 660, 40)
    fs(ctx, '#2a2c34', 6, '#101116')
    rrect(ctx, -220, -290, 440, 150, 14)
    fs(ctx, '#b8d8a8', 4, '#5a7a4a')
    full = "140 000 000"
    st = o.get('tstart', 0.5)
    n = int(clamp((u - st) / 1.6) * len(full))
    s = full[:n] if u > st else "0"
    ctx.select_font_face("monospace", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(62)
    ext = ctx.text_extents(s)
    ctx.move_to(200 - ext.x_advance, -190)
    setc(ctx, '#1a2a1a')
    ctx.show_text(s)
    keys = ["7", "8", "9", "÷", "4", "5", "6", "×", "1", "2", "3", "−", "0", ".", "=", "+"]
    for i, kk in enumerate(keys):
        cx = -165 + (i % 4) * 110
        cy = -60 + (i // 4) * 95
        hit = (u > st and int((u - st) * 7) % 16 == i and u < st + 1.6)
        rrect(ctx, cx - 45, cy - 38, 90, 76, 14)
        fs(ctx, '#f0a040' if (i % 4 == 3) else ('#8a8e98' if hit else '#4a4e58'), 3, '#1a1b20')
        text(ctx, kk, cx, cy + 14, 38, '#ffffff')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_toykun(ctx, u, d, o):
    """pink countdown badge: TO'YGACHA: N kun."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    ctx.save()
    ctx.translate(o.get('x', 540), o.get('y', 860))
    ctx.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
    rrect(ctx, -270, -58, 540, 116, 58)
    fs(ctx, '#e0508a', 5, '#8a1a4a')
    text(ctx, "TO'YGACHA: %s kun" % o.get('days', 40), 0, 20, 56, '#ffffff')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def _wedding_pic(ctx, x, y, w, h, seed):
    rs = random.Random(seed)
    vgrad(ctx, x, y, w, h, rs.choice(['#f8d8e8', '#fde8c8', '#e0e8f8']), '#ffffff')
    for j in range(14):
        ell(ctx, x + rs.uniform(0, w), y + rs.uniform(0, h * 0.5), 6, 6)
        fill(ctx, rs.choice(['#f0c040', '#ffffff', '#f08ab0']), 0.9)
    # chandelier
    ell(ctx, x + w / 2, y + 40, 50, 18)
    fill(ctx, '#f0d070')
    # bride and groom silhouettes
    bx = x + w / 2
    ctx.move_to(bx - 60, y + h); ctx.line_to(bx - 20, y + h * 0.45); ctx.line_to(bx + 10, y + h)
    fs(ctx, '#ffffff', 2, '#c8c8d8')
    ell(ctx, bx - 20, y + h * 0.4, 18, 20)
    fill(ctx, '#e8b894')
    ctx.rectangle(bx + 20, y + h * 0.48, 40, h * 0.52)
    fill(ctx, '#23262e')
    ell(ctx, bx + 40, y + h * 0.42, 18, 20)
    fill(ctx, '#e8b894')


def ov_lenta(ctx, u, d, o):
    """phone showing a generic social feed of lavish weddings scrolling up (no brand)."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.4))
    ctx.push_group()
    ctx.save()
    ctx.translate(o.get('x', 760), o.get('y', 520))
    sc = o.get('sc', 0.66) * (0.85 + 0.15 * k)
    ctx.scale(sc, sc)
    rrect(ctx, -230, -400, 460, 800, 44)
    fs(ctx, '#15161b', 6, '#000000')
    ctx.save()
    rrect(ctx, -205, -360, 410, 720, 18)
    ctx.clip()
    vgrad(ctx, -205, -360, 410, 720, '#ffffff', '#f4f4f8')
    off = (u * 110) % 360
    for i in range(4):
        y = -350 + i * 360 - off
        _wedding_pic(ctx, -195, y, 390, 280, i % 3 + 7)
        text(ctx, "♥ %d ming" % (12 + i * 7), -120, y + 320, 28, '#e0306a')
    ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"kalk": ov_kalk, "toykun": ov_toykun, "lenta": ov_lenta})
