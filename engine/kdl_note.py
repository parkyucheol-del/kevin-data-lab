"""Kevin's Data Lab / 케빈의 투자검증소 — '실험 노트' look (graph paper, ink, marker, rubber stamp).

python3 engine/kdl_note.py stills episodes/epNN/ko.json   -> episodes/epNN/stills_ko/*.png
python3 engine/kdl_note.py render episodes/epNN/ko.json   -> episodes/epNN/ko.mp4

Same spec as engine/kdl.py (same scene types and fields, same audio/timing pipeline: it reuses kdl.render).
Old specs render as they are. Each scene may add hand marks, written per episode so no two look alike:

  "marks": [
    {"type": "circle",    "target": "sub", "word": "2번", "at": 0.4},              # red marker loop around a word
    {"type": "circle",    "target": "value0", "at_word": "육십구"},                # start when the voice says that word
    {"type": "underline", "target": "result", "at": 3.6, "color": "blue"},        # wobbly pen line under text
    {"type": "note", "t": "1,193번 돌려봤어요", "x": 450, "y": 1235, "rot": -3, "at": 0.9},   # handwriting
    {"type": "note", "t": "거의 절반!", "target": "value1", "dx": -60, "dy": 150, "color": "blue"},
    {"type": "arrow", "from": [700, 1230], "to": "value1", "at": 2.4, "color": "blue"}  # "to"/"from": [x,y] or a target
  ]
  targets: top, big, sub, ask (hook) · line0.. , bignum, caption0.. (headline) · title, sub, result, detail ·
           value0.., label0.. (bars, progress rows) · strategy, reason, verdict (stamp) · cline0.. (conclusion)
  "at_word" (a word from this scene's vo) times the mark to the voice; otherwise "at" is seconds on the scene's base clock (the same clock as the built-in animations), colors: red, blue, green, ink.
  Keep it to 1-3 marks a scene; a mark should point at the one thing the voice is saying.

Fonts are bundled in assets/fonts (SIL OFL) and registered with fontconfig at start, so nothing is installed.
"""
import json, math, os, random, sys, tempfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FONT_DIR = os.path.join(ROOT, "assets", "fonts"); NOTE = os.path.join(ROOT, "assets", "note")
_conf = os.path.join(tempfile.gettempdir(), "kdl_note_fonts.conf")
open(_conf, "w").write(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                       f'<include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>{FONT_DIR}</dir>'
                       f'<cachedir>{tempfile.gettempdir()}/kdl-fc</cachedir></fontconfig>')
os.environ["FONTCONFIG_FILE"] = _conf

sys.path.insert(0, HERE)
import kdl  # noqa: E402  (audio/timing pipeline, avatar, easing)
from kdl import W, H, cairo, prog, ease, fmt  # noqa: E402

PAPER = (0.949, 0.925, 0.878); INK = (0.11, 0.114, 0.133); MUTE = (0.42, 0.415, 0.40)
RED = (0.85, 0.227, 0.169); BLUE = (0.153, 0.278, 0.788); GREEN = (0.122, 0.56, 0.333); ORANGE = (0.85, 0.45, 0.05)
HLY = (1.0, 0.84, 0.04)
COL = {"white": INK, "ink": INK, "muted": MUTE, "red": RED, "green": GREEN, "orange": ORANGE, "blue": BLUE, "yellow": INK, "dim": MUTE}
F = {"black": ("Pretendard Black", 0), "xb": ("Pretendard ExtraBold", 0), "mono": ("NanumGothicCoding", 1),
     "num": ("IBM Plex Mono", 1), "pen": ("Nanum Pen", 0)}
LBL = {"ko": {"lab": "케빈의 투자검증소", "exp": "실험", "verdict_head": "검증소 판정", "verdict": "판정",
              "tag": "감이 아니라, 데이터로.", "sub": "구독하고 다음 실험 받아보기"},
       "en": {"lab": "Kevin's Data Lab", "exp": "EXP", "verdict_head": "LAB VERDICT", "verdict": "THE VERDICT",
              "tag": "Not gut feel. Data.", "sub": "Subscribe for the next experiment"}}


