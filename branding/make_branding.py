"""Channel branding: banners (2560x1440) and profile pictures (800x800) for both channels.

python3 branding/make_branding.py   -> branding/out/banner_ko.png, banner_en.png, profile.png, preview_*.png
YouTube banner safe area (visible on every device): center 1546x423.
"""
import math, os, random
import cairocffi as cairo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "branding", "out")
os.makedirs(OUT, exist_ok=True)
FONT = "Noto Sans CJK KR"
BG = (0.055, 0.067, 0.086)
C = {"white": (1, 1, 1), "muted": (0.62, 0.66, 0.72), "red": (1.0, 0.36, 0.37), "green": (0.17, 0.83, 0.49),
     "yellow": (1.0, 0.77, 0.19), "orange": (0.97, 0.58, 0.10), "dim": (0.20, 0.23, 0.28), "blue": (0.35, 0.62, 1.0)}
AV = cairo.ImageSurface.create_from_png(os.path.join(ROOT, "assets", "avatar.png"))

W, H = 2560, 1440
SX, SY, SW, SH = (W - 1546) // 2, (H - 423) // 2, 1546, 423   # safe area

TXT = {
    "ko": {"name": "케빈의 투자검증소", "tag": "감이 아니라, 데이터로.",
           "sub": "유명한 투자 규칙, 실제 데이터로 검증합니다",
           "stamps": [("통과", "green", "check"), ("실패", "red", "x"), ("조건부", "yellow", "tri")],
           "sched": "격일 저녁 8시 · 새 검증 쇼츠"},
    "en": {"name": "Kevin's Data Lab", "tag": "Not gut feel. Data.",
           "sub": "Popular investing rules, tested on real data",
           "stamps": [("PASSED", "green", "check"), ("FAILED", "red", "x"), ("IT DEPENDS", "yellow", "tri")],
           "sched": "A new test every 2 days · Shorts"},
}


def font(c, size, bold=True):
    c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)


def text(c, s, x, y, size, color, bold=True, maxw=None):
    font(c, size, bold)
    adv = c.text_extents(s)[4]
    if maxw and adv > maxw:
        size *= maxw / adv; font(c, size, bold); adv = c.text_extents(s)[4]
    c.set_source_rgb(*C[color]); c.move_to(x, y); c.show_text(s)
    return adv


def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()


def avatar(c, cx, cy, r, ring=8):
    c.save(); c.arc(cx, cy, r + ring, 0, 2 * math.pi); c.set_source_rgb(*C["yellow"]); c.fill()
    c.arc(cx, cy, r, 0, 2 * math.pi); c.clip()
    c.translate(cx - r, cy - r); k = 2 * r / AV.get_width(); c.scale(k, k)
    c.set_source_surface(AV, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()


def background(c):
    c.set_source_rgb(*BG); c.paint()
    # soft glow behind the safe area
    g = cairo.RadialGradient(W / 2, H / 2, 50, W / 2, H / 2, 1300)
    g.add_color_stop_rgba(0, 0.35, 0.62, 1.0, 0.10); g.add_color_stop_rgba(1, 0.35, 0.62, 1.0, 0)
    c.set_source(g); c.paint()
    # faint grid
    c.set_line_width(1.5); c.set_source_rgba(1, 1, 1, 0.035)
    for x in range(0, W + 1, 80):
        c.move_to(x, 0); c.line_to(x, H)
    for y in range(0, H + 1, 80):
        c.move_to(0, y); c.line_to(W, y)
    c.stroke()
    # price-like line + its moving average, across the full width (seen on desktop/TV)
    random.seed(7); n = 260; p = [0.0]
    for i in range(n - 1):
        p.append(p[-1] + random.gauss(0.012, 0.11))
    lo, hi = min(p), max(p)
    ys = [H * 0.86 - (v - lo) / (hi - lo) * H * 0.70 for v in p]
    xs = [W * i / (n - 1) for i in range(n)]
    ma = [sum(ys[max(0, i - 25):i + 1]) / len(ys[max(0, i - 25):i + 1]) for i in range(n)]
    for series, colr, a, lw in ((ys, "green", 0.16, 5), (ma, "yellow", 0.14, 4)):
        c.set_source_rgba(*C[colr], a); c.set_line_width(lw)
        c.move_to(xs[0], series[0])
        for x, y in zip(xs[1:], series[1:]):
            c.line_to(x, y)
        c.stroke()
    # darken the middle band so text stays crisp over the lines
    g = cairo.LinearGradient(0, SY - 160, 0, SY + SH + 160)
    for t, a in ((0, 0), (0.25, 0.75), (0.75, 0.75), (1, 0)):
        g.add_color_stop_rgba(t, *BG, a)
    c.set_source(g); c.rectangle(0, SY - 160, W, SH + 320); c.fill()


def icon(c, kind, x, y, colr):
    c.save(); c.set_source_rgb(*C[colr]); c.set_line_width(5.5)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == "check":
        c.move_to(x + 2, y + 1); c.line_to(x + 10, y + 10); c.line_to(x + 26, y - 10)
    elif kind == "x":
        c.move_to(x + 3, y - 11); c.line_to(x + 23, y + 11); c.move_to(x + 23, y - 11); c.line_to(x + 3, y + 11)
    else:
        c.move_to(x + 13, y - 12); c.line_to(x + 26, y + 11); c.line_to(x, y + 11); c.close_path()
    c.stroke(); c.restore()


def banner(lang):
    T = TXT[lang]
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    background(c)
    r = 160; cx = SX + 20 + r; cy = H / 2
    avatar(c, cx, cy, r, ring=9)
    x0 = cx + r + 70; maxw = SX + SW - x0 - 10
    text(c, T["name"], x0, SY + 118, 112, "white", maxw=maxw)
    text(c, T["tag"], x0, SY + 194, 60, "yellow", maxw=maxw)
    text(c, T["sub"], x0, SY + 254, 38, "muted", bold=False, maxw=maxw)
    # verdict chips — the channel's signature
    x, y, h = x0, SY + 280, 62
    for lab, colr, ic in T["stamps"]:
        font(c, 34, True); w = c.text_extents(lab)[4] + 48 + 38
        rrect(c, x, y, w, h, 14); c.set_source_rgba(*C[colr], 0.14); c.fill_preserve()
        c.set_source_rgb(*C[colr]); c.set_line_width(3.5); c.stroke()
        icon(c, ic, x + 24, y + h / 2, colr)
        text(c, lab, x + 24 + 38, y + 44, 34, colr)
        x += w + 18
    text(c, T["sched"], x0, SY + 396, 31, "muted", bold=False, maxw=maxw)
    path = os.path.join(OUT, f"banner_{lang}.png"); s.write_to_png(path)
    return path


def profile():
    S = 800
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, S, S); c = cairo.Context(s)
    c.set_source_rgb(*BG); c.paint()
    g = cairo.RadialGradient(S / 2, S / 2, 100, S / 2, S / 2, 560)
    g.add_color_stop_rgba(0, 1.0, 0.77, 0.19, 0.18); g.add_color_stop_rgba(1, 1.0, 0.77, 0.19, 0)
    c.set_source(g); c.paint()
    avatar(c, S / 2, S / 2, 362, ring=14)
    path = os.path.join(OUT, "profile.png"); s.write_to_png(path)
    return path


if __name__ == "__main__":
    for p in (banner("ko"), banner("en"), profile()):
        print(p)
