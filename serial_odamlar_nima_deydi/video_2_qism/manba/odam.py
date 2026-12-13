"""Odamlar nima deydi - engine extensions on top of animkit (characters, places, overlays)."""
import math, random, sys
sys.path.insert(0, '/home/claude/ac/scripts')
import cairo
from animkit import core, character as chm, backgrounds as bgm, scene as scm
from animkit.core import (W, H, setc, shade, lerp, clamp, ell, rrect, fs, line, limb, fill,
                          vgrad, text, wrap, ease, ease_out, keyed)
from animkit.character import Character, EXPR, ARMS, OUT, SEAT_H

FLOOR = bgm.FLOOR
core.FONT = 'Inter'
scm.pick_font = lambda: 'Inter'

# ---------------------------------------------------------------- expressions / arms
EXPR.update({
    "smirk":   dict(tilt=-0.35, by=2, eye=0.72, curve=0.75, mw=1.15, open=0.14, tears=0),
    "worried": dict(tilt=0.8, by=6, eye=1.0, curve=-0.35, mw=0.85, open=0.0, tears=0),
    "serious": dict(tilt=-0.15, by=-2, eye=0.9, curve=-0.15, mw=0.9, open=0.0, tears=0),
    "tired":   dict(tilt=0.6, by=-3, eye=0.6, curve=-0.3, mw=0.9, open=0.0, tears=0),
    "warm":    dict(tilt=0.2, by=3, eye=0.85, curve=0.6, mw=1.05, open=0.0, tears=0),
    "proud":   dict(tilt=0.1, by=5, eye=0.8, curve=1.0, mw=1.25, open=0.35, tears=0),
    "ashamed": dict(tilt=0.9, by=-4, eye=0.55, curve=-0.45, mw=0.8, open=0.0, tears=0),
})
ARMS.update({
    "forehead": {"L": (8, 6), "R": (152, 88)},
    "broom":    {"L": (25, -60), "R": (35, -40)},
    "mic":      {"L": (8, 6), "R": (25, -130)},
    "table":    {"L": (30, -70), "R": (40, -60)},
    "lap":      {"L": (15, -55), "R": (18, -50)},
    "chest":    {"L": (20, -120), "R": (22, -118)},
    "hang":     {"L": (150, 10), "R": (160, 15)},
    "read":     {"L": (25, -90), "R": (30, -85)},
})
scm.GESTURES.update({"forehead": 1.6})
scm.SIT['floor'] = 1.0


# ---------------------------------------------------------------- character
class OChar(Character):
    def draw(self, ctx, st, t):
        self._floor = bool(st.get('floor'))
        if self._floor:
            s = st.get('scale', 1.0) * self.c['size']
            st = dict(st, pose='sit', sit=1.0, y=st['y'] + (SEAT_H - 42) * s)
        return super().draw(ctx, st, t)

    def _legs(self, ctx, pose, hip_y, ph, sit=None):
        if not getattr(self, '_floor', False):
            return super()._legs(ctx, pose, hip_y, ph, sit)
        c = self.c
        dress = c['top']['type'] == 'dress'
        col = c['top']['color'] if dress else c['pants']
        # cross-legged on the floor: thigh forward, shin folded back under
        for sx in (-18, 18):
            hip, knee, foot = (sx * 0.5, hip_y), (140 + sx, hip_y + 12), (40 + sx, hip_y + 30)
            limb(ctx, [hip, knee, foot], col, 46)
            ell(ctx, foot[0] - 6, foot[1] + 8, 26, 14)
            fs(ctx, c['shoes'] if not c.get('socks') else c['socks'], 4)

    def _torso(self, ctx, pose, hip_y, sh_y):
        c = self.c
        typ = c['top']['type']
        if typ in ('chopon', 'coat', 'vest', 'suit'):
            col = c['top']['color']
            base = dict(c['top'])
            orig = c['top']
            if typ == 'vest':
                c['top'] = dict(orig, type='shirt', color=c['top'].get('shirt', '#f4f4f0'))
            elif typ == 'suit':
                c['top'] = dict(orig, type='jacket')
                super()._torso(ctx, pose, hip_y, sh_y)
                c['top'] = orig
                return
            else:
                c['top'] = dict(orig, type='jacket')
            super()._torso(ctx, pose, hip_y, sh_y)
            c['top'] = orig
            if typ == 'vest':
                vc = c['top'].get('vest', '#22232a')
                for sd in (-1, 1):
                    ctx.move_to(sd * 74, sh_y + 6)
                    ctx.curve_to(sd * 80, sh_y + 120, sd * 66, hip_y - 40, sd * 62, hip_y + 12)
                    ctx.line_to(sd * 10, hip_y + 12)
                    ctx.line_to(sd * 8, sh_y + 70)
                    ctx.line_to(sd * 28, sh_y - 4)
                    ctx.close_path()
                    fs(ctx, vc, 4)
                for k in (0, 1, 2):
                    ell(ctx, 14, sh_y + 100 + k * 40, 4, 4)
                    fill(ctx, '#d9d9d9')
                return
            # long flaps below the hips (chopon / coat)
            sitting = pose == 'sit'
            stripes = typ == 'chopon'
            for sd in (-1, 1):
                if not sitting:
                    pts = [(sd * 4, hip_y - 10), (sd * 66, hip_y - 10), (sd * 96, hip_y + 200), (sd * 12, hip_y + 200)]
                else:
                    pts = [(-60, hip_y - 16), (60, hip_y - 16), (150, hip_y + 8), (150, hip_y + 34), (-66, hip_y + 34)]
                    if sd > 0:
                        break
                ctx.move_to(*pts[0])
                for p in pts[1:]:
                    ctx.line_to(*p)
                ctx.close_path()
                fs(ctx, col, 4)
            if stripes:
                sc = c['top'].get('stripe', shade(col, 0.7))
                ctx.save()
                # stripes over torso
                ctx.move_to(-74, sh_y + 6)
                ctx.curve_to(-80, sh_y + 120, -66, hip_y - 40, -62, hip_y + 12)
                ctx.line_to(62, hip_y + 12)
                ctx.curve_to(66, hip_y - 40, 80, sh_y + 120, 74, sh_y + 6)
                ctx.close_path()
                ctx.clip()
                for x in range(-70, 75, 22):
                    line(ctx, [(x, sh_y - 10), (x, hip_y + 20)], sc, 5)
                ctx.restore()
            if c['top'].get('belt'):
                rrect(ctx, -64, hip_y - 26, 128, 18, 6)
                fs(ctx, c['top']['belt'], 3)
            return
        super()._torso(ctx, pose, hip_y, sh_y)
        if typ == 'dress' and c['top'].get('trim'):
            tr = c['top']['trim']
            line(ctx, [(-22, sh_y + 2), (0, sh_y + 30), (22, sh_y + 2)], tr, 6)
            if pose != 'sit':
                line(ctx, [(-96, hip_y + 165), (96, hip_y + 165)], tr, 8)

    def _back_hair(self, ctx, head, t):
        ext = self.c.get('extras') or {}
        hx, hy = head
        R = 92
        if ext.get('scarf'):
            col = ext['scarf']
            if ext.get('veil'):
                ctx.move_to(hx - R - 30, hy - 40)
                ctx.curve_to(hx - R - 70, hy + 120, hx - R - 60, hy + 300, hx - R - 50, hy + 380)
                ctx.line_to(hx + R + 50, hy + 380)
                ctx.curve_to(hx + R + 60, hy + 300, hx + R + 70, hy + 120, hx + R + 30, hy - 40)
                ctx.close_path()
                fs(ctx, '#ffffff', 3, '#c9c9d6', 0.85)
            ctx.move_to(hx - R - 22, hy - 10)
            ctx.curve_to(hx - R - 34, hy + 90, hx - R - 10, hy + 150, hx - 70, hy + 170)
            ctx.line_to(hx + 70, hy + 170)
            ctx.curve_to(hx + R + 10, hy + 150, hx + R + 34, hy + 90, hx + R + 22, hy - 10)
            ctx.close_path()
            fs(ctx, col, 4)
            return
        super()._back_hair(ctx, head, t)

    def _front_hair(self, ctx, R, lx):
        c = self.c
        ext = c.get('extras') or {}
        if ext.get('scarf'):
            col = ext['scarf']
            ctx.save()
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            ell(ctx, lx * 0.15, 4, R + 20, R * 1.04 + 22)
            ell(ctx, lx * 0.35, 16, R * 0.84, R * 0.93)
            fs(ctx, col, 4)
            ctx.restore()
            # folds + pattern
            ctx.save()
            ell(ctx, lx * 0.15, 4, R + 20, R * 1.04 + 22)
            ell(ctx, lx * 0.35, 16, R * 0.84, R * 0.93)
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            ctx.clip()
            if ext.get('scarf_dots'):
                rnd = random.Random(5)
                for _ in range(40):
                    ell(ctx, rnd.uniform(-R - 20, R + 20), rnd.uniform(-R - 25, R + 30), 5, 5)
                    fill(ctx, ext['scarf_dots'])
            ctx.move_to(-R * 0.6, -R * 0.95)
            ctx.curve_to(-R * 0.2, -R * 1.12, R * 0.3, -R * 1.12, R * 0.65, -R * 0.95)
            setc(ctx, shade(col, 0.82))
            ctx.set_line_width(5)
            ctx.stroke()
            ctx.restore()
            return
        super()._front_hair(ctx, R, lx)

    def _head(self, ctx, head, ex, talk, look, t, tilt, turn=0.0, nod=0.0):
        super()._head(ctx, head, ex, talk, look, t, tilt, turn, nod)
        c = self.c
        ext = c.get('extras') or {}
        hx, hy = head
        R = 92
        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(tilt)
        lx = look * 17 + turn * 30
        if ext.get('mustache'):
            ctx.save()
            ctx.translate(lx * 0.95, nod * 10)
            mc = ext['mustache']
            for sd in (-1, 1):
                ctx.move_to(0, 30)
                ctx.curve_to(sd * 16, 22, sd * 36, 24, sd * 44, 40)
                ctx.curve_to(sd * 32, 44, sd * 14, 40, 0, 38)
                ctx.close_path()
                fs(ctx, mc, 2.5)
            ctx.restore()
        if ext.get('gold_tooth'):
            mo = max(ex['open'], talk * (0.55 + 0.45 * abs(math.sin(t * 19))))
            if mo > 0.1:
                rrect(ctx, lx * 0.9 + 4, 47 + nod * 10, 10, 9, 2)
                fs(ctx, '#ffcf3a', 1.5, '#8a6a10')
        if ext.get('doppi'):
            dc = ext['doppi']
            ctx.move_to(-R * 0.86, -R * 0.42)
            ctx.line_to(-R * 0.7, -R * 1.12)
            ctx.curve_to(-R * 0.2, -R * 1.22, R * 0.2, -R * 1.22, R * 0.7, -R * 1.12)
            ctx.line_to(R * 0.86, -R * 0.42)
            ctx.curve_to(R * 0.3, -R * 0.55, -R * 0.3, -R * 0.55, -R * 0.86, -R * 0.42)
            ctx.close_path()
            fs(ctx, dc, 4)
            # white pepper (qalampir) motifs
            for px in (-0.45, 0.0, 0.45):
                cx, cy = px * R, -R * 0.82
                ctx.move_to(cx - 8, cy + 14)
                ctx.curve_to(cx - 14, cy - 4, cx + 2, cy - 18, cx + 10, cy - 20)
                ctx.curve_to(cx + 6, cy - 6, cx + 6, cy + 8, cx - 8, cy + 14)
                fill(ctx, '#f3f0e6')
            line(ctx, [(-R * 0.84, -R * 0.5), (R * 0.84, -R * 0.5)], '#f3f0e6', 3)
        if ext.get('salla'):
            sc = ext['salla']
            for k in range(4):
                yy = -R * 0.55 - k * 20
                ww = R * (1.08 - k * 0.1)
                ell(ctx, 0, yy, ww, 26)
                fs(ctx, sc, 3.5, '#9a9a9a')
            ell(ctx, 0, -R * 0.55 - 75, R * 0.62, 28)
            fs(ctx, sc, 3.5, '#9a9a9a')
            for k in range(3):
                line(ctx, [(-R * 0.8 + k * 50, -R * 0.45 - k * 12), (-R * 0.3 + k * 50, -R * 0.95 - k * 10)],
                     '#c9c9c9', 3)
        ctx.restore()


