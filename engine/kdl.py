"""Kevin's Data Lab / 케빈의 투자검증소 — shorts renderer.

python3 engine/kdl.py stills episodes/epNN/ko.json      -> PNG stills in episodes/epNN/stills_ko/
python3 engine/kdl.py render episodes/epNN/ko.json      -> episodes/epNN/ko.mp4 (needs vo/<scene id>.mp3)

Spec (JSON): {"lang":"ko"|"en", "ep": 2, "scenes":[{"id":"s1","type":...,"vo":"voice line", ...}, ...]}
An end card is appended automatically. Scene types and fields: see SCENES below and README.md.
"""
import json, math, os, subprocess, sys
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
BG = (0.055, 0.067, 0.086)
C = {"white": (1, 1, 1), "muted": (0.62, 0.66, 0.72), "red": (1.0, 0.36, 0.37), "green": (0.17, 0.83, 0.49),
     "yellow": (1.0, 0.77, 0.19), "orange": (0.97, 0.58, 0.10), "dim": (0.20, 0.23, 0.28), "blue": (0.35, 0.62, 1.0)}
FONT = "Noto Sans CJK KR"
BRAND = {"ko": {"name": "케빈의 투자검증소", "tag": "감이 아니라, 데이터로.", "sub": "구독하고 다음 검증 받아보기",
                "verdict": "검증 결과", "v": {"fail": "실패", "pass": "통과", "cond": "조건부"}},
         "en": {"name": "Kevin's Data Lab", "tag": "Not gut feel. Data.", "sub": "Subscribe for the next test",
                "verdict": "THE VERDICT", "v": {"fail": "FAILED", "pass": "PASSED", "cond": "IT DEPENDS"}}}
VCOL = {"fail": "red", "pass": "green", "cond": "yellow"}
LEAD, TAIL, FADE = 0.25, 0.45, 0.25
AVATAR = cairo.ImageSurface.create_from_png(os.path.join(A, "avatar.png"))


def col(x):
    return C[x] if isinstance(x, str) else tuple(x)


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def prog(t, start, dur=0.5):
    return ease((t - start) / dur)


def text(c, s, x, y, size, color="white", weight="bold", align="center", alpha=1.0, dy=0.0, maxw=980):
    if alpha <= 0 or not s: return 0
    c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD if weight == "bold" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); xadv = c.text_extents(s)[4]
    if xadv > maxw:
        size *= maxw / xadv; c.set_font_size(size); xadv = c.text_extents(s)[4]
    xx = x - xadv / 2 if align == "center" else (x - xadv if align == "right" else x)
    c.set_source_rgba(*col(color), alpha); c.move_to(xx, y + dy); c.show_text(s)
    return xadv


def pop(c, t, start, s, y, size, color="white", weight="bold"):
    p = prog(t, start, 0.45); text(c, s, W / 2, y, size, color, weight, alpha=p, dy=(1 - p) * 40)


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()


def avatar(c, cx, cy, r, alpha=1.0):
    c.save(); c.arc(cx, cy, r * 1.07, 0, 2 * math.pi); c.set_source_rgba(*C["yellow"], alpha); c.fill()
    c.translate(cx - r, cy - r); k = 2 * r / AVATAR.get_width(); c.scale(k, k)
    c.set_source_surface(AVATAR, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint_with_alpha(alpha); c.restore()


def header(c, spec):
    c.set_source_rgb(*BG); c.paint()
    b = BRAND[spec["lang"]]; ep = f"EP.{spec['ep']}"
    c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(34); w1 = c.text_extents(b["name"])[4]
    c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_NORMAL); w2 = c.text_extents("  ·  " + ep)[4]
    s = 60; x0 = (W - (s + 16 + w1 + w2)) / 2
    avatar(c, x0 + s / 2, 158 + s / 2, s / 2 - 2)
    text(c, b["name"], x0 + s + 16, 201, 34, "white", "bold", "left")
    text(c, "  ·  " + ep, x0 + s + 16 + w1, 201, 34, "muted", "normal", "left")


def fmt(v, d):
    pre, suf, dec = d.get("prefix", ""), d.get("suffix", ""), d.get("decimals", 0)
    s = f"{v:,.{dec}f}"
    return pre + s + suf


