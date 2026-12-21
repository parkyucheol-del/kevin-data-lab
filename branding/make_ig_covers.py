"""Instagram highlight covers (1080x1920, icon inside the centre circle that Instagram shows).
python3 branding/make_ig_covers.py -> branding/out/ig_cover_<name>.png"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import make_branding as M
c_ = M.cairo
S = [("ko_pass", "통과", "green", "check"), ("ko_fail", "실패", "red", "x"), ("ko_long", "롱폼", "blue", "play"),
     ("en_pass", "PASSED", "green", "check"), ("en_fail", "FAILED", "red", "x"), ("en_long", "LONG", "blue", "play")]
for name, label, colr, ic in S:
    s = c_.ImageSurface(c_.FORMAT_RGB24, 1080, 1920); c = c_.Context(s)
    c.set_source_rgb(*M.BG); c.paint()
    cx, cy, r = 540, 960, 300
    c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgba(*M.C[colr], .16); c.fill()
    c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgb(*M.C[colr]); c.set_line_width(14); c.stroke()
    c.save(); c.set_source_rgb(*M.C[colr]); c.set_line_width(30); c.set_line_cap(c_.LINE_CAP_ROUND); c.set_line_join(c_.LINE_JOIN_ROUND)
    if ic == "check": c.move_to(cx - 110, cy - 30); c.line_to(cx - 30, cy + 50); c.line_to(cx + 120, cy - 100); c.stroke()
    elif ic == "x": c.move_to(cx - 90, cy - 120); c.line_to(cx + 90, cy + 40); c.move_to(cx + 90, cy - 120); c.line_to(cx - 90, cy + 40); c.stroke()
    else: c.move_to(cx - 60, cy - 130); c.line_to(cx + 100, cy - 40); c.line_to(cx - 60, cy + 50); c.close_path(); c.fill()
    c.restore()
    M.font(c, 64 if len(label) < 5 else 52); w = c.text_extents(label)[4]
    M.text(c, label, cx - w / 2, cy + 160, 64 if len(label) < 5 else 52, colr)
    s.write_to_png(os.path.join(M.OUT, f"ig_cover_{name}.png"))
print("ok")
