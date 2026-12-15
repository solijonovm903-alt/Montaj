"""Episode 3 additions on top of ep2x (same look): steam, binoculars, sep list, smeta sheet, insta phone."""
import math, random, sys
sys.path.insert(0, '/home/claude/ep2')
import ep2x, odam
from ep2x import _phone_frame, _draw as _draw2
from odam import (cairo, bgm, scm, W, H, setc, lerp, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  _mono, _hand, _alpha)

# ---------------------------------------------------------------- hand props
_prev_prop = odam.chm.draw_prop


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    if name == 'durbin':
        cx, cy = (lx + rx) / 2, (ly + ry) / 2 - 20
        for dx in (-26, 26):
            rrect(ctx, cx + dx - 22, cy - 30, 44, 60, 10)
            fs(ctx, '#2a2c34', 3)
            ell(ctx, cx + dx, cy - 30, 20, 9)
            fs(ctx, '#7ab0e0', 2.5, '#15161b')
        ctx.rectangle(cx - 6, cy - 12, 12, 20)
        fill(ctx, '#15161b')
    elif name == 'list':
        ctx.save()
        ctx.translate(rx, ry - 30)
        ctx.rotate(-0.15)
        rrect(ctx, -46, -60, 92, 120, 6)
        fs(ctx, '#fbf6e6', 3.5, '#a89a70')
        for k in range(5):
            line(ctx, [(-32, -38 + k * 20), (30, -38 + k * 20)], '#5a6a96', 3)
        ctx.restore()
    else:
        _prev_prop(ctx, name, hands)


odam.chm.draw_prop = draw_prop


# ---------------------------------------------------------------- props
def steam(ctx, cx, base_y, _tl=0.0, sx=540, sy=1400, n=3, **kw):
    """rising tea steam (y is only for draw order; sx, sy are the cup)."""
    for i in range(n):
        x0 = sx + (i - (n - 1) / 2) * 34
        ph = _tl * 1.3 + i * 0.37
        pts = []
        for k in range(14):
            f = k / 13
            yy = sy - 10 - f * 150
            xx = x0 + math.sin(ph * 2.4 + f * 5.5) * 14 * (0.4 + f)
            pts.append((xx, yy))
        line(ctx, pts, '#ffffff', 7, 0.28)


bgm.PROPS.update({"steam": steam})


def _draw(self, ctx, t, out=None):
    sh = self.shot_at(t)
    tl = t - sh['_t0']
    for p in sh.get('props', []):
        if p['type'] == 'steam':
            p['_tl'] = tl
    return _draw2(self, ctx, t, out)


scm.Episode.draw = _draw

# ---------------------------------------------------------------- overlays
_counter2 = ep2x.ov_counter2


def ov_counter3(ctx, u, d, o):
    """counter2 that can tremble (red debt alarm)."""
    sh = o.get('shake', 0)
    ctx.save()
    if sh and u >= o.get('shake_t', 0):
        k = sh * (0.6 + 0.4 * math.sin(u * 3))
        ctx.translate(math.sin(u * 47) * k, math.cos(u * 39) * k * 0.6)
    _counter2(ctx, u, d, o)
    ctx.restore()


SEP = ["Ko'rpa — 12", "Yostiq — 12", "Gilam — 4", "Choyshab — 10", "Parda — 6", "Idish-tovoq — 3",
       "Dasturxon — 8", "Atlas — 20 m", "Sandiq — 2", "Ko'ylak — 15", "Tufli — 6", "Sochiq — 24",
       "Qozon — 3", "Choynak — 10", "Piyola — 60", "Gilamcha — 5", "Ko'rpacha — 12", "Oyna — 2"]