# ---------------- scene types (base duration, draw(c, t, spec, sc)) ----------------
def s_headline(c, t, spec, sc):
    """lines:[{t,color,size}], big:{value,prefix,suffix,decimals,color} (counts up), captions:[str]"""
    header(c, spec); y = sc.get("y", 560)
    for i, ln in enumerate(sc.get("lines", [])):
        pop(c, t, 0.35 * i, ln["t"], y, ln.get("size", 88), ln.get("color", "white")); y += ln.get("size", 88) * 1.42
    b = sc.get("big")
    if b:
        st = 0.35 * len(sc.get("lines", [])) + 0.3
        v = b["value"] * prog(t, st, 1.3)
        text(c, fmt(v, b), W / 2, y + 260, b.get("size", 200), b.get("color", "red"), alpha=prog(t, st - 0.1, 0.3)); y += 360
        st += 0.5
    else:
        st = 0.35 * len(sc.get("lines", []))
    for i, cap in enumerate(sc.get("captions", [])):
        text(c, cap, W / 2, y + 40 + i * 62, 44 if i == 0 else 36, "muted", "normal", alpha=prog(t, st + 0.3 * i, 0.4))
    chips = sc.get("chips")
    if chips:
        a = prog(t, st + 0.8); c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(38)
        ws = [c.text_extents(s)[4] + 56 for s in chips]; x = (W - (sum(ws) + 20 * (len(ws) - 1))) / 2; yy = y + 120 + 62 * len(sc.get("captions", []))
        for s, w in zip(chips, ws):
            rrect(c, x, yy, w, 76, 38); c.set_source_rgba(*C["dim"], a); c.fill(); text(c, s, x + w / 2, yy + 52, 38, "muted", alpha=a); x += w + 20


def s_hook(c, t, spec, sc):
    """First scene. top, big (str, huge), big_color, sub, ask (pops at ask_at sec). Everything but ask is fully drawn on frame 0."""
    header(c, spec); kc = col(sc.get("big_color", "red"))
    z = 1 + 0.10 * (1 - prog(t, 0, 0.35)) + 0.012 * t          # punch-in, then slow push
    glow = 0.10 + 0.30 * (1 - prog(t, 0, 0.6))
    g = cairo.RadialGradient(W / 2, 830, 60, W / 2, 830, 760); g.add_color_stop_rgba(0, *kc, glow); g.add_color_stop_rgba(1, *kc, 0)
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
    c.save(); c.translate(W / 2, 830); c.scale(z, z); c.translate(-W / 2, -830)
    text(c, sc.get("top"), W / 2, 570, sc.get("top_size", 84), "white", maxw=900)
    text(c, sc["big"], W / 2, 890, sc.get("size", 330), kc, maxw=900)
    text(c, sc.get("sub"), W / 2, 1050, sc.get("sub_size", 88), "white", maxw=900)
    c.restore()
    pop(c, t, sc.get("ask_at", 1.4), sc.get("ask"), 1270, sc.get("ask_size", 76), "yellow")


def s_dots(c, t, spec, sc):
    """title, sub, red (count of 100), result, detail. red dots = bad outcome."""
    header(c, spec); pop(c, t, 0, sc["title"], 470, 70)
    text(c, sc.get("sub", ""), W / 2, 550, 44, "muted", "normal", alpha=prog(t, 0.3))
    shown = int(100 * prog(t, 0.7, 1.6)); red = sc["red"]
    good, bad = col(sc.get("good_color", "green")), col(sc.get("bad_color", "red"))
    for i in range(100):
        r, k = divmod(i, 10); cx = 225 + k * 70; cy = 650 + r * 70; on = i < shown
        c.arc(cx, cy, 26, 0, 2 * math.pi); c.set_source_rgba(*((bad if i < red else good) if on else C["dim"]), 1 if on else .6); c.fill()
    text(c, sc.get("result", ""), W / 2, 1430, 84, sc.get("result_color", "red"), alpha=prog(t, 2.5))
    text(c, sc.get("detail", ""), W / 2, 1510, 48, "white", "normal", alpha=prog(t, 3.2))


