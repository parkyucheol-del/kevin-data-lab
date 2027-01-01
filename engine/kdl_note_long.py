"""Kevin's Data Lab — long-form (1920x1080) in the '실험 노트' look. Same spec as engine/kdl_long.py.

python3 engine/kdl_note_long.py stills long/lpNN/ko.json   -> long/lpNN/stills_ko/*.png
python3 engine/kdl_note_long.py render long/lpNN/ko.json   -> long/lpNN/ko.mp4
python3 engine/kdl_note_long.py thumb  long/lpNN/ko.json   -> long/lpNN/thumb_ko.png (1280x720)

Scene types and fields are kdl_long's (hook, chapter, bullets, bars, line, dots, stamp, board; end is automatic).
Hand marks work as in kdl_note.py ("marks" with a "type"); in a line scene, entries with "i" stay the dated event lines.
"hl" from engine/hl.py (word timestamps) draws a red marker loop around a bar's value the moment the voice says it.
Targets for marks: lines0.., big, caption0.. (hook) · title, sub, result, detail, note · value0.., label0.. (bars) ·
item0.. (bullets) · row0.. (board) · strategy, reason (stamp).
"""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kdl_note as N  # noqa: E402  registers the bundled fonts, loads kdl
import kdl  # noqa: E402
import kdl_long as L  # noqa: E402  sets kdl.W/H to 1920x1080, adds chapter carry-over to kdl.load
from kdl import cairo, prog, ease, fmt  # noqa: E402
from kdl_note import (T, C, BC, INK, MUTE, RED, BLUE, marker, stroke, wob, subdiv, loop, hand_rect, hatch, tape, sticker, marks,  # noqa: E402
                      font, numfont, seed, LBL)

W, H = 1920, 1080
_bg = None; _keep = []


def paper(c):
    global _bg
    if _bg is None:
        _bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); g = cairo.Context(_bg)
        img = cairo.ImageSurface.create_from_png(os.path.join(N.NOTE, "paper.png"))  # 1080x1920, turned on its side
        g.save(); g.translate(0, H); g.rotate(-math.pi / 2); g.set_source_surface(img, 0, 0); g.paint(); g.restore()
        for i, x in enumerate(range(0, W + 1, 54)):
            g.set_source_rgba(0.35, 0.47, 0.67, 0.12 if i % 5 else 0.2); g.set_line_width(1 if i % 5 else 2); g.move_to(x, 0); g.line_to(x, H); g.stroke()
        for i, y in enumerate(range(0, H + 1, 54)):
            g.set_source_rgba(0.35, 0.47, 0.67, 0.12 if i % 5 else 0.2); g.set_line_width(1 if i % 5 else 2); g.move_to(0, y); g.line_to(W, y); g.stroke()
    c.set_source_surface(_bg, 0, 0); c.paint()


def header(c, spec, sc):
    paper(c); lab = LBL[spec["lang"]]["lab"]
    s = lab + (f"  ·  {spec['series']}" if spec.get("series") else "")
    font(c, "mono", 30); w = c.text_extents(s)[4]
    tape(c, 150 + w / 2 + 40, 78, w + 80, 64, -1, seed(spec.get("ep"), "tape"))
    T(c, None, None, s, 190, 88, 30, "mono", INK, "left", rot=-1, maxw=None)
    sticker(c, 92, 82, 38, -8)
    ch = sc.get("_chapter")
    if ch:
        font(c, "xb", 30); tw = c.text_extents(ch)[4]
        tape(c, W - 90 - tw / 2, 80, tw + 70, 60, 2, seed(ch))
        T(c, None, None, ch, W - 90 - tw / 2, 90, 30, "xb", INK, rot=2, maxw=None)


def pop(c, sc, name, t, st, s, x, y, size, f="xb", color=INK, align="center", maxw=1700, hl=False):
    p = prog(t, st, 0.45)
    return T(c, sc, name, s, x, y, size, f, color, align, alpha=p, dy=(1 - p) * 26, maxw=maxw, hl=hl)


def due(sc, name, default, ahead=0.5):
    """Start time of a text/bar: its default, or earlier when a hand mark points at it before that (no underline under empty paper)."""
    ts = [N.at_of(m, sc) for m in sc.get("marks", []) if m.get("target") == name and "type" in m]
    return max(0.05, min([default] + [x - ahead for x in ts]))