def ov_seplist(ctx, u, d, o):
    """Gulnora's 3-page dowry list unrolling down over the table to the floor."""
    a = _alpha(u, d, 0.2)
    x, y0, w = o.get('x', 540), o.get('y', 980), o.get('w', 430)
    L = 1500 * ease(clamp(u / o.get('dur', 1.3)))
    drop = o.get('drop')
    dy = 0
    if drop is not None and u > drop:
        dy = 1400 * ease(clamp((u - drop) / 0.9))
    ctx.push_group()
    ctx.save()
    ctx.translate(0, dy)
    ctx.rectangle(x - w / 2, y0, w, L)
    fs(ctx, '#fbf6e6', 4, '#a89a70')
    ctx.save()
    ctx.rectangle(x - w / 2, y0, w, L)
    ctx.clip()
    _hand(ctx, "SEP RO'YXATI", x, y0 + 60, 44, '#7a2a35', align='center')
    yy = y0 + 125
    for i, s in enumerate(SEP * 2):
        if i in (8, 17, 26):
            line(ctx, [(x - w / 2 + 10, yy - 30), (x + w / 2 - 10, yy - 30)], '#a89a70', 3)
            _hand(ctx, "%d-sahifa" % (i // 9 + 2), x + w / 2 - 30, yy - 40, 24, '#9a8a60', align='right')
            yy += 20
        _hand(ctx, s, x - w / 2 + 40, yy, 34, '#1e2a5a')
        yy += 62
    ctx.restore()
    # paper roll at the moving end
    ell(ctx, x, y0 + L, w / 2 + 6, 26)
    fs(ctx, '#efe6cc', 4, '#a89a70')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_smeta(ctx, u, d, o):
    """two-column wedding estimate on the wall: KERAK | ODAMLAR UCHUN; cards fly to a column."""
    a = _alpha(u, d, 0.3)
    x0, y0, w, h = 50, o.get('y', 110), 980, 640
    cxL, cxR = x0 + w * 0.25, x0 + w * 0.75
    ctx.push_group()
    rrect(ctx, x0, y0, w, h, 16)
    fs(ctx, '#fbf9f0', 5, '#9a9a9a')
    k0 = clamp(u / 0.5)
    _hand(ctx, "TO'Y SMETASI", W / 2, y0 + 58, 46, '#1e2a5a', align='center')
    line(ctx, [(W / 2, y0 + 85), (W / 2, y0 + 85 + (h - 100) * k0)], '#1e2a5a', 4)
    line(ctx, [(x0 + 30, y0 + 145), (x0 + 30 + (w - 60) * k0, y0 + 145)], '#1e2a5a', 4)
    if u > o.get('heads', 0.4):
        text(ctx, "KERAK", cxL, y0 + 128, 38, '#1a7a3a')
        text(ctx, "ODAMLAR UCHUN", cxR, y0 + 128, 38, '#c0201a')
    rowy = lambda i: y0 + 200 + i * 74
    pend_y = y0 + h - 115
    for it in o.get('items', []):
        t_show, label, moves, slotL, slotR = it
        if u < t_show:
            continue
        col = moves[0][1]
        for (ta, ca), (tb, cb) in zip(moves, moves[1:]):
            if u >= tb:
                col = cb
            elif u >= ta:
                col = ca + (cb - ca) * ease((u - ta) / max(1e-6, tb - ta))
                break
        side = 1 if col >= 0 else -1
        slot = slotR if side > 0 else slotL
        ty = rowy(slot) if slot is not None else pend_y
        ax = abs(col)
        x = W / 2 + (cxR - W / 2) * col if side > 0 else W / 2 + (W / 2 - cxL) * col
        y = pend_y + (ty - pend_y) * ax
        pop = ease_out(clamp((u - t_show) / 0.25))
        ctx.save()
        ctx.translate(x, y - 12)
        ctx.scale(0.6 + 0.4 * pop, 0.6 + 0.4 * pop)
        pending = ax < 0.98
        rrect(ctx, -222, -31, 444, 62, 12)
        fs(ctx, '#fff4c0' if pending else '#ffffff', 3,
           '#c9a030' if pending else ('#1a7a3a' if side < 0 else '#c0201a'))
        _hand(ctx, label, 0, 11, 30, '#1e2a5a', align='center')
        ctx.restore()
    q = o.get('question')
    tt = o.get('totals')
    if q is not None and u >= q and (tt is None or u < tt):
        text(ctx, "Hech kim ko'rmasa ham qilarmidik?", W / 2, y0 + h - 30, 36, '#7a5a10', bold=False)
    if tt is not None and u >= tt:
        k = ease_out(clamp((u - tt) / 0.35))
        line(ctx, [(x0 + 30, y0 + h - 95), (x0 + w - 30, y0 + h - 95)], '#1e2a5a', 3)
        _mono(ctx, "JAMI: 15 mln", cxL, y0 + h - 35, 44 * k, '#1a7a3a', glow=False)
        _mono(ctx, "JAMI: 60 mln", cxR, y0 + h - 35, 44 * k, '#c0201a', glow=False)
    rt = o.get('ratio')
    if rt is not None and u >= rt:
        k = ease_out(clamp((u - rt) / 0.3))
        ctx.save()
        ctx.translate(cxR + 170, y0 + h - 150)
        ctx.rotate(-0.25)
        ctx.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k)
        rrect(ctx, -85, -55, 170, 110, 18)
        ctx.set_line_width(8)
        setc(ctx, '#c0201a')
        ctx.stroke()
        text(ctx, "×4", 0, 26, 76, '#c0201a')
        ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_ghost(ctx, u, d, o):
    """faint flickering 'what if' debt number on a dark band."""
    a0 = _alpha(u, d, 0.25)
    yy = o.get('y', 640)
    ctx.push_group()
    rrect(ctx, 60, yy - 110, 960, 220, 24)
    fill(ctx, '#15161b', 0.92)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a0)
    a = a0 * (0.6 + 0.3 * math.sin(u * 23))
    j = math.sin(u * 31) * 3
    ctx.push_group()
    _mono(ctx, o.get('text', '155 000 000'), W / 2 + j, yy + 10, 100, '#ff6a60')
    text(ctx, o.get('sub', "agar shu to'y qarzga qilinsa"), W / 2, yy + 80, 36, '#ffb0a8', bold=False)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_line799(ctx, u, d, o):
    """close-up of the estimate: '800' struck out, '799' written above."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.35)
    x0, y0 = 90, o.get('y', 560)
    ctx.save()
    ctx.translate(W / 2, y0 + 250)
    ctx.rotate(0.02)
    ctx.translate(-W / 2, -(y0 + 250))
    rrect(ctx, x0, y0, 900, 500, 14)
    fs(ctx, '#fbf9f0', 5, '#9a9a9a')
    text(ctx, "ODAMLAR UCHUN", W / 2, y0 + 80, 40, '#c0201a')
    line(ctx, [(x0 + 30, y0 + 110), (x0 + 870, y0 + 110)], '#1e2a5a', 3)
    _hand(ctx, "800", x0 + 70, y0 + 300, 70, '#1e2a5a')
    _hand(ctx, "kishilik bazm · 32 mln", x0 + 245, y0 + 300, 50, '#1e2a5a')
    _hand(ctx, "Artist, karnay · 8 mln", x0 + 70, y0 + 420, 44, '#7d8aa6')
    st = o.get('strike', 0.5)
    if u > st:
        k = clamp((u - st) / 0.35)
        line(ctx, [(x0 + 60, y0 + 282), (x0 + 60 + 160 * k, y0 + 274)], '#1e2a5a', 8)
    wt = o.get('write', 1.0)
    if u > wt:
        k = clamp((u - wt) / 0.6)
        ctx.save()
        ctx.rectangle(x0 + 50, y0 + 140, 200 * k, 100)
        ctx.clip()
        _hand(ctx, "799", x0 + 70, y0 + 215, 74, '#c0201a')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_insta(ctx, u, d, o):
    """Shahzoda's phone: a dazzling 'dream wedding' video (generic app, no logo)."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.35)
    ctx.push_group()
    x, y, w, h = 200, 260 + (1 - k) * 200, 680, 1200
    _phone_frame(ctx, x, y, w, h)
    sx, sy, sw, sh = x + 24, y + 70, w - 48, h - 120
    ctx.save()
    rrect(ctx, sx, sy, sw, sh, 30)
    ctx.clip()
    g = cairo.LinearGradient(0, sy, 0, sy + sh)
    g.add_color_stop_rgb(0, 0.06, 0.03, 0.18)
    g.add_color_stop_rgb(1, 0.35, 0.08, 0.30)
    ctx.set_source(g)
    ctx.paint()
    rs = random.Random(4)
    for i in range(5):                                   # fireworks
        fx, fy = sx + rs.uniform(80, sw - 80), sy + rs.uniform(80, 420)
        ph = (u * 0.8 + i * 0.27) % 1.0
        col = ['#ffd24a', '#ff7ac0', '#7ae0ff', '#ffffff', '#9aff7a'][i]
        for j in range(12):
            an = j / 12 * 2 * math.pi
            r1, r2 = 20 + 110 * ph, 40 + 130 * ph
            line(ctx, [(fx + math.cos(an) * r1, fy + math.sin(an) * r1),
                       (fx + math.cos(an) * r2, fy + math.sin(an) * r2)], col, 5, 1 - ph)
    acx, acy = x + w / 2, sy + 900                       # flower arch
    for j in range(26):
        an = math.pi + j / 25 * math.pi
        ell(ctx, acx + math.cos(an) * 230, acy + math.sin(an) * 300, 30, 30)
        fill(ctx, ['#ffffff', '#ff9ac0', '#ffd0e0'][j % 3])
    for dx, col in ((-45, '#ffffff'), (45, '#2a2a3a')):  # couple silhouettes
        ell(ctx, acx + dx, acy - 210, 26, 28)
        fill(ctx, col)
        ctx.move_to(acx + dx - 40, acy)
        ctx.line_to(acx + dx - 20, acy - 180)
        ctx.line_to(acx + dx + 20, acy - 180)
        ctx.line_to(acx + dx + 40, acy)
        ctx.close_path()
        fill(ctx, col)
    dxp = sx + (u * 140) % (sw + 120) - 60                # drone
    line(ctx, [(dxp - 40, sy + 520), (dxp + 40, sy + 520)], '#d0d0d8', 6)
    for e in (-40, 40):
        ell(ctx, dxp + e, sy + 512, 22, 5)
        fill(ctx, '#ffffff', 0.7)
    for i in range(6):                                   # hearts
        ph = (u * 0.5 + i / 6) % 1.0
        hx, hy = sx + sw - 70 + math.sin(ph * 8 + i) * 18, sy + sh - 160 - ph * 520
        text(ctx, "♥", hx, hy, 48, '#ff4a7a')
    ctx.restore()
    text(ctx, "orzu_to'y", sx + 30, sy + sh - 90, 38, '#ffffff', align='left')
    text(ctx, "♥ 1.2M", sx + 30, sy + sh - 40, 32, '#ffd0e0', bold=False, align='left')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"counter3": ov_counter3, "seplist": ov_seplist, "smeta": ov_smeta, "ghost": ov_ghost,
                      "line799": ov_line799, "insta": ov_insta})