chm.Character = OChar
scm.Character = OChar


# ---------------------------------------------------------------- hand props
_orig_prop = chm.draw_prop


def draw_prop(ctx, name, hands):
    (lx, ly), (rx, ry) = hands['L'], hands['R']
    if name == 'daftar':
        ctx.save()
        ctx.translate(rx, ry - 30)
        ctx.rotate(-0.15)
        rrect(ctx, -42, -56, 84, 112, 6)
        fs(ctx, '#7a2a35', 4)
        rrect(ctx, -30, -30, 60, 26, 3)
        fill(ctx, '#f3e3b5')
        ctx.restore()
    elif name == 'paper':
        cx, cy = (lx + rx) / 2, (ly + ry) / 2 - 40
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(-0.05)
        ctx.rectangle(-70, -95, 140, 190)
        fs(ctx, '#fbfbf6', 3.5)
        for k in range(7):
            line(ctx, [(-55, -70 + k * 24), (40 if k % 2 else 55, -70 + k * 24)], '#7d8aa6', 3)
        ell(ctx, 30, -22, 26, 12)
        setc(ctx, '#e0302a')
        ctx.set_line_width(3.5)
        ctx.stroke()
        ell(ctx, 30, 50, 26, 12)
        ctx.stroke()
        ctx.restore()
    elif name == 'broom':
        line(ctx, [(lx + 10, ly - 140), (rx + 30, ry + 140)], '#a77b45', 12)
        ctx.move_to(rx + 20, ry + 120)
        ctx.line_to(rx - 30, ry + 250)
        ctx.line_to(rx + 100, ry + 250)
        ctx.line_to(rx + 45, ry + 120)
        ctx.close_path()
        fs(ctx, '#d8b35c', 4)
        for k in range(6):
            line(ctx, [(rx + 30 + k * 2, ry + 135), (rx - 20 + k * 22, ry + 245)], '#a9853a', 3)
    elif name == 'mic':
        line(ctx, [(rx, ry + 5), (rx + 8, ry - 70)], '#2b2b2b', 12)
        ell(ctx, rx + 9, ry - 84, 18, 22)
        fs(ctx, '#9aa0a8', 3)
    elif name == 'calc':
        rrect(ctx, rx - 36, ry - 80, 72, 100, 8)
        fs(ctx, '#3a3f48', 4)
        rrect(ctx, rx - 26, ry - 70, 52, 22, 3)
        fill(ctx, '#bcd7a0')
    elif name == 'tea':
        ell(ctx, rx, ry - 18, 30, 14)
        fs(ctx, '#f6f6f6', 3.5)
        ctx.move_to(rx - 30, ry - 18)
        ctx.curve_to(rx - 26, ry + 12, rx + 26, ry + 12, rx + 30, ry - 18)
        fs(ctx, '#f6f6f6', 3.5)
        line(ctx, [(rx - 22, ry - 8), (rx + 22, ry - 8)], '#2a62b8', 4)
    elif name == 'laundry':
        rrect(ctx, rx - 60, ry - 20, 120, 80, 10)
        fs(ctx, '#f7d3e0', 3.5)
    else:
        _orig_prop(ctx, name, hands)


chm.draw_prop = draw_prop