def C(x, default=INK):
    if x is None: return default
    return COL.get(x, default) if isinstance(x, str) else tuple(x)


def BC(x):
    """Fill colour for bars/hatches: on paper, 'yellow' becomes mustard and 'white' ink."""
    return (0.86, 0.64, 0.05) if x == "yellow" else C(x, BLUE)


def seed(*a):
    return zlib.crc32("|".join(map(str, a)).encode())


# ---------------- drawing helpers ----------------
def font(c, f, size):
    fam, bold = F[f]; c.select_font_face(fam, 0, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)


def numfont(s):
    return "num" if all(ord(ch) < 128 for ch in s) else "mono"


def T(c, sc, name, s, x, y, size, f="xb", color=INK, align="center", alpha=1.0, rot=0.0, maxw=960, dy=0.0, hl=False):
    """Text with baseline y. Registers its box as sc['_box'][name] for marks. hl: yellow marker behind (multiply)."""
    if not s: return None
    font(c, f, size); adv = c.text_extents(s)[4]
    if maxw and adv > maxw: size *= maxw / adv; font(c, f, size); adv = c.text_extents(s)[4]
    xx = x - adv / 2 if align == "center" else (x - adv if align == "right" else x)
    box = {"x": xx, "y": y + dy, "w": adv, "size": size, "f": f, "s": s}
    if name and sc is not None: sc.setdefault("_box", {})[name] = box
    if alpha <= 0: return box
    c.save()
    if rot: c.translate(x, y + dy); c.rotate(math.radians(rot)); c.translate(-x, -(y + dy))
    c.set_source_rgba(*C(color), alpha); c.move_to(xx, y + dy); c.show_text(s); c.restore()
    if hl: marker(c, box, 1.0 if hl is True else hl, seed(s), alpha)
    return box


def marker(c, box, frac, sd, alpha=1.0):
    """Yellow highlighter swipe behind a text box (multiply keeps the ink dark)."""
    if frac <= 0: return
    r = random.Random(sd); s = box["size"]; x0 = box["x"] - 14; y0 = box["y"] - s * 0.78; w = (box["w"] + 28) * frac; h = s * 0.98
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgba(*HLY, 0.62 * alpha)
    c.move_to(x0, y0 + r.uniform(-4, 4)); c.line_to(x0 + w, y0 + r.uniform(-6, 2)); c.line_to(x0 + w + r.uniform(-8, 6), y0 + h)
    c.line_to(x0 - 4, y0 + h + r.uniform(-3, 5)); c.close_path(); c.fill(); c.restore()


def wob(pts, amp, sd):
    r = random.Random(sd); return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def subdiv(pts, step=40):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return out


def stroke(c, pts, width, color, frac=1.0, alpha=1.0):
    """Draw the first frac of a polyline, round caps/joins (pen or marker)."""
    if frac <= 0 or len(pts) < 2: return
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) * min(1.0, frac); acc = 0.0
    c.move_to(*pts[0])
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        if acc + d >= L:
            k = (L - acc) / d if d else 0; c.line_to(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); break
        c.line_to(*b); acc += d
    c.set_line_width(width); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*color, alpha); c.stroke()


def loop(cx, cy, rx, ry, sd, turns=1.12, n=90):
    r = random.Random(sd); st = r.uniform(-130, -70); pts = []
    for i in range(n + 1):
        a = math.radians(st + 360 * turns * i / n); k = 1 + 0.05 * math.sin(i / n * 7 + sd % 7) + r.uniform(-0.012, 0.012)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def hand_rect(x, y, w, h, sd, amp=2.2):
    return wob(subdiv([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], 60), amp, sd)


def hatch(c, x, y, w, h, color, gap=22, alpha=1.0):
    if w <= 1 or h <= 1: return
    c.save(); c.rectangle(x, y, w, h); c.clip()
    c.set_source_rgba(*color, 0.24 * alpha); c.paint()
    c.set_source_rgba(*color, 0.95 * alpha); c.set_line_width(3)
    for k in range(-int(h), int(w) + 1, gap): c.move_to(x + k, y + h); c.line_to(x + k + h, y)
    c.stroke(); c.restore()


