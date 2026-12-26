"""Kevin's Data Lab — long-form (landscape 1920x1080) renderer. Reuses the shorts pipeline in kdl.py.

python3 engine/kdl_long.py stills long/lpNN/ko.json   -> long/lpNN/stills_ko/*.png
python3 engine/kdl_long.py render long/lpNN/ko.json   -> long/lpNN/ko.mp4 (needs vo_ko/<scene id>.mp3)
python3 engine/kdl_long.py thumb  long/lpNN/ko.json   -> long/lpNN/thumb_ko.png (1280x720, from spec["thumb"])

Scene types: hook, chapter, bullets, bars, line, dots, stamp, board, (end is automatic).
Every scene may set "chapter" (shown top-right, carried forward to following scenes).
"""
import math, os, sys
import kdl
from kdl import C, col, prog, rrect, fmt, BRAND, VCOL, FONT, BG, cairo

W, H = 1920, 1080
kdl.W, kdl.H = W, H


def T(c, s, x, y, size, color="white", weight="bold", align="center", alpha=1.0, dy=0.0, maxw=1700):
    return kdl.text(c, s, x, y, size, color, weight, align, alpha, dy, maxw)


def pop(c, t, start, s, x, y, size, color="white", align="center", maxw=1700):
    p = prog(t, start, 0.45); T(c, s, x, y, size, color, "bold", align, alpha=p, dy=(1 - p) * 30, maxw=maxw)


def avatar(c, cx, cy, r, alpha=1.0):
    kdl.avatar(c, cx, cy, r, alpha)


def header(c, spec, sc):
    c.set_source_rgb(*BG); c.paint()
    b = BRAND[spec["lang"]]
    avatar(c, 96, 76, 24)
    w = T(c, b["name"], 136, 88, 30, "white", "bold", "left")
    if spec.get("series"):
        T(c, "  ·  " + spec["series"], 136 + w, 88, 30, "muted", "normal", "left")
    ch = sc.get("_chapter")
    if ch:
        c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(28); tw = c.text_extents(ch)[4]
        rrect(c, W - 72 - tw - 44, 50, tw + 44, 52, 26); c.set_source_rgb(*C["dim"]); c.fill()
        T(c, ch, W - 72 - tw / 2 - 22, 86, 28, "muted")


# ---------------- scenes ----------------
def s_hook(c, t, spec, sc):
    """lines:[{t,color,size}], big:{value,prefix,suffix,decimals,color,size}, captions:[str]"""
    header(c, spec, sc); y = sc.get("y", 330); st = 0; ti, t = t, t + 9  # lines and big are fully drawn on frame 0
    for i, ln in enumerate(sc.get("lines", [])):
        pop(c, t, 0.35 * i, ln["t"], W / 2, y, ln.get("size", 84), ln.get("color", "white")); y += ln.get("size", 84) * 1.35
    st = 0.35 * len(sc.get("lines", []))
    b = sc.get("big")
    if b and "text" in b:
        st += 0.3; pop(c, t, st, b["text"], W / 2, y + 150, b.get("size", 130), b.get("color", "yellow")); y += 220; st += 0.6
    elif b:
        st += 0.3; v = b["value"] * prog(t, st, 1.3)
        T(c, b.get("display") if (b.get("display") and prog(t, st, 1.3) > 0.97) else fmt(v, b), W / 2, y + 190, b.get("size", 200), b.get("color", "yellow"), alpha=prog(t, st - 0.1, 0.3))
        y += 270; st += 0.6
    t = ti; st = 1.2
    for i, cap in enumerate(sc.get("captions", [])):
        T(c, cap, W / 2, y + 40 + i * 64, 46 if i == 0 else 38, "muted", "normal", alpha=prog(t, st + 0.3 * i, 0.4))
    chips = sc.get("chips")
    if chips:
        c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44)
        ws = [c.text_extents(x[0])[4] + 64 for x in chips]; x = (W - (sum(ws) + 28 * (len(ws) - 1))) / 2
        yy = y + 30 + 64 * len(sc.get("captions", []))
        for i, ((txt, colr), w) in enumerate(zip(chips, ws)):
            a = prog(t, float(sc.get("chip_at", [0.2, 0.5, 0.8])[i]) if sc.get("chip_at") else st + 0.3 * i, 0.4)
            rrect(c, x, yy, w, 84, 18); c.set_source_rgba(*C[colr], .16 * a); c.fill_preserve(); c.set_source_rgba(*C[colr], a); c.set_line_width(4); c.stroke()
            T(c, txt, x + w / 2, yy + 58, 44, colr, alpha=a); x += w + 28