def s_bars(c, t, spec, sc):
    """title, sub, bars:[{label,value,color,display?}], baseline:{value,label}?, result, result_color, detail"""
    header(c, spec); pop(c, t, 0, sc["title"], 470, 70)
    text(c, sc.get("sub", ""), W / 2, 550, 42, "muted", "normal", alpha=prog(t, 0.3))
    bars = sc["bars"]; n = len(bars); base_y, top = 1200, 640
    vmax = max([b["value"] for b in bars] + [sc.get("baseline", {}).get("value", 0)]) * 1.12
    scale = (base_y - top) / vmax; a = prog(t, 0.5)
    bw = min(260, 760 / n - 40); gap = (860 - bw * n) / max(1, n - 1) if n > 1 else 0; x0 = 110 if n > 1 else (W - bw) / 2
    if "baseline" in sc:
        ly = base_y - sc["baseline"]["value"] * scale
        c.set_source_rgba(*C["white"], .55 * a); c.set_line_width(4); c.set_dash([18, 14]); c.move_to(110, ly); c.line_to(W - 110, ly); c.stroke(); c.set_dash([])
        text(c, sc["baseline"]["label"], 115, ly - 18, 36, "white", "normal", "left", alpha=a)
    for i, b in enumerate(bars):
        x = x0 + i * (bw + gap); p = prog(t, 0.8 + i * 0.35, 0.9); h = b["value"] * scale * p
        if h > 1: rrect(c, x, base_y - h, bw, h, 18); c.set_source_rgba(*col(b.get("color", "red")), 1); c.fill()
        disp = b.get("display") or fmt(b["value"], b)
        text(c, disp if p > 0.97 else fmt(b["value"] * p, b), x + bw / 2, base_y - h - 26, 46, "white", alpha=prog(t, 1.0 + i * .35), maxw=bw + 60)
        for j, ln in enumerate(b["label"].split("\n")):
            text(c, ln, x + bw / 2, base_y + 70 + j * 48, 48 if j == 0 else 34, "muted", alpha=a, maxw=bw + 60)
    text(c, sc.get("result", ""), W / 2, 1440, 80, sc.get("result_color", "red"), alpha=prog(t, 2.6))
    text(c, sc.get("detail", ""), W / 2, 1520, 46, "white", "normal", alpha=prog(t, 3.1))


def s_progress(c, t, spec, sc):
    """title, rows:[{label (\\n ok), value 0-1, color, text (fmt with {p} percent), note}], result"""
    header(c, spec); pop(c, t, 0, sc["title"], 470, 72)
    for i, r in enumerate(sc["rows"]):
        y = 700 + i * 430; a = prog(t, 0.5 + i * 1.2); lines = r["label"].split("\n")
        for j, ln in enumerate(lines): text(c, ln, 110, y + j * 56, 46, "white", align="left", alpha=a)
        y2 = y + 56 * (len(lines) - 1) + 50; p = prog(t, 0.8 + i * 1.2, 1.0)
        rrect(c, 110, y2, 860, 90, 45); c.set_source_rgba(*C["dim"], a); c.fill()
        rrect(c, 110, y2, max(90, 860 * r["value"] * p), 90, 45); c.set_source_rgba(*col(r.get("color", "red")), a); c.fill()
        text(c, r.get("text", "{p}%").replace("{p}", str(int(round(r["value"] * 100 * p)))), 140, y2 + 62, 46, "white", align="left", alpha=a)
        text(c, r.get("note", ""), 110, y2 + 160, 44, "muted", "normal", align="left", alpha=prog(t, 1.2 + i * 1.2))
    text(c, sc.get("result", ""), W / 2, 1500, 52, sc.get("result_color", "yellow"), alpha=prog(t, 3.4))


def s_stamp(c, t, spec, sc):
    """verdict: fail|pass|cond, strategy, reason. impact time set by renderer (sc['_impact'])."""
    header(c, spec); b = BRAND[spec["lang"]]; color = C[VCOL[sc["verdict"]]]; word = b["v"][sc["verdict"]]; imp = sc.get("_impact", 0.9)
    text(c, b["verdict"], W / 2, 520, 56, "muted", alpha=prog(t, 0, .3))
    p = ease((t - (imp - 0.2)) / 0.2)
    if p > 0:
        sh = math.sin(t * 90) * 8 * max(0, 1 - (t - imp) / .25) if t > imp else 0
        c.save(); c.translate(W / 2 + sh, 860); c.rotate(math.radians(-9)); s = 2.4 - 1.4 * p; c.scale(s, s); a = min(1, p * 1.4)
        c.set_line_width(14); rrect(c, -300, -150, 600, 300, 34); c.set_source_rgba(*color, a); c.stroke()
        c.set_line_width(5); rrect(c, -272, -122, 544, 244, 22); c.set_source_rgba(*color, a * .8); c.stroke()
        c.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); fs = 150; c.set_font_size(fs); w = c.text_extents(word)[4]; m, g = 80, 26
        if m + g + w > 480: fs = 150 * (480 - m - g) / w; c.set_font_size(fs); w = c.text_extents(word)[4]
        x0 = -(m + g + w) / 2; c.set_source_rgba(*color, a); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if sc["verdict"] == "fail": c.move_to(x0, -40); c.line_to(x0 + m, 40); c.move_to(x0 + m, -40); c.line_to(x0, 40)
        elif sc["verdict"] == "pass": c.move_to(x0, 0); c.line_to(x0 + m * .4, 38); c.line_to(x0 + m, -42)
        else: c.move_to(x0 + m / 2, -42); c.line_to(x0 + m, 40); c.line_to(x0, 40); c.close_path()
        c.stroke(); c.move_to(x0 + m + g, fs * .36); c.show_text(word); c.restore()
    text(c, sc.get("strategy", ""), W / 2, 1180, 50, "white", alpha=prog(t, imp + .3))
    text(c, sc.get("reason", ""), W / 2, 1255, 40, "muted", "normal", alpha=prog(t, imp + .5))


