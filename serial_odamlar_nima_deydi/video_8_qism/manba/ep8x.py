"""Episode 8 additions on top of ep7x (same look): the guest-room ceiling (cracked, falling plaster, repair, new),
dust, the osh lagan, the old wall shelf hiding a receipt, the building-supply shop, the cheap usta's phone,
repair-cost note, smeta sheet, the handwritten receipt."""
import math, random, sys
sys.path.insert(0, '/home/claude/ep6')
sys.path.insert(0, '/home/claude/ep7')
import ep7x, ep6x, ep2x, odam
from ep2x import _phone_frame
from ep7x import _note, _rows
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, lerp, clamp, ell, rrect, fs, line, fill, text, ease, ease_out,
                  vgrad, radial_glow, _mono, _hand, _alpha)

odam.NAMES['botir'] = ('Botir usta', '#bfe0ff')

# ---------------------------------------------------------------- hand props
_prev_prop = odam.chm.draw_prop


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    if name == 'gips':
        # a gypsum-board sheet carried flat overhead with both hands
        cx, cy = (lx + rx) / 2, min(ly, ry) - 30
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(-0.05)
        rrect(ctx, -260, -26, 520, 34, 4)
        fs(ctx, '#e8eaee', 4, '#8a8e98')
        line(ctx, [(-250, -6), (250, -6)], '#c0c4cc', 2)
        ctx.restore()
    elif name == 'qogoz':
        ctx.save()
        ctx.translate(rx, ry - 30)
        ctx.rotate(-0.15)
        rrect(ctx, -46, -60, 92, 110, 4)
        fs(ctx, '#f6f0dc', 3, '#9a8a60')
        for k in range(4):
            line(ctx, [(-32, -38 + k * 22), (30, -38 + k * 22)], '#3a4a8a', 2)
        ctx.restore()
    elif name == 'reyka':
        line(ctx, [(rx - 30, ry + 60), (rx + 40, ry - 240)], '#b0b6c0', 12)
        line(ctx, [(rx - 30, ry + 60), (rx + 40, ry - 240)], '#7a808a', 3)
    elif name == 'valik':
        line(ctx, [(rx, ry), (rx + 10, ry - 200)], '#6a4a2a', 8)
        rrect(ctx, rx - 40, ry - 236, 100, 40, 18)
        fs(ctx, '#ffffff', 3, '#9a9aa0')
    else:
        _prev_prop(ctx, name, hands)


odam.chm.draw_prop = draw_prop


# ---------------------------------------------------------------- props
def _chunk(ctx, x, y, s, rot):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    ctx.move_to(-90, -30)
    ctx.line_to(-20, -46)
    ctx.line_to(70, -34)
    ctx.line_to(96, 8)
    ctx.line_to(40, 36)
    ctx.line_to(-60, 30)
    ctx.close_path()
    fs(ctx, '#f0ece2', 4, '#8a847a')
    line(ctx, [(-40, -10), (0, 6), (30, -8)], '#b0aaa0', 3)
    ctx.restore()