def tape_chip(c, s, x, y, size, color, a, sd):
    font(c, "xb", size); w = c.text_extents(s)[4] + 64
    c.push_group(); tape(c, x + w / 2, y, w, size * 1.7, (-2, 1.5, -1)[sd % 3], sd)
    T(c, None, None, s, x + w / 2, y + size * 0.35, size, "xb", C(color) if color not in ("yellow", "blue") else (BLUE if color == "blue" else INK), maxw=None)
    c.pop_group_to_source(); c.paint_with_alpha(a); return w


# ---------------- scenes ----------------
def s_hook(c, t, spec, sc):
    header(c, spec, sc); y = sc.get("y", 330); ti, tt = t, t + 9  # lines and big are fully drawn on frame 0
    for i, ln in enumerate(sc.get("lines", [])):
        pop(c, sc, f"lines{i}", tt, 0.35 * i, ln["t"], W / 2, y, ln.get("size", 84), "xb", C(ln.get("color")), hl=ln.get("color") == "yellow"); y += ln.get("size", 84) * 1.35
    b = sc.get("big")
    if b and "text" in b:
        bb = T(c, sc, "big", b["text"], W / 2, y + 150, b.get("size", 130), "black", C(b.get("color", "yellow")), maxw=1700); y += 220
        if b.get("color", "yellow") == "yellow" and bb: marker(c, bb, prog(ti, 0.05, 0.4), seed(sc.get("id"), "big"))
    elif b:
        v = b["value"] * prog(tt, 0.3, 1.3)
        T(c, sc, "big", b.get("display") if b.get("display") else fmt(v, b), W / 2, y + 190, b.get("size", 200), "black", C(b.get("color", "yellow")), maxw=1700); y += 270
    st = sc.get("cap_at", 1.2)  # base clock (5 s spread over the scene)
    for i, cap in enumerate(sc.get("captions", [])):
        T(c, sc, f"caption{i}", cap, W / 2, y + 40 + i * 64, 44 if i == 0 else 36, "mono", MUTE, alpha=prog(ti, st + 0.3 * i, 0.4), maxw=1700)
    chips = sc.get("chips")
    if chips:
        font(c, "xb", 44); ws = [c.text_extents(x[0])[4] + 64 for x in chips]; x = (W - (sum(ws) + 30 * (len(ws) - 1))) / 2
        yy = y + 80 + 64 * len(sc.get("captions", []))
        for i, (txt, colr) in enumerate(chips):
            a = prog(ti, float(sc["chip_at"][i]) if sc.get("chip_at") else st + 0.3 * i, 0.4)
            x += tape_chip(c, txt, x, yy, 44, colr, a, i) + 30
    marks(c, ti, sc)


def s_chapter(c, t, spec, sc):
    header(c, spec, sc)
    T(c, sc, "num", sc.get("num", ""), W / 2, 380, 140, "pen", RED, alpha=prog(t, 0.1, 0.4), rot=-4, maxw=None)
    tb = pop(c, sc, "title", t, 0.35, sc["title"], W / 2, 560, 108, "black", INK)
    if tb: stroke(c, wob(subdiv([(tb["x"] - 10, 600), (tb["x"] + tb["w"] + 10, 594)], 80), 3, seed(sc.get("id"))), 9, RED, prog(t, 0.9, 0.5))
    T(c, sc, "sub", sc.get("sub", ""), W / 2, 690, 44, "mono", MUTE, alpha=prog(t, 1.0), maxw=1600)
    marks(c, t, sc)


def s_bullets(c, t, spec, sc):
    header(c, spec, sc); pop(c, sc, "title", t, 0, sc["title"], W / 2, 230, 70, "xb", INK)
    items = sc["items"]; y = 340; gap = min(150, 560 / max(1, len(items)))
    for i, it in enumerate(items):
        t0 = due(sc, f"item{i}", 0.6 + 0.7 * i, 0.3); a = prog(t, t0, 0.3); x = 300
        stroke(c, loop(x, y + 16, 16, 16, seed(sc.get("id"), i), 1.05, 30), 5, C(it.get("color", "red"), RED), prog(t, t0, 0.35))
        T(c, sc, f"item{i}", it["t"], x + 46, y + 32, 52, "xb", INK, "left", alpha=a, dy=(1 - a) * 20, maxw=1320)
        if it.get("sub"): T(c, None, None, it["sub"], x + 46, y + 84, 34, "mono", MUTE, "left", alpha=a, maxw=1320)
        y += gap
    T(c, sc, "note", sc.get("note", ""), W / 2, 985, 64, "pen", C(sc.get("note_color", "blue"), BLUE) if sc.get("note_color", "yellow") != "yellow" else BLUE,
      alpha=prog(t, due(sc, "note", 0.8 + 0.7 * len(items))), rot=-1.5, maxw=1700)
    marks(c, t, sc)