# ---------------------------------------------------------------- helpers
def radial_glow(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    rr, gg, bb = core.hex2rgb(col)
    g.add_color_stop_rgba(0, rr, gg, bb, a)
    g.add_color_stop_rgba(1, rr, gg, bb, 0)
    ctx.rectangle(x - r, y - r, 2 * r, 2 * r)
    ctx.set_source(g)
    ctx.fill()


def window(ctx, x, y, w, h, glass, frame='#6d4c35', lw=8, arch=False):
    if arch:
        ctx.move_to(x, y + h)
        ctx.line_to(x, y + w / 2)
        ctx.arc(x + w / 2, y + w / 2, w / 2, math.pi, 2 * math.pi)
        ctx.line_to(x + w, y + h)
        ctx.close_path()
    else:
        rrect(ctx, x, y, w, h, 8)
    fs(ctx, glass, lw, frame)


def minaret(ctx, x, base, h, col, dark=False):
    ctx.rectangle(x - 26, base - h, 52, h)
    fs(ctx, col, 4)
    rrect(ctx, x - 40, base - h * 0.78, 80, 22, 4)
    fs(ctx, shade(col, 0.85), 4)
    ctx.move_to(x - 30, base - h)
    ctx.curve_to(x - 30, base - h - 50, x, base - h - 80, x, base - h - 95)
    ctx.curve_to(x, base - h - 80, x + 30, base - h - 50, x + 30, base - h)
    ctx.close_path()
    fs(ctx, '#2f8fa0' if not dark else '#1f4f60', 4)
    line(ctx, [(x, base - h - 95), (x, base - h - 125)], '#d8b44a', 4)
    ctx.arc(x + 4, base - h - 132, 9, 0.6, 5.6)
    setc(ctx, '#d8b44a')
    ctx.set_line_width(4)
    ctx.stroke()


def dome(ctx, cx, base, r, col):
    ctx.move_to(cx - r, base)
    ctx.curve_to(cx - r, base - r * 1.2, cx - 10, base - r * 1.5, cx, base - r * 1.7)
    ctx.curve_to(cx + 10, base - r * 1.5, cx + r, base - r * 1.2, cx + r, base)
    ctx.close_path()
    fs(ctx, col, 5)


def ikat_band(ctx, x, y, w, h, cols):
    for i in range(int(w // 40) + 1):
        ctx.move_to(x + i * 40, y)
        ctx.line_to(x + i * 40 + 20, y + h / 2)
        ctx.line_to(x + i * 40, y + h)
        ctx.line_to(x + i * 40 - 20, y + h / 2)
        ctx.close_path()
        fill(ctx, cols[i % len(cols)])


# ---------------------------------------------------------------- backgrounds
def toyxona(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, FLOOR, '#2a0f3a', '#5a1d4a')
    # draped fabric
    for i in range(9):
        x = i * 135
        ctx.move_to(x, 0)
        ctx.curve_to(x + 30, 300, x + 100, 300, x + 135, 0)
        fill(ctx, '#7a2a5a' if i % 2 else '#8c3468', 0.8)
    # chandeliers
    for cx in (200, 540, 880):
        line(ctx, [(cx, 0), (cx, 120)], '#d8b44a', 4)
        for k in range(7):
            a = k / 6 * math.pi
            ell(ctx, cx + math.cos(a) * 80, 150 + math.sin(a) * 30, 9, 14)
            fill(ctx, '#fff2b0')
        radial_glow(ctx, cx, 160, 200, '#ffe9a0', 0.35)
    # disco lights
    for k in range(5):
        a = t * 0.8 + k * 1.3
        x = 540 + math.sin(a) * 520
        ctx.move_to(540, 0)
        ctx.line_to(x - 70, FLOOR)
        ctx.line_to(x + 70, FLOOR)
        ctx.close_path()
        fill(ctx, ['#ff5aa0', '#5ad1ff', '#ffe45a', '#8aff7a', '#c07aff'][k], 0.12)
    # stage
    rrect(ctx, 120, 780, 840, 520, 30)
    fill(ctx, '#3a1430', 0.55)
    ctx.move_to(170, 820)
    ctx.curve_to(170, 600, 910, 600, 910, 820)
    setc(ctx, '#ffd2e8')
    ctx.set_line_width(26)
    ctx.stroke()
    for k in range(14):
        a = math.pi + k / 13 * math.pi
        ell(ctx, 540 + math.cos(a) * 370, 820 + math.sin(a) * 215, 22, 22)
        fill(ctx, ['#ff7aa8', '#ffffff', '#ffb3cf'][k % 3])
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#6a3a2a', '#3a1d18')
    for k in range(6):
        ell(ctx, 90 + k * 180, FLOOR + 470, 110, 26)
        fs(ctx, '#ffffff', 3, '#bbbbbb')
    # fireworks / sparkles
    if kw.get('fireworks', True):
        for k in range(4):
            ph = (t * 0.9 + k * 0.27) % 1.0
            cx, cy = 180 + k * 240, 260 + (k % 2) * 180
            for j in range(14):
                a = j / 14 * 2 * math.pi
                r = ph * 170
                ell(ctx, cx + math.cos(a) * r, cy + math.sin(a) * r, 7, 7)
                fill(ctx, ['#ffe45a', '#ff6aa0', '#7ad8ff', '#ffffff'][k], 1 - ph)
    rnd = random.Random(9)
    for _ in range(60):
        x0, sp, ph = rnd.uniform(0, W), rnd.uniform(120, 260), rnd.uniform(0, 10)
        y = (ph * 200 + t * sp) % (H + 100) - 50
        ctx.save()
        ctx.translate(x0 + math.sin(t * 2 + ph) * 20, y)
        ctx.rotate(t * 3 + ph)
        ctx.rectangle(-8, -4, 16, 8)
        fill(ctx, ['#ffe45a', '#ff6aa0', '#7ad8ff', '#ffffff', '#8aff7a'][int(ph * 3) % 5], 0.9)
        ctx.restore()


def black(ctx, t, pal=None, **kw):
    ctx.rectangle(0, 0, W, H)
    fill(ctx, (pal or {}).get('c', '#050507'))


def hovli(ctx, t, pal=None, mode='dawn', **kw):
    sky = {'dawn': ('#141c3c', '#3a4a7a'), 'day': ('#8fd0f5', '#e9f6ff'), 'eve': ('#2a2350', '#b0607a')}[mode]
    vgrad(ctx, 0, 0, W, FLOOR, *sky)
    if mode != 'day':
        rnd = random.Random(4)
        for _ in range(40):
            x, y = rnd.uniform(0, W), rnd.uniform(0, 500)
            ell(ctx, x, y, 2.5, 2.5)
            fill(ctx, '#ffffff', 0.35 + 0.3 * math.sin(t * 2 + x))
    # house wall with windows
    ctx.rectangle(0, 520, W, FLOOR - 520)
    fs(ctx, '#c9a77e' if mode == 'day' else '#5a4a52', 5)
    ctx.rectangle(-10, 480, W + 20, 50)
    fs(ctx, '#8a5a3a' if mode == 'day' else '#3d2e30', 5)
    lit = kw.get('lit', True)
    window(ctx, 120, 650, 300, 330, '#ffd36a' if lit else '#2a3150', '#4a3020')
    if lit:
        radial_glow(ctx, 270, 815, 330, '#ffcf6a', 0.35)
        # silhouette of father at the table
        if kw.get('silhouette'):
            ell(ctx, 300, 830, 44, 48)
            fill(ctx, '#5a3a20', 0.75)
            rrect(ctx, 240, 870, 130, 140, 40)
            fill(ctx, '#5a3a20', 0.75)
    line(ctx, [(270, 650), (270, 980)], '#4a3020', 8)
    # door
    rrect(ctx, 620, 700, 230, 600, 10)
    fs(ctx, '#6a4026' if mode == 'day' else '#3a2418', 5)
    ikat_band(ctx, 620, 740, 230, 26, ['#c8a050', '#8a6030'])
    # grapevine trellis (ishkom)
    for x in range(0, W + 1, 180):
        line(ctx, [(x, 420), (x + 40, 470)], '#4a3424', 6)
    line(ctx, [(0, 430), (W, 430)], '#4a3424', 10)
    rnd = random.Random(7)
    for _ in range(26):
        x, y = rnd.uniform(0, W), rnd.uniform(380, 480)
        ell(ctx, x, y, 46, 22)
        fill(ctx, '#2f5a32' if mode != 'day' else '#4f9a4a', 0.95)
    # ground
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#7a6a58' if mode == 'day' else '#3a3438',
          '#55483c' if mode == 'day' else '#211d22')
    for k in range(8):
        rrect(ctx, k * 140 + 10, FLOOR + 60, 120, 60, 6)
        fill(ctx, '#000000', 0.08)
    if kw.get('clothesline'):
        line(ctx, [(560, 900), (1080, 860)], '#dddddd', 4)
        for k, col in enumerate(['#f2a0b8', '#9ad0f0', '#ffffff', '#f2d27a']):
            x = 640 + k * 100
            y = 900 - (x - 560) * 40 / 520
            rrect(ctx, x, y, 80, 120 + (k % 2) * 30, 6)
            fs(ctx, col, 3)


def kitchen2(ctx, t, pal=None, mode='dawn', **kw):
    p = {'wall': '#d8e6de', 'wall2': '#bcd3c7', 'floor': '#b9a58a', 'cabinet': '#efe8d8', 'top': '#8a6a4a'}
    bgm.kitchen(ctx, t, p)
    # window with sky
    sky = {'dawn': ('#1a2448', '#4a5a8a'), 'eve': ('#2a2350', '#7a4a6a')}[mode]
    ctx.save()
    rrect(ctx, 400, 560, 280, 300, 10)
    ctx.clip()
    vgrad(ctx, 400, 560, 280, 300, *sky)
    ctx.restore()
    rrect(ctx, 400, 560, 280, 300, 10)
    setc(ctx, '#6d4c35')
    ctx.set_line_width(10)
    ctx.stroke()
    line(ctx, [(540, 560), (540, 860)], '#6d4c35', 8)
    # lamp
    line(ctx, [(300, 0), (300, 220)], '#333333', 4)
    ctx.move_to(230, 280)
    ctx.line_to(260, 220)
    ctx.line_to(340, 220)
    ctx.line_to(370, 280)
    ctx.close_path()
    fs(ctx, '#e8c060', 4)
    ell(ctx, 300, 284, 26, 10)
    fill(ctx, '#fff6c0')


def dining(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, FLOOR, '#f2dcb8', '#e3c393')
    # suzani on the wall
    rrect(ctx, 140, 250, 800, 520, 20)
    fs(ctx, '#f4ead2', 6, '#8a5a3a')
    for k, (x, y) in enumerate([(290, 400), (540, 380), (790, 400), (400, 610), (680, 610)]):
        for r, col in ((90, '#b8323a'), (60, '#f2c14e'), (30, '#2f6a8a')):
            ell(ctx, x, y, r * 0.8, r * 0.8)
            fill(ctx, col)
        for j in range(8):
            a = j / 8 * 2 * math.pi
            ell(ctx, x + math.cos(a) * 95, y + math.sin(a) * 95, 14, 14)
            fill(ctx, '#3f7a4a')
    ikat_band(ctx, 140, 230, 800, 24, ['#b8323a', '#f2c14e', '#2f6a8a'])
    # window light
    radial_glow(ctx, 1000, 300, 500, '#fff4d0', 0.5)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#a8323a', '#6a1a22')
    for y in range(FLOOR + 40, H, 90):
        line(ctx, [(0, y), (W, y)], '#f2c14e', 6, 0.5)


def ayvon(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, FLOOR, '#9fd6f5', '#f2f8ff')
    # courtyard trees
    for x, r in ((150, 170), (900, 200), (560, 140)):
        ell(ctx, x, 560, r, r * 0.8)
        fs(ctx, '#5aa04a', 5, '#2f5a28')
        rrect(ctx, x - 18, 600, 36, 300, 8)
        fs(ctx, '#7a5030', 4)
    ctx.rectangle(0, 880, W, FLOOR - 880)
    fs(ctx, '#d9c3a0', 4)
    # veranda roof + carved columns
    ctx.rectangle(0, 0, W, 170)
    fs(ctx, '#8a5a34', 6)
    ikat_band(ctx, 0, 140, W, 30, ['#c8a050', '#6a3a1a'])
    for x in (60, 1020):
        rrect(ctx, x - 34, 160, 68, FLOOR - 160, 8)
        fs(ctx, '#a0703c', 5)
        for k in range(5):
            ell(ctx, x, 300 + k * 200, 30, 14)
            fs(ctx, '#7a5030', 3)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#b98a5a', '#7a5434')
    for x in range(0, W, 120):
        line(ctx, [(x, FLOOR), (x - 60, H)], '#6a4424', 3, 0.5)


def bedroom(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, FLOOR, '#3a3456', '#2a2640')
    # window with night and minaret
    ctx.save()
    rrect(ctx, 640, 300, 320, 420, 12)
    ctx.clip()
    vgrad(ctx, 640, 300, 320, 420, '#141a3a', '#2a3460')
    ell(ctx, 900, 370, 26, 26)
    fill(ctx, '#fff6c8')
    minaret(ctx, 760, 720, 260, '#3a3a5a', dark=True)
    ell(ctx, 760, 418, 10, 10)
    fill(ctx, '#ffe9a0', 0.9)
    ctx.restore()
    rrect(ctx, 640, 300, 320, 420, 12)
    setc(ctx, '#5a4030')
    ctx.set_line_width(12)
    ctx.stroke()
    line(ctx, [(800, 300), (800, 720)], '#5a4030', 8)
    # lamp glow
    radial_glow(ctx, 230, 600, 420, '#ffcf80', 0.3)
    ell(ctx, 230, 600, 60, 46)
    fs(ctx, '#ffd98a', 4)
    line(ctx, [(230, 646), (230, 760)], '#5a4030', 6)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#5a3a3a', '#3a2424')
    ctx.save()
    ctx.translate(W / 2, FLOOR + 300)
    ctx.scale(1, 0.3)
    ell(ctx, 0, 0, 470, 420)
    fs(ctx, '#8a2a3a', 5, '#5a1a2a')
    ctx.restore()


def masjid(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, FLOOR, '#efe6d2', '#e2d2b0')
    # arches
    for x in (40, 380, 720):
        ctx.move_to(x, FLOOR)
        ctx.line_to(x, 520)
        ctx.curve_to(x, 300, x + 320, 300, x + 320, 520)
        ctx.line_to(x + 320, FLOOR)
        setc(ctx, '#c9b48a')
        ctx.set_line_width(14)
        ctx.stroke()
    # mehrob (no writing)
    ctx.move_to(420, FLOOR)
    ctx.line_to(420, 760)
    ctx.curve_to(420, 560, 660, 560, 660, 760)
    ctx.line_to(660, FLOOR)
    ctx.close_path()
    fs(ctx, '#2f6f80', 6, '#c8a050')
    ctx.move_to(450, FLOOR)
    ctx.line_to(450, 780)
    ctx.curve_to(450, 620, 630, 620, 630, 780)
    ctx.line_to(630, FLOOR)
    ctx.close_path()
    fs(ctx, '#3f8a9a', 3, '#c8a050')
    for k in range(5):
        ell(ctx, 540, 760 + k * 100, 18, 18)
        fill(ctx, '#e8d090', 0.9)
    # dawn windows
    for x in (150, 870):
        window(ctx, x - 70, 520, 140, 260, '#ffc98a', '#8a6a3a', 8, arch=True)
        radial_glow(ctx, x, 650, 300, '#ffd9a0', 0.35)
    # tiles band
    ikat_band(ctx, 0, 300, W, 28, ['#2f6f80', '#c8a050'])
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#9a2a36', '#6a1a24')
    for y in range(FLOOR + 30, H, 150):
        line(ctx, [(0, y), (W, y)], '#e8c060', 6, 0.7)
        for x in range(60, W, 180):
            ctx.move_to(x, y + 20)
            ctx.line_to(x + 40, y + 110)
            ctx.line_to(x - 40, y + 110)
            ctx.close_path()
            fill(ctx, '#c8404a', 0.6)


def masjid_tash(ctx, t, pal=None, mode='dawn', **kw):
    sky = {'dawn': ('#5a6aa0', '#ffc8a0'), 'day': ('#8fd0f5', '#e9f6ff')}[mode]
    vgrad(ctx, 0, 0, W, FLOOR, *sky)
    ell(ctx, 820, 900, 120, 120)
    fill(ctx, '#ffe0a0', 0.7)
    dome(ctx, 540, 700, 220, '#2f8fa0')
    ctx.rectangle(180, 700, 720, 600)
    fs(ctx, '#e8d8b8', 5)
    minaret(ctx, 120, FLOOR, 820, '#e8d8b8')
    minaret(ctx, 960, FLOOR, 820, '#e8d8b8')
    ikat_band(ctx, 180, 730, 720, 30, ['#2f6f80', '#c8a050'])
    ctx.move_to(420, FLOOR)
    ctx.line_to(420, 1000)
    ctx.curve_to(420, 860, 660, 860, 660, 1000)
    ctx.line_to(660, FLOOR)
    ctx.close_path()
    fs(ctx, '#6a4026', 5)
    for x in (260, 760):
        window(ctx, x, 880, 90, 150, '#ffd98a', '#8a6a3a', 6, arch=True)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#c9b9a0', '#8a7a64')


def darvoza(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, FLOOR, '#2a2350', '#9a5a7a')
    # street lamp outside
    radial_glow(ctx, 640, 520, 420, '#ffcf80', 0.35)
    # wall
    ctx.rectangle(0, 360, W, FLOOR - 360)
    fs(ctx, '#6a5a58', 5)
    for y in range(400, FLOOR, 70):
        line(ctx, [(0, y), (W, y)], '#5a4a48', 3)
    # open gate: opening shows street
    ctx.save()
    ctx.rectangle(360, 420, 520, FLOOR - 420)
    ctx.clip()
    vgrad(ctx, 360, 420, 520, FLOOR - 420, '#3a3060', '#6a4a6a')
    ell(ctx, 640, 520, 30, 30)
    fill(ctx, '#ffe9a0')
    line(ctx, [(640, 540), (640, FLOOR)], '#2a2a30', 10)
    ctx.restore()
    rrect(ctx, 360, 420, 520, FLOOR - 420, 6)
    setc(ctx, '#3a2418')
    ctx.set_line_width(18)
    ctx.stroke()
    # one gate leaf swung open (perspective)
    ctx.move_to(880, 420)
    ctx.line_to(1040, 380)
    ctx.line_to(1040, FLOOR + 40)
    ctx.line_to(880, FLOOR)
    ctx.close_path()
    fs(ctx, '#5a3420', 5)
    for k in range(4):
        y0 = 470 + k * 210
        line(ctx, [(890, y0), (1030, y0 - 36)], '#c8a050', 6)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#3a3438', '#211d22')


def corridor(ctx, t, pal=None, **kw):
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#0e0c14')
    # door ajar with warm light strip
    ctx.rectangle(640, 260, 300, FLOOR - 260)
    fs(ctx, '#1e1820', 5, '#000000')
    ctx.move_to(640, 260)
    ctx.line_to(700, 260)
    ctx.line_to(1080, H)
    ctx.line_to(700, H)
    ctx.close_path()
    fill(ctx, '#ffcf80', 0.08)
    ctx.rectangle(640, 260, 34, FLOOR - 260)
    fill(ctx, '#ffd98a', 0.9)
    radial_glow(ctx, 650, 700, 380, '#ffcf80', 0.25)
    vgrad(ctx, 0, FLOOR, W, H - FLOOR, '#1a161e', '#0a080e')


def qoshnilar(ctx, t, pal=None, **kw):
    vgrad(ctx, 0, 0, W, H, '#8fd0f5', '#e9f6ff')


bgm.BACKGROUNDS.update({"toyxona": toyxona, "black": black, "hovli": hovli, "kitchen2": kitchen2,
                        "dining": dining, "ayvon": ayvon, "bedroom": bedroom, "masjid": masjid,
                        "masjid_tash": masjid_tash, "darvoza": darvoza, "corridor": corridor,
                        "qoshnilar": qoshnilar})


# ---------------------------------------------------------------- furniture props
def xontaxta(ctx, cx, base_y, w=900, **kw):
    top = base_y - 120
    rrect(ctx, cx - w / 2, top, w, 70, 14)
    fs(ctx, '#7a4a2a', 5)
    ctx.rectangle(cx - w / 2 + 10, top - 6, w - 20, 40)
    fs(ctx, '#f4ead2', 4)
    ikat_band(ctx, cx - w / 2 + 10, top + 12, w - 20, 14, ['#b8323a', '#2f6a8a'])
    rrect(ctx, cx - w / 2 + 30, top + 60, 40, 70, 6)
    fs(ctx, '#6a3a1a', 4)
    rrect(ctx, cx + w / 2 - 70, top + 60, 40, 70, 6)
    fs(ctx, '#6a3a1a', 4)
    # food
    for k, x in enumerate((cx - 300, cx - 120, cx + 80, cx + 280)):
        ell(ctx, x, top - 8, 70, 22)
        fs(ctx, '#ffffff', 3.5)
        if k % 2 == 0:
            ell(ctx, x, top - 18, 52, 18)
            fs(ctx, '#d89a4a', 3)   # non
            for j in range(5):
                ell(ctx, x - 25 + j * 12, top - 20, 3, 3)
                fill(ctx, '#8a5a2a')
        else:
            for j in range(3):
                ell(ctx, x - 22 + j * 22, top - 20, 13, 13)
                fill(ctx, ['#e0402a', '#f2c14e', '#7a3a8a'][j])
    # teapot
    ell(ctx, cx - 20, top - 40, 34, 30)
    fs(ctx, '#ffffff', 3.5)
    line(ctx, [(cx - 10, top - 50), (cx + 36, top - 70)], '#ffffff', 10)
    ikat_band(ctx, cx - 50, top - 46, 60, 10, ['#2a62b8'])


def kitchen_table(ctx, cx, base_y, w=620, items=('daftar', 'calc', 'tea'), **kw):
    top = base_y - 300
    rrect(ctx, cx - w / 2, top, w, 40, 10)
    fs(ctx, '#8a5a34', 5)
    ctx.rectangle(cx - w / 2 + 10, top + 30, w - 20, 280)
    fs(ctx, '#f4ead2', 4)
    ikat_band(ctx, cx - w / 2 + 10, top + 280, w - 20, 22, ['#b8323a', '#2f6a8a'])
    x = cx - w / 2 + 90
    for it in items:
        if it == 'daftar':
            ctx.save()
            ctx.translate(x, top - 6)
            ctx.scale(1, 0.45)
            rrect(ctx, -60, -40, 120, 80, 6)
            fs(ctx, '#7a2a35', 4)
            ctx.restore()
        elif it == 'daftar_open':
            ctx.save()
            ctx.translate(x, top - 6)
            ctx.scale(1, 0.45)
            rrect(ctx, -90, -40, 180, 80, 4)
            fs(ctx, '#fbf6e6', 4)
            for k in range(4):
                line(ctx, [(-75, -25 + k * 16), (70, -25 + k * 16)], '#7d8aa6', 3)
            ctx.restore()
        elif it == 'calc':
            ctx.save()
            ctx.translate(x, top - 8)
            ctx.scale(1, 0.5)
            rrect(ctx, -36, -46, 72, 92, 8)
            fs(ctx, '#3a3f48', 4)
            ctx.restore()
        elif it == 'tea':
            ell(ctx, x, top - 16, 26, 12)
            fs(ctx, '#f6f6f6', 3.5)
            ctx.move_to(x - 26, top - 16)
            ctx.curve_to(x - 22, top + 6, x + 22, top + 6, x + 26, top - 16)
            fs(ctx, '#f6f6f6', 3.5)
        elif it == 'paper':
            ctx.save()
            ctx.translate(x, top - 4)
            ctx.scale(1, 0.4)
            ctx.rectangle(-70, -90, 140, 180)
            fs(ctx, '#fbfbf6', 4)
            ctx.restore()
        elif it == 'teapot':
            ell(ctx, x, top - 34, 34, 30)
            fs(ctx, '#ffffff', 3.5)
            line(ctx, [(x + 10, top - 44), (x + 56, top - 66)], '#ffffff', 10)
        x += (w - 180) / max(1, len(items) - 1)


def gifts(ctx, cx, base_y, **kw):
    rnd = random.Random(11)
    boxes = [(-220, 0, 170, 130), (-40, 0, 150, 160), (120, 0, 190, 110), (-150, -130, 140, 110),
             (60, -160, 120, 100), (140, -110, 120, 90)]
    for dx, dy, w, h in boxes:
        x, y = cx + dx, base_y + dy - h
        col = ['#e8463c', '#3c8ae8', '#f2c14e', '#8a4ae8', '#3cb878', '#e87ab0'][rnd.randint(0, 5)]
        rrect(ctx, x, y, w, h, 6)
        fs(ctx, col, 4)
        ctx.rectangle(x + w / 2 - 9, y, 18, h)
        fill(ctx, '#ffffff', 0.8)
        ctx.rectangle(x, y + h / 2 - 9, w, 18)
        fill(ctx, '#ffffff', 0.8)


def cake(ctx, cx, base_y, **kw):
    for k in range(5):
        w = 200 - k * 34
        y = base_y - 60 - k * 62
        rrect(ctx, cx - w / 2, y - 62, w, 64, 10)
        fs(ctx, '#fff4f8', 4)
        for j in range(int(w // 26)):
            ell(ctx, cx - w / 2 + 14 + j * 26, y - 60, 10, 8)
            fill(ctx, '#ff9ac0')
    ctx.rectangle(cx - 130, base_y - 60, 260, 60)
    fs(ctx, '#d8b44a', 4)
    ell(ctx, cx, base_y - 60 - 5 * 62 - 10, 14, 14)
    fill(ctx, '#ff5a8a')


def facade(ctx, cx, base_y, **kw):
    """house fronts with 3 window holes; actors behind them show their heads."""
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(0, 0, W, H)
    holes = [(70, 380), (400, 380), (730, 380), (70, 1060), (400, 1060), (730, 1060)]
    for x, y in holes[:6]:
        rrect(ctx, x, y, 280, 340, 12)
    setc(ctx, '#e9c9a0')
    ctx.fill()
    ctx.restore()
    for i, (x, y) in enumerate(holes):
        rrect(ctx, x, y, 280, 340, 12)
        setc(ctx, '#6d4c35')
        ctx.set_line_width(16)
        ctx.stroke()
        line(ctx, [(x - 20, y + 350), (x + 300, y + 350)], '#a07050', 18)
        # curtains
        for sd in (0, 1):
            cxx = x + (10 if sd == 0 else 200)
            ctx.move_to(cxx, y + 8)
            ctx.curve_to(cxx + 30, y + 150, cxx + 10, y + 250, cxx + 40, y + 330)
            ctx.line_to(cxx + 70, y + 330)
            ctx.curve_to(cxx + 50, y + 200, cxx + 70, y + 100, cxx + 70, y + 8)
            ctx.close_path()
            fs(ctx, ['#c0506a', '#4a8ac0', '#e0a040'][i % 3], 3)


def stage(ctx, cx, base_y, **kw):
    rrect(ctx, cx - 470, base_y - 40, 940, 80, 10)
    fs(ctx, '#ffd2e8', 4, '#a05a7a')


bgm.PROPS.update({"xontaxta": xontaxta, "kitchen_table": kitchen_table, "gifts": gifts, "cake": cake,
                  "facade": facade, "stage": stage})


# ---------------------------------------------------------------- overlays
def _hand(ctx, s, x, y, size, col='#1e2a5a', align='left'):
    ctx.save()
    ctx.select_font_face('Caladea', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    if align == 'center':
        x -= ext.x_advance / 2
    elif align == 'right':
        x -= ext.x_advance
    ctx.move_to(x, y)
    setc(ctx, col)
    ctx.show_text(s)
    ctx.restore()
    return ext.x_advance


def _mono(ctx, s, x, y, size, col, align='center', glow=True):
    ctx.save()
    ctx.select_font_face('JetBrains Mono', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    if align == 'center':
        x -= ext.x_advance / 2
    elif align == 'right':
        x -= ext.x_advance
    if glow:
        for w_, a in ((18, 0.12), (9, 0.25)):
            ctx.move_to(x, y)
            ctx.text_path(s)
            setc(ctx, col, a)
            ctx.set_line_width(w_)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()
    ctx.move_to(x, y)
    setc(ctx, col)
    ctx.show_text(s)
    ctx.restore()


def _alpha(u, d, fade=0.25):
    return clamp(min(u / fade, (d - u) / fade))


def ov_counter(ctx, u, d, o):
    """debt counter. o: value ('? ? ?' or number), roll (seconds of rolling), y, extra, extra_t"""
    a = _alpha(u, d, 0.2) if not o.get('hold_end') else clamp(u / 0.2)
    y = o.get('y', 210)
    big = o.get('big', False)
    ctx.push_group()
    bw, bh = (980, 330) if big else (900, 220)
    bx = (W - bw) / 2
    rrect(ctx, bx, y, bw, bh, 26)
    fs(ctx, '#15161b', 6, '#4a4f5a')
    rrect(ctx, bx + 30, y + 70, bw - 60, bh - 100, 14)
    fill(ctx, '#2a0a0c')
    text(ctx, "QARZ", bx + 40, y + 52, 40, '#c9ccd6', align='left')
    text(ctx, "so'm", bx + bw - 40, y + 52, 36, '#c9ccd6', align='right')
    val = o['value']
    roll = o.get('roll', 0)
    size = 112 if big else 92
    if u < roll:
        rnd = random.Random(int(u * 14))
        s = ' '.join(str(rnd.randint(0, 9)) for _ in range(3)) if val.startswith('?') else \
            ''.join(str(rnd.randint(0, 9)) if ch.isdigit() else ch for ch in val)
    else:
        s = val
    _mono(ctx, s, W / 2, y + 70 + (bh - 100) / 2 + size * 0.36, size, '#ff3b30')
    ex = o.get('extra')
    if ex and u >= o.get('extra_t', 0):
        k = ease_out((u - o.get('extra_t', 0)) / 0.3)
        _mono(ctx, ex, W / 2, y + bh + 70, 62 * (0.6 + 0.4 * k), '#ff5a4a')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_calc(ctx, u, d, o):
    a = _alpha(u, d, 0.4)
    ctx.push_group()
    x0, y0 = 300, 560
    rrect(ctx, x0, y0, 480, 700, 40)
    fs(ctx, '#1a1c22', 5, '#3a3e48')
    rrect(ctx, x0 + 40, y0 + 40, 400, 120, 12)
    fill(ctx, '#1f0a0c')
    taps = o.get('taps', [])
    n = sum(1 for tp in taps if u >= tp)
    _mono(ctx, ('8' * n)[-7:] if n else '0', x0 + 410, y0 + 130, 80, '#ff3b30', align='right')
    for r in range(4):
        for c in range(4):
            kx, ky = x0 + 50 + c * 100, y0 + 200 + r * 115
            lit = any(0 <= u - tp < 0.15 and (int(tp * 7) % 16) == r * 4 + c for tp in taps)
            rrect(ctx, kx, ky, 80, 90, 14)
            fs(ctx, '#ff8a5a' if lit else '#2e323c', 3, '#4a4f5a')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_sms(ctx, u, d, o):
    k = ease_out(u / 0.35) if u < d - 0.3 else ease_out((d - u) / 0.3)
    y = -260 + 330 * k
    rrect(ctx, 50, y, 980, 250, 34)
    fs(ctx, '#f7f7fa', 4, '#c0c4cc')
    rrect(ctx, 80, y + 30, 64, 64, 16)
    fill(ctx, '#3a8a4a')
    text(ctx, 'BANK', 112, y + 70, 20, '#ffffff')
    text(ctx, 'Bank · SMS', 170, y + 72, 32, '#6a6e78', bold=False, align='left')
    text(ctx, 'hozir', 1000, y + 72, 28, '#8a8e98', bold=False, align='right')
    text(ctx, "Kredit to'lovi muddati o'tdi: 1 450 000 so'm.", 80, y + 140, 38, '#15161b', align='left')
    text(ctx, 'Qarzdor: Rustamov Bekzod.', 80, y + 196, 40, '#c0201a', align='left')


NOTE_ITEMS = [("Hasan tog'a", "20 000 000", None),
              ("Kredit (Bekzod nomiga)", "30 000 000", None),
              ("Do'kon tovari (nasiya)", "20 000 000", None),
              ("Ziyod aka", "50 000 000", "oyiga 10%"),
              ("Kortej mashinasi: o'z jamg'armamdan", "", None)]


def ov_notebook(ctx, u, d, o):
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.55)
    x0, y0, w, h = 80, o.get('y', 560), 920, 900
    ctx.save()
    ctx.translate(W / 2, y0 + h / 2)
    ctx.rotate(-0.02)
    ctx.translate(-W / 2, -(y0 + h / 2))
    rrect(ctx, x0, y0, w, h, 10)
    fs(ctx, '#fbf6e6', 5, '#8a7a5a')
    for k in range(13):
        line(ctx, [(x0 + 20, y0 + 120 + k * 62), (x0 + w - 20, y0 + 120 + k * 62)], '#9fb3d6', 2.5)
    line(ctx, [(x0 + 110, y0 + 10), (x0 + 110, y0 + h - 10)], '#e08a8a', 3)
    for k in range(8):
        ell(ctx, x0 + 40, y0 + 80 + k * 105, 13, 13)
        fill(ctx, '#3a3438')
    _hand(ctx, "Qarzlar", x0 + 140, y0 + 90, 58, '#1e2a5a')
    step = o.get('step', 0.55)
    for i, (who, amt, note) in enumerate(NOTE_ITEMS):
        ti = 0.3 + i * step
        if u < ti:
            break
        k = clamp((u - ti) / 0.3)
        yy = y0 + 225 + i * 124
        col = '#1e2a5a' if i < 4 else '#6a6a6a'
        ctx.save()
        ctx.rectangle(x0, yy - 70, 140 + (w - 140) * k, 120)
        ctx.clip()
        if i < 4:
            _hand(ctx, who + ':', x0 + 140, yy, 44, col)
            _hand(ctx, amt, x0 + w - 40, yy, 50, col, align='right')
            if note:
                _hand(ctx, note, x0 + 400, yy, 44, '#c0201a')
        else:
            _hand(ctx, '(' + who + ')', x0 + 140, yy, 40, col)
        ctx.restore()
    hl = o.get('hl')
    if hl is not None and u >= hl:
        k = clamp((u - hl) / 0.4)
        yy = y0 + 225 + 3 * 124
        rrect(ctx, x0 + 120, yy - 62, (w - 140) * k, 136, 30)
        setc(ctx, '#e0302a')
        ctx.set_line_width(7)
        ctx.stroke()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


TABLE_ROWS = [("Hasan tog'a", "20 mln", "—", "yo'q"),
              ("Kredit (mebel)", "30 mln", "har oy", "HA"),
              ("Nasiya tovar", "20 mln", "bahorgacha", "yo'q"),
              ("Ziyod aka", "50 mln", "har oy", "HA")]


def ov_table(ctx, u, d, o):
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 0.5)
    x0, y0, w, h = 50, o.get('y', 380), 980, 860
    rrect(ctx, x0, y0, w, h, 8)
    fs(ctx, '#ffffff', 4, '#9a9a9a')
    cols = [x0 + 25, x0 + 320, x0 + 490, x0 + 775]
    heads = ["Kimdan", "Qancha", "Qachongacha", "Foizmi?"]
    k0 = clamp(u / 0.6)
    for xx in cols[1:]:
        line(ctx, [(xx - 14, y0 + 40), (xx - 14, y0 + 40 + 780 * k0)], '#1e2a5a', 3)
    line(ctx, [(x0 + 20, y0 + 150), (x0 + 20 + (w - 40) * k0, y0 + 150)], '#1e2a5a', 4)
    if u > 0.4:
        for xx, hd in zip(cols, heads):
            _hand(ctx, hd, xx, y0 + 115, 36, '#1e2a5a')
    step = o.get('step', 0.6)
    for i, row in enumerate(TABLE_ROWS):
        ti = 0.9 + i * step
        if u < ti:
            break
        k = clamp((u - ti) / 0.35)
        yy = y0 + 260 + i * 160
        ctx.save()
        ctx.rectangle(x0, yy - 70, (w) * k, 140)
        ctx.clip()
        for j, (xx, cell) in enumerate(zip(cols, row)):
            col = '#c0201a' if cell == 'HA' else '#1e2a5a'
            _hand(ctx, cell, xx, yy, 42 if cell == 'HA' else 38, col)
        ctx.restore()
        line(ctx, [(x0 + 20, yy + 55), (x0 + w - 20, yy + 55)], '#c9d2e6', 2)
    circ = o.get('circle')
    if circ is not None and u >= circ:
        for n, i in enumerate((1, 3)):
            k = clamp((u - circ - n * 0.45) / 0.45)
            if k <= 0:
                continue
            yy = y0 + 260 + i * 160 - 14
            ctx.save()
            ctx.translate(cols[3] + 40, yy)
            ctx.scale(1, 0.5)
            ctx.arc(0, 0, 100, -1.6, -1.6 + 2 * math.pi * k * 1.05)
            ctx.restore()
            setc(ctx, '#e0302a')
            ctx.set_line_width(7)
            ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_nur(ctx, u, d, o):
    a = _alpha(u, d, 0.6)
    ctx.push_group()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *core.hex2rgb('#0b1430'))
    g.add_color_stop_rgb(1, *core.hex2rgb('#1a2a5a'))
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    # soft light rays from the top
    for k in range(7):
        ang = -0.5 + k / 6 + math.sin(u * 0.3 + k) * 0.03
        ctx.move_to(W / 2, -100)
        ctx.line_to(W / 2 + math.sin(ang) * 2400 - 60, H)
        ctx.line_to(W / 2 + math.sin(ang) * 2400 + 60, H)
        ctx.close_path()
        fill(ctx, '#ffe6a0', 0.045)
    radial_glow(ctx, W / 2, 380, 520, '#ffe6a0', 0.18)
    # ornament star
    cx, cy = W / 2, 330
    for k in range(8):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(k * math.pi / 4)
        rrect(ctx, -34, -34, 68, 68, 4)
        ctx.restore()
        setc(ctx, '#e0b850', 0.8)
        ctx.set_line_width(3)
        ctx.stroke()
    text(ctx, o.get('label', ''), W / 2, 520, 38, '#e0b850', bold=False)
    lines_ = o['lines']
    y = o.get('y', 700)
    for i, (s, size, col, it) in enumerate(lines_):
        k = clamp((u - 0.4 - i * 0.25) / 0.6)
        ctx.save()
        ctx.select_font_face('Inter', cairo.FONT_SLANT_ITALIC if it else cairo.FONT_SLANT_NORMAL,
                             cairo.FONT_WEIGHT_BOLD if not it else cairo.FONT_WEIGHT_NORMAL)
        ctx.restore()
        for row in wrap(ctx, s, size, 900, bold=not it):
            ctx.push_group()
            if it:
                ctx.select_font_face('Inter', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL)
                ctx.set_font_size(size)
                ext = ctx.text_extents(row)
                ctx.move_to(W / 2 - ext.x_advance / 2, y)
                setc(ctx, col)
                ctx.show_text(row)
            else:
                text(ctx, row, W / 2, y, size, col)
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(k)
            y += size * 1.32
        y += size * 0.6
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_tip(ctx, u, d, o):
    a = _alpha(u, d, 0.3)
    k = ease_out(u / 0.4)
    ctx.push_group()
    y0 = o.get('y', 300) + (1 - k) * 80
    rrect(ctx, 50, y0, 980, 760, 36)
    fs(ctx, '#fff8e6', 6, '#e0a030')
    rrect(ctx, 50, y0, 980, 140, 36)
    fill(ctx, '#e0a030')
    ctx.rectangle(50, y0 + 100, 980, 40)
    fill(ctx, '#e0a030')
    text(ctx, o.get('title', "QARZ BO'LSA, BUGUN QILING:"), W / 2, y0 + 92, 50, '#2a1a00')
    items = o['items']
    y = y0 + 230
    for i, it in enumerate(items):
        kk = clamp((u - 0.5 - i * 0.5) / 0.35)
        ctx.push_group()
        ell(ctx, 120, y - 14, 38, 38)
        fill(ctx, '#e0a030')
        text(ctx, str(i + 1), 120, y + 2, 44, '#2a1a00')
        rows = wrap(ctx, it, 44, 820)
        for j, r in enumerate(rows):
            text(ctx, r, 180, y + j * 56, 44, '#2a1a00', align='left')
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(kk)
        y += 56 * len(rows) + 90
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_chips(ctx, u, d, o):
    """steps that appear one by one at the top of the screen (domla's 3 steps)."""
    items = o['items']
    y = o.get('y', 160)
    for i, (t_i, s) in enumerate(items):
        if u < t_i:
            continue
        k = ease_out((u - t_i) / 0.35)
        a = clamp((d - u) / 0.3)
        ctx.push_group()
        x = 60 - (1 - k) * 200
        ctx.select_font_face('Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(40)
        tw = ctx.text_extents(s).x_advance
        rrect(ctx, x, y + i * 100 - 52, tw + 120, 80, 40)
        fs(ctx, '#fff8e6', 4, '#e0a030')
        ell(ctx, x + 42, y + i * 100 - 12, 28, 28)
        fill(ctx, '#e0a030')
        text(ctx, str(i + 1), x + 42, y + i * 100 + 2, 36, '#2a1a00')
        text(ctx, s, x + 90, y + i * 100 + 2, 40, '#2a1a00', align='left')
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(k * a)


def ov_caption(ctx, u, d, o):
    a = _alpha(u, d, 0.3)
    ctx.push_group()
    y = o.get('y', 200)
    ctx.select_font_face('Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(o.get('size', 46))
    tw = ctx.text_extents(o['text']).x_advance
    if o.get('box', True):
        rrect(ctx, W / 2 - tw / 2 - 40, y - 62, tw + 80, 90, 45)
        fill(ctx, '#000000', 0.55)
    text(ctx, o['text'], W / 2, y, o.get('size', 46), o.get('color', '#ffffff'))
    if o.get('sub'):
        text(ctx, o['sub'], W / 2, y + 80, o.get('sub_size', 40), o.get('sub_color', '#ffc94a'),
             outline='#000000', ow=6)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_title(ctx, u, d, o):
    a = _alpha(u, d, 0.35)
    ctx.push_group()
    rrect(ctx, 90, 150, 900, 250, 30)
    fill(ctx, '#000000', 0.55)
    text(ctx, 'ODAMLAR NIMA DEYDI', W / 2, 250, 72, '#ffffff', outline='#000000', ow=6)
    text(ctx, "1-qism · To'ydan keyingi ertalab", W / 2, 340, 44, '#ffc94a')
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_end(ctx, u, d, o):
    a = clamp(u / 0.5)
    ctx.push_group()
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#0d0b10', 0.86)
    text(ctx, 'DAVOMI BOR', W / 2, 760, 104, '#ffffff')
    text(ctx, 'Odamlar nima deydi · 2-qism', W / 2, 860, 44, '#ffc94a')
    y = 1060
    for s in ["Rustam aka yana foizga qarz oladimi?",
              "Sizning oilangizda ham to'ydan keyin",
              "shunday bo'lganmi? Izohda yozing"]:
        text(ctx, s, W / 2, y, 46, '#e8e8ee', bold=False)
        y += 66
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def ov_fallbook(ctx, u, d, o):
    """the gift notebook slipping from Gulnora's hand to the floor."""
    x0, y0, y1 = o['x'], o['y0'], o['y1']
    k = clamp(u / 0.55)
    y = y0 + (y1 - y0) * k * k
    rot = k * 1.4
    if k >= 1:
        rot = 1.4 + math.sin(min(1, (u - 0.55) / 0.2) * math.pi) * 0.05
    ctx.save()
    ctx.translate(x0 + k * 30, y)
    ctx.rotate(rot)
    rrect(ctx, -42, -56, 84, 112, 6)
    fs(ctx, '#7a2a35', 4)
    rrect(ctx, -30, -30, 60, 26, 3)
    fill(ctx, '#f3e3b5')
    ctx.restore()


def ov_tint(ctx, u, d, o):
    col, a = o.get('color', '#0a1030'), o.get('a', 0.35)
    if o.get('spot'):
        x, y, r = o['spot']
        g = cairo.RadialGradient(x, y, r * 0.25, x, y, r)
        rr, gg, bb = core.hex2rgb(col)
        g.add_color_stop_rgba(0, rr, gg, bb, 0)
        g.add_color_stop_rgba(1, rr, gg, bb, a)
        ctx.rectangle(0, 0, W, H)
        ctx.set_source(g)
        ctx.fill()
    else:
        ctx.rectangle(0, 0, W, H)
        fill(ctx, col, a)


def ov_flash(ctx, u, d, o):
    ctx.rectangle(0, 0, W, H)
    fill(ctx, o.get('color', '#ffffff'), clamp(1 - u / d) * o.get('a', 0.7))


def ov_fade(ctx, u, d, o):
    """fade from/to black: o.dir 'in' or 'out'."""
    k = clamp(u / d)
    ctx.rectangle(0, 0, W, H)
    fill(ctx, '#000000', 1 - k if o.get('dir', 'in') == 'in' else k)


OVERLAYS = {"counter": ov_counter, "calc": ov_calc, "sms": ov_sms, "notebook": ov_notebook, "table": ov_table,
            "nur": ov_nur, "tip": ov_tip, "chips": ov_chips, "caption": ov_caption, "title": ov_title,
            "end": ov_end, "fallbook": ov_fallbook, "tint": ov_tint, "flash": ov_flash, "fade": ov_fade}


# ---------------------------------------------------------------- episode with overlays + subtitle chunks
_orig_overlays = scm.Episode._overlays
_orig_init = scm.Episode.__init__


def _init(self, ep, chars):
    _orig_init(self, ep, chars)
    for sh in self.shots:
        ovs = []
        for o in sh.get('ov', []):
            o = dict(o)
            o['_t0'] = self.resolve(o.get('t0', sh['start']))
            o['_t1'] = self.resolve(o.get('t1', sh['end']))
            for key in ('extra_t', 'hl', 'circle', 'roll'):
                if isinstance(o.get(key), str):
                    o[key] = self.resolve(o[key]) - o['_t0']
            if 'items' in o and o['type'] == 'chips':
                o['items'] = [[self.resolve(a) - o['_t0'] if isinstance(a, str) else a, s] for a, s in o['items']]
            if 'taps' in o:
                o['taps'] = [self.resolve(x) - o['_t0'] if isinstance(x, str) else x for x in o['taps']]
            ovs.append(o)
        sh['_ov'] = ovs
    # subtitle chunks
    self._chunks = []
    for ln in self.line_list:
        if ln.get('nosub') or not ln.get('text'):
            continue
        parts = split_sub(ln['text'])
        tot = sum(len(p) for p in parts)
        t0 = ln['start']
        span = ln['end'] - ln['start']
        for p in parts:
            t1 = t0 + span * len(p) / tot
            self._chunks.append(dict(ln, text=p, start=t0, end=t1))
            t0 = t1


def split_sub(s, maxlen=78):
    if len(s) <= maxlen:
        return [s]
    import re
    sent = re.findall(r'[^.!?]+[.!?]*\s*', s)
    out, cur = [], ''
    for x in sent:
        if len(cur) + len(x) <= maxlen or not cur:
            cur += x
        else:
            out.append(cur.strip())
            cur = x
    if cur:
        out.append(cur.strip())
    res = []
    for p in out:
        if len(p) > maxlen + 15:
            ws = p.split(' ')
            half = len(p) / 2
            acc, a = '', []
            for w_ in ws:
                if len(acc) < half:
                    acc += w_ + ' '
                else:
                    a.append(w_)
            res += [acc.strip(), ' '.join(a)]
        else:
            res.append(p)
    return res


def _active_line(self, t):
    for ln in self._chunks:
        if ln['start'] <= t < ln['end']:
            return ln
    return None


def _overlays(self, ctx, t, sh, ow=W, oh=H):
    for o in sh.get('_ov', []):
        if o['_t0'] <= t < o['_t1'] or (o.get('hold_end') and t >= o['_t0']):
            OVERLAYS[o['type']](ctx, t - o['_t0'], o['_t1'] - o['_t0'], o)
    _orig_overlays(self, ctx, t, sh, ow, oh)


NAMES = {'narrator': ('Bekzod (ichki ovoz)', '#ffd98a'), 'bekzod': ('Bekzod', '#9ad0ff'),
         'madina': ('Madina', '#a7d3f2'), 'rustam': ('Rustam aka', '#ffb35a'), 'gulnora': ('Gulnora opa', '#7fe0b0'),
         'shahzoda': ('Shahzoda', '#d0b8ff'), 'buvi': ('Saodat buvi', '#ffe9a0'),
         'domla': ('Abdulloh domla', '#8fd8ff'), 'ziyod': ('Ziyod aka', '#ff7a6a')}


def _subtitle(self, ln, t, ow=W, oh=H):
    pass


def _subtitle_draw(self, ctx, ln, t, ow=W, oh=H):
    size = 48
    bw = ow - 100
    bx = (ow - bw) / 2
    lines = wrap(ctx, ln['text'], size, bw - 70)
    h = len(lines) * 62 + 40
    y0 = self.ep.get('subtitle_y', 1590)
    a = clamp(min(t - ln['start'], ln['end'] - t) / 0.1)
    rrect(ctx, bx, y0, bw, h, 26)
    fill(ctx, '#000000', 0.6 * a)
    spk = ln['speaker']
    name, col = NAMES.get(spk, (None, '#ffffff'))
    if name:
        ctx.push_group()
        text(ctx, name, bx + 36, y0 - 14, 36, col, align='left', outline='#000000', ow=7)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
    for i, s in enumerate(lines):
        ctx.push_group()
        text(ctx, s, ow / 2, y0 + 66 + i * 62, size, '#fff6d8' if spk == 'narrator' else '#ffffff',
             outline='#000000', ow=7)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)


_orig_state = scm.Episode.actor_state


def _actor_state(self, a, tl, t):
    st = _orig_state(self, a, tl, t)
    st['floor'] = a.get('floor', False)
    return st


scm.Episode.actor_state = _actor_state
scm.Episode.__init__ = _init
scm.Episode.active_line = _active_line
scm.Episode._overlays = _overlays
scm.Episode._subtitle = _subtitle_draw
