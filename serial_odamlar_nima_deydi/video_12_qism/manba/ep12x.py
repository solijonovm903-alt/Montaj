"""Episode 12 additions on top of ep11x (same look): the long iftor list (cut with scissors), scissors and a date
in hand, the iftor dasturxon with dates."""
import math, random, sys
for p in ('/home/claude/ep6', '/home/claude/ep7', '/home/claude/ep8', '/home/claude/ep9', '/home/claude/ep10',
          '/home/claude/ep11'):
    sys.path.insert(0, p)
import ep11x, odam
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, _hand, _alpha)

ITEMS = ["Palov", "Manti", "Salat 1", "Salat 2", "Salat 3", "Tort", "Meva", "Somsa", "Shashlik", "Sharbat",
         "Pishiriq", "Norin", "Chak-chak", "Konfet", "Xonim", "Lag'mon", "Qazi", "Holvaytar"]


def scroll(ctx, cx, base_y, _tl=0.0, top=1050, cut_t=None, cut_y=1250, floor_y=1660, **kw):
    """the long iftor list hanging from the hands down to the floor and curling on it; cut at cut_y at cut_t."""
    w = 150
    u = -1 if cut_t is None else _tl - cut_t
    def strip(y0, y1, dy, first):
        ctx.save()
        ctx.translate(0, dy)
        ctx.rectangle(cx - w / 2, y0, w, y1 - y0)
        fs(ctx, '#fbf8ee', 3, '#a09a88')
        k = first
        y = y0 + 34
        while y < y1 - 10:
            _hand(ctx, "%d. %s" % (k + 1, ITEMS[k % len(ITEMS)]), cx - w / 2 + 12, y, 24, '#3a4a8a')
            y += 38
            k += 1
        ctx.restore()
        return k
    if u < 0:
        k = strip(top, floor_y - 20, 0, 0)
        ell(ctx, cx + 60, floor_y - 10, 90, 22)
        fs(ctx, '#fbf8ee', 3, '#a09a88')
        ell(ctx, cx + 60, floor_y - 10, 50, 10)
        setc(ctx, '#a09a88')
        ctx.set_line_width(2)
        ctx.stroke()
    else:
        strip(top, cut_y, 0, 0)
        n0 = int((cut_y - top - 34) / 38) + 1
        dy = min(floor_y - 60 - cut_y, 0.5 * 2600 * u * u)
        land = dy >= floor_y - 60 - cut_y
        if not land:
            strip(cut_y, floor_y - 20, dy, n0)
        # the fallen part lies as a heap on the floor
        if land or u > 0.2:
            ell(ctx, cx + 40, floor_y - 12, 140, 26)
            fs(ctx, '#fbf8ee', 3, '#a09a88')
            for r in (100, 60):
                ell(ctx, cx + 40, floor_y - 12, r, r * 0.18)
                setc(ctx, '#a09a88')
                ctx.set_line_width(2)
                ctx.stroke()
        # cut edge zigzag
        for i in range(6):
            x = cx - w / 2 + i * w / 6
            line(ctx, [(x, cut_y), (x + w / 12, cut_y - 6), (x + w / 6, cut_y)], '#a09a88', 2)


def dasturxon(ctx, cx, base_y, **kw):
    """low iftor spread on the xontaxta: dates, non, choy, one lagan of osh."""
    rs = random.Random(12)
    for k in range(5):
        x = cx - 420 + k * 210
        ell(ctx, x, base_y - 44, 60, 16)
        fs(ctx, '#f4f0e6', 3, '#7a7a80')
        for j in range(5):
            ell(ctx, x - 30 + j * 14, base_y - 50 + (j % 2) * 4, 9, 6)
            fill(ctx, '#5a2a18')
    for x in (cx - 300, cx + 300):
        ell(ctx, x, base_y - 56, 44, 18)
        fs(ctx, '#d8a050', 3, '#8a5a20')
        ell(ctx, x, base_y - 60, 26, 8)
        fill(ctx, '#e8b868')


_prev_prop = odam.chm.draw_prop


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    if name == 'qaychi':
        ctx.save()
        ctx.translate(rx, ry)
        ctx.rotate(-0.6)
        for s in (-1, 1):
            ctx.save()
            ctx.rotate(s * 0.18)
            ctx.move_to(0, 0)
            ctx.line_to(70, s * 6)
            ctx.line_to(0, s * 10)
            ctx.close_path()
            fs(ctx, '#c8ccd4', 2.5, '#5a5e68')
            ctx.restore()
            ell(ctx, -18, s * 14, 13, 10)
            ctx.set_source_rgb(0.85, 0.2, 0.2)
            ctx.set_line_width(6)
            ctx.stroke()
        ctx.restore()
    elif name == 'xurmo':
        ell(ctx, rx, ry - 12, 11, 16)
        fs(ctx, '#5a2a18', 2, '#2a1008')
    elif name == 'royxat':
        # the top of the long list held in both hands (the scroll prop hangs below it)
        cx, cy = (lx + rx) / 2, (ly + ry) / 2
        rrect(ctx, cx - 80, cy - 20, 160, 40, 6)
        fs(ctx, '#fbf8ee', 3, '#a09a88')
    else:
        _prev_prop(ctx, name, hands)


odam.chm.draw_prop = draw_prop
bgm.PROPS.update({"scroll": scroll, "dasturxon": dasturxon})

_draw11 = scm.Episode.draw


def _draw(self, ctx, t, out=None):
    sh = self.shot_at(t)
    tl = t - sh['_t0']
    for p in sh.get('props', []):
        if p['type'] == 'scroll':
            p['_tl'] = tl
    return _draw11(self, ctx, t, out)


scm.Episode.draw = _draw