def spoken(t, base, sc, i):
    """Seconds since the voice first named bar i (from hl), or None."""
    for h in sc.get("hl", []):
        if h["i"] == i and t >= h["f0"] * base - 0.05: return t - h["f0"] * base
    return None


def s_bars(c, t, spec, sc):
    header(c, spec, sc); pop(c, sc, "title", t, 0, sc["title"], W / 2, 215, 66, "xb", INK)
    T(c, sc, "sub", sc.get("sub", ""), W / 2, 275, 36, "mono", MUTE, alpha=prog(t, 0.3), maxw=1700)
    bars = sc["bars"]; n = len(bars); base_y, top = 760, 380
    vmax = max([abs(b["value"]) for b in bars] + [sc.get("baseline", {}).get("value", 0)]) * 1.12 or 1
    scale = (base_y - top) / vmax; a = prog(t, 0.5)
    span = min(1500, 330 * n); bw = min(240, span / n - 60); gap = (span - bw * n) / max(1, n - 1) if n > 1 else 0
    x0 = (W - span) / 2 if n > 1 else (W - bw) / 2
    stroke(c, wob(subdiv([((W - span) / 2 - 50, base_y), ((W + span) / 2 + 50, base_y)], 80), 2, seed(sc.get("id"), "ax")), 5, INK, a)
    if "baseline" in sc:
        ly = base_y - sc["baseline"]["value"] * scale; c.set_dash([16, 12])
        stroke(c, [((W - span) / 2 - 40, ly), ((W + span) / 2 + 40, ly)], 3, INK, alpha=0.55 * a); c.set_dash([])
        T(c, sc, "baseline", sc["baseline"]["label"], (W - span) / 2 - 40, ly - 14, 30, "mono", MUTE, "left", alpha=a, maxw=None)
    for i, b in enumerate(bars):
        x = x0 + i * (bw + gap); b0 = due(sc, f"value{i}", 0.8 + i * 0.3, 0.7); p = prog(t, b0, 0.9 if b0 == 0.8 + i * 0.3 else 0.6); h = abs(b["value"]) * scale * p; col = BC(b.get("color", "blue"))
        hatch(c, x, base_y - h, bw, h, col)
        if h > 2: stroke(c, hand_rect(x, base_y - h, bw, h, seed(sc.get("id"), "b", i)), 5, INK)
        disp = b.get("display") or fmt(b["value"], b)
        vb = T(c, sc, f"value{i}", disp if p > 0.97 else fmt(b["value"] * p, b), x + bw / 2, base_y - h - 24, 46, numfont(disp), INK, alpha=prog(t, b0 + 0.2, 0.3), maxw=bw + 90)
        sp = spoken(t, 6.4, sc, i)
        if sp is not None and vb:
            stroke(c, loop(vb["x"] + vb["w"] / 2, vb["y"] - vb["size"] * 0.36, vb["w"] / 2 + 26, vb["size"] * 0.7, seed(sc.get("id"), "hl", i)), 7, RED, prog(sp, 0, 0.5))
        for j, ln in enumerate(b["label"].split("\n")):
            T(c, sc, f"label{i}" if j == 0 else None, ln, x + bw / 2, base_y + 54 + j * 40, 38 if j == 0 else 28, "xb" if j == 0 else "mono", INK if j == 0 else MUTE, alpha=a, maxw=bw + 90)
    rc = sc.get("result_color", "yellow")
    T(c, sc, "result", sc.get("result", ""), W / 2, 955, 62, "xb", C(rc), alpha=prog(t, due(sc, "result", 2.6), 0.4), maxw=1700, hl=prog(t, due(sc, "result", 2.6) + 0.1, 0.4) if rc == "yellow" else False)
    T(c, sc, "detail", sc.get("detail", ""), W / 2, 1025, 36, "mono", MUTE, alpha=prog(t, due(sc, "detail", 3.1), 0.4), maxw=1700)
    marks(c, t, sc)


