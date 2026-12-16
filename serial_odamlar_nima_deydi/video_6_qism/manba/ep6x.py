"""Episode 6 additions on top of ep5x (same look): bazaar with a pawn shop, Instagram-style car post,
three-rules card, gratitude page, gold jewellery, car keys."""
import math, random, sys
sys.path.insert(0, '/home/claude/ep5')
import ep5x, ep2x, odam
from ep2x import _phone_frame, car
from odam import (cairo, bgm, scm, W, H, FLOOR, setc, lerp, clamp, ell, rrect, fs, line, fill, text, wrap, ease,
                  ease_out, vgrad, radial_glow, window, ikat_band, _mono, _hand, _alpha)

# ---------------------------------------------------------------- hand props
_prev_prop = odam.chm.draw_prop


def _gold(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.arc(0, 0, 26, 0, 2 * math.pi)
    setc(ctx, '#f2c230')
    ctx.set_line_width(9)
    ctx.stroke()
    ctx.arc(0, 0, 26, -2.2, -1.2)
    setc(ctx, '#fff2a0')
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.restore()


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    if name == 'tilla':
        _gold(ctx, rx + 4, ry - 22)
        _gold(ctx, rx + 30, ry - 8, 0.55)
    elif name == 'kalit':
        line(ctx, [(rx, ry - 10), (rx + 4, ry - 50)], '#9aa0a8', 6)
        rrect(ctx, rx - 16, ry - 92, 40, 46, 12)
        fs(ctx, '#2a2c34', 3, '#15161b')
        ell(ctx, rx + 4, ry - 70, 6, 6)
        fill(ctx, '#e0302a')
    elif name == 'sumka':
        rrect(ctx, rx - 50, ry - 10, 100, 110, 14)
        fs(ctx, '#3a7a5a', 4, '#1a3a2a')
        ctx.arc(rx, ry - 10, 30, math.pi, 2 * math.pi)
        setc(ctx, '#1a3a2a')
        ctx.set_line_width(6)
        ctx.stroke()
        ell(ctx, rx - 20, ry - 14, 14, 18)
        fill(ctx, '#e04a3a')
        ell(ctx, rx + 18, ry - 12, 16, 14)
        fill(ctx, '#7ac050')
    else:
        _prev_prop(ctx, name, hands)


odam.chm.draw_prop = draw_prop


# ---------------------------------------------------------------- backgrounds
def _shop(ctx, x, w, sign, col, awn):
    top = 520
    ctx.rectangle(x, top, w, FLOOR - top)
    fs(ctx, col, 5, '#5a4a3a')
    # awning stripes
    for k in range(6):
        ctx.rectangle(x - 10 + k * (w + 20) / 6, top - 10, (w + 20) / 6, 70)
        fill(ctx, awn if k % 2 == 0 else '#f4f0e6')
    ctx.move_to(x - 10, top + 60)
    for k in range(7):
        xx = x - 10 + k * (w + 20) / 6
        ctx.line_to(xx, top + 60)
        ctx.curve_to(xx + 10, top + 85, xx + (w + 20) / 6 - 10, top + 85, xx + (w + 20) / 6, top + 60)
    setc(ctx, '#5a4a3a', 0.6)
    ctx.set_line_width(3)
    ctx.stroke()
    rrect(ctx, x + 20, top - 120, w - 40, 90, 10)
    fs(ctx, '#15306a' if sign == 'LOMBARD' else '#f4ead2', 4, '#3a2a1a')
    text(ctx, sign, x + w / 2, top - 58, 44 if len(sign) < 9 else 38,
         '#f2c230' if sign == 'LOMBARD' else '#3a2a1a')


def bozor(ctx, t, pal=None, **kw):
    """bazaar row: fruit stall, pawn shop window (centre-right), fabric shop."""
    vgrad(ctx, 0, 0, W, FLOOR, '#9fd6f5', '#eef8ff')
    _shop(ctx, -40, 340, "MEVALAR", '#d9b98a', '#3a9a5a')
    _shop(ctx, 360, 380, "LOMBARD", '#c8c0b4', '#2a4a8a')
    _shop(ctx, 800, 320, "MATOLAR", '#d9b98a', '#c0303a')
    # fruit crates
    for k in range(3):
        rrect(ctx, 10 + k * 100, 1120, 90, 80, 6)
        fs(ctx, '#a0703c', 3, '#5a3a20')
        for j in range(4):
            ell(ctx, 30 + k * 100 + j * 18, 1112, 14, 14)
            fill(ctx, ['#e04a3a', '#f0a030', '#7ac050'][k])
    # pawn shop: barred counter window with a clerk silhouette
    rrect(ctx, 410, 700, 280, 300, 10)
    fill(ctx, '#2a3040')
    ell(ctx, 550, 840, 50, 56)
    fill(ctx, '#4a5060')
    rrect(ctx, 480, 890, 140, 120, 40)
    fill(ctx, '#4a5060')
    for k in range(6):
        line(ctx, [(430 + k * 48, 700), (430 + k * 48, 1000)], '#9aa0a8', 5)
    rrect(ctx, 390, 1000, 320, 40, 6)
    fs(ctx, '#8a6a4a', 4, '#3a2a1a')
    rrect(ctx, 440, 1060, 220, 150, 8)
    fs(ctx, '#f4f0e6', 3, '#5a4a3a')
    text(ctx, "Tilla qabul", 550, 1120, 30, '#3a2a1a')
    text(ctx, "qilinadi", 550, 1160, 30, '#3a2a1a')
    # fabric rolls
    for k in range(4):
        rrect(ctx, 830 + k * 66, 820, 56, 380, 20)
        fs(ctx, ['#c0303a', '#3a6ab0', '#e0b850', '#2f8a6a'][k], 3, '#3a2a1a')
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#b8a890', '#857560')


bgm.BACKGROUNDS.update({"bozor": bozor})


# ---------------------------------------------------------------- overlays
def ov_instacar(ctx, u, d, o):
    """Instagram-style post (no logo): new car with a red bow, likes climbing; ends face-down."""
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.35)
    flip = clamp((u - o.get('flip', 99)) / 0.45)
    ctx.push_group()
    x, y, w, h = 190, 130 + (1 - k) * 200 + ease(flip) * 1300, 700, 1010
    _phone_frame(ctx, x, y, w, h)
    ell(ctx, x + 90, y + 130, 30, 30)
    fill(ctx, '#ffb0c8')
    text(ctx, "muqaddas_opa", x + 135, y + 142, 34, '#15161b', align='left')
    rrect(ctx, x + 40, y + 190, w - 80, 520, 16)
    fill(ctx, '#cfe8f8')
    ctx.rectangle(x + 40, y + 560, w - 80, 150)
    fill(ctx, '#b8b0a0')
    ctx.save()
    ctx.translate(W / 2, y + 470)
    ctx.scale(0.74, 0.74)
    car(ctx, 0, 300, ribbon=True)
    ctx.restore()
    # big bow on the bonnet
    bx, by = W / 2 + 40, y + 430
    for s in (-1, 1):
        ctx.move_to(bx, by)
        ctx.curve_to(bx + s * 70, by - 60, bx + s * 90, by + 40, bx, by)
        fs(ctx, '#e0302a', 3, '#8a1a1a')
    ell(ctx, bx, by, 14, 14)
    fill(ctx, '#b81a1a')
    likes = int(lerp(120, 342, clamp((u - 0.4) / 2.2)))
    hx, hy = x + 80, y + 770
    ctx.move_to(hx, hy + 14)
    ctx.curve_to(hx - 34, hy - 10, hx - 18, hy - 40, hx, hy - 18)
    ctx.curve_to(hx + 18, hy - 40, hx + 34, hy - 10, hx, hy + 14)
    fill(ctx, '#e0302a')
    text(ctx, str(likes), x + 125, y + 785, 40, '#15161b', align='left')
    text(ctx, "Kelinimga sovg'a!", x + 50, y + 860, 44, '#15161b', align='left')
    text(ctx, "Tabriklar: 58 ta", x + 50, y + 920, 32, '#8a8e98', bold=False, align='left')
    if flip > 0:
        rrect(ctx, x, y, w, h, 60)
        fill(ctx, '#15161b', ease(flip))
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_rules3(ctx, u, d, o):
    """the three rules appear one by one at the top (faces stay visible below)."""
    a = _alpha(u, d, 0.3)
    times = o.get('times', [0.3, 2.0, 4.0])
    items = o.get('items', ["Instagram bilan solishtirmang", "Mish-mishga javob bermang, tarqatmang",
                            "Har kecha 3 ta shukr yozing"])
    n = sum(1 for tt in times if u >= tt)
    ctx.push_group()
    y0 = o.get('y', 110)
    hh = 110 + 92 * max(1, n)
    rrect(ctx, 50, y0, 980, hh, 30)
    fs(ctx, '#fff8e6', 5, '#e0a030')
    rrect(ctx, 50, y0, 980, 90, 30)
    fill(ctx, '#e0a030')
    ctx.rectangle(50, y0 + 60, 980, 30)
    fill(ctx, '#e0a030')
    text(ctx, o.get('title', "3 QOIDA"), W / 2, y0 + 64, 46, '#2a1a00')
    for i, it in enumerate(items[:n]):
        kk = ease_out(clamp((u - times[i]) / 0.35))
        yy = y0 + 160 + i * 92
        ctx.push_group()
        ell(ctx, 115, yy - 14, 32, 32)
        fill(ctx, '#e0a030')
        text(ctx, str(i + 1), 115, yy, 38, '#2a1a00')
        text(ctx, it, 165, yy + 2, 40 if len(it) < 34 else 35, '#2a1a00', align='left')
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(kk)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_shukr(ctx, u, d, o):
    """back page of the debt notebook: three blessings written one by one."""
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    x0, y0 = 120, o.get('y', 150)
    ctx.save()
    ctx.translate(W / 2, y0 + 250)
    ctx.rotate(-0.02)
    ctx.translate(-W / 2, -(y0 + 250))
    rrect(ctx, x0, y0, 840, 500, 14)
    fs(ctx, '#f6edd2', 5, '#b8a070')
    for k in range(6):
        line(ctx, [(x0 + 30, y0 + 110 + k * 66), (x0 + 810, y0 + 110 + k * 66)], '#a8b4c8', 2)
    line(ctx, [(x0 + 90, y0 + 20), (x0 + 90, y0 + 480)], '#e07a7a', 3)
    _hand(ctx, "Shukr (orqa varaq)", x0 + 120, y0 + 76, 42, '#1a6a3a')
    rows = o.get('rows', ["1. Oilam sog'-omon", "2. Qarz: 120 → 72 mln", "3. Kelinim — oltin"])
    times = o.get('times', [0.3, 2.0, 4.5])
    for i, (s, tt) in enumerate(zip(rows, times)):
        if u <= tt:
            continue
        k = clamp((u - tt) / 0.9)
        yy = y0 + 170 + i * 100
        ctx.save()
        ctx.rectangle(x0 + 100, yy - 70, 720 * k, 100)
        ctx.clip()
        _hand(ctx, s, x0 + 120, yy, 52, '#1e2a5a' if i < 2 else '#c0303a')
        ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_freeze(ctx, u, d, o):
    """freeze-frame accent: white edge flash and a thin frame."""
    k = clamp(1 - u / 0.35)
    if k > 0:
        ctx.rectangle(0, 0, W, H)
        fill(ctx, '#ffffff', 0.35 * k)
    ctx.rectangle(18, 18, W - 36, H - 36)
    setc(ctx, '#ffffff', 0.7 * clamp(u / 0.2))
    ctx.set_line_width(8)
    ctx.stroke()


odam.OVERLAYS.update({"instacar": ov_instacar, "rules3": ov_rules3, "shukr": ov_shukr, "freeze": ov_freeze})