def hl_at(t, base, sc, i):
    """0..1 pulse if bar i is being spoken about now (sc['hl'] from engine/hl.py: fractions of scene time)."""
    f = t / base; best = 0.0
    for h in sc.get("hl", []):
        if h["i"] == i and h["f0"] - 0.01 <= f <= h["f1"]:
            u = (f - h["f0"]) / max(1e-6, h["f1"] - h["f0"]); best = max(best, math.sin(math.pi * min(1, max(0, u))) ** 0.6)
    return best


def hl_any(t, base, sc):
    f = t / base
    return any(h["f0"] - 0.01 <= f <= h["f1"] for h in sc.get("hl", []))


def s_chapter(c, t, spec, sc):
    """num ("1부"), title, sub"""
    header(c, spec, sc)
    a = prog(t, 0, 0.5)
    c.set_source_rgba(*C["yellow"], a); c.rectangle(W / 2 - 60, 380, 120 * prog(t, 0.1, 0.6), 8); c.fill()
    pop(c, t, 0.1, sc.get("num", ""), W / 2, 330, 48, "yellow")
    pop(c, t, 0.35, sc["title"], W / 2, 540, 108, "white")
    T(c, sc.get("sub", ""), W / 2, 640, 46, "muted", "normal", alpha=prog(t, 0.8))


def s_bullets(c, t, spec, sc):
    """title, items:[{t, sub?, color?}], note"""
    header(c, spec, sc); pop(c, t, 0, sc["title"], W / 2, 220, 70)
    items = sc["items"]; y = 330; gap = min(150, 560 / max(1, len(items)))
    for i, it in enumerate(items):
        a = prog(t, 0.6 + 0.7 * i, 0.5); x = 300
        c.arc(x, y + 32 - 16, 14, 0, 2 * math.pi); c.set_source_rgba(*col(it.get("color", "yellow")), a); c.fill()
        T(c, it["t"], x + 44, y + 32, 52, "white", "bold", "left", alpha=a, dy=(1 - a) * 20, maxw=1320)
        if it.get("sub"):
            T(c, it["sub"], x + 44, y + 86, 36, "muted", "normal", "left", alpha=a, maxw=1320)
        y += gap
    T(c, sc.get("note", ""), W / 2, 980, 40, sc.get("note_color", "yellow"), alpha=prog(t, 0.8 + 0.7 * len(items)))


def s_bars(c, t, spec, sc):
    """title, sub, bars:[{label,value,color,display?,prefix,suffix,decimals}], baseline?, result, result_color, detail"""
    header(c, spec, sc); pop(c, t, 0, sc["title"], W / 2, 210, 66)
    T(c, sc.get("sub", ""), W / 2, 272, 38, "muted", "normal", alpha=prog(t, 0.3))
    bars = sc["bars"]; n = len(bars); base_y, top = 745, 360
    vals = [abs(b["value"]) for b in bars]
    vmax = max(vals + [sc.get("baseline", {}).get("value", 0)]) * 1.12 or 1
    scale = (base_y - top) / vmax; a = prog(t, 0.5)
    span = min(1500, 330 * n); bw = min(240, span / n - 60); gap = (span - bw * n) / max(1, n - 1) if n > 1 else 0
    x0 = (W - span) / 2 if n > 1 else (W - bw) / 2
    c.set_source_rgba(*C["dim"], a); c.rectangle((W - span) / 2 - 40, base_y, span + 80, 3); c.fill()
    if "baseline" in sc:
        ly = base_y - sc["baseline"]["value"] * scale
        c.set_source_rgba(*C["white"], .55 * a); c.set_line_width(3); c.set_dash([16, 12]); c.move_to((W - span) / 2 - 40, ly); c.line_to((W + span) / 2 + 40, ly); c.stroke(); c.set_dash([])
        T(c, sc["baseline"]["label"], (W - span) / 2 - 40, ly - 14, 30, "white", "normal", "left", alpha=a)
    anyh = hl_any(t, 6.4, sc)
    for i, b in enumerate(bars):
        x = x0 + i * (bw + gap); p = prog(t, 0.8 + i * 0.3, 0.9); h = abs(b["value"]) * scale * p
        g = hl_at(t, 6.4, sc, i); dimk = 0.45 if (anyh and g < 0.05) else 1.0
        if h > 1:
            if g > 0:
                rrect(c, x - 10 * g, base_y - h - 10 * g, bw + 20 * g, h + 10 * g, 18); c.set_source_rgba(*col(b.get("color", "blue")), 0.35 * g); c.fill()
            rrect(c, x, base_y - h, bw, h, 14); c.set_source_rgba(*col(b.get("color", "blue")), dimk); c.fill()
            if g > 0:
                rrect(c, x, base_y - h, bw, h, 14); c.set_source_rgba(1, 1, 1, 0.9 * g); c.set_line_width(5); c.stroke()
        disp = b.get("display") or fmt(b["value"], b)
        T(c, disp if p > 0.97 else fmt(b["value"] * p, b), x + bw / 2, base_y - h - 22 - 8 * g, 44 * (1 + 0.3 * g), "white", alpha=prog(t, 1.0 + i * .3) * (0.55 if dimk < 1 else 1), maxw=bw + 90)
        for j, ln in enumerate(b["label"].split("\n")):
            T(c, ln, x + bw / 2, base_y + 52 + j * 40, 38 if j == 0 else 30, "muted", alpha=a, maxw=bw + 90)
    T(c, sc.get("result", ""), W / 2, 950, 64, sc.get("result_color", "yellow"), alpha=prog(t, 2.6))
    T(c, sc.get("detail", ""), W / 2, 1022, 38, "white", "normal", alpha=prog(t, 3.1))