def s_line(c, t, spec, sc):
    header(c, spec, sc); pop(c, sc, "title", t, 0, sc["title"], W / 2, 215, 62, "xb", INK)
    T(c, sc, "sub", sc.get("sub", ""), W / 2, 270, 34, "mono", MUTE, alpha=prog(t, 0.3), maxw=1700)
    Lf, R, Tp, B = 230, W - 330, 330, 850
    xs = sc["x"]; n = len(xs); lg = sc.get("log", False)
    allv = [v for s in sc["series"] for v in s["values"]]
    f = (lambda v: math.log10(v)) if lg else (lambda v: v)
    lo, hi = sc.get("ymin", min(allv)), sc.get("ymax", max(allv)); flo, fhi = f(lo), f(hi)
    Y = lambda v: B - (f(v) - flo) / (fhi - flo) * (B - Tp)
    X = lambda i: Lf + i / (n - 1) * (R - Lf)
    a = prog(t, 0.4)
    stroke(c, wob([(Lf, Tp - 10), (Lf, B), (R + 10, B)], 1.5, seed(sc.get("id"), "ax")), 4, INK, alpha=a)
    for tv in sc.get("ticks", []):
        y = Y(tv); c.set_dash([6, 10]); stroke(c, [(Lf, y), (R, y)], 1.5, INK, alpha=0.25 * a); c.set_dash([])
        T(c, None, None, sc.get("tick_fmt", "{v:,.0f}").format(v=tv), Lf - 20, y + 10, 28, "num", MUTE, "right", alpha=a, maxw=None)
    step = sc.get("xstep") or max(1, (n - 1) // sc.get("xn", 6))
    for i in range(0, n, step):
        T(c, None, None, str(xs[i]), X(i), B + 48, 28, "num", MUTE, alpha=a, maxw=None)
    p = prog(t, 0.8, 3.2); k = max(1, int(1 + p * (n - 1)))
    ends = sorted(sc["series"], key=lambda s: Y(s["values"][-1])); last = -1e9
    for s in ends:
        s["_ly"] = max(Y(s["values"][-1]), last + 95); last = s["_ly"]
    for s in sc["series"]:
        pts = [(X(i), Y(s["values"][i])) for i in range(k)]
        if len(pts) > 1:
            stroke(c, pts, s.get("w", 6) + 4, INK, alpha=0.25); stroke(c, pts, s.get("w", 6), C(s["color"], BLUE))
        if p > 0.98:
            al = prog(t, 4.0)
            T(c, None, None, s["label"], R + 24, s["_ly"] + 12, 34, "xb", C(s["color"], BLUE), "left", alpha=al, maxw=300)
            if s.get("end"): T(c, None, None, s["end"], R + 24, s["_ly"] + 52, 28, "mono", INK, "left", alpha=al, maxw=300)
    for j, m in enumerate([m for m in sc.get("marks", []) if "i" in m]):
        i = m["i"]
        if i >= k: continue
        al = prog(t, 0.8 + 3.2 * i / (n - 1), 0.4); x = X(i); colr = C(m.get("color", "red"), RED)
        stroke(c, wob(subdiv([(x, Tp), (x, B)], 60), 2, seed(sc.get("id"), "m", j)), 3, colr, al)
        T(c, None, None, m["text"], x, Tp - 14 + (j % 2) * 46, 44, "pen", colr, alpha=al, rot=-2, maxw=440)
    rc = sc.get("result_color", "yellow")
    T(c, sc, "result", sc.get("result", ""), W / 2, 1005, 54, "xb", C(rc), alpha=prog(t, 4.4), maxw=1700, hl=prog(t, 4.5, 0.4) if rc == "yellow" else False)
    marks(c, t, {**sc, "marks": [m for m in sc.get("marks", []) if "type" in m]})


def s_dots(c, t, spec, sc):
    header(c, spec, sc); pop(c, sc, "title", t, 0, sc["title"], W / 2, 215, 66, "xb", INK)
    T(c, sc, "sub", sc.get("sub", ""), W / 2, 275, 36, "mono", MUTE, alpha=prog(t, 0.3), maxw=1700)
    shown = int(100 * prog(t, 0.7, 1.6)); red = sc["red"]; good, bad = C(sc.get("good_color", "green")), C(sc.get("bad_color", "red"))
    for i in range(100):
        r, k = divmod(i, 20); cx = W / 2 - 19 * 34 + k * 68; cy = 390 + r * 68; rr = random.Random(seed(sc.get("id"), i))
        pts = [(cx + 24 * (1 + rr.uniform(-.06, .06)) * math.cos(q), cy + 24 * (1 + rr.uniform(-.06, .06)) * math.sin(q)) for q in [j * math.pi / 8 for j in range(17)]]
        if i < shown:
            c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path(); c.set_source_rgba(*(bad if i < red else good), 0.85); c.fill()
            stroke(c, pts, 3, INK, alpha=0.8)
        else:
            stroke(c, pts, 2, MUTE, alpha=0.35)
    rc = sc.get("result_color", "green")
    T(c, sc, "result", sc.get("result", ""), W / 2, 830, 70, "xb", C(rc), alpha=prog(t, due(sc, "result", 2.5), 0.4), maxw=1700, hl=prog(t, due(sc, "result", 2.5) + 0.1, 0.4) if rc == "yellow" else False)
    T(c, sc, "detail", sc.get("detail", ""), W / 2, 905, 40, "mono", MUTE, alpha=prog(t, 3.2), maxw=1700)
    marks(c, t, sc)


def stamp_at(c, cx, cy, scale, rot, color, head, word, alpha):
    if N._ink is None: N._ink = cairo.ImageSurface.create_from_png(os.path.join(N.NOTE, "ink.png"))
    sw, sh = 720, 420; c.push_group()
    c.set_line_width(16); kdl.rrect(c, 12, 12, sw - 24, sh - 24, 30); c.set_source_rgb(*color); c.stroke()
    if head:
        T(c, None, None, head, sw / 2, 118, 38, "mono", color, maxw=None)
        c.set_line_width(5); c.move_to(60, 158); c.line_to(sw - 60, 158); c.stroke()
    T(c, None, None, word, sw / 2, 330 if head else 280, 190, "black", color, maxw=600)
    pat = c.pop_group()
    c.save(); c.translate(cx, cy); c.rotate(math.radians(rot)); c.scale(scale, scale); c.translate(-sw / 2, -sh / 2)
    c.push_group(); c.set_source(pat); c.mask_surface(N._ink, 0, 0); c.pop_group_to_source(); c.paint_with_alpha(alpha); c.restore()


def s_stamp(c, t, spec, sc):
    header(c, spec, sc); Lb = LBL[spec["lang"]]; b = kdl.BRAND[spec["lang"]]; imp = sc.get("_impact", 0.9)
    color = C(kdl.VCOL[sc["verdict"]]); word = b["v"][sc["verdict"]]
    T(c, None, None, Lb["verdict"], W / 2, 250, 48, "mono", MUTE, alpha=prog(t, 0, 0.3), maxw=None)
    p = ease((t - (imp - 0.18)) / 0.18)
    if p > 0:
        stamp_at(c, W / 2, 530, (1.9 - 0.9 * p) * 0.82, -7, color, Lb["verdict_head"], word, min(1, p * 1.5) * 0.93)
    T(c, sc, "strategy", sc.get("strategy", ""), W / 2, 840, 52, "xb", INK, alpha=prog(t, imp + 0.3), maxw=1700)
    T(c, sc, "reason", sc.get("reason", ""), W / 2, 912, 36, "mono", MUTE, alpha=prog(t, imp + 0.5), maxw=1700)
    marks(c, t, sc)


def s_board(c, t, spec, sc):
    header(c, spec, sc); pop(c, sc, "title", t, 0, sc["title"], W / 2, 210, 64, "xb", INK)
    b = kdl.BRAND[spec["lang"]]; rows = sc["rows"]; y = 270; rh = 128
    for i, r in enumerate(rows):
        a = prog(t, 0.5 + 0.6 * i, 0.4); x = 260; w = W - 520
        c.push_group(); c.save(); c.translate(x + w / 2, y + (rh - 22) / 2); c.rotate(math.radians((-0.6, 0.5, -0.3)[i % 3]))
        c.rectangle(-w / 2 + 6, -(rh - 22) / 2 + 7, w, rh - 22); c.set_source_rgba(0, 0, 0, 0.07); c.fill()
        c.rectangle(-w / 2, -(rh - 22) / 2, w, rh - 22); c.set_source_rgb(1, 1, 0.985); c.fill(); c.restore()
        T(c, sc, f"row{i}", r["rule"], x + 40, y + 50, 44, "xb", INK, "left", maxw=860)
        T(c, None, None, r.get("note", ""), x + 40, y + 90, 28, "mono", MUTE, "left", maxw=860)
        c.pop_group_to_source(); c.paint_with_alpha(a)
        vp = ease((t - (0.75 + 0.6 * i)) / 0.2)
        if vp > 0:
            stamp_at(c, x + w - 170, y + 52, (0.5 - 0.22 * vp), (-8, 6, -5)[i % 3], C(kdl.VCOL[r["verdict"]]), None, b["v"][r["verdict"]], min(1, vp * 1.5) * 0.92)
        y += rh
    st = 0.5 + 0.6 * len(rows) + 0.4
    for i, ln in enumerate(sc.get("cta", [])):
        colr = ln.get("color", "white")
        T(c, sc, f"cta{i}", ln["t"], W / 2, y + 50 + 62 * i, 44, "xb", C(colr), alpha=prog(t, st + .4 * i), maxw=1700, hl=prog(t, st + .4 * i + .3, .4) if colr == "yellow" else False)
    for i, ln in enumerate(sc.get("disclaimer", [])):
        T(c, None, None, ln, W / 2, 1012 + 32 * i, 24, "mono", MUTE, alpha=prog(t, st + 1), maxw=1800)
    marks(c, t, sc)


def s_end(c, t, spec, sc):
    paper(c); Lb = LBL[spec["lang"]]; b = kdl.BRAND[spec["lang"]]; p = prog(t, .05, .45)
    sticker(c, W / 2, 380 + (1 - p) * 30, 160 * (.8 + .2 * p), -4, alpha=p)
    T(c, None, None, b["name"], W / 2, 690, 88, "black", INK, alpha=prog(t, .3, .4), maxw=None)
    T(c, None, None, Lb["tag"], W / 2, 785, 74, "pen", BLUE, alpha=prog(t, .6, .4), rot=-2, maxw=None)
    T(c, None, None, Lb["sub"], W / 2, 880, 36, "mono", MUTE, alpha=prog(t, .9, .4), maxw=None)


SCENES = {"hook": (5.0, s_hook), "chapter": (3.6, s_chapter), "bullets": (6.0, s_bullets), "bars": (6.4, s_bars),
          "line": (7.0, s_line), "dots": (6.6, s_dots), "stamp": (None, s_stamp), "board": (7.4, s_board), "end": (None, s_end)}


def frame(fn, t, dur, spec, sc):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    sc["_dur"] = dur; sc["_clock"] = SCENES[sc["type"]][0] or dur
    fn(c, t, spec, sc)
    k = min(1.0, 1.0 if sc["type"] == "hook" else t / kdl.FADE, (dur - t) / kdl.FADE)
    if k < 1:
        c.push_group(); paper(c)
        if sc["type"] != "end": header(c, spec, sc)
        c.pop_group_to_source(); c.paint_with_alpha(1 - max(0.0, k))
    surf.flush(); _keep.append(surf); del _keep[:-2]  # kdl.render reads get_data() after we return
    return surf


kdl.SCENES = SCENES
kdl.frame = frame


def thumb(path):
    """spec["thumb"] = {lines:[{t,color,size}], chips:[[text,color]]} — same field as kdl_long."""
    spec, scenes, d = kdl.load(path); th = spec["thumb"]
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); paper(c)
    sticker(c, W - 360, H / 2 + 30, 250, 6)
    stroke(c, loop(W - 360, H / 2 + 30, 300, 300, seed(path, "th"), 1.08), 12, RED)
    y = 260
    for i, ln in enumerate(th["lines"]):
        size = ln.get("size", 150); colr = ln.get("color", "white")
        T(c, None, None, ln["t"], 110, y, size, "black", C(colr), "left", maxw=1250, hl=colr == "yellow")
        y += size * 1.2
    x = 110; y += 20
    for i, (txt, colr) in enumerate(th.get("chips", [])):
        x += tape_chip(c, txt, x, y + 40, 60, colr, 1.0, i) + 28
    out = os.path.join(d, f"thumb_{spec['lang']}.png"); small = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720); cc = cairo.Context(small)
    cc.scale(1280 / W, 720 / H); cc.set_source_surface(s, 0, 0); cc.get_source().set_filter(cairo.FILTER_BEST); cc.paint(); small.write_to_png(out); print(out)


if __name__ == "__main__":
    {"stills": kdl.stills, "render": kdl.render, "thumb": thumb}[sys.argv[1]](sys.argv[2])