def s_conclusion(c, t, spec, sc):
    """kicker, lines:[{t,color}], box:{title, lines:[{t,color}]}, cta:[{t,color}], disclaimer:[str]"""
    header(c, spec); pop(c, t, 0, sc.get("kicker", ""), 440, 60, "muted"); y = 580
    for i, ln in enumerate(sc.get("lines", [])): pop(c, t, .3 + .4 * i, ln["t"], y, ln.get("size", 80), ln.get("color", "white")); y += 120
    bx = sc.get("box"); st = .3 + .4 * len(sc.get("lines", [])) + .5
    if bx:
        a = prog(t, st); n = len(bx.get("lines", [])); hh = 110 + 80 * n
        rrect(c, 110, y + 10, 860, hh, 36); c.set_source_rgba(*C["dim"], a); c.fill()
        text(c, bx.get("title", ""), W / 2, y + 90, 46, "muted", alpha=a)
        for i, ln in enumerate(bx.get("lines", [])): text(c, ln["t"], W / 2, y + 170 + 80 * i, ln.get("size", 48), ln.get("color", "white"), alpha=prog(t, st + .3 + .3 * i))
        y += hh + 60
    for i, ln in enumerate(sc.get("cta", [])): text(c, ln["t"], W / 2, y + 80 + 80 * i, 56, ln.get("color", "white"), alpha=prog(t, st + 1.2 + .4 * i))
    d = prog(t, st + 2)
    for i, ln in enumerate(sc.get("disclaimer", [])): text(c, ln, W / 2, 1480 + 45 * i, 30 if i == 0 else 28, "muted", "normal", alpha=d)


def s_end(c, t, spec, sc):
    c.set_source_rgb(*BG); c.paint(); b = BRAND[spec["lang"]]; p = prog(t, .05, .45)
    avatar(c, W / 2, 590 + (1 - p) * 40, 190 * (.8 + .2 * p), alpha=p)
    text(c, b["name"], W / 2, 920, 92, alpha=prog(t, .3, .4)); text(c, b["tag"], W / 2, 1010, 46, "yellow", alpha=prog(t, .6, .4))
    text(c, b["sub"], W / 2, 1130, 40, "muted", "normal", alpha=prog(t, .9, .4))


SCENES = {"hook": (None, s_hook), "headline": (4.6, s_headline), "dots": (6.6, s_dots), "bars": (6.4, s_bars), "progress": (7.2, s_progress),
          "stamp": (None, s_stamp), "conclusion": (7.4, s_conclusion), "end": (None, s_end)}


def frame(fn, t, dur, spec, sc):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    fn(c, t, spec, sc); k = min(1.0, 1.0 if sc["type"] == "hook" else t / FADE, (dur - t) / FADE)
    if k < 1: c.set_source_rgba(*BG, 1 - max(0, k)); c.paint()
    return surf