_prev_init = scm.Episode.__init__


def _init3(self, ep, chars):
    _prev_init(self, ep, chars)
    for sh in self.shots:
        for o in sh.get('_ov', []):
            for key in ('drop', 'question', 'totals', 'ratio', 'heads', 'shake_t'):
                if isinstance(o.get(key), str):
                    o[key] = self.resolve(o[key]) - o['_t0']
            if o['type'] == 'counter3' and o.get('steps'):
                o['steps'] = [[self.resolve(s[0]) - o['_t0'] if isinstance(s[0], str) else s[0]] + list(s[1:])
                              for s in o['steps']]
            if o['type'] == 'smeta':
                its = []
                for t_show, label, moves, sl, sr in o.get('items', []):
                    rv = lambda v: self.resolve(v) - o['_t0'] if isinstance(v, str) else v
                    its.append([rv(t_show), label, [[rv(a), c] for a, c in moves], sl, sr])
                o['items'] = its


scm.Episode.__init__ = _init3


# ---------------------------------------------------------------- Reels subtitles (short chunks, higher, bigger)
import re as _re
from odam import wrap as _wrap


def split_reels(s, maxlen=34):
    out = []
    for sent in _re.findall(r'[^.!?]+[.!?…]*\s*', s) or [s]:
        sent = sent.strip()
        if not sent:
            continue
        ws, cur = sent.split(' '), ''
        n = max(1, round(len(sent) / maxlen + 0.25))
        target = len(sent) / n
        for w_ in ws:
            if cur and len(cur) + len(w_) + 1 > max(target, 14) and len(cur) >= 0.6 * target:
                out.append(cur)
                cur = w_
            else:
                cur = (cur + ' ' + w_).strip()
        if cur:
            if out and len(cur) < 8 and len(out[-1]) + len(cur) < maxlen + 8:
                out[-1] += ' ' + cur
            else:
                out.append(cur)
    return out or [s]