def s_line(c, t, spec, sc):
    """title, sub, x:[labels], series:[{label,color,values}], log:bool, ticks:[values], tick_fmt, marks:[{i,text,color}], result, result_color"""
    header(c, spec, sc); pop(c, t, 0, sc["title"], W / 2, 210, 62)
    T(c, sc.get("sub", ""), W / 2, 268, 36, "muted", "normal", alpha=prog(t, 0.3))
    L, R, Tp, B = 230, W - 330, 330, 850
    xs = sc["x"]; n = len(xs); lg = sc.get("log", False)
    allv = [v for s in sc["series"] for v in s["values"]]
    f = (lambda v: math.log10(v)) if lg else (lambda v: v)
    lo, hi = sc.get("ymin", min(allv)), sc.get("ymax", max(allv)); flo, fhi = f(lo), f(hi)
    Y = lambda v: B - (f(v) - flo) / (fhi - flo) * (B - Tp)
    X = lambda i: L + i / (n - 1) * (R - L)
    a = prog(t, 0.4)
    c.set_line_width(1.5)
    for tv in sc.get("ticks", []):
        y = Y(tv); c.set_source_rgba(1, 1, 1, 0.08 * a); c.move_to(L, y); c.line_to(R, y); c.stroke()
        T(c, sc.get("tick_fmt", "{v:,.0f}").format(v=tv), L - 20, y + 12, 30, "muted", "normal", "right", alpha=a)
    step = max(1, (n - 1) // sc.get("xn", 6))
    for i in range(0, n, step):
        T(c, str(xs[i]), X(i), B + 50, 30, "muted", "normal", alpha=a)
    p = prog(t, 0.8, 3.2); k = max(1, int(1 + p * (n - 1)))
    ends = sorted(sc["series"], key=lambda s: Y(s["values"][-1])); last = -1e9
    for s in ends:  # keep end labels at least 95px apart
        s["_ly"] = max(Y(s["values"][-1]), last + 95); last = s["_ly"]
    for s in sc["series"]:
        c.set_source_rgb(*col(s["color"])); c.set_line_width(s.get("w", 6)); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(X(0), Y(s["values"][0]))
        for i in range(1, k): c.line_to(X(i), Y(s["values"][i]))
        c.stroke()
        if p > 0.98:
            yv = s["_ly"]; al = prog(t, 4.0)
            T(c, s["label"], R + 24, yv + 12, 34, s["color"], "bold", "left", alpha=al, maxw=300)
            if s.get("end"): T(c, s["end"], R + 24, yv + 54, 30, "white", "normal", "left", alpha=al, maxw=300)
    for j, m in enumerate(sc.get("marks", [])):
        i = m["i"]
        if i >= k: continue
        al = prog(t, 0.8 + 3.2 * i / (n - 1), 0.4); x = X(i)
        c.set_source_rgba(*col(m.get("color", "red")), 0.7 * al); c.set_line_width(2); c.set_dash([8, 8]); c.move_to(x, Tp); c.line_to(x, B); c.stroke(); c.set_dash([])
        T(c, m["text"], x, Tp - 14 + (j % 2) * 44, 30, m.get("color", "red"), alpha=al, maxw=420)
    T(c, sc.get("result", ""), W / 2, 1000, 56, sc.get("result_color", "yellow"), alpha=prog(t, 4.4))


def s_dots(c, t, spec, sc):
    """title, sub, red (count of 100), result, detail, good_color, bad_color"""
    header(c, spec, sc); pop(c, t, 0, sc["title"], W / 2, 210, 66)
    T(c, sc.get("sub", ""), W / 2, 272, 38, "muted", "normal", alpha=prog(t, 0.3))
    shown = int(100 * prog(t, 0.7, 1.6)); red = sc["red"]
    good, bad = col(sc.get("good_color", "green")), col(sc.get("bad_color", "red"))
    for i in range(100):
        r, k = divmod(i, 20); cx = W / 2 - 19 * 34 + k * 68; cy = 380 + r * 68; on = i < shown
        c.arc(cx, cy, 25, 0, 2 * math.pi); c.set_source_rgba(*((bad if i < red else good) if on else C["dim"]), 1 if on else .6); c.fill()
    T(c, sc.get("result", ""), W / 2, 820, 72, sc.get("result_color", "green"), alpha=prog(t, 2.5))
    T(c, sc.get("detail", ""), W / 2, 900, 42, "white", "normal", alpha=prog(t, 3.2))


def s_stamp(c, t, spec, sc):
    """verdict: fail|pass|cond, strategy, reason"""
    header(c, spec, sc); b = BRAND[spec["lang"]]; color = C[VCOL[sc["verdict"]]]; word = b["v"][sc["verdict"]]; imp = sc.get("_impact", 0.9)
    T(c, b["verdict"], W / 2, 250, 52, "muted", alpha=prog(t, 0, .3))
    p = kdl.ease((t - (imp - 0.2)) / 0.2)
    if p > 0:
        sh = math.sin(t * 90) * 8 * max(0, 1 - (t - imp) / .25) if t > imp else 0
        c.save(); c.translate(W / 2 + sh, 520); c.rotate(math.radians(-7)); s = 2.2 - 1.2 * p; c.scale(s, s); a = min(1, p * 1.4)
        c.set_line_width(14); rrect(c, -300, -140, 600, 280, 34); c.set_source_rgba(*color, a); c.stroke()
        c.set_line_width(5); rrect(c, -272, -112, 544, 224, 22); c.set_source_rgba(*color, a * .8); c.stroke()
        c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); fs = 140; c.set_font_size(fs); w = c.text_extents(word)[4]; m, g = 76, 24
        if m + g + w > 480: fs = 140 * (480 - m - g) / w; c.set_font_size(fs); w = c.text_extents(word)[4]
        x0 = -(m + g + w) / 2; c.set_source_rgba(*color, a); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if sc["verdict"] == "fail": c.move_to(x0, -38); c.line_to(x0 + m, 38); c.move_to(x0 + m, -38); c.line_to(x0, 38)
        elif sc["verdict"] == "pass": c.move_to(x0, 0); c.line_to(x0 + m * .4, 36); c.line_to(x0 + m, -40)
        else: c.move_to(x0 + m / 2, -40); c.line_to(x0 + m, 38); c.line_to(x0, 38); c.close_path()
        c.stroke(); c.move_to(x0 + m + g, fs * .36); c.show_text(word); c.restore()
    T(c, sc.get("strategy", ""), W / 2, 830, 52, "white", alpha=prog(t, imp + .3))
    T(c, sc.get("reason", ""), W / 2, 905, 38, "muted", "normal", alpha=prog(t, imp + .5))