_bg = None; _ink = None; _keep = []


def paper(c):
    global _bg
    if _bg is None:
        _bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); g = cairo.Context(_bg)
        g.set_source_surface(cairo.ImageSurface.create_from_png(os.path.join(NOTE, "paper.png")), 0, 0); g.paint()
        for i, x in enumerate(range(0, W + 1, 54)):
            g.set_source_rgba(0.35, 0.47, 0.67, 0.13 if i % 5 else 0.22); g.set_line_width(1 if i % 5 else 2); g.move_to(x, 0); g.line_to(x, H); g.stroke()
        for i, y in enumerate(range(0, H + 1, 54)):
            g.set_source_rgba(0.35, 0.47, 0.67, 0.13 if i % 5 else 0.22); g.set_line_width(1 if i % 5 else 2); g.move_to(0, y); g.line_to(W, y); g.stroke()
    c.set_source_surface(_bg, 0, 0); c.paint()


def sticker(c, cx, cy, r, rot=-8, alpha=1.0):
    c.save(); c.translate(cx, cy); c.rotate(math.radians(rot))
    for i, a in enumerate((0.05, 0.05, 0.06)):
        c.arc(6 + i * 2, 9 + i * 2, r + 9 + i * 2, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, a * alpha); c.fill()
    c.arc(0, 0, r + 8, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, alpha); c.fill(); c.restore()
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip(); c.translate(cx - r, cy - r); k = 2 * r / kdl.AVATAR.get_width(); c.scale(k, k)
    c.set_source_surface(kdl.AVATAR, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint_with_alpha(alpha); c.restore()


def tape(c, x, y, w, h, rot, sd):
    r = random.Random(sd); c.save(); c.translate(x, y); c.rotate(math.radians(rot))
    c.move_to(-w / 2, -h / 2)
    for i in range(1, 7): c.line_to(-w / 2 + w * i / 6, -h / 2 + r.uniform(-2, 2))
    for i in range(1, 7): c.line_to(w / 2 + r.uniform(-5, 5), -h / 2 + h * i / 6)
    for i in range(5, -1, -1): c.line_to(-w / 2 + w * i / 6, h / 2 + r.uniform(-2, 2))
    for i in range(5, 0, -1): c.line_to(-w / 2 + r.uniform(-5, 5), -h / 2 + h * i / 6)
    c.close_path(); c.set_source_rgba(0.93, 0.87, 0.70, 0.82); c.fill(); c.restore()


def header(c, spec, sc):
    paper(c); L = LBL[spec["lang"]]; s = f"{L['lab']}  ·  {L['exp']} #{int(spec['ep']):02d}"
    font(c, "mono", 36); w = c.text_extents(s)[4]
    tape(c, W / 2, 150, w + 90, 80, 1.5, seed(spec["ep"], "tape"))
    T(c, None, None, s, W / 2, 162, 36, "mono", INK, rot=1.5)
    sticker(c, 112, 262, 44, -8)


def label_lines(c, s, x, y, size, f="xb", color=INK, alpha=1.0, maxw=300, step=None):
    for j, ln in enumerate(s.split("\n")):
        T(c, None, None, ln, x, y + j * (step or size * 1.1), size if j == 0 else size * 0.78, f, color if j == 0 else MUTE, alpha=alpha, maxw=maxw)


# ---------------- marks ----------------
def word_box(c, box, word):
    if not word or word not in box["s"]: return box
    font(c, box["f"], box["size"]); pre = c.text_extents(box["s"][: box["s"].index(word)])[4]; ww = c.text_extents(word)[4]
    return {**box, "x": box["x"] + pre, "w": ww, "s": word}


def point(c, sc, v, where="bottom"):
    if isinstance(v, (list, tuple)): return tuple(v)
    b = sc.get("_box", {}).get(v)
    if not b: return None
    return (b["x"] + b["w"] / 2, b["y"] + b["size"] * 0.32 + 18) if where == "bottom" else (b["x"] + b["w"] / 2, b["y"] - b["size"] * 0.95)


def at_of(m, sc):
    """'at_word': start when the voice reaches that word (position in vo, spread over the spoken part of the scene)."""
    w = m.get("at_word"); vo = sc.get("vo") or ""; dur = sc.get("_dur")
    if "at_f" in m: return m["at_f"] * (sc.get("_clock") or dur or 1)  # engine/sync_marks.py: real word timing
    if w and dur and w in vo:
        frac = vo.index(w) / max(1, len(vo)); clk = sc.get("_clock") or dur
        return (kdl.LEAD + frac * max(0.1, dur - kdl.LEAD - kdl.TAIL)) * clk / dur
    return m.get("at", 1.0)


def marks(c, t, sc):
    for i, m in enumerate(sc.get("marks", [])):
        at = at_of(m, sc); col = C(m.get("color"), RED if m.get("type") in ("circle", "note") else BLUE); sd = seed(sc.get("id"), i)
        typ = m.get("type")
        if typ in ("circle", "underline"):
            b = sc.get("_box", {}).get(m.get("target"))
            if not b: continue
            b = word_box(c, b, m.get("word")); cx = b["x"] + b["w"] / 2; cy = b["y"] - b["size"] * 0.36
            if typ == "circle":
                stroke(c, loop(cx, cy, b["w"] / 2 + 30, b["size"] * 0.66, sd), 8, col, prog(t, at, 0.55))
            else:
                y = b["y"] + b["size"] * 0.22
                stroke(c, wob(subdiv([(b["x"] - 10, y), (b["x"] + b["w"] + 14, y + 4)], 50), 3, sd), 6, col, prog(t, at, 0.4))
        elif typ == "note":
            x, y = m.get("x"), m.get("y")
            if m.get("target"):
                p = point(c, sc, m["target"])
                if not p: continue
                x, y = p[0] + m.get("dx", 0), p[1] + m.get("dy", 0)
            a = prog(t, at, 0.3)
            T(c, None, None, m["t"], x, y, m.get("size", 84), "pen", col, m.get("align", "center"), alpha=a, rot=m.get("rot", -3), maxw=m.get("maxw", 900))
        elif typ == "arrow":
            a, b = point(c, sc, m.get("from")), point(c, sc, m.get("to"))
            if not a or not b: continue
            p = prog(t, at, 0.45); pts = wob(subdiv([a, ((a[0] + b[0]) / 2 + 12, (a[1] + b[1]) / 2), b], 30), 2.5, sd)
            stroke(c, pts, 7, col, p)
            if p >= 1:
                ang = math.atan2(b[1] - pts[-2][1], b[0] - pts[-2][0]); k = 34
                for s in (2.55, -2.55):
                    stroke(c, [b, (b[0] + k * math.cos(ang + s), b[1] + k * math.sin(ang + s))], 7, col)


# ---------------- scenes (same names and fields as kdl.py) ----------------
def s_hook(c, t, spec, sc):
    header(c, spec, sc); z = 1 + 0.12 * (1 - prog(t, 0, 0.28))
    kc = sc.get("big_color", "red"); bigc = INK if kc in ("red", "white", "yellow") else C(kc)
    T(c, sc, "top", sc.get("top"), W / 2, 600, sc.get("top_size", 86), "xb", INK, maxw=900)
    c.save(); c.translate(W / 2, 830); c.scale(z, z); c.translate(-W / 2, -830)
    b = T(c, sc, "big", sc["big"], W / 2, 925, sc.get("size", 300), "black", bigc, maxw=900); c.restore()
    if b: marker(c, {**b, "x": W / 2 - b["w"] / 2, "w": b["w"]}, prog(t, 0.05, 0.35), seed(sc.get("id"), "hl"))
    T(c, sc, "sub", sc.get("sub"), W / 2, 1100, sc.get("sub_size", 100), "xb", INK, maxw=920)
    p = prog(t, sc.get("ask_at", 1.4), 0.4)
    a = T(c, sc, "ask", sc.get("ask"), W / 2, 1380, sc.get("ask_size", 74), "xb", BLUE, alpha=p, dy=(1 - p) * 30, maxw=920)
    if a: stroke(c, wob(subdiv([(a["x"] - 10, 1405), (a["x"] + a["w"] + 10, 1400)], 60), 3, seed(sc.get("id"), "u")), 6, BLUE, prog(t, sc.get("ask_at", 1.4) + 0.3, 0.35))
    marks(c, t, sc)


def s_headline(c, t, spec, sc):
    header(c, spec, sc); y = sc.get("y", 560)
    for i, ln in enumerate(sc.get("lines", [])):
        p = prog(t, 0.35 * i, 0.45); size = ln.get("size", 88)
        T(c, sc, f"line{i}", ln["t"], W / 2, y, size, "xb", C(ln.get("color")), alpha=p, dy=(1 - p) * 30,
          hl=prog(t, 0.35 * i + 0.3, 0.4) if ln.get("color") == "yellow" else False); y += size * 1.42
    bg = sc.get("big"); st = 0.35 * len(sc.get("lines", []))
    if bg:
        st += 0.3; v = bg["value"] * prog(t, st, 1.3)
        T(c, sc, "bignum", fmt(v, bg), W / 2, y + 250, bg.get("size", 200), "black", C(bg.get("color"), INK), alpha=prog(t, st - 0.1, 0.3)); y += 350; st += 0.5
    for i, cap in enumerate(sc.get("captions", [])):
        T(c, sc, f"caption{i}", cap, W / 2, y + 40 + i * 62, 42 if i == 0 else 34, "mono", MUTE, alpha=prog(t, st + 0.3 * i, 0.4))
    chips = sc.get("chips")
    if chips:
        a = prog(t, st + 0.8); font(c, "xb", 38); ws = [c.text_extents(s)[4] + 60 for s in chips]
        x = (W - (sum(ws) + 24 * (len(ws) - 1))) / 2; yy = y + 150 + 62 * len(sc.get("captions", []))
        for j, (s, w) in enumerate(zip(chips, ws)):
            c.push_group(); tape(c, x + w / 2, yy, w, 70, (-2, 1.5, -1)[j % 3], seed(sc.get("id"), j)); T(c, None, None, s, x + w / 2, yy + 13, 38, "xb", INK)
            c.pop_group_to_source(); c.paint_with_alpha(a); x += w + 24
    marks(c, t, sc)


def s_dots(c, t, spec, sc):
    header(c, spec, sc); p0 = prog(t, 0, 0.45)
    T(c, sc, "title", sc["title"], W / 2, 470, 70, "xb", INK, alpha=p0, dy=(1 - p0) * 30)
    T(c, sc, "sub", sc.get("sub", ""), W / 2, 550, 40, "mono", MUTE, alpha=prog(t, 0.3))
    shown = int(100 * prog(t, 0.7, 1.6)); red = sc["red"]; good, bad = C(sc.get("good_color", "green")), C(sc.get("bad_color", "red"))
    for i in range(100):
        r, k = divmod(i, 10); cx = 225 + k * 70; cy = 650 + r * 70; rr = random.Random(seed(sc.get("id"), i))
        pts = [(cx + 25 * (1 + rr.uniform(-.06, .06)) * math.cos(a), cy + 25 * (1 + rr.uniform(-.06, .06)) * math.sin(a)) for a in [j * math.pi / 8 for j in range(17)]]
        if i < shown:
            c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path(); c.set_source_rgba(*(bad if i < red else good), 0.85); c.fill()
            stroke(c, pts, 3, INK, alpha=0.8)
        else:
            stroke(c, pts, 2, MUTE, alpha=0.35)
    T(c, sc, "result", sc.get("result", ""), W / 2, 1430, 84, "xb", C(sc.get("result_color", "red")), alpha=prog(t, 2.5),
      hl=prog(t, 2.6, 0.4) if sc.get("result_color") == "yellow" else False)
    T(c, sc, "detail", sc.get("detail", ""), W / 2, 1510, 44, "mono", MUTE, alpha=prog(t, 3.2))
    marks(c, t, sc)


def s_bars(c, t, spec, sc):
    header(c, spec, sc); p0 = prog(t, 0, 0.45)
    T(c, sc, "title", sc["title"], W / 2, 470, 70, "xb", INK, alpha=p0, dy=(1 - p0) * 30)
    T(c, sc, "sub", sc.get("sub", ""), W / 2, 545, 38, "mono", MUTE, alpha=prog(t, 0.3))
    bars = sc["bars"]; n = len(bars); a = prog(t, 0.5)
    hang = all(str(b.get("display", "")).startswith("-") for b in bars)
    top, base_y = (700, 1240) if hang else (640, 1200)
    vmax = max([b["value"] for b in bars] + [sc.get("baseline", {}).get("value", 0)]) * (1.0 if hang else 1.12); scale = (base_y - top) / vmax
    bw = min(260, 760 / n - 40); gap = (860 - bw * n) / max(1, n - 1) if n > 1 else 0; x0 = 110 if n > 1 else (W - bw) / 2
    axis = top if hang else base_y
    stroke(c, wob(subdiv([(90, axis), (W - 90, axis)], 60), 2, seed(sc.get("id"), "ax")), 5, INK, a)
    if "baseline" in sc and not hang:
        ly = base_y - sc["baseline"]["value"] * scale; c.set_dash([18, 14])
        stroke(c, [(110, ly), (W - 110, ly)], 4, INK, alpha=0.6 * a); c.set_dash([])
        T(c, sc, "baseline", sc["baseline"]["label"], 115, ly - 18, 34, "mono", MUTE, "left", alpha=a)
    for i, b in enumerate(bars):
        x = x0 + i * (bw + gap); p = prog(t, 0.8 + i * 0.35, 0.9); h = b["value"] * scale * p; col = BC(b.get("color", "red"))
        y0 = top if hang else base_y - h
        hatch(c, x, y0, bw, h, col)
        if h > 2: stroke(c, hand_rect(x, y0, bw, h, seed(sc.get("id"), "b", i)), 5, INK)
        disp = b.get("display") or fmt(b["value"], b); f2 = dict(b)
        if b.get("display"):
            f2.setdefault("suffix", "%" if disp.endswith("%") else ""); f2.setdefault("decimals", len(disp.rstrip("%").split(".")[1]) if "." in disp else 0)
        if hang: f2["prefix"] = "-"
        s = disp if p > 0.97 else fmt(b["value"] * p, f2)
        vy = (top + h + 84) if hang else (base_y - h - 28)
        T(c, sc, f"value{i}", s, x + bw / 2, vy, 66 if hang else 54, numfont(disp), INK, alpha=prog(t, 1.0 + i * 0.35), maxw=bw + 80)
        ly = (top - 34) if hang else (base_y + 66)
        for j, ln in enumerate(b["label"].split("\n") if not hang else [b["label"].replace("\n", " ")]):
            T(c, sc, f"label{i}" if j == 0 else None, ln, x + bw / 2, ly + j * 46, 44 if j == 0 else 32, "xb", INK if j == 0 else MUTE, alpha=a, maxw=bw + 80)
    ry = 1450 if hang else 1440
    T(c, sc, "result", sc.get("result", ""), W / 2, ry, 70, "xb", C(sc.get("result_color", "red")), alpha=prog(t, 2.6),
      hl=prog(t, 2.7, 0.4) if sc.get("result_color") == "yellow" else False)
    T(c, sc, "detail", sc.get("detail", ""), W / 2, ry + 76, 40, "mono", MUTE, alpha=prog(t, 3.1))
    marks(c, t, sc)


def s_progress(c, t, spec, sc):
    header(c, spec, sc); p0 = prog(t, 0, 0.45)
    T(c, sc, "title", sc["title"], 120, 470, 66, "xb", INK, "left", alpha=p0, dy=(1 - p0) * 30, maxw=860)
    rows = sc["rows"]; step = 430 if len(rows) <= 2 else 300
    for i, r in enumerate(rows):
        y = 650 + i * step; a = prog(t, 0.5 + i * 1.2); lines = r["label"].split("\n")
        for j, ln in enumerate(lines): T(c, sc, f"label{i}" if j == 0 else None, ln, 120, y + j * 56, 48, "xb", INK, "left", alpha=a)
        y2 = y + 56 * (len(lines) - 1) + 40; p = prog(t, 0.8 + i * 1.2, 1.0); w = 640 * r["value"] * p
        stroke(c, hand_rect(120, y2, 640, 110, seed(sc.get("id"), "o", i), 1.6), 3, INK, alpha=0.35 * a)
        hatch(c, 120, y2, w, 110, BC(r.get("color", "red")), alpha=a)
        if w > 4: stroke(c, hand_rect(120, y2, w, 110, seed(sc.get("id"), "r", i)), 5, INK, alpha=a)
        txt = r.get("text", "{p}%").replace("{p}", str(int(round(r["value"] * 100 * p))))
        T(c, sc, f"value{i}", txt, 120 + w + 26, y2 + 84, 84, numfont(txt), INK, "left", alpha=a, maxw=None)
        T(c, sc, f"note{i}", r.get("note", ""), 120, y2 + 175, 40, "mono", MUTE, "left", alpha=prog(t, 1.2 + i * 1.2))
    T(c, sc, "result", sc.get("result", ""), W / 2, 1520, 58, "xb", C(sc.get("result_color", "yellow")), alpha=prog(t, 3.4),
      hl=prog(t, 3.5, 0.45) if sc.get("result_color", "yellow") == "yellow" else False)
    marks(c, t, sc)


def s_stamp(c, t, spec, sc):
    global _ink
    header(c, spec, sc); L = LBL[spec["lang"]]; b = kdl.BRAND[spec["lang"]]; imp = sc.get("_impact", 0.9)
    color = C(kdl.VCOL[sc["verdict"]]); word = b["v"][sc["verdict"]]
    T(c, sc, None, L["verdict"], W / 2, 520, 50, "mono", MUTE, alpha=prog(t, 0, 0.3))
    p = ease((t - (imp - 0.18)) / 0.18)
    if p > 0:
        if _ink is None: _ink = cairo.ImageSurface.create_from_png(os.path.join(NOTE, "ink.png"))
        sw, sh = 720, 420; c.push_group()
        c.set_line_width(16); kdl.rrect(c, 12, 12, sw - 24, sh - 24, 30); c.set_source_rgb(*color); c.stroke()
        T(c, None, None, f"{L['verdict_head']}  ·  EXP-{int(spec['ep']):02d}", sw / 2, 118, 38, "mono", color)
        c.set_line_width(5); c.move_to(60, 158); c.line_to(sw - 60, 158); c.stroke()
        T(c, None, None, word, sw / 2, 330, 190, "black", color, maxw=600)
        pat = c.pop_group()
        c.save(); s = 1.9 - 0.9 * p; c.translate(W / 2, 860); c.rotate(math.radians(-7)); c.scale(s, s); c.translate(-sw / 2, -sh / 2)
        c.push_group(); c.set_source(pat); c.mask_surface(_ink, 0, 0); c.pop_group_to_source(); c.paint_with_alpha(min(1, p * 1.5) * 0.93); c.restore()
        sc.setdefault("_box", {})["verdict"] = {"x": W / 2 - 300, "y": 960, "w": 600, "size": 190, "f": "black", "s": word}
    T(c, sc, "strategy", sc.get("strategy", ""), W / 2, 1200, 54, "xb", INK, alpha=prog(t, imp + 0.3))
    T(c, sc, "reason", sc.get("reason", ""), W / 2, 1272, 38, "mono", MUTE, alpha=prog(t, imp + 0.5))
    marks(c, t, sc)


def s_conclusion(c, t, spec, sc):
    header(c, spec, sc)
    T(c, sc, "kicker", sc.get("kicker", ""), W / 2, 440, 48, "mono", MUTE, alpha=prog(t, 0, 0.4)); y = 580
    for i, ln in enumerate(sc.get("lines", [])):
        p = prog(t, 0.3 + 0.4 * i, 0.45)
        T(c, sc, f"cline{i}", ln["t"], W / 2, y, ln.get("size", 78), "xb", C(ln.get("color")), alpha=p, dy=(1 - p) * 30,
          hl=prog(t, 0.6 + 0.4 * i, 0.4) if ln.get("color") == "yellow" else False); y += 120
    bx = sc.get("box"); st = 0.3 + 0.4 * len(sc.get("lines", [])) + 0.5
    if bx:
        a = prog(t, st); n = len(bx.get("lines", [])); hh = 120 + 80 * n
        c.push_group(); c.save(); c.translate(W / 2, y + 10 + hh / 2); c.rotate(math.radians(-1.2))
        c.rectangle(-430 + 6, -hh / 2 + 8, 860, hh); c.set_source_rgba(0, 0, 0, 0.08); c.fill()
        c.rectangle(-430, -hh / 2, 860, hh); c.set_source_rgb(1, 1, 0.985); c.fill()
        c.set_source_rgba(0.85, 0.3, 0.3, 0.35); c.set_line_width(2); c.move_to(-430, -hh / 2 + 70); c.line_to(430, -hh / 2 + 70); c.stroke()
        c.restore(); tape(c, W / 2, y + 10, 200, 52, 3, seed(sc.get("id"), "box"))
        T(c, sc, "boxtitle", bx.get("title", ""), W / 2, y + 66, 40, "mono", MUTE)
        for i, ln in enumerate(bx.get("lines", [])):
            T(c, sc, f"bline{i}", ln["t"], W / 2, y + 160 + 80 * i, ln.get("size", 50), "xb", C(ln.get("color")))
        c.pop_group_to_source(); c.paint_with_alpha(a); y += hh + 60
    for i, ln in enumerate(sc.get("cta", [])):
        T(c, sc, f"cta{i}", ln["t"], W / 2, y + 80 + 80 * i, 54, "xb", C(ln.get("color")), alpha=prog(t, st + 1.2 + 0.4 * i))
    d = prog(t, st + 2)
    for i, ln in enumerate(sc.get("disclaimer", [])):
        T(c, sc, None, ln, W / 2, 1480 + 44 * i, 28 if i == 0 else 26, "mono", MUTE, alpha=d)
    marks(c, t, sc)


def s_end(c, t, spec, sc):
    paper(c); L = LBL[spec["lang"]]; b = kdl.BRAND[spec["lang"]]; p = prog(t, 0.05, 0.45)
    sticker(c, W / 2, 600 + (1 - p) * 40, 180 * (0.8 + 0.2 * p), -4, alpha=p)
    T(c, sc, None, b["name"], W / 2, 920, 88, "black", INK, alpha=prog(t, 0.3, 0.4))
    T(c, sc, None, L["tag"], W / 2, 1015, 76, "pen", BLUE, alpha=prog(t, 0.6, 0.4), rot=-2)
    T(c, sc, None, L["sub"], W / 2, 1130, 38, "mono", MUTE, alpha=prog(t, 0.9, 0.4))


SCENES = {"hook": (None, s_hook), "headline": (4.6, s_headline), "dots": (6.6, s_dots), "bars": (6.4, s_bars), "progress": (7.2, s_progress),
          "stamp": (None, s_stamp), "conclusion": (7.4, s_conclusion), "end": (None, s_end)}


def frame(fn, t, dur, spec, sc):
    """Scene content fades in/out over the same paper, so the notebook never blinks to black."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    sc["_dur"] = dur; sc["_clock"] = SCENES[sc["type"]][0] or dur
    fn(c, t, spec, sc)
    k = min(1.0, 1.0 if sc["type"] == "hook" else t / kdl.FADE, (dur - t) / kdl.FADE)
    if k < 1:
        c.push_group(); paper(c)
        if sc["type"] != "end": header(c, spec, sc)
        c.pop_group_to_source(); c.paint_with_alpha(1 - max(0.0, k))
    surf.flush(); _keep.append(surf); del _keep[:-2]  # kdl.render reads get_data() after we return: keep the surface alive
    return surf


kdl.SCENES = SCENES
kdl.frame = frame

if __name__ == "__main__":
    {"stills": kdl.stills, "render": kdl.render}[sys.argv[1]](sys.argv[2])
