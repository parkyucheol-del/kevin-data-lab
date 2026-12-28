"""One-off: build the paper and ink textures used by kdl_note.py (needs numpy + Pillow; the outputs are committed).
python3 engine/make_note_assets.py  -> assets/note/paper.png (1080x1920), assets/note/ink.png (720x420 alpha mask)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "note")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
rng = np.random.default_rng(7)

# paper: warm cream, soft fibre noise, faint vignette (grid lines are drawn by the engine)
base = np.array([242, 236, 224], np.float32)
n = Image.fromarray(rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)).filter(ImageFilter.GaussianBlur(0.8)).resize((W, H), Image.BILINEAR)
n = np.array(n).astype(np.float32) / 255
img = base[None, None] * (0.955 + 0.045 * n[..., None])
v = Image.new("L", (W // 8, H // 8), 0)
ImageDraw.Draw(v).ellipse([-W // 16, -H // 20, W // 8 + W // 16, H // 8 + H // 20], fill=255)
v = np.array(v.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
img = img * (0.90 + 0.10 * v[..., None]) + np.array([4, 2, -6], np.float32) * (1 - v[..., None])
Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, "paper.png"), optimize=True)

# ink: speckled alpha mask for the rubber stamp (white = ink kept)
m = Image.fromarray(rng.integers(0, 255, (210, 360), dtype=np.uint8)).filter(ImageFilter.GaussianBlur(1.4)).resize((720, 420), Image.BILINEAR)
m = m.point(lambda x: 255 if x > 96 else int(x * 1.5))
ink = Image.new("RGBA", m.size, (255, 255, 255, 0)); ink.putalpha(m)
ink.save(os.path.join(OUT, "ink.png"), optimize=True)
print("ok", OUT)