def s_board(c, t, spec, sc):
    """title, rows:[{rule, verdict, note}], cta:[{t,color}], disclaimer:[str]"""
    header(c, spec, sc); pop(c, t, 0, sc["title"], W / 2, 200, 64)
    b = BRAND[spec["lang"]]; rows = sc["rows"]; y = 270; rh = 128
    for i, r in enumerate(rows):
        a = prog(t, 0.5 + 0.6 * i, 0.4); x = 260; w = W - 520
        rrect(c, x, y, w, rh - 22, 22); c.set_source_rgba(*C["dim"], a * 0.7); c.fill()
        T(c, r["rule"], x + 40, y + 50, 44, "white", "bold", "left", alpha=a, maxw=860)
        T(c, r.get("note", ""), x + 40, y + 88, 30, "muted", "normal", "left", alpha=a, maxw=860)
        vc = VCOL[r["verdict"]]; word = b["v"][r["verdict"]]
        c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44); tw = c.text_extents(word)[4]
        bx = x + w - 40 - tw - 50
        rrect(c, bx, y + 22, tw + 50, 64, 14); c.set_source_rgba(*C[vc], 0.16 * a); c.fill_preserve(); c.set_source_rgba(*C[vc], a); c.set_line_width(4); c.stroke()
        T(c, word, bx + (tw + 50) / 2, y + 70, 44, vc, alpha=a)
        y += rh
    st = 0.5 + 0.6 * len(rows) + 0.4
    for i, ln in enumerate(sc.get("cta", [])):
        T(c, ln["t"], W / 2, y + 50 + 62 * i, 44, ln.get("color", "white"), alpha=prog(t, st + .4 * i))
    for i, ln in enumerate(sc.get("disclaimer", [])):
        T(c, ln, W / 2, 1010 + 34 * i, 26, "muted", "normal", alpha=prog(t, st + 1))