def shift(ctx, cx, base_y, _tl=0.0, state='old', crack_t=None, fall_t=None, tx=540, ty=1500, **kw):
    """the guest-room ceiling across the top of the frame.
    state: old (cracked; with fall_t a chunk drops to tx,ty), repair (bare rails), new (smooth white)."""
    top, h = 0, 190
    if state == 'new':
        vgrad(ctx, 0, top, W, h, '#ffffff', '#eef0f4')
        line(ctx, [(0, h), (W, h)], '#c8b48a', 14)
        radial_glow(ctx, 540, 120, 300, '#ffffff', 0.5)
        ell(ctx, 540, h + 50, 70, 26)
        fs(ctx, '#fff4c8', 3, '#c8a050')
        line(ctx, [(540, h), (540, h + 26)], '#8a6a3a', 4)
        return
    if state == 'repair':
        ctx.rectangle(0, top, W, h)
        fill(ctx, '#7a6a5a')
        for x in range(30, W, 130):
            ctx.rectangle(x, top, 18, h)
            fill(ctx, '#c0c6d0')
        for y in (50, 130):
            ctx.rectangle(0, y, W, 14)
            fill(ctx, '#a8b0bc')
        # one fresh sheet already up on the left
        ctx.rectangle(0, top, 420, h)
        fs(ctx, '#e8eaee', 3, '#9a9ea8')
        line(ctx, [(0, h), (W, h)], '#c8b48a', 14)
        return
    vgrad(ctx, 0, top, W, h, '#e8e0cc', '#d8ccb0')
    line(ctx, [(0, h), (W, h)], '#c8b48a', 14)
    for x, y in ((120, 60), (300, 140), (820, 90), (980, 150)):
        ell(ctx, x, y, 40, 14)
        fill(ctx, '#c8b890', 0.6)
    ck = 1.0 if crack_t is None else clamp((_tl - crack_t) / 0.4)
    pts = [(tx - 160, 40), (tx - 90, 90), (tx - 20, 70), (tx + 50, 130), (tx + 130, 100), (tx + 200, 160)]
    n = max(2, int(len(pts) * ck))
    line(ctx, pts[:n], '#5a4a3a', 4)
    if ck > 0.5:
        line(ctx, [(tx - 90, 90), (tx - 110, 160)], '#5a4a3a', 3)
    if fall_t is None:
        return
    u = _tl - fall_t
    if u < 0:
        # trembling chunk
        if crack_t is not None and _tl > crack_t:
            j = math.sin(_tl * 60) * 3
            _chunk(ctx, tx + j, 110, 1.3, 0)
        else:
            _chunk(ctx, tx, 110, 1.3, 0)
        return
    # hole where the chunk was
    ctx.move_to(tx - 110, 70)
    ctx.line_to(tx + 100, 60)
    ctx.line_to(tx + 120, 150)
    ctx.line_to(tx - 90, 160)
    ctx.close_path()
    fs(ctx, '#6a5a4a', 3, '#4a3a2a')
    k = clamp(u / 0.45)
    if k < 1:
        y = 110 + (ty - 110) * k * k
        _chunk(ctx, tx, y, 1.3, k * 0.6)
        for i in range(8):
            ell(ctx, tx - 80 + i * 22, y - 60 - (i % 3) * 30 * k, 5, 5)
            fill(ctx, '#f4f0e6', 0.9)


def lagan(ctx, cx, base_y, _tl=0.0, white_t=None, **kw):
    """big lagan of osh on the dasturxon; turns white (plaster on top) at white_t."""
    ell(ctx, cx, base_y, 150, 40)
    fs(ctx, '#ffffff', 4, '#2a62b8')
    ell(ctx, cx, base_y - 4, 120, 28)
    fill(ctx, '#2a62b8', 0.25)
    ell(ctx, cx, base_y - 16, 108, 34)
    fill(ctx, '#e0a050')
    rs = random.Random(3)
    for _ in range(30):
        ell(ctx, cx + rs.uniform(-90, 90), base_y - 16 + rs.uniform(-20, 16), 5, 3)
        fill(ctx, rs.choice(['#f0c070', '#e07a2a', '#7a3a1a', '#f6e0a0']))
    w = 0 if white_t is None else clamp((_tl - white_t) / 0.15)
    if w > 0:
        ell(ctx, cx, base_y - 20, 112, 38)
        fill(ctx, '#f4f0e6', w)
        for i in range(5):
            _chunk(ctx, cx - 70 + i * 34, base_y - 34 - (i % 2) * 12, 0.35, i)