def dur_of(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def run(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def load(path):
    spec = json.load(open(path)); d = os.path.dirname(os.path.abspath(path))
    scenes = list(spec["scenes"]) + [{"id": "end", "type": "end", "vo": BRAND[spec["lang"]]["tag"] + " " + BRAND[spec["lang"]]["name"] + "."}]
    return spec, scenes, d


def stills(path):
    spec, scenes, d = load(path); out = os.path.join(d, f"stills_{spec['lang']}"); os.makedirs(out, exist_ok=True)
    for sc in scenes:
        base, fn = SCENES[sc["type"]]; base = base or 3.0
        frame(fn, base - 0.6, base, spec, sc).write_to_png(os.path.join(out, f"{sc['id']}.png"))
    print(out)


def render(path):
    spec, scenes, d = load(path); L = spec["lang"]; vo = os.path.join(d, f"vo_{L}"); tmp = os.path.join(d, f"_build_{L}"); os.makedirs(tmp, exist_ok=True)
    parts, auds, starts, t0, impact = [], [], {}, 0.0, None
    for sc in scenes:
        src = os.path.join(vo, f"{sc['id']}.mp3")
        if sc["type"] == "end" and not os.path.exists(src): src = os.path.join(A, f"end_{L}.mp3")
        wav = os.path.join(tmp, f"t_{sc['id']}.wav")
        run("-i", src, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
            f"atempo={spec.get('tempo', 1.1 if L == 'ko' else 1.05)}", "-ar", "44100", "-ac", "2", wav)
        lead = 0.0 if sc["type"] == "hook" else LEAD  # hook: voice from the first frame
        tail = {"end": 0.9, "hook": 0.2}.get(sc["type"], TAIL); new = round((lead + dur_of(wav) + tail) * FPS) / FPS
        base, fn = SCENES[sc["type"]]; k = (base / new) if base else 1.0
        if sc["type"] == "stamp": sc["_impact"] = impact = LEAD + (new - LEAD - tail) * 0.62
        mp4 = os.path.join(tmp, f"v_{sc['id']}.mp4"); part = mp4 + ".part.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", part], stdin=subprocess.PIPE)
        for f in range(int(round(new * FPS))):
            p.stdin.write(bytes(frame(lambda c, tt, s, x, fn=fn: fn(c, tt * k, s, x), f / FPS, new, spec, sc).get_data()))
        p.stdin.close(); assert p.wait() == 0; os.replace(part, mp4)
        a = os.path.join(tmp, f"a_{sc['id']}.wav"); run("-i", wav, "-af", f"adelay={int(lead * 1000)}:all=1,apad=whole_dur={new}", "-ar", "44100", "-ac", "2", a)
        parts.append(mp4); auds.append(a); starts[sc["id"]] = t0; t0 += new; print(sc["id"], round(new, 2), flush=True)
    total = t0
    open(os.path.join(tmp, "v.txt"), "w").write("".join(f"file '{x}'\n" for x in parts))
    open(os.path.join(tmp, "a.txt"), "w").write("".join(f"file '{x}'\n" for x in auds))
    voice = os.path.join(tmp, "voice.wav"); run("-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "a.txt"), "-c:a", "pcm_s16le", voice)
    sfx = [(os.path.join(A, "sfx", "whoosh.mp3"), starts[s["id"]] - .25, -6) for s in scenes[1:]]
    if scenes[0]["type"] == "hook": sfx.append((os.path.join(A, "sfx", "stamp.mp3"), 0, 2))
    stamp = next((s for s in scenes if s["type"] == "stamp"), None)
    if stamp: sfx.append((os.path.join(A, "sfx", "stamp.mp3"), starts[stamp["id"]] + stamp["_impact"] - .05, 8))
    sfx.append((os.path.join(A, "sfx", "logo.mp3"), starts["end"] + .05, 2))
    ins, fl = [], []
    for j, (f, t, g) in enumerate(sfx):
        ins += ["-i", f]; fl.append(f"[{j}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={g}dB,adelay={int(max(0, t) * 1000)}:all=1[x{j}]")
    fl.append("".join(f"[x{j}]" for j in range(len(sfx))) + f"amix=inputs={len(sfx)}:normalize=0,apad=whole_dur={total}[o]")
    sfxw = os.path.join(tmp, "sfx.wav"); run(*ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-t", str(total), sfxw)
    fc = (f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,aloop=loop=-1:size=2e9,atrim=0:{total},volume=-23dB,afade=t=in:d=0.6,afade=t=out:st={total - 2.5}:d=2.5[m];"
          "[0:a]asplit[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
          "[v][md][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    mix = os.path.join(tmp, "mix.wav"); run("-i", voice, "-i", os.path.join(A, "music.mp3"), "-i", sfxw, "-filter_complex", fc, "-map", "[out]", "-ar", "44100", mix)
    out = os.path.join(d, f"{L}.mp4"); part = out + ".part.mp4"
    run("-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "v.txt"), "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", part)
    os.replace(part, out); print("done", out, round(dur_of(out), 1))


if __name__ == "__main__":
    {"stills": stills, "render": render}[sys.argv[1]](sys.argv[2])