def s_end(c, t, spec, sc):
    c.set_source_rgb(*BG); c.paint(); b = BRAND[spec["lang"]]; p = prog(t, .05, .45)
    avatar(c, W / 2, 400 + (1 - p) * 30, 170 * (.8 + .2 * p), alpha=p)
    T(c, b["name"], W / 2, 700, 92, alpha=prog(t, .3, .4)); T(c, b["tag"], W / 2, 785, 46, "yellow", alpha=prog(t, .6, .4))
    T(c, b["sub"], W / 2, 870, 38, "muted", "normal", alpha=prog(t, .9, .4))


kdl.SCENES.clear()
kdl.SCENES.update({"hook": (5.0, s_hook), "chapter": (3.6, s_chapter), "bullets": (6.0, s_bullets), "bars": (6.4, s_bars),
                   "line": (7.0, s_line), "dots": (6.6, s_dots), "stamp": (None, s_stamp), "board": (7.4, s_board), "end": (None, s_end)})

_load = kdl.load


def load(path):
    spec, scenes, d = _load(path); ch = None
    for sc in scenes:
        ch = sc.get("chapter", ch); sc["_chapter"] = ch if sc["type"] not in ("end",) else None
    return spec, scenes, d


kdl.load = load


def thumb(path):
    """spec["thumb"] = {lines:[{t,color,size}], chips:[[text,color]], big:{t,color}}"""
    spec, scenes, d = load(path); th = spec["thumb"]
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_rgb(*BG); c.paint()
    g = cairo.RadialGradient(W * 0.72, H * 0.5, 50, W * 0.72, H * 0.5, 900); g.add_color_stop_rgba(0, 1, .77, .19, .16); g.add_color_stop_rgba(1, 1, .77, .19, 0)
    c.set_source(g); c.paint()
    avatar(c, W - 330, H / 2 + 40, 250)
    y = 250
    for ln in th["lines"]:
        T(c, ln["t"], 110, y, ln.get("size", 150), ln.get("color", "white"), "bold", "left", maxw=1250); y += ln.get("size", 150) * 1.18
    x = 110; y += 10
    for txt, colr in th.get("chips", []):
        c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(64); w = c.text_extents(txt)[4] + 60
        rrect(c, x, y, w, 100, 20); c.set_source_rgba(*C[colr], .18); c.fill_preserve(); c.set_source_rgb(*C[colr]); c.set_line_width(6); c.stroke()
        T(c, txt, x + w / 2, y + 72, 64, colr); x += w + 28
    out = os.path.join(d, f"thumb_{spec['lang']}.png"); small = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720); cc = cairo.Context(small)
    cc.scale(1280 / W, 720 / H); cc.set_source_surface(s, 0, 0); cc.get_source().set_filter(cairo.FILTER_BEST); cc.paint(); small.write_to_png(out); print(out)


if __name__ == "__main__":
    {"stills": kdl.stills, "render": kdl.render, "thumb": thumb}[sys.argv[1]](sys.argv[2])