def javon(ctx, cx, base_y, _tl=0.0, slide_t=None, drop_t=None, pick_t=None, **kw):
    """old wooden wall shelf with dishes; slides right at slide_t; a folded paper falls from behind at drop_t."""
    sl = 0 if slide_t is None else ease(clamp((_tl - slide_t) / 0.7)) * 220
    x0, w, h = cx - 170 + sl, 340, 820
    top = base_y - h
    # the paper behind it (wedged at the back)
    if drop_t is not None and (pick_t is None or _tl < pick_t):
        k = clamp((_tl - drop_t) / 0.6)
        py = top + 360 + (base_y - 40 - top - 360) * k * k
        ctx.save()
        ctx.translate(cx - 120, py)
        ctx.rotate(0.3 + k * 1.4)
        rrect(ctx, -50, -36, 100, 72, 4)
        fs(ctx, '#f6f0dc', 3, '#9a8a60')
        line(ctx, [(-50, 0), (50, 0)], '#c8bc98', 2)
        ctx.restore()
    rrect(ctx, x0, top, w, h, 8)
    fs(ctx, '#8a5a34', 5, '#4a2a18')
    ctx.rectangle(x0 + 18, top + 18, w - 36, h - 36)
    fill(ctx, '#5a3a22')
    for k in range(1, 4):
        line(ctx, [(x0 + 18, top + k * 200), (x0 + w - 18, top + k * 200)], '#8a5a34', 10)
    rs = random.Random(8)
    for k in range(3):
        y = top + (k + 1) * 200 - 6
        for j in range(3):
            xx = x0 + 70 + j * 100
            if rs.random() < 0.5:
                ell(ctx, xx, y - 34, 38, 34)
                fs(ctx, '#ffffff', 3, '#2a62b8')
                ell(ctx, xx, y - 34, 18, 16)
                fill(ctx, '#2a62b8', 0.6)
            else:
                rrect(ctx, xx - 26, y - 70, 52, 70, 6)
                fs(ctx, rs.choice(['#c8a050', '#b8323a', '#3f7a4a']), 3, '#2a1a10')


def stremyanka(ctx, cx, base_y, **kw):
    for dx in (-70, 70):
        line(ctx, [(cx + dx * 0.4, base_y - 560), (cx + dx, base_y)], '#9aa0aa', 12)
    for k in range(1, 6):
        y = base_y - k * 95
        f = 1 - k * 95 / 560
        line(ctx, [(cx - 70 * f - 28 * (1 - f), y), (cx + 70 * f + 28 * (1 - f), y)], '#7a808a', 8)


def gips_stack(ctx, cx, base_y, n=8, **kw):
    for k in range(n):
        rrect(ctx, cx - 200 + (k % 2) * 6, base_y - 24 - k * 22, 400, 22, 3)
        fs(ctx, '#e8eaee', 3, '#8a8e98')


bgm.PROPS.update({"shift": shift, "lagan": lagan, "javon": javon, "stremyanka": stremyanka, "gips_stack": gips_stack})


# ---------------------------------------------------------------- background
def qurilish(ctx, t, pal=None, **kw):
    """building-supply shop, brandless: shelves of paint buckets, gypsum boards, rails, a counter."""
    vgrad(ctx, 0, 0, W, FLOOR, '#e6e2d6', '#cfc8b6')
    rrect(ctx, 240, 120, 600, 120, 16)
    fs(ctx, '#2a6a4a', 5, '#16402a')
    text(ctx, "QURILISH MOLLARI", W / 2, 200, 56, '#ffffff')
    rs = random.Random(5)
    for sx in (40, 560):
        ctx.rectangle(sx, 300, 480, 760)
        fs(ctx, '#8a6a4a', 5, '#4a3424')
        for k in range(4):
            y = 300 + (k + 1) * 190
            line(ctx, [(sx, y), (sx + 480, y)], '#5a4030', 12)
            for j in range(4):
                xx = sx + 70 + j * 112
                col = rs.choice(['#ffffff', '#e8e4d8', '#f2c14e', '#7ab0e0', '#e07a5a'])
                rrect(ctx, xx - 40, y - 110, 80, 104, 8)
                fs(ctx, col, 3, '#3a3a40')
                rrect(ctx, xx - 40, y - 76, 80, 34, 0)
                fill(ctx, '#3a3a40', 0.25)
                ctx.arc(xx, y - 110, 30, math.pi, 2 * math.pi)
                setc(ctx, '#3a3a40')
                ctx.set_line_width(3)
                ctx.stroke()
    # rails leaning on the wall
    for k in range(6):
        line(ctx, [(1000 + k * 8, 1290), (1020 + k * 10, 420)], '#b0b6c0', 9)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#a8a49a', '#8a867c')
    for x in range(0, W, 180):
        line(ctx, [(x, FLOOR), (x - 120, H)], '#7a766c', 3)


bgm.BACKGROUNDS.update({"qurilish": qurilish})