odam.split_sub = split_reels
SUB_Y = 1235           # centre of the text block: above the Reels caption area, below faces


def _sub_reels(self, ctx, ln, t, ow=W, oh=H):
    size = 64
    bw = 860
    cx = 520           # a little left of centre: keeps clear of the Reels buttons on the right
    lines = _wrap(ctx, ln['text'], size, bw)
    lh = 76
    y0 = self.ep.get('subtitle_y', SUB_Y) - (len(lines) - 1) * lh / 2
    a = clamp(min(t - ln['start'], ln['end'] - t) / 0.08)
    pop = 0.9 + 0.1 * ease_out(clamp((t - ln['start']) / 0.12))
    spk = ln['speaker']
    name, col = odam.NAMES.get(spk, (None, '#ffffff'))
    ctx.push_group()
    ctx.save()
    ctx.translate(cx, y0)
    ctx.scale(pop, pop)
    ctx.translate(-cx, -y0)
    if name:
        text(ctx, name, cx, y0 - 70, 34, col, outline='#000000', ow=7)
    for i, s in enumerate(lines):
        text(ctx, s, cx, y0 + 22 + i * lh, size, '#fff1b8' if spk == 'narrator' else '#ffffff', outline='#000000', ow=10)
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


scm.Episode._subtitle = _sub_reels