# ---------------------------------------------------------------- overlays
def ov_dust(ctx, u, d, o):
    """white plaster cloud bursting from the lagan, then settling into a haze."""
    x, y = o.get('x', 540), o.get('y', 1480)
    k = ease_out(clamp(u / 0.6))
    fade = 1 - clamp((u - 0.5) / 1.3)
    rs = random.Random(21)
    for i in range(26):
        ang = rs.uniform(0, 2 * math.pi)
        dist = rs.uniform(80, 620) * k
        r = rs.uniform(90, 200) * (0.4 + 0.8 * k)
        ell(ctx, x + math.cos(ang) * dist, y + math.sin(ang) * dist * 0.7 - 120 * k, r, r * 0.8)
        fill(ctx, '#f6f2ea', 0.55 * fade)
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#ffffff', 0.12 * clamp(u / 0.3) * (0.5 + 0.5 * fade) * (1 - clamp((u - d + 0.5) / 0.5)))
    for i in range(60):
        px = rs.uniform(0, W)
        py = (rs.uniform(0, H) + u * rs.uniform(40, 120)) % H
        ell(ctx, px, py, 3, 3)
        fill(ctx, '#ffffff', 0.8 * clamp(u / 0.4))


def ov_ustacall(ctx, u, d, o):
    """Rustam aka's phone: calling 'Usta Sobir' -> 'Abonent javob bermayapti'."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.35)
    ctx.push_group()
    x, y, w, h = o.get('x', 240), o.get('y', 160) + (1 - k) * 160, 600, 820
    _phone_frame(ctx, x, y, w, h)
    ell(ctx, x + w / 2, y + 250, 90, 90)
    fill(ctx, '#5a6a8a')
    ell(ctx, x + w / 2, y + 225, 34, 36)
    fill(ctx, '#d0d8e8')
    ell(ctx, x + w / 2, y + 300, 58, 34)
    fill(ctx, '#d0d8e8')
    text(ctx, "Usta Sobir", x + w / 2, y + 420, 50, '#15161b')
    fail = o.get('fail', 1.6)
    if u < fail:
        dots = '.' * (1 + int(u * 3) % 3)
        text(ctx, "Qo'ng'iroq" + dots, x + w / 2, y + 490, 36, '#9aa0aa', bold=False)
    else:
        kk = ease_out(clamp((u - fail) / 0.3))
        rrect(ctx, x + 40, y + 460, w - 80, 120, 16)
        fill(ctx, '#c0201a', kk)
        text(ctx, "Abonent", x + w / 2, y + 510, 36, '#ffffff')
        text(ctx, "javob bermayapti", x + w / 2, y + 558, 36, '#ffffff')
    ell(ctx, x + w / 2, y + h - 130, 54, 54)
    fill(ctx, '#e0302a')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_tamir(ctx, u, d, o):
    """repair cost note: 2 000 000 + 3 500 000 = 5 500 000!"""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    x0, y0 = 110, o.get('y', 140)
    _note(ctx, x0, y0, 860, 500, "Shift")
    t = o.get('times', [0.3, 1.4, 2.6])
    _rows(ctx, x0 + 120, y0 + 175, [("Birinchi ta'mir: 2 000 000", t[0], '#1e2a5a'),
                                    ("Qayta ta'mir: 3 500 000", t[1], '#1e2a5a')], u, step=100, size=46)
    if u > t[2] - 0.2:
        line(ctx, [(x0 + 120, y0 + 330), (x0 + 120 + 640 * clamp((u - t[2] + 0.2) / 0.3), y0 + 330)], '#1e2a5a', 4)
    if u > t[2]:
        kk = ease_out(clamp((u - t[2]) / 0.3))
        ctx.save()
        ctx.translate(x0 + 430, y0 + 410)
        ctx.rotate(-0.04)
        ctx.scale(0.6 + 0.4 * kk, 0.6 + 0.4 * kk)
        _hand(ctx, "Jami: 5 500 000!", 0, 0, 58, '#c0201a', align='center')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_smeta2(ctx, u, d, o):
    """Botir usta's written estimate, lines written one by one, total at the bottom."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    sc = o.get('scale', 0.8)
    ctx.translate(W / 2 * (1 - sc), o.get('y', 100))
    ctx.scale(sc, sc)
    x0, y0 = 110, 0
    _note(ctx, x0, y0, 860, 700, "Smeta · shift", rot=0.012)
    rows = ["Gipsokarton — 6 list", "Reyka (profil) — 20 dona", "Shpaklyovka", "Kraska", "Ish haqi"]
    t0, st = o.get('r0', 0.3), o.get('step', 0.55)
    _rows(ctx, x0 + 120, y0 + 170, [(r, t0 + i * st, '#1e2a5a') for i, r in enumerate(rows)], u, step=80, size=42)
    tt = t0 + len(rows) * st + 0.2
    if u > tt:
        line(ctx, [(x0 + 120, y0 + 580), (x0 + 120 + 640 * clamp((u - tt) / 0.3), y0 + 580)], '#1e2a5a', 4)
        _rows(ctx, x0 + 120, y0 + 650, [("Jami: 3 500 000", tt + 0.2, '#1a7a3a')], u, size=52)
    sk = clamp((u - tt - 1.0) / 0.2)
    if sk > 0:
        ctx.save()
        ctx.translate(x0 + 700, y0 + 600)
        ctx.rotate(-0.2)
        ctx.scale(1.4 - 0.4 * sk, 1.4 - 0.4 * sk)
        ell(ctx, 0, 0, 80, 54)
        setc(ctx, '#2a5ac0', sk)
        ctx.set_line_width(5)
        ctx.stroke()
        text(ctx, "B.U.", 0, 14, 40, '#2a5ac0')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_tilxat(ctx, u, d, o):
    """close-up of the handwritten receipt unfolding in Bekzod's hands."""
    a = _alpha(u, d, 0.3)
    k = ease_out(clamp(u / 0.5))
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.45 * k)
    cx, cy = W / 2, o.get('y', 760)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(-0.03)
    ctx.scale(1, 0.15 + 0.85 * k)
    pw, ph = 900, 760
    rrect(ctx, -pw / 2, -ph / 2, pw, ph, 6)
    fs(ctx, '#f6f0dc', 4, '#9a8a60')
    line(ctx, [(-pw / 2, 0), (pw / 2, 0)], '#d8ccaa', 3)
    line(ctx, [(0, -ph / 2), (0, ph / 2)], '#e0d6b8', 2)
    _hand(ctx, "TILXAT", 0, -ph / 2 + 90, 54, '#3a2a1a', align='center')
    ls = ["Men, Rustam, Ziyod akadan", "20 000 000 so'm", "qarz oldim.", "Shahzodaning to'yi uchun."]
    tt = o.get('times', [0.6, 1.4, 2.0, 2.6])
    for i, s in enumerate(ls):
        if u <= tt[i]:
            continue
        kk = clamp((u - tt[i]) / 0.6)
        yy = -ph / 2 + 210 + i * 110
        ctx.save()
        ctx.rectangle(-pw / 2 + 40, yy - 70, (pw - 80) * kk, 100)
        ctx.clip()
        _hand(ctx, s, 0, yy, 60 if i == 1 else 48, '#c0201a' if i == 1 else '#1e2a5a', align='center')
        ctx.restore()
    if u > tt[3] + 0.6:
        line(ctx, [(160, ph / 2 - 90), (220, ph / 2 - 120), (250, ph / 2 - 80), (320, ph / 2 - 110)], '#1e2a5a', 4)
        _hand(ctx, "R.", 360, ph / 2 - 80, 44, '#1e2a5a')
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


odam.OVERLAYS.update({"dust": ov_dust, "ustacall": ov_ustacall, "tamir": ov_tamir, "smeta2": ov_smeta2,
                      "tilxat": ov_tilxat})

_draw7 = scm.Episode.draw


def _draw(self, ctx, t, out=None):
    sh = self.shot_at(t)
    tl = t - sh['_t0']
    for p in sh.get('props', []):
        if p['type'] in ('shift', 'lagan', 'javon'):
            p['_tl'] = tl
    return _draw7(self, ctx, t, out)


scm.Episode.draw = _draw
